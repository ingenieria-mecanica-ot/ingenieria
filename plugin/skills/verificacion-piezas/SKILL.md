---
name: verificacion-piezas
description: Dimensionar y verificar por norma, con cálculo analítico, piezas de estructura sueltas, es decir barra o perfil, chapa, nervio, asiento y ala, alma o pared con carga puntual. Incluye cómo leer la tensión en cada punto de una sección y el círculo de Mohr. Usar SIEMPRE antes de definir un espesor o un nervio, y antes de calcular, revisar u opinar sobre cómo trabaja una pieza. Si lo que se calcula es la unión entre piezas, verificacion-uniones; si gira o transmite par, calculo-mecanismos.
---
# Verificación analítica de piezas

Fuente: `.claude/rules/normas-de-trabajo.md` §3, §4 y §6. El entregable es una memoria: seguir también la skill `memoria-calculo`.

**Tres skills de cálculo, una por tema:** `verificacion-uniones`, `verificacion-piezas` (esta) y `calculo-mecanismos`. Un trabajo puede usar más de una: cada pieza va con la suya.

## Archivos
- `reglas.md`: flujo, factores, reglas vigentes, los casos de pieza y la lectura de tensiones. **Se lee siempre, primero.** Se genera desde `herramientas/definicion-verificacion/reglas.json`: no se edita a mano.
- Fatiga: `fatiga.md` de la skill `verificacion-uniones`. El procedimiento es el mismo.

## Procedimiento
1. Leer `reglas.md` y el registro del subproyecto. La norma que decide la fija el `CLAUDE.md` del subproyecto; esta skill no la elige.
2. **Cuerpo libre.** Se separa la pieza de lo que la rodea y se dibujan todas las fuerzas de afuera, con su origen. La suma de fuerzas y de momentos da cero. Sin esto no se calcula.
3. **Secciones críticas.** Se corta la pieza donde el esfuerzo es máximo y donde la sección cambia. En la cara cortada se ponen N, V, M y T.
4. **Modos de falla.** Todos los de la norma para esa pieza: fluencia, rotura, pandeo, corte, flexión fuera del plano, aplastamiento. El que no aplica se escribe con su motivo.
5. **Medida.** Se despeja la medida y se elige la comercial. Diseño nuevo, hasta uso 0.80; pieza que ya existe, hasta 1.00.
6. **Fatiga**, después de cerrar la resistencia.
7. **Control:** orden de magnitud, y la norma de control si el subproyecto la tiene. FEA solo en lo que la norma no cubre.

## Qué no se hace acá
- **Los perfiles los cierra RISA-3D**, hasta uso 0.80 y con el 0.93 del espesor de los tubos. Acá se verifican la punta de la barra y la fatiga.
- El conector y el reparto de fuerza entre piezas van con `verificacion-uniones`. La fuerza que recibe la pieza sale de ahí, igual y opuesta.
- **A resistencia no se suman tensiones elásticas** en las esquinas de una chapa: se usa la interacción plástica. La suma es para fatiga y para entender la sección.

## Citas
Antes de aplicar una cláusula se abre y se lee (skill `lectura-normas`).
