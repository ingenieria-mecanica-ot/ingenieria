# Respuesta a Claude Code — Organización del CAD de 10.03 Scrapper y 10.04 Carro Redler

> Copia fiel del doc `claude/organizacion-cad-10.03-10.04.md` del proyecto clásico "Laurus Fede", exportada el 8 dic 2026. **Documento histórico (01/12):** las decisiones posteriores mandan. Ya reemplazado: chapas abulonadas en F-36 (ahora solo la pieza roscada, D-038), bronce en la unión cinta–puente (descartado el 1 dic), riel del carro simplemente apoyado (ahora sujeto, D-036).

**De:** Claude (navegador, proyecto «Laurus Fede») · **Para:** Claude Code (API SolidWorks) · **Fecha:** 01/12/2026
**Fuentes:** memorias de cálculo y notas del proyecto (unión central Rev. 13, U6-BSR Rev. 5, testeras comerciales, traslación del puente, vías Rev. 1, rieles Rev. 2, testera del carro DRS Rev. 0, contrapeso del carro), y decisiones registradas con Federico hasta el 01/12/2026.

**Etiquetas:**
- **[DECIDIDO]**: lo definió Federico. Si la decisión tiene fecha, la indico.
- **[PROPUESTO]**: es mi recomendación.
- **[DESCONOCIDO]**: no está definido o no lo tengo. No completé medidas, modelos ni marcas que no estén registrados.

---

## 0. Aclaración previa (cambia la lectura de todo el prompt)

En las conversaciones, el **«Scrapper» (10.03)** es lo que llamamos **el puente**: un puente tipo grúa de 20,5 m de luz, que es un reticulado de F-24 y lleva la cinta de arena. Sobre ese puente rueda el **carro del redler (10.04)**. Hay que corregir tres puntos del prompt:

1. **Hay dos testeras distintas.** No son la misma pieza.

   | | Testera del **puente** (10.03) | Testera del **carro** (10.04) |
   |---|---|---|
   | Origen | **Comprada**: juego comercial de 80 t [DECIDIDO 12/11] | **Diseño propio** [DECIDIDO]: cajón soldado (Rev. 0) |
   | Ruedas | Ø300, SAE 1045, garganta 100 mm en las 4 [DECIDIDO 20/11 y 25/11] | 4 bloques **DEMAG DRS 200** [DECIDIDO 20/11] |
   | Rueda sobre | Riel **DIN 536 A75** en la vía de piso [DECIDIDO 26/11] | **Macizo 2¼″** soldado sobre el HEB120 del puente [DECIDIDO 26/11] |
   | Motores | 4 × 7,5 HP, caja 1:30 (dato del proveedor, 12/11) | 2 motorreductores de 0,75 kW, i ≈ 35 [PROPUESTO Rev. 0] |
   | En el CAD | `10.03.01.08.09 Testera` con el perfil «Testera80Ton». Es la que Federico empezó a modelar | No existe todavía |

   **Las ruedas DEMAG no van en la testera del Scrapper. Van solo en el carro.**

2. La testera provisoria que modeló Federico (con el Refuerzo, la BSR y el G6 modificados) es la **del puente**. La BSR es la *brida de refuerzo de la testera* (unión U6). Une la diagonal de refuerzo 80×80×6,35 con la viga de ruedas.

3. **«Riel y durmientes de hormigón» es la vía del puente:** riel A75 sobre la tosca. No es el riel del carro.

---

## 1. Mapa conceptual del Scrapper

### 1.1 Contexto de planta
La planta de acopio de arena para fracking tiene cinco sistemas [DECIDIDO]: puente del redler, carro del redler, redler, arcos reticulados con cintas y trippers, y norias. Son **dos sistemas completos** (2 puentes + 2 redlers). El segundo se arma unos 30 días después del primero [DECIDIDO 25/11]. El equipo está bajo una cúpula, así que no hay cargas climáticas.

**Alcance de Federico:** el puente y el carro del redler. La **cinta y el redler** los diseñan y calculan terceros. El **control de los accionamientos** (variadores, sincronismo) está a cargo de otra empresa [DECIDIDO].

### 1.2 Sistemas del Scrapper (un puente)

