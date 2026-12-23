from PIL import Image,ImageDraw,ImageFont
import json,math
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
AZ,VE,NE,NA=(18,87,184),(10,104,54),(40,44,48),(200,90,10)
def rot(im,j,k,txt,num,c,pos,fs=30):
    d=ImageDraw.Draw(im); W,H=im.size; m=json.load(open(f'r/{j}.json'))[k]; p=(m[0]*W,m[1]*H); f=F(fs)
    tw=d.textlength(txt,font=f); x,y=pos; h=fs*1.9; r=h*.62
    d.line([(x+tw/2+h/2,y),p],fill='white',width=9); d.line([(x+tw/2+h/2,y),p],fill=c,width=5)
    d.ellipse([p[0]-10,p[1]-10,p[0]+10,p[1]+10],fill=c,outline='white',width=3)
    d.rounded_rectangle([x,y-h/2,x+tw+h*1.45,y+h/2],h/2,fill='white',outline=c,width=4)
    d.text((x+h*1.05,y),txt,font=f,fill=c,anchor='lm'); d.ellipse([x-r*.35,y-r,x+r*1.65,y+r],fill=c,outline='white',width=4)
    d.text((x+r*.65,y),str(num),font=F(fs+4),fill='white',anchor='mm')
def tit(im,t,s):
    o=Image.new('RGB',(im.width,im.height+110),'white'); o.paste(im,(0,0)); d=ImageDraw.Draw(o); d.text((36,im.height+38),t,font=F(34),fill=NE,anchor='lm'); d.text((36,im.height+82),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25),fill=(90,95,100),anchor='lm'); return o
def flecha(d,a,b,c,w=12):
    t=math.atan2(b[1]-a[1],b[0]-a[0]); e=(b[0]-34*math.cos(t),b[1]-34*math.sin(t))
    for cc,ww,q in(('white',w+8,40),(c,w,32)):
        d.line([a,e],fill=cc,width=ww); d.polygon([(b[0]+(q-32)*math.cos(t),b[1]+(q-32)*math.sin(t)),(e[0]+q*.8*math.sin(t),e[1]-q*.8*math.cos(t)),(e[0]-q*.8*math.sin(t),e[1]+q*.8*math.cos(t))],fill=cc)
g=Image.open('r/general.png').convert('RGB'); rot(g,'general','cil','Cilindro hidráulico, uno por lado',1,AZ,(1130,90)); g=tit(g,'Dónde va','Los dos cilindros unen el transportador inclinado (gris) con el carro que lo sostiene (amarillo).'); g.save('r/1.png')
a=Image.open('r/atras.png').convert('RGB')
rot(a,'atras','cil2','Cilindros, uno por lado',1,AZ,(1180,60)); rot(a,'atras','blo','Bloqueo (opcional)',2,NE,(40,600)); rot(a,'atras','mang','Mangueras',3,NE,(1240,330)); rot(a,'atras','bomba','Bomba de mano',4,VE,(1420,880))
a=tit(a,'Cómo se conecta','Una sola bomba de mano mueve los dos cilindros a la vez, en los dos sentidos.'); a.save('r/2.png')
o=Image.new('RGB',(2040,1200),'white'); d=ImageDraw.Draw(o)
for i,(n,t,s) in enumerate([('l1','Vástago adentro','La punta del transportador sube'),('l2','Vástago afuera','La punta del transportador baja')]):
    im=Image.open(f'r/{n}.png').convert('RGB').resize((1010,1010)); m=json.load(open(f'r/{n}.json')); q=json.load(open('r/l1.json'))
    x0=i*1030; o.paste(im,(x0,0)); r=(m['red'][0]*1010+x0,m['red'][1]*1010); c=(m['cil'][0]*1010+x0,m['cil'][1]*1010)
    t_=math.atan2(c[1]-r[1],c[0]-r[0]); u=(math.cos(t_),math.sin(t_)); nn=(u[1],-u[0]); base=(r[0]+nn[0]*105,r[1]+nn[1]*105); fin=(base[0]+u[0]*150,base[1]+u[1]*150)
    flecha(d,*( (base,fin) if i==0 else (fin,base)),NA)
    d.text((x0+20,1052),t,font=F(36),fill=NE,anchor='lm'); d.text((x0+20,1100),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',27),fill=(90,95,100),anchor='lm')
d.text((20,1165),'Se regula solo durante el montaje. El cilindro siempre trabaja a tracción.',font=F(27),fill=AZ,anchor='lm'); o.save('r/3.png')

P=[Image.open(f'r/{n}.png') for n in '123']; P[0].save('r/cilindros-uso.pdf',save_all=True,append_images=P[1:],resolution=150)
