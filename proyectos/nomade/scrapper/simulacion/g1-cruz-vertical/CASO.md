# Chapa G1 del nudo superior junto a la unión central (NS-10 arriba): momento que toma la chapa

| | |
|---|---|
| Proyecto / subproyecto | Nómade / Scrapper, puente recuperador |
| Responsable | Federico Allegri |
| Estado | borrador: ficha enviada, sin aprobar. No se corrió nada |
| Tipo y programa | FEA, Code_Aster 17.4.22 |

**CONTIENE SUPUESTOS A VERIFICAR:** I-J1 (cruz vertical del pórtico central: 50×50×4,75 en el CAD, 80×80×6,35 en RISA).

## 1. Ficha (se aprueba antes de correr)
- **Pregunta que contesta:** de los momentos de extremo que RISA da en la cruz vertical, ¿cuánto toma la chapa G1 y qué rango de tensión deja en su sección crítica?
- **Verificación por norma previa:** fatiga por AISC 360-22 Apéndice 3 (memoria NS-10 arriba): uso 0,97 sin momentos de extremo (D-107) y 5,28 con los de RISA, casi todo flexión fuera del plano. Gobierna el nudo N372, corrida DERECHA-CENTRO (tensores), combinación 8, barra M232.
- **Por qué hace falta simular:** RISA supone la barra empotrada en el nudo. La chapa de 6,35 mm es mucho más blanda fuera de su plano que el tubo, así que el momento real tiene que ser menor. Control decidido en D-134.
- **Geometría:** STEP `NS-10a`, `NS-10b` y puente completo del 24 dic 2026. Pórtico central: nudo superior en sólidos (tramo de columna 80×80, transversal 80×80, G1, cordones con raíz abierta y tubo ranurado). El resto de la cruz, hasta sus cuatro extremos, en barras unidas al sólido.
- **Materiales:** elástico lineal, E = 200 000 MPa, ν = 0,3 (rango de fatiga, sin fluencia).
- **Cargas:** en los extremos, desplazamientos y giros de los nudos de RISA V23 de la misma combinación, dividida por ν = 1,5 para fatiga. El axil se impone como fuerza, porque RISA informa los desplazamientos con 0,001 mm y ese redondeo pesa ±0,2 kN en una diagonal que lleva 0,8 kN.
- **Vínculos o condiciones de borde:** los del punto anterior. No se agregan apoyos propios.
- **Modelo:** tetraedros de 10 nodos, 3 o más elementos por cara de filete, contacto no incluido (los filetes llevan toda la fuerza).
- **Variantes:** cruz 50×50×4,75 (CAD) y cruz 80×80×6,35 (RISA), con la misma chapa.
- **Qué se lee y dónde:** N, V y M en la sección de G1 al final del tubo (Whitmore) y al pie de los cordones, por integración de fuerzas; con ellos, tensión nominal, comparable con la categoría de la norma. El pico en la raíz del cordón no se usa.

| Control | Límite, fijado antes de correr |
|---|---|
| Caso conocido: chapa G1 aislada en voladizo, flexión fuera del plano, contra viga | ≤ 3 % |
| Equilibrio de fuerzas y momentos | ≤ 0,5 % |
| Independencia de malla (entre las dos más finas) | ≤ 3 % en el momento leído |
| Contra RISA: nudo rígido, cruz 80×80 | momento de extremo de RISA ± 10 % |

- **Qué se hace con la respuesta:** si el uso con el momento leído queda en 1 o menos, G1 se cierra con D-107. Si no, se propone una modificación simple de la chapa.

## 2. Resultado
Sin correr.

## 3. Trazabilidad
Los desplazamientos de RISA están en el bloque de 9 columnas del reporte. Se comprobaron contra los axiles de las 110 barras C80 de la combinación 8: correlación 0,9995 (`desplazamientos_risa.py`).
