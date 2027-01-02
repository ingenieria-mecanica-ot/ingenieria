"""Mide un archivo con SolidWorks recién arrancado y oculto. python medir_apertura.py <archivo> <configuración> [ldr]
Imprime una línea JSON: segundos para abrir, para regenerar, memoria del proceso en MB, componentes y errores."""
import json
import subprocess
import sys
import time

S = r"C:\ingenieria-carro\proyectos\nomade\scrapper"
sys.path.insert(0, S + r"\cad-recorrido-motor-step\scripts")
import pythoncom
import win32api
import win32com.client as w32
import win32con
import win32process

from crear_perfil import como

arch, cfg, ldr = sys.argv[1], sys.argv[2], "ldr" in sys.argv[3:]
pid = subprocess.Popen([r"C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\sldworks.exe", "/r"]).pid
subprocess.Popen([sys.executable, "-u", S + r"\cad-uniones-carro\scripts\guardia_oculta.py", str(pid)], stdout=subprocess.DEVNULL)
subprocess.Popen([sys.executable, S + r"\cad-recorrido-motor-step\scripts\aceptar_cam.py", str(pid), "900"], stdout=subprocess.DEVNULL)
ctx, rot, sw = pythoncom.CreateBindCtx(0), pythoncom.GetRunningObjectTable(), None
for _ in range(180):
    for m in rot.EnumRunning():
        if m.GetDisplayName(ctx, None) == f"SolidWorks_PID_{pid}":
            sw = como("ISldWorks", w32.Dispatch(rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch)))
    if sw:
        break
    time.sleep(1)
assert sw and sw.GetProcessID() == pid
while not sw.StartupProcessCompleted:
    time.sleep(1)
sw.Visible = False
time.sleep(5)


def mb():
    h = win32api.OpenProcess(win32con.PROCESS_QUERY_INFORMATION | win32con.PROCESS_VM_READ, 0, pid)
    return round(win32process.GetProcessMemoryInfo(h)["PagefileUsage"] / 2 ** 20)


try:
    base = mb()
    e = como("IDocumentSpecification", sw.GetOpenDocSpec(arch))
    e.ReadOnly, e.Silent = True, True
    if ldr:
        e.ViewOnly = True                             # Large Design Review
    else:
        e.ConfigurationName = cfg
    t = time.time()
    q = sw.OpenDoc7(e)
    abrir = time.time() - t
    r = dict(archivo=arch.rsplit("\\", 1)[1], cfg=cfg, ldr=ldr, abrir=round(abrir, 1), error=e.Error, aviso=e.Warning, memoria=mb() - base)
    if q:
        q = como("IModelDoc2", q)
        a = como("IAssemblyDoc", q)
        r["activa"] = q.ConfigurationManager.ActiveConfiguration.Name
        r["componentes"] = a.GetComponentCount(False)
        if not ldr:
            t = time.time()
            q.ForceRebuild3(False)
            r["regenerar"] = round(time.time() - t, 1)
            r["memoria_final"] = mb() - base
            r["mal"] = q.Extension.GetWhatsWrongCount()
            r["posiciones"] = [[c.Name2, c.IsFixed(), c.GetConstrainedStatus(), c.ReferencedConfiguration, [round(v * 1000, 3) for v in como("IMathTransform", c.Transform2).ArrayData[9:12]]] for c in (como("IComponent2", x) for x in a.GetComponents(True))]
    print(json.dumps(r, ensure_ascii=True))
finally:
    try:
        sw.CloseAllDocuments(True)
        sw.ExitApp()
    except Exception:
        pass
    time.sleep(8)
    subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
