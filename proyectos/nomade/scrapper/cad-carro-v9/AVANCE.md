# Carro V_Actual nueva (29 dic 2026): avance del CAD

## Hecho
- V8 archivada en G:, completa. V_Actual nueva: solo Pistones.
- Testera propia dibujada y guardada en `10.04.02 - Testera` de G: (motriz y conducida), con las relaciones hechas contra planos y sin «Fix».
- Controles, abriendo los archivos guardados:
  - 124 posiciones contra `posiciones.csv`. Las diferencias (hasta 0.66 mm) son centros de gravedad corridos por los redondeos, por la forma real del retén o por el giro de una brida BR1-UT2.
  - Peso sin bulones, rodamientos ni KL2, a 7850 kg/m³ y sumando retenes y anillos con el peso del paquete: 318.4 kg la motriz y 293.9 kg la conducida (paquete: 318.5 y 294.1).
  - Volúmenes dentro de ±0.5 %, salvo TT18 (−0.72 %) y TT31 (−0.83 %): es el material de los redondeos BUL-6.
  - Carro completo: abre sin errores, ningún componente fijo.

## Abierto
1. Bulones y anillos Seeger de la testera sin colocar: la Toolbox de la PC no tiene esas medidas (D-CR16: la maestra la modifica Fede).
2. Radio R1.5 del eje (S-CR48): pisa el borde del agujero de la rueda (119 mm³ por rueda) y del casquillo CQ2 (16 mm³). Ninguno de los dos lleva chaflán en el paquete.
3. Solape de 0.018 mm entre las bases BR1-UT1 y BR1-UT2 y las bridas BR1-G, por el redondeo de la cota 172.95.
4. Esquinas sin redondear, por no caber o por llevar soldadura: TT18 junto al paso del riel; TT30, TT33 y TT34 en los bordes soldados.
5. Sin grabado: piezas torneadas y chavetas.

## Sigue
Cambios del carro (`carro/CAMBIOS-CAD.md`), cilindros Rexroth, bridas BR1-G, rodillos repetidos del redler, controles finales y STEP en 539 y 639.

## Scripts
`lib_v9.py` (croquis maestros y piezas en contexto), `cajon.py`, `garra_soporte.py`, `perfiles.py` y `rueda.py`, `testera_conjunto.py`, `grabar.py`. Corren dentro de una sesión oculta de SolidWorks, después de `cad-uniones-carro/scripts/base_sw.py`.
