# Estándar de memoria de cálculo (formato C)

Vale para toda memoria del proyecto Nómade desde el 14 dic 2026 (decisiones D-89, D-95 y D-96 del scrapper). Ejemplo de referencia: `herramientas/calcbook/metodologia/ejemplo-nudo1/memoria.py` (cálculo con `herramientas/calcbook/motor/aisc.py`) y su PDF en `/mnt/project-files/herramientas/calcbook/memoria-G8-formatoC.pdf`. Parte de `plantillas/plantilla_memoria.tex` (marca Laurus): no se inventan maquetas propias.

## 1. Estructura
1. **Portada:** logo, título, tabla de verificaciones con su DCR (la que gobierna en negrita), normas, archivo de cálculo, revisión. Recuadro "CONTIENE SUPUESTOS A VERIFICAR" solo con los supuestos vigentes.
2. **Objeto, alcance y revisiones:** qué se verifica y qué queda fuera. Tabla de revisiones: Rev., fecha y alcance de la emisión (nada más).
3. **Normas y documentos:** norma, edición, uso, si rige o es control. Debajo, las interpretaciones (I-NN), cada una con su decisión interna.
4. **Datos de entrada:** esquema del conjunto acotado (cotas del STEP), datos agrupados por pieza con superíndice (G8, PR, w…) y **tabla de nomenclatura**: símbolo, qué es, unidad, origen.
5. **Resumen de verificaciones:** tabla verificación / estado de carga que gobierna / demanda / capacidad / DCR / OK, y desglose de factores del proyecto.
6. **Demanda:** de dónde sale cada fuerza (RISA, barra, nudo, combinación), geometría del método usado paso a paso, diagrama de cuerpo libre y control de equilibrio.
7. **Verificaciones:** una banda por modo de falla (título, combinación, demanda, capacidad, DCR, estado). Dentro, pasos.
8. **Supuestos vigentes y pendientes.** Referencias.

**Propuestas de cambio (Fede, 25 dic 2026).** Si la memoria recomienda cambiar una pieza, el cuerpo verifica la geometría vigente, también cuando no verifica. La última sección, «Propuestas», reúne las alternativas calculadas (varias si es posible) en una tabla con sus usos, la geometría de hoy como primera fila y una sola recomendada. No se pide confirmación aparte.

## 2. Cada paso de cálculo
- Título en negrita y **una línea** que dice qué se calcula y para qué, en lenguaje llano.
- Ecuación **en bloque**: fórmula general → valores con unidades → resultado (el final, enmarcado).
- Referencia a la derecha, en gris: norma, edición y cláusula, tabla o ecuación.
- Esquema de línea chico con **solo la magnitud de ese paso en rojo**.
- Ningún número sin origen: es un dato de la tabla de entrada o el resultado de un paso anterior, nombrado.

## 2 bis. Desarrollo completo y diagramas obligatorios (Fede, 30 dic 2026)
El cálculo se escribe como un ejemplo resuelto de Shigley: con la memoria sola, alguien lo rehace a mano y llega al mismo número. El orden de cada pieza es siempre el mismo:

1. **Pieza y función:** qué hace, cómo se apoya y qué la carga, con un esquema acotado.
2. **Cuerpo libre:** la pieza sola, con todas las fuerzas y momentos de afuera y su valor. Debajo, las ecuaciones de equilibrio con los números puestos y la suma que da cero.
3. **Esfuerzos internos:** diagramas de axial, corte, flector y torsor, alineados debajo de la pieza, con el valor en cada salto y en cada sección que se verifica. En barras del modelo estructural se dibujan los valores que reporta el modelo, sin interpolar.
4. **Secciones críticas:** se listan todas (cambio de diámetro, chavetero, borde de cordón, agujero) y se dice por qué se verifica cada una.
5. **Tensiones en los puntos de la sección:** la cara cortada con la distribución de cada tensión, la expresión de cada una y el valor en cada punto que importa.
6. **Estado de tensión del peor punto:** elemento con sus tensiones, círculo de Mohr, principales y corte máximo; después, la tensión que pide la norma.
7. **Verificación por norma:** fórmula, valores, resultado y uso.
8. **Fatiga:** tensión máxima y mínima, ciclos, y la curva de la norma con el punto marcado.

| La memoria contiene | Lleva sin excepción |
|---|---|
| `union`: bulones, cordones, cartelas, bridas | Cuerpo libre por pieza, reparto por bulón o por cordón y un esquema por verificación |
| `barra`: perfiles de la estructura | Diagramas de esfuerzos y tensiones en los puntos de la sección |
| `eje` | Cuerpo libre, diagramas, tensiones y círculo de Mohr en cada sección crítica |
| `pieza`: chapa a flexión, nervio, soporte, cajón | Cuerpo libre, diagramas, tensiones y círculo de Mohr del peor punto |
| `contacto`: rueda y riel, rodillo, pasador apoyado | Lo que pide la norma y, al lado, la tensión de Hertz: franja de contacto, presión máxima y tensiones hacia adentro (Shigley, 11.ª ed. SI, 3-19) |
| `fatiga` | Ciclo de tensión y curva con el punto |

- El círculo de Mohr no se dibuja donde no dice nada: un bulón a corte puro o un cordón verificado por la fuerza resultante.
- Hertz se informa; decide la norma del mecanismo.
- **Sin modelos numéricos propios.** Una placa resuelta por mallas, diferencias finitas o franjas programadas no es cálculo analítico. Se usa la expresión de la norma, del manual o del libro. Si no existe una que cubra el caso, se declara y se propone el control con IDEA StatiCa o FEA, que va en su anexo.
- Los dibujos salen de `plugin/skills/memoria-calculo/esquemas.py` (cuerpos, cotas, cordones, `diagramas`, `elemento`, `mohr`, `contacto`, `sn`, `ciclo`). No se hacen otros por memoria.

