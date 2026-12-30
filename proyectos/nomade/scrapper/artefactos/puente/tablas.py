"""Regenera en index.html la pestaña de verificaciones con los resultados de la memoria vigente (rev-9). Uso: python tablas.py"""
import json, re
from pathlib import Path
H = Path(__file__).resolve().parent; M = H.parent.parent / 'memorias/union-cinta-puente/rev-9'
J = lambda f: json.loads((M / f).read_text(encoding='utf-8'))
AI = J('aisc.json'); K = {c['id']: c for c in J('checks.json')['checks']}; CL = J('clip.json')['checks']
for c in CL: K[c['id']] = c; AI[c['id']] = c if c['tipo'] != 'fatiga' else {}
ISO = {i: k['U'] for i, k in K.items() if i not in {c['id'] for c in CL if c['tipo'] != 'fatiga'}}      # control
for c in J('fatiga.json')['checks']: K[c['id']] = c; AI[c['id']] = dict(dcr=c['U'])                 # decide AISC Ap. 3 (D-UC6)
src = (M / 'build.py').read_text(encoding='utf-8')
ids = lambda n: re.findall(r"'([A-Z][\w]*)'", re.search(rf"^{n} = \[(.*?)\]", src, re.S | re.M).group(1))
FIJO, DESL = ids('FIJO'), ids('DESL') + [c['id'] for c in CL if c['id'] not in ('G8', 'CWf', 'CAf')] + ['CWf', 'CAf']
T = {'S15t': 'Bulones del fijo: tracción con palanca', 'S15bs': 'Chapa vertical ½″ del fijo: bloque de corte', 'S15g': 'Fijo: separación y bordes de los agujeros'}
n = lambda v, d=2: f'{v:.{d}f}'
pill = lambda u: '—' if u is None else f'<span class="pill p-{"ok" if u <= .9 else "warn" if u <= 1 else "bad"}">{n(u)}</span>'
def rige(i): return AI[i]['dcr'] if i in AI else 0
def fila(i):
    k = K.get(i, {}); rz = k.get('rz') or {}
    comb = k['comb'].split(' · ')[0] + ', caso I' if k.get('comb') else f"{rz['barra']}, LC {rz['lc']}, {rz['corrida'].replace('_', ' ')}" if rz.get('lc') else ''
    return f"<tr><td class=\"mono\">{i}</td><td>{re.sub(r'(?<=[0-9]),(?=[0-9])', '.', k.get('titulo') or T[i])}</td><td class=\"n\">{pill(AI[i]['dcr']) if i in AI else '—'}</td><td class=\"n\">{pill(ISO.get(i))}</td><td class=\"small\">{comb}</td></tr>"
def tabla(nom, L):
    L = sorted((i for i in L if i in AI or i == 'F9'), key=lambda i: -rige(i))
    return (f'<details open=""><summary><b>{nom}</b>: máximo {n(max(map(rige, L)))}</summary><div class="tbl"><table><tr><th>ID</th><th>Verificación</th><th>Uso AISC 360-22 (rige)</th>'
            '<th>Uso ISO 5049-1 (control)</th><th>Combinación</th></tr>' + ''.join(map(fila, L)) + '</table></div></details>')
if __name__ == '__main__':
    p = H / 'salida/index-puente.html'; s = p.read_text(encoding='utf-8'); a, b = '<!--TABLAS-->', '<!--/TABLAS-->'
    i, j = s.index(a) + len(a), s.index(b)
    p.write_text(s[:i] + tabla('Fijo (2)', FIJO) + tabla('Deslizante (20)', DESL) + s[j:], encoding='utf-8')
    print({q: max(rige(i) for i in L if i in AI or i in K) for q, L in (('fijo', FIJO), ('desl', DESL))})
