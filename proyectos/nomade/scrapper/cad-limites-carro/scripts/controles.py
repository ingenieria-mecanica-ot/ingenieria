"""Órdenes de control tal como se corrieron, en orden, en una sola sesión propia y oculta (sesion.py las ejecuta con exec; sw, cp y como ya existen).
c1: abrir y avisos. ca2 y ca3: ocultar la ventana. ca6 y cb1: arrastre con mouse simulado. cb2: control por configuración. cf2: apoyos de la tolva.
"""

# --- c1
import numpy as np
from movil_base import *
from limite import *
RAIZ=r'C:\ingenieria\carro-limites-20261228\V_Actual'
def abrir(cfg='Recorrido',modo=3):
    global asm,ens,C
    d,err,av=sw.OpenDoc6(RAIZ+r'\10.04 - Carro Redler.SLDASM',2,modo,cfg,0,0)
    asm=como('IModelDoc2',d);ens=como('IAssemblyDoc',asm);ens.ResolveAllLightWeightComponents(False);C=comps(ens)
    print('abre',err,asm.ConfigurationManager.ActiveConfiguration.Name)
def avisos():
    x=asm.Extension.GetWhatsWrong()
    r=[]
    for f,c,w in zip(x[1] or (),x[2] or (),x[3] or ()):
        f=como('IFeature',f); r.append((f.Name,f.GetTypeName2(),c,w))
    return r
abrir(); print(avisos())
asm.ForceRebuild3(False); print('tras forzar',avisos())

# --- ca2
sw.Visible=False; sw.UserControl=False
print('visible',sw.Visible,'marco',como('IFrame',sw.Frame()).GetHWnd() if hasattr(cp.SW,'IFrame') else '')
import win32gui,win32process
def vis():
    r=[]
    win32gui.EnumWindows(lambda h,_: r.append(win32gui.GetWindowText(h)) or True if win32gui.IsWindowVisible(h) and win32process.GetWindowThreadProcessId(h)[1]==sw.GetProcessID() else True,None); return r
print('ventanas visibles',vis())

# --- ca3
import win32con
def ocultar():
    sw.UserControl=False; sw.Visible=False
    def h1(h,_):
        if win32gui.IsWindowVisible(h) and win32process.GetWindowThreadProcessId(h)[1]==sw.GetProcessID(): win32gui.ShowWindow(h,win32con.SW_HIDE)
        return True
    win32gui.EnumWindows(h1,None)
ocultar(); print('tras ocultar',sw.Visible,vis(),flush=True)
sw.CloseAllDocuments(True); print('sin documentos',vis())
t=time.time(); abrir('Recorrido',1); print('abrió',round(time.time()-t),vis()); ocultar(); print(vis())
print('avisos',avisos(),estado(C),'tolva',matriz(C[arreglo.TOLVA])[1].round(2),C[arreglo.TOLVA].GetConstrainedStatus(),'FIX',[n for n,c in C.items() if c.GetSuppression2() and c.IsFixed()])

# --- ca6
v=como('IModelView',asm.ActiveView); hw=v.GetViewHWnd()
W,H=win32gui.GetClientRect(hw)[2:]; print('vista',hw,(W,H))
def pantalla(p):
    q=np.array(como('IMathPoint',como('IMathPoint',mu.CreatePoint(cp.VARIANT(VARR,[float(x) for x in p]))).MultiplyTransform(v.Transform)).ArrayData); return q[:2]
b=C[RD].GetBox(False,False); cen=[(b[i]+b[i+3])/2 for i in range(3)]
print('centro redler',cen,'->',pantalla(cen),'bulón ->',pantalla([0,.8,.75]),'origen vista',win32gui.ClientToScreen(hw,(0,0)))
def raton(x0,y0,dx,dy,n):
    L=lambda x,y:win32api.MAKELONG(int(x),int(y))
    win32gui.SendMessage(hw,win32con.WM_MOUSEMOVE,0,L(x0,y0)); win32gui.SendMessage(hw,win32con.WM_LBUTTONDOWN,1,L(x0,y0)); s=[]
    for i in range(1,n+1):
        win32gui.SendMessage(hw,win32con.WM_MOUSEMOVE,1,L(x0+dx*i/n,y0+dy*i/n)); cp.pythoncom.PumpWaitingMessages(); s.append(estado(C)[:2])
    win32gui.SendMessage(hw,win32con.WM_LBUTTONUP,0,L(x0+dx,y0+dy)); return s[::max(1,n//6)],estado(C)
x,y=pantalla(cen)
print(raton(x,y,120,0,24)); print(raton(x,y,-240,0,40))

# --- cb1
def tir(dx,n):
    b=C[RD].GetBox(False,False); x,y=pantalla([(b[i]+b[i+3])/2 for i in range(3)]); r=raton(x,y,dx,0,n); print(dx,n,[q[1] for q in r[0]],'fin',r[1][1],flush=True)
tir(-500,40); tir(150,30); tir(-60,20); tir(400,60); tir(-400,60); tir(800,60); tir(60,20)

# --- cb2
import sys; sys.argv=['x',RAIZ]
from recorrido import choques
def control(arch,g,ch=True):
    global asm,ens,C
    sw.CloseAllDocuments(True); t=time.time()
    d,err,av=sw.OpenDoc6(RAIZ+'\\'+arch,2,1,g,0,0); asm=como('IModelDoc2',d); ens=como('IAssemblyDoc',asm); ens.ResolveAllLightWeightComponents(False); C=comps(ens); ocultar()
    a0=avisos(); asm.ForceRebuild3(False)
    todos=[como('IComponent2',c) for c in ens.GetComponents(False)]; viv=[c for c in todos if c.GetSuppression2()]
    m=como('IMassProperty2',asm.Extension.CreateMassProperty2())
    e=estado(C) if C[CIL+'1'].GetSuppression2() else ('sin cilindro',)
    to=C[arreglo.TOLVA]
    print(arch,'|',asm.ConfigurationManager.ActiveConfiguration.Name,'| err',err,'| avisos al abrir',len(a0),'forzando',[(x[0],x[3]) for x in avisos()],'| piezas',len(viv),'/',len(todos),'| kg',round(m.Mass,3),'|',e,'| tolva y',round(matriz(to)[1][1],3),'estado',to.GetConstrainedStatus(),'| FIX',[n for n,c in C.items() if c.GetSuppression2() and c.IsFixed()],'| libres',[n[:22] for n,c in C.items() if c.GetSuppression2() and c.GetConstrainedStatus()!=3],flush=True)
    if ch: print('   choques',choques(ens),round(time.time()-t),'s',flush=True)
control('10.04 - Carro Redler.SLDASM','Recorrido mínimo')

# --- cf2
control('10.04 - Carro Redler.SLDASM','Recorrido',False)
def apoyos():
    tv=[c for c in tt() if ' - TV4' in c.GetPathName() and c.GetSuppression2()]; tu=[c for c in tt() if '80x80x6.35' in c.GetPathName() and c.GetSuppression2()]
    for c in tv:
        b=np.array(c.GetBox(False,False)); m=[]
        for k in tu:
            q=np.array(k.GetBox(False,False))
            if max(np.maximum(b[:3]-q[3:],q[:3]-b[3:]))<.1: m.append((round(asm.ClosestDistance(c,k)[0]*1000,3),k.Name2.split('/')[1]))
        print(c.Name2.split('/')[-1],'y',(b[[1,4]]*1000).round(2),'distancia al tubo',min(m))
apoyos()
