# Handoff, 28 dic 2026: uniones del carro

**Hecho y pasado a `V_Actual` de G:** (40 archivos, 17:23): 29 chapas con croquis maestro de unión, esquinas vivas donde va cordón, Lateral izquierdo con N3 hacia adentro y redler como mecanismo con topes, solo con «Pistones» y «Tensores». El puente usa el carro en «Pistones». Detalle: `cad-uniones-carro/APLICACION.md` y `MECANISMO.md`. Respaldo: `C:\ingenieria\respaldo-G-20261228-uniones`.

**A cargo de Fede (28 dic, 17:49).** Nervios N4 y N1, y otros cambios chicos. Los STEP viejos se rehicieron a las 18:26, a su pedido: ver «STEP» en `MECANISMO.md`.

**Tiempos.** El carro abre en 39 a 49 s en disco local (unos 27 s a la mañana) y en 48 a 59 s desde G:. Fede los aceptó; no se buscó la causa.

**Abierto.**
1. Redler (10.06), no se tocó: los rodillos 04 a 07 del Bastidor central repiten los 08 a 11 del ensamble, y el «Cáncamo módulos-3» entra en la base de un soporte SKF. Ver «Los 188 choques» en `MECANISMO.md`.
2. Toolbox: 3 piezas DIN de DESKTOP difieren de la maestra desde el 28 dic a las 12:04–12:05: `hex nut gradec_din`, `circlip for shafts normal_din` y `plain washer grade a_din`. Mismas configuraciones; cambian datos internos guardados. El puente las carga por un subensamble. No se tocaron ni la PC ni la maestra.
3. EN1 tiene esquinas redondeadas en bordes con cordón. No estaba en la lista de Fede y no se tocó.
4. TT2, TT5, TT6, TT7 y TT11 sin convertir, tapa única y antivuelco: van con la testera nueva, en otro hilo.
5. En `10.03.01.04 - Accesorios` hay dos marcas `~$` del 4 dic (KBP y KBR M20x60) de archivos que ya no existen. No se tocaron.

**Copia local.** `C:\ingenieria\carro-uniones-20261228\V_Actual` quedó igual a G: (226 archivos, sha1). Lo que tenía distinto está en `_control\copia-antes-de-igualar-a-G`.

**Para la próxima sesión de SolidWorks.**
- Al redibujar un contorno se sueltan los mates que apoyan en sus bordes redondeados, también en ensambles de más arriba. Hay que revisarlos en todas las configuraciones; conviene apoyarlos en el agujero.
- `Save3` puede fallar sin aviso si el archivo se abrió en solo lectura: leer siempre lo que devuelve.
- La ventana de SolidWorks se ve mientras abre un ensamble. `scripts/guardia_oculta.py <PID>` la oculta en ese rato.
- Antes de quitar una configuración, mirar qué ensambles de arriba la usan (`ReferencedConfiguration`, abriendo liviano; la vista de revisión grande no la muestra).
- SolidWorks busca las referencias también en su carpeta de trabajo: una copia del puente tomó el carro de la copia local en lugar del de G:. Apartar las copias locales mientras se abre y comprobar la ruta de cada componente antes de guardar (`scripts/comparar_puente.py`).

**Cierre.** Skills: solidworks-diseno-jerarquico y systematic-debugging. Context Mode: activo, 31 % de la salida de la sesión quedó afuera del chat (330 KB).
