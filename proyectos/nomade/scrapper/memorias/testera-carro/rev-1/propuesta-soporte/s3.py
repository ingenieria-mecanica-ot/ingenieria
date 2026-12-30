import sys; sys.path.insert(0,'/tmp/rvu')
from sol import *
from ext import pandeo,holgura
M=modelo(6.35,'supl',yb0=72.,ybol=95.,ytop=118.); corre(M,'final')
print('holgura',holgura(M),'pandeo',min(pandeo(M,res(M['C'],k,e,d)[1],0) for nm,k,e,d in list(casos()) [3::21]))
