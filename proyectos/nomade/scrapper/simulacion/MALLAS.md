# Mallas de los nudos: estado al 25 dic 2026

Estado: a verificar. Mallas armadas, sin correr. Cordones 3 mm, resto 6 mm. Barras en malla barrida (prismas de 15 nodos); encuentro en tetraedros de 10 nodos; unión nodo a nodo. gmsh 4.15.2.

| Control | NS-10 superior | NS-1 | NS-2 |
|---|---|---|---|
| Nodos | 599 129 | 728 672 | 628 533 |
| Nodos coincidentes / caras en más de dos elementos | 0 / 0 | 0 / 0 | 0 / 0 |
| Jacobiano mín/máx < 0,5 (elementos) | 3 | 13 | 1 |
| Sesgo volumétrico > 0,7 (Gokhale, p. 130) | 7,1 % | 7,6 % | 6,9 % |

- **Abierto:** el sesgo no cumple el límite de 0,7 en los tetraedros del encuentro. La calidad de los prismas no está medida con `calidad.py`, que sólo lee tetraedros.
- **Abierto:** faltan las otras dos mallas de cada nudo para la convergencia y ver si entran en 16 GB de memoria.
- NS-10: el riel hacia el empalme (119 mm) y la columna quedan sin barrer, porque su corte está cerca del último cordón.
- Reemplaza a las mallas descriptas en `CRITERIOS.md` §3.
