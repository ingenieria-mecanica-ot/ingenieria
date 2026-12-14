"""memoria.py — PROTOTIPO de memoria de cálculo HTML -> PDF (estilo "calc book"), marca Laurus.

Prueba de factibilidad, NO es una memoria de proyecto. Ver ../calcbook/analisis-calcbook.md.

Idea: cada verificación se declara una sola vez (fórmula simbólica en LaTeX, plantilla de
sustitución y función de cálculo). El motor:
  1. hace la aritmética en Python (nunca a mano),
  2. escribe fórmula -> valores con unidades -> resultado, con la referencia a la derecha,
  3. arma la tabla resumen (demanda, capacidad, uso, Verifica / No verifica),
  4. dibuja el esquema acotado (SVG) con los mismos datos de entrada,
  5. emite HTML; pdf.js lo imprime a PDF con Chromium (KaTeX local, sin internet).

Uso:  npm i  &&  python3 memoria.py  &&  node pdf.js salida/demo.html salida/demo.pdf
"""
import html
import math
import re
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
MARCA = HERE.parent.parent / "plantillas" / "marca" / "laurus-logo-sin-bajada.svg"
SEP_DECIMAL = ","  # coma en memorias (normas §2.5)


# ------------------------------------------------------------------ formato
def fm(x, d=2):
    """Número con separador de miles fino y coma decimal, en LaTeX."""
    if isinstance(x, str):
        return x
    s = f"{x:,.{d}f}".replace(",", "\\,")
    return s.replace(".", "{,}") if SEP_DECIMAL == "," else s


def q(x, u="", d=2):
    """Cantidad con unidad, en LaTeX."""
    return fm(x, d) + (f"\\,\\mathrm{{{u}}}" if u else "")


def txt(x, d=2):
    """Número para texto plano (tablas)."""
    return f"{x:,.{d}f}".replace(",", " ").replace(".", SEP_DECIMAL)


# ------------------------------------------------------------------ modelo
class Memoria:
    def __init__(self, **meta):
        self.meta = meta
        self.datos = {}          # símbolo -> (valor, unidad, descripción, grupo)
        self.bloques = []        # html de cada verificación
        self.resumen = []        # filas de la tabla resumen
        self.supuestos = []

    def dato(self, clave, simbolo, valor, unidad, desc, grupo="Datos"):
        self.datos[clave] = (simbolo, valor, unidad, desc, grupo)
        return valor

    def v(self, clave):
        return self.datos[clave][1]

    def verificacion(self, titulo, demanda, pasos, capacidad, ref_final=""):
        """pasos: lista de dict(t, nota, lhs, form, sust, val, u, d, ref).
        demanda / capacidad: (símbolo LaTeX, valor, unidad)."""
        uso = demanda[1] / capacidad[1]
        ok = uso <= 1.0
        h = [f'<section class="chk"><div class="chk-h"><h3>{html.escape(titulo)}</h3>'
             f'<table class="dcr"><tr><th>Demanda</th><th>Capacidad</th><th>Uso</th><th></th></tr>'
             f'<tr><td>$${demanda[0]} = {q(demanda[1], demanda[2])}$$</td>'
             f'<td>$${capacidad[0]} = {q(capacidad[1], capacidad[2])}$$</td>'
             f'<td class="num">{txt(uso)}</td><td>{pill(ok)}</td></tr></table></div>']
        for p in pasos:
            h.append(paso_html(p))
        h.append("</section>")
        self.bloques.append("\n".join(h))
        self.resumen.append((titulo, demanda, capacidad, uso, ok))
        return uso


def paso_html(p):
    lineas = [f"{p['lhs']} &= {p['form']}"]
    if p.get("sust"):
        lineas.append(f"&= {p['sust']}")
    lineas.append(f"&= \\boxed{{{q(p['val'], p.get('u', ''), p.get('d', 2))}}}")
    eq = "\\begin{aligned}" + " \\\\ ".join(lineas) + "\\end{aligned}"
    nota = f'<p class="nota">{html.escape(p["nota"])}</p>' if p.get("nota") else ""
    ref = f'<div class="ref">{html.escape(p.get("ref", ""))}</div>'
    return (f'<div class="paso"><h4>{html.escape(p["t"])}</h4>{nota}'
            f'<div class="eqrow"><div class="eq">$${eq}$$</div>{ref}</div></div>')


def pill(ok):
    return '<span class="pill ok">Verifica</span>' if ok else '<span class="pill bad">No verifica</span>'


