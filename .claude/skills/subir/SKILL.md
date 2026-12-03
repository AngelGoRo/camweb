---
name: subir
description: Prueba, revisa con un subagente y sube la rama actual de camweb con un pull request, previa confirmación del usuario. Usar solo cuando el usuario pida subir (o hacer push), aunque lo diga con otras palabras; nunca por iniciativa propia.
---

# Subir a GitHub

Seguir los pasos en orden. **Si alguno falla, parar, explicar el problema y no continuar.**

1. **Preparar**: comprobar que la rama no es `main` y que no hay cambios sin commit. Si los hay, usar la skill `commit` primero. Después, `git fetch origin`.
2. **Probar**: ejecutar la skill `probar` completa. Cualquier FALLO detiene el proceso.
3. **Revisar**: lanzar un subagente con `git diff origin/main...HEAD` y `git log origin/main..HEAD`, y pedirle que compruebe:
   - errores de lógica y casos límite,
   - secretos (ver «Seguridad» en CLAUDE.md),
   - que lo nuevo tiene tests,
   - que se cumple CLAUDE.md.
4. **Informar**: mostrar al usuario el resumen de las pruebas y los hallazgos de la revisión. Pedir confirmación explícita para subir.
5. **Subir** (solo con confirmación):
   - `git push -u origin <rama>` (nunca `--force` sobre lo ya subido),
   - si la rama no tiene PR, crearlo con `gh pr create`: título y descripción en español, con el resumen de los cambios y de las pruebas, y terminando con la línea de atribución que indique el sistema.
6. Dar el enlace del PR. **No hacer merge.**
