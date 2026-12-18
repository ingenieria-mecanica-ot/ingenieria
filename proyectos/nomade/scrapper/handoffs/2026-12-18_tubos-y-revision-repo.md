# Handoff 18 dic 2026 — Norma de tubos (D-119) y revisión del repo

Rama: `claude/project-thread-n8l97w`. Pedido de Fede (18 dic 11:11 ART).

## 1. Corrección de la regla de tubos (hecho)

- **D-119:** los tubos son **con costura**, conformados desde chapa laminada en caliente. Rige **IRAM-IAS U 500-2592:2005, TE-20**, tabla 1 (leída el 18 dic en el .md Docling y cotejada con el PDF, pág. 7):

| Sección | Fy mín. | Fu mín. | A50 mín. |
|---|---|---|---|
| Cuadrada y rectangular | 220 MPa | 310 MPa | 13 % |
| Circular (D/t ≤ 10 y > 10) | 200 MPa | 310 MPa | 15 % |

- Espesor de diseño 0,93·t (AISC 360-22 B4.2): es justamente el de tubo con costura; sigue bien.
- Chapas y placas: F-24 (IRAM-IAS U 500-42, D-94), sin cambio. Piezas roscadas: F-36, sin cambio.
- Lectura adoptada: "TE-20 para perfilería" = tubos estructurales. Los perfiles laminados (HEB, UPN) siguen en F-24 por U 500-503. Si Fede quiso decir otra cosa, se corrige.
- Actualizados: `CLAUDE.md` (tabla de normas), `DECISIONES.md` (D-119; D-94 marcada), `DESCARTES.md` (U 500-218 grado I), `supuestos.csv` (S-U05, S-U19), `INTERPRETACIONES-PENDIENTES.md` (I-R6h), `ITERACIONES.md` (lección), `ESTADO.md` §0.

## 2. Qué queda con la norma vieja (NO recalculado: espera OK)

Efecto físico: Fy sube 205 → 220 MPa (+7,3 %) y Fu queda igual (310). Todo lo calculado con grado I queda **del lado seguro**; lo que cambia es la cita de la norma y los valores de capacidad y del techo de fatiga (205/1,5 = 136,7 → 220/1,5 = 146,7 MPa). Se corrige al reemitir cada memoria.

En `main`:
1. Librería común del puente: `memorias/puente/lib/base.py` (`FY_TUBO = 205`, texto D-94) → arrastra barras, nudos NS-1 a NS-10 y uniones UA-1, UA-2, UA-3, UA-7.
2. Unión cinta–puente Rev. 6: `memorias/union-cinta-puente/rev-6/calc.py` (`fy_t = 205`), `.tex`, `checks_v5*.json`, `aisc*.py/json`. Es la única memoria ya emitida: hay que reemitirla con la norma y los valores nuevos.
3. Artefactos: `artefactos/puente/construir.py` y `salida/*.html`, `artefactos/cinta-puente/index.html` y `actualizar.py`.
4. Ejemplo de referencia del departamento: `herramientas/calcbook/metodologia/ejemplo-nudo1/memoria.py` y `formato-memoria/g8c.py` (citan grado I).

En ramas sin mergear:
5. PR #42 (carro, `p3uxis`): `carro/detalle_componentes.py/.html` dice "U 500-218 grado I". El carro está en diseño: corregir en el próximo commit del hilo.
6. PR #34 (traslación, `wpd2ku`): `memorias/garra-puente/rev-0/calc.py` y `.tex` (caño del buje "sin costura grado I"; si es circular, TE-20 da Fy 200 < 205: **único caso del lado inseguro**, 2,4 %); `DESCARTES.md` fila del tope-grapa con Fy 205.

## 3. Revisión del repo (18 dic)

`main` en 0e4d467. Lo viejo:
1. **ESTADO.md** (handoff maestro) quedó en el 9 dic en las secciones 1 a 14; solo se corrigió §0 (cargas V19_V2 35 kN y materiales). Falta volcar lo del 10 al 18 dic (traslación, carro, unión cinta–puente Rev. 6, memorias NS/UA, bulones D-114, fatiga D-117/D-118). Conviene hacerlo después de mergear #34 y #42 para no chocar.
2. **PR abiertos:** #34 Traslación (con conflictos contra main, 102 commits), #41 puente en 3 tramos (idea conceptual), #42 Carro (merge limpio, sigue activo), #43 macro 23 (hilo cerrado, merge limpio), #44 criterios de fatiga D-117/D-118 (hilo cerrado).
3. **Ramas con commits fuera de main y sin PR:** `4kx1n3` (script borrador de largos de bulones, 15 dic, superado por D-114), `7ox5qx` (rueda–riel del carro con 20 m/min, 9 dic, superado por la Rev. 5), `faq8ap` y `3igdsn` (descartadas el 14 dic).
4. **Ramas ya integradas en main:** 42 más, candidatas a borrar con OK de Fede.
5. Numeración: D-117/D-118 están en #44; esta rama usa D-119 para no chocar.
