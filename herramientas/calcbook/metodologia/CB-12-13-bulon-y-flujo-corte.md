# CB-12 y CB-13 — Bulón individual y soldadura por flujo de corte

Fuente: reportes de CalcBook, 2 + 3 páginas leídas. Sin demanda por defecto.

## CB-12 — Bulón individual (tracción, corte o los dos)
- Si solo hay tracción, R_nt = F_nt·A_b (J3-1), con φ = 0,75 (J3.8). Lo dice en el texto: "solo tracción, se usa J3-1".
- Con tracción y corte a la vez corresponde la interacción de J3.9 (F'_nt). Con cargas nulas no se ve qué rama usa: falta probarlo con carga.
- Error de unidades: R_nt = 40212,39 "kN", cuando son N.

## CB-13 — Flujo de corte en la soldadura ala–alma de un perfil armado
- Q = b_f·t_f·(d/2 − t_f/2), el momento estático del ala respecto del eje neutro.
- I del perfil armado.
- q = V·Q/I, repartido en dos filetes: f_R = q/2.
- Capacidad por unidad de largo: φ·0,6F_EXX·w/√2, con k_ds = 1.
- Esquema: el perfil con los dos filetes en rojo en la unión ala–alma.

## Observaciones
- No considera filetes intermitentes ni cargas concentradas sobre el ala que se sumen al flujo de corte (por ejemplo, la rueda del carro sobre la viga).
- Las unidades vuelven a estar mal rotuladas (CB-12).
