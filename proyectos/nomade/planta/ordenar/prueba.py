import sys,importlib,os
sys.path+=[r"C:\ingenieria-carro\proyectos\nomade\scrapper\bulones-toolbox\ucp",r"C:\ingenieria-carro\proyectos\nomade\scrapper\cad-recorrido-motor-step\scripts"]
from rearmar_sistema import Sistema
sys.stdout.reconfigure(encoding='utf-8'); m=importlib.import_module(sys.argv[1]); R=Sistema(m); R.arbol(); R.mapa_csv(os.path.join(os.path.dirname(m.SAL),m.COD+'-mapa-nombres.csv'))
