"""pasos.py — bloques "paso a paso" para las memorias (propuesta Rev. 0, 13/12/2026).

Genera el LaTeX de memoria-paso.sty desde Python, para que calc.py llene
B['RESUMEN'] y B['VERIFICACIONES'] sin escribir LaTeX a mano. Toda la
aritmética queda en Python; el texto solo muestra lo que se calculó.

Uso desde calc.py:
    from pasos import Verificacion, resumen
    v = Verificacion("Cordón de filete", combinacion="II-3", unidad="kN")
    v.paso("Área efectiva", r"A_w = 0{,}707\\,a\\,L", "0{,}707 \\cdot 6 \\cdot 160", Aw, "mm^2",
           ref="AISC 360-22 §J2.2a")
    v.cierre(demanda=Ru, capacidad=phiRn)
    B['VERIFICACIONES'] = v.tex();  B['RESUMEN'] = resumen([v, ...])

Ejecutado solo, arma y compila una demostración con valores ficticios.
"""
import os
import subprocess
from pathlib import Path

SEP_DECIMAL = ","


def fm(x, d=2):
    s = f"{x:,.{d}f}".replace(",", "\u2009")
    if SEP_DECIMAL == ",":
        s = s.replace(".", "{,}")
    return s.replace("\u2009", "\\,")


class Verificacion:
    def __init__(self, titulo, combinacion="", unidad=""):
        self.titulo, self.comb, self.unidad = titulo, combinacion, unidad
        self.pasos, self.dem, self.cap, self.fac = [], None, None, None

    def paso(self, titulo, general, sustitucion, valor, unidad, ref="", nota="", d=2):
        res = f"{fm(valor, d)}\\ \\mathrm{{{unidad}}}" if unidad else fm(valor, d)
        self.pasos.append((titulo, nota, general, sustitucion, res, ref))
        return valor

    def factores(self, risa_nu, sin_nu, resistencia, phi, d=1):
        """Desglose D-65/D-66: uso = RISA×ν / resistencia; FS global = resistencia / sin ν."""
        self.fac = (risa_nu, sin_nu, resistencia, phi, risa_nu / resistencia, resistencia / sin_nu, d)

    def cierre(self, demanda, capacidad):
        self.dem, self.cap = demanda, capacidad

    @property
    def uso(self):
        return self.dem / self.cap

    def estado(self):
        return "\\verifica" if self.uso <= 1 else "\\noverifica"

    def tex(self, d=1):
        u = self.unidad
        out = [f"\\begin{{verificacion}}{{{self.titulo}}}{{{fm(self.dem, d)} {u}}}"
               f"{{{fm(self.cap, d)} {u}}}{{{self.uso:.4f}}}{{{self.estado()}}}"]
        for t, n, g, s, r, ref in self.pasos:
            out.append(f"\\paso{{{t}}}{{{n}}}{{{g}}}{{{s}}}{{{r}}}{{{ref}}}")
        if self.fac:
            a, b, c, phi, uso, fs, dd = self.fac
            out.append(f"\\factores{{{fm(a, dd)}}}{{{fm(b, dd)}}}{{{fm(c, dd)}}}{{{phi}}}"
                       f"{{{fm(100 * uso, 0)}\\,\\%}}{{{fm(fs, 2)}}}")
        out.append("\\end{verificacion}")
        return "\n".join(out)


def resumen(vs, d=1):
    g = max(vs, key=lambda v: v.uso)
    filas = [f"\\filaresumen{{{v.titulo}}}{{{v.comb}}}{{{fm(v.dem, d)}}}{{{fm(v.cap, d)}}}"
             f"{{{v.unidad}}}{{{v.uso:.4f}}}{{{v.estado()}}}{{{'g' if v is g else ''}}}" for v in vs]
    return "\\begin{resumenverif}\n" + "\n".join(filas) + "\n\\end{resumenverif}"


