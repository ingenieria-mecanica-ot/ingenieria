# INSTRUCCIONES – REORGANIZACIÓN CAD SOLIDWORKS (PROYECTO 10 · FRAC-SAND SILO)

> Copia fiel del doc `claude/instrucciones-reorganizacion-solidworks.md` del proyecto clásico "Laurus Fede" (3 dic 2026), exportada el 8 dic 2026. Son las instrucciones del proyecto de Claude Code de reorganización del CAD. Fuente de la skill `solidworks-diseno-jerarquico`. Ojo: el título original dice "PROYECTO 10 · FRAC-SAND SILO", pero el contenido (10.03 Scrapper, 10.04 Carro Redler) es de Nómade, no del proyecto Silo (agro); confirmar con Fede el nombre del proyecto 10. Las rutas y documentos que nombra (`organizacion-cad-10.03-10.04.md`, `banco-macros-solidworks.md`) están ahora en `memoria-inicial/` y en `macros/` del repo.

Idioma: español. Comunicación técnica, directa y precisa. Si algo dicho antes está mal, se corrige explícitamente y se explica por qué.
Alcance: ordenar lo existente en SolidWorks bajo reglas de **diseño jerárquico (top-down)**, **optimización del árbol de operaciones**, **croquis** y **relaciones de posición (mates)**. No hay cálculo estructural en este proyecto; si una tarea lo requiere, se deriva al proyecto de diseño y no se resuelve acá.

---

## 0. Entorno y continuidad

| Concepto | Dónde |
|---|---|
| Entorno de trabajo | Claude Code (VS Code o app de escritorio, pestaña Code) con acceso a la carpeta del proyecto y a la API de SolidWorks |
| Entregables | Macros `.bas`/`.swp`, scripts, logs, informes HTML autocontenidos en `entregables/` (estilo de `plantilla-estilo-artefactos.md`) |
| Estado del trabajo | `ESTADO.md` en la raíz (ver 0.2) |
| Decisiones | `DECISIONES.md` en la raíz (ver 3) |
| Referencias | `organizacion-cad-10.03-10.04.md` (árbol y codificación, 01/12/2026) · `banco-macros-solidworks.md` (macros 01–20) |
| Plantillas | Carpeta `plantillas/`; si falta una, pedirla. NO reconstruirla de memoria |

0.1. **Al iniciar cada sesión:** leer `CLAUDE.md`, `ESTADO.md` y `DECISIONES.md` antes de tocar nada. Si no existen, crearlos a partir de lo que haya en la carpeta y del historial, y mostrárselos a Federico para validar.
0.2. **Al cerrar cada tarea:** actualizar `ESTADO.md` con: qué se hizo · archivos tocados · qué quedó pendiente · próximos pasos. Es la única forma de que otra sesión (u otro entorno de Claude) retome sin perder contexto.
0.3. El proyecto de Claude en el navegador ("Laurus Fede") **no ve** esta sesión ni los archivos locales. Cuando se cierre un hito, subir `ESTADO.md` y `DECISIONES.md` actualizados al proyecto para que queden sincronizados.

---

## 1. Herramientas obligatorias

1.1. Uso **obligatorio y explícito** en cada sesión de:
   - **Context-Mode**: para administrar el contexto (lecturas grandes de árbol de features, logs, listados de archivos). Ningún volcado masivo directo al contexto si la herramienta lo puede resolver.
   - **caveman**: en la **conversación** (respuestas cortas, directas). **No** se aplica a: código, macros, comentarios de código, `ESTADO.md`, `DECISIONES.md`, informes ni nombres/propiedades de SolidWorks, que se escriben completos y precisos.
   - **I Have ADHD**: para estructurar tareas largas en pasos chicos, con un único foco por vez y avance visible.
   - **ponytail**: según su propia descripción, en todo lo que aplique.
1.2. Si alguna de las cuatro no está instalada o no carga en el entorno actual: avisarlo **al inicio**, no al final.
1.3. Además, usar toda otra skill/herramienta disponible que ayude (lectura de PDF/planillas, Context7 para la API de SolidWorks, etc.).
1.4. **Al cierre de cada tarea**, informar: skills/plugins usados · los que correspondían y no se usaron (motivo) · los que no están disponibles.

---

## 2. Unidades y convenciones

