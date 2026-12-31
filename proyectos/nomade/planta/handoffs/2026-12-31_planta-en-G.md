# Handoff — Nómade — Planta de Acopio en G: — 2026-12-31

**ID:** H-20261231-planta-en-G · **Rama / PR:** `claude/project-thread-nxk8fx` / sin PR (no pedido) · **Sesión:** Claude Code en la PC, desde el hilo del proyecto

## Objetivo de la sesión
Pasar a G: la planta completa ordenada (D-PL11), con respaldo y control.

## Estado al cerrar
| Tema | Estado | Detalle |
|---|---|---|
| Pase a G: | hecho | 671 archivos nuevos y 66 reemplazos. sha1 correcto en los 737, repetido después de abrirlos |
| Clip VA 105/36/13 | hecho | En los 20 lugares del puente |
| Registro de la planta | hecho | `ESTADO.md`, `DECISIONES.md`, `supuestos.csv` |
| STEP de 10.03 | pendiente | 9 quedaron viejos, sin rehacer |

## Control abriendo desde G:
Misma cantidad de piezas y mismas posiciones que la copia local, sin Fix y sin referencias a la copia local.

| Conjunto | Piezas | Avisos |
|---|---|---|
| Puente 10.03 | 7672 (20 clips nuevos, sin la CT Colectora) | 0 |
| CT Colectora | 6719 (16 arandelas M20, 198 tornillos M5) | 0 |
| CT Móvil | 4476 | 0 |
| CT Puente | 4073 | 0 |
| Chilindrina | 1979 | 0 |
| Carro 10.04 | 1208 | 0 |
| Antecámara 10.05 | 808 | 6, ya conocidos |
| Elevador | 191 (Light Weight 80) | 0 |
| Container de ventilación | 124 | 1, heredado |
| Torre 10.02 | 89 | 0 |
| Container de control | 24 | 0 |
| Maestro, `Light Weight + SpeedPak` | 181, abre en 18 s | 1, antecámara |
| Maestro, `Default` | 9220, 13 componentes principales, abre en 277 s | 1, antecámara |

- El volumen se comparó en elevador, antecámara, containers, Chilindrina, CT Móvil y torre: igual. En puente, carro, CT Puente y CT Colectora no se repitió.
- Las Light Weight se abrieron desde G: solo en el elevador y dentro del maestro.
- En `Default` las posiciones se compararon en los componentes principales, no pieza por pieza.

## Diferencias con la lista aprobada
- Un archivo nuevo más (671 en vez de 670): `10.10.02.12 - Base de extractor (referencia).SLDPRT`, que usan dos piezas de 10.10.
- El clip tomaba su geometría de 6 piezas que están solo en la PC. En G: va con ese vínculo cortado. Los originales están en `C:\ingenieria\clip-va105-20261230\salida`.
- 5 piezas de la tercerizada conservan vínculos de origen a archivos de ellos que no existen en G:. Ya venían así.

## Volver atrás
Los 66 archivos anteriores, con su sha1, están en `C:\ingenieria\respaldo-G-20261231-antes-planta`, con las mismas carpetas. Hay que copiarlos encima. Los nuevos se listan en `publicado-en-G-20261231.csv`.

## Decisiones del responsable
D-PL01 a D-PL11, en `DECISIONES.md`.

## Supuestos
S-PL01 a S-PL04, abiertos, en `supuestos.csv`.

## Entregables y archivos tocados
| Qué | Ruta | Versión |
|---|---|---|
| Lista aprobada | `lista-g-final.csv` | 31 dic 2026 |
| Lista de lo publicado con sha1 | `publicado-en-G-20261231.csv` | 31 dic 2026 |
| Capturas (28) | `capturas-final/` | anteriores al material de la antecámara y a la última arandela M20 |
| Script del pase | `ordenar/pase_planta_20261231.py` | 31 dic 2026 |

## Datos de entrada usados
STEP «Posición de cobertura relativa» (carpa, antecámara, container de control); `plano general.dxf` (coincide con el croquis en 40.066 × 31.455 y 60.066 × 41.455 m); hoja del fabricante VA 105.

## Pendientes y próximos pasos
1. Rehacer, si Fede lo pide, los STEP viejos de `10.03-Scrapper\V_Actual\Archivos Exportados\STEP`. En `Conjuntos\`: `10.03 - Scrapper - Completo`, `- Puente + CT Movil + CT Colectora + Sin Vias`, `- Puente + CT Movil + Sin Vias`, `- Puente`, `- Estructural Puente`, `- Union Cinta Puente`, `- con Carro Redler` y `10.03.01 - Medio Scrapper`. En `Uniones\`: `UCP - Movil`.
2. Lo listado en «Abierto» de `ESTADO.md`.

## Preguntas abiertas para el responsable
1. ¿Se rehacen los 9 STEP de 10.03?
2. ¿Qué nombre lleva la pieza `Part1` del container de ventilación?

## Primer mensaje sugerido para retomar
> Leé `proyectos/nomade/planta/ESTADO.md` y el handoff del 31 dic 2026. Rehacé los 9 STEP viejos de 10.03.

## Skills y herramientas
Usadas: handoff, solidworks-diseno-jerarquico, inicio-tarea, Context Mode, API de SolidWorks 2025. · Correspondían y no se usaron: ninguna. · No disponibles: ninguna.
