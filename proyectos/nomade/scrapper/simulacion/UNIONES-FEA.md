# Qué uniones van a FEA (regla D-152)

**PROPUESTA, a confirmar.** Va a FEA la unión más exigida de cada tipo, lo que la norma no cubre y las diferencias de más de 10 % sin causa entre memoria e IDEA StatiCa. Los usos son los de la memoria a resistencia (RISA V23).

| Orden | Unión | Tipo | Uso | Por qué |
|---|---|---|---|---|
| Hecha | NS-2, inferior intermedio | Nudo con chapas sobre tubo | 0.61 | Caso piloto del método. Resistencia verificada, fatiga de la pared abierta |
| 1 | NS-10 superior, junto a la unión central | Nudo con chapas sobre el riel | 0.86; 0.97 a fatiga | La más exigida de su tipo. Ya tiene geometría y mallas |
| 2 | NS-8, inferior de cabecera | Nudo con chapas contra placa abulonada a la testera | 0.91 | La más exigida de su tipo |
| 3 | Unión central inferior (UA-1) | Empalme abulonado | 0.96 | La más exigida de su tipo. Lleva contacto y pretensado: antes, el caso de control de un bulón |
| 4 | NS-4, montante contra las diagonales | Tubos soldados directo | 0.47 | La más exigida de su tipo; uso bajo, última prioridad |

**Carro del redler:** se elige cuando estén aplicados los cambios del pivote (NC-14, D-CR19) y de la cartela G6 (NC-12, D-CR20). Hoy el CAD no los tiene y esas dos uniones no verifican.

**Falta aplicar la tercera condición:** comparar la fuerza total de cada cordón entre memoria e IDEA. El porcentaje de IDEA no sirve para eso, porque cerca de 75 % el cordón ya reparte en plástico.

Cada caso lleva su hoja de lectura aprobada antes de correr.
