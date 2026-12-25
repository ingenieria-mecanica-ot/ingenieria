# Clip soldable VA 105/36/13 en los 20 deslizantes (22 dic) — A VERIFICAR (D-UC2, modelo sin adoptar)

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

## Elección del modelo (25 dic, `comparar.py`, STEP UCP-M del 24/12)
El STEP confirma asiento 150×200×6,35, poste 80×80 y 64,5 libres de la punta del ala al borde. Agujero Ø22 en x = 70 (la Rev. 6 usa 68). Los 20 apoyos tienen libre el lugar del clip y del nervio.

| | VA 105 | VA K16 | VA 205 |
|---|---|---|---|
| Ancho que pide / hay | 59 / 64,5 | 61 / 64,5 | 55 / 64,5 |
| Base tapa el agujero Ø22 | sí | no (llega a 78,5; el agujero a 81) | sí |
| Goma más cercana | 13: aplasta 0,4 | K/33/14: aplasta 2,5 | sin dato en la ficha |
| Cordón de la base | 0,61 | 0,73 | 0,63 |
| Asiento a resistencia, ancho 80 | 0,54 | 0,59 | 0,63 |
| Asiento a fatiga (K4, ancho 80) sin / con nervio | 2,43 / 0,25 | 2,64 / 0,27 | 2,80 / 0,29 |
| Asiento a fatiga con 12,7 de espesor, sin nervio | 0,61 | 0,66 | 0,70 |
| Precio unitario / 22 unidades, sin IVA (cotización 25 dic) | 14,49 € / 318,78 € | 14,49 € / 318,78 € | 22,89 € / 503,58 € |

**Recomendado:** VA 105/36/13 con asiento de 12,7 sin agujero; el poste pasa a 190,95, igual que en los fijos (una medida menos). El nervio queda para el caso de que los asientos de 6,35 ya estén cortados.

Ancho 80 = cara del poste, el único borde donde el asiento volado tiene apoyo: con los 200 enteros se sobrestima. Nervio supuesto: 6,35 × 50 de alto. Faltan: cordones del nervio y pared del poste, sección del nervio a lo largo, medidas del clip con la muestra, revisión independiente.
