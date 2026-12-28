"""Arma index.html y lib/mallas.js del artefacto de la testera. Uso: python3 construir.py <carpeta con mallas.json>"""
import re, sys, json, os, importlib
from pathlib import Path
H = Path(__file__).resolve().parent; REV = H.parents[1] / 'memorias/testera-carro/rev-0'; sys.path[:0] = [str(REV), str(H)]
import planos as p
def num(o): os.environ['OPC'] = o; sys.modules.pop('numeros', None); return importlib.import_module('numeros')
A, B = num('A'), num('B'); n = A
c = (H.parent / 'carro-redler/index.html').read_text(encoding='utf-8')
css = re.search(r'<style>(.*?)</style>', c, re.S).group(1); css = css[:css.index('/* tablas y fichas */')]
logo = re.search(r'<img class="logo"[^>]*>', c).group(0); tema = [s for s in re.findall(r'<script>.*?</script>', c, re.S) if "getElementById('tema')" in s][0]
f = lambda x, d=1: f'{x:,.{d}f}'.replace(',', '\u202f').replace('.', ','); fl = lambda x, d=1: f(x, d).replace(',', '{,}')
def u(x, k): return (f(x / 1e3, 2) + ' kN·m') if k == 'kN·mm' else f(x, 2) if k == '–' else f(x, 1) + ' ' + k
ca, cb = {a[0]: a for a in A.CH}, {a[0]: a for a in B.CH}
nom = sorted({**cb, **ca}, key=lambda k: -max(x[k][5] for x in (ca, cb) if k in x))
def cel(x, k): return f'<td class="n">{u(x[k][2], x[k][4])}</td><td class="n"><span class="pill{" w" if x[k][5] > .9 else ""}">{f(x[k][5], 2)}</span></td>' if k in x else '<td>–</td><td>–</td>'
fil = ''.join(f'<tr><td>{k}</td><td class="n">{u((ca.get(k) or cb[k])[3], (ca.get(k) or cb[k])[4])}</td>{cel(ca, k)}{cel(cb, k)}</tr>' for k in nom)
KG = {k: v['kg'] for k, v in json.loads((Path(sys.argv[1], 'mallas.json') if len(sys.argv) > 1 else H / 'lib/mallas.js').read_text().replace('window.MALLAS=', '')).items()}
sm = lambda op, no: sum(v for k, v in KG.items() if k[:2] == op + '·' and not any(z in k for z in no))
solo = lambda x, y: f(max(a[5] for k, a in x.items() if k not in y), 2)
o = n.FT_['cubo']; b = (H / 'cuerpo.html').read_text(encoding='utf-8')
for k, v in dict(LOGO=logo, CONJA=p.conjunto('A'), CONJB=p.conjunto('B'), EJEA=p.eje('A'), EJEB=p.eje('B'), BRAZO=p.brazo(), SOP=p.soporte(), KGA=f(sm('A', ('Eje',)), 0), KGB=f(sm('B', ('Eje', 'Brida', 'Chaveta del red')), 0), KEA=f(KG['A·Eje']), KEB=f(KG['B·Eje']), FB=f(A.FB), FSAC=f(A.F_SAC, 0), LA=f(A.L10, 0), LB=f(B.L10, 0), UA=solo(ca, cb), UB=solo(cb, ca), **{a + o_: f(x[k][5], 2) for o_, x in (('A', ca), ('B', cb)) for a, k in (('FC', 'Eje: fatiga bajo el cubo de la rueda'), ('EX', 'Eje: caso extremo, rueda patinando'), ('R', 'Rodamiento 22213: vida (CMAA 4.8.2, clase F)'))}, RUEDA=p.rueda(), CAJA=p.caja(), TAPAS=p.tapas(), FILAS=fil, PN=fl(n.PN), CS=fl(n.CS, 3), PEQ=fl(n.PN * n.KW), PAD=fl(n.P_AD), SB=fl(o[1][0]), TT=fl(o[1][1]), SF=fl(o[0]), CR=fl(n.CR), L10=f(n.L10, 0), SCH=fl(n.S_CHR)).items(): b = b.replace(f'@@{k}@@', v)
assert '@@' not in b and max(a[5] for a in A.CH + B.CH) <= 1
(H / 'index.html').write_text(f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Testera del carro del redler</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans+Condensed:wght@600;700&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>{css}{(H / 'plano.css').read_text()}{(H / 'extra.css').read_text()}</style>
<script>window.MathJax={{svg:{{fontCache:'global'}}}};</script><script src="lib/tex-svg.js" async></script></head><body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><marker id="fl" viewBox="0 0 8 6" refX="8" refY="3" markerWidth="8" markerHeight="6" orient="auto-start-reverse"><path d="M0,0L8,3L0,6Z" fill="var(--accent)"/></marker></defs></svg>
{b}
<script src="lib/three.min.js"></script><script src="lib/OrbitControls.js"></script><script src="lib/mallas.js"></script><script src="lib/lentax.js"></script><script>{(H / 'visor.js').read_text()}</script>{tema}</body></html>''', encoding='utf-8')
if len(sys.argv) > 1:
    (H / 'lib/mallas.js').write_text('window.MALLAS=' + Path(sys.argv[1], 'mallas.json').read_text())
