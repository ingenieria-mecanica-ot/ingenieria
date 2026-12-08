---
name: verificacion-uniones
description: Verificar una unión (abulonada, soldada, nudo de tubos, brida, empalme, unión roscada) por norma. Usar cuando hay que dimensionar o verificar bulones, cordones, chapas de unión, cartelas, nudos o roscas en cualquier proyecto.
---

# Verificación de uniones

Fuente: `.claude/rules/normas-de-trabajo.md` §3, §4 y §6. El entregable es una memoria: seguir también la skill `memoria-calculo`.

## Qué normas y en qué orden
Lo fija el `CLAUDE.md` del subproyecto (tabla de normas y criterio de verificación de uniones). Esta skill no elige normas. Si el subproyecto no lo definió, se pregunta al responsable antes de calcular. Una norma rige; otra puede ir como control, lado a lado y rotulada.

## Datos que se leen, no se suponen
- Geometría: del CAD o STEP real. Tabla de piezas con su función y ubicación.
- Inventario de cordones y bulones: del CAD, con la regla de taller del subproyecto.
- Cargas: de la fuente que fija el subproyecto, con barra, nudo y combinación que gobierna.
- Material: grado y espesor leídos de la norma vigente.

## Reglas fijas
- Todos los modos de falla aplicables de cada eslabón del camino de carga. Una unión que no verifica no se produce.
- Uniones roscadas: siempre el barrido de rosca.
- Separaciones y distancias a bordes por la norma; aparte, comprobar en el CAD que entra la herramienta de apriete.
- Cordones con luz de raíz: informar la garganta efectiva.
- Toda norma o método que se sume entra primero en la tabla de normas de la memoria.
- FEA después del analítico completo, según lo que pida el subproyecto.

## Esquemas
Vista del plano de la junta con las piezas de atrás en relleno suave, zonas libres rayadas y bulones con su arandela; cotas desde bordes de chapa. Toda propuesta de cambio, con "HOY" al lado de "PROPUESTA".

## IDEA StatiCa
Si la unión se modela en IDEA, usar la skill `ideastatica:connection-api`. El resultado va como control del analítico, no lo reemplaza.