# ------------------------------------------------------------------ esquema (SVG paramétrico)
def esquema_chapa(b, t, L, a):
    """Chapa a tope sobre una placa, dos filetes longitudinales de largo L.
    Se redibuja con los datos de entrada (como el esquema de CalcBook)."""
    s = 150 / max(L, b)          # escala del dibujo
    W, H = 360, 270
    x0, y0 = 110, 55
    bw, lw = b * s, L * s
    ink, nar, ver = "#1d2329", "#d85a30", "#0a6836"
    cota = lambda x1, y1, x2, y2, txt_, dx=0, dy=0: (
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{ink}" stroke-width=".7" '
        f'marker-start="url(#f)" marker-end="url(#f)"/>'
        f'<text x="{(x1+x2)/2+dx}" y="{(y1+y2)/2+dy}" font-size="10" text-anchor="middle">{txt_}</text>')
    return f'''<svg viewBox="0 0 {W} {H}" class="esq" font-family="IBM Plex Sans Condensed">
<defs><marker id="f" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M0,2 L10,5 L0,8" fill="none" stroke="{ink}"/></marker>
<pattern id="r" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<line x1="0" y1="0" x2="0" y2="6" stroke="#5d6670" stroke-width=".6"/></pattern></defs>
<rect x="{x0-40}" y="{y0+lw}" width="{bw+80}" height="22" fill="url(#r)" stroke="{ink}"/>
<text x="{x0+bw+44}" y="{y0+lw+15}" font-size="9" fill="#5d6670">placa base</text>
<rect x="{x0}" y="{y0}" width="{bw}" height="{lw}" fill="#e9ebe7" stroke="{ink}"/>
<rect x="{x0-4}" y="{y0+lw-L*s}" width="4" height="{L*s}" fill="{nar}"/>
<rect x="{x0+bw}" y="{y0+lw-L*s}" width="4" height="{L*s}" fill="{nar}"/>
<line x1="{x0+bw/2}" y1="{y0-3}" x2="{x0+bw/2}" y2="{y0-38}" stroke="{ver}" stroke-width="2" marker-end="url(#f)"/>
<text x="{x0+bw/2+8}" y="{y0-22}" font-size="11" fill="{ver}" font-weight="600">N</text>
{cota(x0, y0+lw+40, x0+bw, y0+lw+40, f"b = {txt(b,0)} mm", dy=-4)}
{cota(x0-22, y0, x0-22, y0+lw, "", 0, 0)}
<text x="{x0-28}" y="{y0+lw/2}" font-size="10" text-anchor="end">L = {txt(L,0)} mm</text>
<text x="{x0+bw+10}" y="{y0+lw/2}" font-size="10" fill="{nar}">filete a = {txt(a,0)} mm</text>
<text x="{x0+bw+10}" y="{y0+lw/2+13}" font-size="10" fill="{nar}">(2 cordones)</text>
<text x="{x0+bw/2}" y="{y0+lw/2}" font-size="10" text-anchor="middle">t = {txt(t,0)} mm</text>
</svg>'''


# ------------------------------------------------------------------ HTML
CSS = (HERE / "estilo.css").read_text(encoding="utf-8")


def render(m: Memoria, esquema_svg: str) -> str:
    logo = MARCA.read_text(encoding="utf-8") if MARCA.exists() else ""
    logo = re.sub(r"<\?xml.*?\?>|<!--.*?-->", "", logo, flags=re.S)
    me = m.meta
    filas_datos = "".join(
        f'<tr><td>$${s}$$</td><td class="num">{txt(v, 2 if v % 1 else 0)}</td>'
        f'<td>{html.escape(u)}</td><td class="desc">{html.escape(d)}</td></tr>'
        for (s, v, u, d, g) in m.datos.values())
    filas_res = "".join(
        f'<tr><td>{html.escape(t)}</td><td class="num">{txt(dm[1])}</td><td class="num">{txt(cp[1])}</td>'
        f'<td>{html.escape(cp[2])}</td><td class="num"><div class="bar"><i style="width:{min(u,1)*100:.0f}%"'
        f' class="{"ok" if ok else "bad"}"></i></div>{txt(u)}</td><td>{pill(ok)}</td></tr>'
        for (t, dm, cp, u, ok) in m.resumen)
    gob = max(m.resumen, key=lambda r: r[3])
    todo_ok = all(r[4] for r in m.resumen)
    sup = "".join(f"<li>{html.escape(s)}</li>" for s in m.supuestos)
    banner = (f'<div class="aviso"><b>CONTIENE SUPUESTOS A VERIFICAR</b><ul>{sup}</ul></div>'
              if m.supuestos else "")
    return f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<title>{html.escape(me["titulo"])}</title>
<link rel="stylesheet" href="../node_modules/katex/dist/katex.min.css">
<link rel="stylesheet" href="../node_modules/@fontsource/ibm-plex-sans/index.css">
<link rel="stylesheet" href="../node_modules/@fontsource/ibm-plex-sans/600.css">
<link rel="stylesheet" href="../node_modules/@fontsource/ibm-plex-sans-condensed/index.css">
<link rel="stylesheet" href="../node_modules/@fontsource/ibm-plex-sans-condensed/600.css">
<link rel="stylesheet" href="../node_modules/@fontsource/ibm-plex-mono/index.css">
<style>{CSS}</style></head><body>
<header class="rotulo">
 <div class="logo">{logo}</div>
 <div class="tit"><div class="k">Memoria de cálculo</div><div class="t">{html.escape(me["titulo"])}</div>
   <div class="s">{html.escape(me["subtitulo"])}</div></div>
 <table class="rev"><tr><td>Proyecto</td><td>{html.escape(me["proyecto"])}</td></tr>
  <tr><td>Rev.</td><td>{html.escape(me["rev"])}</td></tr><tr><td>Fecha</td><td>{html.escape(me["fecha"])}</td></tr>
  <tr><td>Autor</td><td>{html.escape(me["autor"])}</td></tr><tr><td>Revisor</td><td>{html.escape(me["revisor"])}</td></tr></table>
