---
name: memoria-calculo
description: Armar, revisar o actualizar una memoria de cálculo técnica en LaTeX con la plantilla de la oficina (calc.py + plantilla_memoria.tex). Usar cuando el responsable pide una memoria, una verificación por norma para emitir, una nueva revisión (Rev. N) de una memoria existente o cuando un cálculo tiene que quedar documentado para alguien ajeno al proyecto.
---

# Memoria de cálculo

Fuente de las reglas: `.claude/rules/normas-de-trabajo.md` §4, §5, §6, §7, §8.4 y §14. Esta skill es el procedimiento; si algo choca, mandan las normas.

## 0. Antes de empezar
1. Correr la skill `inicio-tarea` si no se hizo: estado, decisiones vigentes, supuestos abiertos y preguntas en una sola tanda.
2. Copiar a la carpeta de la memoria `plantillas/plantilla_memoria.tex`, `plantillas/calc.py` y `plantillas/shigley-tikz.sty`. Si falta alguna, pedirla: no reconstruirla de memoria.
3. Si es una revisión, partir del `calc.py` de la revisión anterior, no de cero, y anotar en `ITERACIONES.md` qué cambió y por qué (no en la memoria).

## 1. Datos de entrada (nada sin fuente)
Cargar en `calc.py` cada dato con su fuente en un comentario:
- Geometría y espesores: medidos del STEP real (archivo y fecha). Nunca supuestos.
- Material: norma vigente, grado y espesor correctos (p. ej. IRAM-IAS U 500-503 tabla 1). Leer la tabla en la sesión.
- Cargas: solo de la fuente que fija el `CLAUDE.md` del proyecto.
- Lo que falte: SUPUESTO con ID S-NNN en `supuestos.csv` y en `SUPUESTOS` de `calc.py`, así sale en la portada con "CONTIENE SUPUESTOS A VERIFICAR".

## 2. Cálculo
- Toda la aritmética en `calc.py`. Nada a mano.
- Cada verificación: fórmula general → origen (norma, edición, cláusula/tabla/ecuación) → valores con unidades → resultado enmarcado → "Verifica"/"No verifica" con uso (%). Usos > 90 % en ámbar, > 100 % en rojo (ya lo hace `pct()`).
- Unidades SI; dimensiones controladas. Designaciones comerciales con su nombre.
- Una norma rige; otra puede ir como control, lado a lado y rotulada. No mezclar normas en una verificación.
- Si la norma da curvas o tablas, gráfico con los puntos verificados marcados.
- Orden de magnitud y sentido físico de cada resultado.

## 2 bis. Forma (normas §7.7–7.11)
- Estándar completo: `herramientas/calcbook/metodologia/ESTANDAR-MEMORIA.md` (manda sobre este resumen).
- Formato C para toda memoria: resumen con DCR arriba → datos con esquema → demanda → una verificación por modo con cabecera → pasos en bloque (qué y por qué en una línea, fórmula, valores, resultado enmarcado, referencia en cursiva). Referencia: `herramientas/calcbook/formato-memoria/g8c.py`.
- Lector sin la menor idea del tema. Nada de fórmulas dentro de párrafos. Todo símbolo definido con unidad y origen (también en la tabla de nomenclatura). Ningún número sin justificar.
- Impersonal ("se verifica"), sin personas ni roles: fuentes rotuladas Norma / Modelo estructural / CAD / Proveedor / Fabricante / Tercero / Decisión interna (ID) / Supuesto (ID) / Interpretación (ID).
- Definitiva: sin versiones previas, cambios, errores ni iteraciones; una línea por revisión (Rev., fecha, alcance). La historia va a `ITERACIONES.md` / `LECCIONES.md` del subproyecto.

## 3. Contenido obligatorio
Portada con franjas y tabla de casos/normas/revisión · índice · objeto y alcance · tabla de normas · datos de entrada con valores de ejemplo marcados (e) · esquemas 2D tipo plano (vista + corte acotados, convenciones IRAM, `shigley-tikz.sty`, cotas fuera de rayados y líneas) · cálculo · alternativas evaluadas · FEA si hubo (§7.6 completo) · resumen · pendientes · registro de supuestos · control de revisiones con tabla de cambios · referencias citadas.

Debe poder seguirla alguien ajeno al proyecto: de dónde sale cada valor, aunque quede larga.

## 3b. Redacción y formato (normas §7.8)
Si el proyecto tiene un estándar de memoria escrito (Nómade: `herramientas/calcbook/metodologia/ESTANDAR-MEMORIA.md`), se sigue punto por punto. En todo caso:
- Impersonal; sin nombres de personas ni "el responsable": el origen se nombra como Decisión interna, Supuesto, Interpretación, Proveedor, Fabricante, Tercero o Norma.
- Fórmulas solo en bloque (fórmula → valores → resultado), nunca dentro de un párrafo.
- Tabla de nomenclatura: cada símbolo con qué es, unidad y origen.
- Ningún número sin origen; cada paso dice qué calcula y por qué antes de la fórmula; párrafos cortos.
- La memoria es definitiva: sin versiones previas, errores ni iteraciones. El historial va al registro del proyecto (lecciones aprendidas).

## 4. Antes de emitir (§14)
Checklist completo de las normas. En entregables críticos, revisión independiente: un hilo, agente o subagente que no participó revisa datos de entrada contra la fuente, cláusulas contra el texto y aritmética contra el script. Lo que no se pudo verificar se declara en la memoria.

## 5. Cierre
- Guardar `calc.py`, `.tex`, figuras y PDF en `proyectos/<proyecto>/memorias/<tema>/rev-N/`.
- Actualizar `memorias/INDICE.md` y cerrar con la skill `handoff`.
