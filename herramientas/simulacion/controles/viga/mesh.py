"""Malla de la viga (Gmsh, tetraedros de 10 nodos) para Code_Aster y CalculiX.

Los tetraedros de 4 nodos son demasiado rígidos en flexión: no se usan.
Grupos: BEAM (volumen), FIXED (cara x = 0), TIP (cara x = L).
"""
import json

import gmsh

p = json.load(open("params.json"))
L, b, h = p["length_m"], p["width_m"], p["height_m"]
eps = 1e-6 * L

gmsh.initialize(["", "-v", "0"])
vol = gmsh.model.occ.addBox(0, 0, 0, L, b, h)
gmsh.model.occ.synchronize()
# Caras por posición: el número de entidad depende de cómo OCC arme la caja.
for name, x in (("FIXED", 0.0), ("TIP", L)):
    faces = gmsh.model.getEntitiesInBoundingBox(x - eps, -eps, -eps, x + eps, b + eps, h + eps, 2)
    assert len(faces) == 1, faces
    gmsh.model.addPhysicalGroup(2, [faces[0][1]], name=name)
gmsh.model.addPhysicalGroup(3, [vol], name="BEAM")
gmsh.option.setNumber("Mesh.MeshSizeMax", p["mesh_size_m"])
gmsh.option.setNumber("Mesh.ElementOrder", 2)
gmsh.model.mesh.generate(3)
gmsh.write("beam.med")
gmsh.write("beam.msh")
gmsh.option.setNumber("Mesh.SaveGroupsOfNodes", 1)
gmsh.write("beam_gmsh.inp")
gmsh.finalize()

# CalculiX rechaza los triángulos de las caras: quedan solo sólidos y grupos de nodos.
blocks = []
for line in open("beam_gmsh.inp"):
    if not blocks or (line.startswith("*") and not line.startswith("**")):
        blocks.append([])
    blocks[-1].append(line)


def keep(block):
    head = block[0].upper().replace(" ", "")
    if head.startswith("*ELEMENT,"):
        return "TYPE=C3D" in head
    return not head.startswith(("*ELSET,ELSET=FIXED", "*ELSET,ELSET=TIP"))


mesh = "".join("".join(b) for b in blocks if keep(b))
open("beam_ccx.inp", "w").write(mesh + f"""
*MATERIAL, NAME=STEEL
*ELASTIC
{p['E_Pa']}, {p['nu']}
*DENSITY
{p['density_kg_m3']}
*SOLID SECTION, ELSET=BEAM, MATERIAL=STEEL
*STEP
*STATIC
*BOUNDARY
FIXED, 1, 3
*DLOAD
BEAM, GRAV, {p['g_m_s2']}, 0., 0., -1.
*NODE FILE
U, RF
*EL FILE
S
*NODE PRINT, NSET=TIP
U
*END STEP
""")
