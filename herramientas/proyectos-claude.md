# Proyectos con hilos en claude.ai: cómo crearlos

Tres proyectos de trabajo: **Laurus (invernadero)**, **Nómade (arena)** y **Arien (silos)**. Las normas viven en el repo y en el plugin `ingenieria`; las instrucciones del proyecto solo apuntan a ellas y agregan el contexto propio. Si una regla cambia, se cambia en `.claude/rules/normas-de-trabajo.md`, no acá.

## Pasos (por proyecto)
1. claude.ai → Code → **Nuevo proyecto**. Nombre: el de la tabla.
2. **Repositorios:** agregar `ingenieria-mecanica-ot/ingenieria`. No agregar `biblioteca` (pesa; los hilos lo suman a demanda).
3. **Instrucciones:** pegar el bloque del proyecto (abajo). El límite es de 16 000 caracteres.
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

Niveles: departamento (normas) > proyecto > subproyecto (un responsable) > persona. Las normas técnicas, los factores, las corridas vigentes y los criterios de diseño los fija el CLAUDE.md de cada subproyecto. No se repiten acá: si algo de estas instrucciones difiere del repo, vale el repo.

Al empezar cualquier tarea, y al retomarla: actualizá tu rama con main; identificá el subproyecto y leé su CLAUDE.md, ESTADO.md (handoff maestro), DECISIONES.md, DESCARTES.md, supuestos.csv y el último handoff; después la skill inicio-tarea (todas las preguntas juntas y numeradas, solo las que el registro no contesta). No propongas nada que figure en DESCARTES.md sin un dato nuevo. Al cerrar: skill handoff (actualiza el registro, commit en la rama del hilo y PR).

Reglas que no se negocian:
1. Nada se da por cerrado si no está 100 % verificado en procedimiento, cálculo, supuestos y resultados. Un dato que falta se pide; solo el responsable lo define como supuesto.
2. Verificación analítica por norma con los esfuerzos del modelo estructural tal como salen del reporte. Prohibido armar modelos propios para completarlos.
3. El cálculo dimensiona antes del CAD; IDEA StatiCa y FEA controlan después (normas §6.9).
4. Nunca se cita una norma que no se leyó en la sesión.
5. Context Mode obligatorio (normas §12.1): ctx_doctor al empezar, ctx_stats al cerrar.
6. Revisión independiente antes de emitir (agente revisor-independiente).
7. Todo problema se entrega con propuestas simples. Una memoria por nudo, sistema, equipo o pieza.

Plugins: ingenieria (inicio-tarea, handoff, lectura-normas, memoria-calculo, verificacion-estructural, verificacion-piezas, calculo-mecanismos, simulacion-fea-cfd, estudio-alternativas, artefacto-ingenieria, solidworks-diseno-jerarquico, solidworks-macros-tablas), solidworks-estructural, fea-uniones e idea-statica-uniones. Al cierre se informan las skills usadas.

Archivos de trabajo (CAD, RISA, IDEA StatiCa, STEP, PDF, bibliografía): Google Drive. El repo guarda el registro, las memorias y la fuente de los artefactos.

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
Scrapper: seguí el preámbulo de proyectos/nomade/scrapper/HILOS.md. Archivos en G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo. Repo clonado en la PC: C:\ingenieria. Bibliografía: G:\Mi unidad\02 - Bibliografía Técnica (y repo biblioteca, a demanda).
```

## Arien
```
[bloque común]

Proyecto: Arien (silos). Carpeta del repo: proyectos/arien/. En arranque: empezar con la skill inicio-tarea y completar proyectos/arien/CLAUDE.md con lo que defina el responsable.
```

## Proyecto clásico "Laurus Fede"
Queda como archivo de solo lectura: no se borra. Tiene los chats con las memorias y los docs originales.
