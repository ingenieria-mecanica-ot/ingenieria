# Toolbox igual en todas las PC

**Decisión de Fede (24 dic 2026):** los bulones quedan asociados a Toolbox en `C:\SOLIDWORKS Data`. La biblioteca maestra vive en `G:\Unidades compartidas\Ingeniería\Recursos\REC-Componentes CAD Standard\REC.CAD.BUL-Bulonería\Toolbox Maestra` y solo Fede la modifica; un script la copia a cada PC, respalda la anterior y avisa si falta alguna pieza propia.

**Uso, con SolidWorks cerrado** (`toolbox.bat` llama a `toolbox.ps1`):

| Comando | Qué hace |
|---|---|
| `toolbox.bat` | Controla: lista lo que falta, difiere o sobra contra la maestra, y las piezas propias con problema. No copia. |
| `toolbox.bat Instalar` | Copia la maestra al lado, la compara por sha1 con `lista-sha1.csv` y cambia los nombres; la biblioteca anterior queda como `... - respaldo <fecha>`. |
| `toolbox.bat Volver` | Repone el último respaldo; la retirada se conserva. |

- Se detiene sin tocar la biblioteca si SolidWorks está abierto, si la versión no coincide con `version.txt` o si la copia no es igual a la lista.
- La biblioteca se busca en el registro (`Toolbox Data Location`).
- Pruebas en carpetas de ensayo: `probar_toolbox.ps1`, 11 casos.
- `leer_conjunto.py` muestra la pieza y la configuración guardadas en un ensamble sin abrir SolidWorks.
- La maestra se arma a mano: carpeta `SOLIDWORKS Data`, `lista-sha1.csv`, `piezas-propias.csv` (grupo `1-` = piezas propias) y `version.txt`.

**Pendiente:** el ajuste que impide que SolidWorks escriba en la biblioteca. Después de trabajar, `toolbox.bat` muestra si cambió algo.

## Datos de DESKTOP

SolidWorks 2025 SP1.2 (33.1.2.0004); biblioteca `C:\SOLIDWORKS Data`, 1 886 archivos, 455 MB, ruta relativa más larga de 115 caracteres.