| # | Sistema / subconjunto | Qué es | Fabricación | Estado |
|---|---|---|---|---|
| S1 | **Medio puente E** (mitad «Encastre», z < 0) | Reticulado Warren de 12 paneles de 1708,33 mm, altura 1,85 m. Cordón inferior 120×120×6,35, riel HEB120, cruces en X en las 4 caras | Taller propio: perfiles en CNC de tubos o corte láser, chapas por láser de proveedor | Modelado |
| S2 | **Medio puente H** (mitad «Horquilla», z > 0) | Igual a E, con horquillas en lugar de lengüetas | Ídem | Modelado (como configuración) |
| S3 | **Unión central** | Llaves en horquilla abulonadas: cordón (8 M20), riel (6 M20) y dos módulos por columna (4 + 4 M20). Testas de los HEB a tope [DECIDIDO 26/11]. Se desarma **una vez por mes** [DECIDIDO 23/11] | Chapas soldadas a cada mitad; bulones en obra | Diseñada y verificada (Rev. 13) |
| S4 | **Testera del puente × 2** | Viga de ruedas comercial de 80 t (3000 × 400 × 250, ⅝″, según el proveedor; Federico la midió 400 × 280 el 01/12 → [DESCONOCIDO] cuál vale) | **Comprada**. Se le sueldan las bases roscadas y se le piden los agujeros al fabricante | Sin STEP del proveedor [DECIDIDO 01/12] |
| S5 | **Bridas puente–testera** | BLT (lateral), BS (superior), BSR (de refuerzo). Lado puente «-G», lado testera «-UT» (base roscada) | Chapas por láser. Las abulonadas pasan a **F-36** [DECIDIDO 01/12]. **M20×60 10.9 en todo el puente** [DECIDIDO 01/12] | Uniones cerradas el 01/12 |
| S6 | **Motorreductores de la testera** | 4 × 7,5 HP, caja 1:30. Llevan variador y encoder (de otra empresa) | Comprados, vienen con la testera | **Falta el CAD** [DESCONOCIDO: modelo y medidas] |
| S7 | **Riel del carro** | Macizo **2¼″** de SAE 1045 laminado, soldado sobre el ala superior del HEB120 [DECIDIDO 26/11]. La sección exacta, □2¼″ o 2¼″ × 1¼″, figura distinta en dos documentos → [DESCONOCIDO] | Barra comprada, soldada en taller | A modelar |
| S8 | **Unión cinta–puente** | Postes 80×80 y saliente 50×50 [DECIDIDO 27/11]. La misma unión en todos los apoyos [DECIDIDO 30/11]. Apoyo deslizante con bronce autolubricado | Taller + bronce comprado | En definición |
| S9 | **Topes de fin de carrera del carro** (sobre el puente) | Le toca diseñarlos a Federico [DECIDIDO 26/11] | — | [DESCONOCIDO] |
| S10 | **Garras antivuelco del puente** | Obligatorias en las dos traslaciones [DECIDIDO oct]. En el puente, contra el riel A75, con anclajes a la tosca [DECIDIDO 25/11] | Taller | [DESCONOCIDO]: diseño de detalle |
| S11 | **Vía del puente × 2** | Riel A75 grado 880 sobre **durmientes de hormigón a medida** (molde del monoblock, ≈ 1 m de largo, altura reducida). La fijación estándar la provee el mismo proveedor [DECIDIDO 27/11]. Tope de fin de vía apretado al riel [DECIDIDO 01/12]. Sin agujeros en el piso; solo se acepta anclar contra la garra | Riel comprado (voestalpine); durmientes y fijaciones comprados | Durmiente **sin cerrar**: espera respuesta del proveedor [DECIDIDO 01/12] |
| S12 | **Eléctrica** (portacables del carro en −Z, variadores, encoders) | Portacables tipo guirnalda del lado −Z del puente [PROPUESTO 26/11] | De otra empresa | [DESCONOCIDO] |

### 1.3 Relación física y de montaje
```
Tosca compactada
 └─ Vía del puente (S11) ×2 ── durmientes + riel A75 + fijaciones + topes de fin de vía
     └─ Testera del puente (S4) ×2 ── rueda Ø300 sobre el A75, garras (S10) bajo la cabeza del riel
         └─ Bridas BLT / BS / BSR (S5) ── la base «-UT» va soldada a la testera y la placa «-G» al puente
             └─ Medio E (S1) ══ Unión central (S3) ══ Medio H (S2)
                 ├─ HEB120 + macizo 2¼″ (S7) ← sobre esto rueda el CARRO 10.04 (garra bajo el ala exterior del HEB)
                 ├─ Topes del carro (S9)
                 └─ Postes y saliente + apoyos deslizantes (S8) → cinta (tercero)
```
**Secuencia de montaje [PROPUESTO]:**
1. Vía.
2. Testeras.
3. Cada mitad, ya soldada, se abulona a su testera.
4. Unión central.
5. Carro.
6. Redler (tercero) colgado del carro.
7. Cinta (tercero).

Cada mes se desarma por la unión central. **[DESCONOCIDO]** si en ese desarme también se sueltan las bridas a la testera. Quedó abierto el 29/11. Se diseñó para poder hacerlo.

---

## 2. Encaje en la numeración

**Criterio [PROPUESTO]:** cada conjunto `10.03.0X` es una unidad que se fabrica o se compra por separado y que llega a obra como un bulto. Lo que va soldado junto queda dentro del mismo conjunto. Lo comprado entra por referencia desde una librería común.

