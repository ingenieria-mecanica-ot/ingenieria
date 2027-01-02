"""Arranque de los agarres D-CR61 dentro de la sesión propia: funciones del carro, sobre la copia local."""
import numpy as np
_s=open(r'C:\ingenieria\carro-v9-20261229\ini.py',encoding='utf-8').read()
_s=_s.replace(r"LO=W_+r'\V_Actual'",r"LO=r'C:\ingenieria\agarres-redler-20261230\cad\10.04-Carro Redler\V_Actual'"); assert 'agarres-redler-20261230' in _s
exec(compile(_s,'ini.py','exec'),globals())
_f=open(r'C:\ingenieria-carro\proyectos\nomade\scrapper\cad-carro-v9\scripts\lib_v9.py',encoding='utf-8').read()
sys.path.insert(0,r'C:\ingenieria\agarres-redler-20261230\guiones'); import geometria as ge; importlib.reload(ge)
# maestro_c: el `maestro` de siempre, más arcos con centro en la grilla (punto con 'c')
_m=_f[_f.index('def maestro('):_f.index('V_ = "AddVerticalDimension2"')].replace('def maestro(','def maestro_c(')
_a=_m.index('        tr = []\n'); _b=_m.index('        seg, quien = [], []')
_m=_m[:_a]+"        CC = [len(p) > 3 for p in pts_]; tr, gg = ge.tangentes(P, R, CC)\n"+_m[_b:]
_v="                a_, b_ = tr[i]; m2"; assert _v in _m
_m=_m.replace(_v,"                if CC[i]: seg.append(k.arco(P[i], *tr[i], gg)); quien.append(('a', i)); seg.append(k.linea(tr[i][1], tr[(i + 1) % n][0])); quien.append(('l', i)); continue\n"+_v)
_v="                    for x_, rr, q_ in ((i, R[i], k.ini), (j, R[j], k.fin)):\n"; assert _v in _m
_m=_m.replace(_v,_v+"                        if CC[x_]: continue\n")
_v='                k.cota(f"Radio {c} {i}"'; assert _v in _m
_m=_m.replace(_v,'                if CC[i]: k.rel("sgCOINCIDENT", k.cen(w), LU[pts_[i][0]]); k.rel("sgCOINCIDENT", k.cen(w), LV[pts_[i][1]])\n'+_v)
exec(compile(_m,'maestro_c','exec'),globals())
for _n,_d in (('c264','def pon('),('c265','def agujeros('),('c270','def patron(')):
    _t=open(rf'C:\ingenieria\carro-v9-20261229\repl\{_n}.py.hecho',encoding='utf-8').read().splitlines(); _i=next(i for i,l in enumerate(_t) if l.startswith(_d)); _j=next((j for j in range(_i+1,len(_t)) if _t[j] and not _t[j].startswith(' ')),len(_t)); exec('\n'.join(_t[_i:_j]),globals())
DI=os.path.dirname(RL(r'.* - EN2\.SLDPRT')); DS=os.path.dirname(RL(r'.* - EN7\.SLDPRT')); FI,FS=DI+r'\10.04.05.01 - Enganche inferior.SLDASM',DS+r'\10.04.05.02 - Enganche superior.SLDASM'
APA=r'C:\ingenieria\agarres-redler-20261230\_apartado'; os.makedirs(APA,exist_ok=True)
TBI=r'C:\SOLIDWORKS Data\browser\ISO'; fB,fT,fA=TBI+r'\bolts and screws\hex bolts - structural\ISO 7412 - M20.SLDPRT',TBI+r'\nuts\hex nuts - structural\ISO 7414 - M20.SLDPRT',next(p for p in glob.glob(TBI+r'\washers\**\ISO 7416 - M20.SLDPRT',recursive=True))
def abre(f,solo=False):
    d=como('IModelDoc2',sw.OpenDoc6(f,2 if f.lower().endswith('asm') else 1,3 if solo else 1,'',0,0)[0]); ocultar(); sw.ActivateDoc3(d.GetTitle(),False,2,0); return d
def borrar_comps(doc,pat):
    L=[y for y in comps(doc) if re.search(pat,y.Name2)]; n=[y.Name2 for y in L]
    if L: doc.ClearSelection2(True); [y.Select4(True,None,False) for y in L]; assert doc.Extension.DeleteSelection2(0),n
    return n
def nombres_ecs(doc): e=como('IEquationMgr',doc.GetEquationMgr()); return [e.Equation(i) for i in range(e.GetCount())]
def sup_en(doc,cfg,objs,estado):
    """estado: 0 suprime, 1 activa; solo en la configuración cfg."""
    for o in objs: assert o.SetSuppression2(estado,2,cfg),(cfg,o.Name)
print('agarres listo',os.path.basename(FI),os.path.basename(FS),fA[-40:])
