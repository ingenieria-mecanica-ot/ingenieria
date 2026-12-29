# NÓMADE · SUBPROYECTO SCRAPPER

Responsable: Federico Allegri. Contexto de la planta: `../CLAUDE.md`. En el CAD es el proyecto 10 (10.03 Scrapper, 10.04 Carro Redler).

## Objeto
Planta de acopio de arena para fracking (Notion: "Proyecto NOMADE - Nexa"). Tiene cinco sistemas: puente de redler, carro de redler, redler, arcos reticulados con cintas y trippers, y norias. Va bajo una carpa inflable de 40 × 30 m. Objetivo de planta: 2500 t y 450 t/h de recuperación.

## Alcance
- Puente recuperador: reticulado de 20,5 m de luz y 1,85 m de alto, en dos mitades con unión central desmontable. Testeras comerciales de 80 t sobre riel A75. La base de la vía sigue en definición: durmiente corto de hormigón recomendado; la memoria de la vía Rev. 5 descarta la integración con la colectora (decisión de Fede pendiente). Riel del carro: HEB con macizo 2¼″ sujeto.
- Carro del redler: testera propia, diseñada completa por el departamento (D-CR24, D-CR25), contrapeso de hormigón en canasto soldado, garra antivuelco y uniones con el redler (J1/J2). El puente no lleva garra (D-TR68).
- Uniones: bridas a la testera, unión central, nudos soldados, unión cinta–puente y uniones carro–redler. Fatiga del puente: AISC 360-22 Apéndice 3 rige, ISO 5049-1 §7 de control (D-122).
- Fuera del alcance: la cinta móvil y el redler (los diseñan y calculan terceros) y el control de los accionamientos.

## Normas del proyecto (además de las normas comunes)
| Norma | Uso |
|---|---|
| ISO 5049-1:1994 | Rige: cargas y combinaciones. Control lado a lado: resistencias (D-97) y fatiga del puente (D-122). Vale también para la unión cinta–puente (D-UC6) |
| AISC 360-22 | Rige la resistencia de barras y uniones del puente y del carro (D-97, D-CR18) y la fatiga del puente, apéndice 3 (D-122) |
| CIRSOC 301-2018 y 304 | Solo control, donde la memoria ya las incluya. No deciden ninguna verificación (D-97, D-103) |
| CMAA 70-2015 | Testera del carro: rueda, eje, rodamientos y cabezal. Cajón y uniones, por AISC 360-22; FEM 2.131 de control (D-CR24) |
| IRAM-IAS U 500-503:2012 | Aceros: F-24 en perfiles laminados y chapas, F-36 en la pieza roscada (tubos: U 500-2592 TE-20, D-119) |
| IRAM-IAS U 500-42:2000 | Chapas F-24 (Fy 235 hasta 16 mm, Fu 360) y F-36 roscadas (Fy 355, Fu 490), tabla 1 (D-94) |
| IRAM-IAS U 500-2592:2005 | Tubos **con costura** (conformados desde chapa laminada en caliente): **TE-20**, tabla 1: sección cuadrada y rectangular Fy 220, Fu 310 MPa mín.; sección circular Fy 200 (D-119). Espesor de diseño 0,93·t por AISC 360-22 B4.2 (tubo soldado por resistencia eléctrica) |
| FEM 2.131/2.132 | Rueda–riel y mecanismos de traslación (con Shigley solo como control) |
| Kulak (2.ª ed.) | Manual de uniones abulonadas. CIDECT 3 y 8: fuera como criterio desde el 8 dic (D-29); nudos de tubos por CIRSOC 301 / AISC 360-22 |
| Tamboli, *Handbook of Structural Steel Connection Design and Details*, 3.ª ed. (2017) | Manual: reparto de fuerzas, esquemas y cuerpos libres de uniones (D-120). Fuente secundaria, sobre AISC 360-16; la resistencia va por AISC 360-22 |

