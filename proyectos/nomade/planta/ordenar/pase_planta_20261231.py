import os,re,collections,sys,shutil,hashlib,time,csv,json
sys.path.insert(0,r'C:\ingenieria-carro\proyectos\nomade\scrapper\bulones-toolbox\ucp')
for f in ('ini_ag','comun','contexto','libre'): exec(open('C:/ingenieria/agarres-redler-20261230/guiones/'+f+'.py',encoding='utf-8').read(),globals())
sw.CloseAllDocuments(True); t0=time.time(); GG='G:\\Unidades compartidas\\Ingeniería\\Proyectos\\10-Frac-sand Silo\\'; PQ='C:\\ingenieria\\planta-20261230\\paquete\\'
RL=[r for r in csv.reader(open(r'C:\ingenieria\planta-20261230\lista-g-final.csv',encoding='utf-8-sig'))][1:]; MV=[r for r in RL if r[0] in('NUEVO','REEMPLAZA')]
MAPA={os.path.normcase(r[4]):GG+r[1] for r in RL}
def dep(p):
    x=sw.GetDocumentDependencies2(p,False,False,False) or (); return list(dict.fromkeys(x[1::2]))
RF={}; raros=collections.Counter()
for r in MV:
    if not r[4].lower().endswith(('.sldasm','.sldprt','.slddrw')): continue
    RF[r[1]]=dep(r[4])
    for d in RF[r[1]]:
        k='mapa' if os.path.normcase(d) in MAPA else 'G' if d.upper().startswith('G:') else 'toolbox' if d.lower().startswith('c:\\solidworks data') else 'OTRO'
        raros[k]+=1
        if k in('OTRO',): print('OTRO',r[1][-60:],'->',d[-130:])
        if k=='G' and not os.path.exists(d): print('G no existe',r[1][-60:],'->',d[-100:])
print(len(MV),'con refs',sum(bool(v) for v in RF.values()),raros,round(time.time()-t0))
from concurrent.futures import ThreadPoolExecutor
t0=time.time(); h=lambda p:hashlib.sha1(open(p,'rb').read()).hexdigest()
BE=[d for v in RF.values() for d in v if d.endswith('10.10.02.12 - Base de extractor (referencia).SLDPRT')][0]; print(BE,os.path.exists(BE))
rb='10.10 - Containers\\'+BE.split('10.10 - Containers\\')[1]; assert not os.path.exists(GG+rb)
MV2=MV+[['NUEVO',rb,str(os.path.getsize(BE)),h(BE),BE]]; MAPA[os.path.normcase(BE)]=GG+rb; RF[rb]=dep(BE); print('deps base',[x[-80:] for x in RF[rb]])
assert not os.path.exists(PQ)
def cp1(r): d=PQ+r[1]; os.makedirs(os.path.dirname(d),exist_ok=True); shutil.copy2(r[4],d); return h(d)==r[3]
with ThreadPoolExecutor(8) as e: print('paquete',sum(e.map(cp1,MV2)),'de',len(MV2),round(time.time()-t0))
kc=[r[1] for r in MV if r[1].endswith('Clip VA 105-36-13.SLDPRT')][0]
def ficha(p,ro=3):
    d=como('IModelDoc2',sw.OpenDoc6(p,1,ro,'',0,0)[0]); bs=como('IPartDoc',d).GetBodies2(0,False) or (); return d,(len(bs),sorted((como('IBody2',b).GetFaceCount(),round(como('IBody2',b).GetMassProperties(1)[3]*1e9,2)) for b in bs),errores(d),como('IPartDoc',d).GetMaterialPropertyName2(d.GetConfigurationNames()[0]))
d,a=ficha(PQ+kc,1); ocultar(); print('clip antes',a,[(x.Name,x.GetTypeName2()) for x in cp.operaciones(d)][-9:])
print('corta',d.Extension.BreakAllExternalFileReferences2(False)); d.EditRebuild3(); print('guarda',d.Save3(1,0,0)); sw.CloseAllDocuments(True)
d,b=ficha(PQ+kc); print('clip después',b==a,b if b!=a else ''); sw.CloseAllDocuments(True); print('deps clip',dep(PQ+kc),round(time.time()-t0))
t0=time.time()
d,b=ficha(PQ+kc); print('refs ext',d.Extension.ListExternalFileReferencesCount2() if hasattr(d.Extension,'ListExternalFileReferencesCount2') else d.Extension.ListExternalFileReferencesCount())
try: print('estado',d.Extension.ListExternalFileReferences(None,None,None,None,None,None,None))
except Exception as e: print(repr(e)[:200])
sw.CloseAllDocuments(True)
# vínculos a G: en el paquete
n=0; mal=[]
for r in MV2:
    p=PQ+r[1]
    for x in RF.get(r[1],[]):
        y=MAPA.get(os.path.normcase(x))
        if y and os.path.normcase(x)!=os.path.normcase(y):
            if sw.ReplaceReferencedDocument(p,x,y): n+=1
            else: mal.append((r[1][-60:],x[-60:]))
    if time.time()-t0>85: print('corte en',r[1]); break
