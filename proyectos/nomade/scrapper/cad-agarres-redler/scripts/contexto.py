"""Rearma en una sesión nueva las funciones y rutas sueltas que se fueron definiendo en los pasos del REPL."""
import ast
def _toma(pasos, quiero):
    falta=set(quiero)
    for n in pasos:
        src=open(rf'C:\ingenieria\puente-clip-20261229\repl4\c{n}.py.hecho',encoding='utf-8').read()
        for nodo in ast.parse(src).body:
            nom={nodo.name} if isinstance(nodo,ast.FunctionDef) else {x.id for t in getattr(nodo,'targets',[]) for x in ast.walk(t) if isinstance(x,ast.Name)} if isinstance(nodo,ast.Assign) else set()
            if nom & set(quiero): exec(compile(ast.Module([nodo],[]),f'c{n}','exec'),globals()); falta-=nom
    print('sin encontrar',sorted(falta))
_toma((613,625,630,638,643,645,646,650,652,654,655,656,657,659),['CI','CS','EX','SAL_','STP','HO','control','cap','carro','pos_','arb','mal','largos','asm_','CR','cil','cx','nombres_ecs','sueltos','verk','h','bn'])
os.makedirs(STP,exist_ok=True); sw.SetUserPreferenceIntegerValue(75,214)
from PIL import Image
