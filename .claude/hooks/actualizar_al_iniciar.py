#!/usr/bin/env python3
"""
Hook SessionStart de Claude Code para CamWeb.

Al abrir una sesión trae lo nuevo de GitHub, para no trabajar sobre código viejo (por
ejemplo, tras fusionar una PR en la web de GitHub).

Funcionamiento:
  - El repositorio es el de CLAUDE_PROJECT_DIR (o `cwd` del JSON de stdin).
  - `git fetch origin`. Sin red o sin acceso a GitHub: se avisa y no se toca nada.
  - Rama actual con rama remota asociada (upstream) y por detrás de ella: avance rápido
    (`git merge --ff-only`, lo mismo que `git pull --ff-only` tras el fetch). Nunca crea
    commits de merge ni cambia de rama. No se hace, y se avisa, si:
      - hay cambios sin commit en ficheros seguidos por git, o
      - las ramas han divergido (hay commits locales que no están en GitHub).
  - Si la rama actual no es `main`, también se pone al día `main` en local con
    `git fetch origin main:main`, que git solo hace si es un avance rápido y si `main` no
    está abierta en otro worktree.
  - Lo hecho se cuenta en `additionalContext` (para Claude) y en `systemMessage` (para el
    usuario). Si no había nada que hacer, no se escribe nada.
  - Si algo falla en el propio hook (JSON inesperado, sin git) no hace nada ("fail open").

Tests: Tests/Hooks/test_actualizar_al_iniciar.py
"""

import json
import os
import subprocess
import sys

RAMA_PRINCIPAL = "main"
REMOTO         = "origin"
TIEMPO_RED     = 30                              # segundos para cada operación con GitHub


def git(raiz, *argumentos, red=False):
  """Devuelve (correcto, salida). Nunca lanza excepciones."""
  entorno = dict(os.environ, GIT_TERMINAL_PROMPT="0")   # sin preguntas de usuario/contraseña
  if red and "GIT_SSH_COMMAND" not in entorno:
    entorno["GIT_SSH_COMMAND"] = "ssh -o BatchMode=yes"  # sin preguntas de SSH
  try:
    salida = subprocess.run(["git", "-C", raiz, *argumentos], capture_output=True, text=True,
                            env=entorno, stdin=subprocess.DEVNULL,
                            timeout=TIEMPO_RED if red else 15)
  except (OSError, subprocess.TimeoutExpired) as error:
    return False, str(error)
  return salida.returncode == 0, (salida.stdout + salida.stderr).strip()


def actualizar_rama_actual(raiz, rama):
  correcto, remota = git(raiz, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
  if not correcto:
    return None                                  # rama sin upstream: nada que traer
  correcto, cuentas = git(raiz, "rev-list", "--left-right", "--count", "HEAD...@{u}")
  if not correcto:
    return None
  delante, detras = (int(n) for n in cuentas.split())
  if detras == 0:
    return None
  if delante > 0:
    return ("La rama `%s` y `%s` han divergido (%d commits locales y %d remotos): no se ha "
            "actualizado." % (rama, remota, delante, detras))
  correcto, cambios = git(raiz, "status", "--porcelain", "--untracked-files=no")
  if not correcto or cambios:
    return ("`%s` tiene %d commits nuevos, pero hay cambios sin commit: no se ha actualizado."
            % (remota, detras))
  correcto, salida = git(raiz, "merge", "--ff-only", "--quiet", "@{u}")
  if not correcto:
    return "No se pudo actualizar `%s` desde `%s`: %s" % (rama, remota, salida)
  return "Rama `%s` actualizada con %d commits nuevos de `%s`." % (rama, detras, remota)


def actualizar_main(raiz):
  correcto, _ = git(raiz, "rev-parse", "--verify", "--quiet", "refs/heads/" + RAMA_PRINCIPAL)
  if not correcto:
    return None                                  # no hay main local: nada que actualizar
  _, antes = git(raiz, "rev-parse", RAMA_PRINCIPAL)
  correcto, salida = git(raiz, "fetch", "--quiet", REMOTO,
                         "%s:%s" % (RAMA_PRINCIPAL, RAMA_PRINCIPAL), red=True)
  if not correcto:
    return ("No se ha actualizado `%s` en local (¿tiene commits que no están en GitHub o está "
            "abierta en otro worktree?): %s" % (RAMA_PRINCIPAL, salida.splitlines()[-1] if salida else ""))
  _, despues = git(raiz, "rev-parse", RAMA_PRINCIPAL)
  if antes == despues:
    return None
  _, cuantos = git(raiz, "rev-list", "--count", "%s..%s" % (antes, despues))
  return "Rama `%s` actualizada en local con %s commits nuevos." % (RAMA_PRINCIPAL, cuantos)


def main():
  try:
    datos = json.load(sys.stdin)
    directorio = os.environ.get("CLAUDE_PROJECT_DIR") or datos.get("cwd") or "."
  except Exception:
    return 0
  correcto, raiz = git(directorio, "rev-parse", "--show-toplevel")
  if not correcto:
    return 0

  correcto, salida = git(raiz, "fetch", "--quiet", REMOTO, red=True)
  if not correcto:
    mensajes = ["No se pudo consultar GitHub (`git fetch %s`), así que el repositorio puede no "
                "estar al día: %s" % (REMOTO, salida.splitlines()[-1] if salida else "")]
  else:
    _, rama = git(raiz, "rev-parse", "--abbrev-ref", "HEAD")
    mensajes = [actualizar_rama_actual(raiz, rama)]
    if rama != RAMA_PRINCIPAL:
      mensajes.append(actualizar_main(raiz))
  mensajes = [m for m in mensajes if m]
  if not mensajes:
    return 0

  texto = "Al iniciar la sesión: " + " ".join(mensajes)
  print(json.dumps({
    "systemMessage": texto,
    "hookSpecificOutput": {
      "hookEventName":     "SessionStart",
      "additionalContext": texto,
    },
  }, ensure_ascii=False))
  return 0


if __name__ == "__main__":
  sys.exit(main())
