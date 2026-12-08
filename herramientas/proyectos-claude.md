# Proyectos con hilos en claude.ai: cómo crearlos

Tres proyectos de trabajo: **Laurus (invernadero)**, **Nómade (arena)** y **Arien (silos)**. Las normas viven en el repo y en el plugin `ingenieria`; las instrucciones del proyecto solo apuntan a ellas y agregan el contexto propio. Si una regla cambia, se cambia en `.claude/rules/normas-de-trabajo.md`, no acá.

## Pasos (por proyecto)
1. claude.ai → Code → **Nuevo proyecto**. Nombre: el de la tabla.
2. **Repositorios:** agregar `ingenieria-mecanica-ot/ingenieria`. No agregar `biblioteca` (pesa; los hilos lo suman a demanda).
3. **Instrucciones:** pegar el bloque del proyecto (abajo). Cada bloque tiene menos de 2.000 caracteres (el límite es 16.000).
4. **Context:** agregar la carpeta de Drive `02 - Bibliografía Técnica` cuando esté el `CATALOGO.md` (fase F5 del pipeline local). Para Nómade, también `Datos RISA`.
5. Abrir un hilo y preguntar: "Voy a verificar una unión abulonada. ¿Qué reglas y marcas cargaste?". Anotar el resultado en `herramientas/piloto.md` (prueba P6).

| Proyecto | Nombre en claude.ai | Carpeta del repo | Carpeta de artefactos |
|---|---|---|---|
| Laurus | Laurus (invernadero) | `proyectos/laurus/` | Laurus (invernadero) |
| Nómade | Nómade (arena) | `proyectos/nomade/` | Nómade (arena) |
| Arien | Arien (silos) | `proyectos/arien/` | Arien (silos) |

## Bloque común (va al principio de los tres)
```
Proyecto de trabajo de la oficina técnica (organización ingenieria-mecanica-ot). Rigen las normas de trabajo del repo ingenieria: .claude/rules/normas-de-trabajo.md (marca NORMAS-ING-1.2-REPO). Si el repo no cargó, usá la skill normas-de-trabajo del plugin ingenieria y avisalo.

Al empezar cualquier tarea: leé proyectos/<proyecto>/CLAUDE.md, ESTADO.md, DECISIONES.md y el último handoff; después la skill inicio-tarea (todas las preguntas juntas y numeradas). Al cerrar: skill handoff (handoff, ESTADO, DECISIONES, supuestos.csv, commit en la rama del hilo y PR).

Skills de trabajo del plugin: memoria-calculo, verificacion-uniones, solidworks-diseno-jerarquico, solidworks-macros-tablas, estudio-alternativas, lectura-normas, artefacto-ingenieria. Revisión independiente: agente revisor-independiente.

Bibliografía: Drive "02 - Bibliografía Técnica" (CATALOGO.md + .md por capítulo). Nunca citar algo que no se leyó en la sesión.

Respuestas: español, conclusión primero, bloques cortos, una sola recomendación.
```

## Laurus (invernadero)
```
[bloque común]

Proyecto: Laurus. Carpeta del repo: proyectos/laurus/. Invernadero hidropónico vertical de lechuga en Hawái: estructura de aluminio y simulación climática (Python; MATLAB heredado). Es un producto para vender: apunta a normas de EE. UU., Europa y resto del mundo.
Datos y criterios propios: proyectos/laurus/CLAUDE.md y memoria-inicial/.
Artefactos: carpeta "Laurus (invernadero)" de la página Artifacts.
```

## Nómade (arena)
```
[bloque común]

Proyecto: Nómade. Carpeta del repo: proyectos/nomade/. Planta de acopio de arena para fracking: puente recuperador, carro del redler, uniones y vía. Rige ISO 5049-1, con CIRSOC 301 / AISC 360 lado a lado.
Cargas de las uniones: solo Drive › Datos RISA (V19). No hay más corridas del modelo integrado.
Historial sep–dic 2026: proyectos/nomade/memoria-inicial/. Decisiones: DECISIONES.md (D-NNN). Memorias: memorias/INDICE.md; paquete completo en D:\LAURUS\NEXA (PC de FEA).
Artefactos: carpeta "Nómade (arena)" de la página Artifacts.
```

## Arien (silos)
```
[bloque común]

Proyecto: Arien. Carpeta del repo: proyectos/arien/. Todavía sin definir: arrancar con la skill inicio-tarea y completar proyectos/arien/CLAUDE.md con lo que el responsable defina.
Artefactos: carpeta "Arien (silos)" de la página Artifacts.
```

## Proyecto clásico "Laurus el responsable"
Queda como **archivo de solo lectura**: no se borra. Tiene el texto de las memorias, las notas y la bibliografía adjunta. Cuando todo esté en el repo (paquete de `D:\LAURUS\NEXA` incluido), se puede archivar.
