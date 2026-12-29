# FEA de uniones soldadas y abulonadas

Complementa la skill `verificacion-estructural`: primero la norma, después esto. **Estado: a verificar.** Falta el piloto contra una unión ya resuelta con IDEA StatiCa (ver `README.md`, Pendientes). Hasta entonces no se usa en una memoria.

Las reglas, los límites y las figuras de una unión están en el plugin `fea-uniones`. Esta guía queda para el modelado en Code_Aster.

## Soldadura de filete
1. El cordón es un sólido aparte, con el cateto del plano o, si no figura, el máximo de la norma (AISC 360-22, J2.2b).
2. Se pegan solo las dos caras de cateto a sus piezas (`LIAISON_MAIL`). La raíz queda abierta: pieza contra pieza no se pega. Si se pega, el modelo esconde la garganta.
3. Tetraedros de 10 nodos; al menos tres elementos sobre la cara del filete.
4. Se leen las **fuerzas** del cordón y con ellas se verifica por norma. Nunca el pico de tensión en el pie: crece al refinar.
5. Fatiga por tensión de punto caliente: los puntos de lectura salen de la norma o recomendación que fije el subproyecto, leída en la sesión.

## Unión abulonada
| Modelo | Sirve para | No ve |
|---|---|---|
| Placas continuas, bulón por norma | Fuerza por bulón conocida | Lo local |
| Agujero, elemento rígido, viga y contacto entre placas | Corte y tracción del bulón | Aplastamiento local |
| Lo anterior con contacto en el agujero y arandelas | Placa de extremo, efecto palanca, aplastamiento | Cuesta converger |
| Corona de la arandela pegada | Junta que no desliza | **Efecto palanca, pretensado, contacto entre placas** |

La resistencia del bulón y el aplastamiento van por norma, con las fuerzas del modelo. Que la junta no deslice se verifica; no se supone. Con placas flexionadas la corona pegada no alcanza.

## Controles propios de uniones
1. Toda pieza tiene un camino pegado hasta el apoyo.
2. El área pegada de cada cara de cateto es cateto × largo. **Un cordón pegado en parte da equilibrio y reacciones correctas igual**: solo este control lo detecta.
3. No hay sólidos duplicados en el STEP.
4. Cada corona de bulón toma nodos.
5. No se lee tensión a menos de un radio de arandela del borde de una corona pegada.
