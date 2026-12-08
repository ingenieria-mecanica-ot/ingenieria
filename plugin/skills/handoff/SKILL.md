---
name: handoff
description: Cierre de una tarea, de un hilo o de la sesión de trabajo en un proyecto de ingeniería. Usar cuando el responsable dice que cierra, cambia de tema, se va, o pide un handoff o un resumen para retomar después; también al terminar un entregable. Deja todo en el repo para que otra sesión, PC o hilo retome sin perder nada.
---

# Handoff

Objetivo: que la próxima sesión, en cualquier dispositivo, retome sin preguntar lo que ya se sabe. Lo que no queda en el repo no existe para la próxima sesión.

## 1. Escribir el handoff
Archivo nuevo: `proyectos/<proyecto>/handoffs/AAAA-MM-DD_<tema>.md`, con la plantilla `plantillas/HANDOFF.md`. Todas sus secciones se completan; si una no aplica, se escribe "no aplica".

Reglas:
- Solo hechos de esta sesión, con su fuente. Nada inventado ni estimado.
- Cada decisión del responsable lleva su ID D-NNN; cada supuesto, su ID S-NNN.
- Los entregables se nombran con su ruta y versión (memoria `M-<tema>-RevN`, artefacto `A-<nombre>` con su link).
- Los datos de entrada se nombran con archivo de Drive y fecha.

## 2. Actualizar los registros
1. `DECISIONES.md`: agregar las decisiones nuevas (ID, fecha, tema, decisión, motivo, reemplaza a). No borrar las viejas: marcarlas "reemplazada por D-NNN".
2. `supuestos.csv`: agregar o cerrar supuestos.
3. `ESTADO.md`: mover el tema a cerrado, en curso o bloqueado, con link al handoff.
4. Si cambió un artefacto: guardar su fuente en `artefactos/<nombre>/index.html` y actualizar `artefactos/INDICE.md`.

## 3. Guardar en git
- Commit en la rama de la tarea con el mensaje `[<proyecto>][<tema>] <qué se hizo> (D-…, S-…)`.
- Push y PR hacia `main`. el responsable revisa y hace merge.
- Si no hay repo disponible: entregar el handoff y los cambios como archivos y avisar que falta subirlos.

## 4. Cerrar en el chat
Tres líneas como máximo: qué quedó hecho, qué queda pendiente y el primer mensaje sugerido para retomar. Después, las skills y plugins usados y los que faltaron.
