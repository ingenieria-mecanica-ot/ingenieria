# Control con nudo en K con cartela (Ladendorf y otros, 2024)

**Estado:** a verificar, sin revisión independiente. Corrido el 25 dic 2026 en Code_Aster 17.4.22.
**CONTIENE SUPUESTOS A VERIFICAR:** radios de los tubos 2t (EN 10219, no están en el trabajo) y contorno de la cartela medido sobre la figura 3.

Fuente: P. Ladendorf, S. Herion, M. Winkler y A. Dürr, Procedia Structural Integrity 57 (2024) 589–597, doi 10.1016/j.prostr.2024.03.065.
Geometría 3: cordón 100×100×6, diagonales 80×80×4 a 45°, luz 25, cartela de 6 (variante 2, pasante por las diagonales). El trabajo no modela los cordones de soldadura; acá tampoco.
Es la geometría que el trabajo además ensayó. En proporciones, la más parecida al nudo inferior NS-2 (larguero 120×120×6,35, diagonales 80×80×6,35: β 0,67, τ 1,0, 2γ 18,9) es la geometría 5 (β 0,67, τ 1,0, 2γ 15), que no se corrió.

## Factor de concentración, malla de 2 mm

| Carga y pieza | Sin cartela: nuestro / publicado | Con cartela: nuestro / publicado | Efecto de la cartela: nuestro / publicado |
|---|---|---|---|
| Axil en diagonales, cordón | 3,61 / 3,13 (+15 %) | 3,22 / 2,61 (+24 %) | −11 % / −17 % |
| Axil en diagonales, diagonal, caras planas | 6,3 / 4,96 (+27 %) | 5,0 / 3,84 (+30 %) | −21 % / −23 % |
| Axil en diagonales, diagonal, dentro del radio de la esquina | 10,4 / 4,96 | 7,3 / 3,84 | −30 % / −23 % |
| Tracción del cordón | 2,51 / 7,55 | 4,10 / 2,62 (+57 %) | no comparable |

- **Límite de 10 %:** no se cumple. Nuestros valores quedan por encima, del lado seguro, salvo en tracción del cordón sin cartela.
- **Tracción del cordón sin cartela:** la fórmula de CIDECT 8 (tabla E.2) da 2,34 y el nuestro 2,51 (+7 %). El 7,55 publicado se aparta de esa fórmula y de las otras cuatro geometrías del trabajo (1,82 a 3,34). Causa desconocida.
- **Contraste con las fórmulas de la tabla E.2 en axil:** 3,08 en el cordón y 5,15 en la diagonal, cerca de lo publicado (3,13 y 4,96).
- **Flexión parásita:** en las diagonales es 2 % o menos del axil; no explica la diferencia.
- **Malla:** de 3 a 2 mm, sin cartela cambia 7 % el cordón y 3 % la diagonal; con cartela, 7 % y 6 %. En la punta de la cartela con el cordón traccionado pasa de 5,03 a 4,10: no convergió.
- **Radio 1,5t en vez de 2t:** cordón 4,11 y diagonal 11,6 en la esquina. Influye.
- **Sin explicar:** el trabajo da sólo el máximo y no dice dónde lo lee. Si no lee dentro del radio de la esquina, la comparación válida es la de las caras planas.

## Qué se concluye
1. El método reproduce el efecto de la cartela sobre la pared del cordón: la tensión baja.
2. El valor absoluto junto a la unión, sin cordón modelado, no queda validado a 10 %. No se usa para verificar.
3. Ensayos del trabajo (fig. 10, resistencia media, geometría 3): los nudos con cartela resistieron más a fatiga que el nudo sin cartela en todas las series.
