# Log de la noche en la PC — 20 dic 2026 (hora de la PC, ART)

| Hora | Archivo | Qué se hizo | Resultado |
|---|---|---|---|
| 00:20 | `V3_Pistones`, `V3_Tensores` | Exportación a STEP con SolidWorks, solo lectura | OK. 208 archivos de V3 con el mismo MD5 |
| 00:54 | `10.03-Scrapper\RISA\V22_*`, `10.04-Carro Redler\RISA\Redler_V14 - *` | 16 modelos con la testera de 2880 mm, tolva, estructura y HEB120 F-24 | OK. Control: 16 de 16 |
| 00:58 | Los mismos 16 | Material «IRAM-IAS U 500-2592»: Ry 310 -> 1,4 (A500 Gr.B) y Fu 551,58 -> 310 MPa. Fy 220 sin cambio | OK. Cambia solo esa línea. Los anteriores están en `_material_anterior` |
| 00:59 | `V4_Tensores` (copia de archivos de V3) | Prueba de SolidWorks: abrir la copia en solo lectura | La copia guarda adentro rutas de V3 en 31 archivos. No se guardó nada |
| 01:03 | `V4_Tensores` | Pack and Go desde V3 en solo lectura, 2 intentos | Falla `GetPackAndGo` por la API desde Python («Parámetro no opcional»). No creó archivos |
| 01:08 | `V4_Tensores` | Fede pidió no tocar SolidWorks: se sacó la copia de su carpeta | V3 intacta (MD5). No queda ninguna V4 en Drive |
| 01:00 a 01:19 | Copias de `Redler_V11 - Tensores.r3d` en carpeta temporal | Prueba de RISA sin intervención | No se pudo. Ver abajo. Los modelos de Drive no se abrieron |

## RISA-3D 23.0.1: ¿corre sin intervención?

| Vía | Resultado |
|---|---|
| API o COM | No hay: no está registrada ni aparece en la instalación |
| Línea de comandos | El programa tiene un modo interno de pruebas (`REGRESSION /Script`, sin documentar). La versión 23 lo rechaza con código 9996, sin resolver nada |
| Interfaz (automatización de Windows) | RISA no expone sus botones |
| Interfaz (control de pantalla) | Pide aprobación en la PC. Se pidió a las 01:15 solo para RISA y nadie contestó |

No hay .txt de prueba: RISA no llegó a resolver.

**Pendiente de Fede:** aprobar el control de pantalla para RISA-3D. La ayuda indica Ctrl + F7 para resolver Batch + Envelope;
falta ver cómo se exporta el .txt. Si no, los modelos se corren a mano.

**Al abrir RISA:** puede preguntar si recupera un respaldo («A RISA program appears to have closed unexpectedly»).
Es de la copia de prueba `prueba.r3d`: contestar **No**.

## Controles geométricos del 20 dic (solo lectura de STEP, sin abrir SolidWorks ni RISA)

Detalle y límites de cada uno en `control_cambios_cad/CONTROL.md`.

- CAMBIOS-CAD.md, versión efabfde: 17 de 17 piezas cierran contra el JSON. Quedan 8 espesores a verificar.
- Soporte del motor y garra nueva contra el motor: libre; el asiento baja 5,6 mm.
- Carro V3 con el redler contra el puente, en el recorrido de las 7 posiciones: libre.
- Contrapeso 200 mm más afuera: entra. Falta RISA.
- Giro del redler: libre ±20° contra el puente y ±15° contra el carro. Falta la carrera de cilindros y tensores.

No se modificó ningún archivo de Drive en esta tanda.

## A verificar

- V22 y V14 no se abrieron ni se corrieron en RISA.
- Materiales de V22 y V14: tubos Fy 220 / Fu 310 y HEB120 F-24, por D-119 (leída en la rama n8l97w, todavía fuera de main).
