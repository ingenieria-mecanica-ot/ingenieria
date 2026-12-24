"""Corre un script mío en una sesión de SolidWorks propia, aparte de la que tenga abierta el usuario. Uso: python correr_aparte.py <script.py> [argumentos]"""
import runpy
import subprocess
import sys
import time

import pythoncom
import win32com.client as w32

import crear_perfil as cp

EXE = r"C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\sldworks.exe"


def conectar_aparte():
    """Arranca un proceso nuevo y se conecta a ese, por su número de proceso; nunca al de otro."""
    pid = subprocess.Popen([EXE, "/r"]).pid
    ctx, rot = pythoncom.CreateBindCtx(0), pythoncom.GetRunningObjectTable()
    for _ in range(180):
        for m in rot.EnumRunning():
            if m.GetDisplayName(ctx, None) == f"SolidWorks_PID_{pid}":
                sw = cp.como("ISldWorks", w32.Dispatch(rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch)))
                assert sw.GetProcessID() == pid
                while not sw.StartupProcessCompleted:
                    time.sleep(1)
                sw.Visible = False
                sw.UserControl = False
                print("sesión propia", pid, flush=True)
                subprocess.Popen([sys.executable, "aceptar_cam.py", str(pid), "900"], stdout=subprocess.DEVNULL)
                return sw, True
        time.sleep(1)
    raise SystemExit(f"[ERROR] la sesión {pid} no apareció")


cp.conectar = conectar_aparte
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
