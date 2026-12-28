"""Sesión de SolidWorks persistente: ejecuta los c*.py que aparecen en su carpeta y deja la salida en .out. Se corre con correr_aparte.py."""
import os,sys,time,glob,traceback,io,contextlib
sys.path.insert(0,r'C:\ingenieria-carro\proyectos\nomade\scrapper\cad-limites-carro\scripts')
import crear_perfil as cp
from crear_perfil import como
sw,propio=cp.conectar()
D=os.path.dirname(os.path.abspath(__file__))
G=dict(cp=cp,como=como,sw=sw)
print('listo',flush=True)
while True:
    for f in sorted(glob.glob(D+r'\c*.py')):
        o=open(f[:-3]+'.out','w',encoding='utf-8',buffering=1); t=time.time()
        src=open(f,encoding='utf-8').read(); os.rename(f,f+'.hecho')
        with contextlib.redirect_stdout(o):
            try: exec(compile(src,f,'exec'),G)
            except SystemExit: print('EXIT')
            except Exception: traceback.print_exc(file=o)
        o.write(f'## fin {time.time()-t:.1f}s\n'); o.close()
        if G.get('SALIR'): sys.exit()
    time.sleep(.3)
