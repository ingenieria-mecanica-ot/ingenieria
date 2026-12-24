# Toolbox igual en todas las PC

**Decisión de Fede (24 dic 2026):** los bulones quedan asociados a Toolbox en `C:\SOLIDWORKS Data`. La biblioteca maestra vive en G: y solo Fede la modifica; un script la copia a cada PC, respalda la anterior y avisa si falta alguna pieza propia.

**Estado: el script de copia NO está escrito ni probado.** Solo existe `leer_conjunto.py`, que muestra la pieza y la configuración guardadas en un ensamble sin abrir SolidWorks (hace falta porque SolidWorks reescribe las piezas de la biblioteca al cargarlas).

## Diseño del script (PowerShell 5.1 y un `.bat`, sin instalar nada)

- **Datos de la PC, del registro:** la biblioteca en `HKCU` y después `HKLM`, `\Software\SolidWorks\SOLIDWORKS 20xx\General`, valor `Toolbox Data Location`; el programa en `HKLM\...\Setup`, valor `SolidWorks Folder`. Versión: `ProductVersion` de `sldworks.exe`.
- **Crear maestra:** SolidWorks cerrado; copia a una carpeta nueva, la comprueba, escribe la lista (archivo, bytes, fecha, sha1, si es pieza propia) y la versión; recién entonces aparta la maestra anterior con su fecha y pone la nueva.
- **Instalar:** se detiene si SolidWorks está abierto, si la versión no coincide o si la maestra no está completa según su lista (sha1), antes de tocar nada. Arma la biblioteca nueva en una carpeta al lado, con los mismos permisos, la compara archivo por archivo y al final cambia los nombres: la actual queda como respaldo con fecha. Si falla a mitad de la copia, la biblioteca en uso no se tocó; si falla el cambio de nombre, se vuelve atrás.
- **Solo controlar:** no copia; lista lo que falta, lo que difiere y las piezas propias ausentes.
- **Piezas propias:** las modificadas después de la fecha de `ToolboxVersion.dat`. Fede tiene que revisar la lista.
- **Pruebas con carpetas de ensayo:** copia normal, archivo faltante, versión distinta, SolidWorks abierto y falla a mitad de la copia.
- **Pendiente de averiguar:** el ajuste de Toolbox que impide que SolidWorks escriba en la biblioteca. La marca de solo lectura no alcanza: el bulón la tenía y se reescribió igual.

## Datos de DESKTOP

SolidWorks 2025 SP1.2 (33.1.2.0004); biblioteca `C:\SOLIDWORKS Data`, 1 886 archivos, 455 MB, ruta relativa más larga de 115 caracteres.
