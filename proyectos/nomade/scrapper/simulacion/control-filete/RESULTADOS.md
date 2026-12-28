# Control del cordón de filete (28 dic 2026)

**Cumple.** Chapa de 6,35 mm soldada con dos filetes de 4,75 mm, raíz abierta, sobre un tubo 120×120×6,35 empotrado en un extremo. Por equilibrio y simetría cada cordón toma exactamente la mitad de la fuerza. Code_Aster 17.4.22, el mismo `caso.comm` y la misma lectura (`reducir.py`) que los nudos.

| Malla (cordón) | Nodos | Parte de Fy en un cordón (exacto 0,5) | Parte de Fz | Parte de Mx | Suma de los dos ÷ carga | Empuje entre cordones por cada 1 de Fy |
|---|---|---|---|---|---|---|
| Gruesa, 2,24 mm | 45 907 | 0,4998 | 0,4989 | 0,5006 | 1,000000 | 1,377 |
| Media, 1,58 mm | 96 464 | 0,4999 | 0,5003 | 0,5001 | 1,000000 | 1,373 |
| Fina, 1,12 mm | 213 106 | 0,5001 | 0,5002 | 0,5001 | 1,000000 | 1,370 |

Área pegada de cada cordón: 475,0 mm² sobre el tubo y 425,0 mm² sobre la chapa (cateto menos 0,5 mm de luz), igual a la calculada.

## Qué enseña
1. **La raíz tiene que quedar abierta.** Con la raíz pegada los cordones dan 1,44 veces Fy y 0,66 veces Fz: el resto pasa por la raíz. Las reacciones siguen siendo correctas, así que ese error no se ve en el equilibrio.
2. **De dónde sale el empuje entre los dos cordones.** Con el tubo macizo, que no se flexiona, el empuje baja de 1,37 a 0,23 por cada 1 de Fy. Lo produce la flexión de la pared del tubo. Se anula al sumar los dos cordones. En NS-2 pasa lo mismo, junto con corte y momentos: 40 kN de empuje con 25 kN de tiro.

## Qué no cubre
Contacto, pretensado, plasticidad ni tensiones junto al cordón. Que el empuje de NS-2 venga entero de la flexión de la pared es una lectura por analogía, no una medición en NS-2.

Archivos: `mesh.py` (variantes abierta, pegada y maciza), `correr.sh`, `leer.py`.
