"""Genera CAMBIOS-CAD.md desde testera_final.json (correr después de testera_final.py)."""
import json
T = json.load(open('testera_final.json', encoding='utf-8'))
c = lambda v: str(v).replace('.', ',')
L = ["# Cambios para el CAD del carro (V3 → V4)", "",
     "Fuente: `testera_final.py` / `testera_final.json` y tolva (Fede, 20 dic). Base: ensambles V3 (19 dic 23:44/23:46). Se trabaja sobre una copia V4; V3 no se toca. El **qué** lo fija este archivo; el **cómo** lo decide el chat de SolidWorks con sus reglas (si algo choca con ellas, se frena y se pregunta).",
     "", "**Estado: A VERIFICAR** — los espesores marcados «a verificar» esperan su cálculo; no fabricar con este archivo.", "",
     "Marco del carro: x = eje del riel (desde el centro del carro), y vertical, z transversal. Testera z = +750 (lado motores, afuera); z = −750 es la simétrica sin motores.", "",
     "## 1. Testera (las dos, salvo indicación)", "",
     f"- Largo total {c(round(2 * T['x_fin'], 1))} mm: chapa de extremo TT-10 (⅜″) apoyada contra el lateral del bloque (cara interior en x = ±1428); hace de diafragma. Hoy ±1700. Bloques DRS sin mover (x 1080–1420, ruedas a 2500).",
     "- Se eliminan TT-04 (ala inferior de punta), los 2 TT-05 exteriores (x = ±1428) y el tramo de almas y ala superior más allá de x = ±1428.",
     f"- Garras antivuelco (TT-11, TT-12, TT-13, 4 × TE-01) se mudan entre la columna y la rueda: x = {T['x_garra'][0]:.0f}–{T['x_garra'][1]:.0f} (hoy 1440–1700), misma altura y misma z, misma disposición de agujeros en el alma. Sin choques con sólidos de la V3 (controlado); el motor del CAD es superficie: controlar.",
     "- Nervios internos TT-29 nuevos en x = 0 y x = ±612,5 (bajo los tacos de columna), mismo contorno que TT-05.",
     "- Ala superior: tramo central TT-18 de ¼″ entre x = ±950 (1900 mm) e insertos TT-18I de ½″ desde x = ±950 hasta la chapa de extremo (478 mm), soldados a tope a penetración completa. Los 4 M16 del bloque (274,8 × 65) y el taco de diagonal TT-27 quedan enteros sobre el inserto. No se usa suplemento suelto: dos chapas sin unir no trabajan como una de ½″.",
     "- Taco de columna TT-26 de 28,6 mm (antes 22,2) para compensar el escalón de 6,35 entre inserto y tramo central: la columna queda a la misma altura.",
     "- Taco de diagonal TT-27: 2 agujeros Ø28 sobre los M16 interiores del bloque, para llegar con la llave (sacando la brida de la diagonal). Sirve también para cambiar una rueda.",
     "- TT-28 (22 mm, 2 piezas, solo testera z = −750, lado canasto): sin cambio.", "",
     "| Código | Pieza | Cant. | t (mm) | Ancho | Largo | kg | Estado |", "|---|---|---|---|---|---|---|---|"]
for p in T['piezas']:
    L.append(f"| {p['codigo']} | {p['pieza']} | {p['cant']} | {c(p['t'])} | {c(p['ancho'])} | {c(p['largo'])} | {c(p['kg'])} | {p['estado']} |")
L += ["", f"Peso testera z = +750 con bloques y motores de 55 kg: {T['total_kg']:.0f} kg (hoy 604 en el CAD). Chapas {T['chapas_kg']:.0f} kg.", "",
      "- TT-16/TT-17: agujeros laterales Ø35 de los pernos TE-03 con holgura y suplementos, para no forzar el bloque contra los M16 (holgura a definir). Orden de apriete: alinear ruedas, M16 de arriba, después laterales.",
      "- Soporte del motor: TT-23 de ½″, TT-15 de ⅜″ y nervio TT-30 de ¼″ entre ambas (centrado, perpendicular a las dos).", "",
      "## 2. Tolva del carro (10.04.01.07)", "",
      "- TV1, TV2 y TV3: de ¼″ a ⅛″ (3,2 mm), mismo contorno. Sin plegados (el taller no tiene plegadora).",
      "- Planchuela 1″ × ⅛″ de canto, soldada por afuera en el borde superior e inferior de cada pared (≈ 6 m).",
      "- TV4 (orejas) sin cambio en ⅜″, con plaquita de ⅛″ entre oreja y pared.",
      "- Peso ≈ 42 kg (hoy 73). Soldado: puntear todo, esquinas por afuera filete 3 mm en tramos salteados; planchuelas salteadas.", "",
      "## 3. Pendiente (no tocar todavía)", "",
      "- Eje estriado Lentax ↔ DRS (falta la norma del estriado del cubo, a pedir a Demag/Schoss), contrapeso (posición), enganches de la opción elegida (Tensores/Pistón), cartelas de esquina y nudo del pivote (planos P1/P2 del artefacto).", ""]
open('CAMBIOS-CAD.md', 'w', encoding='utf-8').write('\n'.join(L))
