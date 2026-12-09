"""Llenado de plantillas/plantilla_memoria.tex (repo ingenieria) para las memorias V19.
Es el mismo mecanismo de plantillas/calc.py (\\VAR, BEGIN/END, OPC); el cuerpo propio de cada memoria
(desde 'Cargas' hasta antes de las secciones opcionales) reemplaza las secciones de ejemplo 'Cargas', 'Caso A' y 'Caso B'."""
import os, re, shutil, subprocess
from pathlib import Path

PLANT = Path(os.environ.get('PLANTILLAS', Path(__file__).resolve().parents[5] / 'plantillas'))
SEP = ','

def fm(x, d=2):
    s = f"{x:,.{d}f}".replace(",", "\u2009")
    if SEP == ",":
        s = s.replace(".", "{,}")
    return s.replace("\u2009", "\\,")

def pct(u, d=0):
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

def build(out_dir, nombre, P, B, BODY, INCLUIR, SUPUESTOS, extra_preamble=''):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    shutil.copy(PLANT / 'shigley-tikz.sty', out)
    (out / 'marca').mkdir(exist_ok=True); shutil.copy(PLANT / 'marca' / 'laurus-logo-sin-bajada.pdf', out / 'marca')   # logo de la portada
    tex = (PLANT / 'plantilla_memoria.tex').read_text(encoding='utf-8')
    a = tex.index('% =====================================================================\n\\section{Cargas}')
    b = tex.index('%% OPC:FATIGA')
    tex = tex[:a] + BODY + '\n' + tex[b:]
    if extra_preamble:
        tex = tex.replace('\\begin{document}', extra_preamble + '\n\\begin{document}', 1)
    abiertos = [s for s in SUPUESTOS if s['estado'] != 'cerrado']
    B.setdefault('FLAG_SUPUESTOS', ['\\supuestostrue' if abiertos else '\\supuestosfalse'])
    B.setdefault('LISTA_SUPUESTOS', ['; '.join(f"{s['id']} {s['dato'][0].lower()+s['dato'][1:]}" for s in abiertos) + '.'] if abiertos else [''])
    B.setdefault('TABLA_SUPUESTOS', [fila(s['id'], s['dato'], s['valor'], s['fuente'], s['impacto'], s['estado']) for s in SUPUESTOS] or [fila('—', 'Sin supuestos abiertos', '', '', '', '')])
    for k, inc in INCLUIR.items():
        if not inc:
            tex = re.sub(rf"%% OPC:{k}\n.*?%% /OPC:{k}\n", "", tex, flags=re.S)
    for k, rows in B.items():
        pat = re.compile(rf"(%% BEGIN:{k}\n).*?(%% END:{k})", re.S)
        tex = pat.sub(lambda m: m.group(1) + "\n".join(rows) + ("\n" if rows else "") + m.group(2), tex)
    tex = re.sub(r"\\VAR\{(\w+)\}", lambda m: str(P.get(m.group(1), m.group(0))), tex)
    faltan = sorted(set(re.findall(r"\\VAR\{(\w+)\}", tex.split('\\begin{document}')[1])))
    if faltan:
        print('Campos sin llenar:', faltan)
    f = out / f'{nombre}.tex'
    f.write_text(tex, encoding='utf-8')
    for _ in range(3):
        r = subprocess.run(['pdflatex', '-interaction=nonstopmode', '-halt-on-error', f.name], cwd=out,
                           capture_output=True, text=True, errors='replace')
    if r.returncode:
        print(r.stdout[-2500:])
        raise SystemExit('pdflatex falló')
    print('OK', out / f'{nombre}.pdf')
    return out / f'{nombre}.pdf'
