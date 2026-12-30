---
name: memoria-calculo
description: Armar, revisar o actualizar una memoria de cálculo técnica en LaTeX con la plantilla de la oficina, con cuerpos libres, diagramas de esfuerzos, tensiones, círculo de Mohr, contacto y control automático de forma. Usar SIEMPRE antes de escribir o cambiar el texto o los esquemas de una memoria, y cuando el responsable pide una memoria, una verificación por norma para emitir, una nueva revisión (Rev. N) de una memoria existente o cuando un cálculo tiene que quedar documentado para alguien ajeno al proyecto.
---

# Memoria de cálculo

Fuente de las reglas: `.claude/rules/normas-de-trabajo.md` §4, §5, §6, §7, §8.4 y §14. Esta skill es el procedimiento; si algo choca, mandan las normas.

## 0. Antes de empezar
1. Correr la skill `inicio-tarea` si no se hizo: estado, decisiones vigentes, supuestos abiertos y preguntas en una sola tanda.
2. Copiar a la carpeta de la memoria `plantillas/plantilla_memoria.tex` (Rev. 2, ya en formato C: bandas `\chequeo` y pasos `\paso`/`\pasofig`), `plantillas/calc.py` y `plantillas/shigley-tikz.sty`. Si falta alguna, pedirla: no reconstruirla de memoria.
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

## 2 bis. Desarrollo y diagramas (obligatorio, estándar §2 bis)
Se escribe como un ejemplo resuelto de Shigley. Por pieza, en este orden: función y esquema, cuerpo libre con equilibrio, diagramas de esfuerzos, secciones críticas, tensiones en los puntos de la sección, círculo de Mohr del peor punto, verificación por norma y fatiga.

- La primera línea del `.tex` declara el contenido: `%% contenido: union, barra, eje, pieza, contacto, fatiga` (lo que corresponda). La tabla del estándar dice qué dibujos pide cada uno.
- Los dibujos se hacen con `esquemas.py`, de esta carpeta: clase `E` (piezas, cotas, fuerzas, cordones), `diagramas`, `elemento`, `mohr`, `contacto`, `sn` y `ciclo`. En un cuerpo libre hecho con `E` se antepone la línea `% esq:dcl`; en una sección con sus tensiones, `% esq:tensiones`.
- Toda gráfica es vectorial y usa la letra del documento: se dibuja en TikZ con `esquemas.py`. Si una gráfica sale de matplotlib (vistas del STEP, curvas con muchos puntos), se exporta en `.pgf` o `.pdf`, nunca en PNG, con `font.family: serif`, `font.size` igual al del texto (11 pt) y el ancho definido en pulgadas a partir de `\textwidth`, sin escalar después con `\resizebox`. Las vistas 3D pesadas van en `.pdf` vectorial: en `.pgf` pueden pasar la memoria de LaTeX. Las curvas se hacen con pgfplots, con leyenda y no con rótulos sobre las líneas. Los diagramas de esfuerzos llevan arriba la pieza con su apoyo y su carga (`diagramas(..., viga=...)`). Las cotas siguen la ISO 129-1: el valor va sobre la línea, sin cortarla; en las verticales, girado 90°. Ningún rótulo pisa una línea ni otro rótulo: `control_imagen()` lo revisa sobre el dibujo ya compilado y la memoria no se emite si falla; una figura escrita a mano se suma al control agregándola a `FIGS`.
- `hertz` da la franja y la presión de contacto. Se informa al lado de lo que pide la norma.
- Prohibido resolver una placa o una pieza con un modelo numérico propio (mallas, diferencias finitas, franjas). Se usa la expresión de la norma o del libro; si no hay, se declara.

## 2 ter. Forma (normas §7.7–7.11)
- Estándar completo: `herramientas/calcbook/metodologia/ESTANDAR-MEMORIA.md` (manda sobre este resumen).
- Formato C para toda memoria: resumen con DCR arriba → datos con esquema → demanda → una verificación por modo con cabecera → pasos en bloque (qué y por qué en una línea, fórmula, valores, resultado enmarcado, referencia en cursiva). Referencia: `herramientas/calcbook/metodologia/ejemplo-nudo1/memoria.py`.
- Memorias de uniones: primero la skill `verificacion-estructural`; la memoria lleva además la tabla de identificación de la unión, la demanda por interfaz con equilibrio, la cadena hasta la pieza que recibe, tres chequeos por cordón y el control con IDEA StatiCa (estándar §5).
- Lector sin la menor idea del tema. Nada de fórmulas dentro de párrafos. Todo símbolo definido con unidad y origen (también en la tabla de nomenclatura). Ningún número sin justificar.
- Impersonal ("se verifica"), sin personas ni roles: fuentes rotuladas Norma / Modelo estructural / CAD / Proveedor / Fabricante / Tercero / Decisión interna (ID) / Supuesto (ID) / Interpretación (ID).
- Si el proyecto tiene reglas propias de memoria (Nómade: criterios de diseño del `CLAUDE.md` del subproyecto), se aplican además de estas.
- Definitiva: sin versiones previas, cambios, errores ni iteraciones; una línea por revisión (Rev., fecha, alcance). La historia va a `ITERACIONES.md` / `LECCIONES.md` del subproyecto.

## 3. Contenido obligatorio
Portada con tabla de verificaciones y DCR, normas y revisión · índice · objeto y alcance · tabla de normas con interpretaciones (I-NN) · datos de entrada con nomenclatura · resumen de verificaciones · demanda · esquemas 2D tipo plano (vista + corte acotados, convenciones IRAM, `shigley-tikz.sty`, cotas fuera de rayados y líneas) · cálculo · alternativas evaluadas · FEA si hubo (§7.6 completo) · resumen · pendientes · supuestos vigentes · control de revisiones (una línea por revisión emitida: Rev., fecha, alcance) · referencias citadas.

Debe poder seguirla alguien ajeno al proyecto: de dónde sale cada valor, aunque quede larga.

## 4. Antes de emitir (§14)
**Control automático, siempre:** `python3 control_memoria.py <memoria>.tex` (en esta carpeta). Si dice «NO CUMPLE», la memoria no se emite ni se copia a Drive. No se quita una marca ni una declaración de contenido para que pase.

Checklist completo de las normas. En entregables críticos, revisión independiente: un hilo, agente o subagente que no participó revisa datos de entrada contra la fuente, cláusulas contra el texto y aritmética contra el script. Lo que no se pudo verificar se declara en la memoria.

## 5. Cierre
- Guardar `calc.py`, `.tex`, figuras y PDF en `proyectos/<proyecto>/memorias/<tema>/rev-N/`.
- Actualizar `memorias/INDICE.md` y cerrar con la skill `handoff`.
