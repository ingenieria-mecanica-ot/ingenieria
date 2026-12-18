# Evaluación de Nodal e iCalPad (18 dic 2026)

Pedido: probar dos apps web gratuitas (MIT, Sam Smith, K-State), analizar su utilidad para el departamento y proponer cómo implementarlas. Solo evaluación: no se instaló nada en la PC ni se usó ninguna clave de API.

- Nodal: https://github.com/hse95/nodal (commit `a9db14a`, 16 dic 2026, v0.6). Análisis estructural paramétrico en el navegador.
- iCalPad: https://github.com/hse95/icalpad (commit `b1df267`, 8 dic 2026, v1.1.3). Hoja de cálculo simbólica con unidades, tipo Mathcad.

## 1. Conclusión

1. **Sirven, pero como borrador, nunca como fuente de una memoria emitida.** Ninguna verifica por ISO 5049-1 ni por CIRSOC; Nodal solo hace AISC 360 por barra y con perfiles estadounidenses (W, HSS). RISA-3D + IDEA StatiCa + memoria LaTeX formato C siguen siendo lo que rige (normas §6.8, §7).
2. **iCalPad: recomendado ya**, como calculadora de bolsillo con unidades para chequeos rápidos y controles cruzados de un paso de memoria. Riesgo bajo: un solo archivo HTML, todo corre local.
3. **Nodal: recomendado para predimensionar lo que está en diseño** (carro del redler, testeras, contrapeso, antivuelco) antes de armar el modelo RISA. No para el puente, que ya tiene modelo RISA y está en producción.
4. **El asistente con API de Anthropic: opcional y con reglas** (sección 5). No agrega precisión: los números los calcula siempre el motor de la app, el modelo solo escribe la hoja o arma el modelo.

## 2. Qué se probó

| Prueba | Resultado |
|---|---|
| Nodal: suite completa (`npm test`, 42 benchmarks contra soluciones cerradas y publicadas, más solver de referencia independiente) | 600 de 600 pruebas pasan |
| iCalPad: suite del motor (`npm test`) | 181 de 182 pasan. Falla un redondeo: `0.000012345` muestra `1.234e-5` en vez de `1.235e-5` (error de presentación en la 4.ª cifra, no de cálculo) |
| iCalPad: filete 6 mm × 200 mm, E70 (F_EXX 482 MPa), AISC 360 J2.4, φ = 0,75, P_u = 150 kN | φR_n = 184 kN, DCR = 0,8151, chequeo `P_u <= φR_n` → OK. Coincide con el cálculo a mano (0,75·0,6·482·0,707·6·200 = 184 018 N) |
| iCalPad: conversión 5 kip·ft → kN·m | 6,779 kN·m (correcto) |
| iCalPad: separador decimal coma (`1,5`) | No lo acepta: solo punto |

No se probaron las demos publicadas en GitHub Pages: el código es el mismo del repo, que se compiló y se corrió entero.

## 3. Nodal en detalle

**Qué hace bien**
- Pórticos y reticulados 3D, cables, resortes y cáscaras. Lineal, segundo orden, pandeo, modal, no lineal geométrico, pushover.
- Modelo paramétrico (estilo Grasshopper): se mueve un control deslizante y cambian geometría, modelo y resultados juntos. Ideal para comparar alternativas (luz, altura, perfil) en minutos.
- Unidades SI (kN, m, MPa; secciones en mm). Material propio (E, ν, ρ, f_y). Secciones paramétricas (tubo, ángulo, etc.) y tabla CSV de secciones propias.
- Control de equilibrio (aplicado vs reacciones) en cada caso. Exporta JSON, CSV, DXF, OBJ, STL, 3DM.
- Unos 50 000 grados de libertad en 1 a 3 s.

**Límites que importan acá**
- No hay biblioteca de perfiles europeos (HEB, IPE, UPN): hay que cargarlos por CSV o sección paramétrica.
- Chequeo de diseño: AISC 360 por barra, solo W y HSS. Combinaciones ASCE 7, no ISO 5049-1. Su "utilización" sobre el modelo es una relación de tensiones simplificada, no un chequeo de norma (lo dice su manual, §13).
- Sin pandeo lateral-torsional ni alabeo en las barras; sin centro de corte en canales y ángulos.
- No importa ni exporta modelos de RISA.

