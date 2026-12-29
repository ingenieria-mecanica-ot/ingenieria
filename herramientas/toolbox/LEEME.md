# Toolbox igual en todas las PC

**Decisión de Fede (24 dic 2026):** los bulones quedan asociados a Toolbox en `C:\SOLIDWORKS Data`. La biblioteca maestra vive en `G:\Unidades compartidas\Ingeniería\Recursos\REC-Componentes CAD Standard\REC.CAD.BUL-Bulonería\Toolbox Maestra` y solo Fede la modifica; un script la copia a cada PC, respalda la anterior y avisa si falta alguna pieza propia.

**Uso, con SolidWorks cerrado** (`toolbox.bat` llama a `toolbox.ps1`):

| Comando | Qué hace |
|---|---|
| `toolbox.bat` | Controla: lista lo que falta, difiere o sobra contra la maestra, y las piezas propias con problema. No copia. |
| `toolbox.bat Instalar` | Copia la maestra al lado, la compara por sha1 con `lista-sha1.csv` y cambia los nombres; la biblioteca anterior queda como `... - respaldo <fecha>`. |
| `toolbox.bat Volver` | Repone el último respaldo; la retirada se conserva. |
| `toolbox.bat Actualizar` | Sin preguntas: copia lo que falta y las piezas propias más nuevas en la maestra, con respaldo de lo que reemplaza. No borra ni toca lo demás. |

## Al día sola

`instalar-tarea.bat` da de alta la tarea de Windows «Toolbox al día» para el usuario actual: corre `Actualizar` al iniciar sesión y cada 2 horas. Si Windows niega el inicio de sesión por falta de permisos de administrador, queda solo cada 2 horas.

- **Baja:** `instalar-tarea.bat Baja`.
- **Registro:** `C:\ingenieria\toolbox-log\toolbox.log`, una línea por corrida. En la misma carpeta quedan los respaldos y la copia del script que usa la tarea; si el script cambia, se corre de nuevo `instalar-tarea.bat`.
- **No hace nada y lo anota** si SolidWorks está abierto, si G: no está o si la versión es otra. Con SolidWorks abierto todo el día, la bulonería nueva llega recién en una corrida con SolidWorks cerrado.
- **Avisa y no toca:** una pieza original de Toolbox que difiere, y una pieza propia más nueva en la PC que en la maestra (una medida nueva sin pasar a la maestra).

## Notas

- Se detiene sin tocar la biblioteca si SolidWorks está abierto, si la versión no coincide con `version.txt` o si la copia no es igual a la lista.
- La biblioteca se busca en el registro (`Toolbox Data Location`).
- Pruebas en carpetas de ensayo: `probar_toolbox.ps1`, 21 casos.
- `leer_conjunto.py` muestra la pieza y la configuración guardadas en un ensamble sin abrir SolidWorks.
- La maestra se arma a mano: carpeta `SOLIDWORKS Data`, `lista-sha1.csv`, `piezas-propias.csv` (grupo `1-` = piezas propias) y `version.txt`.

**Pendiente:** el ajuste que impide que SolidWorks escriba en la biblioteca. Después de trabajar, `toolbox.bat` muestra si cambió algo.

## Datos de DESKTOP

SolidWorks 2025 SP1.2 (33.1.2.0004); biblioteca `C:\SOLIDWORKS Data`, 1 886 archivos, 455 MB, ruta relativa más larga de 115 caracteres.
