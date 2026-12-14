# CB-07 — Chapa simple de corte (shear tab) abulonada al alma y soldada al apoyo

Fuente: reporte de CalcBook, 7 páginas leídas. Sin demanda por defecto.

## Cómo piensa
1. **Filete chapa–apoyo** (J2.4):
   - largo l = h_2 = 2l_ev + (n − 1)s;
   - chequeo del largo efectivo (l < 100w);
   - dos filetes, A_we = 2·l·w/√2, k_ds = 1;
   - demanda: solo V, sin el momento V·a en la línea de soldadura.
2. **Bulones con excentricidad e = a** ("Manual parte 10"), por el método elástico:
   - I_p = n/12·s²(n² − 1)·A_b, sin el momento propio de cada bulón (AASHTO BDS C6.13.6.1.4b-3);
   - r_mxu = V·e·c_y/I_p·A_b (Manual 7-6a) y r_pyu = V/n (7-2a);
   - resultante sobre el bulón crítico (7-8a);
   - la capacidad que se informa es la de **un** bulón: 13,12 kN.
3. **Aplastamiento:** para el grupo, 2,4·d·t·F_u × n, en el alma y en la chapa; gobierna la menor.
4. **Desgarro:** bulón del borde por desgarro, más los demás por el menor entre corte y aplastamiento (Modern Steel Construction 2017).
5. **Fluencia y rotura por corte de la chapa** (J4-3, J4-4).
6. **Bloque de corte de la chapa** (J4-5): corte vertical y tracción horizontal hacia el borde l_eh.

## Esquemas
- Igual que CB-02: alzado con a, l_eh, l_ev y s_y.
- Columna de bulones con c_y.
- Bulón crítico con sus componentes: directa en verde, por momento en rojo.
- Áreas en rojo sobre la chapa.

## Observaciones para nuestro motor (importante)
- **Mezcla dos criterios.** El corte de bulones compara la fuerza del bulón más cargado (con excentricidad) contra la capacidad de un bulón. El aplastamiento y el desgarro comparan el V total contra la capacidad del grupo, sin excentricidad. Para un grupo excéntrico, el aplastamiento y el desgarro también tienen que ir por bulón, con la fuerza del bulón crítico. Si no, quedan del lado inseguro.
- **Faltan modos de la chapa con la excentricidad:**
  - flexión de la chapa: fluencia y rotura, M = V·a;
  - interacción con el corte;
  - pandeo de la chapa;
  - el momento en el filete.

  El Manual AISC parte 10 los pide. Todavía no está en Drive: leerlo antes de aplicar.
- El método elástico es del lado seguro respecto del centro instantáneo de rotación (Manual parte 7, que no está en Drive). Para uniones nuestras: elástico, declarado.
