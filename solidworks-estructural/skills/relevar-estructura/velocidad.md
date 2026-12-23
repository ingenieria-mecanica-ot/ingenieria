# Trabajar rápido con SolidWorks por la API

Medido el 23/12/2026 en una PC con i5-12450HX, 24 GB y SolidWorks 2025 SP1.2, ventana oculta, con piezas chicas y archivos en disco local. Mediana de 3 repeticiones, salvo donde se aclara. Las reglas de modelado son las de `reglas.md`; esta guía solo trata velocidad. El método está aplicado en `crear_perfil.py`.

## Cómo trabajar

1. **Una sola sesión por tarea.** Se arranca SolidWorks una vez y se cierra al final. Todo el trabajo va en un mismo proceso de Python.
2. **Sin variable de largo (ARB-6).** La medida de RISA es una cota del croquis maestro y es lo único que cambia por configuración. Se carga sin activarlas: `SetSystemValue3(medida, 3, [config])`. El largo real sale por relaciones del croquis.
3. **Crear las configuraciones sin activarlas:** `AddConfiguration2(..., Options=128, ..., Rebuild=False)`.
4. **Reconstruir una sola vez, al final:** `ForceRebuildAll`. No activar y reconstruir una por una.
5. **Árbol apagado mientras se modela:** `FeatureManager.EnableFeatureTree = False`, siempre con `finally` que lo vuelve a prender.
6. **`AddToDB = True` en croquis con muchas entidades.** No crea relaciones automáticas: hay que agregarlas y controlar que el croquis quede totalmente definido.
7. **Ensambles: `AddComponents3` en una llamada**, y después `ReferencedConfiguration` en cada componente.
8. **Pedir de nuevo `GetEquationMgr()`** después de cambiar de configuración, antes de tocar una variable.
9. **Controlar reabriendo**, una vez por archivo.

## Mediciones

### Sesión
| Caso | Tiempo |
|---|---|
| Arrancar SolidWorks | 3,09 s |
| Cerrarlo | 1,98 s |
| Abrir y cerrar SolidWorks en cada paso (con abrir la pieza) | 6,60 s |
| Primera pieza que se abre en la sesión / las siguientes | 1,51 s / 0,33 s |
| Paso en un proceso de Python nuevo, SolidWorks ya abierto (una medición) | 1,68 s |
| Una llamada en la sesión persistente | 0,07 ms |

### 20 configuraciones, con el método en uso
Cota de RISA por configuración y largo por croquis. Los 20 largos fueron correctos al reabrir, en las 3 repeticiones.

| Paso | Tiempo |
|---|---|
| Poner las 20 medidas | 0,01 s |
| Reconstruir todas (`ForceRebuildAll`) | 1,78 s |
| Guardar | 0,19 s |
| **Total** | **1,98 s** |

Modelar la pieza desde cero, con croquis, propiedades y 20 configuraciones: 8,35 s (una medición, sin el control final).

### Cada punta con su perfil y su ángulo
Medido en otra PC (DESKTOP-4L9MS8T, SolidWorks 2025 SP1.2), una medición por caso, con archivos en disco local.

| Caso | Crear las configuraciones y elegir perfiles | Modelar todo |
|---|---|---|
| 6 barras, 5 pares de perfiles | 4,06 s | 10,92 s |
| 10 barras, 8 pares de perfiles | 6,27 s | 13,43 s |
| 20 barras, 6 pares de perfiles | 5,33 s | 13,38 s |

Se edita el croquis una vez por par de perfiles y las demás configuraciones se crean copiando esa. Por eso el tiempo depende más de los pares distintos que de las barras.

### Métodos comparados antes
Hechos con una pieza sin perfiles que pasan. Total = crear 20 configuraciones, poner el largo, reconstruir y guardar.

| Método | Poner el largo | Total |
|---|---|---|
| Ecuación por configuración, activando y reconstruyendo | 15,48 s | 20,11 s |
| Ecuación por configuración, sin reconstruir en cada una | 8,47 s | 12,85 s |
| Una variable de largo con `SetConfigurationParams` | 0,16 s | 2,75 s |
| **Cota con `SetSystemValue3`** | **0,02 s** | **2,56 s** |

Los tres primeros no se usan: ponen el largo en una ecuación o en una variable, y ARB-6 no lo permite.