| Sistema | Ubicación propuesta | Justificación |
|---|---|---|
| Medio E / H (S1, S2) | `10.03.01` con configuraciones E/H (como hoy) | Una sola geometría; las mitades solo difieren en las chapas de la junta |
| Chapas de la unión central E, EI, ES, H, HI, HS (S3) | **Dentro del Lateral** (`10.03.01.08.01`), por configuración | Van **soldadas** a la columna, al larguero o al HEB de su mitad. No son bridas abulonadas a un tercero |
| Bulones de la unión central | Ensamble de producto `10.03` | Se colocan en obra |
| **Testera del puente** (S4 + S6) | **Conjunto propio `10.03.02 - Testera`** | Es comprada, llega aparte y se le sueldan las bases. Se usa ×2. **No es un módulo `.08`**, porque los módulos `.08` son soldaduras de taller del Medio |
| Módulo `10.03.01.08.09 Testera` (perfil «Testera80Ton») | **Dar de baja** y reemplazarlo por `10.03.02`. **No reutilizar el código** | El perfil era un sustituto de la viga comercial heredado del RISA |
| Módulo `10.03.01.08.08 Refuerzo` | Se queda en el Medio | La diagonal de refuerzo es tubo soldado al puente. Solo la BSR la une a la testera |
| Bridas BLT / BS / BSR (S5) | Se quedan como subensambles aislados en `10.03.01.03` [DECIDIDO, estructura pedida] | Ver la observación O3 al final |
| Riel del carro (S7) | Familia de perfil nueva en `10.03.01.01` («Riel macizo 2¼″»), soldado dentro del Lateral | Se suelda al HEB en taller |
| Topes del carro (S9) y soportes del portacables | Familia nueva **`10.03.01.04 - Accesorios`** (código libre) | Son piezas chicas soldadas al Medio |
| Unión cinta–puente (S8) | Postes y saliente en el módulo `.08.07 Salientes`. Chapas de apoyo y bronce en **`10.03.01.05 - Apoyos cinta`** | Los postes son perfiles del reticulado; el bronce es comprado |
| **Vía del puente** (S11) | **Conjunto propio `10.03.03 - Vía`** | No se suelda al puente. La compran y la montan otros (riel, durmientes, fijaciones), se instala primero y sobre la tosca, y es del alcance de Federico. Alternativa: subproyecto de obra civil en 10.00. No lo recomiendo, porque la trocha y las tolerancias de la vía las impone el puente |
| Garras del puente (S10) | Dentro de `10.03.02 - Testera` | Van abulonadas a la testera |
| Compradas (motor, riel, durmientes, bulonería, bronce) | **Librería común** del proyecto 10 (sección 3) | El A75, los M20 10.9 y los DRS se repiten entre subproyectos y entre los dos sistemas |

---

## 3. Árbol de carpetas propuesto para 10.03

Las carpetas nuevas están marcadas con **★**. Todo es [PROPUESTO], salvo lo que ya existe.

```
10-Frac-sand Silo/
├─ ★ Comerciales/                        ← librería común del proyecto 10 (sin código propio)
│   ├─ ★ DEMAG/DRS 200/                   ← STEP + PDF originales + SLDPRT convertido (mover desde 10.04/Ruedas DEMAG)
│   ├─ ★ Testera 80t/                     ← planos del proveedor + SLDPRT provisorio de la viga
│   ├─ ★ Motorreductores/                 ← testera puente (7,5 HP 1:30) · carro (a definir)
│   ├─ ★ Rieles/DIN 536 A75/              ← voestalpine
│   ├─ ★ Durmientes/                      ← proveedor de durmientes + fijación estándar
│   ├─ ★ Bronce autolubricado/
│   └─ ★ Bulonería/                       ← o Toolbox. M20 10.9, M24 8.8, M16, arandelas
├─ ★ Terceros/                            ← modelos de otros, solo de referencia, sin código
│   ├─ ★ Redler/  (STEP «Conjunto completo con anclajes», 26/11)
│   └─ ★ Cinta/
└─ 10.03-Scrapper/
    ├─ V1 … V6, Cotizaciones, FEA, Normas, RISA          (existentes)
    └─ V_Actual/
        ├─ 10.03 - Scrapper.SLDASM / .SLDDRW              ← Medio E + Medio H + 2× Testera + bulonería UC + bridas
        ├─ ★ 10.03 - Scrapper - Montaje.SLDASM            ← integración: 10.03 + 2× Vía + Carro 10.04 (referencia)
        │                                                    configuraciones por posición del carro: Izq / Int-I / Centro / Int-D / Der
        ├─ 10.03.01/
        │   ├─ 10.03.01 - Medio Scrapper.SLDASM / .SLDDRW (configs E / H)
        │   ├─ 10.03.01.01 - Perfiles/        (+ ★ Riel macizo 2¼″)
        │   ├─ 10.03.01.02 - Gussets/  + Nesting/
        │   ├─ 10.03.01.03 - Bridas/
        │   ├─ ★ 10.03.01.04 - Accesorios/    (topes del carro, soportes del portacables)
        │   ├─ ★ 10.03.01.05 - Apoyos cinta/  (chapas de apoyo deslizante; el bronce es comprado)
        │   └─ 10.03.01.08 - Módulos/         (.01 … .08; .09 «Testera» → dado de baja)
        ├─ ★ 10.03.02/
        │   ├─ ★ 10.03.02 - Testera.SLDASM / .SLDDRW   ← viga comercial + bases -UT soldadas + motorreductores + garras
        │   ├─ ★ 10.03.02.02 - Chapas/          (bases soldadas a la testera, si salen de -UT; ver O3)
        │   ├─ ★ 10.03.02.04 - Antivuelco/      (garras del puente)
        │   └─ ★ 10.03.02.08 - Módulos/         (.01 Testera soldada = viga comprada + bases)
        ├─ ★ 10.03.03/
        │   ├─ ★ 10.03.03 - Vía.SLDASM / .SLDDRW       ← un tramo de vía; se usa ×2
        │   ├─ ★ 10.03.03.04 - Topes/            (tope de fin de vía apretado al A75)
        │   └─ ★ 10.03.03.05 - Anclajes/         (anclaje a la tosca contra la garra)
        └─ Archivos Exportados/  BAS, DXF, Nesting, PDF, SAT, STEP, SWP, XLSX   (existentes)
```

