#!/usr/bin/env python3
"""
Tests del hook .claude/hooks/pruebas_al_terminar.py

Ejecutar desde la raíz del repositorio:
    python3 Tests/Hooks/test_pruebas_al_terminar.py

Dos grupos:
  - TestPruebasAlTerminar: llama al hook como lo hace Claude Code (JSON por stdin) sobre un
    repositorio git temporal. Los pasos reales se sustituyen con CAMWEB_PRUEBAS_COMANDOS
    por comandos que dejan una marca en un fichero, para saber si el hook los ejecutó.
  - TestPasosReales: carga el hook como módulo y prueba paso_compilar, paso_web y
    paso_hooks con un compile.sh, un log de GEN y unos tests simulados.
"""

import importlib.util
import json
import os
import stat
import subprocess
import sys
import tempfile
import time
import unittest

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HOOK = os.path.join(RAIZ, ".claude", "hooks", "pruebas_al_terminar.py")


def git(directorio, *argumentos):
  subprocess.run(["git", "-C", directorio, "-c", "user.name=test", "-c", "user.email=test@example.com",
                  *argumentos], check=True, capture_output=True)


def escribir(ruta, texto, ejecutable=False):
  os.makedirs(os.path.dirname(ruta), exist_ok=True)
  with open(ruta, "w", encoding="utf-8") as fichero:
    fichero.write(texto)
  if ejecutable:
    os.chmod(ruta, os.stat(ruta).st_mode | stat.S_IXUSR)


def cargar_hook():
  sys.dont_write_bytecode = True                  # sin __pycache__ dentro de .claude/hooks
  especificacion = importlib.util.spec_from_file_location("pruebas_al_terminar", HOOK)
  modulo = importlib.util.module_from_spec(especificacion)
  especificacion.loader.exec_module(modulo)
  return modulo


