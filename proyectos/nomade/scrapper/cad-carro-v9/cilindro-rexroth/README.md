# Cilindro Rexroth CDT3-MP1-80-36-100: cara que se veía transparente

- **Causa:** el alojamiento de la conexión de aceite es tangente al borde de la tapa y deja en el contorno de la cara una ranura de ancho cero (de z = 55 a 57.5 mm). SolidWorks calcula el sólido, pero no genera la malla de pantalla de esa cara. Viene del STEP de Rexroth; afecta a 2 caras, en x = −231 y x = −80 mm.
- **Arreglo:** operación «Abre ranura de ancho cero» en el cuerpo (0.2 × 0.1 × 2.7 mm sobre la ranura; quita 0.002 mm³). Guion: `reparar_cuerpo.py` (se corre con el entorno de la sesión de SolidWorks).
- **Control:** caras sin dibujar, de 2 a 0; volumen 2903161.52 mm³ y masa 16.32147 kg, iguales. Carro desde G:: 1368 componentes, 0 errores, 9528.56 kg, ninguna pieza movida.
- **STEP del carro rehechos** (539 y 639) con sus partes; MD5 en `_partes`. Releídos desde G:: 1393 sólidos, 19537 caras revisadas y ninguna sin dibujar en cada uno.
- **Respaldo:** `C:\ingenieria\respaldo-G-20261230-antes-cilindro` (9 archivos). Para volver atrás, copiarlos encima; sha1 en `pasado-a-G.csv`.
- **Capturas:** `hoy_iso.png`, `propuesta_iso.png` y `releido_539.png` (el cuerpo leído del STEP nuevo).
