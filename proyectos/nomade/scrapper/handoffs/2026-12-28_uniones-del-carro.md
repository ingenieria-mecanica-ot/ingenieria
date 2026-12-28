# Handoff, 28 dic 2026: uniones del carro

**Hecho, solo en la copia local** `C:\ingenieria\carro-uniones-20261228\V_Actual`: 29 chapas con croquis maestro de unión, esquinas vivas donde va cordón y Lateral izquierdo con N3 hacia adentro. Detalle y controles: `cad-uniones-carro/APLICACION.md`. G: no se tocó.

El redler quedó como mecanismo con topes y solo las configuraciones «Pistones» y «Tensores»: `cad-uniones-carro/MECANISMO.md`.

**Abierto.**
1. Pasar a G:. Aprobado y preparado en `_control\paso`, frenado: el puente usa el carro en «Recorrido mínimo», que se quitó. Primero el puente a «Pistones», con OK de Fede; después el carro. Ver `cad-uniones-carro/MECANISMO.md`.
2. N4 (hacia afuera, poco cordón) y N1: Fede decide si se quitan.
3. EN1 tiene esquinas redondeadas en bordes con cordón. No estaba en la lista de Fede y no se tocó.
4. TT2, TT5, TT6, TT7 y TT11 sin convertir, tapa única y antivuelco: van con la testera nueva, en otro hilo.

**Para la próxima sesión de SolidWorks.**
- Al redibujar un contorno se sueltan los mates que apoyan en sus bordes redondeados, también en ensambles de más arriba. Hay que revisarlos en todas las configuraciones; conviene apoyarlos en el agujero.
- `Save3` puede fallar sin aviso si el archivo se abrió en solo lectura: leer siempre lo que devuelve.
- La ventana de SolidWorks se ve mientras abre un ensamble. `scripts/guardia_oculta.py <PID>` la oculta en ese rato.
- Antes de quitar una configuración, mirar qué ensambles de arriba la usan (`ReferencedConfiguration`, abriendo liviano; la vista de revisión grande no la muestra).
