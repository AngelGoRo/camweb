---
name: probar
description: Compila camweb y ejecuta todos sus tests (unitarios de GEN, web con Playwright, hooks en Python e integración). Usar antes de un push, tras cambios importantes o cuando el usuario pida probar.
---

# Probar camweb

Ejecutar desde la raíz del repo, en este orden. Anotar el resultado de cada paso y **no parar** si uno falla, para poder dar el resumen completo al final.

1. **Linux**: `./compile.sh INTEL64 DEBUG`. Incluye CMAKE, COMPILE y TEST, y la fase TEST ejecuta las apps `unittests_*`.
   - Contar los warnings: `grep -ci "warning:" ../../genframework/linux_outfile.log`. Debe dar 0.
   - El log se sobrescribe en cada compilación, así que hay que leerlo antes de lanzar la siguiente.
2. **Web**: `cd Tests/Web && npm ci && npx playwright test`.
   - Si falta Chromium: `npx playwright install chromium`.
   - Contra el servidor real (opcional, con camweb arrancado): `CAMWEB_URL=https://127.0.0.1:8080 npx playwright test`.
3. **Hooks**: `fallos=0; for t in Tests/Hooks/test_*.py; do python3 "$t" || { echo "FALLO: $t"; fallos=$((fallos+1)); }; done; echo "Ficheros con fallos: $fallos"`. Un fichero falla si su código de salida no es 0.
4. **Integración**: con camweb compilado y sin otro camweb abierto, ejecutar cada `Tests/Integration/test_*.py` con `python3`. Un fichero falla si su código de salida no es 0. Si hay apps GEN de integración, compilarlas y ejecutarlas.

## Resumen
Mostrar una tabla con una fila por paso: OK, FALLO u OMITIDO, el número de tests y los warnings. Si hay fallos, incluir el error relevante, sin volcar el log entero.
