"""Piezas comunes del formato C de memoria (D-89, D-95, D-96; herramientas/calcbook/metodologia/ESTANDAR-MEMORIA.md).
Tomadas de herramientas/calcbook/formato-memoria/g8c.py (ejemplo de referencia) para usarlas en las memorias del scrapper.
Uso: from fc import fm, pc, CAB, paso, chequeo, al, portada, documento"""
import os, re, shutil, subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
PLANTILLA = REPO / "plantillas" / "plantilla_memoria.tex"


def fm(x, d=1):
    """Número con punto decimal y espacio fino de miles (normas §2.5)."""
    return f"{x:,.{d}f}".replace(",", r"\,")


def punto(t):
    """Pasa a punto la coma decimal escrita a mano; en los dibujos TikZ solo {,}, porque ahí la coma separa coordenadas."""
    out = []
    for i, q in enumerate(re.split(r"(\\begin\{tikzpicture\}.*?\\end\{tikzpicture\})", t.replace("{,}", "."), flags=re.S)):
        out.append(q if i % 2 else re.sub(r"(?<=\d),(?=\d)", ".", q))
    return "".join(out)


def pc(u):
    return fm(100 * u, 0) + r"\,\%"


CAB = r"""
% --- bloques del formato C
\usepackage{needspace}
\definecolor{banda}{HTML}{EEF4EF}
\newcommand{\okbox}{\fcolorbox{ok}{white}{\scriptsize\bfseries\textcolor{ok}{OK}}}
\newcommand{\nobox}{\fcolorbox{bad}{white}{\scriptsize\bfseries\textcolor{bad}{NO}}}
% \chequeo{título}{estado de carga}{demanda}{capacidad}{DCR}{estado}
\newcommand{\chequeo}[6]{\par\needspace{16\baselineskip}\bigskip\noindent
  {\setlength{\fboxsep}{6pt}\colorbox{banda}{\begin{minipage}{\dimexpr\linewidth-12pt}
  \begin{tabularx}{\linewidth}{@{}X l l c c@{}}
  {\large\bfseries #1} & {\scriptsize\color{black!60}Demanda} & {\scriptsize\color{black!60}Capacidad} & {\scriptsize\color{black!60}DCR} & \\[-1pt]
  {\footnotesize\itshape\color{black!65}#2} & {\small #3} & {\small #4} & \textbf{#5} & #6
  \end{tabularx}\end{minipage}}}\par\nopagebreak\medskip}
% \tema{subtítulo dentro de un chequeo}
\newcommand{\tema}[1]{\par\needspace{10\baselineskip}\medskip\noindent{\bfseries\color{black!85}#1}\par\vspace{-5pt}\noindent{\color{black!70}\rule{\linewidth}{0.5pt}}\par\nopagebreak}
% \paso{título}{explicación}{ecuación}{referencia}
\newcommand{\paso}[4]{\par\noindent\begin{minipage}{\linewidth}\textbf{\small #1}\par
  \ifx&#2&\else{\small\color{black!75}#2\par}\fi #3
  \ifx&#4&\else\hfill{\footnotesize\itshape\color{black!60}#4}\par\fi\end{minipage}\par\medskip}
% \pasofig{título}{explicación}{ecuación}{referencia}{figura}
\newcommand{\pasofig}[5]{\par\noindent\begin{minipage}{\linewidth}
  \begin{minipage}[t]{0.60\linewidth}\vspace{0pt}\textbf{\small #1}\par
  \ifx&#2&\else{\small\color{black!75}#2\par}\fi #3\end{minipage}\hfill
  \begin{minipage}[t]{0.37\linewidth}\vspace{2pt}\centering #5\end{minipage}\par
  \ifx&#4&\else\vspace{2pt}\hfill{\footnotesize\itshape\color{black!60}#4}\par\fi\end{minipage}\par\medskip}
\newcommand{\grupo}[1]{\multicolumn{3}{@{}l}{\small\bfseries #1}\\[-2pt]\cmidrule(r){1-3}}
"""