Con una variable de largo y más configuraciones (una medición cada una): 50 en 5,84 s y 100 en 11,32 s.

### Opciones, sobre el método de una variable de largo (2,75 s)
| Opción | Total |
|---|---|
| `CommandInProgress` | 2,58 s |
| `EnableGraphicsUpdate = False` | 2,45 s |
| `EnableFeatureTree = False` | 2,41 s |
| Las tres juntas | 2,13 s |
| Activar cada configuración al crearla | 8,92 s |
| Activar y reconstruir una por una, en vez de `ForceRebuildAll` | 8,05 s |

### Disco local contra carpeta sincronizada con OneDrive
Pieza de tres configuraciones, unos 100 kB.

| | Guardar | Reabrir |
|---|---|---|
| Disco local | 0,103 s | 0,340 s |
| OneDrive | 0,105 s | 0,373 s |

### Croquis de 200 líneas
| Normal | `DisplayWhenAdded = False` | `AddToDB` | Las dos |
|---|---|---|---|
| 3,73 s | 3,68 s | 0,66 s | 0,47 s |

### 50 componentes en un ensamble
| Método | Tiempo |
|---|---|
| `AddComponent5`, uno por uno | 3,56 s |
| Igual, con `CommandInProgress` / sin gráficos / sin árbol | 3,38 / 3,56 / 2,13 s |
| `AddComponents3`, todos juntos | 0,41 s |
| `AddComponents3` y después la configuración de cada uno | 2,57 s |

### C# contra Python, por llamada
| | Leer una cota | Recorrer el árbol |
|---|---|---|
| C#, enlace temprano | 0,063 ms | 0,075 ms |
| Python, enlace temprano (makepy) | 0,075 ms | 0,974 ms |
| Python, enlace tardío | 0,151 ms | no medido |

En Python, cada objeto nuevo cuesta cerca de 1 ms por la conversión de interfaz. Para modelar da igual, porque el tiempo es de SolidWorks. Conviene C# para recorrer decenas de miles de operaciones o caras.

## Trampas encontradas

- Un administrador de ecuaciones pedido antes de recorrer las configuraciones queda viejo. Cambiar una variable con él y reconstruir hace fallar SolidWorks («Internal application error»): falló siempre. Pedido de nuevo, anduvo siempre.
- `OpenDoc6` necesita la ruta completa: con una relativa, SolidWorks se cerró.
- `Add3` devuelve -1 si la pieza tiene una sola configuración, o si la lista de configuraciones no incluye la activa.
- `EvaluateAll` devuelve -1 aunque funcione: se controla releyendo los valores.
- Ocultar la caja envolvente con `BlankSketch` en todas las configuraciones la congela. Se oculta con `swViewDispGlobalBBox`.
- `ISketchRelation.Suppressed` vale solo para la configuración activa y queda guardado. Se cambia con el croquis abierto.
- Una cota de ángulo entre dos líneas acepta también el suplemento: SolidWorks espejó una punta a 45° y la barra salió 100 mm más larga. El ángulo se acota con tres puntos (nudo, otro nudo y un punto del lado de la testa).
- Dos puntos de croquis que nacen en el mismo lugar se fusionan. Se dibujan separados y se acercan con relaciones.
- Un vértice para la extrusión se elige por su identificador (`GetID`), no por posición: una punta libre coincide con el nudo.
- Editar un croquis en una configuración pisó las cotas cargadas antes con `SetSystemValue3`: primero se edita, después se cargan.
- `GetRelations` no devuelve las relaciones en el orden de creación: se identifican por las entidades que unen.
- Al cerrar un ensamble, la pieza insertada también sale de memoria. Hay que volver a abrirla antes de `AddComponent5`, que si no devuelve nulo.
- Tabla de diseño de Excel: 22,7 s, dejó visible la ventana de SolidWorks y no creó las configuraciones. Un solo intento; el formato de la tabla pudo ser la causa.
- Si hay un SolidWorks abierto, conectarse por COM puede tomar ese. Antes de empezar se controla que no haya ninguno visible.

## Qué no se midió
- Ensambles grandes, relaciones de posición, grabado, interferencias ni ensambles en OneDrive.
- Ventana visible contra oculta.
- Código dentro de SolidWorks (complemento o macro).