**Encaje con las normas de trabajo**
- §6.8 prohíbe modelos propios para **completar o corregir** los esfuerzos de RISA. Nodal no puede usarse para eso. Sí puede usarse **antes** de que exista el modelo RISA de un equipo en diseño, como predimensionado declarado, que después reemplaza RISA.

## 4. iCalPad en detalle

**Qué hace bien**
- Hoja libre: se escribe en cualquier lugar, con unidades reales; detecta sumas incompatibles.
- Respuestas exactas (simplificar, derivar, integrar, resolver), matrices con unidades, gráficos animados.
- Chequeos `≤` con sello OK / NG.
- Entrada y salida en LaTeX: una línea o la hoja entera se copian como LaTeX.
- Un solo archivo HTML de 374 KB: se abre sin instalar, funciona sin conexión, se puede guardar en el repo.

**Límites que importan acá**
- No reemplaza la memoria formato C: no tiene la plantilla Laurus, la columna de referencias, el resumen con DCR, la nomenclatura ni el control de revisiones (normas §7.9 a §7.11).
- Separador decimal punto, 4 cifras significativas por defecto.
- Las normas no vienen cargadas: cada fórmula se escribe y se cita a mano (normas §13.1 sigue rigiendo).

## 5. Riesgos

| Riesgo | Detalle | Cómo se controla |
|---|---|---|
| Datos del proyecto fuera de la empresa | Con el asistente activo, se envían a Anthropic el mensaje, las imágenes o PDF adjuntos y la hoja o el modelo completo. Sin asistente, nada sale de la PC | Usar el asistente solo con datos que se puedan compartir; nunca planos o datos de clientes sin acuerdo |
| Clave de API en el navegador | La clave queda en la memoria de la pestaña (o en el navegador si se tilda "Recordar"). Las apps llaman a la API directo desde el navegador, sin servidor intermedio | Clave de la organización con límite de gasto, sin tildar "Recordar", una clave por persona para poder revocarla |
| Costo | La API se factura aparte de la suscripción de Claude | Límite mensual en la consola de Anthropic |
| La versión publicada cambia sin aviso | GitHub Pages sirve siempre la última versión del autor | Usar una copia fija (commit anotado) alojada por el departamento |
| Analítica | Nodal publicado cuenta visitas con GoatCounter (página, navegador, país; sin modelos) | Desaparece en la copia propia |
| Resultado tomado como verificado | Son herramientas nuevas, sin garantía; el autor pide verificar todo | Regla: todo resultado de estas apps se rotula PREDIMENSIONADO y no entra a una memoria emitida |
| Proyecto de una sola persona | Puede abandonarse | Licencia MIT: la copia propia sigue funcionando |

## 6. Propuesta de implementación

1. **iCalPad**: guardar `index.html` del commit `b1df267` en `herramientas/apps/icalpad/` del repo, con una nota de versión. Se abre directo desde `C:\ingenieria`.
2. **Nodal**: fork en la organización `ingenieria-mecanica-ot` y publicación propia en GitHub Pages (o compilado en `herramientas/apps/nodal/`). Agregar una tabla CSV de HEB, IPE, UPN y los tubos IRAM U 500-2592 que usa el proyecto, leída de la norma (§13.1).
3. **Piloto de validación** antes de adoptarlas:
   - Nodal: rehacer un modelo chico ya resuelto (por ejemplo, una viga del carro del redler V20) y comparar esfuerzos contra RISA.
   - iCalPad: rehacer un paso de una memoria ya verificada (un filete G8) y comparar.
4. **Regla nueva en las normas** (la aprueba quien administra el departamento, §14.5): "Nodal e iCalPad solo para predimensionado y controles; sus resultados se rotulan PREDIMENSIONADO y no se citan en memorias emitidas. Rigen RISA, IDEA y la memoria formato C."
5. **Asistente con API**: solo si se aprueba la clave de organización con límite de gasto y el criterio de qué datos pueden enviarse.

## 7. Decisiones pendientes

- Si se adoptan, con qué alcance y si se suma la regla del punto 6.4.
- Si se crea el fork de Nodal en la organización.
- Si se habilita el asistente y con qué clave.
