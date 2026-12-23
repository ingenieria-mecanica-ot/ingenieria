---
name: relevar-estructura
description: Pasar una estructura de RISA-3D (.r3d) a SolidWorks con barras, cartelas, bridas, códigos y propiedades, según las reglas de modelado de la oficina. Usar cuando el responsable pide modelar, relevar o actualizar en SolidWorks una estructura que está en RISA-3D, o crear cartelas, bridas o perfiles de una estructura así.
---

# De RISA-3D a SolidWorks

Leer [reglas.md](reglas.md) completo antes de empezar. **Todas las reglas son inviolables: si una no se puede cumplir, se frena y se pregunta.** Rigen además las normas de trabajo del departamento (skill `ingenieria:normas-de-trabajo`).

Este plugin modela; no calcula. Espesores, bulones y filetes salen de la memoria de cálculo o de una consulta. No hace planos.

## 1. Pedir todo junto
Primero se lee el registro del proyecto; se pregunta solo lo que falte, en una única lista numerada:
1. Modelo .r3d vigente y qué grupos se modelan.
2. Árbol de carpetas y código del proyecto. Guía: el puente (10.03) y el carro del redler (10.04).
3. Largos de barra disponibles: 6 m, 12 m u otros.
4. Espesores de placas, bulones y tamaño de filetes.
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
1. Carpeta de versión nueva. Si ya había un modelo, la versión anterior queda intacta.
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

**Estado (versión 0.1.0):** la lectura de RISA está probada. En SolidWorks 2025 (33.1.2) se probó una sola pieza: un tubo 50×50×3,2 con tres configuraciones. Su script todavía no está en esta carpeta. Falta probar cartelas, bridas, ensambles y el croquis maestro de un ensamble.

Lo que dejó esa prueba:
- Largo por configuración: una variable por barra. Activar cada configuración y usar `Add3` con la opción «esta configuración». `SetEquationAndConfigurationOption` y `Add3` con lista de configuraciones devolvieron -1.
- Caja envolvente: ocultarla con la opción de documento `swViewDispGlobalBBox`. Con `BlankSketch` su largo queda congelado en el de la primera configuración.
- SolidWorks se cayó dos veces al usar ecuaciones por configuración; la causa no se conoce. Ponerlas al final del modelado y reconstruir en cada cambio. Antes de un lote grande, probar una pieza con muchas configuraciones.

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
