"""CT Móvil y CT Colectora ya ordenadas: cambian de 10.07 y 10.08 a 10.07.02 y 10.07.03 (Fede, 30 dic 2026)."""
import os
import re
ORIGEN = r"C:\ingenieria\planta-20261230\origen\Cintas\V_Actual"
SAL = r"C:\ingenieria\planta-20261230\salida\10.07 - Cintas\V_Actual"


def codigo(s: str) -> str:
    return re.sub(r"^10\.0([78])(?=[. ])", lambda m: {"7": "10.07.02", "8": "10.07.03"}[m[1]], s)


MAPA = {os.path.join(a, f): os.path.join(SAL, *map(codigo, os.path.relpath(os.path.join(a, f), ORIGEN).split(os.sep))) for a, _, x in os.walk(ORIGEN) for f in x if not f.startswith("~$")}
