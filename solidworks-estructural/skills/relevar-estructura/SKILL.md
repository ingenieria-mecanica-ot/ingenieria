---
name: relevar-estructura
description: Pasar una estructura de RISA-3D (.r3d) a SolidWorks con barras, cartelas, bridas, códigos y propiedades, según las reglas de modelado de la oficina. Usar cuando el responsable pide modelar, relevar o actualizar en SolidWorks una estructura que está en RISA-3D, o crear cartelas, bridas o perfiles de una estructura así.
---

# De RISA-3D a SolidWorks

Leer [reglas.md](reglas.md) completo antes de empezar. **Todas las reglas son inviolables: si una no se puede cumplir, se frena y se pregunta.** Las marcadas PROPUESTA todavía no están aprobadas: no se aplican sin preguntar. Rigen además las normas de trabajo del departamento (skill `ingenieria:normas-de-trabajo`).

Este plugin modela; no calcula. Espesores, bulones y filetes salen de la memoria de cálculo o de una consulta. No hace planos.

## 1. Pedir todo junto
Primero se lee el registro del proyecto; se pregunta solo lo que falte, en una única lista numerada:
1. Modelo .r3d vigente y qué grupos se modelan.
2. Código del proyecto y sus componentes. Con eso se propone el árbol de carpetas según las reglas JER y se aprueba antes de modelar. Ejemplo: el carro del redler (10.04), `proyectos/nomade/scrapper/carro/ARBOL-CAD.md` del repo de la oficina.
3. Largos de barra disponibles: 6 m, 12 m u otros.
4. Espesores de placas, bulones, tamaño de filetes y cómo se fabrica cada pieza (corte láser, plegado u otra).
5. Tablas de medidas de los perfiles que no son tubos cuadrados (HEB, UPN, etc.).
6. Piezas compradas o de terceros (testeras, ruedas) y sus modelos.
7. Idioma y versión de SolidWorks en esa PC.

## 2. Leer RISA
```
python leer_r3d.py "modelo.r3d" --excluir 3_ --barra 12000 --csv piezas.csv
```
El script está junto a este archivo. Une los tramos alineados, corta donde pasa un perfil más grande y, si se cruzan iguales, deja entera la más larga.

Antes de seguir, mostrar el resumen y confirmar con el responsable:
- Las medidas generales, contra una cota conocida: el archivo no aclara la unidad de los nudos.
- Los conjuntos que entran y las barras que quedan fuera.
- Cada línea `EMPALME`: en qué unión se parte la barra.
- Cada línea `CHOQUE SIN NUDO`: dos barras se tocan y RISA no tiene un nudo ahí.

Los largos del CSV son entre ejes. Nunca se usan como largo de corte.

## 3. Modelar en SolidWorks
Se trabaja por la API, en la PC del responsable, en este orden:
1. Carpetas según las reglas JER: jerarquía por componentes, números corridos y versión nueva en `V_Actual`. La versión anterior queda intacta con su número.
2. Variables generales.
3. Croquis maestro de cada módulo, con los nudos de RISA.
4. Un archivo por tipo de perfil: sección, una sola extrusión hasta un vértice y una configuración por barra.
5. Cartelas y bridas.
6. Piezas soldadas, subensambles soldados y ensamble maestro.
7. Grabado, propiedades y peso.
8. Planos y croquis ocultos en todas las configuraciones.

Cómo escribir los scripts:
- Cada método de la API se busca antes en su documentación (Context7, `/websites/help_solidworks_english_api`). No se adivinan argumentos.
- **Primero 1 a 3 piezas** y visto bueno del responsable; después el lote.
- No borran nada. Dejan un registro con `[OK]`, `[REVISAR]` o `[ERROR]` por pieza.
- Se entregan completos y se suman al banco (`macros/banco-macros-solidworks.md`).

