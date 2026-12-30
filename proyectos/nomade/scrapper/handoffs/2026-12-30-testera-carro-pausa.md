# Testera del carro: pausa del 30 dic 2026

En pausa por pedido de Fede (30 dic, 15:58 ART).

## Hecho
- Las cuatro memorias (`memorias/testera-carro/rev-1/`) están rehechas con cuerpos libres, diagramas, tensiones y Mohr, sin modelo de placa. Cumplen el control de forma. Todo ≤ 0.80 por norma. Copia de trabajo en `/mnt/project-files/scrapper/carro/testera-nueva/memorias/borrador/`.
- `supuestos.csv`: seis supuestos pasaron a exigencias (D-CR60) y S-CR62 quedó sin objeto.

## Pendiente, en orden
1. Revisión independiente de las cuatro memorias: se cortó sin informe. Hay que lanzarla de nuevo. Hasta entonces, «a verificar».
2. Recompilar la memoria 2: se corrigió `calculo.py` línea 98 (147.07 contra 146.9 MPa en la banda del cajón junto a la rueda) y el PDF todavía es anterior a ese cambio.
3. S-CR58 (el alojamiento cede 0.005 mm): falta demostrar la cota por código. S-CR31, 49 y 65: actualizar el texto en `supuestos.csv`.
4. Actualizar `memorias/INDICE.md` (filas de la testera) y `ESTADO.md`; quitar los PDF de figuras que ya no se usan en `memoria-2/` y `memoria-3/`.
5. Copiar los cuatro PDF a G:. **Los que están hoy en G: son los anteriores.**
6. Al entregar, aclarar: la tensión de contacto (Hertz) va en la memoria de rueda y riel; el rango de fatiga del soporte usa solo las ruedas motrices; fuerzas nuevas para el pedido del KL2 (6.7 kN en servicio, 9.4 patinando, 4.4 a lo largo del eje).
