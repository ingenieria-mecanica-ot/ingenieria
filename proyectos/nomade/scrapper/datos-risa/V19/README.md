# Datos RISA V19 — modelo integrado del Scrapper

**Fuente única de cargas del subproyecto** (decisión D-31, 9 dic 2026). Son las 14 corridas del modelo integrado RISA-3D V19: 7 posiciones del carro × contrapeso de 27,5 y 40 kN. No hay más corridas del modelo integrado.

- Recibidas del responsable el 9 dic 2026 como `.zip` (fecha de los `.txt`: 30 nov 2026).
- Original: Drive `Unidades compartidas › Ingeniería › Proyectos › 10-Frac-sand Silo › 10.03-Scrapper › RISA › Reportes`.
- Acá están recomprimidas con `xz` (≈ 11 MB cada una; el `.txt` pesa ≈ 75 MB). El contenido es idéntico: `SHA256-txt.txt` tiene la huella de cada `.txt` sin comprimir.
- Excepción a normas §14.1 (los modelos de cálculo van en Drive): se guardan en el repo para que cualquier hilo las lea sin límite de tamaño.

## Archivos

| Posición del carro | Contrapeso [kN] | Archivo | Tamaño [MB] |
|---|---|---|---|
| CENTRADO | 27,5 | `Scrapper_V19_Integrado_CENTRADO_27.5.txt.xz` | 11,3 |
| CENTRADO | 40 | `Scrapper_V19_Integrado_CENTRADO_40.txt.xz` | 11,3 |
| DERECHA | 27,5 | `Scrapper_V19_Integrado_DERECHA_27.5.txt.xz` | 11,1 |
| DERECHA | 40 | `Scrapper_V19_Integrado_DERECHA_40.txt.xz` | 11,1 |
| DERECHA-CENTRO | 27,5 | `Scrapper_V19_Integrado_DERECHA-CENTRO_27.5.txt.xz` | 11,2 |
| DERECHA-CENTRO | 40 | `Scrapper_V19_Integrado_DERECHA-CENTRO_40.txt.xz` | 11,2 |
| IZQUIERDA | 27,5 | `Scrapper_V19_Integrado_IZQUIERDA_27.5.txt.xz` | 10,8 |
| IZQUIERDA | 40 | `Scrapper_V19_Integrado_IZQUIERDA_40.txt.xz` | 10,8 |
| IZQUIERDA-CENTRO | 27,5 | `Scrapper_V19_Integrado_IZQUIERDA-CENTRO_27.5.txt.xz` | 11,2 |
| IZQUIERDA-CENTRO | 40 | `Scrapper_V19_Integrado_IZQUIERDA-CENTRO_40.txt.xz` | 11,2 |
| RUEDA DER - CENTRO IZQUIERDO | 27,5 | `Scrapper_V19_Integrado_RUEDA DER - CENTRO IZQUIERDO_27.5.txt.xz` | 11,2 |
| RUEDA DER - CENTRO IZQUIERDO | 40 | `Scrapper_V19_Integrado_RUEDA DER - CENTRO IZQUIERDO_40.txt.xz` | 11,2 |
| RUEDA IZQ - CENTRO DERECHO | 27,5 | `Scrapper_V19_Integrado_RUEDA IZQ - CENTRO DERECHO_27.5.txt.xz` | 11,3 |
| RUEDA IZQ - CENTRO DERECHO | 40 | `Scrapper_V19_Integrado_RUEDA IZQ - CENTRO DERECHO_40.txt.xz` | 11,3 |

## Cómo leerlas

```python
import lzma, csv
with lzma.open("Scrapper_V19_Integrado_CENTRADO_40.txt.xz", "rt", encoding="latin-1") as h:
    for fila in csv.reader(h, quotechar="'"):
        ...
```

En Windows se abren con 7-Zip.

## Convenciones confirmadas

- **Estructura de bloques (verificada el 9 dic):** coincide con este README, sin corrimiento. El bloque de nudos tiene 2 líneas de encabezado. Hay 531 nudos, y 533 en CENTRADO.
- **Barras físicas:** RISA reporta solo 5 estaciones por barra física. Los nudos intermedios (rueda del carro, montantes, cruces) no caen en las estaciones. El bloque de máximos (16 columnas: máximo y mínimo de cada componente por barra, con su abscisa) sí trae el pico. No se reconstruyen esfuerzos entre estaciones (D-46): si un detalle no cae en una estación, se pide la sección de reporte a RISA. En un nudo que cae en una estación, RISA mezcla los lados por componente.

- **Axil:** en RISA-3D la compresión es positiva y la tracción negativa; la tensión axil sigue el mismo signo (ayuda oficial de RISA-3D, «Members – Results»). Control físico: el larguero inferior en el centro de la luz tiene que dar tracción.
- **Análisis:** con P-Delta y sin barras solo-tracción (D-32). No se superponen combinaciones.
- **Combinaciones resueltas:** 8 a 96. 8–17 caso I (ν = 1,5), 18–53 caso II (1,33), 54–68 caso III (1,2), 69–93 vuelco, 94–96 servicio sin mayorar (S1, S3, S4).
- **Liberaciones de extremo:** el reporte no las exporta; están en el modelo, `modelo/Scrapper_V19_Integrado_IZQUIERDA-CENTRO.r3d.xz` (bajado del Drive el 9 dic; archivo del 30 nov; es texto). Leídas del bloque `MEMBERS_MAIN_DATA`, campo 13. De 649 barras, 44 tienen liberaciones, todas en el extremo J:

| Barras | Qué son | Código | Liberado en J (lectura de los bits, A CONFIRMAR) |
|---|---|---|---|
| M267, M270, M273, M276, M282 a M304 (pares), M646 a M649 (20) | Postes 80×80 de los apoyos deslizantes de la cinta | 2176 | Una traslación (y local) y un giro (z local) |
| M611 a M618, M621 a M628, M650 a M653 (20) | Salientes 50×50 de esos apoyos | 1280 | Una traslación (z local) y un giro (y local) |
| M508, M509 | Vínculos de rueda del carro (barra redonda de 40) | 3584 | Los tres giros |
| M510, M511 | Vínculos de rueda del carro (barra redonda de 40) | 3712 | Una traslación (y local) y los tres giros |

  Los postes de los 2 apoyos fijos de la cinta (M306 y M308) no tienen liberaciones. El resto de las barras tiene los dos extremos rígidos. Qué bit corresponde a qué grado de libertad es una lectura propia del formato. **Confirmado por los resultados (fatiga de barras Rev. 9, 9 dic):** en las 14 corridas, los esfuerzos liberados dan cero en el extremo J de esas 44 barras.
- **Posiciones:** IZQUIERDA, IZQUIERDA-CENTRO, RUEDA DER – CENTRO IZQUIERDO, CENTRADO, RUEDA IZQ – CENTRO DERECHO, DERECHA-CENTRO, DERECHA (D-33).
- **Numeración:** la cantidad de nudos cambia entre corridas (531 o 533): los nudos se cruzan por coordenadas, no por número.
- Lectores ya escritos: `../../memorias/_cargas-v19/` (`v19_parse.py`, `v19_sec.py`). RISA deja vacíos la combinación y la barra en las secciones 2 a 5 de cada barra: se completan con la fila anterior.

## Estructura del reporte (verificada el 14 dic contra los propios reportes; cierra S-033)

El `.txt` no trae títulos de sección: es la exportación de RISA (versión 23.00) con los bloques uno detrás de otro. Los bloques se distinguen por la cantidad de columnas. Relevado sobre `RUEDA IZQ - CENTRO DERECHO_27.5`; **el significado de cada bloque y de cada columna es una lectura propia, sin confirmar contra RISA**:

| Orden | Columnas | Filas | Contenido | Primera fila |
|---|---|---|---|---|
| 1 | 7 | 531 | Nudos: etiqueta y coordenadas [mm] | `1,'N1',10313,0,1900,0,'No'` |
| 2 | 8 | 4 | Apoyos | `1,'N2','Reaction','Reaction','Reaction',...` |
| 3 | 11 | 676 | Secciones y barras (nudo I, nudo J, sección, material) | `1,'1_Union Cinta Puente','80X80X6.35',...` |
| 4 | 8 | 136 | Cargas distribuidas en barras | `1,'M56','Y',-0.547,-0.547,0,%100,''` |
| 5 | 12 | 40 | Casos básicos de carga | `1,'PP carro estructura','','DL',...` |
| 6 | 21 | 96 | Combinaciones de carga | `1,'AUX-L1 cargado','No',...` |
| 7 | 9 | 47 793 | Reacciones y desplazamientos de nudos por combinación | `1,8,'N2',5.449,87.109,-8.004,0,0,0` |
| 8 | 10 | 288 805 | Esfuerzos en barras por sección (5 secciones) | `1,8,'M1',1,-7.95,-0.193,...` |
| 9 | 16 | 115 522 | Máximos y mínimos de esfuerzos por barra, con su posición | `1,8,'M1',max,-7.529,1950,...` |
| 10 | 10 | 115 522 | Esfuerzos en los extremos I y J | `1,8,'M1',I,-7.95,...` |
| 11 | 9 | 57 761 | Flechas de barras | `1,8,'M1',-0.136,1,1950,...` |
| 12 | 11 | 288 805 | Tensiones en barras por sección | `1,8,M1,1,-4.25,...` |
| 13 | 10 | 288 805 | Bloque por sección con valores `NC` | `1,8,'M1',1,-0.001,-0.02,'NC',...` |
| 14 | 7 | 48 950 | Bloque por barra con `NC` | `1,8,'M7',1,1500,0,'NC'` |
| 15 | 15 | 50 374 | Verificación de barras por código (uso, ecuación `H1-1b`) | `1,8,'M1','80X80X6.35',0.043,...` |

**Comprobaciones hechas (14 dic, sobre las 8 corridas de V19_V2 con `ctx_execute`):**

1. Bloque 7: por combinación trae primero las reacciones de los 4 apoyos (columnas X, Y, Z en kN y tres giros), después una fila `Totals:` (suma de reacciones) y una `COG (mm):` (centro de gravedad de las cargas), y luego los desplazamientos de todos los nudos. Las reacciones nulas caen justo en las direcciones liberadas del bloque 2 (N1 libre en X; N393 solo Y; N392 libre en Z): el orden X, Y, Z de las columnas queda confirmado.
2. Bloque 10 (extremos I y J) coincide exactamente con las secciones 1 y 5 del bloque 8 en las 55 803 parejas barra–combinación: columnas de esfuerzo confirmadas (axil, Vy, Vz, torsor, My, Mz en kN y kN·m).
3. Bloque 12, columna 5 = axil del bloque 8 / área del bloque 3 (columna 8, mm²) en 242 080 de 242 080 filas: tensiones en MPa y área en mm² confirmadas.
4. Bloque 15 = code check de AISC por barra (uso, ubicación, ecuación, p. ej. `H1-1b`).
5. Las cargas totales (`Totals:` en Y) son iguales en las 7 posiciones del carro para cada combinación, salvo RUEDA IZQ – CENTRO DERECHO de V19_V2 y de V19_Roz: ver la advertencia en `../V19_V2/README.md`.

Las liberaciones de extremo siguen sin exportarse; la lectura de sus bits (tabla de arriba) es aparte de S-033.