**Notas:**
- **Comprados:** se guardan en `Comerciales/` con nombre = designación del fabricante (por ejemplo, `DRS 200 - A50 - A - 65 - B - H - X - A40.SLDPRT`). Llevan Código = designación comercial y el estado «Comprado». **No llevan código 10.0X** [PROPUESTO].
- **Copia por versión:** al congelar una V, se copia la librería que esa V usa (Pack and Go). Así una versión vieja no cambia cuando se actualiza un STEP del proveedor.
- **Familias con subcarpeta propia:** en `10.03.02` y `10.03.03` no hay familia `.01 Perfiles` mientras no haya perfiles propios. Se crea cuando aparezca el primero.

---

## 3b. Estructura completa de `10.04-Carro Redler`

Todo es [PROPUESTO], salvo el contenido técnico marcado. La estructura copia la de 10.03: maestro → familias `.01 / .02 / .03` → módulos `.08`.

```
10.04-Carro Redler/
├─ V1/                                   ← vacía (primera versión al congelar)
├─ V_Actual/
│   ├─ 10.04 - Carro Redler.SLDASM / .SLDDRW        ← producto: Bastidor + 2× Testera + Contrapeso + topes
│   ├─ 10.04.01/                                     ← BASTIDOR (marcos, anillo superior, travesaños, sillas)
│   │   ├─ 10.04.01 - Bastidor.SLDASM / .SLDDRW
│   │   ├─ 10.04.01.01 - Perfiles/
│   │   ├─ 10.04.01.02 - Gussets/  + Nesting/        (incluye la «super cartela» de los nudos J)
│   │   ├─ 10.04.01.03 - Sillas/                     (silla J1/J2: PL ¾″ 300×300 + cajón 220×220 ⅜″)
│   │   └─ 10.04.01.08 - Módulos/
│   │       ├─ 10.04.01.08.01 - Marco lateral
│   │       ├─ 10.04.01.08.02 - Anillo superior
│   │       ├─ 10.04.01.08.03 - Travesaños
│   │       └─ (.04… a medida que aparezcan)
│   ├─ 10.04.02/                                     ← TESTERA DEL CARRO (se usa ×2)
│   │   ├─ 10.04.02 - Testera.SLDASM / .SLDDRW       (configs M = motriz +Z / L = libre −Z)
│   │   ├─ 10.04.02.02 - Chapas/                     (almas, alas, diafragmas, placas de extremo)
│   │   ├─ 10.04.02.03 - Ejes y pines/               (pines Ø35, eje estriado W50 / Ø40 k6, chaveta, arandela)
│   │   ├─ 10.04.02.04 - Antivuelco/                 (gancho, patín)
│   │   ├─ 10.04.02.05 - Accionamiento/              (brazo de reacción, soporte)
│   │   └─ 10.04.02.08 - Módulos/
│   │       └─ 10.04.02.08.01 - Cajón
│   ├─ 10.04.03/                                     ← CONTRAPESO
│   │   ├─ 10.04.03 - Contrapeso.SLDASM / .SLDDRW    (configs por carga: p. ej. 35 / 38 / 40 kN)
│   │   ├─ 10.04.03.01 - Perfiles/                   (collar L 3″×⅜″, travesaños 80×80)
│   │   ├─ 10.04.03.02 - Chapas/                     (orejas PL ½″, chapas de ajuste 1″)
│   │   ├─ 10.04.03.03 - Bloques/                    (losas de hormigón)
│   │   └─ 10.04.03.08 - Módulos/
│   │       └─ 10.04.03.08.01 - Canasto
│   ├─ 10.04.04/                                     ← TOPES Y PARAGOLPES DEL CARRO  [DESCONOCIDO: diseño]
│   └─ Archivos Exportados/  BAS, DXF, Nesting, PDF, SAT, STEP, SWP, XLSX
├─ Cotizaciones/     (Schoss/DEMAG Nº 17397, Lentax, contrapeso)
├─ FEA/
├─ Normas/
└─ RISA/
```

**Familias:** la familia `.02` se llama «Chapas» en lugar de «Gussets», porque la testera y el contrapeso son chapa estructural y no cartelas. La familia `.03` es la de la interfaz abulonada (en 10.03 son las bridas; en el carro, las sillas). Si se prefiere el mismo nombre en todo el proyecto, se puede usar «Gussets».

