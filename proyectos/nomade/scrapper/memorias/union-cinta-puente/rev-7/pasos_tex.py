"""Pasos de cálculo en LaTeX para la memoria (formato C, ESTANDAR-MEMORIA.md §2): título, una línea llana,
ecuación en bloque (fórmula general → valores → resultado enmarcado) y referencia."""


def L(x, d=1):
    """Número con coma decimal para LaTeX."""
    s = f'{x:,.{d}f}' if abs(x) >= 10000 else f'{x:.{d}f}'
    return s.replace(',', '\\,').replace('.', '{,}')


def paso(t, e, *filas, ref=''):
    """t: título; e: qué se calcula y para qué (una línea); filas: renglones de un aligned (con &=); ref: norma y cláusula."""
    return dict(t=t, e=e, q=list(filas), r=ref)


def risa(v, w, run):
    """Esfuerzos de RISA de la combinación que gobierna (v en N y N·mm; w = (corrida, barra, estación, LC))."""
    return dict(N=v[0] / 1e3, Vy=v[1] / 1e3, Vz=v[2] / 1e3, T=v[3] / 1e6, My=v[4] / 1e6, Mz=v[5] / 1e6,
                barra=w[1], est=w[2], lc=w[3], corrida=w[0].replace('_', ' '), run=run)

MPa, N_, Nmm, mm, mm2, mm3, mm4, kN = (r'\,\mathrm{MPa}', r'\,\mathrm{N}', r'\,\mathrm{N\,mm}', r'\,\mathrm{mm}',
                                     r'\,\mathrm{mm^2}', r'\,\mathrm{mm^3}', r'\,\mathrm{mm^4}', r'\,\mathrm{kN}')


def B(x, d=1, u=MPa):
    """Resultado enmarcado."""
    return r'\boxed{%s%s}' % (L(x, d), u)
