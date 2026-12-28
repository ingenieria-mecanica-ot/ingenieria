# NÓMADE · SUBPROYECTO SCRAPPER

Responsable: Federico Allegri. Contexto de la planta: `../CLAUDE.md`. En el CAD es el proyecto 10 (10.03 Scrapper, 10.04 Carro Redler).

## Objeto
Planta de acopio de arena para fracking (Notion: "Proyecto NOMADE - Nexa"). Tiene cinco sistemas: puente de redler, carro de redler, redler, arcos reticulados con cintas y trippers, y norias. Va bajo una carpa inflable de 40 × 30 m. Objetivo de planta: 2500 t y 450 t/h de recuperación.

## Alcance
- Puente recuperador: reticulado de 20,5 m de luz y 1,85 m de alto, en dos mitades con unión central desmontable. Testeras comerciales de 80 t sobre riel A75. La base de la vía sigue en definición: durmiente corto de hormigón recomendado; la memoria de la vía Rev. 5 descarta la integración con la colectora (decisión de Fede pendiente). Riel del carro: HEB con macizo 2¼″ sujeto.
- Carro del redler: testeras con bloques Demag DRS 200, contrapeso de hormigón en canasto soldado, garra antivuelco y uniones con el redler (J1/J2).
- Uniones: bridas a la testera, unión central, nudos soldados, unión cinta–puente y uniones carro–redler. Fatiga del puente: AISC 360-22 Apéndice 3 rige, ISO 5049-1 §7 de control (D-122).
- Fuera del alcance: la cinta móvil y el redler (los diseñan y calculan terceros) y el control de los accionamientos.

## Normas del proyecto (además de las normas comunes)
| Norma | Uso |
|---|---|
| ISO 5049-1:1994 | Rige: cargas y combinaciones. Control lado a lado: resistencias (D-97) y fatiga del puente (D-122). La unión cinta–puente conserva fatiga por ISO (D-92) |
| AISC 360-22 | Rige la resistencia de barras y uniones del puente y del carro (D-97, D-CR18) y la fatiga del puente, apéndice 3 (D-122) |
| CIRSOC 301-2018 | Control, donde la memoria lo incluya |
| CIRSOC 304 | Uniones soldadas |
| IRAM-IAS U 500-503:2012 | Aceros: F-24 en perfiles laminados y chapas, F-36 en la pieza roscada (tubos: U 500-2592 TE-20, D-119) |
| IRAM-IAS U 500-42:2000 | Chapas F-24 (Fy 235 hasta 16 mm, Fu 360) y F-36 roscadas (Fy 355, Fu 490), tabla 1 (D-94) |
| IRAM-IAS U 500-2592:2005 | Tubos **con costura** (conformados desde chapa laminada en caliente): **TE-20**, tabla 1: sección cuadrada y rectangular Fy 220, Fu 310 MPa mín.; sección circular Fy 200 (D-119). Espesor de diseño 0,93·t por AISC 360-22 B4.2 (tubo soldado por resistencia eléctrica) |
| FEM 2.131/2.132 | Rueda–riel y mecanismos de traslación (con Shigley solo como control) |
| Kulak (2.ª ed.) | Manual de uniones abulonadas. CIDECT 3 y 8: fuera como criterio desde el 8 dic (D-29); nudos de tubos por CIRSOC 301 / AISC 360-22 |
| Tamboli, *Handbook of Structural Steel Connection Design and Details*, 3.ª ed. (2017) | Manual: reparto de fuerzas, esquemas y cuerpos libres de uniones (D-120). Fuente secundaria, sobre AISC 360-16; la resistencia va por AISC 360-22 |

