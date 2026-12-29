"""Mantiene ocultas las ventanas de UNA sesión de SolidWorks, la propia, identificada por PID. Termina cuando esa sesión se cierra.

python guardia_oculta.py <PID>

SolidWorks muestra su ventana mientras abre un ensamble, y OpenDoc6 no devuelve el control hasta terminar: ocultarla
después de abrir la deja a la vista todo ese tiempo. Por eso corre en un proceso aparte.
Un diálogo se oculta igual, pero queda anotado: puede tener la sesión detenida.
"""
import sys
import time

import win32api
import win32con
import win32event
import win32gui
import win32process

pid = int(sys.argv[1])
proc = win32api.OpenProcess(win32con.SYNCHRONIZE | win32con.PROCESS_QUERY_INFORMATION | win32con.PROCESS_VM_READ, False, pid)
assert win32process.GetModuleFileNameEx(proc, 0).lower().endswith("sldworks.exe"), "el PID no es de SolidWorks"
veces = {}


def ocultar(h, _):
    try:
        if win32gui.IsWindowVisible(h) and win32process.GetWindowThreadProcessId(h)[1] == pid:
            win32gui.ShowWindow(h, win32con.SW_HIDE)
            k = (win32gui.GetClassName(h), win32gui.GetWindowText(h)[:80])
            veces[k] = veces.get(k, 0) + 1
            if veces[k] == 1 or k[0] == "#32770":
                print(time.strftime("%H:%M:%S"), "ocultada", k, flush=True)
    except win32gui.error:
        pass
    return True


print("vigilando", pid, flush=True)
while win32event.WaitForSingleObject(proc, 50) == win32event.WAIT_TIMEOUT:
    win32gui.EnumWindows(ocultar, None)
print("sesión cerrada", veces)