**Dónde van los STEP de DEMAG:** en `Comerciales/DEMAG/` [PROPUESTO]. Hay que **mover** `10.04/Ruedas DEMAG/` allí. Los PDF de la oferta se quedan en `10.04/Cotizaciones/`.

**Contenido técnico conocido del carro:**

| Ítem | Dato | Etiqueta |
|---|---|---|
| Ruedas | 2 × DRS 200-NA-A-65-B-X-X (libres) + 2 × DRS 200-A50-A-65-B-X-A40 (motrices, cubo estriado N50). Oferta de Schoss Nº 17397, **vencida el 11/11: hay que revalidarla** | [DECIDIDO 20/11] |
| Trocha | Rieles a ±750 → 1500 mm | [DECIDIDO, geometría RISA] |
| Entre ejes | 2500 (ruedas a ±1250) | [PROPUESTO Rev. 0] |
| Marcos laterales | Corridos de ±612,5 a **±730**, para no chocar con los anclajes del redler | [DECIDIDO 26/11] |
| Uniones carro–redler | 4 sillas J1/J2 con 4 M24 8.8 contra las placas que mandó el fabricante del redler | [DECIDIDO 26/11: el carro se adapta] [PROPUESTO: detalle] |
| Contrapeso | Hormigón regulable, colgado del anillo superior. Rango 35–40 kN. El canasto hay que **rehacerlo** con los marcos a ±730 | [DECIDIDO concepto 25–26/11] [DESCONOCIDO geometría final] |
| Antivuelco | Garra bajo el ala exterior del HEB120. Federico empezó el diseño de detalle el 26/11 | [DECIDIDO que va; detalle DESCONOCIDO] |

---

## 3c. Frontera entre Scrapper y Carro Redler

- **La «Testera» de `10.03.01.08.09` es la del puente (10.03).** No es la del carro. Ver la sección 0.
- **Cómo se conectan físicamente:** el carro **no está unido** al puente. Rueda con sus 4 DRS sobre el macizo 2¼″ soldado al HEB120 del puente, y lo retienen las garras bajo el ala exterior del HEB. Nada puede obstruir la pista de la garra; por eso no hay bridas que sobresalgan en el HEB [DECIDIDO 13/11]. Los topes de fin de carrera están en el puente, y si hay paragolpes, en el carro. Hay que definir los dos.
- **Reparto de piezas entre 10.03 y 10.04 [PROPUESTO]:**

  | Pieza | Conjunto |
  |---|---|
  | Riel del carro (macizo 2¼″) | 10.03 (va soldado al puente) |
  | Topes de fin de carrera fijos | 10.03 |
  | Garras del carro | 10.04 |
  | Paragolpes del carro | 10.04 |
  | Portacables | 10.04 (es solidario al redler) [DESCONOCIDO] |

- **Vía del puente:** va en **10.03** (`10.03.03`). No va en 10.04, porque el carro nunca toca el piso. Tampoco va en obra civil, por la razón dada en la sección 2.
- **Verificación de interferencias:** se hace con `10.03 - Scrapper - Montaje`, que trae el carro como referencia en las 5 posiciones que se usaron en RISA [PROPUESTO].

---

## 4. Testera

### 4.A Testera del puente (10.03.02) — comprada

| Tema | Dato | Etiqueta |
|---|---|---|
| Función | Es el apoyo extremo del puente sobre la vía y lleva la traslación motorizada. Las orugas y los apoyos intermedios se descartaron el 30/10 | [DECIDIDO] |
| Modelo | Juego comercial de **80 t**. Se usa tal como viene, sin modificarlo ni pedir repuestos. Solo se le define la garganta | [DECIDIDO 12/11, 9–10/11] |
| Viga | Según el proveedor: 3000 × 400 × 250, chapa ⅝″, eje Ø100, rueda Ø300 de 200 mm de ancho. Federico la describió (01/12) como cajón de 400 × 280 con nervios interiores, **sin lugar para tuercas adentro** | Las cotas de 250 y 280 se contradicen → [DESCONOCIDO] |
| Ruedas | 4 por testera, Ø300, SAE 1045, garganta 100 | [DECIDIDO] |
| Entre ejes | Estimado ≈ 2300 con la rueda dentro del cajón; en RISA se usaron 3000 | [DESCONOCIDO: lo confirma el proveedor] |
| Motores | 4 × 7,5 HP (uno por rueda), caja **1:30** según el proveedor el 12/11. Antes había dicho 1:10. Variador y encoder para sincronizar las dos testeras | Datos del proveedor. **No hay modelo, marca ni CAD** → [DESCONOCIDO] |
| ¿Define la rueda A50…A40 el motor? | **No.** La A50…A40 es un **DRS del carro**. Su designación define el cubo estriado N50 y el soporte de par A40, pero **no** el motorreductor | Dato de catálogo |
| Vínculo al Medio | Bridas BLT, BS y BSR: base roscada de 1¼″ soldada a la testera con filete de 10 mm. Placas abulonadas en F-36, M20×60 10.9 pretensados. Agujeros sin rosca en la testera, pedidos al fabricante con planos | [DECIDIDO 18/11 y 01/12] |
| Por qué se cambiaron el Refuerzo, la BSR y el G6 | — | **[DESCONOCIDO]**. Hipótesis a confirmar: el cajón real (280 de ancho o con nervios) es distinto del perfil «Testera80Ton» del RISA (400 × 250) |

