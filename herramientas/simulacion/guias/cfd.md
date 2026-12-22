# CFD: OpenFOAM y Code_Saturne

## El mismo caso en los dos
`controles/canal/` resuelve un canal laminar con los dos y los controla con el mismo `check.py`. Es el punto de partida para compararlos.

| | OpenFOAM | Code_Saturne |
|---|---|---|
| Un caso es | Carpetas `0/`, `constant/`, `system/` | Un `setup.xml` (y rutinas en C++ si hace falta) |
| Se escribe | Texto, archivo por archivo | GUI o texto XML |
| GUI | No trae; ParaView para mirar | Sí: `saturne-gui setup.xml` |
| Malla | `blockMesh`, `snappyHexMesh`, Gmsh | Gmsh, SALOME (`.med`) o cartesiana propia |
| Se corre | `blockMesh`, `checkMesh`, `simpleFoam` | `saturne run --param setup.xml` |
| Resultados | `ver <carpeta>` | `RESU/<id>/postprocessing/` (formato EnSight; abre en ParaView) |
| Presión en flujo incompresible | Cinemática, p/ρ [m²/s²] | En Pa |
| Versión fijada | v2606 (rama ESI, openfoam.com) | 9.0.1 |

**Ojo:** openfoam.com y openfoam.org son dos ramas distintas y sus archivos no siempre son compatibles. Acá se usa la primera.

## Antes de un caso turbulento
1. Calcular Reynolds y escribirlo en la ficha.
2. Elegir el modelo de turbulencia con una validación publicada parecida, leída y citada.
3. Fijar cómo se trata la pared y controlar y⁺ después de correr.
4. Dominio: comprobar que alejar los bordes no cambia el resultado.
5. Un modelo promediado (RANS) da valores medios, no picos. Las cargas de viento de diseño salen de la norma.

## Controles propios de CFD
Residuos bajos no alcanzan: la magnitud que se lee (fuerza, caudal, temperatura) también tiene que estar quieta. La masa que entra es la que sale. `checkMesh` sin errores.
