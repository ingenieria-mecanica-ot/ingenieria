---
name: solidworks-diseno-jerarquico
description: Ordenar, crear o reestructurar modelos de SolidWorks con diseño jerárquico (top-down): esqueleto, árbol de operaciones, croquis, relaciones de posición (mates), propiedades y BOM. Usar al reorganizar ensambles o piezas, recrear un CAD roto, armar un conjunto nuevo o revisar la calidad de un modelo antes de liberar planos.
---

# SolidWorks: diseño jerárquico

Fuente: instrucciones de la reorganización del CAD del proyecto 10 (3 dic 2026), copiadas en `proyectos/nomade/memoria-inicial/instrucciones-reorganizacion-solidworks.md`. Árbol y codificación del proyecto 10: `proyectos/nomade/memoria-inicial/organizacion-cad-10.03-10.04.md` (histórico: lo marcado PROPUESTO ahí no es regla). En otro proyecto, estas reglas se confirman con el responsable en `inicio-tarea`. Las macros, en `macros/banco-macros-solidworks.md` (skill `solidworks-macros-tablas`). Sin cálculo estructural acá: si la tarea lo necesita, pasa a `memoria-calculo`.

## 0. Antes de tocar archivos
1. Skill `inicio-tarea`: alcance, archivos involucrados, qué queda intacto, criterio de aceptación y cómo se verifica.
2. **Respaldo** (Pack and Go o copia de carpeta con fecha). Sin respaldo no se corre nada que escriba.
3. Confirmar el idioma de la instalación de SolidWorks en esa PC antes de escribir macros (dato a confirmar en las normas §11.1).
4. Piezas cortadas o grabadas no cambian de código ni de geometría sin autorización explícita.

## 1. Estructura
- Producto → conjunto (bulto de obra) → subconjunto o módulo soldado → pieza. Codificación del proyecto (en Nómade: `.01 Perfiles`, `.02 Gussets/Chapas`, `.03 Bridas/Sillas`, `.04–.07` libres, `.08 Módulos`).
- Cada conjunto tiene un **esqueleto** (`<código> - Esqueleto.SLDPRT`: planos, ejes, puntos, croquis de layout), insertado primero y fijo en el origen.
- Los parámetros maestros (luces, trochas, alturas, nudos) viven solo en el esqueleto o en el archivo de ecuaciones (.txt UTF-8 con BOM y CRLF; sin líneas `D@Sketch` en los maestros).
- Referencias externas solo hacia el esqueleto. Pieza ↔ pieza, solo con excepción registrada en `DECISIONES.md`.
- Comprados en `Comerciales/` (nombre = designación del fabricante, Estado = Comprado). Terceros en `Terceros/`, solo de referencia.
- Configuraciones solo para variantes reales. Lo repetido se resuelve con cantidad en el BOM.

## 2. Árbol de operaciones
Planos/esqueleto → cuerpo base → forma → cortes y agujeros → patrones y simetrías → redondeos y chaflanes al final. Una operación = una intención. Nombres descriptivos y carpetas por función. Sin errores ni advertencias de reconstrucción. Medir el tiempo de reconstrucción antes y después.

## 3. Croquis
Totalmente definidos. Referencias solo a origen, planos propios o del esqueleto; nunca a aristas de redondeos, chaflanes o cortes. Sin "Fijar" ni relaciones redundantes. Cotas desde bordes de chapa o caras vecinas, nunca en coordenadas globales.

## 4. Mates
Carpetas, números y versiones siguen las normas de trabajo §11.6 a §11.8: cada componente con función propia es un subensamble con su carpeta, numeración corrida sin saltos y versión vigente en `V_Actual`. Prohibido «Fix» en todo componente, también en el esqueleto: se ubica con mates contra los planos generales del ensamble. Mates contra planos y orígenes, no contra caras o aristas que cambian. Sin redundancias, conflictos ni mates en contexto. Carpetas por subconjunto. Subensambles rígidos salvo mecanismo real (registrado). Mate References en comerciales repetidos.

## 5. Propiedades y BOM
Código, Description (nombre real de la propiedad), Material vinculado al de SolidWorks (solo de la librería propia, leída de la norma), Espesor, Proceso, Proveedor, Estado, Revisión, Cantidad, Peso vinculado a SW-Mass. El BOM lee propiedades; nunca texto a mano.

## 6. Seguridad
Lotes: primero 1–3 archivos, revisión del responsable, después el resto. Nunca borrar: lo que sobra va a `_a_borrar/`. Renombrar o mover solo con SolidWorks, Pack and Go o la API.

## 7. Antes de dar por terminado
Reconstrucción forzada sin errores en todas las configuraciones · croquis definidos · mates sanos · referencias solo al esqueleto · propiedades vinculadas · masa antes/después igual si era solo organización · interferencias revisadas si se tocó geometría · logs revisados · `ESTADO.md` y `DECISIONES.md` del proyecto actualizados · revisión independiente en cambios grandes.
