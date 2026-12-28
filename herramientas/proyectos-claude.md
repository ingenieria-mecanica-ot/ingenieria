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
| Laurus | Laurus | `proyectos/laurus/` | Laurus (invernadero) |
| Nómade | Nomade | `proyectos/nomade/` | Nómade (arena) |
| Arien | Arien | `proyectos/arien/` | Arien (silos) |

## Bloque común (va al principio de los tres)
```
Proyecto de trabajo del departamento de ingeniería (organización ingenieria-mecanica-ot). Rigen las normas de trabajo del repo ingenieria: .claude/rules/normas-de-trabajo.md (marca NORMAS-ING-2.0-REPO). Si el repo no cargó, usá la skill normas-de-trabajo del plugin ingenieria y avisalo.

Niveles: departamento (normas) > proyecto > subproyecto (un responsable) > persona. Las normas técnicas y los criterios de diseño los fija el CLAUDE.md de cada subproyecto, no las normas generales.

Al empezar cualquier tarea: identificá el subproyecto y leé su CLAUDE.md, ESTADO.md (handoff maestro), DECISIONES.md, DESCARTES.md, supuestos.csv y el último handoff; después la skill inicio-tarea (todas las preguntas juntas y numeradas). No propongas nada que figure en DESCARTES.md sin un dato nuevo. Al cerrar: skill handoff (actualiza el registro, commit en la rama del hilo y PR).

Skills del plugin: memoria-calculo, verificacion-analitica, solidworks-diseno-jerarquico, solidworks-macros-tablas, estudio-alternativas, lectura-normas, artefacto-ingenieria. Revisión independiente: agente revisor-independiente.

Archivos de trabajo (CAD, RISA, IDEA, STEP, PDF, bibliografía): Google Drive. El repo guarda el registro, las memorias y la fuente de los artefactos.

Respuestas: español, conclusión primero, bloques cortos, una sola recomendación; piezas nombradas por lo que son y dónde están, siglas explicadas.
```

## Laurus
```
[bloque común]

Proyecto: Laurus. Carpeta del repo: proyectos/laurus/. Invernadero hidropónico vertical: estructura de aluminio y simulación climática. Producto para vender: normas de EE. UU., Europa y resto del mundo. Estado: en pausa.
```

## Nómade
```
[bloque común]

Proyecto: Nómade (planta de acopio de arena). Carpeta del repo: proyectos/nomade/ (contexto de planta en su CLAUDE.md). Subproyectos: scrapper/ (puente recuperador, carro del redler, vía y uniones; responsable Federico Allegri); arcos, carpa y norias se crean cuando arranquen.
En Scrapper: cargas solo de Drive › Datos RISA (V19); no hay más corridas del modelo integrado.
```

## Arien
```
[bloque común]

Proyecto: Arien (silos). Carpeta del repo: proyectos/arien/. En arranque: empezar con la skill inicio-tarea y completar proyectos/arien/CLAUDE.md con lo que defina el responsable.
```

## Proyecto clásico "Laurus Fede"
Queda como archivo de solo lectura: no se borra. Tiene los chats con las memorias y los docs originales.
