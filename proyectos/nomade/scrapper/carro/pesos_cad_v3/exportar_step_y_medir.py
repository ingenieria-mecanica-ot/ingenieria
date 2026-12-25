# Exporta un ensamble a STEP AP214 y mide volumen y centro de cada pieza. Solo lectura: no guarda ningún .SLD*.
# Uso: py -3.12 sw_step.py <ensamble.SLDASM> <salida.STEP> <salida.json>
import json
import os
import sys
import time

import pythoncom
import win32com.client as w
from win32com.client import VARIANT

asm, step, sal = sys.argv[1:4]
t0 = time.time()
log = lambda *a: print('%6.0f s' % (time.time() - t0), *a, flush=True)
ref = lambda: VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
nada = VARIANT(pythoncom.VT_DISPATCH, None)
val = lambda x: x() if callable(x) and not hasattr(x, '_oleobj_') else x       # sin argumentos, el enlace tardío puede devolver valor o método

if w.GetObject('winmgmts:').ExecQuery("select * from Win32_Process where Name='SLDWORKS.exe'").Count:
    sys.exit('SolidWorks ya esta abierto: no lo toco')
assert not os.path.exists(step)
sw = w.DispatchEx('SldWorks.Application')
ap = None
try:
    sw.Visible = False
    sw.UserControl = False
    log('SolidWorks', val(sw.RevisionNumber), 'pid', val(sw.GetProcessID))
    ap = sw.GetUserPreferenceIntegerValue(75)              # swStepAP
    if ap != 214:
        sw.SetUserPreferenceIntegerValue(75, 214)
    e, a = ref(), ref()
    d = sw.OpenDoc6(asm, 2, 1 + 2 + 64, '', e, a)           # ensamble; Silent + ReadOnly + sin aligerar
    if d is None:
        sys.exit('no abrio: error %d aviso %d' % (e.value, a.value))
    log('abierto', val(d.GetTitle), 'error', e.value, 'aviso', a.value, 'solo lectura', val(d.IsOpenedReadOnly))
    log('resolver aligerados', d.ResolveAllLightWeightComponents(False))
    P, cache, sup, estados = [], {}, [], {}
    for c in d.GetComponents(False):
        nom, ruta, est = c.Name2, val(c.GetPathName), val(c.GetSuppression2)
        estados[est] = estados.get(est, 0) + 1
        if est == 0:
            sup.append(nom)
            continue
        if ruta.lower().endswith('.sldasm'):
            P.append(dict(nombre=nom, ruta=ruta, config=c.ReferencedConfiguration, tipo='conjunto'))
            continue
        k = (ruta, c.ReferencedConfiguration)
        if k not in cache:
            b = c.GetBodies3(0, VARIANT(pythoncom.VT_BYREF | pythoncom.VT_VARIANT, None))
            m = [x.GetMassProperties(1.0) for x in (b or ())]
            V = sum(x[3] for x in m)
            cache[k] = (V, [sum(x[i] * x[3] for x in m) / V for i in range(3)] if V else None, len(m))
        V, g, n = cache[k]
        T = c.Transform2.ArrayData if c.Transform2 is not None else None
        G = [sum(g[j] * T[3 * j + i] for j in range(3)) * T[12] + T[9 + i] for i in range(3)] if g and T else None
        P.append(dict(nombre=nom, ruta=ruta, config=k[1], tipo='pieza', vol_m3=V, cuerpos=n, centro_mm=G and [round(1000 * q, 2) for q in G], oculto=bool(c.IsHidden(False))))
    json.dump(dict(ensamble=asm, config=val(d.GetActiveConfiguration).Name, piezas=P, suprimidos=sup), open(sal, 'w', encoding='utf-8'), ensure_ascii=False)
    log('medidas', sum(p['tipo'] == 'pieza' for p in P), 'piezas,', len(cache), 'distintas, suprimidas', len(sup), 'estados', estados)
    e, a = ref(), ref()
    ok = d.Extension.SaveAs3(step, 0, 1 + 2, nada, nada, e, a)   # Silent + Copy
    log('STEP', ok, 'error', e.value, 'aviso', a.value, os.path.getsize(step) if os.path.exists(step) else 'NO ESTA')
finally:
    if ap not in (None, 214):
        sw.SetUserPreferenceIntegerValue(75, ap)
    sw.CloseAllDocuments(True)                              # True: cierra sin guardar
    sw.ExitApp()
    log('cerrado sin guardar; AP original', ap)