## Criterios de diseño propios
- **Memorias (D-89, D-95, D-96): toda memoria sigue `herramientas/calcbook/metodologia/ESTANDAR-MEMORIA.md` (formato C).** Redacción impersonal, sin nombres ni "responsable" (vocabulario: Decisión interna, Supuesto, Interpretación, Proveedor, Fabricante, Tercero); fórmulas solo en bloque; tabla de nomenclatura con unidad y origen; ningún número sin origen; párrafos cortos; entendible por alguien ajeno; definitiva, sin historia de iteraciones (eso va a `ITERACIONES.md` del subproyecto o de la memoria y a `herramientas/calcbook/metodologia/LECCIONES.md`); una sola línea por revisión emitida y las memorias nunca emitidas salen como Rev. 0 (D-TR15, D-TR16). Plantilla: `plantillas/plantilla_memoria.tex` Rev. 2, ya en formato C.
- **Dónde se dejan los PDF de las memorias (Fede, 22 dic, D-TR66, regla permanente de todos los hilos):** `G:\Unidades compartidas\Ingeniería\Proyectos\10-Frac-sand Silo\10.03-Scrapper\V_Actual\Archivos Exportados\PDF\Memorias de Cálculo`, en su subcarpeta (Accesorios, Estructura, Motores, Nudos, Ruedas). Cada corrección se copia ahí sobre el mismo archivo, con el mismo nombre y sin número de revisión en el nombre. Solo memorias vigentes: las de alternativas descartadas quedan en el repo. Antes de sobrescribir se controla que nadie haya cambiado el archivo. La fuente (`calc.py`, `.tex`) sigue en el repo.
- **Cambio de norma (13–14 dic, D-97 y D-98):** los nudos del puente y todo lo que está en diseño los rige AISC 360-22 para resistencias, con ISO 5049-1 para cargas y como control lado a lado. Memorias de nudos con el formato C (D-89). Electrodo E70 (FEXX 480) en todo el taller (D-94).
- **Cierre (D-81, Fede 10 dic, rige en todo):** nada se da por cerrado sin procedimiento, cálculo, supuestos y resultados 100 % verificados y escritos. Un dato que no se puede obtener lo define solo Fede como supuesto aceptable.
- **(Etapa anterior a D-97: hoy en el puente y en el carro rige AISC 360-22 y la ISO va de control.)** Uniones de acero: ISO 5049-1 primero (rige); después CIRSOC 301 / AISC 360 LRFD con las combinaciones del modelo (casos ISO × ν contra φ·Rn) y Shigley como control, lado a lado. Una memoria por unión. En nudos soldados se suma Shigley cap. 9.
- Excepción D-92 (Fede 14 dic): en la unión cinta–puente (memoria Rev. 6) AISC 360-22 LRFD rige la estática y la ISO 5049-1 queda de control; la fatiga sigue con ISO. Formato de memoria: D-89 (formato C).
- **Factores, desglosados en cada verificación (D-65, D-66; todo el puente y todos los hilos).** Cada norma con sus propios factores, sin mezclarlos:
  1. Carga: RISA (V19_V2) ya trae ν de la ISO (1,5 / 1,33 / 1,2 en casos I / II / III). No hay factores LRFD de carga (1,2D/1,6L) ni cargas nocionales. Se muestra el valor ×ν y el valor sin ν.
  2. Análisis: RISA corre con el Método de Análisis Directo de la AISC (rigidez 0,8·EA y 0,8·τb·EI, "Yes (Iterative)"). No es un factor numérico; se declara (S-U08) y no se re-corre.
  3. ISO 5049-1 (rige): esfuerzo ×ν contra la resistencia sin dividir (Rp0,2, o tabla ISO × ν). Nunca ×ν contra σa = Rp0,2/ν (contaría ν dos veces).
  4. CIRSOC / AISC (control, lado a lado): esfuerzo ×ν contra φ·Rn, con φ de esa norma; se informa también el uso sin φ. IDEA StatiCa (AISC 360-22 LRFD) se traduce igual.
  5. Cada verificación termina con el factor de seguridad global limpio = resistencia / esfuerzo sin ν (= ν / uso ISO).
  6. Barras (D-68): se suma el code check de RISA (UC con φ, uso sin φ = UC·0,9, FS limpio) con sus factores declarados (φ, 0,93·t de tubos con costura, DAM). Cada verificación con una sola combinación: nunca máximos de combinaciones distintas (Fede, 10 dic).
- **Combinaciones (D-TR10):** cada componente se verifica con las combinaciones que pide su norma. Si la norma toma las cargas sin el ν de la ISO (p. ej. FEM 2.131 §4-2.4.1, Pmean de los casos I y II), se usan las de RISA divididas por ν, declarándolo.
- **Mecanismos de traslación (D-TR11, D-TR12; todo motor del proyecto):** fuerza en la llanta = ΣZ de RISA / ν; el caso III (bloqueo) no es demanda del motor; el límite es el par nominal. Adherencia rueda por rueda (cada rueda motriz transmite su parte). El rozamiento rueda–riel lo fija la norma, no el fabricante: rige ISO 5049-1 §3.3.4 (μ 0,25) y FEM 2-2.3.4 (μ 0,20) va de control; FEM 3-7 (μ 0,14) no aplica.
- **Operación del redler (dato de Fede, 14 dic):** mientras excava, el carro del redler está totalmente quieto (no se traslada). La fuerza de excavación no suma a la potencia de traslación del carro ni a la adherencia de sus ruedas motrices: la toman los frenos, con la adherencia de las ruedas frenadas.
- Roscas: nunca se acepta el barrido; factor de seguridad grande. Se calcula con área nominal. Toda pieza roscada es F-36.
- Rueda–riel: ISO 5049-1 para cargas + FEM 2.131/2.132; Shigley solo como control.
- Soldaduras: calidad K3 en todo; solo inspección visual.
- Regla de taller: todo lo que está en contacto o a ≤ 2 mm se suelda, salvo las placas abulonadas.
- Esquemas 2D (normas §8.4, D-74): tipo plano en LaTeX con `shigley-tikz.sty` (vista y corte acotados, cotas desde bordes de pieza, estilo Shigley). Soldaduras dibujadas en su rincón real y **siempre acotadas con símbolo ISO 2553** (sistema A: cateto z, lado de la flecha / lado opuesto, todo alrededor). Rótulos con el texto del lado opuesto a la flecha: ninguna línea cruza un texto. Antes de diseñar una unión soldada, ubicar las chapas según cómo se suelda: todo filete en un rincón real y accesible.

