# Chapa G1 del nudo superior junto a la unión central (NS-10 arriba): momento que toma la chapa

| | |
|---|---|
| Proyecto / subproyecto | Nómade / Scrapper, puente recuperador |
| Responsable | Federico Allegri |
| Estado | corrido el 25 dic 2026; a verificar: falta la revisión independiente |
| Tipo y programa | FEA, Code_Aster 17.4.22 |

**CONTIENE SUPUESTOS A VERIFICAR:** I-J1 (cruz vertical del pórtico central: 50×50×4,75 en el CAD, 80×80×6,35 en RISA).

**Reemplazado por el nudo completo:** `../ns10-superior/CASO.md`. Este modelo lleva tres de las siete barras del nudo; se conserva por la cruz de 80×80, que todavía no se corrió en el completo.

## 1. Ficha (enviada el 24 dic; corrida pedida por el responsable el 25 dic)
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
**La chapa G1 verifica a fatiga por AISC 360-22, apéndice 3, con la cruz del CAD (50×50×4,75): uso 0,41. Con la de RISA (80×80×6,35) no verifica: uso 1,10 en el borde junto al transversal.** Con los momentos de extremo de RISA el uso daba 5,28 y sin ellos 0,97. Con la cruz del CAD no hace falta cambiar la chapa.

| Sección de la chapa | Uso, cruz 50×50×4,75 | Uso, cruz 80×80×6,35 |
|---|---|---|
| Final del tubo (ancho de Whitmore; rango nominal 28 MPa, categoría E) | **0,41** | 0,89 |
| Cordón con el transversal | 0,29 | 0,64 |
| Borde de la chapa en el transversal (categoría C2) | 0,38 | **1,10** |
| Cordón y borde con la columna | ≤ 0,06 | ≤ 0,06 |

| Control | Resultado | Límite | Estado |
|---|---|---|---|
| Caso conocido (voladizo): corte / giro / axil / en el plano / torsión | 1,02 / 0,86 / 0,23 / 0,45 / 2,85 % | 3 % | cumple |
| Equilibrio | 4,3·10⁻⁷ | 0,5 % | cumple |
| Simetría de la matriz de rigidez | 2,8·10⁻⁷ | — | cumple |
| Malla (4,0, 2,8 y 2,0 mm) | uso 0,42 / 0,41 / 0,41 con 4,0 / 2,8 / 2,0 mm | 3 % | cumple |
| Contra RISA, nudo rígido y cruz 80×80: pendiente entre momentos | 1,009 / 1,007 / 0,987 | ± 10 % | cumple |

**Lectura de tensiones** (rango de tensión principal, sin factor de carga, cruz del CAD; informativa, la norma se aplica con la tensión nominal):

| A un espesor del pie del cordón | Máximo (MPa) | Medio (MPa) |
|---|---|---|
| Costados del tubo | 18,8 | 4,9 |
| Delante del tubo | 10,1 | 4,9 |
| Junto a la columna | 53,8 (un punto, en la esquina donde también termina el cordón del tubo) | 6,9 |
| Junto al transversal | 6,6 | 4,2 |

**Límites de este resultado**
- Los tramos de columna y transversal van empotrados en sus dos caras, la lejana y la cercana al nudo (a unos 7 mm del inicio de los cordones). Con la cara cercana suelta el uso que gobierna baja a 0,37 (cruz 50×50) y 1,02 (cruz 80×80): el modelo informado queda del lado seguro y la conclusión no cambia.
- La rigidez de FEA entra solo en el extremo superior de cada barra de la cruz; el inferior queda rígido, como en RISA.
- La integración de tensiones en un corte de la chapa no cierra con la estática (momento 3,18 contra 11,24 N·m y axil 1431 contra 1643 N a 112 mm del nudo). Se atribuye a que parte de la fuerza va por los cordones, fuera del corte; no está comprobado. Los usos no dependen de esa integración: salen de las fuerzas de vínculo, que sí cierran.
- La diferencia de perfil de la cruz central entre CAD y RISA (I-J1) sigue abierta; por eso se informan las dos.
- El punto de 53,8 MPa cae a un espesor de dos cordones a la vez y no se compara con ninguna categoría.

Imagen: `resultados/rango-von-mises-g1.png`.

## 3. Trazabilidad
Los desplazamientos de RISA están en el bloque de 9 columnas del reporte. Se comprobaron contra los axiles de las 110 barras C80 de la combinación 8: correlación 0,9995 (`desplazamientos_risa.py`).