## Criterios de diseño propios
- **Memorias (D-89, D-95, D-96): toda memoria sigue `herramientas/calcbook/metodologia/ESTANDAR-MEMORIA.md` (formato C).** Redacción impersonal, sin nombres ni "responsable" (vocabulario: Decisión interna, Supuesto, Interpretación, Proveedor, Fabricante, Tercero); fórmulas solo en bloque; tabla de nomenclatura con unidad y origen; ningún número sin origen; párrafos cortos; entendible por alguien ajeno; definitiva, sin historia de iteraciones (eso va a `ITERACIONES.md` del subproyecto o de la memoria y a `herramientas/calcbook/metodologia/LECCIONES.md`); una sola línea por revisión emitida y las memorias nunca emitidas salen como Rev. 0 (D-TR15, D-TR16). Plantilla: `plantillas/plantilla_memoria.tex` Rev. 2, ya en formato C.
- **Dónde se dejan los PDF de las memorias (Fede, 22 dic, D-TR66, regla permanente de todos los hilos):** `G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.03-Scrapper\V_Actual\Archivos Exportados\PDF\Memorias de Cálculo`, en su subcarpeta (Accesorios, Estructura, Motores, Nudos, Ruedas). **Esa carpeta es solo para el puente. Las memorias del carro van en `G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.04-Carro Redler\V_Actual\Archivos Exportados\PDF\Memorias de Cálculo`, con la misma estructura de subcarpetas (Fede, 29 dic, D-CR48).** Cada corrección se copia ahí sobre el mismo archivo, con el mismo nombre y sin número de revisión en el nombre. Solo memorias vigentes: las de alternativas descartadas quedan en el repo. Antes de sobrescribir se controla que nadie haya cambiado el archivo. La fuente (`calc.py`, `.tex`) sigue en el repo.
- **Qué norma decide (D-97, D-98, D-103, D-122, D-CR18, D-UC6).** Cargas: ISO 5049-1. Resistencia: AISC 360-22 LRFD, en el puente, en el carro y en todo lo que se diseñe. Fatiga: AISC 360-22, apéndice 3. La ISO 5049-1 va de control, lado a lado; si el control pasa de 1, la memoria lleva una propuesta de mejora (D-151). Sin excepciones: también en la unión cinta–puente (D-UC6). Electrodo E70 (FEXX 480) en todo el taller (D-94).
- **Orden del diseño y margen (normas §6.9, D-150, D-152):** RISA-3D, cálculo analítico que dimensiona, SolidWorks, control con IDEA StatiCa y FEA, comparación. Lo nuevo se dimensiona hasta uso 0.80; lo que ya existe verifica hasta 1.00.
- **Cómo se verifica:** cálculo con la skill `verificacion-analitica`; IDEA StatiCa, en todas las uniones, con el plugin `idea-statica-uniones`; FEA con el plugin `fea-uniones`, solo en lo que fija D-152.
- **Cierre (D-81, Fede 10 dic, rige en todo):** nada se da por cerrado sin procedimiento, cálculo, supuestos y resultados 100 % verificados y escritos. Un dato que no se puede obtener lo define solo Fede como supuesto aceptable.
- **Factores, desglosados en cada verificación.** Cada uno se aplica una sola vez (detalle y ejemplo: `reglas.md` de la skill `verificacion-analitica`, «Factores»):
  1. Carga: RISA ya trae el ν de la ISO (1.50 / 1.33 / 1.20 en los casos I / II / III). No hay factores LRFD de carga (1.2D/1.6L) ni cargas nocionales. Se muestra el valor ×ν y el valor sin ν.
  2. Análisis: RISA corre con el Método de Análisis Directo de la AISC (rigidez 0.8·EA y 0.8·τb·EI). No es un margen de seguridad; se declara (S-U08).
  3. Espesor de los tubos, 0.93·t: RISA, desde V26 (puente) y V16 (carro), ya lo trae en las barras y no se corrige otra vez (D-154). En las uniones lo pone el cálculo en la pared del tubo. No va en chapas, HEB, UPN ni bulones.
  4. Resistencia (decide AISC 360-22): esfuerzo ×ν contra φ·Rn. IDEA StatiCa ya aplica φ.
  5. Control ISO 5049-1: esfuerzo ×ν contra la resistencia sin dividir (Rp0,2, o tabla ISO × ν). Nunca ×ν contra σa = Rp0,2/ν, porque contaría ν dos veces.
  6. A fatiga no va ν ni φ: el rango sale del caso I dividido por 1.50.
  7. Cada verificación termina con el uso U y el factor de seguridad global, FS = ν/(φ·U) = resistencia nominal / esfuerzo sin ν.
  8. Barras (D-68): se informa el code check de RISA con sus factores declarados. Cada verificación usa una sola combinación: nunca máximos de combinaciones distintas (Fede, 10 dic).
- **Combinaciones (D-TR10):** cada componente se verifica con las combinaciones que pide su norma. Si la norma toma las cargas sin el ν de la ISO (p. ej. FEM 2.131 §4-2.4.1, Pmean de los casos I y II), se usan las de RISA divididas por ν, declarándolo.
- **Mecanismos de traslación (D-TR11, D-TR12; todo motor del proyecto):** fuerza en la llanta = ΣZ de RISA / ν; el caso III (bloqueo) no es demanda del motor; el límite es el par nominal. Adherencia rueda por rueda (cada rueda motriz transmite su parte). El rozamiento rueda–riel lo fija la norma, no el fabricante: rige ISO 5049-1 §3.3.4 (μ 0,25) y FEM 2-2.3.4 (μ 0,20) va de control; FEM 3-7 (μ 0,14) no aplica.
- **Operación del redler (dato de Fede, 14 dic):** mientras excava, el carro del redler está totalmente quieto (no se traslada). La fuerza de excavación no suma a la potencia de traslación del carro ni a la adherencia de sus ruedas motrices: la toman los frenos de los dos motorreductores del carro (D-TR60). El puente no tiene freno mecánico: retiene con variador y encoder (D-TR21).
- Roscas: nunca se acepta el barrido; factor de seguridad grande. Se calcula con área nominal. Toda pieza roscada es F-36.
- Rueda–riel: ISO 5049-1 para cargas + FEM 2.131/2.132; Shigley solo como control.
- Soldaduras: calidad K3 en todo; solo inspección visual.
- Regla de taller: todo lo que está en contacto o a ≤ 2 mm se suelda, salvo las placas abulonadas.
- Esquemas 2D (normas §8.4, D-74): tipo plano en LaTeX con `shigley-tikz.sty` (vista y corte acotados, cotas desde bordes de pieza, estilo Shigley). Soldaduras dibujadas en su rincón real y **siempre acotadas con símbolo ISO 2553** (sistema A: cateto z, lado de la flecha / lado opuesto, todo alrededor). Rótulos con el texto del lado opuesto a la flecha: ninguna línea cruza un texto. Antes de diseñar una unión soldada, ubicar las chapas según cómo se suelda: todo filete en un rincón real y accesible.