class TestPruebasAlTerminar(unittest.TestCase):

  def setUp(self):
    self.tmp   = tempfile.TemporaryDirectory()
    self.repo  = os.path.join(self.tmp.name, "repo")
    self.marca = os.path.join(self.tmp.name, "ejecuciones")    # fuera del repo: no cambia la huella
    os.makedirs(os.path.join(self.repo, "docs"))
    git(self.repo, "init", "-q", "-b", "rama")
    self.escribir("Sources/main.cpp", "int main() { return 0; }\n")
    git(self.repo, "add", ".")
    git(self.repo, "commit", "-q", "-m", "inicial")

  def tearDown(self):
    self.tmp.cleanup()

  def escribir(self, ruta, texto):
    escribir(os.path.join(self.repo, ruta), texto)

  def ejecuciones(self):
    if not os.path.exists(self.marca):
      return 0
    with open(self.marca, encoding="utf-8") as fichero:
      return len(fichero.read().splitlines())

  def huella_guardada(self):
    return os.path.exists(os.path.join(self.repo, ".git", "camweb-pruebas-ok"))

  def hook(self, falla=False, stop_hook_active=False, entrada=None, proyecto=None, cwd=None):
    """Ejecuta el hook y devuelve su respuesta JSON (o {} si no escribe nada)."""
    comandos = ['echo x >> "%s"' % self.marca]
    if falla:
      comandos.append("echo 'error: algo ha fallado' && false")
    entorno = dict(os.environ, CAMWEB_PRUEBAS_COMANDOS=json.dumps(comandos),
                   CLAUDE_PROJECT_DIR=proyecto or self.repo)
    if entrada is None:
      entrada = json.dumps({"hook_event_name": "Stop", "cwd": cwd or self.repo,
                            "stop_hook_active": stop_hook_active})
    salida = subprocess.run([sys.executable, HOOK], input=entrada, env=entorno,
                            capture_output=True, text=True, timeout=60)
    if salida.returncode != 0:
      raise AssertionError("El hook terminó con código %d: %s" % (salida.returncode, salida.stderr))
    return json.loads(salida.stdout) if salida.stdout.strip() else {}

  # ---- Cuándo ejecuta las pruebas --------------------------------------------------

  def test_primera_vez_ejecuta_y_despues_no(self):
    self.assertEqual(self.hook(), {})
    self.assertEqual(self.ejecuciones(), 1)
    self.assertEqual(self.hook(), {})
    self.assertEqual(self.ejecuciones(), 1)          # sin cambios: no vuelve a ejecutar

  def test_cambio_en_codigo_ejecuta(self):
    self.hook()
    self.escribir("Sources/main.cpp", "int main() { return 1; }\n")
    self.hook()
    self.assertEqual(self.ejecuciones(), 2)

  def test_fichero_nuevo_sin_seguir_ejecuta(self):
    self.hook()
    self.escribir("Sources/nuevo.cpp", "// nuevo\n")
    self.hook()
    self.assertEqual(self.ejecuciones(), 2)

  def test_fichero_borrado_ejecuta(self):
    self.hook()
    os.remove(os.path.join(self.repo, "Sources", "main.cpp"))
    self.hook()
    self.assertEqual(self.ejecuciones(), 2)

  def test_commit_sin_cambiar_contenido_no_ejecuta(self):
    self.escribir("Sources/otro.cpp", "// otro\n")
    self.hook()
    git(self.repo, "add", ".")
    git(self.repo, "commit", "-q", "-m", "otro")
    self.hook()
    self.assertEqual(self.ejecuciones(), 1)

  def test_cambio_solo_en_documentacion_no_ejecuta(self):
    self.hook()
    self.escribir("docs/decision.txt", "nota\n")
    self.escribir("LEEME.md", "texto\n")
    self.hook()
    self.assertEqual(self.ejecuciones(), 1)

  def test_fichero_ignorado_no_ejecuta(self):
    self.escribir(".gitignore", "*.log\n")
    self.hook()
    self.escribir("salida.log", "ruido\n")
    self.hook()
    self.assertEqual(self.ejecuciones(), 1)

  def test_usa_el_proyecto_y_no_la_carpeta_de_la_sesion(self):
    with tempfile.TemporaryDirectory() as otro:
      git(otro, "init", "-q", "-b", "rama")
      self.hook(cwd=otro)
    self.assertTrue(self.huella_guardada())         # la huella es la del proyecto

  # ---- Qué responde si fallan -----------------------------------------------------

  def test_fallo_bloquea_con_el_error(self):
    respuesta = self.hook(falla=True)
    self.assertEqual(respuesta.get("decision"), "block")
    self.assertIn("error: algo ha fallado", respuesta["reason"])

  def test_fallo_no_guarda_la_huella(self):
    self.hook(falla=True)
    self.assertFalse(self.huella_guardada())
    self.assertEqual(self.hook(falla=True).get("decision"), "block")
    self.assertEqual(self.ejecuciones(), 2)          # vuelve a probar aunque nada haya cambiado

  def test_fallo_tras_un_bloqueo_avisa_sin_bloquear(self):
    respuesta = self.hook(falla=True, stop_hook_active=True)
    self.assertNotIn("decision", respuesta)
    self.assertIn("error: algo ha fallado", respuesta["systemMessage"])
    self.assertFalse(self.huella_guardada())

  def test_corregido_tras_un_bloqueo_guarda_la_huella(self):
    self.hook(falla=True)
    self.assertEqual(self.hook(stop_hook_active=True), {})
    self.hook()
    self.assertEqual(self.ejecuciones(), 2)

  # ---- Robustez ("fail open") -----------------------------------------------------

  def test_entrada_no_json_no_bloquea(self):
    self.assertEqual(self.hook(entrada="esto no es json"), {})
    self.assertEqual(self.ejecuciones(), 0)

  def test_directorio_sin_git_no_bloquea(self):
    with tempfile.TemporaryDirectory() as sin_git:
      self.assertEqual(self.hook(falla=True, proyecto=sin_git, cwd=sin_git), {})
    self.assertEqual(self.ejecuciones(), 0)


