# Unión cinta–puente: qué dibujar en el CAD del puente

Diseño vigente: D-UC3 (28 dic 2026) y D-UC7. Memoria Rev. 8 (`../rev-8`). Medidas en mm. «Hoy» se midió en `STEP\Uniones\UCP - Fijo.STEP` y `UCP - Movil.STEP` del 24 dic.

## 1. Apoyos (22 por puente)
Posición a lo largo del puente desde su centro; positivo hacia el motriz de la cinta. En cada posición hay dos apoyos, uno por lado.

| Tipo | Posiciones | Cantidad |
|---|---|---|
| Fijo | +10369 (barras M306 y M308 de RISA) | 2 |
| Deslizante | ±119, ±2169, ±4219, ±6269, ±8319 | 20 |

En `10.03.01.05 - Apoyos cinta` son las configuraciones `Fijo` y `Movil`. **El cambio es solo en `Movil`.** M646 y M647 (±119, lado del redler) no llevan nada distinto.

## 2. Cambios en `Movil`

| Pieza | Hoy | Nuevo | Por puente |
|---|---|---|---|
| Asiento, `Apoyo Horizontal` AHM | 150×200×6.35, agujero Ø22 | 150×200×12.7, **sin agujero** | 20 |
| Poste, `Columna 80x80x6.35` CUCM | largo 197.3 | largo **190.95**, igual a CUCF | 20 |
| Grapa, `Apoyo Horizontal` AHG | 80×64×12.7 | se elimina | 20 |
| Suplemento, `Apoyo Horizontal` AHS | 63.5×80×19.05 | se elimina | 20 |
| M20×70 ISO 7412, tuerca ISO 7414, 2 arandelas ISO 7416 (`KBP M20x70_UC`) | 1 juego | se elimina | 20 juegos |
| Clip soldable VA 105/36/13 | no está | 1, comercial | 20 |

- La cara superior del asiento **no se mueve**: 6.35 + 197.3 = 12.7 + 190.95 = 203.65 sobre la TS. La cinta conserva su altura.
- Material de asiento y poste: el actual (chapa F-24, tubo TE-20). Contorno del asiento: rectángulo, sin chaflanes.
- No hay mano: asiento y clip son iguales en los dos lados; el apoyo entero gira 180°.
- Sin cambio en `Movil`: calce AHC 20×180×6.35, chapa vertical 80×200×9.525, refuerzos `Refuerzo UC`, cartelas G10.

## 3. Posición del clip
Desde bordes y caras vecinas (`plano-clip.pdf`):
- frente de la base a **7** de la punta del ala de la UPN 140;
- fondo de la base a **12.5** del borde del asiento;
- centrado en los 200 del asiento: 64.5 + 71 + 64.5.

Control: de la cara de la chapa vertical que toca la UPN al frente de la base hay 60 + 7 = 67.

## 4. Clip
- STEP simplificado: `clip-va105-36-13-simplificado.step` (lo arma `clip_step.py`), en `/mnt/project-files/scrapper/union-cinta-puente/clip/`, con la ficha del proveedor.
- De la ficha: base 45×71×20, tapa 74×60, alto de la tapa 36, alto total 48, goma 13, M16 8.8, St 52-3. **A escala del dibujo de la ficha:** eje del M16 (16.6 desde el frente de la base), chaflán, espesor de la tapa, pestaña, tuerca y ancho de la goma.
- Origen del STEP: centro del frente de la base, sobre el asiento; +X se aleja del ala, +Z hacia arriba.
- La goma se aplasta contra el ala: una interferencia menor que 1 mm entre goma y UPN es esperable.
- Va en `Comerciales`. Peso de catálogo: 0.735 kg.

## 5. Datos de cordones y bulones (no se dibujan)
- Clip–asiento: filete de cateto 6 en el fondo, los dos lados y el chaflán de la base; **sin cordón hacia el ala**.
- Resto de la unión: filete 6 como mínimo donde el espesor lo permite (D-102).
- M16 8.8 del clip, 175 N·m, viene con el clip. En los fijos siguen 2 M20×50 10.9 por apoyo, pretensado 179 kN.

## 6. Fijos: sin cambio
Ya coinciden con la Rev. 8: asiento AHF 100×200×12.7, chapa vertical 80×200×12.7 con 2 Ø22, poste CUCF 190.95, 2 M20×50.

## 7. Qué está cerrado y qué no

| Tema | Estado |
|---|---|
| Sección 2 a 4 | **Cerrado.** Aprobado por Fede (D-UC3, D-UC4, D-UC7). Se dibuja. |
| 4 agujeros Ø22 en el alma de la UPN 140, en los 2 fijos | Medida definida: 2 por fijo, a ±60 del centro del apoyo y a 50 sobre la cara del asiento (43.65 sobre la cara inferior de la UPN), alineados con los de la chapa vertical. Van en la CT Móvil, **no en el puente**: por ahora no se dibujan (D-UC8). |
| 3 soportes de retorno de la cinta | Son de la cinta. Definido cuánto se corren: −4219, 21 hacia el tensor; +6269, 145 hacia el motriz; +8319, 129 hacia el tensor. Vale solo con el orden de módulos 2-2-6 (girado 180°)-2-3-2-3 desde el tensor. Por ahora no se dibujan (D-UC8). |
| Llave en la tuerca del M16 | **Cerrado.** En +4219 entra: 76.6 libres al costado y nada arriba. En −2169, lado +x, una placa de la cinta deja 22 sobre la punta del bulón: llave de boca, de costado. |

## 8. Control al terminar
Exportar `UCP - Movil.STEP`, `UCP - Fijo.STEP` y el conjunto `Union Cinta Puente`. El hilo de la unión los controla contra este archivo.
