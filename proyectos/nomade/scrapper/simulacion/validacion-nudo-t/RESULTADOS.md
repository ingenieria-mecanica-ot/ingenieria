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
- **Resultado:** 1,363 a 1,367, dentro del 1 % de la media publicada. Ver `../validacion-iiw/RESULTADOS.md`.
- Descartado: ensayo de cartelas soldadas (koreascience JAKO201004159139870); sus propios modelos sólidos difieren del ensayo entre −17 y +12 % en tracción.

## Causa de la diferencia (25 dic, malla de 2 mm en el cordón)
**Estado:** a verificar, sin revisión independiente. Se corrieron seis variantes del mismo nudo y se separó la carga en axil de la barra y flexión pura del tubo que recibe (`caso.comm`, resultado `RF`).
La columna «sin luz» es penetración completa (quinto argumento de `mesh.py` = 0).

| Cordón (cateto, raíz) | Radio exterior | A | E | B | C total | D total | Flexión C | Flexión D |
|---|---|---|---|---|---|---|---|---|
| Publicado (tabla E.1) | no lo da | 10,30 | igual que A | 4,50 | 6,01 | 4,96 | 0,99 | 1,64 |
| 7,07 mm, luz 0,5 | 22,9 | 9,65 | 7,42 | 2,23 | 3,88 | 4,60 | 0,92 | 1,58 |
| 7,07 mm, sin luz | 22,9 | 9,41 | 7,58 | 2,25 | 3,82 | 4,43 | 0,94 | 1,60 |
| 5 mm, sin luz | 22,9 | 8,86 | 7,46 | 2,46 | 4,27 | 4,60 | 0,92 | 1,59 |
| 2,5 mm, sin luz | 22,9 | 10,17 | 8,00 | 3,13 | 4,75 | 4,72 | 0,91 | 1,55 |
| 5 mm, sin luz | 18,75 | 10,11 | 7,42 | 2,83 | 4,50 | 4,57 | 0,94 | 1,58 |
| 2,5 mm, sin luz | 18,75 | 9,81 | 8,35 | 4,16 | 4,67 | 4,70 | 0,91 | 1,55 |

- **Flexión del tubo que recibe:** C y D quedan 3 a 8 % por debajo de lo publicado en las seis variantes. Carga, apoyos y lectura funcionan.
- **Línea E:** no es una diferencia. La guía da una sola fórmula para A y E juntas y se compara el mayor de los dos (interpretación).
- **Línea B:** la explican el tamaño del cordón y el radio de la esquina. Pasa de 2,2 a 4,2 al achicar los dos; la luz de la raíz no influye. La fórmula no usa ninguno de esos datos.
- **Línea C:** mejora con lo mismo (de 3,9 a 4,7), pero sigue 21 a 22 % abajo con el cordón de 2,5 mm. **Abierto.** La diferencia está toda en la parte axil.
- **Consecuencia:** el límite de 10 % se cumple en la barra que llega y no en la pared del tubo que recibe. Ahí el FEA no se usa como verificación; donde el nudo entre en el rango de validez de la guía, se toma el valor de la guía, que es mayor.

## ¿Es el caso que corresponde a nuestros nudos? (25 dic)
**No, salvo donde un tubo se suelda directo a otro tubo, sin cartelas.**
- **Alcance de la guía para T y X de tubos cuadrados:** β 0,35 a 1,0; 2γ 12,5 a 25; τ 0,25 a 1,0, y tubo contra tubo. Las cartelas aparecen sólo como refuerzo o reparación, sin fórmula.
- **NS-1 y NS-10:** el cordón es un perfil HEB 120, no un tubo. Fuera de alcance.
- **NS-2:** el larguero 120×120×6,35 (2γ 18,9) y la columna 50×50×4,75 (β 0,42, τ 0,75) entran en los números, pero las cartelas toman parte de la fuerza. La fórmula es de un nudo sin cartelas.
- **Control que sí corresponde:** punta de una chapa soldada a lo largo de otra, que es el caso IIW XIII-2650-16 (`../validacion-iiw/`).
- **Sin cubrir por ninguno de los dos:** pared de un tubo que flexiona porque una cartela tira de ella. **Abierto.**

Literatura encontrada, leída sólo en el resumen:
- Matti y Mashiri, 2021, doi 10.1177/13694332211049994: ensayos con galgas de nudos en T de tubos cuadrados a tracción. Acceso pago.
- Ladendorf y otros, 2024, doi 10.1016/j.prostr.2024.03.065: fatiga de cartelas en nudos en K de tubos rectangulares y circulares. Acceso abierto, pero el sitio no entregó el texto a la lectura automática.
