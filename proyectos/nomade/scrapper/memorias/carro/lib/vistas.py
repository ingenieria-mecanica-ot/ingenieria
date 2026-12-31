"""Vista 3D de cada nudo y brida, recortada del STEP final del carro (30 dic 2026) con la misma caja que el STEP por nudo -> salida/<id>/vista.pdf"""
import sys, glob, pickle
from pathlib import Path
import numpy as np, geo, figuras
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.gp import gp_Pnt
FINAL = '/mnt/project-files/scrapper/carro/agarres-redler/cad/carro-cilindros-639.STEP'; NODOS = Path('/tmp/n24/nc'); SAL = Path(__file__).resolve().parents[1] / 'salida'


def caja(S):
    b = Bnd_Box(); [BRepBndLib.Add_s(s, b) for s in S]; return np.array(b.Get())


if __name__ == '__main__':
    S = geo.leer(FINAL); B = [caja([s]) for s in S]
    for n in sys.argv[1:] or [f'NC-{i:02d}' for i in range(1, 20)] + ['UC-01', 'UC-02', 'UC-03']:
        c = caja(geo.leer(glob.glob(str(NODOS / f'{n} *'))[0])) + np.array([-2, -2, -2, 2, 2, 2]); K = BRepPrimAPI_MakeBox(gp_Pnt(*map(float, c[:3])), gp_Pnt(*map(float, c[3:]))).Solid(); o = []
        for s, b in zip(S, B):
            if (b[:3] >= c[3:]).any() or (b[3:] <= c[:3]).any() or np.ptp(b.reshape(2, 3), axis=0).max() < 12: continue
            try: k = geo.clasificar(s)['k']
            except IndexError: k = 'otro'                       # sólido sin caras planas (torneado)
            dentro = (b[:3] >= c[:3]).all() and (b[3:] <= c[3:]).all(); o.append((k, s if dentro else BRepAlgoAPI_Common(s, K).Shape()))
        (SAL / n).mkdir(parents=True, exist_ok=True); figuras.vista(o, SAL / n / 'vista.pdf'); print(n, len(o), flush=True)
