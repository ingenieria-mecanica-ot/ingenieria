# Carro del redler: uniones de las diagonales con sus momentos (29 dic 2026)

**Estado: cartelas verificadas con RISA V18 y con dos revisiones independientes.** Falta lo que figura en «Abierto». V18 = V16 con el travesaño entre pivotes (D-CR31) y los tubos 50×50 de 4.75 mm (D-CR33). Las memorias emitidas del carro siguen con V15 y sin momentos: sus cartelas no valen como cerradas.

## Por qué
D-107 anula los momentos de punta de las diagonales y se decidió para el puente. En el carro, sin esos momentos la columna 50×50 llega a 1.50 (`../_cargas-v26/RESULTADOS.md`). Por eso las uniones se verifican con los momentos.

## Resultado (uso; cartelas de 6.35 mm y G6 de 9.53 mm)
Rige la versión articulada: G5 y G6 no reciben flexión de costado (S-CR43). La rígida es el control.

| Cartela | Articulada: resistencia | Articulada: fatiga | Rígida: resistencia / fatiga |
|---|---|---|---|
| G15, sin tapa | 0.94 (0.47 con tapa en M125 y M127) | 0.21 | 0.93 / 0.20 |
| G3 | 0.85 | 0.78 | 0.85 / 0.74 |
| G6 de 9.53 mm, con tapa en M14 y M16 | 0.84 | 0.66 | 2.94 / 3.50 |
| G9 | 0.75 | 0.94 (tensión máxima) | 0.72 / 0.86 |
| G7 | 0.62 | 0.82 (tensión máxima) | 0.62 / 0.82 |
| G10 | 0.64 sin tapa | 0.36 | 0.64 / 0.35 |
| G5 | 0.18 | 0.18 | 1.10 / 1.14 |
| Resto | hasta 0.53 | hasta 0.58 | |

Barras: la más usada es M16, 0.819 (rígida: M14, 0.784). Travesaño TP1: 0.63. Uniones de tubo contra tubo: 0.55; 14 de ellas apoyan a menos de 49 mm de un extremo libre y llevan la reducción de K1.4 (hasta 0.51).

**G6 en otros espesores, articulada y con tapa:** 6.35 mm, 1.45 (no verifica); 12.7 mm, 0.80.

## Tapas
AISC 360-22 K1.4 reduce a la mitad la resistencia cuando la chapa está a menos de B√(1−β) de un extremo sin refuerzo, y el comentario admite una tapa soldada en todo el borde. En el STEP V8 las puntas delanteras de los largueros M14 y M16 están abiertas, con 36.8 mm libres contra 40: sin tapa, G6 da 1.67. Son **dos tapas**. M182 también queda corto (22 mm contra 32), pero G10 verifica con la reducción. Los tubos M125 y M127 terminan abiertos a 10 mm de G15 (se piden 76.8): verifica sin tapa, 0.94, y baja a 0.47 con ella. Propuesta: tapar también esas dos puntas.

## Cómo se calcula
- Pared del tubo: N/Rn + M/Mn ≤ 1 (D-153), con Mn de las ecuaciones 9-32 y 9-34 del Manual AISC 15.ª.
- Chapa y cordones: fuerza, momento en el plano, flexión de costado y torsión. Cateto según D-146: 4.75 mm sobre el tubo de 50 y 6.35 mm sobre el de 80.
- G10, dos apoyos: el momento va como par entre ellos en la pared; los cordones toman el mayor de los dos repartos.
- Reportes: Drive `10.04-Carro Redler\RISA\_Archivo\V18_en_revision`, versiones rígida y articulada (flexión de costado liberada en la punta con cartela de M169 a M172, M238 y M239).

Para repetirlo: `python3 lib/momentos.py "<rígida>.txt.xz" "<articulada>.txt.xz" 9.53 tapas=M14,M16 [t=espesor de las demás]`.

## Alcance
Entran las 43 combinaciones I, II y III de ISO 5049-1, en 54 cartelas y 78 uniones de tubo contra tubo. Quedan afuera las otras 31 combinaciones (vuelco y auxiliares); corridas como control, ningún máximo sube.

## Abierto
1. Unión del travesaño TP1 con los largueros (59.4 kN, a 70 mm de G6): sin calcular, y un tanteo de la revisión da de 0.90 a 1.3 en la pared del larguero. La calcula el hilo del carro.
2. Punta de las barras M129 y M130 en la placa EN1 del pivote: solo se verificó con fuerza axial. Con V18 lleva además 0.78 kN·m. Va con el rediseño del pivote.
3. G3, G6, G7, G9, G15 y el larguero M16 pasan el 0.80 de un diseño nuevo (D-152), aunque verifican hasta 1.00.
4. La V18 pasa a `V_Actual` cuando se cierre el carro; después se corre el puente entero otra vez.
