#!/usr/bin/env python3
"""
Tests del hook .claude/hooks/pruebas_al_terminar.py

Ejecutar desde la raíz del repositorio:
    python3 Tests/Hooks/test_pruebas_al_terminar.py

Cada test crea un repositorio git temporal y llama al hook como lo hace Claude Code (JSON
por stdin). Los pasos reales (compilar, Playwright...) se sustituyen con la variable
CAMWEB_PRUEBAS_COMANDOS por comandos simples que dejan una marca en un fichero, para
saber si el hook los ha ejecutado.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HOOK = os.path.join(RAIZ, ".claude", "hooks", "pruebas_al_terminar.py")


def git(directorio, *argumentos):
  subprocess.run(["git", "-C", directorio, "-c", "user.name=test", "-c", "user.email=test@example.com",
                  *argumentos], check=True, capture_output=True)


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
    completa = os.path.join(self.repo, ruta)
    os.makedirs(os.path.dirname(completa), exist_ok=True)
    with open(completa, "w", encoding="utf-8") as fichero:
      fichero.write(texto)

  def ejecuciones(self):
    if not os.path.exists(self.marca):
      return 0
    with open(self.marca, encoding="utf-8") as fichero:
      return len(fichero.read().splitlines())

  def hook(self, falla=False, stop_hook_active=False, entrada=None, cwd=None):
    """Ejecuta el hook y devuelve su respuesta JSON (o {} si no escribe nada)."""
    comandos = ['echo x >> "%s"' % self.marca]
    if falla:
      comandos.append("echo 'error: algo ha fallado' && false")
    entorno = dict(os.environ, CAMWEB_PRUEBAS_COMANDOS=json.dumps(comandos))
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

  # ---- Qué responde si fallan -----------------------------------------------------

  def test_fallo_bloquea_con_el_error(self):
    respuesta = self.hook(falla=True)
    self.assertEqual(respuesta.get("decision"), "block")
    self.assertIn("error: algo ha fallado", respuesta["reason"])

  def test_fallo_no_guarda_la_huella(self):
    self.hook(falla=True)
    self.assertEqual(self.hook(falla=True).get("decision"), "block")
    self.assertEqual(self.ejecuciones(), 2)          # vuelve a probar aunque nada haya cambiado

  def test_fallo_tras_un_bloqueo_avisa_sin_bloquear(self):
    respuesta = self.hook(falla=True, stop_hook_active=True)
    self.assertNotIn("decision", respuesta)
    self.assertIn("error: algo ha fallado", respuesta["systemMessage"])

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
      self.assertEqual(self.hook(falla=True, cwd=sin_git), {})
    self.assertEqual(self.ejecuciones(), 0)


if __name__ == "__main__":
  unittest.main(verbosity=2)
