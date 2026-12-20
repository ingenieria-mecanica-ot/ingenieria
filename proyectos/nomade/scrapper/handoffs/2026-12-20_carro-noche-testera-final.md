# Handoff — Carro del redler: noche del 20 dic (testera final, tolva, paquete para el CAD y RISA)

## Hecho
- Testera final y tolva definidas en geometría (carro/testera_final.py, testera_final.json); espesores marcados «a verificar».
- carro/CAMBIOS-CAD.md (generado con gen_cambios_cad.py): qué cambiar en el CAD V3, con agujeros, largo de bulón de la brida (M16 × 45, ≤ 55) y datos del estriado. Control independiente contra la V3 hecho por la sesión de la PC (control_cambios_cad/CONTROL.md): «Geometría: cierra».
- Estimaciones: rosca de los tacos (carro/rosca_tacos.py, Machinery's Handbook 31.ª p. 1668–1669), ménsula del motor (carro/soporte_motor.py), labio de la garra, inserto bajo los M16.
- Artefacto reordenado (carro/artefacto_reordenar.py, regla de artefactos del 20 dic) y visor del mecanismo corregido (umbral en m). Planos D-74 de la testera (carro/testera_final_planos.py).
- RISA finales en Drive (sesión de la PC, rama g51ogv): V22_Tensores/V22_Piston (puente) y Redler_V14 Tensores/Piston (carro). Sin correr: RISA 23 no tiene API ni modo por lotes; el control de pantalla pide aprobación en la PC.
- Pesos del CAD V3: carro/pesos_cad_v3/.

## Pendiente
1. Fede: correr V22 y V14 (o aprobar el control de pantalla de RISA en la PC) y exportar los .txt.
2. Fede: elegir Tensores o Pistones (tarjeta pendiente).
3. Schoss/Demag: rosca de los M16 superiores del bloque B, fijación lateral, peso del bloque, designación/ajuste/material del estriado.
4. Lentax: peso real del motorreductor (55 kg informado vs 72 kg de catálogo, S-CR10) y patas.
5. Cerrar los 9 espesores «a verificar» con la corrida final (memoria de la testera en formato C).
6. Clase de bulón de los tacos (S-CR08).
