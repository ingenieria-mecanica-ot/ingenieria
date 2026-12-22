# Clip soldable VA 105/36/13 en los 20 deslizantes (22 dic) — EN PAUSA (D-UC1), a verificar, no adoptado

**CONTIENE SUPUESTOS A VERIFICAR:** medidas leídas a escala del dibujo de la ficha (tapa 24,2 sobre el ala, tramos rectos de cordón de 26, altura del empuje 14, goma 13 aplasta ≈0,4).

Ficha de la unión:
- Piezas: UPN 140 (pasa), calce ¼″, clip (base 45×71 soldada + tapa + M16 8.8), asiento ¼″ 150×200, poste 80×80.
- Camino: UPN → tapa/goma (levantamiento) y frente de la base (empuje) → M16 → base → cordón a4 → asiento volado → filete asiento–poste → poste.

Resultados (`calc.py`, `fatiga_asiento.py`; esfuerzos RISA V19_V2 / V19_Roz por combinación):
| Chequeo | Uso |
|---|---|
| Cordón a4, aporte (AISC J2.4) | 0,61 |
| Cordón, metal base del asiento (J4.2) | 0,51 |
| Asiento volado, estático ISO, ancho 76 / 200 | 0,77 / 0,29 |
| Asiento volado en la cara del poste, **fatiga** K4, ancho 76 / 200 | **2,55** / 0,97 (solo M646 y M647; el resto ≤ 0,78) |

**Pendiente que también alcanza a la grapa vigente:** la memoria Rev. 6 verifica el asiento volado solo a resistencia (G4), no a fatiga. Con la grapa: K4, ancho 76 / 200 = 1,96 / 0,75 (M646, M647). El ancho del asiento que trabaja no sale de la norma: es una interpretación a definir. Arreglo propuesto: nervio bajo el asiento contra el poste en M646 y M647.