## Fuentes de datos
- **Corridas RISA vigentes (25 dic): puente V23 (D-129), traslación V22 (D-TR61) y carro solo V15 (D-CR10).** Rutas en `ESTADO.md` §0. Lo de V19 y V19_V2 que sigue es antecedente.
- El code check de RISA usa el espesor nominal de los tubos y esquinas vivas, no 0,93·t: en tubos se recalcula con el espesor de diseño (`memorias/puente/barras/calc.py`).
- **Traslación (D-TR61, 22 dic): RISA V22**, 14 corridas (7 posiciones × variantes Tensores y Pistón), Drive `10.03-Scrapper\RISA\V22_Tensores` y `V22_Piston`; extraídas en `memorias/_cargas-v22/`. Reemplaza a V19_Roz en este sistema.
- Cargas (D-67, 9 dic): **corridas RISA V19_V2, contrapeso 35 kN** (Drive `10.03-Scrapper\RISA\Reportes\V19_V2`): sin diagonales en los postes de la cinta, postes y perfiles del carro corregidos. Fueron las de la etapa del 9 al 20 dic. Antes: las 14 corridas RISA V19. Se leen de `datos-risa/V19/` (copia comprimida del Drive, D-31). Original y todo lo de IDEA StatiCa: carpeta de Drive `10.03-Scrapper\RISA` (D-47, D-50).
- Método: analítico por norma con los esfuerzos de RISA tal cual, sin modelos propios (D-46). Clase de fatiga: se determina por el funcionamiento del equipo, no se supone (D-49). Estructura del reporte: ver su `README.md` (supuesto S-033).
- Rozamiento cinta–puente (D-70): corridas V19_Roz = V19_V2 + BLC 41, en `datos-risa/V19_Roz/` (7 posiciones, 10–11 dic; ver su README).
- No hay más corridas del modelo integrado de RISA. Solo se acepta correr el modelo del redler y el carro solo.
- CAD: SolidWorks. STEP de referencia en `cad/` (exportado el 7 dic, D-37). Hilos de trabajo y su primer mensaje: `HILOS.md`.

## Restricciones permanentes
- No se pueden hacer ensayos de materiales ni de soldaduras, salvo inspección visual: todo se justifica por norma.
- El taller no hace detalles finos. No fresa, no curva perfiles y no agujerea macizos. Solo tiene CNC de tubos; las ranuras del larguero se hacen a mano.
- No se excava en la planta.
- La testera es lo más caro del sistema y no se puede reemplazar: hay que proteger sus roscas.

## Artefactos (carpeta "Nómade (arena)" en la página Artifacts de claude.ai)
| Artefacto | Link |
|---|---|
| Puente recuperador (artefacto único del puente; por ahora solo la unión cinta–puente) | https://claude.ai/artifact/VYvm9CEEt2EKNXKhw4MJRD |
| Traslación (vías, rieles, ruedas, testeras, motores, topes y garras) | https://claude.ai/artifact/GR5REVVaoha6VRBC8yt4hH |
| Carro del redler | https://claude.ai/artifact/Vsn7uoVxPHkXhQ6vG77mX3 |
| Testera del carro del redler (pedido de Fede, 28 dic, D-CR25) | https://claude.ai/artifact/8QmYsuMcmu6CZpHwiYb2XV |

- Un solo artefacto por sistema (Fede, 14 dic): se actualiza siempre el mismo, sin mezclar información superada. El del puente se arma con `artefactos/puente/construir.py`. Historia: `artefactos/INDICE.md`.
- Desde el 9 dic los 10 artefactos accesibles están en la plantilla de estilo única (marca Laurus, tema claro/oscuro, fórmulas en LaTeX, D-51); fuentes y herramienta en `artefactos/`. «Unión superior: soluciones (23 nov)» y «Testera del carro del redler (24 nov)» se borraron por obsoletos (responsable, 9 dic).
- "Mapas de presión bajo placas de pie" es de otra persona y no está en la carpeta. Link: https://claude.ai/artifact/CDjjLDK9j68YZTaCVgMxEj

## Registro del subproyecto
- Estado: `ESTADO.md` (handoff maestro). `DECISIONES.md` (vigentes). `DESCARTES.md`. `supuestos.csv`. `handoffs/`.
- Historial sep–dic 2026: copia fiel en `memoria-inicial/` (registro de Fede, estado de uniones, resumen ejecutivo). Decisiones vigentes en `DECISIONES.md` (prefijos: D general, D-TR traslación, D-CR carro y CAD, D-UC unión cinta–puente, D-RG reglas generales; D-44 y D-45 no existen: eran de la rueda móvil, descartada; D-56 a D-59 y D-79 no se usaron).
- Memorias y notas: `memorias/INDICE.md`. El texto sigue en el proyecto clásico "Laurus Fede"; el paquete completo, en `D:\LAURUS\NEXA`.