## Fuentes de datos
- **Corridas RISA vigentes (D-CR46): V28 Pistón para el puente y la traslación, V20 Articulada para el carro solo.** Rutas en `ESTADO.md` §0; resultados en `memorias/_cargas-v28/RESULTADOS.md`. Las memorias del puente (V23) y del carro (V15) se reemiten una sola vez con estas corridas (D-151). Toda corrida anterior es antecedente: no se usa en cálculos nuevos.
- Las corridas anteriores a V26 y V16 usaban el espesor nominal de los tubos. Solo en las memorias que siguen con ellas vale el recálculo con 0.93·t (`memorias/puente/barras/calc.py`).
- Lo de RISA y de IDEA StatiCa sale de la carpeta de Drive `10.03-Scrapper\RISA` (D-47); contrapeso de 35 kN (D-67). `datos-risa/V19*` queda en el repo como antecedente.
- Método: analítico por norma con los esfuerzos de RISA tal cual, sin modelos propios (D-46). Clase de fatiga: se determina por el funcionamiento del equipo, no se supone (D-49). Estructura del reporte: ver su `README.md` (supuesto S-033).
- Si falta una corrida, se pide permiso a Fede y se corre en la PC. En las carpetas de RISA queda a mano solo la última versión, sin mezclar el carro con el puente (Fede, 28 dic).
- CAD: SolidWorks, copia vigente en `V_Actual` de G: (D-RG6). El STEP de `cad/` es del 7 dic (D-37): antecedente. Arranque de un hilo: `HILOS.md`.

## Restricciones permanentes
- No se pueden hacer ensayos de materiales ni de soldaduras, salvo inspección visual: todo se justifica por norma.
- El taller no hace detalles finos. No fresa, no curva perfiles y no agujerea macizos. Solo tiene CNC de tubos; las ranuras del larguero se hacen a mano.
- No se excava en la planta.
- La testera es lo más caro del sistema y no se puede reemplazar: hay que proteger sus roscas.

## Artefactos (carpeta "Nómade (arena)" en la página Artifacts de claude.ai)
| Artefacto | Link |
|---|---|
| Puente recuperador (artefacto único del puente) | https://claude.ai/artifact/VYvm9CEEt2EKNXKhw4MJRD |
| Traslación (vías, rieles, ruedas, testeras, motores, topes y garras) | https://claude.ai/artifact/GR5REVVaoha6VRBC8yt4hH |
| Carro del redler | https://claude.ai/artifact/Vsn7uoVxPHkXhQ6vG77mX3 |
| Testera del carro del redler (pedido de Fede, 28 dic, D-CR25) | https://claude.ai/artifact/8QmYsuMcmu6CZpHwiYb2XV |

- Un solo artefacto por sistema (Fede, 14 dic), con una excepción pedida por Fede: la testera del carro (D-CR25). Regla: se actualiza siempre el mismo, sin mezclar información superada. El del puente se arma con `artefactos/puente/construir.py`. Historia: `artefactos/INDICE.md`.
- Desde el 9 dic los 10 artefactos accesibles están en la plantilla de estilo única (marca Laurus, tema claro/oscuro, fórmulas en LaTeX, D-51); fuentes y herramienta en `artefactos/`. «Unión superior: soluciones (23 nov)» y «Testera del carro del redler (24 nov)» se borraron por obsoletos (responsable, 9 dic).
- "Mapas de presión bajo placas de pie" es de otra persona y no está en la carpeta. Link: https://claude.ai/artifact/CDjjLDK9j68YZTaCVgMxEj

## Registro del subproyecto
- Estado: `ESTADO.md` (handoff maestro). `DECISIONES.md` (vigentes). `DESCARTES.md`. `supuestos.csv`. `handoffs/`.
- Historial sep–dic 2026: copia fiel en `memoria-inicial/` (registro de Fede, estado de uniones, resumen ejecutivo). Decisiones vigentes en `DECISIONES.md` (prefijos: D general, D-TR traslación, D-CR carro y CAD, D-UC unión cinta–puente, D-RG reglas generales; D-44 y D-45 no existen: eran de la rueda móvil, descartada; D-56 a D-59 y D-79 no se usaron).
- Memorias y notas: `memorias/INDICE.md`. El texto sigue en el proyecto clásico "Laurus Fede"; el paquete completo, en `D:\LAURUS\NEXA`.