**Lista de piezas [PROPUESTO]:**

| Pieza | Origen | Cant. por testera |
|---|---|---|
| Viga con 4 ruedas, ejes y rodamientos | Comprada | 1 |
| Motorreductor | Comprado (viene con la testera) | 4 |
| Bases roscadas -UT de BLT, BS y BSR | Chapa por láser, soldada a la testera | Según el CAD |
| Garra antivuelco | Taller | [DESCONOCIDO] |

### 4.B Testera del carro (10.04.02) — diseño propio, Rev. 0 [PROPUESTO]

- **Función:** apoyo del carro sobre el puente, con traslación en U por el puente. Nunca se mueve el carro de costado mientras avanza el puente [DECIDIDO 08/11].
- **Cajón:**
  - Dos almas PL ½″ × 280 × 3200, con 132 mm de separación interior.
  - Ala superior PL ½″ × 200. Ala inferior solo entre ruedas.
  - Diafragmas a ±1060 y ±612,5. Placas de extremo a ±1600.
- **Ruedas:** DRS colgados de 2 pines Ø35 f7 de 42CrMo4. **2 DRS por testera.** La testera +Z lleva las 2 motrices y la −Z las 2 libres. Entre ejes 2500.
- **Eje estriado:** W50×2×24 + Ø40 k6, con chaveta 12×8×70.
- **Accionamiento:** 2 motorreductores de 0,75 kW, 4 polos, con freno ≥ 15 N·m, i ≈ 35, eje hueco Ø40, pendulares con brazo de reacción. El reductor sería Lentax KL o F, pero está **sin confirmar** (falta la respuesta de Lentax y la clasificación ATEX) → **no hay CAD del fabricante**. El soporte de par «A40» del DRS no se monta.
- **Antivuelco:** gancho PL 1″ con 4 M20 10.9 en los extremos de la testera. Patín de bronce o UHMW bajo el ala del HEB120, juego vertical de 5 mm.

---

## 5. Vía

### Vía del puente

| Elemento | Dato | Etiqueta |
|---|---|---|
| Riel | DIN 536 **A75**, grado 880, voestalpine, barras de 12 m | [DECIDIDO 26/11] |
| Apoyo | Durmientes de hormigón **a medida**, simplemente apoyados en la tosca. Se descartan las excavaciones, los durmientes de fábrica enteros o cortados y el lastre | [DECIDIDO 25–27/11] |
| Medidas, separación y armado del durmiente | Molde del monoblock, largo ≈ 1 m, altura reducida, ancho fijo. Separación y peso sin definir | **[DESCONOCIDO]**: espera al proveedor |
| Fijación | La estándar del mercado, la que provee el mismo proveedor | [DECIDIDO]; modelo [DESCONOCIDO] |
| Piso | Tosca compactada; admisible 2 kg/cm² | [DECIDIDO 25/11] |
| Largo de vía | 12 m por vía según el 25/11. Antes se habló de 26 m | Confirmar |
| Trocha | La define la luz del puente (20,5 m, más lo que se alargó la junta central) | Valor exacto entre ejes de riel **[DESCONOCIDO]**: leerlo del CAD |
| Cuánto sube la cabeza del riel | Sin definir | [DESCONOCIDO] |
| Topes de fin de vía | Apretados al riel A75, no soldados | [DECIDIDO 01/12] |
| Antivuelco | Garra del puente bajo la cabeza del A75, con anclaje a la tosca permitido | [DECIDIDO]; detalle [DESCONOCIDO] |

### Riel del carro
- **Material:** macizo 2¼″ de SAE 1045 laminado, soldado directamente al HEB120 [DECIDIDO 26/11]. La sección exacta está en [DESCONOCIDO] (ver S7).
- **Perforaciones:** el macizo no se agujerea en el taller [DECIDIDO 27/11].
- **Empalme en la junta central:** [DESCONOCIDO].

---

## 6. Configuraciones

- **E / H [DECIDIDO]:** son las **dos mitades del puente**, diferenciadas por su lado de la junta central.
  - **E = Encastre:** mitad A (z < 0). Lleva las **lengüetas** PL ½″ pasantes.
  - **H = Horquilla:** mitad B (z > 0). Lleva las **horquillas**, pares de PL ¼″ que abrazan la lengüeta.
  - Un puente = 1 Medio en configuración E + 1 Medio en configuración H.
- **Otras configuraciones [PROPUESTO]:**

  | Dónde | Configuraciones | Para qué |
  |---|---|---|
  | `10.04.02` Testera del carro | **M / L** | Motriz o libre |
  | `10.04.03` Contrapeso | Por carga | Losas de 35, 38 o 40 kN |
  | `10.03 - Montaje` | 5 posiciones del carro | Interferencias y planos de montaje |

