# Code_Aster: guía de uso

Programa de elementos finitos de EDF. Libre. Versión fijada: 17.4.22, una actualización correctiva de la rama estable 17. La 18 es la de desarrollo y no se usa en memorias. Los avisos del `.mess` salen parte en inglés y parte en francés aunque se pida `DEBUT(LANG='EN')`.

## Un caso son tres archivos
| Archivo | Qué es |
|---|---|
| `.comm` | El modelo: un script de Python con los comandos de Code_Aster |
| `.med` | La malla; Gmsh la escribe directo |
| `.export` | Qué archivo entra o sale por qué unidad, memoria y tiempo |

Orden fijo del `.comm`: malla, modelo, material, cargas y vínculos, resolver, post-proceso. Ejemplo comentado: `controles/viga/beam.comm`. Se corre con `aster beam.export`. El informe es el `.mess`: `<F>` y `<E>` son errores, `<A>` alarma, y al final `DIAGNOSTIC JOB`.

## Cómo encarar un caso nuevo
1. Buscar en la documentación el caso de validación más parecido (manual V) y partir de él.
2. Leer la ficha del comando (manual U4) antes de usarlo. No se escribe una palabra clave de memoria.
3. Hacerlo andar elástico y con malla gruesa; después contacto; al final plasticidad. Una cosa por vez.

Documentación: <https://code-aster.org/en> y <https://codeaster.gitlab.io/doc/docaster/>.

## Memoria y tiempo
Medido en modelos de uniones con sólidos, tetraedros de 10 nodos y MUMPS (versión 18, PC de 32 GB):
- unos 6 GB de RAM por millón de ecuaciones;
- de 1,8 a 4,4 millones de ecuaciones, de 16 a 165 minutos;
- un hilo por corrida anduvo mejor que cuatro; dos corridas grandes a la vez agotaron la memoria.

Con 17 GB para Linux, el límite práctico es de unos 2,5 millones de ecuaciones. Dejar siempre unos 6 GB a Windows.

## Errores que ya vimos
| Mensaje | Qué suele ser | Qué hacer |
|---|---|---|
| `FACTOR_11` | Una pieza suelta: se mueve como cuerpo rígido | Buscar qué pieza no llega al apoyo. No inventar la unión: preguntar cuál es |
| `FACTOR_57` con error grande | Sistema casi singular: pieza pegada en muy poca superficie | Medir el área pegada de cada unión |
| `FACTOR_57` apenas sobre el límite | Error de la compresión low-rank de MUMPS | `ACCELERATION='FR'` |
| `Traceback` en el `.mess` | Error de Python en el `.comm` | Leer la última línea |
| `No existe el grupo` | Nombre distinto en la malla | Revisar los grupos en Gmsh; distingue mayúsculas |

Nunca se afloja `RESI_RELA` ni se pone `NPREC=-1` para que pase: tapa un mecanismo real.

## Glosario
Los comandos no tienen versión en inglés. Estas son las palabras de uso diario.

| Francés | Español | English |
|---|---|---|
| `DEBUT` / `FIN` | inicio / fin | begin / end |
| `LIRE_MAILLAGE` | leer malla | read mesh |
| `DEFI_GROUP` | definir grupo | define group |
| `GROUP_MA` / `GROUP_NO` | grupo de elementos / de nodos | element / node group |
| `AFFE_MODELE` | asignar modelo | assign model |
| `DEFI_MATERIAU` / `AFFE_MATERIAU` | definir / asignar material | define / assign material |
| `AFFE_CHAR_MECA` | asignar carga mecánica | assign mechanical load |
| `DDL_IMPO` | desplazamiento impuesto (vínculo) | imposed DOF |
| `PESANTEUR` | gravedad | gravity |
| `PRES_REP` | presión distribuida | pressure |
| `FORCE_FACE` / `FORCE_NODALE` | fuerza por superficie / en nodos | face / nodal force |
| `LIAISON_MAIL` | pegar mallas distintas | tie / bonded |
| `DEFI_CONTACT` | definir contacto | contact |
| `MECA_STATIQUE` | estático lineal | linear static |
| `STAT_NON_LINE` | estático no lineal | nonlinear static |
| `COMPORTEMENT` / `RELATION` | ley del material | constitutive law |
| `ECRO_LINE` | endurecimiento lineal | linear hardening |
| `SOLVEUR` | resolvedor | solver |
| `CALC_CHAMP` | calcular campo | compute field |
| `DEPL` | desplazamiento | displacement |
| `SIEF` / `SIGM` | tensiones | stress |
| `SIEQ` | tensión equivalente (von Mises) | equivalent stress |
| `REAC_NODA` | reacción nodal | nodal reaction |
| `ELGA` / `ELNO` / `NOEU` | en puntos de Gauss / nodos por elemento / nodos | Gauss / element-node / node |
| `POST_RELEVE_T` | extraer resultados | extract results |
| `MOYENNE` | promedio | average |
| `IMPR_RESU` | escribir resultados | write results |
| `TOUT='OUI'` | todo: sí | all: yes |
