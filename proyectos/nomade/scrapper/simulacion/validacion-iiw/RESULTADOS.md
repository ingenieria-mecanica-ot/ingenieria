# Segundo caso de control: IIW XIII-2650-16, problema 3D

Estado: cumple el límite de 10 % fijado antes de correr. Sin revisión independiente.

Fuente: Nussbaumer y Grigoriou, IIW XIII-2650-16 rev. 1a (EPFL), figuras 1(b) y 4(b), tablas 3 y 5. Chapa base de 12 mm con chapa de 5 mm soldada a lo largo, cateto 7,07 mm, tracción unitaria. E = 210 000 MPa, ν = 0,3.
Punto caliente: tensión principal en la superficie, sobre el plano de simetría, a 4,8 y 12 mm del pie del cordón (0,4 y 1,0 espesores), extrapolada al pie. Publicado con malla fina: 1,36 a 1,39 (nueve resultados).

| Malla en el cordón | Nodos | Factor de tensión | Contra la media publicada |
|---|---|---|---|
| 2,5 mm | 17 250 | 1,366 | −0,4 % |
| 2 mm | 22 173 | 1,367 | −0,3 % |
| 1 mm | 83 300 | 1,363 | −0,6 % |
| 2 mm, chapa de 50 mm de alto | 22 458 | 1,367 | −0,3 % |

- Reacción en el plano de simetría: −870,0 N, igual a la carga (12 × 72,5 mm × 1 MPa).
- Mallas: 0 nodos coincidentes, 0 caras en más de dos elementos, jacobiano sin elementos fuera; sesgo mayor a 0,7 en 4,2, 3,0 y 2,4 % de los tetraedros.
- El alto de la chapa soldada no está acotado en la figura: 38 mm, medido sobre el dibujo a escala. Con 50 mm el resultado no cambia.
- Con 3 mm, el tamaño usado en los nudos, el generador da un elemento nulo en el cuarto de cono de la punta del cordón; por eso la malla gruesa es de 2,5 mm.

## Qué valida y qué no
Valida elementos, unión de tetraedros con prismas barridos, apoyos, carga y lectura de tensiones junto a un cordón en chapa.
No cubre cordones con la raíz abierta (este caso es de penetración completa) ni paredes de tubo: ahí sigue abierta la diferencia con CIDECT 8 (`../validacion-nudo-t/RESULTADOS.md`).

Repetir: `mesh.py`, `correr.sh`, `leer.py`.