- **Lo que no conviene hacer configuración [PROPUESTO]:**
  - **Puente 1 y puente 2:** el diseño es el mismo, así que se resuelve con la cantidad en el BOM.
  - **Lado guía y lado libre de la vía:** las 4 ruedas tienen la misma garganta y el mismo riel A75.
- **[DESCONOCIDO]:** si las dos testeras del puente son simétricas o espejo, según de qué lado queden los motores.

---

## 7. Producción y entregables

| Ítem | Estado |
|---|---|
| Perfiles del puente y del carro | Orden de compra emitida, con +2 tiras por perfil [DECIDIDO, nov] |
| Chapas de las llaves de la unión central | **Hechas**. Cambiarlas implica mucho retrabajo; por eso no hay contraflecha [DECIDIDO 26/11] |
| Roscado de las chapas (empalme del riel E1, chapa interior de 1¼″) | Mandado o hecho. **No se puede roscar nada más** [DECIDIDO 26/11] |
| G8 (cartelas con terminación recta) y R-ALA | **Cortadas**. Se usan como están [DECIDIDO 01/12] |
| Bases roscadas de 1¼″ de las bridas a la testera | Federico cree que ya están fabricadas, pero no soldadas (01/12). Ese mismo día decidió que **las chapas abulonadas pasan a F-36 porque todavía no estaban cortadas** → **[DESCONOCIDO]** qué piezas exactas están cortadas |
| Corte láser de bridas y gussets | Cotizado con GLO Industrial (cotizaciones B = bridas y G = gussets) |
| Testera de 80 t | Compra decidida. Falta entregarle al fabricante los **planos con la ubicación de los agujeros** |
| Planos emitidos que conozco | VR-01 Rev. 1 (vía), VC-01 y VC-02 Rev. 0 (vía del carro, opciones ya superadas) |
| Planos de taller del puente | [DESCONOCIDO] |
| Próximo | Planos para el fabricante de la testera, DXF de las chapas F-36, tabla de soldaduras con criterio de cotas (pedido el 30/11), memorias de uniones y de fatiga |

---

## 8. Convenciones a confirmar

| Tema | Lo que sé | Propuesta |
|---|---|---|
| **Material** | Perfiles y gussets: **F-24** (IRAM-IAS U 500-503, tabla 1: R_e 235 MPa con e ≤ 16 y 225 MPa con 16 < e ≤ 40; R_m 340–470 MPa). **Chapas abulonadas de bridas: F-36** desde el 01/12 (R_e 355 / 345; R_m 490–630). Riel del carro: SAE 1045. Pines y ejes del carro: 42CrMo4 +QT (propuesto). DRS: fundición nodular GGG 70. Riel A75: grado 880 | **[PROPUESTO]** Crear una librería de materiales propia, con «F-24 IRAM-IAS U500-503» y «F-36 IRAM-IAS U500-503» y valores leídos de la tabla 1. Reemplazar «Plain Carbon Steel», porque hoy la masa coincide pero la propiedad de texto y el material de SW no. El BOM tiene que leer el material de SW, no un texto aparte |
| **Terminación** | Federico **cree** que todo va con pintura en polvo al horno (01/12). Se decidió no granallar (16/11), pero el 01/12 reconsidera granallar las caras de contacto | **[DESCONOCIDO]**: propiedad «Terminación» vacía hasta confirmar |
| **Propiedades obligatorias** | Código (vinculado al grabado), descripción, material | **[PROPUESTO]**: agregar Espesor (formato `Chapa 1/4" (6.35mm)`), Proceso (*Láser proveedor / CNC tubos / Taller / Comprado*), Proveedor, **Estado** (*Provisorio / Liberado / Fabricado*), Revisión y Cantidad por puente |
| **Formato de planos y BOM** | En la nube solo tengo el formato de las memorias (LaTeX), no el de los planos | [DESCONOCIDO] |
| **Colores de los display states** | No se habló | [DESCONOCIDO]. **[PROPUESTO]** Usar el código de los esquemas de las memorias: naranja `#d85a30` para piezas nuevas o modificadas, y un color fijo para *Provisorio* y otro para *Comprado* |

---

## 9. Decisiones abiertas

| Tema | Respuesta |
|---|---|
| ¿Las chapas E/EI/ES/H/HI/HS van dentro del Lateral o como bridas aparte? | Las chapas van **soldadas a su mitad**, así que van **dentro del Lateral**, por configuración. Son llaves de horquilla, no bridas [DECIDIDO: el concepto (sin bridas en la unión central, 16/11)] [PROPUESTO: la ubicación en el árbol] |
| ¿Refuerzo y Testera existen solo en H o en las dos? | Cada mitad termina en su testera. Por eso el Refuerzo (diagonal a la BSR) y las bridas a la testera van en **las dos** (E y H). La testera en sí sale del Medio y pasa a `10.03.02` [PROPUESTO, por geometría; confirmar contra el CAD] |
| Unificación de CVC-1/CVC-2, G3 = G4, G1 = G2, G9 vs G8, largos de R-ALA, CBC/CTC | No se conversó → **[DESCONOCIDO]**. Restricción ya decidida: **G8 y R-ALA están cortadas** y no se tocan; cualquier unificación vale solo para piezas sin cortar y sin cambiar códigos ya grabados |