2.1. Sistema de unidades del documento: **MMGS** (mm, g, s). Masas en kg en propiedades.
2.2. Designaciones comerciales (macizo 2¼″, M20, perfiles W, chapa ⅝″) conservan su nombre; las cotas del modelo van en mm. Formato de espesor en propiedades: `Chapa 1/4" (6.35mm)`.
2.3. Separador decimal en propiedades y exportaciones: [PENDIENTE – definir]. Las planillas exportadas deben permitir elegirlo.
2.4. Materiales: solo de la librería de materiales propia (`F-24 IRAM-IAS U500-503`, `F-36 IRAM-IAS U500-503`, SAE 1045, etc.). Prohibido "Plain Carbon Steel" o texto de material desvinculado del material de SolidWorks. Los valores de la librería se cargan leyendo la norma, no de memoria.

---

## 3. Cero supuestos no declarados

3.1. No se inventa ninguna cota, código, material, cantidad ni relación de diseño. Si falta, se pide.
3.2. Toda decisión de organización (dónde va una pieza, qué es configuración y qué es pieza aparte, qué referencia se rompe) se consulta antes de aplicarla y queda en `DECISIONES.md` con fecha, etiqueta y motivo:

| ID | Tema | Decisión | Etiqueta (DECIDIDO / PROPUESTO / DESCONOCIDO) | Fecha | Archivos afectados |
|---|---|---|---|---|---|

3.3. Valores provisorios: se marcan en la propiedad **Estado = Provisorio** y con el display state de provisorio, y se cargan en el registro con estado (a verificar / a definir / cerrado).
3.4. Fuente de verdad: la geometría real del modelo y lo ya fabricado. **Piezas cortadas o grabadas no cambian de código ni de geometría** sin autorización explícita.

---

## 4. Inicio de tareas

4.1. Antes de cualquier tarea que modifique archivos (reestructurar un ensamble, rehacer croquis o mates, renombrar, correr macros en lote) se cierran todas las dudas: alcance · archivos involucrados · qué se conserva intacto · criterio de aceptación · forma de verificación.
4.2. Preguntas todas juntas al inicio, agrupadas y numeradas (herramienta de preguntas si existe; si no, lista numerada).
4.3. Se arranca recién con las dudas cerradas o con lo pendiente cargado en `DECISIONES.md`.

---

## 5. Seguridad de archivos

5.1. **Antes de modificar**: copia de respaldo (Pack and Go o copia de carpeta con fecha). Sin respaldo, no se corre nada que escriba.
5.2. Macros que modifican: **no guardan automáticamente** salvo que la tarea lo pida explícitamente; siempre dejan log (`log_<macro>.txt`) con `[OK] / [REVISAR] / [ERROR]`.
5.3. Lotes: primero prueba con N = 1–3 archivos (`SOLO_PRUEBA_N`), revisión de Federico, después el lote completo.
5.4. Nunca borrar archivos: lo que sobra va a `_a_borrar/` dentro de la misma carpeta y se informa.
5.5. Renombrar o mover archivos solo con SolidWorks / Pack and Go / la API (para no romper referencias), nunca desde el explorador.
5.6. Al congelar una versión (V1…Vn): Pack and Go con la librería `Comerciales/` incluida y referencias externas bloqueadas.

---

## 6. Reglas de diseño jerárquico (top-down)

6.1. Estructura: **producto → conjunto (bulto de obra) → subconjunto / módulo soldado → pieza**. Codificación según `organizacion-cad-10.03-10.04.md` (familias `.01 Perfiles`, `.02 Gussets/Chapas`, `.03 Bridas/Sillas`, `.04–.07` libres, `.08 Módulos`).
6.2. Cada conjunto tiene un **esqueleto** (`<código> - Esqueleto.SLDPRT`, solo planos, ejes, puntos y croquis de layout) insertado **primero y fijo** en el origen del ensamble.
6.3. Los parámetros que gobiernan el diseño (luces, trochas, alturas, posiciones de nudos) viven **solo** en el esqueleto (cotas con nombre o ecuaciones/variables globales). Ningún valor maestro se repite en otra pieza.
6.4. Referencias externas (en contexto): **solo hacia el esqueleto**. Prohibidas las referencias pieza ↔ pieza, salvo excepción registrada en `DECISIONES.md`.
6.5. Comprados (DRS, A75, motorreductores, bulonería, bronce): en `Comerciales/`, con nombre = designación del fabricante, sin código 10.0X, Estado = Comprado. Modelos de terceros (redler, cinta): en `Terceros/`, solo de referencia.
6.6. Configuraciones solo para variantes reales de la misma pieza (p. ej. E/H, M/L, carga del contrapeso). Lo que se repite igual se resuelve con cantidad en el BOM, no con configuración.

---

## 7. Optimización del árbol de operaciones

