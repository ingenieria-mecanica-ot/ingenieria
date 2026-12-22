"""Genera la memoria de los nudos J1 y J2 (NS-10) con lib/memnudo.py, con los pasos propios de estos nudos:
columna 80×80 (filete perimetral de 4·80), alma del riel cerca de su extremo (AISC 360-22 J10-3) y paredes del cordón
cerca de su extremo no reforzado (AISC 360-22 K1.4, 50 %).
Uso: python3 gen.py ../J1   |   python3 gen.py ../J2"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lib'))
import memnudo as MN
from memnudo import paso, al, fm

_perim, _alma, _cara, _pared, _dc, _Doc = MN.p_perim, MN.p_alma, MN.p_cara, MN.p_pared, MN.dem_cap, MN.Doc


def p_perim(r, g, cid):
    pas = _perim(r, g, cid)
    pas[0] = pas[0].replace(r'4\cdot 50', r'4\cdot 80')
    return pas


def p_alma(r, g, cid):
    pas = _alma(r, g, cid)
    if r['res'].get('fin'):
        pas[1] = (pas[1].replace(r'(5k + l_b)', r'(2{,}5k + l_b)').replace(r'(5\cdot23', r'(2{,}5\cdot23')
                  .replace('AISC 360-22 J10-2', 'AISC 360-22 J10-3 (a menos de $d$ del extremo del riel)'))
    return pas


def _con_fin(orig):
    def f(r, g, cid):
        x = r['res']
        if x.get('kfin', 1.0) >= 1.0:
            return orig(r, g, cid)
        pas = orig(dict(r, res=dict(x, dcr=x['dcr0'])), g, cid)
        pas.append(paso('Extremo no reforzado del cordón',
                        al(rf"l_{{end}} &= {fm(x['lend'],0)}\mm < B\,(1-\beta) = {fm(x['lreq'],1)}\mm",
                           rf"U &= \frac{{U'}}{{0{{,}}5}} = \frac{{{fm(x['dcr0'],3)}}}{{0{{,}}5}} = \boxed{{{fm(x['dcr'],3)}}}"),
                        'AISC 360-22 K1.4, ec.~K1-7', "$U'$: interacción del paso anterior. La conexión está más cerca del extremo que la distancia mínima: su resistencia se reduce al 50\\,\\%."))
        return pas
    return f


def dem_cap(cid, x):
    de, ca = _dc(cid, x)
    if x.get('kfin', 1.0) < 1.0 and 'Rn' in x:
        ca = f"{fm(x['Rn'] * x['kfin'] / 1e3, 1)} kN"
    return de, ca


_NOMEN = {}


class Doc(_Doc):
    def __init__(self, titulo, subtitulo, corto, rev='1', fecha='22 de diciembre de 2026'):
        super().__init__(titulo, subtitulo, corto, rev, fecha)

    def add(self, s):
        s = s.replace('0 & 22 dic 2026 & Emisión.', '0 & 22 dic 2026 & Emisión.')
        if 'Extremo no reforzado' in _NOMEN:            # solo J2: símbolos de K1.4 en la nomenclatura
            s = s.replace(r'$n$ & --- & Factor de seguridad global limpio', _NOMEN['Extremo no reforzado'] + r'$n$ & --- & Factor de seguridad global limpio')
        return super().add(s)


MN.p_perim, MN.p_alma, MN.dem_cap, MN.Doc = p_perim, p_alma, dem_cap, Doc
MN.p_cara, MN.p_pared = _con_fin(_cara), _con_fin(_pared)
MN.MODOS['filete_perim'] = (p_perim, 'N/mm')
MN.MODOS['pared'] = (MN.p_pared, '—')

if __name__ == '__main__':
    if Path(sys.argv[1]).resolve().name == 'J2':
        _NOMEN['Extremo no reforzado'] = (r"$l_{end}$ & mm & Distancia de la conexión al extremo no reforzado del cordón & CAD; AISC 360-22 K1.4\\" "\n"
                                          r"$B\,(1-\beta)$ & mm & Distancia mínima al extremo (K1-7) & AISC 360-22 K1.4\\" "\n")
    print(MN.generar(sys.argv[1]))
