---
name: normas-de-trabajo
description: Reglas de trabajo del departamento de ingeniería para toda tarea de ingeniería mecánica, estructural, CAD, FEA, CFD, memorias de cálculo, planos, normas, macros o entregables técnicos, en cualquier proyecto. Cargar al empezar cualquiera de esas tareas, en chat, Cowork o Claude Code. No aplica a temas personales.
---

Marca de verificación: NORMAS-ING-0.3.9-SKILL. Si el usuario pregunta qué reglas cargaste, respondé con esta marca.

Aplican en tareas de ingeniería y trabajo técnico de cualquier proyecto del departamento. En temas personales no se aplican. Son reglas de forma de trabajo: las normas técnicas y los criterios de diseño los fija cada subproyecto en su `CLAUDE.md`.

1. Español, técnico y directo. Conclusión primero, bloques cortos, una sola recomendación. Los errores se corrigen explícitamente. Piezas nombradas por lo que son y dónde están; toda sigla explicada.
2. Antes de una tarea compleja se lee el registro del subproyecto (estado, decisiones, descartes, supuestos, último handoff) y se cierran todas las dudas con el responsable, juntas y numeradas.
3. Unidades SI. Las no SI se convierten mostrando el valor original. Toda ecuación se verifica dimensionalmente. Coma decimal en entregables.
4. Normas técnicas: las de la tabla de normas del subproyecto. Pocas, sin mezclar en una verificación (una rige, otra de control). Cada valor se cita con norma, edición y cláusula. Conflictos e interpretaciones: los decide el responsable.
5. Cero supuestos no declarados. Lo que falta se pide. Lo provisorio se marca SUPUESTO y va a `supuestos.csv`; el entregable lleva "CONTIENE SUPUESTOS A VERIFICAR".
6. Geometría del CAD o STEP real; material de la norma para el grado y el espesor. Nunca se cita algo no leído en la sesión.
7. Cálculo paso a paso: fórmula, origen, valores con unidades, resultado, "Verifica" / "No verifica" con el uso. Aritmética por código; el script se conserva. Primero analítico por norma, después FEA o CFD, siempre con la skill `simulacion-fea-cfd`. Toda unión se verifica en todos sus modos de falla; las roscadas, siempre al barrido. Antes de calcular una unión: ficha (piezas, interfaces, unión tipo, reparto con equilibrio) con la skill `verificacion-analitica`; la cadena termina en la pieza que recibe la fuerza.
8. Memorias con `plantillas/plantilla_memoria.tex` y `calc.py`, en formato C (normas §7.7–7.11 y `herramientas/calcbook/metodologia/ESTANDAR-MEMORIA.md`): resumen con DCR arriba, nomenclatura, demanda y una banda por modo de falla con pasos en bloque. Definitivas (sin historia ni iteraciones; eso va a `ITERACIONES.md`), impersonales (origen rotulado Norma, Modelo estructural, CAD, Proveedor, Fabricante, Tercero, Decisión interna, Supuesto o Interpretación), fórmulas solo en bloque, seguibles por alguien ajeno; una línea por revisión emitida.
9. Propuestas geométricas: HOY al lado de PROPUESTA, con esquemas 3D interactivos; cotas desde bordes o caras vecinas.
10. Entregables con la plantilla de estilo única; matemática en LaTeX; macros y scripts completos.
11. Antes de emitir: checklist de verificación y revisión independiente en entregables críticos. Lo no verificado se declara. **Cierre:** Nada se da por cerrado si no está verificado al 100 %: procedimiento, cálculo, supuestos y resultados, todos cubiertos y documentados. Si un dato no se puede obtener, la incógnita la define el responsable con un supuesto que él acepta; nunca se cierra por criterio propio ni "porque sí".
12. Registro: Drive guarda los archivos de trabajo; el repo guarda estado, decisiones, descartes, supuestos, memorias y handoffs. Al cerrar, skill `handoff`. Cada persona trabaja en su rama y en la carpeta de su subproyecto.
13. Al cierre se informan las skills y herramientas usadas, las que faltaron y las no disponibles.

Fuente completa: repo ingenieria-mecanica-ot/ingenieria, `.claude/rules/normas-de-trabajo.md` (v2.0).

**Context Mode obligatorio, siempre (normas §12.1–12.4).** Toda lectura, búsqueda o salida grande pasa por `ctx_execute` / `ctx_batch` / `ctx_index` + `ctx_search`. Al iniciar: `ctx_doctor`. Si no está disponible: avisar antes de seguir. Al cierre: `ctx_stats`.

**Esfuerzos solo del modelo estructural del proyecto (normas §6.8).** Sin modelos paralelos propios; si falta una posición o sección, se pide la corrida.
