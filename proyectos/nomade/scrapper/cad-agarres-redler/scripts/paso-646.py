t=time.time(); dCt=next(m for m in mates_f(K) if m.Name=='Cilindros - tope 539 a 639'); dC=como('IDimension',como('IDisplayDimension',dCt.GetFirstDisplayDimension()).GetDimension2(0)); vC0=dC.SystemValue; print('cota tope',vC0*1000)
def pos_(L): r=dC.SetSystemValue3(L/1000,1,None); K.EditRebuild3(); return r,largos(),errores(K)
TODO=[y for y in map(lambda z:como('IComponent2',z),como('IAssemblyDoc',K).GetComponents(False)) if y.GetSuppression2()]
N=lambda y:'/'.join(re.sub('^10\\.04\\.0','',x) for x in y.Name2.split('/'))
print(len(TODO)); print(pos_(639))
for pt in ('EN20','EN18','EN19','EN21'):
    y=next(z for z in TODO if pt in z.Name2 and z.GetSuppression2()); b=cj(y); print(pt,b)
    print('  ',[N(z)[-46:] for z in TODO if z is not y and z.GetBodies2(0) and (lambda c: all(c[i]<b[i+3]+14 and c[i+3]>b[i]-14 for i in range(3)))(cj(z)) and not re.search('741[246]|471',z.Name2)])
print(round(time.time()-t))
