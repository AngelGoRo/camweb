# 03 — camweb es un servidor web y no se compila para Android

**Fecha:** 2026-12-03 · **Estado:** aceptada

## Contexto
camweb se planteó como una sola app con interfaz web y Android. La compilación para
ANDROID32 y ANDROID64 falla dentro de GEN por dos motivos:
- GEN para Android incluye siempre sus cabeceras gráficas, pero camweb no activa
  `GRP_2D_FEATURE` y por eso no se encuentra `agg_color_gray.h`;
- `XLINUXConsole.cpp` usa `nl_langinfo`, disponible desde Android API 26, y GEN compila
  con API 24.

## Opciones consideradas
- **Mantener Android en camweb:** un solo proyecto, pero hay que resolver antes los fallos
  de GEN y arrastrar una parte gráfica que el servidor no usa.
- **camweb solo como servidor web, y la app Android en otro proyecto:** cada parte queda más
  sencilla, pero habrá dos proyectos que mantener.

## Decisión
camweb es solo un servidor que ofrece una página web. Más adelante se hará una app Android,
en otro proyecto, que se conectará a camweb y mostrará sus datos.

camweb sigue siendo una app de consola, sin los módulos gráficos de GEN. Aunque la página
sea visual, quien la dibuja es el navegador; el servidor solo envía datos por la red.

También se desactivan en `CMake/CMakeLists.txt` las opciones de GEN que no hacen falta por
ahora: X11 (ventanas), ping, IP pública, comprobación de conexiones, hora por Internet (NTP)
y DynDNS. Quedan comentadas para poder recuperarlas, salvo X11, que se pone a `OFF` porque
GEN la activa por su cuenta. `DIO_WEBCLIENT_FEATURE` y `DIO_STREAMTLS_FEATURE` pasan a ser
explícitas: el servidor las necesita y antes llegaban a través de las opciones quitadas.
`APPFLOW_EXTENDED_INTERNETSTATUS_FEATURE` (el estado de Internet en la consola) también queda
comentada: si se recupera, GEN vuelve a activar la IP pública y los servicios de Internet.

También se quitan, y para recuperarlos hay que buscarlos en el historial de git:
- de `assets/camweb.ini`, la sección `[internet services]`
  (`APPFLOW_CFG_INTERNETSERVICES_FEATURE`) y la `[dyndns manager]`
  (`APPFLOW_CFG_DYNDNSMANAGER_FEATURE`);
- de `Sources/CamWeb.cpp` y `CamWeb.h`, los `#include` y la declaración de esos módulos, que
  solo hacen falta si camweb vuelve a usar sus clases.

## Por qué
Evita arreglar en GEN algo que el servidor no necesita. La página también se puede abrir
desde el navegador del móvil, si el móvil puede conectarse al servidor.

Coste: hasta que exista la otra app, no habrá app Android propia.
