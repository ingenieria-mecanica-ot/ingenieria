# CB-02 — Unión a corte con doble ángulo abulonado

Fuente: reporte de CalcBook, datos por defecto, 6 páginas leídas. Por defecto no tiene demanda (V = 0): sirve para ver el método, no los usos.

## Qué resuelve
Viga (pieza 1, el alma) unida al apoyo (pieza 3) con dos ángulos (pieza 2). Los ángulos llevan bulones al alma de la viga y bulones al apoyo. Se verifica solo el corte vertical V.

## Cómo piensa (orden del reporte)
1. **Corte de bulones** (J3-1, J3.7).
   - R_nv = F_nv·A_b por bulón.
   - Grupo en doble corte: ×2 planos × n bulones.
   - φ = 0,75.
   - Solo el grupo del alma de la viga; el lado del apoyo no se verifica aparte.
2. **Aplastamiento en agujeros** (J3-6a, con deformación como condición de diseño):
   - R_n = 2,4·d·t·F_u en cada una de las tres chapas: alma, ángulos ×2 y apoyo ×2.
   - Gobierna la menor, φ = 0,75.
3. **Desgarro** (J3-6c): R_n = 1,2·l_c·t·F_u.
   - l_c = l_ev − d_h/2, la distancia libre al borde.
   - Capacidad del grupo: el bulón del borde por desgarro, más los demás por el menor entre corte del bulón y aplastamiento, × (n − 1). Criterio tomado de Modern Steel Construction, mayo 2017: es fuente secundaria.
   - Solo se aplica a los ángulos, no al alma ni al apoyo.
4. **Fluencia por corte de los ángulos** (J4-3): A_gv = 2·h·t, con h = 2·l_ev + (n − 1)·s, φ = 1,0.
5. **Rotura por corte** (J4-4): A_nv = A_gv − 2·n·d_net·t, con d_net = d_h + 2 mm (B4.3b), φ = 0,75.
6. **Bloque de corte de los ángulos** (J4-5):
   - A_nv = 2t·(h − l_ev − d_net·(n − 0,5));
   - A_nt = 2t·(l_eh − d_net/2);
   - A_gv = 2t·(h − l_ev);
   - U_bs = 1.

## Esquemas
- Resumen: alzado de la unión con las piezas numeradas (1, 2, 3) y las cotas a, l_eh, l_ev, s_y; la carga V en naranja.
- Por paso:
  - corte de bulón: corte con los planos de corte;
  - aplastamiento: agujero con la zona aplastada en rojo;
  - desgarro: distancia l_c al borde en rojo;
  - áreas: líneas A_gv, A_nv y A_nt en rojo sobre el ángulo.

## Observaciones para nuestro motor
- No hay excentricidad: el grupo del apoyo y su momento (excentricidad a) no se verifican. En una unión nuestra habría que declararlo o verificarlo.
- El desgarro y el bloque de corte se hacen solo sobre los ángulos. El alma de la viga, con t = 10 mm igual al ángulo, no se chequea a desgarro.
- Un rótulo está mal: "Gross Shear Area of Beam Web" en el bloque de corte de los ángulos.
