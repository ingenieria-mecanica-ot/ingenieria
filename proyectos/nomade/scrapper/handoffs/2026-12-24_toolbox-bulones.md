# Handoff, 24 dic 2026: bulones de Toolbox del puente

**Sigue en LaurusFede**, la PC donde Fede armó los bulones. Desde DESKTOP no aparece en la red.

## Qué hacer en LaurusFede, en orden
1. **No abrir SolidWorks** antes de copiar `C:\SOLIDWORKS Data` completa a otra carpeta, con sha1. SolidWorks reescribe las piezas de la biblioteca al cargarlas.
2. Comprobar que estén, en `browser\ISO`, las piezas propias: `bolts and screws\hex bolts - structural\ISO 7412 - M20.SLDPRT` y `- M12`; `nuts\hex nuts - structural\ISO 7414 - M20.SLDPRT` y `- M12`; `washers\plain washers - hardened\ISO 7416 - M20.SLDPRT` y `- M12`.
3. Anotar la versión de SolidWorks: la de DESKTOP es 2025 SP1.2 (33.1.2.0004).
4. Escribir y probar el script de la maestra: diseño en `herramientas/toolbox/LEEME.md`. **No está empezado.**
5. Reparar los 6 conjuntos, primero en copia; después, regenerar los STEP.

## Conjuntos de `10.03-Scrapper\V_Actual\Comerciales\Bulonería`
KBP: bulón, dos arandelas y tuerca. KBR: bulón y arandela.

| Conjunto | Hoy | Tiene que tomar |
|---|---|---|
| KBP M12x110 | genérico | `ISO 7412 - M12 x 110`, `ISO 7416 - M12`, `ISO 7414 - M12` |
| KBP M20x50 | genérico | `ISO 7412 - M20 x 50`, `ISO 7416 - M20`, `ISO 7414  -M20` |
| KBP M20x60 | genérico | `ISO 7412 - M20 x 60`, `ISO 7416 - M20`, `ISO 7414  -M20` |
| KBP M20x70 | genérico | `ISO 7412 - M20 x 70`, `ISO 7416 - M20`, `ISO 7414  -M20` |
| KBR M20x45 | genérico | `ISO 7412 - M20 x 45`, `ISO 7416 - M20` |
| KBR M20x50 | genérico | `ISO 7412 - M20 x 50`, `ISO 7416 - M20` |
| KBP M20x75 | sano | `ISO 7412 - M20 x 75`, `ISO 7416 - M20`, `ISO 7414  -M20` |
| KBR M20x60 | sano | `ISO 7412 - M20 x 60`, `ISO 7416 - M20` |

- La medida de los 6 sale del nombre del conjunto; confirmarla contra la pieza en la biblioteca. En KBP M20x70 confirmarla con Fede: por dentro conserva también rastros de «M20 x 75».
- `ISO 7414  -M20` lleva dos espacios antes del guion: así figura en el conjunto sano.
- «Genérico» es la configuración `PreviewCfg`: M24 × 90 con arandela de 66 mm. Está guardada en el conjunto: tener la biblioteca correcta no lo repara, hay que volver a elegir la pieza.
- Los 6 se guardaron juntos el 18 dic a las 17:50 desde la cuenta de Drive de Santiago Telasco Gandolfo. Que haya sido en una PC sin esas piezas es una deducción. Drive solo conserva esa versión.
- En las pruebas en copia, cambiar la ruta con `ReplaceReferencedDocument` no alcanzó: SolidWorks volvía a la biblioteca. `IAssemblyDoc.ReplaceComponents2`, con la configuración elegida y conservando los mates, funcionó en los 8.

## STEP a rehacer
Los del puente generados el 24 dic que incluyen bulones, en `V_Actual\Archivos Exportados\STEP`. Con el genérico comprobado: `10.03.01 - Medio Scrapper`, `10.03 - Scrapper - Union Cinta Puente`, `- Testera + Vias + Durmiente`, `- Estructural Puente`, `- Puente`, `- Puente + CT Movil + Sin Vias`, `- Puente + CT Movil + CT Colectora…` y `- Completo`. En los 7 nudos NS revisados no aparece. Los demás no se revisaron.

## Biblioteca de DESKTOP
- No tiene las piezas `ISO 741x`, y su base `swbrowser.sldedb` es la de fábrica. No sirve como maestra.
- El 24 dic a las 11:22 una sesión automática abrió el puente y SolidWorks reescribió 3 piezas: `hex structural bolt gradec short_iso`, `hex nut structural gradeb 10_iso` y `plain washer chamfered hardened_iso`. El estado anterior no se conservó. Las otras 137 piezas ISO son iguales a las del instalador, `D:\SOLIDWORKS\SolidWorks_2025_SP1.2_Full_Premium\Toolbox\iso.zip`.

## Respaldos en DESKTOP
| Carpeta de `C:\ingenieria` | Contenido |
|---|---|
| `respaldos-toolbox\DESKTOP-20261224` | Biblioteca completa de las 13:10 (posterior a la reescritura), con `sha1.csv` |
| `respaldo-G-20261224-lateral-y-bulones` | Lateral HEB120 y archivo de variables originales. No contiene bulones: no se modificaron |
| `respaldo-G-20261224-asociar` | LENTAX y los dos ensambles del motorreductor |
| `respaldo-G-20261224-rutas-redler`, `respaldo-G-20261224` | Rutas del redler y pase del recorrido |

`ensayo-g` a `ensayo-g6` son copias de prueba. `ensayo-g5` y `ensayo-g6` tienen bulones modificados: no usarlas como origen.

## Anulado
Copiar los bulones a G:, también los de la cinta de Sur Técnica (Fede, 24 dic).