class TestPasosReales(unittest.TestCase):
  """Estructura simulada: <tmp>/genframework/linux_outfile.log y <tmp>/apps/camweb (raíz)."""

  @classmethod
  def setUpClass(cls):
    cls.hook = cargar_hook()

  def setUp(self):
    self.tmp  = tempfile.TemporaryDirectory()
    self.raiz = os.path.join(self.tmp.name, "apps", "camweb")
    self.log  = os.path.join(self.tmp.name, "genframework", "linux_outfile.log")
    os.makedirs(self.raiz)
    os.makedirs(os.path.dirname(self.log))

  def tearDown(self):
    self.tmp.cleanup()

  def plazo(self, segundos=60):
    return self.hook.Plazo(segundos)

  def compile_sh(self, log_nuevo, codigo=0):
    """compile.sh simulado que, como GEN, borra el log y lo escribe de nuevo."""
    escribir(os.path.join(self.tmp.name, "log_nuevo"), log_nuevo)
    escribir(os.path.join(self.raiz, "compile.sh"),
             '#!/bin/sh\nrm -f "%s"\ncp "%s" "%s"\nexit %d\n'
             % (self.log, os.path.join(self.tmp.name, "log_nuevo"), self.log, codigo),
             ejecutable=True)

  # ---- paso_compilar -------------------------------------------------------------

  def test_compilar_sin_warnings_pasa(self):
    self.compile_sh("[#STAGE COMPILE]\nok\n")
    self.assertIsNone(self.hook.paso_compilar(self.raiz, self.plazo()))

  def test_compilar_ve_warnings_aunque_el_log_nuevo_sea_mas_grande(self):
    escribir(self.log, "log anterior\n" * 10)               # el log viejo, más corto
    self.compile_sh("a.cpp:1:1: warning: variable sin usar\n" + "relleno\n" * 200)
    error = self.hook.paso_compilar(self.raiz, self.plazo())
    self.assertIsNotNone(error)
    self.assertIn("1 warnings", error)
    self.assertIn("variable sin usar", error)

  def test_compilar_con_error_muestra_el_error(self):
    self.compile_sh("a.cpp:3:5: error: expected expression\nErrors: COMPILE_INTEL64\n", codigo=1)
    error = self.hook.paso_compilar(self.raiz, self.plazo())
    self.assertIn("a.cpp:3:5: error: expected expression", error)

  def test_compilar_con_test_unitario_fallido_muestra_el_final_del_log(self):
    self.compile_sh("FAIL: test_camaras (esperaba 2, obtuvo 3)\nErrors: TEST_INTEL64\n", codigo=1)
    error = self.hook.paso_compilar(self.raiz, self.plazo())
    self.assertIn("FAIL: test_camaras", error)

  def test_compilar_sin_compile_sh_da_un_mensaje_claro(self):
    error = self.hook.paso_compilar(self.raiz, self.plazo())
    self.assertIn("no se pudo ejecutar", error)

  def test_compilar_sin_log_falla(self):
    escribir(os.path.join(self.raiz, "compile.sh"), "#!/bin/sh\nexit 0\n", ejecutable=True)
    self.assertIn("no se encontró el log", self.hook.paso_compilar(self.raiz, self.plazo()))

  def test_compilar_demasiado_lento_se_corta_con_sus_hijos(self):
    marca = os.path.join(self.tmp.name, "hijo_vivo")
    escribir(os.path.join(self.raiz, "compile.sh"),
             '#!/bin/sh\n(sleep 3; touch "%s") &\nsleep 30\n' % marca, ejecutable=True)
    inicio = time.monotonic()
    error = self.hook.paso_compilar(self.raiz, self.plazo(1))
    self.assertLess(time.monotonic() - inicio, 10)
    self.assertIn("tiempo máximo", error)
    time.sleep(4)
    self.assertFalse(os.path.exists(marca))         # el proceso hijo también se mató

  # ---- paso_web y paso_hooks --------------------------------------------------------

  def test_web_sin_node_modules_pide_npm_ci(self):
    os.makedirs(os.path.join(self.raiz, "Tests", "Web"))
    self.assertIn("npm ci", self.hook.paso_web(self.raiz, self.plazo()))

  def test_hooks_indica_el_test_que_falla(self):
    carpeta = os.path.join(self.raiz, "Tests", "Hooks")
    escribir(os.path.join(carpeta, "test_bien.py"), "print('ok')\n")
    escribir(os.path.join(carpeta, "test_mal.py"), "raise SystemExit('fallo a propósito')\n")
    error = self.hook.paso_hooks(self.raiz, self.plazo())
    self.assertIn("test_mal.py", error)
    self.assertIn("fallo a propósito", error)

  def test_hooks_todo_bien_pasa(self):
    escribir(os.path.join(self.raiz, "Tests", "Hooks", "test_bien.py"), "print('ok')\n")
    self.assertIsNone(self.hook.paso_hooks(self.raiz, self.plazo()))


if __name__ == "__main__":
  unittest.main(verbosity=2)
