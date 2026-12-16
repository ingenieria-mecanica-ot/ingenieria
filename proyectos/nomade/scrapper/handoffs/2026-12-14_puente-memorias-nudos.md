# Handoff — Puente: memorias de barras y nudos a resistencia y fatiga (14 dic 2026)

Hilo: «Verificación estática y a fatiga del puente» (rama `claude/project-thread-qa0yor`).

## Hecho
- Base común `memorias/puente/lib/`: lectura de RISA V19_V2 / V19_Roz (`risa.py`, con caché), materiales D-94 y ciclos D-TR9 (`base.py`), documento formato C (`doc.py`), geometría del STEP (`step_solidos.py`, `step_chapas.py`, `step_vista.py`), demanda por nudo (`nudo.py`), motor de cartelas UFM + D-91 (`cartela.py`), chequeos (`verif.py`, `tubos.py`), motor por tipo (`tipo.py`) y generador de memorias de nudo (`memnudo.py`).
- Memorias Rev. 0 (a revisión): barras del puente (`barras/`), nudos A, B (`nudos/A`, `nudos/B`, un `calc.py` + `meta.py` cada uno) y C, D, E, F, F2 (`nudos/simples.py` + `meta.py`). PDF también en `/mnt/project-files/scrapper/memorias-puente/`.
- Resultados: ver ESTADO §6.

## Cómo correr
- `python3 nudos/A/calc.py` (≈ 4 min, escribe datos.json) y `python3 lib/memnudo.py nudos/A`.
- `python3 nudos/simples.py C D E F F2`, después `memnudo.py` por tipo.
- STEP: `cad/10.03 - Scrapper.STEP.xz` → descomprimir en /tmp/step/scrapper.step para las vistas.
- Correspondencia STEP–RISA: STEP x = z_RISA, y = y_RISA − 1225, z = x_RISA + 56·signo(x_RISA) (S-048).

## Pendiente
1. Nudos de extremo y junta central (G a M): G9 (Pratt de extremo sobre HEB/cordón), G6/G7 (marco de extremo), G1/G2 (centrales), placas BLT (12,7 + UT 31,75), EI/HI, R/P. Inventario de nudos por firma en el bloque inicial del cálculo.
2. Uniones abulonadas U1–U7 (pretensado: pregunta 1 a Fede, 179 kN AISC vs 155 kN).
3. Revisión independiente de cada memoria (A en curso).
4. Decisiones de Fede: D-53 (radios y amolado), G8 del nudo B (nervio o liberar giro), S-PN1, S-PN2 (re-correr con 35 kN).
5. Artefacto «Puente recuperador», pestaña Barras y fatiga.