</header>
{banner}
<h2>1. Resumen de verificaciones <span class="pill {"ok" if todo_ok else "bad"} big">{"Verifica" if todo_ok else "No verifica"}</span></h2>
<p class="lead">Gobierna <b>{html.escape(gob[0])}</b> con uso {txt(gob[3])}.</p>
<table class="res"><tr><th>Verificación</th><th>Demanda</th><th>Capacidad</th><th>Unidad</th><th>Uso</th><th></th></tr>{filas_res}</table>
<h2>2. Datos de entrada y esquema</h2>
<div class="datos"><div>{esquema_svg}<p class="pie">Esquema generado con los datos de entrada (se redibuja si cambian).</p></div>
<table class="dt"><tr><th>Símbolo</th><th>Valor</th><th>Unidad</th><th>Descripción</th></tr>{filas_datos}</table></div>
<h2>3. Verificaciones paso a paso</h2>
{"".join(m.bloques)}
<script src="../node_modules/katex/dist/katex.min.js"></script>
<script src="../node_modules/katex/dist/contrib/auto-render.min.js"></script>
<script>renderMathInElement(document.body,{{delimiters:[{{left:"$$",right:"$$",display:true}}],throwOnError:true}});document.body.dataset.listo="1";</script>
</body></html>'''


# ------------------------------------------------------------------ DEMO (valores ficticios)
def demo():
    m = Memoria(titulo="DEMO de formato: chapa traccionada soldada",
                subtitulo="Prueba de factibilidad del generador. Valores ficticios, sin norma aplicada.",
                proyecto="— (demo)", rev="P0", fecha=date.today().strftime("%d/%m/%Y"),
                autor="—", revisor="—")
    N = m.dato("N", "N", 180_000, "N", "Esfuerzo axial de tracción (ficticio)")
    b = m.dato("b", "b", 150, "mm", "Ancho de la chapa")
    t = m.dato("t", "t", 12, "mm", "Espesor de la chapa")
    L = m.dato("L", "L_w", 160, "mm", "Largo de cada filete")
    a = m.dato("a", "a", 6, "mm", "Garganta del filete")
    fy = m.dato("fy", "f_y", 235, "MPa", "Límite de fluencia de la chapa (ficticio)")
    fw = m.dato("fw", "f_w", 160, "MPa", "Resistencia del cordón al corte (ficticia)")
    m.supuestos.append("DEMO: todos los valores son ficticios y no se aplicó ninguna norma; "
                       "las referencias de la columna derecha son ilustrativas.")

    Ag = b * t
    sig = N / Ag
    m.verificacion("Chapa: fluencia en la sección bruta", ("\\sigma", sig, "MPa"), [
        dict(t="Área bruta de la chapa", lhs="A_g", form="b\\,t",
             sust=f"({q(b,'mm',0)})({q(t,'mm',0)})", val=Ag, u="mm^2", d=0, ref="geometría"),
        dict(t="Tensión normal", nota="Tensión media en la sección bruta.",
             lhs="\\sigma", form="\\dfrac{N}{A_g}",
             sust=f"\\dfrac{{{q(N,'N',0)}}}{{{q(Ag,'mm^2',0)}}}", val=sig, u="MPa", ref="[ref. a completar]"),
    ], ("f_y", fy, "MPa"))

    Aw = 2 * a * L
    tau = N / Aw
    m.verificacion("Cordones de filete: corte", ("\\tau_w", tau, "MPa"), [
        dict(t="Área de garganta de los dos cordones", lhs="A_w", form="2\\,a\\,L_w",
             sust=f"2\\,({q(a,'mm',0)})({q(L,'mm',0)})", val=Aw, u="mm^2", d=0, ref="geometría"),
        dict(t="Tensión de corte en la garganta", lhs="\\tau_w", form="\\dfrac{N}{A_w}",
             sust=f"\\dfrac{{{q(N,'N',0)}}}{{{q(Aw,'mm^2',0)}}}", val=tau, u="MPa", ref="[ref. a completar]"),
    ], ("f_w", fw, "MPa"))

    # chequeo propio del script (aritmética): normas §6.2
    assert math.isclose(sig, 100.0) and math.isclose(tau, 93.75)
    out = HERE / "salida"
    out.mkdir(exist_ok=True)
    (out / "demo.html").write_text(render(m, esquema_chapa(b, t, L, a)), encoding="utf-8")
    print("salida/demo.html")


if __name__ == "__main__":
    demo()
