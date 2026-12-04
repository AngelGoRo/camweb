#!/usr/bin/env python3
"""
Hook Stop de Claude Code para CamWeb.

Antes de que Claude dé por terminado su turno, compila camweb y pasa las pruebas rápidas,
pero solo si el código ha cambiado desde la última vez que pasaron todas. Si algo falla,
Claude no puede terminar: recibe el error y tiene que corregirlo.

Funcionamiento:
  - Claude Code pasa por stdin un JSON con `cwd` y `stop_hook_active`. El repositorio es el
    de CLAUDE_PROJECT_DIR (o `cwd` si no está), no el de la carpeta en la que esté la sesión.
  - Se calcula una huella (SHA-256) del contenido de los ficheros del repositorio que git
    sigue o que son nuevos y no están ignorados, sin contar `docs/` ni los `*.md`.
    Se usa el contenido y no `git status` porque Claude hace commits a mitad de turno:
    tras un commit `git status` queda limpio, pero el código ha cambiado igual.
  - Si la huella coincide con la guardada tras la última vez que todo pasó, no se hace
    nada (los turnos de solo conversación no esperan nada).
  - Si no, se ejecutan en orden, parando en el primer fallo:
      1. ./compile.sh COMPILE TEST INTEL64 DEBUG  (incremental; TEST ejecuta unittests_*)
         y cero warnings en el log de GEN. GEN borra el log al empezar cada compilación,
         así que el log entero es el de esta ejecución.
      2. Tests web: `npx playwright test` en Tests/Web.
      3. Tests de hooks: cada Tests/Hooks/test_*.py.
    Tests/Integration/ no entra porque arranca camweb entero: sigue en /probar.
    Todos los pasos juntos tienen TIEMPO_MAXIMO segundos, menos que el timeout del hook en
    settings.json; al pasarse se mata el paso con todos sus procesos hijos.
  - Todo bien: se guarda la huella en .git/camweb-pruebas-ok (nunca se sube a GitHub).
  - Fallo: se responde {"decision": "block", "reason": ...} y Claude sigue trabajando.
  - Fallo con `stop_hook_active` (ya se bloqueó una vez en este turno): no se bloquea
    otra vez, para no entrar en bucle; se avisa al usuario con `systemMessage`.

Para los tests: la variable CAMWEB_PRUEBAS_COMANDOS (lista JSON de comandos de shell)
sustituye a los pasos reales.

Límites conocidos:
  - La ruta al log de GEN (RUTA_GEN) es relativa al repositorio, igual que en compile.sh y
    CMake/CMakeLists.txt. En un worktree fuera de su sitio compile.sh falla y el hook bloquea.
  - Un warning en un fichero que no se recompila no se vuelve a ver: el log solo tiene
    lo compilado en esta ejecución. /probar compila desde cero y sí lo ve.
  - Si algo falla en el propio hook (JSON inesperado, sin git) deja terminar ("fail open").

Tests: Tests/Hooks/test_pruebas_al_terminar.py
"""

import glob
import hashlib
import json
import os
import signal
import subprocess
import sys
import time

FICHERO_HUELLA = "camweb-pruebas-ok"
RUTA_GEN       = os.path.join("..", "..", "genframework")     # como en compile.sh
TIEMPO_MAXIMO  = 840                                           # segundos; el hook tiene 900
LINEAS_ERROR   = 40
ANCHO_LINEA    = 300


def git(directorio, *argumentos):
  salida = subprocess.run(["git", "-C", directorio, *argumentos],
                          capture_output=True, timeout=30)
  if salida.returncode != 0:
    raise RuntimeError("git %s falló" % " ".join(argumentos))
  return salida.stdout


def cuenta_para_huella(ruta):
  return not ruta.startswith("docs/") and not ruta.lower().endswith(".md")


def calcular_huella(raiz):
  rutas = git(raiz, "ls-files", "-co", "--exclude-standard", "-z").decode("utf-8", "replace")
  huella = hashlib.sha256()
  for ruta in sorted(set(r for r in rutas.split("\0") if r and cuenta_para_huella(r))):
    huella.update(ruta.encode("utf-8") + b"\0")
    completa = os.path.join(raiz, ruta)
    if os.path.isfile(completa):
      with open(completa, "rb") as fichero:
        for bloque in iter(lambda: fichero.read(1 << 20), b""):
          huella.update(bloque)
    else:
      huella.update(b"<borrado>")                 # seguido por git pero borrado del disco
    huella.update(b"\0")
  return huella.hexdigest()


def ruta_huella(raiz):
  relativa = git(raiz, "rev-parse", "--git-path", FICHERO_HUELLA).decode().strip()
  return os.path.join(raiz, relativa)


def leer(ruta):
  try:
    with open(ruta, encoding="utf-8", errors="replace") as fichero:
      return fichero.read()
  except OSError:
    return ""


def ultimas_lineas(texto, cuantas=LINEAS_ERROR):
  lineas = [l[:ANCHO_LINEA] for l in texto.splitlines() if l.strip()]
  return "\n".join(lineas[-cuantas:])


class Plazo:
  """Tiempo que queda para todos los pasos juntos."""
  def __init__(self, segundos):
    self.fin = time.monotonic() + segundos

  def restante(self):
    return max(1.0, self.fin - time.monotonic())


