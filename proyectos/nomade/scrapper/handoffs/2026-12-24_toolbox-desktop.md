# Handoff, 24 dic 2026: Toolbox en DESKTOP y bulones del puente

Continúa `2026-12-24_toolbox-bulones.md`. Evidencia en `bulones-toolbox/`. Decisión D-CR16.

## Hecho
- **Maestra** en `G:\Unidades compartidas\Ingeniería\Recursos\REC-Componentes CAD Standard\REC.CAD.BUL-Bulonería\Toolbox Maestra`: 1 891 archivos iguales a su lista sha1. Script en `herramientas/toolbox`, 11 pruebas.
- **DESKTOP:** `C:\SOLIDWORKS Data` igual a la maestra.
- **Nombre y descripción para la lista de materiales** en las 6 piezas ISO 7412, 7414 y 7416, sin renombrar archivos ni configuraciones y con la misma geometría (`bom-antes.csv`, `bom.csv`).
- **En G:** reemplazados los 6 conjuntos de `Comerciales\Bulonería` (KBP M12x110, M20x50, M20x60, M20x70; KBR M20x45, M20x50) y 20 STEP (10 de Conjuntos, 10 de Nudos). sha1 en `pase-a-G-sha1.csv`; ningún otro archivo de `V_Actual` cambió.
- **Control desde G:, sin guardar:** 0 errores, 13 616 componentes idénticos a la copia probada, 0 bulones genéricos, nada cargado de otra copia. Sigue el aviso previo del croquis «Union» de Apoyos cinta.
- **Largos contra lo decidido:** M20×45, ×50 y ×60 según D-114; M20×70 del deslizante según D-99 (paquete 38,1 mm, asoma 5,9 mm). El apriete dentro del puente se midió solo en el M20×70.
- SolidWorks no reescribió ningún archivo de la biblioteca al abrir los conjuntos y el puente.

## Respaldos en DESKTOP
| Carpeta | Contenido |
|---|---|
| `C:\SOLIDWORKS Data - respaldo 20261224-135553` | Biblioteca anterior de la PC |
| `C:\ingenieria\respaldos-toolbox\MAESTRA-20261224-antes-descripciones` | Las 6 piezas y las listas de la maestra antes de corregir |
| `C:\ingenieria\respaldo-G-20261224-buloneria` | Los 26 archivos de G: reemplazados, con sus carpetas y `sha1.csv` |

## Pendiente
1. **Definir la norma del nombre.** Las piezas dicen ISO 7412, 7414 y 7416; D-114 fija EN 14399-4 y EN 14399-6 para el puente, y D-86 fija tuerca ISO 4775, no ISO 7414, en la unión cinta–puente. La lista de materiales muestra lo que dice la pieza.
2. Instalar la maestra en las demás PC, incluida LaurusFede (`toolbox.bat Instalar`, con SolidWorks cerrado), antes de abrir y guardar el puente.
3. La columna «Versión» muestra el nombre de la configuración `ISO 7414  -M20`; renombrarla obliga a actualizar los conjuntos que la usan.
4. `Uniones\UCP - Fijo` y `UCP - Movil`, STEP del 11 dic, tienen tuerca y arandela genéricas; Fede no los incluyó.
5. Ajuste de Toolbox que evita la reescritura: sin identificar. Candidato sin probar: `DisableToolboxCustomPropAutoUpgrade`, en 0 en el registro.
6. Los 6 conjuntos conservan como última ruta de guardado la carpeta de ensayo `C:\ingenieria\ensayo-g7`; no es un vínculo y se actualiza al guardarlos.

UA-4 pasa de 47 a 43 sólidos: las 4 arandelas de menos son de la unión vecina, que solo entraban en la caja del nudo por el diámetro de la genérica (66 mm).
