"""STEP simplificado del clip VA 105/36/13 para el CAD (5 cuerpos). Cotas de la ficha: base 45×71×20, tapa 74×60, C 36, W 48, goma 13, M16; el resto, a escala de su dibujo.

Origen: centro del borde de la base que mira al ala, sobre la cara del asiento. +X se aleja del ala, +Z hacia arriba.
"""
from pathlib import Path
from OCP.gp import gp_Pnt, gp_Vec, gp_Ax2, gp_Dir
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism, BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs, STEPControl_Reader
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

def prisma(pts, v):
    w = BRepBuilderAPI_MakePolygon()
    for p in pts: w.Add(gp_Pnt(*map(float, p)))
    w.Close(); return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(w.Wire()).Face(), gp_Vec(*map(float, v))).Shape()
cil = lambda d, z0, z1: BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(XB, 0, z0), gp_Dir(0, 0, 1)), d/2, z1 - z0).Shape()
XB = 16.6       # eje del M16 desde el borde de la base, a escala de la ficha (48 desde la nariz)
s = lambda perfil, b: prisma([(x - 42.5, -b/2, z) for x, z in perfil], (0, b, 0))      # perfiles con x desde el eje del poste, como en plano.py
base = prisma([(0, -4.5, 0), (0, 30, 0), (4, 35.5, 0), (45, 35.5, 0), (45, -35.5, 0), (19, -35.5, 0)], (0, 0, 20))
tapa = s([(11.3, 28.2), (35.5, 28.2), (36, 2), (41.5, 2), (42, 20), (85.3, 20), (85.3, 27.4), (44.3, 27.4), (36.5, 36), (11.3, 36)], 60)      # 11.3 a 85.3: los 74 de la ficha; la pestaña entra en la luz de 7
goma = s([(14.3, 15.2), (27.2, 15.2), (27.2, 28.2), (14.3, 28.2)], 40)
tapa = BRepAlgoAPI_Cut(tapa, cil(18, 0, 60)).Shape(); base = BRepAlgoAPI_Cut(base, cil(18, 0, 60)).Shape()
bulon = cil(16, 2, 48)
tuerca = BRepAlgoAPI_Cut(BRepAlgoAPI_Fuse(cil(30, 27.4, 32.5), cil(27, 32.5, 45.3)).Shape(), bulon).Shape()      # arandela y tuerca
w = STEPControl_Writer(); vol = []
for q in (base, tapa, goma, bulon, tuerca):
    w.Transfer(q, STEPControl_AsIs); g = GProp_GProps(); BRepGProp.VolumeProperties_s(q, g); vol.append(g.Mass()); assert vol[-1] > 0
f = Path(__file__).with_name('clip-va105-36-13-simplificado.step'); w.Write(str(f))
m = (sum(vol) - vol[2])*7.85e-6; print([round(v) for v in vol], f'acero {m:.3f} kg (ficha: 0.735 con goma)')
