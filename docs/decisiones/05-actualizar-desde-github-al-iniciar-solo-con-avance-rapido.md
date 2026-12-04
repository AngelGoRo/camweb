# 05 — Al iniciar la sesión, traer lo nuevo de GitHub solo con avance rápido

**Fecha:** 2026-12-04 · **Estado:** aceptada

## Contexto
Las PR se fusionan en la web de GitHub (decisión 01), así que `main` en local se queda
atrás hasta que alguien hace `git pull`. Si se olvida, se trabaja y se crean ramas sobre
código viejo. El usuario pidió que al iniciar la sesión se haga un `git pull`.

## Opciones consideradas
1. **`git pull` normal.** Si las ramas han divergido crea un commit de merge, y si hay
   conflictos la sesión empieza con el repositorio a medias.
2. **Avance rápido solo en la rama actual.** Seguro, pero `main` en local no se actualiza
   mientras se trabaja en otra rama.
3. **Avance rápido en la rama actual y además en `main`.**

## Decisión
Opción 3, con un hook SessionStart (`.claude/hooks/actualizar_al_iniciar.py`, tests en
`Tests/Hooks/`), solo al abrir una sesión nueva (`startup`), no al reanudarla:
- `git fetch origin`, y `git merge --ff-only` en la rama actual si tiene rama remota y va
  por detrás.
- Si la rama actual no es `main`: `git fetch origin main:main`, que git solo hace si es un
  avance rápido.
- No toca nada, y avisa, si hay cambios sin commit, si las ramas han divergido o si no hay
  acceso a GitHub. Nunca crea merges ni cambia de rama.

## Por qué
Un avance rápido solo mueve la rama hacia delante: no puede crear conflictos ni perder
trabajo. Los casos dudosos se dejan al usuario, que recibe el aviso al empezar.

Inconvenientes:
- Cada sesión nueva espera a GitHub (unos 3 s; hasta 30 s por operación si la red va mal).
- Si las ramas han divergido hay que resolverlo a mano. Es lo que se quiere: no hay rebase
  de lo ya subido (CLAUDE.md).
