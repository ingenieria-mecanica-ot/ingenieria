# CB-08 y CB-09 — Cargas concentradas en el ala de un perfil

Fuente: reportes de CalcBook, 2 + 2 páginas leídas. Sin demanda por defecto.

## CB-08 — Carga puntual en el ala (líneas de fluencia)
- Modelo: un panel de ala con dos bordes empotrados, de medidas a × b, y la carga P en el punto.
- Mecanismo de líneas de fluencia en rojo punteado:
  - x = √a·√(a + b)/√2, la posición que minimiza la carga;
  - R_n = F_y·t_f²/4·(4x/a + 2a/x + 2b/x);
  - φ = 0,9.
- **No cita fuente.** Muestra una imagen con la deducción (trabajo interno = trabajo externo, derivada nula).
- Lección: un mecanismo propio de líneas de fluencia es un modelo nuestro. Para usarlo hay que tomarlo de una fuente publicada y leída, por ejemplo Dowswell o el Manual, o que lo defina el responsable como interpretación. El φ también necesita fuente.

## CB-09 — Alas y alma con fuerzas concentradas (J10)
1. **Flexión local del ala** (J10.1, J10-1):
   - R_n = 6,25·F_yf·t_f², con φ = 0,9;
   - chequea la distancia al extremo (x ≥ 10t_f, sin reducción) y la escribe.
2. **Fluencia local del alma** (J10.2):
   - elige entre J10-2 y J10-3 según x > d;
   - R_n = F_yw·t_w·(5k + l_b), con φ = 1,0.

## Esquemas
- Isométrica de la unión: perfil con chapa de ala, b_f, t_f, t_w, d y l_b.
- Distribución de la carga en el alma (5k + l_b) con flechas naranjas.
- Corte con la flexión local del ala.

## Observaciones para nuestro motor (importante)
- **Faltan modos de J10:**
  - aplastamiento del alma (J10.3);
  - pandeo lateral del alma (J10.4);
  - pandeo del alma a compresión (J10.5).

  Dependen del signo de la fuerza y de la posición. El esquema muestra ±P, pero no se separa tracción de compresión.
  → Elegir los modos de J10 según el signo de la fuerza, leyendo la cláusula, y dejar escrito por qué un modo no aplica.
- Los φ de la cabecera (φ_flb = 0,9 y φ_wly = 1,0) van como datos de entrada: bien, quedan a la vista.
