# Memorias de uniones — estado (07/12/2026, 19:50)

> Copia fiel del doc `claude/estado-memorias-uniones.md` del proyecto clásico "Laurus Fede", exportada el 8 dic 2026.

## Base de cargas (CORRECCIÓN)
- Usar SOLO **Drive › Datos RISA**: 14 corridas `Scrapper_V19_Integrado_<POS>_<27.5|40>.txt` + `LC/BLC Integrado CENTRAL.xlsx`.
- Todo lo entregado usa Batch 7 pos. + contrapeso 45 kN → recalcular con V19 (topología también del V19).
- Bloqueo: .txt de ~75 MB; conector Drive corta en 10 MB; puente al PC desconectado. Pedido: conectar carpeta en app de escritorio o subir .zip (<10 MB).

## Nudos soldados Rev.5 (CIDECT 3, geometría STEP, revisión independiente hecha)
- Verifican: T directas (≤ 68 %), G5 (72 %), G3 (37 %), tubos ranurados/Whitmore (≤ 56 %), cruces verticales 80 en X (53 %).
- NO verifican (cargas viejas):
  - Cara del cordón bajo G8: 138 % como placa aislada (N15, N16, N18, N20, N22). Placa combinada G8+col+G8: fuerza neta ≈ 1 kN pero par 20,2 kN·m (N18 IZC/LC11) que CIDECT 3 (1996) no cubre → CBFEM con cargas V19 o refuerzo (I-4). Retirado el "33 %" anterior (error detectado por la revisión).
  - Corte de pared lateral, nota 1 tabla 3 (X con θ < 90°), aplicada literal: cruces 50×50 106 % (N175), cruce Pratt 110 % (I-7; con criterio cos θ > h1/h0 no aplicaría).
- Hallazgos: M-1 (cruce Pratt soldado en STEP, sin nudo en RISA), S-14 (50×50 = 4,8 mm en STEP), C-1b (largo mínimo de cordón en tubos ranurados L ≥ b efectivo).
- Correcciones de la revisión aplicadas: f_k = 0,8 sen θ f_kn en ec. 6.14 para X; n de la TI en G3; tabla 10 fuera de θ=90° declarada.

## Pendiente
1. Datos V19 → recalcular todas las memorias.
2. Decisiones: P-1, C-1, C-1b, I-2, I-3, I-4, I-5, I-6, I-7, M-1, S-7, S-14.
3. Revisión independiente del resto de las memorias (EI/HI, llaves, BPJ, bridas) cuando estén con V19.
