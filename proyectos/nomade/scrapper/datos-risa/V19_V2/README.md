# RISA V19_V2 (corridas finales, D-67)

Copia comprimida (.xz) de `G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.03-Scrapper\RISA\Reportes\V19_V2`, bajada el 9 dic 2026 (archivos del 9 dic, 19:42–20:44). SHA256 de los .txt originales en `SHA256-txt.txt`.

- 7 posiciones del carro, contrapeso 35 kN (Fede, 9 dic: son las finales; la de 40 kN no está prevista).
- Postes de la cinta sin salientes 50×50; columna y perfiles del carro corregidos. Mismo formato de reporte que V19 (ver `../V19/README.md`).
- `modelo/`: modelo .r3d de IZQUIERDA-CENTRO (Drive, 9 dic 20:32). Fijos M306 y M308 sin liberaciones; los 20 deslizantes con código 2176 (igual que V19).
- Lectura: `memorias/union-cinta-puente/rev-4/datos_v2.py` y `ts_global_v2.py`.

## Advertencia: RUEDA IZQ – CENTRO DERECHO corrió con 40 kN (comprobado el 14 dic)

En esa posición la suma de reacciones verticales es 5 kN mayor que en las otras 6 en todas las combinaciones (7,5 kN en caso I = 5 × 1,5; 6,65 en caso II; 6,0 en caso III; 5,0 en vuelco y servicio). El centro de gravedad en Z (156,6 mm en S3) coincide con el de la corrida de 40 kN de V19 (156,3 mm) y no con el de 35 kN (187,0 mm). Lo mismo pasa en `../V19_Roz/`. El archivo del Drive es el mismo (9 dic, 20:44).

Conclusión: esa corrida tiene contrapeso 40 kN, no 35. Efecto en Traslación: gobierna el par y la potencia de los motores del puente (LC 8) y la potencia del carro (Roz, LC 42); el contrapeso de más suma 5 kN × 0,03 = 0,15 kN a la resistencia a la traslación (+0,9 % en el puente, +3 % en el carro): queda del lado seguro. Ninguna adherencia, rueda, sujeción ni garra la toma como gobernante. El 15 dic se volvió a correr con 35 kN solo en V19_Roz (Drive V19_V2_Roz, 12:59 UTC; copia en `../V19_Roz/`, SHA256 actualizado). Desde D-TR31 las memorias de traslación usan solo V19_Roz; esta copia de V19_V2 conserva la corrida vieja de 40 kN.
