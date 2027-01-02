# Handoff — Nómade — Choques, STEP y plano de planta — 2026-12-31

**ID:** H-20261231b · **Rama / PR:** `claude/project-thread-nxk8fx` / sin PR (no pedido) · **Sesión:** Claude Code en LaurusFede

## Estado al cerrar
| Tema | Estado | Detalle |
|---|---|---|
| Choques y espacio | medido, sin decisión | 8 problemas en `colisiones/README.md`. Nada se movió |
| STEP de 10.03 | hecho | 8 reemplazados en G:. Los 8 se reabrieron y el volumen coincide con el modelo. El noveno no se tocó |
| Antecámara | hecho | 3 ensambles y maestro devueltos al original; 0 errores |
| Ecuaciones | hecho | 57 de 57 ensambles iguales al respaldo |
| Cuenta del carro | hecho | 1456 componentes: 1149 piezas y 59 conjuntos activos (1208), 246 y 2 suprimidos. El 30 dic eran 1368, antes de sumar 88 de agarres y bulonería |
| Plano de planta 10.00.03 | hecho | En G:. Vista liviana y planta completa abiertas desde G:: 0 errores, 13 sistemas sin moverse, 42 relaciones sanas |

## Datos que conviene saber
- El motorreductor `Lentax KL45-180 30HP` tiene 48 superficies de catálogo. Al reabrir un STEP, 47 se cierran como sólidos y el volumen parece mayor. No es un error de exportación.
- `ReplaceReferencedDocument` no alcanza si otro componente sigue apuntando a la copia local.

## Decisiones y supuestos
D-PL12, D-PL13 y D-PL14. Abiertos: S-PL01 (tornillos M5), S-PL03 (goma 40 mm y punta de tapa 60 mm), S-PL05 (fin de recorrido del puente a 250 mm), S-PL06, S-PL07 y S-PL08 (posición del elevador).

## Pases a G: del 31 dic y cómo volver atrás
Los respaldos están en `C:\ingenieria\`. Se copian encima, con las mismas carpetas.

| Pase | Respaldo |
|---|---|
| Planta completa ordenada (handoff `2026-12-31_planta-en-G.md`) | `respaldo-G-20261231-antes-planta` |
| Clip VA 105: vistas y vínculos a archivos de la PC | `respaldo-G-20261231-antes-clip-vistas` |
| Antecámara: 3 ensambles y el maestro | `respaldo-G-20261231-antes-restaurar-antecamara` |
| 8 STEP de 10.03 | `respaldo-G-20261231-step-10.03` |
| Plano de planta: maestro anterior (la pieza es nueva: para volver, se retira) | `respaldo-G-20261231-antes-plano` |

**Causa del error de la antecámara (10.05):** el pase de la planta le agregó la configuración Light Weight, que suprimía placas. Las ecuaciones del ensamble leían cotas de esas placas y quedaron sin valor. Se corrigió volviendo al original; solo queda el material de las 5 piezas.

## Plano de planta: los 2 archivos que fueron a G: (D-PL14)
Los dos están en `10.00-Planta de Acopio\`.
1. `10.00.03 - Plano de planta.SLDPRT`: nuevo.
2. `10.00 - Planta de Acopio.SLDASM`: reemplaza al actual, con respaldo previo. Suma el plano y 42 relaciones de posición; ningún sistema se mueve.

## Pendiente
1. Decisión de Fede sobre los 8 problemas de choque.
2. Medida real de la goma del clip.
