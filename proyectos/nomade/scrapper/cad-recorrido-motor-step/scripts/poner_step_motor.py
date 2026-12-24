"""En REVISAR: los STEP con el motorreductor nuevo pasan a Conjuntos y sus versiones con el bloque viejo quedan aparte. Se puede repetir."""
import os
import shutil

P = r"C:\ingenieria\piloto-solidworks"
S = P + r"\REVISAR\4 - Para pasar a G"
NUEVO, C, V = P + r"\STEP-puente-motor", S + r"\Conjuntos", S + r"\Conjuntos con el bloque viejo"
os.makedirs(V, exist_ok=True)
for f in sorted(os.listdir(NUEVO)):
    if f == "10.03.01 - Medio Scrapper.STEP":          # no lleva la testera: no cambia
        continue
    if os.path.exists(os.path.join(C, f)) and not os.path.exists(os.path.join(V, f)):
        shutil.move(os.path.join(C, f), os.path.join(V, f))
    shutil.copy2(os.path.join(NUEVO, f), os.path.join(C, f))
print("en Conjuntos", len(os.listdir(C)), "| aparte, con el bloque viejo", len(os.listdir(V)))