## 3. Redacción (D-96)
1. **Impersonal:** "se verifica", "se adopta", "se toma". Nunca primera persona, nombres de personas ni "el responsable".
2. **Vocabulario fijo para el origen de un dato o criterio:** Decisión interna (D-NN), Supuesto (S-NN), Interpretación (I-NN), Proveedor, Fabricante, Tercero, Norma.
3. **Fórmulas nunca dentro de un párrafo.** En el texto solo puede aparecer un símbolo ya definido.
4. **Todo símbolo se define la primera vez** (tabla de nomenclatura) con su unidad y su origen.
5. **Párrafos de hasta tres renglones.** Lo que no entra va a una tabla o a un esquema.
6. **Escrita para alguien ajeno al tema:** cada paso dice qué se calcula y por qué antes de la fórmula; cada criterio, de dónde sale.
7. **Definitiva (D-95):** sin versiones previas, errores corregidos, iteraciones ni referencias al proceso de trabajo. Ese historial va a `LECCIONES.md` y al registro del subproyecto.

## 4. Esquemas
Dibujos de línea (contornos negros, cortes en zigzag, ejes de trazo y punto), color solo en el esquema del resumen. Sin superposición de flechas, cotas ni rótulos; rótulos dentro de las piezas. Cotas desde bordes de pieza (D-74). Compilación con 0 cajas desbordadas (Overfull).

Toda gráfica es vectorial y usa la letra del documento: se dibuja en TikZ con `esquemas.py`. Si una gráfica sale de matplotlib (vistas del STEP, curvas con muchos puntos), se exporta en `.pgf` o `.pdf`, nunca en PNG, con `font.family: serif`, `font.size` igual al del texto (11 pt) y el ancho definido en pulgadas a partir de `\textwidth`, sin escalar después con `\resizebox`. Las vistas 3D pesadas van en `.pdf` vectorial: en `.pgf` pueden pasar la memoria de LaTeX. (Fede, 30 dic 2026.) Las curvas se hacen con pgfplots, con leyenda y no con rótulos sobre las líneas. Los diagramas de esfuerzos llevan arriba la pieza con su apoyo y su carga (`diagramas(..., viga=...)`). Las cotas siguen la ISO 129-1: el valor va sobre la línea, sin cortarla; en las verticales, girado 90°. Ningún rótulo pisa una línea ni otro rótulo: `control_imagen()` lo revisa sobre el dibujo ya compilado y la memoria no se emite si falla; una figura escrita a mano se suma al control agregándola a `FIGS`.

## 5. Memorias de uniones (aprobado el 16 dic 2026, D-115)
Toda unión se verifica con el procedimiento de la skill `verificacion-estructural` (plugin `ingenieria`) y su memoria sigue el ejemplo de referencia. Además de lo anterior lleva:
1. **Identificación de la unión**, al comienzo de la demanda, en una tabla: barra que pasa, barras que terminan, pieza de unión, interfaces numeradas, unión tipo del Manual AISC, reparto de la fuerza y dónde termina la fuerza. Cada fila con su origen (CAD, Manual, norma).
2. **Demanda por interfaz** con el reparto de la unión tipo, diagrama de cuerpo libre y control de equilibrio. Cada fuerza va por una sola vía.
3. **Cadena completa de estados límite**: barra, conector barra–chapa, chapa, conector chapa–apoyo y la pieza que recibe (ala, alma o pared de tubo). La memoria no termina en el cordón.
4. **Tres chequeos por cordón**: metal de aporte y metal base de las dos piezas que une (AISC 360-22 J4.2; Manual AISC, parte 9, ec. 9-2 y 9-3).
5. **Esfuerzos leídos por código** del registro del modelo estructural (`datos.json` del nudo o unión), con su estado: posición, combinación, nudo y barra. Sin valores copiados a mano.
6. **Control con IDEA StatiCa**, si existe el modelo: uso parejo de cada cordón o fuerza por grupo de bulones contra el reparto de la memoria, a igual fuerza. El pico por elemento no se compara.
7. Fatiga y control ISO 5049-1 van en su propia sección o memoria, con las reglas del subproyecto.
8. **Vistas de conjunto al final** (pedido del 17 dic 2026, D-117), cuando el nudo tiene varias cartelas: los esquemas por cartela no cambian; al final de la memoria van todas las vistas del nudo completo y una vista o tabla con la designación de cada filete (cateto, largo y símbolo ISO 2553).
9. **Geometría real de la cartela** en los esquemas (contorno del CAD, con sus chaflanes y despuntes), siempre que se pueda.
10. **Unión desarmada** (22 dic 2026, D-120): un cuerpo libre por barra y por chapa, con el valor de cada fuerza y momento de interfaz, iguales y opuestos en la pieza vecina, y el punto de trabajo marcado. El control de equilibrio se muestra por pieza.

Ejemplos escritos del razonamiento: `plugin/skills/verificacion-estructural/ejemplo-nudo-cartelas.md` y `ejemplo-empalme-bulones.md`.

## 6. Antes de emitir
`python3 plugin/skills/memoria-calculo/control_memoria.py memoria.tex` tiene que terminar en «cumple la forma»: controla secciones, cuerpos libres, diagramas, Mohr, contacto, referencias, punto decimal, redacción y modelos numéricos. No controla que el cálculo esté bien. Después: checklist de las normas de trabajo §15, revisión independiente y control de este estándar punto por punto.
