#!/usr/bin/env python3
"""
Tests del hook .claude/hooks/actualizar_al_iniciar.py

Ejecutar desde la raíz del repositorio:
    python3 Tests/Hooks/test_actualizar_al_iniciar.py

Se simula GitHub sin red: un repositorio "remoto" (bare) en una carpeta temporal, un clon
"local" (la carpeta del usuario) y otro clon "otro" que sube commits, como si se fusionara
una PR en la web. El hook se llama como lo hace Claude Code (JSON por stdin).
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HOOK = os.path.join(RAIZ, ".claude", "hooks", "actualizar_al_iniciar.py")


def git(directorio, *argumentos):
  salida = subprocess.run(["git", "-C", directorio, "-c", "user.name=test",
                           "-c", "user.email=test@example.com", *argumentos],
                          check=True, capture_output=True, text=True)
  return salida.stdout.strip()


class TestActualizarAlIniciar(unittest.TestCase):

  def setUp(self):
    self.tmp    = tempfile.TemporaryDirectory()
    self.remoto = os.path.join(self.tmp.name, "remoto.git")
    self.local  = os.path.join(self.tmp.name, "local")
    self.otro   = os.path.join(self.tmp.name, "otro")
    git(self.tmp.name, "init", "-q", "--bare", "-b", "main", self.remoto)
    git(self.tmp.name, "clone", "-q", self.remoto, self.otro)
    self.commit(self.otro, "inicial")
    git(self.otro, "push", "-q", "origin", "main")
    git(self.tmp.name, "clone", "-q", self.remoto, self.local)

  def tearDown(self):
    self.tmp.cleanup()

  def commit(self, repo, nombre):
    with open(os.path.join(repo, nombre + ".txt"), "w", encoding="utf-8") as fichero:
      fichero.write(nombre + "\n")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", nombre)

  def subir_a_main(self, *nombres):
    """Otro usuario sube commits a main en el remoto."""
    git(self.otro, "switch", "-q", "main")
    git(self.otro, "pull", "-q", "--ff-only")
    for nombre in nombres:
      self.commit(self.otro, nombre)
    git(self.otro, "push", "-q", "origin", "main")

  def hook(self, entrada=None, proyecto=None):
    """Ejecuta el hook y devuelve el texto de su aviso ('' si no avisa de nada)."""
    entorno = dict(os.environ, CLAUDE_PROJECT_DIR=proyecto or self.local)
    if entrada is None:
      entrada = json.dumps({"hook_event_name": "SessionStart", "source": "startup",
                            "cwd": proyecto or self.local})
    salida = subprocess.run([sys.executable, HOOK], input=entrada, env=entorno,
                            capture_output=True, text=True, timeout=60)
    if salida.returncode != 0:
      raise AssertionError("El hook terminó con código %d: %s" % (salida.returncode, salida.stderr))
    if not salida.stdout.strip():
      return ""
    respuesta = json.loads(salida.stdout)
    self.assertEqual(respuesta["systemMessage"], respuesta["hookSpecificOutput"]["additionalContext"])
    return respuesta["systemMessage"]

  def igual(self, rama_local, rama_remota):
    return git(self.local, "rev-parse", rama_local) == git(self.local, "rev-parse", rama_remota)

  def commits_de_merge(self):
    return git(self.local, "rev-list", "--merges", "--all")

  # ---- En main -----------------------------------------------------------------------

  def test_al_dia_no_avisa(self):
    self.assertEqual(self.hook(), "")

  def test_main_por_detras_se_actualiza(self):
    self.subir_a_main("a", "b")
    aviso = self.hook()
    self.assertIn("2 commits nuevos", aviso)
    self.assertTrue(self.igual("main", "origin/main"))

  def test_cambios_sin_commit_no_actualiza(self):
    self.subir_a_main("a")
    with open(os.path.join(self.local, "inicial.txt"), "a", encoding="utf-8") as fichero:
      fichero.write("cambio local\n")
    aviso = self.hook()
    self.assertIn("cambios sin commit", aviso)
    self.assertFalse(self.igual("main", "origin/main"))

  def test_fichero_nuevo_sin_seguir_no_impide_actualizar(self):
    self.subir_a_main("a")
    with open(os.path.join(self.local, "notas_propias.txt"), "w", encoding="utf-8") as fichero:
      fichero.write("mío\n")
    self.hook()
    self.assertTrue(self.igual("main", "origin/main"))

  def test_ramas_divergidas_no_actualiza_ni_crea_merge(self):
    self.subir_a_main("a")
    self.commit(self.local, "local")
    aviso = self.hook()
    self.assertIn("divergido", aviso)
    self.assertEqual(self.commits_de_merge(), "")
    self.assertFalse(self.igual("main", "origin/main"))

  # ---- En otra rama --------------------------------------------------------------------

  def test_en_otra_rama_actualiza_main_sin_cambiar_de_rama(self):
    git(self.local, "switch", "-q", "-c", "mi_rama")
    self.commit(self.local, "trabajo")
    trabajo = git(self.local, "rev-parse", "HEAD")
    self.subir_a_main("a")
    aviso = self.hook()
    self.assertIn("`main` actualizada en local con 1 commits", aviso)
    self.assertTrue(self.igual("main", "origin/main"))
    self.assertEqual(git(self.local, "rev-parse", "--abbrev-ref", "HEAD"), "mi_rama")
    self.assertEqual(git(self.local, "rev-parse", "HEAD"), trabajo)

  def test_en_otra_rama_con_upstream_por_detras_se_actualiza(self):
    git(self.otro, "switch", "-q", "-c", "compartida")
    self.commit(self.otro, "x")
    git(self.otro, "push", "-q", "-u", "origin", "compartida")
    git(self.local, "fetch", "-q")
    git(self.local, "switch", "-q", "compartida")
    self.commit(self.otro, "y")
    git(self.otro, "push", "-q")
    self.assertIn("`compartida` actualizada con 1 commits", self.hook())
    self.assertTrue(self.igual("compartida", "origin/compartida"))

  def test_main_local_con_commits_propios_no_se_toca(self):
    self.commit(self.local, "local_en_main")
    propio = git(self.local, "rev-parse", "main")
    git(self.local, "switch", "-q", "-c", "mi_rama")
    self.subir_a_main("a")
    aviso = self.hook()
    self.assertIn("No se ha actualizado `main`", aviso)
    self.assertEqual(git(self.local, "rev-parse", "main"), propio)

  # ---- Sin red y robustez ("fail open") ---------------------------------------------------

  def test_sin_acceso_al_remoto_avisa_y_no_toca_nada(self):
    git(self.local, "remote", "set-url", "origin", os.path.join(self.tmp.name, "no_existe.git"))
    antes = git(self.local, "rev-parse", "HEAD")
    self.assertIn("No se pudo consultar GitHub", self.hook())
    self.assertEqual(git(self.local, "rev-parse", "HEAD"), antes)

  def test_entrada_no_json_no_hace_nada(self):
    self.subir_a_main("a")
    self.assertEqual(self.hook(entrada="esto no es json"), "")
    self.assertNotEqual(git(self.local, "rev-parse", "main"), git(self.remoto, "rev-parse", "main"))

  def test_directorio_sin_git_no_hace_nada(self):
    with tempfile.TemporaryDirectory() as sin_git:
      self.assertEqual(self.hook(proyecto=sin_git), "")


if __name__ == "__main__":
  unittest.main(verbosity=2)
