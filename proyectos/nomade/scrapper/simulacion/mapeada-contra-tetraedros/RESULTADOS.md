# Malla mapeada contra malla libre en la misma unión soldada (25 dic 2026)

Estado: a verificar. Code_Aster 17.4, elástico lineal. Tracción de 100 MPa en la chapa. Tensiones en MPa, leídas en la mitad del largo.

| Magnitud | Hex 3 mm | Hex 2 mm | Hex 1,5 mm | Tet 3 mm | Tet 2 mm | Tet 1,5 mm |
|---|---|---|---|---|---|---|
| Nodos | 25 030 | 78 999 | 180 732 | 8 296 | 21 104 | 40 546 |
| Desplazamiento de la punta (mm) | 0,2665 | 0,2674 | 0,2678 | 0,2549 | 0,2598 | 0,2618 |
| Chapa, a 5 mm del pie del cordón | 106,5 | 106,2 | 106,9 | 109,6 | 108,1 | 106,2 |
| Ala, a 5 mm del pie del cordón | 272,9 | 281,6 | 280,8 | 284,4 | 260,9 | 278,6 |
| Ala, a 9 mm del pie del cordón | 219,3 | 219,8 | 218,6 | 216,1 | 213,4 | 208,8 |

- Con la malla más fina, a 5 mm del pie coinciden dentro de 1 %; a 9 mm, donde los tetraedros crecen, la diferencia es 4,5 %.
- La mapeada no oscila al refinar; la libre sí (ala a 5 mm: 284, 261, 279).
- A 1 mm del pie ninguna converge: es la singularidad.
- Reproducir: `mesh.py`, `correr.sh`, `figura.py`.
