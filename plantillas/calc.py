"""calc.py — esqueleto estándar de las memorias de cálculo (Rev. 1, 07/12/2026).

Llena plantilla_memoria.tex y genera memoria.tex (y memoria.pdf si hay pdflatex):
  - \\VAR{clave}                         -> P['clave']
  - %% BEGIN:CLAVE ... %% END:CLAVE      -> B['CLAVE'] (filas o bloques generados)
  - %% OPC:CLAVE ... %% /OPC:CLAVE       -> se borra si INCLUIR['CLAVE'] es False
  - SUPUESTOS                            -> registro (tabla), lista de la portada y
                                            recuadro "CONTIENE SUPUESTOS A VERIFICAR"

Toda la aritmética de la memoria se hace acá (no a mano) y este script se
conserva junto con la memoria.

Uso:  python3 calc.py
"""
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
PLANTILLA = HERE / "plantilla_memoria.tex"
SALIDA = HERE / "memoria.tex"

# Separador decimal de la memoria: "," (estilo actual) o "."
SEP_DECIMAL = ","

P, B = {}, {}

# Secciones opcionales: False = se borran de la memoria generada
INCLUIR = dict(RESUMEN_PORTADA=True, FATIGA=False, FEA=False, COSTOS=False,
               DESCARTES=True, REFERENCIAS=False)


# ------------------------------------------------------------------ formato
def fm(x, d=2):
    """Número con separador decimal elegido y espacio fino de miles."""
    s = f"{x:,.{d}f}".replace(",", "\u2009")
    if SEP_DECIMAL == ",":
        s = s.replace(".", "{,}")
    return s.replace("\u2009", "\\,")


def pct(u, d=0):
    """Aprovechamiento con color: > 90 % ámbar, > 100 % rojo."""
    v = fm(u * 100, d)
    if u > 1:
        return f"\\usobad{{{v}}}"
    if u > 0.9:
        return f"\\usowarn{{{v}}}"
    return f"{v}\\,\\%"


def estado(u):
    return "\\cumple" if u <= 1 else "\\nocumple"


def fila(*c):
    return " & ".join(str(x) for x in c) + "\\\\"


def coords(xs, ys):
    return " ".join(f"({x:.6g},{y:.6g})" for x, y in zip(xs, ys))


# ------------------------------------------------------------------ 0. documento
P.update(
    titulo="Título de la memoria",
    subtitulo="Subtítulo / equipo",
    titulo_corto="Título corto",
    rev="0",
    fecha="7 de diciembre de 2026",
    norma_base="CIRSOC 301-2018",
    normas_compl="AISC 360-22, IRAM-IAS U 500-503:2012",
    origen_cargas="Modelo RISA-3D",
    origen_geometria="STEP del CAD (archivo y fecha)",
    scripts="\\texttt{calc.py}",
    objeto="Esta memoria verifica ...",
    fuera_alcance="...",
    criterio_combinaciones="Las combinaciones se arman según ...",
    caso_A="Alternativa A",
    caso_B="Alternativa B",
    desarrollo_verificaciones="",   # más bandas \\chequeo, una por modo de falla
    modo_1="Flexión de la viga",
    combinacion_1="RISA · LC I-1",
    ref_Mmax="Estática",
    factores="Esfuerzos del modelo estructural tal como salen del reporte; resistencia con su \\(\\phi\\).",
    norma_seccion="CIRSOC 301-2018, cap.~F",
    adoptado="el tubo 200×200×8",
    criterio_adopcion="es el menor con aprovechamiento menor a 75\\,\\%",
    recomendacion="...",
)
B["CASOS"] = [fila("Caso A", P["caso_A"]), fila("Caso B", P["caso_B"])]
B["REVISIONES"] = [fila("0", P["fecha"], "Emisión.")]
B["INTERPRETACIONES"] = ["\\item Ninguna."]   # o ["\\item I-01: ... — Decisión interna D-NN."]

# ------------------------------------------------------------------ supuestos
# estado: "a verificar" | "a definir" | "cerrado"
SUPUESTOS = [
    dict(id="S1", dato="Coeficiente de rozamiento", valor="\\(\\mu=0{,}14\\)",
         fuente="Estimado, sin ensayo", impacto="Deslizamiento de la unión",
         estado="a verificar"),
]
abiertos = [s for s in SUPUESTOS if s["estado"] != "cerrado"]
B["FLAG_SUPUESTOS"] = ["\\supuestostrue" if abiertos else "\\supuestosfalse"]
B["LISTA_SUPUESTOS"] = ["; ".join(f"{s['id']} {s['dato'].lower()}" for s in abiertos) + "."]
B["TABLA_SUPUESTOS"] = [fila(s["id"], s["dato"], s["valor"], s["fuente"], s["impacto"], s["estado"])
                        for s in SUPUESTOS]

