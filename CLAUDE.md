# CamWeb

Visor de las cámaras Securitas Direct de casa, en C++ con GEN Framework. Es un servidor (app de consola de GEN) que ofrece una página web; no abre ventanas ni usa los módulos gráficos de GEN. La app Android será otro proyecto que se conectará a él (`docs/decisiones/03-camweb-es-un-servidor-web-sin-android.md`). Uso solo del dueño. Objetivo extra: aprender (ver «Aprendizaje»).

## Ubicación
- Repo: `proyectos/apps/camweb`; GEN: `proyectos/genframework` (carpetas hermanas).
- Rutas relativas a GEN en `CMake/CMakeLists.txt` (`GEN_DIRECTORY "../../../genframework"`), `compile.sh` y `.claude/hooks/pruebas_al_terminar.py` (`RUTA_GEN`). Si se mueve algo, actualizar las tres.
- No modificar GEN; si parece un bug, avisar.
- `Sources/` código · `assets/` ini, idiomas, web, certificados de ejemplo · `CMake/` · `Tests/` · `docs/decisiones/`.

## Compilación
- `./compile.sh INTEL64 DEBUG` (fases CMAKE, COMPILE, TEST) · `./compile.sh COMPILE INTEL64 DEBUG camweb` (solo recompilar).
- Binario: `CMake/Build/Linux/intel64/debug/camweb`. Log: `genframework/linux_outfile.log`. Servidor: `https://127.0.0.1:8080` (`curl -k`).
- `listapp.txt`: apps y plataformas (`"ruta" "nombre" "PLATAFORMAS"`); las apps de tests se registran ahí.
- Sin errores ni warnings nuevos en INTEL64.
- Nada de APIs exclusivas de un sistema operativo: usar las clases de GEN (`XFactory`, `DIOFactory`…).

## Tests
- Toda funcionalidad nueva lleva tests; cada bug corregido, un test que lo reproduzca.
- C++: apps GEN aparte. `Tests/UnitTests/` (`unittests_camweb`, la ejecuta la fase TEST) y `Tests/Integration/` (a mano). Excepción: lo que exige arrancar camweb entero se prueba en Python, en `Tests/Integration/`.
- Web: Playwright en `Tests/Web/`. Hooks: Python en `Tests/Hooks/`. compile.sh no los ejecuta (`docs/decisiones/02-tests-de-web-y-hooks-fuera-de-gen.md`).
- Sin cámaras reales, Internet ni credenciales: datos simulados.
- Ejecutar todo: `/probar`.
- Al terminar cada turno, si cambió el código, el hook de Stop compila y pasa los tests rápidos (todo menos integración): `.claude/hooks/pruebas_al_terminar.py`.

## Seguridad
- Nunca al repo: credenciales, tokens, IPs/URLs de casa, claves o certificados propios.
- Valores reales en `assets/camweb.local.ini` (ignorado por git); `camweb.ini` solo con valores de ejemplo.
- `assets/certificates/` son los de ejemplo de GEN: solo para pruebas.
- Para escuchar fuera de 127.0.0.1 hacen falta `isauthenticatedaccess=yes` y TLS con certificados propios.
- Ante la duda, preguntar antes del commit.

## Git
- Nunca commit en `main` (lo bloquea el hook; `docs/decisiones/01-todo-cambio-va-por-rama-y-pull-request.md`). Rama propia y PR.
- Commit: `/commit`. Push: solo si el usuario escribe `/subir`. Si lo pide con otras palabras, recordarle que lo escriba.
- Sin `push --force` ni rebase de lo ya subido.
- Al abrir la sesión, el hook `.claude/hooks/actualizar_al_iniciar.py` trae lo nuevo de GitHub (solo avance rápido; si no puede, avisa).

## Estilo
- Imitar las convenciones de GEN que ya siguen los ficheros de `Sources/` (`XSTRING`, `XDWORD`, cabeceras, nombres).
- Decisiones importantes: `/decision` (nota en `docs/decisiones/`).

## Aprendizaje
- Explicar el porqué, avanzar en pasos pequeños y explicar brevemente cada concepto nuevo.
