# Piezas compradas del carro: STEP de origen en G: (30 dic 2026)

**Las 7 piezas compradas ya no citan `C:\ingenieria`: su STEP de origen está en G:, al lado de cada pieza.**

## Pedido
Fede autorizó primero cortar el vínculo (tarjeta de las 12:02 ART). A las 12:04 cambió el método, según el coordinador: «Más que romper el vinculo deja todo en G sino». En G: no se cortó ningún vínculo.

## Hecho en `10.04-Carro Redler\V_Actual\Comerciales`
- 6 STEP agregados (cuerpo y vástago Rexroth comparten uno) y 7 piezas guardadas con el vínculo nuevo. Rutas, tamaños y sha1: `cad-carro-v9/vinculos-comerciales/pasado-a-G.csv`.
- Respaldo de las 7: `C:\ingenieria\respaldo-G-20261230-antes-vinculos`.
- Método: con el STEP en la carpeta de la pieza, SolidWorks lo toma solo; al guardar queda esa ruta. No se reimporta geometría.
- El STEP del retén en `C:\ingenieria\carro-v9-20261229\step\comerciales` está vacío (0 bytes). Se usó la copia de `step-r4`, de 20149 bytes, igual a la del paquete D-CR54. Volumen y cantidad de caras coinciden con la pieza.
- Retén, cuerpo y vástago figuraban desactualizados respecto del STEP, solo por la fecha del archivo. Con la fecha original ya no figuran.

## Control
- Cada pieza: mismo volumen, caras, caja, masa, centro de gravedad y propiedades.
- Carro en copia y desde G:: 0 errores, 1368 componentes, 9528.56 kg, ninguna pieza movida. La reconstrucción de cada documento se hizo en la copia.
- Puente desde G:: 0 errores al abrir, 14349 componentes, 517 documentos, 34367.16 kg. No había peso anterior registrado para comparar.

## Rutas fuera de G: que quedan (sin tocar)
- `22216_e.SLDASM`, modelo descargado de SKF: cita `C:\TPO v2\...`, ruta del proveedor. Ningún ensamble del carro lo usa.
- `SKF SNL 524-620 - mando.SLDASM` y `CT MOVIL - REAL.SLDASM`: SolidWorks despliega sus piezas importadas en la carpeta temporal. Sus archivos de origen están en G:.
- 4 piezas FLB de la CT Colectora citan ensambles que ya no están. Hay dos `~$` del 4 dic en `10.03.01.04 - Accesorios`.

## Nota técnica
`GetImportedFeatureParameters` llamado desde Python cierra SolidWorks. Desde C# (`leer-vinculo.cs`) funciona.