**Estado (versión 0.1.0):** la lectura de RISA está probada. En SolidWorks 2025 (33.1.2) se probaron tubos cuadrados sueltos con `crear_perfil.py`: 50×50×3,2 y 80×80×6,35. En un mismo archivo, cada punta de cada barra puede llegar a un perfil distinto, con un ángulo distinto, o quedar libre. Se prueba con `prueba_crear_perfil.py`, que calcula los largos aparte y cambia el tamaño de un perfil. Falta probar cartelas, bridas, ensambles y el croquis maestro de un ensamble.

### Trabajar rápido
Tablas de tiempos y trampas: [velocidad.md](velocidad.md). Script de tubos cuadrados con este método: [crear_perfil.py](crear_perfil.py).

Es solo forma de trabajo: no cambia ninguna regla de `reglas.md`. Tiempos medidos el 23 dic 2026 en SolidWorks 2025, mediana de 3 repeticiones.

1. **Una sola sesión de SolidWorks por tarea**, propia y oculta. Abrir y cerrar cuesta 6,6 s; una llamada con la sesión abierta, menos de 1 ms. Si el responsable tiene SolidWorks abierto, no se toca y se avisa.
2. **Resolver con números antes de abrir SolidWorks:** cortes, cartelas y códigos salen del CSV y un script los modela todos juntos. Nunca una llamada por pieza.
3. **Sin variables de largo (ARB-6).** El largo sale del croquis maestro: medida entre nudos de RISA, menos los perfiles que pasan y las luces. La medida de RISA y el ángulo de cada punta cambian por configuración como cotas del croquis, cargadas sin activar cada una. El perfil que llega a cada punta se elige con relaciones del croquis: hay una por tamaño y en cada configuración vive una sola. Así hay una variable por tamaño de perfil y ninguna por barra. Tampoco una ecuación por configuración: ahí SolidWorks se cayó dos veces.
4. **Una sola reconstrucción al final**, con `IModelDocExtension.ForceRebuildAll`. Con el método del punto 3, poner las 20 medidas, reconstruir y guardar tarda 1,98 s, y los 20 largos quedan bien al reabrir.
5. Durante el modelado, `EnableFeatureTree` y `EnableGraphicsUpdate` en falso, `CommandInProgress` en verdadero y, en croquis con muchas líneas, `AddToDB`. Se restauran siempre en un `finally`. `AddToDB` no crea relaciones automáticas: hay que agregarlas y controlar que el croquis quede totalmente definido.
6. **Ensambles:** insertar todo junto con `AddComponents3` (50 piezas iguales, 0,41 s), usar patrones y terminar cada módulo antes de pasar al general. Nunca queda un componente con «Fix»: se libera y se ubica con relaciones de posición (ARB-16).
7. **Controles caros una sola vez, al final:** cerrar, reabrir y releer todas las configuraciones. Un valor correcto antes de guardar no prueba que haya quedado guardado.

Trampas: después de cambiar de configuración se pide de nuevo `GetEquationMgr()`; con el anterior, cambiar una variable y reconstruir hace fallar SolidWorks. `EvaluateAll` devuelve -1 aunque ande. `Add3` con `swSpecifyConfiguration` exige incluir la configuración activa. La caja envolvente se oculta con `swViewDispGlobalBBox`; con `BlankSketch` su largo queda congelado.

Sin medir: ensambles grandes, relaciones de posición, grabado, interferencias y ensambles en OneDrive.

## 4. Controlar antes de entregar
- [ ] Cada eje pasa por su nudo de RISA.
- [ ] Cantidad de barras por perfil igual a la del CSV, salvo los empalmes acordados.
- [ ] Masa por metro de cada perfil, con sus radios reales. La masa total no se compara: RISA usa tubos de esquinas vivas.
- [ ] Reconstrucción sin errores y croquis totalmente definidos.
- [ ] Interferencias: ninguna, salvo las aceptadas.
- [ ] Distancias de bulones, radios de esquina y luz de 1 mm.
- [ ] Propiedades completas y peso en kg.
- [ ] Registro sin `[REVISAR]` ni `[ERROR]` pendientes.

Lo que no se pudo controlar se informa como abierto.
