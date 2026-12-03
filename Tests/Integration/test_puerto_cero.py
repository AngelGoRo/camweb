#!/usr/bin/env python3
"""
Con port=0 (servidor web desactivado) camweb debe seguir funcionando y cerrarse con ESC.
Antes se cerraba de golpe al mostrar el estado, porque usaba un servidor web que no existía.

Arranca el camweb compilado, sobre una copia temporal de assets. Solo funciona en Linux.
Ejecutar desde la raíz, con camweb compilado y sin otro camweb abierto:
    python3 Tests/Integration/test_puerto_cero.py
"""

import fcntl
import os
import pty
import re
import select
import shutil
import struct
import subprocess
import tempfile
import termios
import time
import unittest

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BINARIO = os.path.join(RAIZ, "CMake", "Build", "Linux", "intel64", "debug", "camweb")

# Código con el que camweb termina al salir con ESC (APPFLOWBASE_EXITTYPE_BY_USER de GEN).
SALIDA_POR_USUARIO = 4


class TestPuertoCero(unittest.TestCase):

  def test_sigue_abierto_y_se_cierra_con_esc(self):
    self.assertTrue(os.path.exists(BINARIO), "Falta compilar camweb")

    with tempfile.TemporaryDirectory() as carpeta:
      shutil.copy(BINARIO, carpeta)
      shutil.copytree(os.path.join(RAIZ, "assets"), os.path.join(carpeta, "assets"),
                      ignore=shutil.ignore_patterns("*.local.ini", "private", "*.log"))
      ini = os.path.join(carpeta, "assets", "camweb.ini")
      with open(ini, encoding="utf-8", newline="") as f:
        texto, cambios = re.subn(r"(?m)^port=\d+", "port=0", f.read())
      self.assertEqual(cambios, 1)
      with open(ini, "w", encoding="utf-8", newline="") as f:
        f.write(texto)

      # camweb lee el teclado de una terminal: se le da una simulada.
      maestro, esclavo = pty.openpty()
      fcntl.ioctl(esclavo, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 160, 0, 0))
      proceso = subprocess.Popen([os.path.join(carpeta, "camweb")], cwd=carpeta, stdin=esclavo, stdout=esclavo,
                                 stderr=esclavo, start_new_session=True, env={**os.environ, "TERM": "xterm"})
      os.close(esclavo)
      try:
        # Espera a que muestre el estado y, después, a varias actualizaciones de la pantalla.
        salida = self.leer(maestro, proceso, 30, hasta=b"WebSocket")
        self.leer(maestro, proceso, 4)
        self.assertIsNone(proceso.poll(), "camweb se cerró solo (código %s)" % proceso.poll())
        self.assertIn(b"WebSocket", salida, "No llegó a mostrar el estado")

        os.write(maestro, b"\x1b")
        self.leer(maestro, proceso, 15)
        self.assertIsNotNone(proceso.poll(), "No se cerró con ESC")
        self.assertEqual(proceso.poll(), SALIDA_POR_USUARIO, "No se cerró con normalidad")
      finally:
        if proceso.poll() is None:
          proceso.kill()
        proceso.wait()
        os.close(maestro)

  def leer(self, maestro, proceso, segundos, hasta=None):
    """Lee la pantalla hasta que pase el tiempo, se cierre camweb o aparezca el texto."""
    salida = b""
    fin = time.time() + segundos
    while time.time() < fin and proceso.poll() is None:
      if hasta and hasta in salida:
        break
      if select.select([maestro], [], [], 0.2)[0]:
        try:
          salida += os.read(maestro, 65536)
        except OSError:
          # La terminal se cierra justo antes de que termine el proceso.
          try:
            proceso.wait(timeout=2)
          except subprocess.TimeoutExpired:
            pass
          break
    return salida


if __name__ == "__main__":
  unittest.main()
