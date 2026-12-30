# 30 dic 2026: agarres del redler, propuesta de simplificación (espera OK de Fede)

Pedido (Fede, 30 dic 12:43 ART): más detalle de diseño en las uniones del carro con el redler; Seeger abajo, placa extra, chapas salientes, separador y punta de la horquilla superior.

**Qué es cada pieza hoy.** EN16: disco soldado en la punta del perno, solo retiene. EN15: arandela, recibe el empuje lateral. EN5 y EN6: topes contra el borde de la placa del redler; se agregaron el 20 dic porque los 4 M20 no alcanzaban por rozamiento con las corridas V14. EN18 y EN19: rama interior y separador de la horquilla.

**Propuesta.**
- Inferior: sale EN16 y entra un Seeger DIN 471 de 40, cara a 6 mm de EN1; perno de 60 mm. EN15 y la soldadura del perno a EN2 quedan. Salen los topes y la oreja de EN2 que los llevaba (borde a 41 mm del eje de los bulones).
- Superior: perno Ø40 × 68 soldado a EN7 igual que abajo, un Seeger en la punta. Salen EN18, los dos EN19 y los topes. EN7 pasa a 15.88 mm F-36, como EN2, y se acorta arriba (borde a 40 mm del eje de los bulones).
- Unos 9 kg menos por lado, sin contar los recortes de EN2 y EN7.

**Cuentas** (RISA V28, AISC 360-22): `carro/agarre_superior_voladizo.py 61 15.88 F-36`: EN7 0.68, perno 0.66, cordones 0.45, bulones 0.32. Inferior sin oreja: EN2 0.81 junto al perno, igual que hoy, y bulones a corte 0.64. Deslizamiento, clase A (μ 0.30, caras sin pintura) y 179 kN: superior 0.60; inferior 0.83 en operación y 1.18 solo en la III-5a, donde la unión trabaja a corte. Empuje lateral neto máximo 6.1 kN.

**Alternativa.** Mantener la horquilla con separador de una pieza y rama interior sin puntas: verifica (0.77), con más piezas y soldadura.

**Falta si se aprueba:** revisión independiente, fatiga formal del perno superior (rangos de 17 MPa en el perno y 25 en EN7), `CAMBIOS-CAD.md`, decisión, artefacto y aviso al hilo de SolidWorks. Esquemas: `/mnt/project-files/scrapper/carro/agarres-redler/`, con `carro/esquema_agarres_redler.py`.
