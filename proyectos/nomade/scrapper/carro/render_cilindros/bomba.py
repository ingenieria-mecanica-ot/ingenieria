# bomba de mano esquemática sobre el piso del contrapeso; 4 mangueras (A y B a cada cilindro)
bpy.context.view_layer.update()
PX,PZ=60.,-1450.
ok,loc,*_=S.ray_cast(bpy.context.evaluated_depsgraph_get(),W(PX,1150,PZ),Vector((0,0,-1)))
PY=loc[2]*1000-1216; print('piso bomba y',round(PY)); assert ok and 300<PY<1100
def blk(x0,x1,y0,y1,z0,z1,mt): return prisma([(PY+y0,PZ+z0),(PY+y1,PZ+z0),(PY+y1,PZ+z1),(PY+y0,PZ+z1)],PX+x0,PX+x1,mt)
P_=lambda x,y,z:W(PX+x,PY+y,PZ+z)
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
        cano([P_(-40+d*.6-(0 if sg>0 else 14),215,45),P_(-60+d,240,190),c3(PX-60+d,PY+420,-1240),c3(PX-60+d+0*sg,1440,-1215),c3(PX-60+d,y0+20,-1150),c3((PX+xs)/2,y0,-900),c3(xs,y0,-650),c3(xs,y0+5,-420),p+n*.16+Vector((0,0,.0)),p+n*.07,p],.009,'negro')