# ------------------------------------------------------------------ demostración
def demo(salida):
    """Valores FICTICIOS: muestran el formato, no verifican ninguna pieza real."""
    N, b, t, L, a = 180.0, 150.0, 12.0, 160.0, 6.0         # kN, mm
    Fy, Fu, FEXX = 250.0, 400.0, 480.0                       # MPa
    nu = 1.33

    v1 = Verificacion("Chapa a tracción: fluencia", "II-3", "kN")
    Ag = v1.paso("Área bruta", r"A_g &= b\,t", r"150 \cdot 12", b * t, "mm^2", "Geometría")
    Rn1 = v1.paso("Resistencia nominal", r"R_n &= F_y\,A_g", rf"250 \cdot {fm(Ag, 0)} / 1000",
                  Fy * Ag / 1000, "kN", "AISC 360-22 §D2 (ejemplo)")
    phiRn1 = v1.paso("Resistencia de diseño", r"\phi R_n &= 0{,}90\,R_n", rf"0{{,}}90 \cdot {fm(Rn1, 1)}",
                     0.9 * Rn1, "kN", "AISC 360-22 §D2 (ejemplo)")
    v1.cierre(N, phiRn1)
    v1.factores(N, N / nu, Rn1, r"$\phi=0{,}90$")

    v2 = Verificacion("Cordón de filete", "II-3", "kN",)
    Aw = v2.paso("Área efectiva de garganta", r"A_{we} &= 0{,}707\,a\,(2L)",
                 r"0{,}707 \cdot 6 \cdot 2 \cdot 160", 0.707 * a * 2 * L, "mm^2",
                 "AISC 360-22 §J2.2a (ejemplo)", nota="Dos cordones longitudinales")
    Rn2 = v2.paso("Resistencia nominal", r"R_n &= 0{,}60\,F_{EXX}\,A_{we}",
                  rf"0{{,}}60 \cdot 480 \cdot {fm(Aw, 0)} / 1000", 0.6 * FEXX * Aw / 1000, "kN",
                  "AISC 360-22 §J2.4 (ejemplo)")
    phiRn2 = v2.paso("Resistencia de diseño", r"\phi R_n &= 0{,}75\,R_n", rf"0{{,}}75 \cdot {fm(Rn2, 1)}",
                     0.75 * Rn2, "kN", "AISC 360-22 §J2.4 (ejemplo)")
    v2.cierre(N, phiRn2)
    v2.factores(N, N / nu, Rn2, r"$\phi=0{,}75$")

    assert abs(Ag - 1800) < 1e-9 and abs(Aw - 1357.44) < 1e-6
    vs = [v1, v2]

    esquema = r"""\begin{tikzpicture}[scale=0.022]
  \fill[acero!25] (0,0) rectangle (160,150); \draw[thick] (0,0) rectangle (160,150);
  \fill[nueva!70] (0,-4) rectangle (160,0); \fill[nueva!70] (0,150) rectangle (160,154);
  \draw[|<->|] (0,-22) -- node[below]{\scriptsize $L=160$} (160,-22);
  \draw[|<->|] (-22,0) -- node[left]{\scriptsize $b=150$} (-22,150);
  \draw[-latex,very thick,bad] (160,75) -- (230,75) node[right]{\scriptsize $N$};
\end{tikzpicture}"""
    datos = (r"\begin{tabular}{@{}lrl@{}}\toprule Dato&Valor&Unidad\\\midrule"
             rf"$N$ (RISA $\times\nu$) & {fm(N, 1)} & kN\\ $b \times t$ & {fm(b, 0)} $\times$ {fm(t, 0)} & mm\\"
             rf"$L$, $a$ & {fm(L, 0)}, {fm(a, 0)} & mm\\ $F_y$ / $F_u$ & {fm(Fy, 0)} / {fm(Fu, 0)} & MPa\\"
             rf"$F_{{EXX}}$ & {fm(FEXX, 0)} & MPa\\ $\nu$ (caso II) & {fm(nu, 2)} & --\\\bottomrule\end{{tabular}}")

    tex = rf"""\documentclass[a4paper,10pt]{{article}}
\usepackage[spanish,es-nodecimaldot]{{babel}}\usepackage[T1]{{fontenc}}\usepackage{{lmodern}}
\usepackage[margin=18mm,top=28mm]{{geometry}}
\usepackage{{memoria-paso}}
\definecolor{{acero}}{{HTML}}{{5B6670}}\definecolor{{nueva}}{{HTML}}{{D85A30}}
\begin{{document}}
\rotulo{{Demostración de formato}}{{Memoria paso a paso — DEMO}}{{0}}{{13/12/2026}}{{Claude}}{{--}}
\begin{{center}}\fcolorbox{{warn}}{{warn!8}}{{\parbox{{0.95\linewidth}}{{\small\textbf{{DEMOSTRACIÓN DE FORMATO.}}
Valores ficticios y referencias de ejemplo sin cotejar: no verifica ninguna pieza real.}}}}\end{{center}}
\section*{{Resumen}}
{resumen(vs)}
\section*{{Datos de entrada y esquema}}
\datosyesquema{{{datos}}}{{{esquema}}}
\section*{{Verificaciones}}
{v1.tex()}
{v2.tex()}
\end{{document}}
"""
    salida.mkdir(parents=True, exist_ok=True)
    (salida / "demo-paso.tex").write_text(tex, encoding="utf-8")
    for _ in range(2):
        subprocess.run(["pdflatex", "-interaction=nonstopmode", "demo-paso.tex"], cwd=salida,
                       env={**os.environ, "TEXINPUTS": f".:{Path(__file__).parent}:"},
                       stdout=subprocess.DEVNULL)
    return salida / "demo-paso.pdf"


if __name__ == "__main__":
    print(demo(Path(__file__).parent / "salida-demo"))
