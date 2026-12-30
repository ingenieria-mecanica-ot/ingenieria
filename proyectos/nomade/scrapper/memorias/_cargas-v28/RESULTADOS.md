# Corridas RISA V28 (puente) y V20 (carro), 29 dic 2026

V28 = V27 Pistón con la testera propia del carro: sección y pesos finales. V20 = V19 del carro con el peso final de la testera (motriz 551.4 kg con los motores, conducida 306.8 kg; la V19 llevaba 578.1 en la motriz). Solo pistones (D-CR35). Resistencia: AISC 360-22, chequeo de RISA con φ. Fatiga y control ISO: en las memorias.

- 8 modelos corridos en RISA-3D: carro solo y 7 posiciones. Generadores: `v28_desde_v27.py` y `../../carro/carro_v20_desde_v19.py`. Modelos y MD5: `modelos/`.
- Reportes en Drive: `10.03-Scrapper\RISA\V_Actual\V28_Piston` y `10.04-Carro Redler\RISA\V_Actual\V20_Piston`. Lo anterior, en `_Archivo`. V27_Tensores sigue en `V_Actual`, sin uso.
- Controles: los MD5 de los 8 modelos no cambiaron al correr; reportes completos y sin errores. El registro de avisos de RISA está deshabilitado en estos modelos. El cajón de la testera quedó parado (el corte y el momento van por el eje fuerte).
- Extracto del pivote y del cilindro: `/mnt/project-files/scrapper/risa-v28/carro_v28_piston.pkl` (`../_cargas-v27/extracto_carro.py`).

## Uso máximo en las 7 posiciones

| Grupo de barras | V27 pistones | V28 pistones |
|---|---|---|
| Puente: riel HEB 120 | 0.799 (M428) | 0.803 (M428) |
| Puente: larguero 120×120 | 0.690 (M640) | 0.693 (M640) |
| Carro: largueros 80×80 | 0.847 (M490) | **0.800 (M490)** |
| Carro: refuerzo 50×50 | 0.652 (TP1) | 0.563 (TP1) |
| Carro: testera propia | no estaba | 0.204 (M484) |

| Posición | Uso máximo | Reacción vertical máxima en una rueda del puente, ×ν (kN) |
|---|---|---|
| Centrado | 0.800 (M490) | 105.1 |
| Derecha | 0.776 (M489) | 128.9 |
| Derecha-centro | 0.781 (M490) | 110.2 |
| Izquierda | 0.794 (M490) | 150.0 |
| Izquierda-centro | 0.769 (M490) | 131.8 |
| Rueda der. en centro izq. | 0.803 (M428) | 111.3 |
| Rueda izq. en centro der. | 0.802 (M431) | 100.6 |

## Lectura
1. **Puente:** no cambia. La reacción máxima en una rueda pasa de 149.3 a 150.0 kN. Ninguna rueda se levanta (mínima 25.0 kN).
2. **Carro solo:** la V20 da los mismos usos que la V19 (largueros 0.769, travesaño 0.525). La mayor diferencia en un extremo de barra es de 0.2 kN.
3. **Pivote inferior** (`../carro/pivote-v18/pivote.py V28`): EN2 0.81, contra 0.80 con la V27; lo demás cambia 0.01 como máximo.
4. **Travesaño** (`travesano.py V28`): compresión máxima 51.7 kN, contra 60.4. Con filete de 5 mm: filete 0.69, placa 0.66, pared del larguero 0.57.
5. **Cilindro:** 61.0 kN ×ν, contra 60.7 (III-5a, izquierda). Sin ν, 50.8 kN y 127 bar. El perno Ø28 queda en 0.88 con F-24 (S-CR63).
6. **Punta del redler:** la flecha cambia 0.6 mm como máximo.
7. **Ruedas del carro dentro del puente** (`../_cargas-v27/carro_ruedas.py`): 70.9 kN ×ν del lado de los motores (V27: 70.0) y 20.5 del lado del contrapeso. Esta última se despega con 3.9 kN en VU-III5a (V27: 3.7); la toma la garra antivuelco.

Pendiente: las cartelas y bridas del carro dentro del puente se recalculan al reemitir las memorias, con la V28.
