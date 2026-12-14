# Estándar de memoria de cálculo (formato C)

Vale para toda memoria del proyecto Nómade desde el 14 dic 2026 (decisiones D-89, D-95 y D-96 del scrapper). Ejemplo de referencia: `herramientas/calcbook/formato-memoria/g8c.py` (cálculo con `herramientas/calcbook/motor/aisc.py`) y su PDF en `/mnt/project-files/herramientas/calcbook/memoria-G8-formatoC.pdf`. Parte de `plantillas/plantilla_memoria.tex` (marca Laurus): no se inventan maquetas propias.

## 1. Estructura
1. **Portada:** logo, título, tabla de verificaciones con su DCR (la que gobierna en negrita), normas, archivo de cálculo, revisión. Recuadro "CONTIENE SUPUESTOS A VERIFICAR" solo con los supuestos vigentes.
2. **Objeto, alcance y revisiones:** qué se verifica y qué queda fuera. Tabla de revisiones: Rev., fecha y alcance de la emisión (nada más).
3. **Normas y documentos:** norma, edición, uso, si rige o es control. Debajo, las interpretaciones (I-NN), cada una con su decisión interna.
4. **Datos de entrada:** esquema del conjunto acotado (cotas del STEP), datos agrupados por pieza con superíndice (G8, PR, w…) y **tabla de nomenclatura**: símbolo, qué es, unidad, origen.
5. **Resumen de verificaciones:** tabla verificación / estado de carga que gobierna / demanda / capacidad / DCR / OK, y desglose de factores del proyecto.
6. **Demanda:** de dónde sale cada fuerza (RISA, barra, nudo, combinación), geometría del método usado paso a paso, diagrama de cuerpo libre y control de equilibrio.
7. **Verificaciones:** una banda por modo de falla (título, combinación, demanda, capacidad, DCR, estado). Dentro, pasos.
8. **Supuestos vigentes y pendientes.** Referencias.

## 2. Cada paso de cálculo
- Título en negrita y **una línea** que dice qué se calcula y para qué, en lenguaje llano.
- Ecuación **en bloque**: fórmula general → valores con unidades → resultado (el final, enmarcado).
- Referencia a la derecha, en gris: norma, edición y cláusula, tabla o ecuación.
- Esquema de línea chico con **solo la magnitud de ese paso en rojo**.
- Ningún número sin origen: es un dato de la tabla de entrada o el resultado de un paso anterior, nombrado.

## 3. Redacción (D-96)
1. **Impersonal:** "se verifica", "se adopta", "se toma". Nunca primera persona, nombres de personas ni "el responsable".
2. **Vocabulario fijo para el origen de un dato o criterio:** Decisión interna (D-NN), Supuesto (S-NN), Interpretación (I-NN), Proveedor, Fabricante, Tercero, Norma.
3. **Fórmulas nunca dentro de un párrafo.** En el texto solo puede aparecer un símbolo ya definido.
4. **Todo símbolo se define la primera vez** (tabla de nomenclatura) con su unidad y su origen.
5. **Párrafos de hasta tres renglones.** Lo que no entra va a una tabla o a un esquema.
6. **Escrita para alguien ajeno al tema:** cada paso dice qué se calcula y por qué antes de la fórmula; cada criterio, de dónde sale.
7. **Definitiva (D-95):** sin versiones previas, errores corregidos, iteraciones ni referencias al proceso de trabajo. Ese historial va a `LECCIONES.md` y al registro del subproyecto.

## 4. Esquemas
Dibujos de línea (contornos negros, cortes en zigzag, ejes de trazo y punto), color solo en el esquema del resumen. Sin superposición de flechas, cotas ni rótulos; rótulos dentro de las piezas. Cotas desde bordes de pieza (D-74). Compilación con 0 cajas desbordadas (Overfull).

## 5. Antes de emitir
Checklist de las normas de trabajo §15, revisión independiente y control de este estándar punto por punto.
