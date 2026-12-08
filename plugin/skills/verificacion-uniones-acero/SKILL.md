---
name: verificacion-uniones-acero
description: Verificar una unión de acero (abulonada, soldada, nudo de tubos, brida, empalme, unión roscada) por norma. Usar cuando hay que dimensionar o verificar bulones, filetes, chapas de unión, cartelas, nudos de tubos o roscas, en especial en equipos de manejo de materiales a granel (ISO 5049-1).
---

# Verificación de uniones de acero

Fuente: `.claude/rules/normas-de-trabajo.md` §6.6 y §6.7. El entregable es una memoria: seguir también la skill `memoria-calculo`.

## Orden de verificación (vigente desde 7 dic 2026)
1. **ISO 5049-1 primero (rige).** Casos de carga I/II/III con sus factores ν; admisibles de tensión, soldaduras, bulones pretensados y fatiga.
2. **CIRSOC 301 / AISC 360 LRFD, lado a lado.** Con las combinaciones del modelo (casos ISO × ν) contra φ·Rn, para los estados límite que la ISO no cubre: área neta, bloque de corte, aplastamiento y desgarro, separaciones y distancias a bordes, Whitmore, plastificación de caras de tubos.
3. **Shigley como control**, rotulado como tal. En nudos soldados sumar Shigley cap. 9.
4. Tubos: CIDECT (3 para nudos de tubos rectangulares). Uniones abulonadas: Kulak como manual.

Una memoria por unión.

## Datos que se leen, no se suponen
- Geometría: del STEP real. Número de cuerpo y función de cada pieza en una tabla.
- Inventario de cordones: del STEP, con la regla de taller del proyecto. En Nómade, todo lo que está en contacto o a ≤ 2 mm se suelda, salvo las placas abulonadas.
- Cargas: de la fuente que fija el `CLAUDE.md` del proyecto, con barra, nudo, posición del carro y combinación que gobierna.
- Material: grado y espesor de la norma vigente (F-24: Rm 340–470 MPa en 3–100 mm según IRAM-IAS U 500-503 tabla 1).

## Reglas fijas
- **Roscas: nunca se permite el barrido.** El factor de seguridad de la rosca debe ser grande. Se calcula con área nominal, sin tolerancias de rosca, salvo que gobiernen.
- Bulones pretensados: verificar deslizamiento (ISO §6.3.1) y, como respaldo, aplastamiento y corte si deslizara (AISC J3).
- Filetes: grupo elástico de cordones; informar la garganta efectiva si hay luz de raíz (AWS D1.1).
- Separación de bulones y espacio para la llave: verificarlos siempre (J3.3, J3.4).
- Fatiga: clasificar cada detalle por su geometría y dirección de carga en la tabla de la ISO (los casos K no se "eligen").
- FEA solo después del analítico completo, y solo donde el analítico lo justifique.

## Esquemas
Estilo de §8.5 (plano de la junta mirando desde la otra mitad, piezas de atrás con relleno suave y su z, zonas libres rayadas, bulones con círculo de arandela). Toda propuesta de cambio, con "HOY" al lado de "PROPUESTA" y cotas desde bordes de chapa, nunca en coordenadas globales.

## IDEA StatiCa
Si hay que modelar la unión en IDEA, usar la skill `ideastatica:connection-api` y cargar todas las combinaciones de la fuente de cargas. El resultado de IDEA va como control del analítico, no lo reemplaza.
