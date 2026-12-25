# Relevamiento de la CT Móvil Real y la CT Colectora

24 dic 2026. Solo lectura, sobre copia en `C:\ingenieria\ensayo-cintas`. No se modificó ningún archivo de las cintas. CT = cinta transportadora.

## Qué cintas usa el puente
| Cinta | Archivo que carga `10.03 - Scrapper` |
|---|---|
| Móvil | `Planos Sur Técnica\ST + FLB\CT Movil FLB V2\CT MOVIL - REAL.SLDASM` |
| Colectora | `10.00-Planta de Acopio\Sur Técnica\CT Colectora FLB\FLB - REV K - CT Colectora.SLDASM` |

El puente ya usa la Real: ningún STEP cambia por pasar a ella. Los STEP del puente muestran la Real con 208 piezas menos (3 907 de 4 115): faltan 13 de los 14 rodillos de retorno con sus soportes. Están ocultos a propósito dentro de `CT MOVIL - REAL.SLDASM` (196 piezas una por una y 12 por su conjunto), no suprimidos.

## Real contra la otra versión (REV L)
| | Real | REV L |
|---|---|---|
| Módulos | 1 de 6 m, 2 de 3 m y 4 de 2 m, más los dos cabezales | En el STEP R01, 3 942 piezas |
| Empalmes | 12 placas `PlacaUnion` sueltas | Placas «quiebre 2» y «recto» |
| Largo total | 22 905 mm | 22 922 mm |
| Agujeros de empalme | 88 coinciden, 6 corridos, 10 faltan | Coinciden todos los que caen sobre el bastidor |

**Peso: no se puede comparar.** Ninguna de las 122 piezas de la Real tiene material; SolidWorks informa 711 kg con densidad de agua, valor sin sentido físico. El volumen modelado es 0,7113 m³.

## Estado del CAD
| | CT Móvil Real | CT Colectora |
|---|---|---|
| Componentes | 4 562 | 6 876 |
| Origen | Importada; módulos con 3D Interconnect (vínculo a los STEP) | Nativa |
| Archivos de pieza | 122 para 68 piezas distintas | 76 para 76 |
| Piezas con «Fijar» | 1 315 de 1 336, dentro de los módulos; 0 en el primer nivel | 7, una en cada subconjunto |
| Relaciones | 33, todas en el primer nivel | 302 en 9 ensambles |
| Errores y avisos | 0 | 0 |
| Componentes con grados libres | 0 | 127 |
| Toolbox | Copias importadas, sin vínculo | 2 515 piezas en la configuración genérica `PreviewCfg`: no dicen la medida |

- La Real guarda como ruta de sus 7 archivos la carpeta temporal de otra PC (`C:\Users\stgan\...\IC~~`). Abre porque SolidWorks la rehace desde los STEP de la misma carpeta. Si esos STEP se mueven, puede dejar de abrir.
- Las dos carpetas tienen 72 archivos con el mismo nombre y distinto sha1 (no se comparó su geometría). SolidWorks puede tomar uno por otro.
- Hay medidas de bulonería que no cierran entre sí, por ejemplo arandela A6,4 y elástica 5,5 con bulón M12x80. Quedan «a confirmar» en la tabla de nombres.

## Agujeros de la CT Móvil Real
Medidas en mm: distancia a la punta del bastidor y altura desde la cara de abajo del ala. Detalle por agujero en `empalmes-ct-movil-real.csv`; dibujo en `casos-agujeros.png`.

| Unión | La placa pide | El bastidor tiene | Corridos | Faltan |
|---|---|---|---|---|
| Módulo de 6 m con módulo de 2 m, lado motriz (bastidor de 6 m) | 125 y 200; 40 y 100 | 131 a 95 y 260 a 45 | 2, de 7,81 | 6 |
| Bastidor de 3 m con cabezal motriz | 131 a 95 y 260 a 45 | 125 y 200; 40 y 100 | 2, de 7,81 | 2 |
| Bastidor de 2 m con cabezal tensor | 131 a 95 y 260 a 45 | 125 y 200; 45 y 95 | 2, de 6,0 | 2 |
| Los otros 5 empalmes entre módulos, y el lado de 2 m del primero | | | 0 | 0 |
| Apoyos fijos del puente (Ø22) | 485 y 605; 43,6 | nada | 0 | 4 |
| 28 soportes de rodillo de retorno (Ø14 contra Ø13,5) | ±30 del centro | ±37,5 | 56, de 7,5 | 0 |

- En los 6 corridos de empalme no entra un M20; en los 56 de los soportes no entra un M12.
- La punta motriz del módulo de 6 m tiene justo los agujeros que piden los cabezales (131 a 95 y 260 a 45).
- Los soportes de retorno vienen corridos 7,5 mm también en la REV L y en la Colectora: es del diseño original, no del armado de la Real.
- No son defectos: motores, cajas SNL y apoyos de estaciones tienen agujeros ovalados y el bulón entra.

## Agujeros de la CT Colectora
- Empalmes entre bastidores y con los cabezales: coinciden (hasta 0,3 mm).
- 36 soportes de retorno: 72 agujeros corridos 7,5 mm.
- **Sin cerrar:** en las patas de los tramos 6 y 7, los agujeros más cercanos del soporte quedan a entre 12,9 y 27,2 mm. Falta ver si es regulación de altura o un error.

## Propuesta de orden
Mismo criterio que `10.06 - Redler`: número propio, sin tocar la geometría del fabricante, comprados en `Comerciales`, sin «Fijar» y con relaciones contra los planos generales.

| Código (aprobado por Fede el 24 dic) | Contenido |
|---|---|
| `10.07 - CT Móvil` | .01 Bastidores · .02 Estación portante · .03 Rodillo de retorno · .04 Cabezal motriz · .05 Cabezal tensor · .06 Empalmes · Comerciales |
| `10.08 - CT Colectora` | Igual, más .07 Patas y riendas |

- 10.07 y 10.08 no figuran usados en el repo ni como carpeta del proyecto.
- La Real pasa de 122 archivos de pieza a 68. Antes de unir dos copias hay que comprobar que su geometría sea igual.
- Los módulos se arman una vez (2, 3 y 6 m) y se repiten; cada uno se ubica desde los planos.
- Nombres viejo → nuevo, pieza por pieza: `nombres-propuestos.csv`.

## A definir por Fede
1. Qué hacer con los 6 corridos y los 14 faltantes del bastidor, y con los soportes de retorno.
2. Si las patas de la Colectora (tramos 6 y 7) se regulan en altura con esos agujeros.

Cintas ordenadas, controles y lista para G:: `CINTAS-ORDENADAS.md`.

## Límites
- Agujeros medidos sobre los STEP exportados de SolidWorks. No se revisaron cobertores, tambores ni uniones internas de los cabezales pieza por pieza; los cobertores muestran corridos de 0,4 a 2,5 mm.
- Un agujero «falta» cuando no hay ninguno del bastidor a menos de 30 mm.
