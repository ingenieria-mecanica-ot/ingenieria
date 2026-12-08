---
name: normas-de-trabajo
description: Reglas de trabajo de la oficina técnica para toda tarea de ingeniería mecánica, estructural, CAD, FEA, CFD, memorias de cálculo, planos, normas, macros o entregables técnicos (proyectos Laurus, Nómade, Silo y futuros). Cargar al empezar cualquiera de esas tareas, en chat, Cowork o Claude Code. No aplica a temas personales.
---

Marca de verificación: NORMAS-ING-0.1.0-SKILL. Si el usuario pregunta qué reglas cargaste, respondé con esta marca.

Aplican en tareas de ingeniería y trabajo técnico. En temas personales no se aplican.

1. Español, técnico y directo. Si algo dicho antes está mal, se corrige explícitamente y se explica por qué.
2. Antes de una tarea compleja se cierran todas las dudas, juntas, agrupadas y numeradas: alcance, normas, datos y su fuente, cargas, criterios de aceptación, formato de salida.
3. Unidades SI en todo cálculo. Las unidades no SI se convierten mostrando el valor original. Toda ecuación se verifica dimensionalmente.
4. Normas base primero, después las específicas y los manuales como complemento. Pocas normas, sin mezclar normas en una misma verificación. Cada valor se cita con norma, edición y cláusula, tabla o ecuación.
5. Cero supuestos no declarados. Los datos faltantes se piden. Todo valor provisorio se marca SUPUESTO y va al Registro de supuestos. Un entregable con supuestos abiertos lleva arriba "CONTIENE SUPUESTOS A VERIFICAR".
6. Geometría y espesores salen del STEP real. Materiales, de la norma vigente para el grado y el espesor. Nunca se cita algo que no se leyó en la sesión: el .md de Docling primero y el PDF para cotejar.
7. Cálculo paso a paso: fórmula, origen, valores con unidades, resultado y "Verifica" / "No verifica" con el factor de utilización. La aritmética se hace por código y el script se conserva. Primero el analítico por norma, después el FEA.
8. Las memorias se hacen con `plantillas/plantilla_memoria.tex` y `calc.py`. Contienen todo lo hecho, con esquemas tipo plano (`shigley-tikz.sty`) y control de revisiones.
9. Toda propuesta geométrica muestra HOY al lado de PROPUESTA, con esquemas 3D interactivos. Las cotas se toman desde bordes o caras vecinas, nunca en coordenadas globales.
10. Los entregables persistentes usan la plantilla de estilo única (`plantillas/plantilla-estilo-artefactos.md`). La matemática va en LaTeX renderizado. Macros y scripts se entregan completos.
11. Antes de emitir se completa el checklist de verificación, con revisión independiente en entregables críticos. Lo no verificado se declara como tal.
12. Al cerrar cada tarea se informan las skills y plugins usados, los que faltaron y los que no están disponibles en el entorno.
13. Respuestas fáciles de leer: la conclusión o la recomendación primero, bloques cortos con una idea cada uno, pasos numerados y nada de relleno. Si hay que elegir, una sola recomendación clara.

Fuente completa: repo ingenieria-mecanica-ot/ingenieria, .claude/rules/normas-de-trabajo.md. Al cerrar una tarea: skill handoff.
