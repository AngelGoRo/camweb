# 04 — Pruebas rápidas obligatorias en un hook de Stop

**Fecha:** 2026-12-04 · **Estado:** aceptada

## Contexto
Las pruebas solo estaban como instrucciones (`CLAUDE.md` y la skill `probar`). Nada obligaba
a Claude a pasarlas antes de dar un trabajo por terminado: dependía de que se acordara.

## Opciones consideradas
1. **Dejarlo en instrucciones.** Sin coste, pero no se puede garantizar que se cumpla.
2. **Hook de Stop que ejecute todo, como `/probar`.** Incluye `Tests/Integration/`, que
   arranca camweb entero y lo hace lento; y la fase CMAKE borra el build en cada turno.
3. **Hook de Stop con lo rápido y solo si cambió el código.**
4. **Hook en el push (`git push` o `/subir`).** Llega tarde: los errores se descubren al
   final, mezclados con varios cambios.

## Decisión
Opción 3, en `.claude/hooks/pruebas_al_terminar.py` (tests en `Tests/Hooks/`):
- Ejecuta `./compile.sh COMPILE TEST INTEL64 DEBUG` (incremental, exige cero warnings), los
  tests web y los de hooks. `Tests/Integration/` se queda en `/probar`.
- Solo si cambió el código: compara una huella (SHA-256) del contenido de los ficheros con la
  guardada en `.git/camweb-pruebas-ok` la última vez que todo pasó. No usa `git status`,
  porque tras un commit a mitad de turno queda limpio aunque el código haya cambiado.
  `docs/` y los `*.md` no cuentan.
- Si falla, bloquea el final del turno y le pasa el error a Claude. Si vuelve a fallar en el
  mismo turno (`stop_hook_active`), deja terminar y avisa al usuario, para no entrar en bucle.

## Por qué
Convierte una norma en algo automático sin hacer esperar en los turnos de solo conversación.
Un cambio pequeño tarda unos 12 s en total.

Inconvenientes:
- Los turnos con cambios de código tardan más. Un cambio en una cabecera muy usada puede
  recompilar mucho. Los pasos tienen 840 s en total; al pasarse se matan con sus procesos
  hijos (ninja, node), y el hook termina antes de su timeout de 900 s.
- Un warning de un fichero que no se recompila no se vuelve a ver. Por eso `/subir` sigue
  pasando `/probar`, que compila desde cero e incluye integración. Un hook de Stop tampoco
  impide un push a mitad de turno.
