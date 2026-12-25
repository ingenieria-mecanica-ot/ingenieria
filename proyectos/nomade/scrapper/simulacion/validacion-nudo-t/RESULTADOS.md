# Validación contra CIDECT 8, ejemplo 8.1 (nudo en T de tubos rectangulares), 25 dic 2026

Estado: ABIERTA. El límite propuesto de 10 % no se cumple en la pared del cordón (tubo principal). Factor de concentración de tensiones (SCF), malla fina de 154 693 nodos.

| Línea | Publicado (sin el mínimo de 2,0) | Modelo | Diferencia |
|---|---|---|---|
| A, barra en la esquina | 10,3 | 10,04 | −3 % |
| E, barra, otra cara | 10,3 | 7,58 | −26 % |
| B, cordón, transversal | 4,50 | 2,25 | −50 % |
| C, cordón, a 45° | 6,01 | 3,86 | −36 % |
| D, cordón, longitudinal | 4,96 | 4,58 | −8 % |

Sensibilidad (malla de 2 mm). La fórmula publicada no tiene como dato ni el cateto ni el radio:

| Línea | Cateto 7,07, radio 22,9 (el del ejemplo) | Cateto 1,5, radio 22,9 | Cateto 7,07, radio 14 | Cateto 1,5, radio 14 |
|---|---|---|---|---|
| A | 10,04 | 14,80 | 10,95 | 14,59 |
| E | 7,58 | 11,21 | 7,84 | 11,90 |
| B | 2,25 | 3,32 | 2,87 | 5,12 |
| C | 3,86 | 5,01 | 4,43 | 4,87 |
| D | 4,58 | 5,07 | 4,58 | 5,13 |

La línea B va de 2,25 a 5,12 según esos dos datos y encierra al valor publicado (4,50). La C queda por debajo en todas las variantes (−17 a −36 %).

## Segundo caso de control (Fede, 25 dic: «Sumar otro caso de control»)

Elegido: comparación entre participantes del IIW, documento XIII-2650-16 rev. 1a (Nussbaumer y Grigoriou, EPFL), problema 3D: chapa base de 12 mm con otra soldada a lo largo. https://infoscience.epfl.ch/record/225329
- Referencia (tabla 5, malla fina, método de punto caliente a 0,4 y 1,0 espesores): SCF de 1,36 a 1,39. E = 210 000 MPa. Sus autores lo proponen como caso de validación.
- **Falta:** las medidas de la figura 1(b). El sitio pide verificación humana y no se puede bajar en forma automática.
- Descartado: ensayo de cartelas soldadas (koreascience JAKO201004159139870); sus propios modelos sólidos difieren del ensayo entre −17 y +12 % en tracción.
