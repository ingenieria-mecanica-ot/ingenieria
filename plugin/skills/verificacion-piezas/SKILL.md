---
name: verificacion-piezas
description: Dimensionar y verificar piezas generales sin función estructural clara, es decir soportes de sensores, cables, caños o cajas, tapas, guardas, separadores, bujes, tacos, clips y agregados, y decidir cuándo una pieza no necesita cuenta. Usar antes de definir la medida o la fijación de un accesorio, y antes de soldar o agujerear una barra de la estructura para colgarle algo. Si la pieza está en el camino de carga de la estructura (perfil, chapa, cartela, nervio, unión), verificacion-estructural; si gira o transmite par, calculo-mecanismos.
---
# Piezas generales

Fuente: `.claude/rules/normas-de-trabajo.md` §3, §4 y §6. Para documentar: skill `memoria-calculo`.

**Tres skills de cálculo, una por tema:** `verificacion-estructural`, `verificacion-piezas` (esta) y `calculo-mecanismos`. Un trabajo puede usar más de una: cada pieza va con la suya.

## Archivos
- `reglas.md`: el orden, con qué se calcula, los cuatro casos, las reglas y lo que falta definir. **Se lee siempre, primero.** Se genera desde `herramientas/definicion-piezas/reglas.json`: no se edita a mano.

## Procedimiento
1. **¿Entra acá?** Se escribe qué hace la pieza y qué pasa si se rompe. Decide el camino de carga: si al sacarla la estructura y la máquina siguen trabajando, va acá.
2. **Carga real.** Peso propio y de lo que sostiene, del CAD o del catálogo. Lo que falta se pide.
3. **Cuerpo libre** de la pieza sola, con las reacciones en su fijación. La suma da cero.
4. **Corte crítico**: la raíz, el pliegue o el centro de la luz. Tensión de von Mises contra la fluencia, y flecha.
5. **Fijación** con `verificacion-estructural`, hasta la pieza que recibe la fuerza. La carga de un accesorio no pasó por RISA: el factor ν se aplica acá, una sola vez.
6. **Efecto en la estructura.** Un cordón o un agujero en una barra le crea un detalle de fatiga aunque el agregado no lleve carga. Se verifica la barra, no solo el agregado. Preferir abrazadera.
7. **Registro.** Una fila por pieza en la tabla de accesorios. Si no hubo cuenta, el motivo.

Lo que figura en `reglas.md` como «Por definir» no es regla: se usa la propuesta, se declara SUPUESTO y se carga en `supuestos.csv`.

**Antes de emitir** la memoria de accesorios: revisión independiente, igual que las demás.

## Citas
Antes de aplicar una cláusula se abre y se lee (skill `lectura-normas`).
