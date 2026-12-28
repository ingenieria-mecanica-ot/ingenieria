# Plantilla de estilo única para artefactos web — Laurus / el responsable

Adoptada el 24 nov 2026, a pedido del responsable. **Base: el artefacto "Unión central del puente"** — https://claude.ai/artifact/P9nVEsYQkCskybEUAyjdG4.
Todos los artefactos web existentes y futuros usan este estilo; no se cambia salvo pedido explícito. La migración de los artefactos existentes se hace en otro chat.

## 1. Principios (lo que pidió el responsable)
- **Esquemas 3D interactivos** en toda recomendación de diseño.
- **Cálculos con fórmulas tipo LaTeX** (MathJax), nunca fórmulas escritas como texto o monoespaciado.
- **Limpio, ordenado y claro, no "manchado"**: poca información por pantalla, jerarquía evidente, nada de bloques de texto largos ni muchas etiquetas de colores juntas. Si algo se vuelve ilegible, se resume o se pliega.

## 2. Identidad visual (de la Unión central)
- Ficha técnica de taller: neutros acero (fondo #f4f5f3, paneles blancos, tinta #1d2329, gris #5d6670, filetes #d8dcd9, lienzo 3D #e9ebe7).
- Acento **verde oscuro de la marca Laurus #0a6836** (hasta el 8 dic 2026 era el amarillo #d9a400). Logo en el encabezado: `plantillas/marca/laurus-logo-sin-bajada.svg`, embebido en el HTML. Va, igual que en las memorias LaTeX, en las franjas del encabezado y marcador de cada `h2`.
- Naranja #d85a30 = piezas nuevas / de la unión (igual en el 3D). Estados: verde #2c7a4b verifica, ámbar #9a6200 atención, rojo #b0372b no verifica (píldoras `.pill`).
- Tipografía IBM Plex: Sans Condensed (títulos, etiquetas), Sans (texto), Mono (números en tablas y `.num`). Tema oscuro con las mismas variables; ahí el acento es el verde claro de la marca #80c342 (el verde oscuro no se lee sobre fondo oscuro). Desde el 9 dic 2026 el amarillo #f0c33c ya no se usa.
- **Selector de tema claro / oscuro** en el encabezado de todo artefacto (botón `#tema`, ver §6). Arranca según el sistema.
- **Matemática en LaTeX**: toda fórmula, variable con subíndice o expresión numérica con operadores va en MathJax (`\(...\)` en línea, `\[...\]` en bloque), también dentro de párrafos, notas y celdas. El texto corrido sigue en IBM Plex.

## 3. Estructura de página (orden fijo)
1. `header` con franjas verdes de marca, logo y selector de tema: `h1` (qué es) + `.sub` **de una línea** (subsistema · normas · fecha). Sin historial de revisiones en el subtítulo.
2. `.decision`: **como máximo 3–4 celdas**: recomendada (borde verde), alternativa, dato clave / pendiente.
3. Visor 3D en panel `.viewer`: filas `.row` con etiqueta `.lbl` y botones de vista / opciones, lienzo `#v`, rótulos HTML superpuestos `.lb`, caja `#info` con lo que se está viendo, leyenda corta (≤ 6 colores).
4. Secciones con `h2` (marcador verde de marca): requisitos y cargas (`.grid2` de `.box`), cálculo (bloques de ecuaciones), piezas (tabla), opciones (`.cards`, la recomendada con `.rec`).
5. **Opciones descartadas e historial** dentro de `<details class="hist">`, cerrados por defecto.
6. Pendientes y fuentes al final, en `.small`.

## 4. Cálculos (formato tipo memoria)
- MathJax 3 SVG desde cdnjs (`https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.min.js`). No KaTeX: su hoja de estilos no puede cargarse desde otro host en los artefactos.
- Cada verificación en un bloque `.eqb`: título corto → fórmula simbólica → valores sustituidos → resultado enmarcado (`\boxed{}`) → píldora Verifica / No verifica, con la referencia normativa (p. ej. CIRSOC 301-18, ISO 5049-1 tabla 14).
- Unidades siempre; punto decimal; datos de entrada en tabla antes de las ecuaciones.

## 5. Visor 3D
- three.js r128 desde cdnjs (`three.min.js`), mismo esquema que la Unión central: OrbitControls propio o de r128, botones de vista predefinida, rótulos HTML (`.lb`, `.lb.s`) proyectados sobre el lienzo, sin texto dentro del 3D salvo cotas.
- Geometría del STEP real cuando exista; coordenadas de RISA (Y vertical).
- Colores: mitad/estructura existente en grises y azules suaves, piezas nuevas en naranja #d85a30, bulonería en azul #2b5fa8, zonas libres o prohibidas en rojo #E24B4A rayado, propuesta destacada con `.on`.

## 6. CSS base (copiar tal cual)
```css
:root{
  /* Ficha técnica de taller: neutros acero, verde de marca (franjas) como acento de estructura,
     naranja = piezas del empalme (igual que en el 3D). Columna de lectura + visor ancho. */
  --bg:#f4f5f3; --panel:#ffffff; --ink:#1d2329; --muted:#5d6670; --line:#d8dcd9;
  --accent:#0a6836; --brand-claro:#80c342; --brand-medio:#509642; --brand-oscuro:#0a6836; --piece:#d85a30; --ok:#2c7a4b; --warn:#9a6200; --bad:#b0372b; --canvas:#e9ebe7;
  --font-display:"IBM Plex Sans Condensed","Arial Narrow",system-ui,sans-serif;
  --font-body:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif;
  --font-mono:"IBM Plex Mono",ui-monospace,Menlo,Consolas,monospace;
  color-scheme:light;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#15191d; --panel:#1d2329; --ink:#e7eaec; --muted:#9aa4ad; --line:#323a42;
  --accent:#80c342; --piece:#ef7a4f; --ok:#5cc28a; --warn:#e3aa4a; --bad:#ef7d70; --canvas:#252c33; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#15191d; --panel:#1d2329; --ink:#e7eaec; --muted:#9aa4ad; --line:#323a42;
  --accent:#80c342; --piece:#ef7a4f; --ok:#5cc28a; --warn:#e3aa4a; --bad:#ef7d70; --canvas:#252c33; color-scheme:dark}
*{box-sizing:border-box}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font-family:var(--font-body);font-size:15px;line-height:1.5}
.wrap{max-width:1180px;margin:0 auto;padding:20px 20px 60px}
h1,h2,h3{font-family:var(--font-display);text-wrap:balance;margin:0}
h1{font-size:30px;font-weight:700;letter-spacing:.2px}
h2{font-size:22px;font-weight:600;display:flex;align-items:center;gap:10px;margin:34px 0 12px}
h2::before{content:"";width:6px;height:22px;background:var(--accent);border-radius:1px}
h3{font-size:17px;font-weight:600}
p{margin:0 0 10px;max-width:72ch}
.mono,td.n{font-family:var(--font-mono);font-variant-numeric:tabular-nums}
header{border-top:4px solid var(--accent);border-bottom:4px solid var(--accent);padding:14px 0;margin-bottom:16px;display:grid;gap:6px}
header .sub{color:var(--muted)}
.decision{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px;margin-top:6px}
.dcell{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--ok);border-radius:6px;padding:10px 12px}
.dcell b{display:block;font-family:var(--font-display);font-size:13px;color:var(--muted);text-transform:uppercase;letter-spacing:.5px;font-weight:600}
.dcell span{font-weight:600}
/* visor */
.viewer{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px;display:grid;gap:8px}
.row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.row .lbl{font-family:var(--font-display);font-weight:600;font-size:13px;color:var(--muted);min-width:118px}
button{font:inherit;font-size:13px;padding:5px 10px;border:1px solid var(--line);border-radius:5px;background:var(--bg);color:var(--ink);cursor:pointer}
button:hover{border-color:var(--muted)}
button:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
button.on{border-color:var(--piece);background:color-mix(in srgb,var(--piece) 14%,var(--panel));font-weight:600}
button.nv{text-decoration:line-through;color:var(--muted)}
label{font-size:13px;display:inline-flex;gap:5px;align-items:center}
#v{position:relative;height:560px;border-radius:6px;background:var(--canvas);overflow:hidden;touch-action:none}
#v canvas{display:block}
#info{font-size:13.5px;background:var(--bg);border:1px solid var(--line);border-radius:6px;padding:8px 10px;min-height:56px}
.lb{position:absolute;font-size:12px;font-weight:600;background:var(--panel);color:var(--ink);border:1px solid var(--muted);border-radius:4px;padding:1px 6px;white-space:nowrap;pointer-events:none;opacity:.95}
.lb.s{font-size:11px;font-weight:500;color:var(--muted)}
#ov{position:absolute;left:0;top:0;pointer-events:none}
.legend{display:flex;flex-wrap:wrap;gap:14px;font-size:12px;color:var(--muted)}
.sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
/* tablas y fichas */
.tbl{overflow-x:auto;border:1px solid var(--line);border-radius:6px;background:var(--panel)}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{padding:7px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{font-family:var(--font-display);font-weight:600;font-size:13px;color:var(--muted);background:var(--bg)}
tr:last-child td{border-bottom:none}
.pill{display:inline-block;font-size:11.5px;font-weight:600;padding:1px 8px;border-radius:10px;border:1px solid currentColor;white-space:nowrap}
.p-ok{color:var(--ok)}.p-warn{color:var(--warn)}.p-bad{color:var(--bad)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px;display:flex;flex-direction:column;gap:8px}
.card.rec{border-color:var(--ok);box-shadow:inset 4px 0 0 var(--ok)}
.card .hd{display:flex;justify-content:space-between;gap:8px;align-items:flex-start}
.card ul{margin:0;padding-left:18px;font-size:13.5px}
.card .nums{display:flex;flex-wrap:wrap;gap:6px}
.num{font-family:var(--font-mono);font-size:12.5px;background:var(--bg);border:1px solid var(--line);border-radius:4px;padding:1px 6px}
.card .pc{font-size:13px;color:var(--muted)}
.card .pc b{color:var(--ink)}
.card button{align-self:flex-start}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}
.box{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.box ul{margin:0;padding-left:18px}
.eq{font-family:var(--font-mono);font-size:13.5px;background:var(--bg);border-left:3px solid var(--accent);padding:6px 10px;margin:6px 0;overflow-x:auto}
.small{font-size:13px;color:var(--muted)}
@media (max-width:640px){#v{height:420px}.row .lbl{min-width:100%}h1{font-size:25px}}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto}}

/* ---- agregados de la plantilla (24/11/2026) ---- */
.eqb{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:6px;padding:10px 14px;margin:8px 0;overflow-x:auto}
.eqb .lbl{font-family:var(--font-display);font-size:12px;font-weight:600;color:var(--muted);text-transform:uppercase;letter-spacing:.4px;margin-bottom:4px}
.eqb mjx-container{margin:.35em 0!important}
.res-box{display:inline-block;border:2px solid var(--ink);border-radius:4px;padding:2px 8px}
details.hist{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 14px;margin:12px 0}
details.hist>summary{cursor:pointer;font-family:var(--font-display);font-weight:600;color:var(--muted)}

/* ---- selector de tema (9/12/2026) ---- */
#tema{font-size:12px;padding:3px 9px}
```

Botón y script del selector (el botón va en el `header`; el script, al final del `body`):
```html
<button id="tema" type="button" aria-label="Cambiar tema claro u oscuro">Tema oscuro</button>
<script>{const r=document.documentElement,b=document.getElementById('tema'),
 osc=()=>r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches,
 txt=()=>b.textContent=osc()?'Tema claro':'Tema oscuro';
 b.addEventListener('click',()=>{r.dataset.theme=osc()?'light':'dark';txt();});txt();}</script>
```

## 7. Fuera de alcance
- Docs de Claude Docs y memorias LaTeX (estas siguen claude/memoria-testera-puente-redler.tex).
