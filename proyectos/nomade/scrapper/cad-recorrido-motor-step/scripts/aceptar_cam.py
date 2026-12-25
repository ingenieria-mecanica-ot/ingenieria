"""Acepta el aviso «SOLIDWORKS CAM Error» (piezas livianas) en las sesiones de SolidWorks arrancadas por correr_aparte.py. python aceptar_cam.py <pid> [segundos]"""
import sys
import time

import win32con
import win32gui
import win32process

fin = time.time() + float(sys.argv[2] if len(sys.argv) > 2 else 5)


def ver(h, _):
    if win32process.GetWindowThreadProcessId(h)[1] == int(sys.argv[1]) and win32gui.GetClassName(h) == "#32770" and win32gui.GetWindowText(h) == "SOLIDWORKS CAM Error":
        b = win32gui.FindWindowEx(h, 0, "Button", None)
        win32gui.PostMessage(b, win32con.BM_CLICK, 0, 0)
        print("aceptado", h, flush=True)
    return True


while time.time() < fin:
    win32gui.EnumWindows(ver, None)
    time.sleep(1)
