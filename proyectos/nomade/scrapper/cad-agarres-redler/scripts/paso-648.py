t=time.time(); va=busc(r'vastago-1$'); an3=busc('Anclaje 4xM20-3$'); e6=busc('EN6-2$')
def cerca(y,mg=14):
    b=cj(y); return [z for z in TODO if z is not y and z.GetBodies2(0) and (lambda c: all(c[i]<b[i+3]+mg and c[i+3]>b[i]-mg for i in range(3)))(cj(z)) and not re.search('741[246]|471|EN2-1|EN2[01]-1|EN1[89]-|EP[12]-|EN7-',z.Name2)]
LUZ={}
for L_ in (539,555,575,595,615,639):
    print('##',pos_(L_)); r={}
    r['supl-EN1']=dmin(e21,en1)[0][0]; r['rama-diagonal']=dmin(e20,di)[0][0]
    if L_ in (539,639):
        for pz,y in (('rama inf',e20),('supl inf',e21),('EN2',busc('EN2-1$')),('rama sup',e18),('supl sup',e19),('EN7',e7)):
            for z in cerca(y,8): d=dmin(y,z)[0][0]; d<14 and r.__setitem__(pz+' | '+N(z).split('/')[-1][-34:],d)
        r['choques']={k[:2]:v for k,v in choques2(K).items() if v>.5 and v!=1260.5 and re.search(r'EN\d|EP[12]|7412|7414|7416|471 - 40',str(k[:2]))}
    LUZ[L_]=r; print(r,round(time.time()-t))