def al(*lineas):
    """Ecuación en bloque: fórmula general, valores, resultado (una línea cada uno)."""
    return (r"\par\vspace{3pt}\hspace*{1.4em}$\displaystyle\begin{aligned}" + "\\\\[2pt]\n".join(lineas)
            + r"\end{aligned}$\par\vspace{2pt}")


def paso(tit, eq, ref="", exp="", fig=None):
    if fig:
        return f"\\pasofig{{{tit}}}{{{exp}}}{{{eq}}}{{{ref}}}{{{fig}}}\n"
    return f"\\paso{{{tit}}}{{{exp}}}{{{eq}}}{{{ref}}}\n"


def chequeo(tit, estado, dem, cap, dcr):
    ok = r"\okbox" if dcr <= 1 else r"\nobox"
    return f"\\chequeo{{{tit}}}{{{estado}}}{{{dem}}}{{{cap}}}{{{fm(dcr, 2)}}}{{{ok}}}\n"


def portada(filas, gob, normas, calculo, supuestos):
    """filas: [(verificación, dcr)]; gob: índice de la que gobierna; normas: [(rótulo, texto)]."""
    tab = "".join(f"{(chr(92)+'textbf{'+f+'}') if i == gob else f} & {fm(d, 2)} & {chr(92)+'cumple' if d <= 1 else chr(92)+'nocumple'}\\\\\n"
                  for i, (f, d) in enumerate(filas))
    nor = "".join(f"{a} & {b}\\\\\n" for a, b in normas)
    sup = (r"""\fcolorbox{warn}{warn!8}{\begin{minipage}{0.88\linewidth}\small\raggedright
\textcolor{warn}{\textbf{CONTIENE SUPUESTOS A VERIFICAR}} (sección~\ref{sec:sup}): """ + supuestos + r"""
\end{minipage}}""") if supuestos else ""
    return r"""\begin{document}
\begin{titlepage}
\centering
\IfFileExists{marca/laurus-logo-sin-bajada.pdf}{\includegraphics[width=4.5cm]{marca/laurus-logo-sin-bajada.pdf}\\[0.6cm]}{\vspace*{2.0cm}}
{\color{grua}\rule{\linewidth}{3pt}}\\[10pt]
{\Huge\bfseries \TipoDoc}\\[6pt]
{\LARGE \Titulo}\\[4pt]
{\large \Subtitulo}\\[8pt]
{\color{grua}\rule{\linewidth}{3pt}}\\[1.0cm]
\small
\begin{tabular}{@{}p{8.2cm}cc@{}}\toprule
Verificación & DCR & Estado\\\midrule
""" + tab + r"""\bottomrule\end{tabular}\\[0.8cm]
\normalsize
\begin{tabular}{rl}
""" + nor + r"""Cálculo & \texttt{""" + calculo + r"""}\\
Elaboró & \Autor\\
Revisión & \Rev{} --- \FechaRev\\
\end{tabular}
\vfill
""" + sup + r"""
\end{titlepage}
\tableofcontents
\newpage
"""


def documento(carpeta, nombre, vals, porta, cuerpo):
    """Arma el .tex con el preámbulo de la plantilla de la oficina y compila dos veces. Devuelve (rc, errores, overfull)."""
    carpeta = Path(carpeta)
    pre = PLANTILLA.read_text(encoding="utf-8").split(r"\begin{document}")[0]
    for k, v in vals.items():
        pre = pre.replace(rf"\VAR{{{k}}}", punto(v))
    pre = re.sub(r"\\VAR\{\w+\}", "", pre)
    (carpeta / "marca").mkdir(exist_ok=True)
    shutil.copy(REPO / "plantillas/marca/laurus-logo-sin-bajada.pdf", carpeta / "marca")
    (carpeta / f"{nombre}.tex").write_text(pre + CAB + punto(porta + cuerpo) + "\\end{document}\n", encoding="utf-8")
    env = {**os.environ, "TEXINPUTS": f".:{REPO / 'plantillas'}:"}
    for _ in range(2):
        rc = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", f"{nombre}.tex"],
                            cwd=carpeta, env=env, stdout=subprocess.PIPE, text=True, errors="ignore")
    err = [l for l in rc.stdout.splitlines() if l.startswith("!")]
    ovf = rc.stdout.count("Overfull")
    return rc.returncode, err, ovf
