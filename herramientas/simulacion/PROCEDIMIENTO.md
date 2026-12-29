# Procedimiento de simulación (FEA y CFD) con IA

Vale para todo proyecto del departamento. Dice quién hace qué, en qué orden y qué control hay que pasar para seguir. No fija normas técnicas ni criterios de diseño: eso lo hace el `CLAUDE.md` de cada subproyecto.

FEA: elementos finitos (tensiones, deformaciones). CFD: dinámica de fluidos (viento, ventilación, conducción de fluidos). GUI: interfaz gráfica.

## Quién hace qué

| Rol | Hace | No hace |
|---|---|---|
| **Responsable** (persona) | Pide la simulación, aprueba la ficha del caso, define las incógnitas, revisa el modelo en la GUI o en ParaView, acepta o rechaza el resultado | — |
| **IA** (Claude) | Arma la ficha, escribe la malla y el caso por código, corre, controla, informa y archiva | No elige datos que faltan, no afloja una tolerancia para que un control pase, no da por bueno un resultado sin los controles |
| **Revisor** (agente o persona que no participó) | Revisa ficha, caso y controles antes de emitir | — |

## Reglas

1. **Primero el analítico.** Se simula después de la verificación por norma, solo si hace falta y con acuerdo del responsable (normas §6.3 y §6.8). La simulación no reemplaza a la norma.
2. **Las cargas vienen del modelo estructural del proyecto** o de la norma, tal cual. No se arman modelos propios para completarlas (normas §6.8).
3. **El caso es texto en el repo.** El modelo oficial son los archivos de texto (`params.json`, scripts, `.comm`, diccionarios de OpenFOAM, `setup.xml`). Un cambio hecho en una GUI vale recién cuando se exporta a esos archivos y el caso se vuelve a correr desde ellos.
4. **Un dato, un lugar.** Dimensiones, materiales y cargas van en `params.json`, con unidad en el nombre (`length_m`, `E_Pa`). El resto los lee de ahí.
5. **Versiones fijadas.** Un resultado de memoria sale de las versiones de `entorno/versiones.env`. El informe las nombra.
6. **Todo caso lleva su control** (`check.py`): compara con una solución conocida o con el equilibrio, y termina con error si no cumple. El límite se escribe antes de correr.
7. **Idioma.** Archivos, variables y grupos de malla en inglés. Comentarios, informes y memorias en español. Los comandos de Code_Aster son en francés y no se traducen ni se envuelven: ver [glosario](guias/code-aster.md#glosario).
8. **Unidades SI** (m, N, Pa, kg, s) dentro del caso.
9. **Las corridas van en el disco de Linux** (`~/sim/corridas`), nunca en `/mnt/c`, OneDrive ni Drive.
10. **Al repo no entran** mallas, resultados pesados, imágenes de contenedor ni instaladores. Entra lo que permite repetir la corrida y su resumen.

## Pasos

Cada paso termina en una puerta. Si no se pasa, no se sigue: se corrige o se le informa al responsable.

### 1. Ficha del caso
La IA copia `plantilla-caso/` a `proyectos/<proyecto>/<subproyecto>/simulaciones/<caso>/` y completa `CASO.md`: pregunta que se quiere contestar, geometría y su origen, materiales, cargas, vínculos, qué se simplifica, qué se va a leer y con qué límite se acepta. Lo que falta se pregunta todo junto.
**Puerta: el responsable aprueba la ficha.** Sin datos inventados; lo provisorio va como SUPUESTO en `supuestos.csv`.

### 2. Entorno
`bash herramientas/simulacion/entorno/verificar.sh`
**Puerta: 0 fallas.**

### 3. Control del método
Antes del caso real se corre uno parecido con respuesta conocida (`controles/` o uno nuevo). Tiene que usar lo mismo que el caso: tipo de elemento, contacto, modelo de turbulencia.
**Puerta: el error queda dentro del límite escrito en la ficha.**

### 4. Malla
Con Gmsh por código. Los grupos llevan nombres de lo que son (`FIXED`, `BOLT_1`, `inlet`).
**Puerta: calidad de malla revisada** (`checkMesh` en CFD) y masa o volumen igual al del CAD. El responsable mira la malla y los vínculos en ParaView o en la GUI antes de las corridas largas.

### 5. Corrida
`new_run <caso>` copia el caso a `~/sim/corridas` y guarda el commit. Primero una malla gruesa.
**Puerta: el programa termina sin error.** Toda alarma se lee y se explica en el resumen. En CFD, además, residuos y variables de interés estabilizados.

### 6. Controles del resultado
1. Equilibrio: reacciones contra cargas en FEA; masa que entra contra la que sale en CFD.
2. Orden de magnitud contra la cuenta analítica.
3. Independencia de malla: tres mallas; el cambio entre las dos más finas queda bajo el límite de la ficha.
4. Singularidades: en esquinas entrantes, bordes de contacto y pie de soldadura el pico crece al refinar. No se lee ahí.
5. En casos críticos de CFD, segundo programa: Code_Saturne contra OpenFOAM. En FEA no se usa segundo programa (decisión del 28 dic 2026): el control es un caso de respuesta exacta y, en uniones, IDEA StatiCa.

**Puerta: todos en OK.** Un control que no se pudo hacer se declara; el caso queda abierto.

### 7. Informe y archivo
Se completa `CASO.md` (resultado, controles, versiones, commit, carpeta de la corrida) y se guardan `results.json` y las imágenes chicas. Si va a una memoria, se desarrolla según normas §7.5 y §7.6.
**Puerta: revisión independiente y aceptación del responsable.** Recién ahí el caso está cerrado (normas §15.1).

## Qué programa se usa

| Problema | Programa | GUI |
|---|---|---|
| Tensiones y deformaciones, contacto, plasticidad, fatiga | Code_Aster | SALOME_MECA |
| Fluidos | OpenFOAM | ParaView |
| Fluidos, en evaluación | Code_Saturne | GUI propia y SALOME_CFD |
| Mallas | Gmsh | Gmsh |
| Ver resultados | ParaView (`ver <archivo>`) | ParaView |

**OpenFOAM o Code_Saturne.** Hoy la referencia es OpenFOAM. Code_Saturne queda instalado para compararlo. La decisión se toma con casos reales, anotando en `CASO.md`: diferencia contra la referencia, tiempo de armado, tiempo de corrida, qué hubo que hacer a mano y si el responsable pudo revisar el caso en la GUI.

## Cuándo parar y preguntar
- Falta un dato o dos fuentes se contradicen.
- Un control falla y la única salida es aflojar un límite.
- La corrida no entra en la memoria de la PC (ver [guía de Code_Aster](guias/code-aster.md#memoria-y-tiempo)).
- El resultado contradice a la verificación por norma.
