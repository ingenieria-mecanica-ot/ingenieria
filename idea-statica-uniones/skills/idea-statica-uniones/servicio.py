"""Arranca el servicio REST de IDEA StatiCa en el puerto 5055 si no contesta."""
import os, subprocess, time, urllib.request
EXE = r'C:\Program Files\IDEA StatiCa\StatiCa 26.1\IdeaStatiCa.ConnectionRestApi.exe'


def up():
    try: return urllib.request.urlopen('http://localhost:5055/api/5/clients/idea-service-version', timeout=3).read()
    except Exception: return None


def arrancar():
    if up(): return 'ya estaba'
    p = subprocess.Popen([EXE, '-port=5055'], cwd=os.path.dirname(EXE), creationflags=0x00000008 | 0x01000000, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(20):
        time.sleep(2)
        if up(): return p.pid