# ------------------------------------------------------------------ 1. datos de entrada
L, a, Pk = 6.0, 2.4, 30.0           # m, m, kN
S, fy, fu, phi = 361.9e3, 235.0, 370.0, 0.9   # mm3, MPa, MPa, -
B["TABLA_DATOS"] = [
    fila("Acero de la estructura (F-24)", f"\\(f_y={fm(fy,0)}\\MPa\\), \\(f_u={fm(fu,0)}\\MPa\\)",
         "IRAM-IAS U 500-503 tabla 1"),
    fila("Luz de cálculo", f"\\(L={fm(L,1)}\\m\\)", "Modelo estructural (RISA)"),
    fila("Carga de diseño", f"\\(P={fm(Pk,1)}\\kN\\)", "Modelo estructural (RISA), LC I-1"),
    fila("Coeficiente de rozamiento", "\\(\\mu=0{,}14\\)\\supu{S1}", "Supuesto S1"),
]

# ------------------------------------------------------------------ 2. cálculo
Mmax = Pk * a * (L - a) / L              # kN·m
sigma = Mmax * 1e6 / S                   # MPa  (kN·m -> N·mm: ×1e6)
u = sigma / (phi * fy)

# chequeo de orden de magnitud / coherencia física
assert 0 < sigma < 1000, "tensión fuera de rango físico"

P.update(P=fm(Pk, 1), a=fm(a, 1), L=fm(L, 1), Mmax=fm(Mmax, 1),
         S=fm(S / 1e3, 1) + "\\cdot10^3", sigma=fm(sigma, 1),
         phify=fm(phi * fy, 1), uso=fm(u * 100, 0),
         demanda_1=f"\\sigma={fm(sigma,1)}\\MPa", capacidad_1=f"\\phi f_y={fm(phi*fy,1)}\\MPa",
         dcr_1=fm(u, 2))
B["PLOT_MOMENTO"] = [
    f"\\addplot[thick,union,fill=union!15] coordinates {{(0,0) ({a},{Mmax:.2f}) ({L},0)}} \\closedcycle;",
    f"\\node[font=\\scriptsize,anchor=north west] at (axis cs:{a},{Mmax:.2f}) {{\\(M_{{max}}={fm(Mmax,1)}\\)}};",
]
B["RESUMEN_PORTADA"] = [fila("Viga, flexión", pct(u), estado(u))]
B["TABLA_RESUMEN"] = [fila(P["modo_1"], P["combinacion_1"], f"\\({P['demanda_1']}\\)",
                           f"\\({P['capacidad_1']}\\)", P["dcr_1"], estado(u))]
B["TABLA_DESCARTES"] = [fila("Tubo 150×150×8", "Aprovechamiento 85\\,\\%, sobre el criterio de 75\\,\\%")]
B["SCRIPTS"] = ["\\item \\texttt{calc.py}: datos, cálculo y llenado de esta memoria."]
B["PENDIENTES"] = ["\\item Cerrar los supuestos del registro (sección~\\ref{sec:sup})."]

# ------------------------------------------------------------------ 3. llenado
tex = PLANTILLA.read_text(encoding="utf-8")

for k, inc in INCLUIR.items():
    if not inc:
        tex = re.sub(rf"%% OPC:{k}\n.*?%% /OPC:{k}\n", "", tex, flags=re.S)

for k, rows in B.items():
    pat = re.compile(rf"(%% BEGIN:{k}\n).*?(%% END:{k})", re.S)
    tex = pat.sub(lambda m: m.group(1) + "\n".join(rows) + ("\n" if rows else "") + m.group(2), tex)

tex = re.sub(r"\\VAR\{(\w+)\}", lambda m: str(P.get(m.group(1), m.group(0))), tex)

cuerpo = tex.split("\\begin{document}")[1]
faltan = sorted(set(re.findall(r"\\VAR\{(\w+)\}", cuerpo)))
if faltan:
    print("Campos sin llenar:", ", ".join(faltan))

SALIDA.write_text(tex, encoding="utf-8")
for _ in range(2):
    subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", SALIDA.name],
                   cwd=HERE, stdout=subprocess.DEVNULL)
print("OK ->", SALIDA)
