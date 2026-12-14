# Handoff — hilo «Nudos: fatiga y verificación completa» (HILOS.md §2) — EN PAUSA

**Fecha:** 9 dic 2026 · **Rama:** `claude/project-thread-qa0yor` · **Estado:** en pausa por pedido de Fede (una cosa a la vez; hoy, unión puente–cinta). Todo A VERIFICAR (D-30).

## Hecho
- `memorias/nudos-v19/INVENTARIO.md`: inventario de nudos (NS-1 a NS-10) y uniones abulonadas (UA-1 a UA-7) del STEP y plan de 18 memorias.
- `nudos-v19/cargas.py` (extremos y fuerzas de sección de RISA V19), `ejes.py` (ejes locales, fuerza sobre el nudo, tubo).
- Memoria 0: criterios de uniones y nudos Rev. 1 (`00_criterios_rev1/`, compilada).
- Memoria 1: junta del larguero inferior EI/HI Rev. 6 (`01_junta_larguero_rev6/`, `nucleo.py` + `calc.py`, compilada, 10 págs., sin revisión independiente).

## Resultados de la memoria 1 (ISO 5049-1 rige; casos ÷ν)
- Deslizamiento 42 %; tracción adicional 3 %; filetes de las chapas en la ranura 48 % (cateto 5 mm SUPUESTO S-J1).
- Chapas: gobierna la flexión lateral My de RISA en x = ±63. Paquete EI+2HI apretado (I-J1): 86–88 %. Chapas sueltas: EI 110 %, HI 164 %.
- Tramo de 28 mm con las HI solas (x = +51 a +79): 101 % (caso III, LC 54) → PROPUESTA suplemento ½″ soldado entre las HI: 55 %.
- CIRSOC: deslizamiento 45 % (Tb 155, Du 1), corte 21 %, aplastamiento 51 %, bloque 59 %.
- Fatiga clase C: larguero ranurado 443 0,47; filetes t.24 0,48; HI solas 442 0,97 (0,54 con suplemento).

## Preguntas a Fede (enviadas 9 dic, sin respuesta clara para este hilo)
1. Control CIRSOC del deslizamiento con Tb = 155 kN y Du = 1 (J.3.1 pide 178 kN): ¿va?
2. I-J1: ¿paquete EI+2HI apretado toma la flexión lateral en la zona de bulones?
3. ¿Aprueba el suplemento de ½″ entre las HI en el tramo de 28 mm?
(El 9 dic Fede respondió «1. Probablemente se borraron… 2. Ok 3. Dale» en el chat del proyecto; no está claro si era para estas preguntas: confirmar al retomar.)

## Al retomar
1. Confirmar las 3 respuestas; si aprueba el suplemento, esquema 3D HOY/PROPUESTA en el cuaderno del puente.
2. Revisar visualmente el PDF de la memoria 1 y pasarla a revisión independiente.
3. Seguir con las memorias 2–7 (abulonadas) y 8–17 (nudos soldados); 18 IDEA con V19 cuando Fede tenga IDEA instalado.
4. Cerrar con la skill handoff (DECISIONES: respuestas de Fede del 9 dic y regla permanente de normas; supuestos S-J1).

## 14 dic 2026: hilo unificado (Fede)
Este hilo y «Fatiga de barras del puente» pasan a ser uno solo: **verificación estática y a fatiga de todo el puente** (nudos y perfilería). Al retomar, leer también el handoff de fatiga de barras (rama `claude/project-thread-rblnmh`, `handoffs/2026-12-09_fatiga-barras-rev9.md`; Rev. 9 en `memorias/fatiga-barras/rev-9-desde-cero/`, D-53/D-55, S-045 a S-050), que tampoco pasó la revisión independiente. El artefacto va en la pestaña «Barras y fatiga» del artefacto único del Puente. Sigue en pausa hasta que Fede lo pida.
