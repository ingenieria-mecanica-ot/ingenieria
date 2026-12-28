"""Control del carro abierto desde G:, en solo lectura (corre dentro de repl.py; las copias locales, apartadas)."""
import shutil
LOC=[r'C:\ingenieria\carro-uniones-20261228\V_Actual',r'C:\ingenieria\carro-limites-20261228\V_Actual']; sw.CloseAllDocuments(True); sw.SetCurrentWorkingDirectory(GV+'\\'); mv_=[]
for x in LOC: os.rename(x,x+'_aparte'); mv_.append(x)
try:
    # carro desde G:, solo lectura, referencias en solo lectura
    sw.CloseAllDocuments(True); ro0=sw.GetUserPreferenceToggle(14); sw.SetUserPreferenceToggle(14,True)
    try:
        if os.path.exists(KD+r'\ctl-g.pkl'): os.remove(KD+r'\ctl-g.pkl')
        control(GV,KD+r'\ctl-g.pkl')
        N_=pickle.load(open(KD+r'\ctl-g.pkl','rb')); B_b=pickle.load(open(KD+r'\ctl-mecanismo.pkl','rb'))
        print('configuraciones',list(N_))
        for k in N_: print(k,'kg',round(B_b[k]['kg'],2),round(N_[k]['kg'],2),'choques iguales',B_b[k]['choques']==N_[k]['choques'],sum(N_[k]['choques'].values()),'err nuevos',set(N_[k]['err'])-set(B_b[k]['err']),'fijos',N_[k]['fijos'],'n',B_b[k]['n'],N_[k]['n'])
        print('rutas fuera de G:',sorted({c.GetPathName() for c in cs if not c.GetPathName().upper().startswith('G:')}))
        for CFa in TOPES:
            m.ShowConfiguration2(CFa); ocultar(); m.EditRebuild3(); print(CFa,'abre a',round(giro(),4),flush=True)
            for sg in (1,-1):
                tirar(24*sg,1.); tirar(1.2*sg,.01); m.EditRebuild3(); g_=giro(); lo,hi=TOPES[CFa][1:]; print('  extremo',round(g_,3),'dentro',lo-1e-3<=g_<=hi+1e-3,flush=True)
    finally:
        sw.CloseAllDocuments(True); sw.SetUserPreferenceToggle(14,ro0); print('preferencia',sw.GetUserPreferenceToggle(14),vis())
finally:
    sw.SetCurrentWorkingDirectory(KD+'\\')
    for x in mv_: os.rename(x+'_aparte',x)
    print('carpetas repuestas',[os.path.isdir(x) for x in LOC])
