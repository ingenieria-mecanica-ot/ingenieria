sw.ActivateDoc3(p7.GetTitle(),False,2,0); poner(p7,'Espesor',15.875); como('IEquationMgr',p7.GetEquationMgr()).EvaluateAll(); p7.ForceRebuild3(False); print('EN7',nombres_ecs(p7)[0],caja(p7),errores(p7))
ls_=open(r'C:\ingenieria\agarres-redler-20261230\guiones\superior.py',encoding='utf-8').read().splitlines(); i=next(i for i,l in enumerate(ls_) if l.startswith('centros(S,c7')); r_=ls_[i:]; r_[0]=r_[0][r_[0].index('taladrar('):]
exec(compile('\n'.join(r_),'superior-b','exec'),globals()); print(cil(p7))