---

## 10. Prioridades

| # | Qué | Por qué primero |
|---|---|---|
| 1 | **Testera del puente** como `10.03.02`. Viga provisoria con las cotas confirmadas (aclarar 250 vs 280), bases -UT y agujeros | El fabricante necesita los planos con los agujeros. Es la pieza más cara del sistema y no se reemplaza |
| 2 | **Chapas abulonadas en F-36** (BLT, BS, BSR): material, propiedades y DXF | Están por cortarse (GLO) |
| 3 | Cerrar el **Medio E/H**: chapas de la unión central dentro del Lateral, dar de baja `.08.09` y agregar el riel 2¼″ | Ya hay piezas fabricadas; hay que proteger los códigos grabados |
| 4 | Esqueleto vacío de **10.04** y de la **librería Comerciales** (mover DEMAG) | No tiene costo y ordena todo lo que viene |
| 5 | **Carro:** bastidor con marcos a ±730 y sillas, después la testera Rev. 0 | Hace falta para la segunda verificación de RISA |
| 6 | **Vía** `10.03.03` | Espera el durmiente del proveedor |

**Piezas que conviene dejar como provisorias marcadas** (Estado = *Provisorio* y color de display state):
- Viga de la testera de 80 t, hasta tener el plano del proveedor.
- Los 4 motorreductores de 7,5 HP: envolvente con caja 1:30.
- Motorreductores del carro.
- Durmiente y fijación.
- Garras del puente y del carro.
- Topes.
- Canasto del contrapeso.
- Portacables.

---

## Preguntas que solo Federico puede responder

1. ¿La viga de la testera de 80 t mide **400 × 250 o 400 × 280**? ¿Hay plano del proveedor con el entre ejes real?
2. ¿Qué choque exacto obligó a modificar el **Refuerzo, la BSR y el G6**? ¿Esas modificaciones afectan piezas ya cortadas?
3. ¿Qué piezas de bridas están **cortadas o fabricadas hoy**: las bases roscadas -UT, las placas -G? ¿Cuáles pasan a F-36?
4. ¿En el desarme mensual se sueltan también las **bridas a la testera** o solo la unión central?
5. Riel del carro: ¿**□2¼″ o 2¼″ × 1¼″**? ¿Cómo se resuelve en la junta central?
6. ¿Los motores de la testera del puente van **del mismo lado** en las dos testeras? Es decir, ¿son piezas iguales o espejo?
7. Largo de cada vía del puente: ¿**12 m o 26 m**? ¿Cuánto puede subir la cabeza del riel?
8. ¿Qué significan **BPJ (P, R) y N1**? ¿Qué distingue **G1 y G2** dentro de BLT-G, BS-G y BSR-G?
9. ¿Terminación definitiva: **pintura en polvo**? ¿Se **granallan** las caras de contacto?
10. Formato de planos y BOM, y código de colores de los display states.
11. ¿Las bridas siguen como subensambles aislados aunque la base -UT se suelde a la testera comprada? (Ver O3.)
12. ¿Hay que modelar la **garra antivuelco del puente** contra el A75? ¿Quién la diseña y con qué anclaje?

---

## Observaciones sobre la organización

- **O1. «Scrapper» y «Testera» confunden.** En la ingeniería del proyecto el 10.03 es «el puente», y hay dos testeras distintas. Recomiendo que la **descripción** del producto diga «Puente redler» o «Puente Scrapper». No hace falta tocar el código ni el nombre de la carpeta.
- **O2. Largo del Medio.** La mitad del puente mide ≈ 10,25 m más la junta (la cara de la testera está en z ≈ −10 216 en el STEP del 18/11). Los «~12,3 m en Z» del prompt no cierran con eso. Puede que incluyan salientes u otra cosa: conviene revisarlo antes de armar el ensamble de montaje.
- **O3. Bridas aisladas frente al flujo de fabricación.** La base -UT se suelda **a la testera comprada** y la placa -G **al puente**. Las dos llegan a obra en bultos distintos. Si la brida queda como subensamble aislado, el BOM de fabricación de cada bulto no sale solo. Hay dos opciones:
  - **(a)** Mantener el subensamble de la brida para el plano de la unión, pero excluirlo del BOM y contar cada pieza dentro de su conjunto: -UT en `10.03.02` y -G en el Medio.
  - **(b)** Mantenerlo en el BOM y aclarar en el plano dónde se suelda cada pieza.

  Recomiendo la (a), pero lo decide Federico.
- **O4. Familias `.04–.07` libres.** Propongo usar `.04 Accesorios` y `.05 Apoyos cinta` en el Medio, en vez de crear nuevos módulos `.08`, porque son piezas chicas.
- **O5. Comprados sin código de proyecto.** Si se les da un código 10.03.x, el mismo DRS o el mismo A75 terminan con dos códigos. Un único lugar, `Comerciales/`, evita duplicados.
