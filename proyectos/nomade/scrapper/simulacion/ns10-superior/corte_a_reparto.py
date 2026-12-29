"""Cuanta fuerza de la barra cruza el corte A de cada chapa. Uso: python corte_a_reparto.py <r_malla.npz> <secciones.json> <malla.npz> x"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, comparar as K, re
C=K.C; F=C.F
for g,b in (('G9','PRATT'),('G5','CRUZH'),('G1','CRUZV')):
    q=np.zeros(C.N); a=6*C.ORD.index(b); u=np.array(C.SEC[b]['normal'],float); q[a:a+3]=u*1000
    Nn,Mi,Mo,_,s=C.corte((g,'A'),q); print(g,'N en el corte / carga axil %.3f'%(Nn/1000),'ancho',round(np.ptp(s)*len(s)/(len(s)-1),1),'Mi',round(Mi/1000,2),'Mo',round(Mo/1000,3))
E=F.estados('V26_Tensores'); C.ND.ALMA=C.ALMA
for (p,rf,lc) in (('IZQUIERDA',True,9),('RUEDA IZQ - CENTRO DERECHO',True,8)):
    d=[e[2] for e in E if e[0]==p and e[1]==rf][0]; C.nudos(E)
    for n in ('N525','N372'):
        q,_,_,sx=C.cargas(d,lc,n,'sin M'); Nn,Mi,Mo,_,_=C.corte(('G5','A'),q); a=6*C.ORD.index('CRUZH')
        print(p,lc,n,'FEA N %.1f kN Mi %.4f Mo %.4f'%(Nn/1e3,Mi/1e6,Mo/1e6),'barra',np.round(q[a:a+3]/1e3,1),'|F|',round(np.linalg.norm(q[a:a+3])/1e3,1))