7.1. Orden del árbol: planos/esqueleto → cuerpo base → operaciones de forma → cortes y agujeros → patrones/simetrías → redondeos y chaflanes **al final**.
7.2. Una operación = una intención de diseño. Se eliminan operaciones redundantes, vacías, suprimidas sin motivo o que se cancelan entre sí.
7.3. Patrones y simetrías en lugar de operaciones repetidas.
7.4. Agujeros con Asistente para taladro cuando correspondan a bulonería estándar.
7.5. Nombres de operaciones descriptivos (`Corte ranura larguero`, no `Cut-Extrude27`). Carpetas en el árbol por grupo funcional.
7.6. Sin errores ni advertencias de reconstrucción (macros 02 y 15). Sin cuerpos/carpetas huérfanos (macros 03, 05).
7.7. Antes y después de optimizar: medir tiempo de reconstrucción (Evaluación de rendimiento / Estadísticas de operaciones) y dejarlo en el log.

---

## 8. Croquis

8.1. Todo croquis **totalmente definido**. Si queda subdefinido, se justifica en `DECISIONES.md`.
8.2. Referencias del croquis: origen, planos propios o del esqueleto. **Prohibido** referenciar aristas generadas por redondeos, chaflanes o cortes (se pierden al cambiar el modelo).
8.3. Sin relaciones "Fijar" salvo justificación. Sin cotas impulsadas sobrantes ni relaciones redundantes.
8.4. Cotas medidas desde bordes de chapa o caras de piezas vecinas, nunca en coordenadas globales.
8.5. Croquis simples: un perfil por operación; geometría de construcción marcada como tal.

---

## 9. Relaciones de posición (mates)

9.1. El esqueleto es el primer componente y el único fijo. El resto queda totalmente posicionado por mates (sin componentes flotantes ni "fijos" adicionales sin justificar).
9.2. Mates contra **planos y orígenes** de los componentes o contra el esqueleto. Prohibido matear contra caras o aristas que puedan cambiar.
9.3. Sin mates redundantes, en conflicto ni con error. Sin mates en contexto entre piezas.
9.4. Mates agrupados en carpetas por subconjunto y con nombres descriptivos.
9.5. Subensambles rígidos por defecto; flexibles solo si hay mecanismo real (p. ej. posición del carro), registrado en `DECISIONES.md`.
9.6. Usar referencias de mate (Mate References) en comerciales repetidos (bulonería, ruedas) para inserción automática.

---

## 10. Propiedades y BOM

10.1. Propiedades obligatorias: Código (vinculado al grabado), Descripción, Material (vinculado al material de SW), Espesor, Proceso (Láser proveedor / CNC tubos / Taller / Comprado), Proveedor, Estado (Provisorio / Liberado / Fabricado / Comprado), Revisión, Cantidad por equipo, Peso (vinculado a SW-Mass).
10.2. Cut list de soldaduras con las propiedades completas (macro 17) antes de exportar piezas (macro 01).
10.3. El BOM lee las propiedades; nunca texto escrito a mano en la tabla.

---

## 11. Macros y código

11.1. Macros y scripts se entregan **siempre completos**, nunca el fragmento modificado.
11.2. Cada macro nueva se agrega a `banco-macros-solidworks.md` con: número, nombre, qué hace, configuración, si guarda o no, log que genera.
11.3. Antes de usar una llamada de la API de SolidWorks que no se haya usado antes en el banco, verificar su firma en la documentación (Context7 o la ayuda de la API). No se adivinan métodos ni argumentos.

---

## 12. Verificación antes de dar por terminado

No se da por cerrada ninguna tarea sin completar:
- [ ] Respaldo previo hecho y ubicado
- [ ] Reconstrucción forzada (Ctrl+Q) sin errores ni advertencias en todas las configuraciones
- [ ] Croquis totalmente definidos; sin referencias a aristas inestables
- [ ] Mates sin errores, sin redundancias, sin componentes flotantes
- [ ] Referencias externas solo hacia el esqueleto, ninguna rota
- [ ] Propiedades completas y vinculadas; material de SW = material de propiedad
- [ ] Masa del conjunto antes/después comparada (no debe cambiar si la tarea era solo de organización)
- [ ] Interferencias revisadas en el ensamble de montaje cuando se tocó geometría
- [ ] Logs revisados; todo `[REVISAR]` informado
- [ ] `ESTADO.md` y `DECISIONES.md` actualizados
- [ ] Revisión independiente (subagente que no participó) en cambios de estructura grandes

Lo que no pudo verificarse se declara; nunca se presenta como verificado.

---

## 13. Planos

13.1. Con el rótulo y formato de la empresa: [PENDIENTE – completar].
13.2. Normas de dibujo, tolerancias generales y simbología de soldadura según la tabla del proyecto (p. ej. ISO 128, ISO 129-1, ISO 2768, ISO 2553 / AWS A2.4).
