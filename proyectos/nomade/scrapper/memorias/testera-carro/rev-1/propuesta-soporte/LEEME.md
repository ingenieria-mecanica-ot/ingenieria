# Propuesta: soporte del motor con cara flexible (S-CR66)

**Estado: DESCARTADA (Fede, 29 dic 21:32 ART).** Partía de un error: los 377 MPa del soporte vigente contaban solo 44 mm de ancho en el pie de la cara. Con el modelo por láminas (`soporte_vigente.py`) y todo el empuje de RISA en el soporte, la chapa de 12.7 verifica: resistencia 149 MPa contra 211.5 (0.70), fatiga del caso I 61 MPa contra 106 (0.57). Queda abierto: momento en la punta del eje 1.65 kN·m (la memoria 3 usa 0.77), empuje axial en el KL2 7.9 kN contra 7.52, tensión local en el borde de los suplementos (no converge). Empuje en ruedas motrices: caso II 7.9 kN, caso I 1.95 kN de servicio (`empuje_motrices.py`). Lo que sigue es la propuesta tal como se presentó.

No está aplicada en `testera.py`, `calculo.py` ni en las memorias 1 y 3.

**Motivo.** El tornillo de la punta aprieta el eje hueco del KL2 contra el eje. El eje se corre hasta 0.5 mm a cada lado por el juego del 22216 fijo, y el soporte vigente (cara de 12.7 con 4 M16) no lo admite: 377 MPa con 0.3 mm, contra 211.5.

**Cambio.** Cara vertical de 6.35, abierta en U hacia arriba (R115, brazos de 55), con 2 M16 × 40 8.8 pretensados a ±140 y 95 sobre el eje. Suplementos de 6.35 × 50.8 × 46 (y = 72 a 118) con el canto redondeado. Alma y pared: 2 agujeros en lugar de 4. La placa horizontal, los nervios, las patas, la punta del eje y el casquillo no cambian. Soporte: 11.3 kg en lugar de 14.0. `testera.patch` da la geometría: sin choques y con desarme libre.

| Punto (AISC 360-22) | Valor | Límite | Uso |
|---|---|---|---|
| Resistencia, borde del suplemento, 1.2 × rueda patinando + 0.5 mm | 157 MPa | 211.5 | 0.74 |
| Fatiga, borde del suplemento, nominal (caso 2.1, cat. B) | 115 MPa | 148 | 0.78 |
| Fatiga, brazos (caso 1.1, controlados como cat. B) | 104 MPa | 148 | 0.70 |
| Fatiga, fondo de la U (caso 1.3, cat. C) | 54 MPa | 106.4 | 0.51 |
| Fatiga, pie junto al cordón (cat. C) | 65 MPa | 106.4 | 0.61 |
| Fuerza radial en el eje hueco | 8.1 kN | 13.0 | 0.62 |
| Momento en el rodamiento | 0.38 kN·m | 0.60 | 0.63 |
| Pandeo de los brazos, factor crítico | 2.7 | – | – |

Rango de fatiga: caso I con par invertido y ±0.5 mm en todos los ciclos (1.15e6).

**A cerrar al aplicarla:**
- Interpretación: los brazos rectos se clasifican como 1.1, aparte del fondo de la U. Como cat. C darían 0.97.
- El pico local en el borde del suplemento no converge con la malla (136 MPa); se usa la tensión nominal.
- El corrimiento no incluye el juego del anillo Seeger. Un 3 % más de corrimiento agota el margen de 0.80.
- Corte y deslizamiento de los 2 M16, barrido de rosca en la pared, alma con 2 agujeros.
- Montaje: el reductor se sostiene con aparejo hasta enchufarlo en el eje. Colgado solo del soporte, la chapa fluye (283 MPa).
- Aplicar `arandela.patch` con r_c = 8.5, K = 0.12 como cota baja, barrido de rosca y vástago de 45.

`fe.py`, `sol.py`, `ext.py`, `s2.py`, `s3.py` y `u.py` son el control por láminas de la revisión independiente; se corren desde `rev-1/` y requieren ajustar la ruta de importación. `soporte_hoja.py` es el modelo de barras inicial.
