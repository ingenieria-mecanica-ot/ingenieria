import numpy as np, pickle, itertools
import rutas, os
W=os.environ['V19_DIR']
Y=np.array([0,1.,0]);Z=np.array([0,0,1.])
def axes(NOD,MEM,m):
    x=NOD[MEM[m]['J']]-NOD[MEM[m]['I']]; L=np.linalg.norm(x); x=x/L
    if abs(abs(x@Y)-1)<1e-6:
        z=Z if x@Y>0 else -Z; y=np.cross(z,x)
    else:
        z=np.cross(x,Y); z/=np.linalg.norm(z); y=np.cross(z,x)
    return np.array([x,y,z]), L
def load(key): return pickle.load(open(f'{W}/geoE_{key}.pkl','rb'))
