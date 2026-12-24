# Handoff, 24 dic 2026: Toolbox en DESKTOP y bulones del puente

Continúa `2026-12-24_toolbox-bulones.md`. Evidencia en `bulones-toolbox/`.

## Hecho
- **Maestra** en `G:\Unidades compartidas\Ingeniería\Recursos\REC-Componentes CAD Standard\REC.CAD.BUL-Bulonería\Toolbox Maestra` (pedido de Fede): 1 891 archivos iguales a su lista sha1. Script en `herramientas/toolbox`, 11 pruebas.
- **DESKTOP:** `C:\SOLIDWORKS Data` igual a la maestra. La de fábrica quedó en `C:\SOLIDWORKS Data - respaldo 20261224-135553`.
- **Nombre y descripción para la lista de materiales** en las 6 piezas ISO 7412, 7414 y 7416 (pedido de Fede), sin renombrar archivos ni configuraciones y con la misma geometría. Anteriores en `C:\ingenieria\respaldos-toolbox\MAESTRA-20261224-antes-descripciones`.
- **En copia** (`C:\ingenieria\ensayo-g7`): los 6 conjuntos reparados y 20 STEP. Puente: 0 errores, 13 616 componentes, el mismo aviso de antes (croquis «Union» de Apoyos cinta).
- KBP M20x70: paquete 38,1 mm, asoma 5,9 mm; el largo 70 corresponde.

## Pendiente
1. Con el OK de Fede: pasar a G: los 6 conjuntos de `Comerciales\Bulonería` y los 20 STEP (`step-control.csv`), con respaldo.
2. Instalar la maestra en las demás PC (`toolbox.bat Instalar`, con SolidWorks cerrado) antes de abrir y guardar el puente.
3. La columna «Versión» muestra el nombre de la configuración `ISO 7414  -M20`; renombrarla obliga a actualizar todos los conjuntos que la usan.
4. `Uniones\UCP - Fijo` y `UCP - Movil`, STEP del 11 dic, tienen tuerca y arandela genéricas; no están entre los 20.
5. Ajuste de Toolbox que evita la reescritura: sin identificar. Con la maestra instalada no se reescribió ningún archivo al abrir los conjuntos y el puente.

UA-4 pasa de 47 a 43 sólidos: las 4 arandelas de menos son de la unión vecina, que solo entraban en la caja del nudo por el diámetro de la genérica (66 mm).
