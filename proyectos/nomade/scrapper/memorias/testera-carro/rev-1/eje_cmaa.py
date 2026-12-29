"""Eje de la testera: CMAA 70-2015 4.11.4 en todas las secciones (decide) y Shigley 11.ª como dato (Fede, 29 dic: 99.9 %, referencia 2.0 a fatiga y 1.5 a fluencia).
Fatiga con el par de placa, resistencia con la rueda patinando. Uso: python3 eje_cmaa.py"""
import sys, io, contextlib
from math import pi, sqrt
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rev-0'))
import numeros_tapas as nt
with contextlib.redirect_stdout(io.StringIO()): n = nt.corre()
SU, SY, SE, KC = n.SU, n.FY41, n.SE, n.KC
DD = dict(cubo=85., escalon=80., hombro=90., rodamiento=80., punta=50., cambio=50.)
NOM = dict(cubo='Bajo la rueda', escalon='Escalón Ø85 a Ø80', hombro='Collar', rodamiento='Hombro del rodamiento', punta='Chavetero del reductor', cambio='Escalón de la punta')
def corte(f, s, ext):      # kN, sin nu; el mayor corte a los costados de la sección
    q = max(f['R'], f['Nr']) / f['nu'] if ext else max(f['r'][0], f['r'][4])
    return f['fb'] if s in ('punta', 'cambio') else q
def kf(k, r, tor=False):   # Shigley ec. 6-32 a 6-36
    c = (.958, 1.83e-3, 1.43e-6, 4.11e-10) if tor else (1.24, 2.25e-3, 1.60e-6, 4.11e-10)
    return 1 + (k - 1) / (1 + (c[0] - c[1] * SU + c[2] * SU**2 - c[3] * SU**3) / sqrt(r))
def secciones():           # [(sección, usos CMAA: estático combinado, estático torsión+corte, fatiga combinada, fatiga torsión+corte; Shigley: fatiga, fluencia)]
    out = []
    for s, d in DD.items():
        A = pi * d * d / 4; kT, kS = n.KFAT[s]; tV = lambda f, e: 4 / 3 * corte(f, s, e) * 1e3 / A; u = [0] * 4; sh = [9e9, 9e9]
        a, b = (kT, kS) if s in ('cubo', 'rodamiento') else (kf(kT, 1.5), kf(kS, 1.5, True))      # 3.9 del aro calado ya es factor de fatiga
        ka = min(3.04 * SU**-.217, 1.); kb = 1.24 * d**-.107 if d <= 51 else 1.51 * d**-.157; se = ka * kb * .753 * min(.5 * SU, 700)
        for f in n.F:
            if not f['mot'] and s in ('punta', 'cambio'): continue      # la punta existe solo del lado del motor
            sb, tt, _ = n.tens(f, True)[s]; sb += f['H'] / f['nu'] * 1e3 / A if s not in ('punta', 'cambio') else 0
            u[0] = max(u[0], sqrt(sb**2 + 3 * tt**2) / (SU / 5)); u[1] = max(u[1], (tt + tV(f, True)) / (SU / 5 / sqrt(3)))
            sh[1] = min(sh[1], SY / sqrt((a * sb)**2 + 3 * (b * tt)**2))
        for f in n.C12:
            if not f['mot'] and s in ('punta', 'cambio'): continue
            sb, tt, _ = n.tens(f, False)[s]
            u[2] = max(u[2], sqrt((kT * sb)**2 + 3 * (kS * tt)**2) / (SE / KC))
            u[3] = max(u[3], (kS * tt + kT * tV(f, False)) / (SE / KC / sqrt(3)))      # KSV tomado igual al KT de flexión: SUPUESTO S-CR63
            sh[0] = min(sh[0], se / sqrt((a * sb)**2 + 3 * (b * tt)**2))      # todo alternado, ec. 7-6 con medios nulos
        out.append((NOM[s], u, sh))
    return out
if __name__ == '__main__':
    print(f'Su {SU:.0f}, Sy {SY:.0f} MPa; admisibles: estático {SU/5:.0f} y {SU/5/sqrt(3):.1f}, fatiga {SE/KC:.1f} y {SE/KC/sqrt(3):.1f} MPa')
    print('sección                      est.comb est.T+V fat.comb fat.T+V | Shigley fatiga fluencia')
    for a, u, sh in secciones(): print(f'{a:28} ' + ' '.join(f'{x:7.2f}' for x in u) + f' | {sh[0]:13.2f} {sh[1]:8.2f}')
