---
name: commit
description: Hace commit de los cambios de camweb siguiendo las reglas del proyecto (rama propia, commits pequeños en español, sin secretos). Usar siempre que haya que hacer commit.
---

# Commit en camweb

1. **Rama**: comprobarla con `git branch --show-current`. Si es `main`, crear una con nombre descriptivo en snake_case (`git switch -c <nombre>`). El hook `bloquear_commit_en_main.py` impide el commit en `main` de todos modos.
2. **Revisar el diff** (`git status`, `git diff`) y buscar en él secretos:
   - credenciales de Securitas, contraseñas o tokens,
   - IPs o URLs de casa,
   - claves o certificados propios,
   - valores reales en `assets/camweb.ini`, que deben ir en `*.local.ini`.

   Si se encuentra algo, o ante la duda, **parar y preguntar al usuario**.
3. **Tests**: si el cambio añade funcionalidad o corrige un bug y no trae su test, avisar al usuario antes de hacer el commit.
4. **Agrupar**: un commit por propósito. Si el diff mezcla varios propósitos, separarlos con `git add <ficheros>` y hacer un commit por cada grupo. No usar `git add -A` a ciegas.
5. **Mensaje**:
   - en español, en infinitivo y en una sola línea («Añadir…», «Corregir…»),
   - si hace falta, un cuerpo breve que explique el porqué,
   - terminar con la línea `Co-Authored-By` que indique el sistema.
6. **No hacer push.** Al terminar, mostrar `git log --oneline` con los commits creados.
