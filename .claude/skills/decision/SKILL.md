---
name: decision
description: Documenta una decisión importante de camweb (arquitectura, librerías, protocolo de las cámaras, seguridad, forma de trabajar) como nota en docs/decisiones/. Usar al tomar una de esas decisiones o cuando el usuario lo pida.
---

# Nueva decisión

1. **Número**: el siguiente al mayor de `docs/decisiones/`, con dos cifras (`03`, `04`…).
2. **Nombre**: `NN-frase-que-resume-la-decision.md`, en minúsculas, con guiones y sin tildes. Debe entenderse sin abrir el fichero, por ejemplo `03-usar-api-rest-para-las-camaras.md`.
3. **Contenido**: corto, imitando a `docs/decisiones/01-*.md`:

```markdown
# NN — <Decisión en una frase>

**Fecha:** AAAA-MM-DD · **Estado:** aceptada

## Contexto
Qué problema o necesidad hay.

## Opciones consideradas
- Opción A: ventajas e inconvenientes.
- Opción B: …

## Decisión
Qué se elige.

## Por qué
Razones y consecuencias (también las negativas).
```

4. Si una decisión nueva sustituye a otra, cambiar el estado de la antigua a `sustituida por NN`.
5. Si el usuario no ha concretado algo (opciones, motivos), preguntárselo en vez de inventarlo.
