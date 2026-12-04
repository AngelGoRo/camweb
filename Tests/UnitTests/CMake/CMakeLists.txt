# --------------------------------------------------------------------
# unittests_camweb: tests unitarios de CamWeb con Google Test (como las apps
# Tests/UnitTests_* de GEN). La fase TEST de compile.sh lo ejecuta y falla si
# falla algún test.
#
# Las opciones de GEN deben coincidir con las de CMake/CMakeLists.txt de camweb:
# las fuentes de camweb que se prueban se compilan aquí con las mismas opciones.
# Si se cambia una opción allí, cambiarla también aquí.
#
# No se copia add_definitions(-DAPPFLOW_CFG=CAMWEB_CFG::GetInstance()): solo lo usa
# CamWeb.cpp, que no se compila aquí, y los tests crean CAMWEB_CFG sin leer ningún ini
# (GetInstance(false)) para no reescribir assets/camweb.ini.
# --------------------------------------------------------------------

cmake_minimum_required(VERSION 3.16.0)

set(GEN_DIRECTORY "../../../../../genframework")   # camweb/Tests/UnitTests/CMake -> proyectos/genframework

option(USE_CLANG_COMPILER_FEATURE                               "Use Clang Compiler"                                      ON)

include("${GEN_DIRECTORY}/Common/CMake/GEN_PreProject.cmake")

project(unittests_camweb)

option(DEBUG_FEATURE                                            "Debug mode"                                              ON )
option(XMEMORY_CONTROL_FEATURE                                  "XMemory Control"                                         ON )
option(XTRACE_FEATURE                                           "XTrace"                                                  ON )
option(XTRACE_NOINTERNET_FEATURE                                "No need for trace dependencies with Internet"            ON )
option(XSERIALIZABLE_JSON_FEATURE                               "Serializable JSON"                                       ON )
option(DIO_FEATURE                                              "Input/Output"                                            ON )
option(DIO_WEBSERVER_FEATURE                                    "Web Server"                                              ON )
option(DIO_WEBCLIENT_FEATURE                                    "Web Client"                                              ON )
option(DIO_STREAMTLS_FEATURE                                    "Data Input/Output Stream TLS"                            ON )
option(LINUX_X11_FEATURE                                        "Linux X11"                                               OFF)
option(APPFLOW_FEATURE                                          "Application Flow modules"                                ON )
option(APPFLOW_CONSOLE_FEATURE                                  "Application Flow Console"                                ON )
option(APPFLOW_LOG_FEATURE                                      "Application Flow Log"                                    ON )
option(APPFLOW_EXTENDED_FEATURE                                 "Application Flow Extended"                               ON )
option(APPFLOW_EXTENDED_APPLICATIONHEADER_FEATURE               "Application Flow Extended Aplication Header"             ON )
option(APPFLOW_EXTENDED_APPLICATIONSTATUS_FEATURE               "Application Flow Extended Aplication Status"             ON )
option(APPFLOW_WEBSERVER_FEATURE                                "Application Flow Web Server"                             ON )
option(APPFLOW_CFG_GENERAL_FEATURE                              "Application Flow CFG General"                            ON )
option(APPFLOW_CFG_LOG_FEATURE                                  "Application Flow CFG LOG"                                ON )
option(APPFLOW_CFG_CHECKRESOURCESHARDWARE_FEATURE               "Application Flow CFG Check Resorces HW"                  ON )
option(APPFLOW_CFG_WEBSERVER_FEATURE                            "Application Flow CFG Web Server"                         ON )

option(GOOGLETEST_FEATURE                                       "Google Test functionality"                               ON )

include("${GEN_DIRECTORY}/Common/CMake/GEN_Main.cmake")

set(APP_DIRECTORY_APPLICATION   "../Sources")
set(CAMWEB_DIRECTORY_SOURCES    "../../../Sources")             # fuentes de camweb que se prueban

list(APPEND GEN_INCLUDES_DIR_LIST ${APP_DIRECTORY_APPLICATION})
list(APPEND GEN_INCLUDES_DIR_LIST ${CAMWEB_DIRECTORY_SOURCES})

list(APPEND GEN_SOURCES_MODULES_LIST "${APP_DIRECTORY_APPLICATION}/UnitTests_CamWeb.cpp")
list(APPEND GEN_SOURCES_MODULES_LIST "${APP_DIRECTORY_APPLICATION}/UnitTests_CamWeb_CFG.cpp")

# De camweb, todo menos CamWeb.cpp, que crea la aplicación (APPLICATIONCREATEINSTANCE)
# y chocaría con la de los tests.
list(APPEND GEN_SOURCES_MODULES_LIST "${CAMWEB_DIRECTORY_SOURCES}/CamWeb_CFG.cpp")

include("${GEN_DIRECTORY}/Common/CMake/GEN_End.cmake")
