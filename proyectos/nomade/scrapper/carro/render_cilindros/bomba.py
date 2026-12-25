# bomba de mano esquemática en una plataforma lateral en ménsula del larguero (x +652 = cara exterior, y 740 = cara superior); 4 mangueras
PX,PY,PZ=845.,746.,-1060.
def blk(x0,x1,y0,y1,z0,z1,mt): return prisma([(PY+y0,PZ+z0),(PY+y1,PZ+z0),(PY+y1,PZ+z1),(PY+y0,PZ+z1)],PX+x0,PX+x1,mt)
P_=lambda x,y,z:W(PX+x,PY+y,PZ+z)
# plataforma 390 x 340: chapa, zócalo y dos ménsulas con pie de amigo
blk(-193,197,-6,0,-170,170,'carro')
blk(191,197,0,60,-170,170,'carro'); blk(-193,197,0,60,-170,-164,'carro'); blk(-193,197,0,60,164,170,'carro')
for z in(-150,150):
    blk(-193,197,-46,-6,z-20,z+20,'carro'); a,b=P_(180,-30,z),P_(-190,-330,z); cilx(a,b,.016,'carro')
    blk(-193,-185,-370,-6,z-35,z+35,'carro')
blk(-190,190,0,12,-120,120,'negro'); blk(-170,60,12,180,-95,95,'cil')
blk(70,150,12,120,-50,50,'acero'); cilx(P_(110,120,0),P_(110,210,0),.030,'acero')
cilx(P_(110,190,0),P_(330,620,0),.013,'negro'); cilx(P_(280,522,0),P_(340,640,0),.019,'cil')
blk(-60,20,180,235,-45,45,'acero'); cilx(P_(-20,235,0),P_(-50,330,0),.007,'acero'); cilx(P_(-48,325,0),P_(-55,350,0),.016,'negro')
cilx(P_(-110,180,0),P_(-110,250,0),.008,'acero'); cilx(P_(-110,290,-18),P_(-110,290,18),.045,'negro'); cilx(P_(-110,290,-20.5),P_(-110,290,20.5),.039,'esfera')
for sg,(pa,pb) in puertos:
    for k,p in enumerate((pa,pb)):
        d=(k*2-1)*22; y0=1505+(0 if sg>0 else 14)
        xs=560*sg+d
        c3=lambda x,y,z:W(x,y,z)
        n=(p-W(612.5*sg,*(TOR+u*(215+50*k)))).normalized()
        ini=[P_(-40+d*.6-(0 if sg>0 else 14),215,45),P_(-60+d,240,130)]; xa=690+d+(0 if sg>0 else 60)
        if sg>0: via=[(xa,1050,-880),(xa,1420,-820),(xa,1510,-700),(640+d,y0+10,-480)]
        else: via=[(xa,1050,-900),(xa,1430,-880),(620,y0+10,-850+d),(300,y0,-850+d),(-300,y0,-850+d),(xs,y0,-700),(xs,y0+5,-420)]
        cano(ini+[c3(*q) for q in via]+[p+n*.16,p+n*.07,p],.009,'negro')