def ejecutar(comando, directorio, plazo):
  """Devuelve (código de salida, salida y errores juntos). Nunca lanza excepciones."""
  try:
    proceso = subprocess.Popen(comando, cwd=directorio, shell=isinstance(comando, str),
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               start_new_session=True)       # grupo propio, para matarlo entero
  except OSError as error:
    nombre = comando if isinstance(comando, str) else comando[0]
    return 127, "no se pudo ejecutar %s: %s" % (nombre, error)
  try:
    salida, _ = proceso.communicate(timeout=plazo.restante())
  except subprocess.TimeoutExpired:
    try:
      os.killpg(proceso.pid, signal.SIGKILL)                  # también ninja, node...
    except (OSError, AttributeError):
      proceso.kill()
    salida, _ = proceso.communicate()
    return 124, (salida.decode("utf-8", "replace") +
                 "\nsuperado el tiempo máximo de las pruebas (%d s)" % TIEMPO_MAXIMO)
  return proceso.returncode, salida.decode("utf-8", "replace")


# ---- Pasos ----------------------------------------------------------------------------
# Cada paso devuelve None si va bien, o el texto del error si falla.

def paso_compilar(raiz, plazo):
  log = os.path.normpath(os.path.join(raiz, RUTA_GEN, "linux_outfile.log"))
  codigo, salida = ejecutar(["./compile.sh", "COMPILE", "TEST", "INTEL64", "DEBUG"], raiz, plazo)
  texto = leer(log)                              # GEN lo reescribe entero en cada compilación

  if codigo != 0:
    errores = [l for l in texto.splitlines() if "error:" in l.lower()]
    detalle = "\n".join(errores[-LINEAS_ERROR // 2:] + ["…"]) + "\n" if errores else ""
    return ("falló la compilación o los tests unitarios (log: %s):\n%s%s"
            % (log, detalle, ultimas_lineas(salida + "\n" + texto, LINEAS_ERROR // 2)))
  if not texto:
    return "no se encontró el log de compilación de GEN en %s." % log
  avisos = [l for l in texto.splitlines() if "warning:" in l.lower()]
  if avisos:
    return "la compilación tiene %d warnings:\n%s" % (len(avisos), ultimas_lineas("\n".join(avisos)))
  return None


def paso_web(raiz, plazo):
  carpeta = os.path.join(raiz, "Tests", "Web")
  if not os.path.isdir(os.path.join(carpeta, "node_modules")):
    return "faltan las dependencias de los tests web: ejecuta `cd Tests/Web && npm ci`."
  codigo, salida = ejecutar(["npx", "playwright", "test", "--reporter=line"], carpeta, plazo)
  return None if codigo == 0 else "fallaron los tests web (Playwright):\n" + ultimas_lineas(salida)


def paso_hooks(raiz, plazo):
  for test in sorted(glob.glob(os.path.join(raiz, "Tests", "Hooks", "test_*.py"))):
    codigo, salida = ejecutar([sys.executable, test], raiz, plazo)
    if codigo != 0:
      return "falló %s:\n%s" % (os.path.relpath(test, raiz), ultimas_lineas(salida))
  return None


def pasos():
  propios = os.environ.get("CAMWEB_PRUEBAS_COMANDOS")
  if propios:
    def paso_propio(comando):
      def paso(raiz, plazo):
        codigo, salida = ejecutar(comando, raiz, plazo)
        return None if codigo == 0 else "falló `%s`:\n%s" % (comando, ultimas_lineas(salida))
      return paso
    return [paso_propio(c) for c in json.loads(propios)]
  return [paso_compilar, paso_web, paso_hooks]


# ---- Programa principal ----------------------------------------------------------------

def main():
  try:
    datos = json.load(sys.stdin)
    directorio = os.environ.get("CLAUDE_PROJECT_DIR") or datos.get("cwd") or "."
    raiz = git(directorio, "rev-parse", "--show-toplevel").decode().strip()
    huella = calcular_huella(raiz)
    fichero_huella = ruta_huella(raiz)
    lista = pasos()
  except Exception:
    return 0                                     # entrada inesperada o sin git: dejar terminar

  if leer(fichero_huella).strip() == huella:
    return 0                                     # el código no cambió desde que todo pasó

  plazo = Plazo(TIEMPO_MAXIMO)
  for paso in lista:
    error = paso(raiz, plazo)
    if error:
      if datos.get("stop_hook_active"):
        respuesta = {"systemMessage": "Las pruebas rápidas siguen fallando después de un "
                                      "intento de corregirlas: " + error}
      else:
        respuesta = {"decision": "block",
                     "reason":   "El código ha cambiado y las pruebas rápidas fallan: " + error +
                                 "\n\nCorrígelo antes de terminar el turno."}
      print(json.dumps(respuesta, ensure_ascii=False))
      return 0

  try:
    with open(fichero_huella, "w", encoding="utf-8") as fichero:
      fichero.write(huella + "\n")
  except OSError:
    pass                                         # sin huella, la próxima vez se repiten
  return 0


if __name__ == "__main__":
  sys.exit(main())