print('cambiados',n,'mal',len(mal),mal[:4],round(time.time()-t0))
t0=time.time()
d,b=ficha(PQ+kc); s=d.Extension.ListExternalFileReferences(None,None,None,None,None,None,None); print('estado clip',[x for x in s if not (isinstance(x,tuple) and x and isinstance(x[0],str) and len(x[0])>25)][:6]); sw.CloseAllDocuments(True)
DS={r[1].lower() for r in MV2}; q_=collections.Counter()
for r in MV2:
    if not r[1].lower().endswith(('.sldasm','.sldprt','.slddrw')): continue
    for x in dep(PQ+r[1]):
        if x.lower().startswith('c:\\ingenieria') and r[1]!=kc: print('SIGUE EN C:',r[1][-70:],x[-90:])
        if x.upper().startswith('G:') and not (os.path.exists(x) or x[len(GG):].lower() in DS): q_[r[1][-50:]]+=1
print('G: heredadas sin archivo',dict(q_))
HF={r[1]:h(PQ+r[1]) for r in MV2}; json.dump(HF,open(r'C:\ingenieria\planta-20261230\paquete-sha1.json','w',encoding='utf-8'),ensure_ascii=False)
def pub(r):
    g=GG+r[1]; os.makedirs(os.path.dirname(g),exist_ok=True)
    if r[0]=='NUEVO': assert not os.path.exists(g),g
    shutil.copyfile(PQ+r[1],g); return h(g)==HF[r[1]]
PR=[r for r in MV2 if r[1].startswith('10.08 - Elevador a Cangilones\\')]
with ThreadPoolExecutor(4) as e: print('PRUEBA elevador',sum(e.map(pub,PR)),'de',len(PR),round(time.time()-t0,1))
import numpy as np
L10={v.lower():k for k,v in MAPA.items()}
def foto(p,cfg=None,reb=False):
    t=time.time(); sw.CloseAllDocuments(True); a=sw.OpenDoc6(p,2,3,cfg or '',0,0); q=como('IModelDoc2',a[0]); ocultar(); ta=time.time()-t; q_a=como('IAssemblyDoc',q)
    if cfg!='Light Weight + SpeedPak': q_a.ResolveAllLightWeightComponents(False)
    if reb: q.EditRebuild3()
    X=[como('IComponent2',z) for z in q_a.GetComponents(False)]; P={}; R=set()
    for y in X:
        s=y.GetSuppression2()
        if s in(0,-1): continue
        tr=y.Transform2; P[y.Name2]=(os.path.basename(y.GetPathName()).lower(),y.ReferencedConfiguration,tuple(tr.ArrayData[:12]) if tr else None); R.add(y.GetPathName())
    return dict(cfg=q.ConfigurationManager.ActiveConfiguration.Name,abre=round(ta,1),P=P,R=R,fijos=[como('IComponent2',z).Name2 for z in q_a.GetComponents(True) if como('IComponent2',z).IsFixed()],err=errores(q),aviso=a[1:],vol=round(como('IMassProperty',q.Extension.CreateMassProperty()).Volume*1e3,2))
def comp(loc,g,cfg=None,reb=False):
    A=foto(loc,cfg,reb); B=foto(g,cfg,reb); sw.CloseAllDocuments(True); a,b=A['P'],B['P']
    mv=[k for k in a if k in b and a[k][2] and b[k][2] and max(abs(x-y) for x,y in zip(a[k][2],b[k][2]))>1e-6]; df=[k for k in a if k in b and a[k][:2]!=b[k][:2]]
    print('##',os.path.basename(g),B['cfg'],'piezas',len(a),len(b),'faltan',sorted(set(a)-set(b))[:3],'sobran',sorted(set(b)-set(a))[:3],'movidas',len(mv),mv[:2],'distintas',df[:2],'vol',A['vol'],B['vol'],'fix',A['fijos'][:3],B['fijos'][:3],'err',A['err'][:6],B['err'][:6],'abre',A['abre'],B['abre'],'aviso',B['aviso'],'desde C:',[x for x in B['R'] if x.lower().startswith('c:\\ingenieria')][:3],flush=True); return A,B
el='10.08 - Elevador a Cangilones\\'; ea=[r for r in PR if r[1].endswith('\\10.08 - Elevador a Cangilones.SLDASM')][0]
for c in ('Default','Light Weight'): comp(ea[4],GG+ea[1],c,True)
t0=time.time(); BKG='C:\\ingenieria\\respaldo-G-20261231-antes-planta\\'; SB={r[0]:r[1] for r in csv.reader(open(BKG+'sha1.csv',encoding='utf-8-sig'))}
dirs={os.path.dirname(GG+r[1]) for r in MV2 if r[0]=='REEMPLAZA'}; nl=[x for d in dirs for x in os.listdir(d) if x.startswith('~$') and os.path.getmtime(d+'\\'+x)>time.time()-86400*2]; print('~$ recientes',nl); assert not nl
RS=[r for r in MV2 if r not in PR]
with ThreadPoolExecutor(6) as e: cam=[r[1] for r,k in zip(RS,e.map(lambda r: r[0]=='NUEVO' or h(GG+r[1])==SB[r[1]],RS)) if not k]
print('cambiados en G: desde el respaldo',cam); assert not cam
HE=[]; FA=[]
def pub2(r):
    try:
        ok=pub(r)
    except Exception as x: ok=repr(x)[:150]
    (HE if ok is True else FA).append((r[0],r[1],ok))
for ext in (lambda p: not p.lower().endswith('.sldasm'),lambda p: p.lower().endswith('.sldasm')):
    with ThreadPoolExecutor(6) as e: list(e.map(pub2,[r for r in RS if ext(r[1])]))
    if FA: break
print('copiados',collections.Counter(x[0] for x in HE),'fallas',FA[:5],round(time.time()-t0))
