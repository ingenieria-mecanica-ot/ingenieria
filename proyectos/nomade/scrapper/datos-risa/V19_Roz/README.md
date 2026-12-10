# RISA V19_Roz (V19_V2 + rozamiento cinta–puente, BLC 41)

Copia comprimida (.xz) de `G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.03-Scrapper\RISA\Reportes\V19_V2_Roz`, bajada el 10 dic 2026. SHA256 de los .txt originales en `SHA256-txt.txt`. En Drive los archivos se llaman `..._Roz_35.txt`; acá se guardan sin `_Roz` para que los lea el mismo código que V19_V2.

- 6 de las 7 posiciones (10 dic, 19:12–19:27): CENTRADO, DERECHA, DERECHA-CENTRO, IZQUIERDA, IZQUIERDA-CENTRO, RUEDA IZQ - CENTRO DERECHO.
- Modelos: `RISA\Roz_generados\` (generados con `memorias/union-cinta-puente/rev-5/generar_r3d_roz.py` sobre los .r3d de V19_V2; el CENTRADO_Roz lo armó Fede). RISA los abrió, resolvió y guardó sin cambiar casos, cargas ni factores de combinación (controlado el 10/12: solo cambian banderas internas).
- BLC 41 "Rozamiento": 20 cargas nodales + 20 puntuales en barra (par en X global por poste deslizante), F = 0,25·(N + |F_t|) con los valores de servicio de cada posición (`rev-5/cargas_rozamiento.py`, planillas en `rev-5/rozamiento_por_posicion/`). Combinaciones LC 97–132: caso II con el BLC 41 × ±1,33.
- **Falta RUEDA DER - CENTRO IZQUIERDO**: el modelo está generado (`Roz_generados\Scrapper_V19_Integrado_RUEDA DER - CENTRO IZQUIERDO_Roz.r3d`) pero no se corrió. `parcial_RUEDA-DER_1213/` guarda la corrida de prueba del mediodía (19 de 20 cargas, regla anterior F = 0,25·N): solo como control.
- Lectura: `memorias/union-cinta-puente/rev-4/datos_v2.py` con `DATOS=V19_Roz`.
