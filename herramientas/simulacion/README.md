# Simulación: FEA y CFD

Estándar del departamento para elementos finitos (FEA) y fluidos (CFD), con software libre, manejado por código y con IA.

| Archivo o carpeta | Qué hay |
|---|---|
| [`PROCEDIMIENTO.md`](PROCEDIMIENTO.md) | Reglas, quién hace qué, pasos y controles. **Se lee primero** |
| `plantilla-caso/` | Ficha que lleva todo caso |
| `guias/` | [Code_Aster y glosario](guias/code-aster.md) · [CFD](guias/cfd.md) · [uniones](guias/uniones.md) |
| `controles/` | Casos con respuesta conocida: viga (FEA) y canal (CFD). Sirven de ejemplo |
| `entorno/` | Versiones fijadas, instalador, activación y verificador |
| `visualizacion/` | ParaView con la vista estándar |

## Uso diario
En la terminal de Ubuntu:

```bash
sim                                                  # activa el entorno
bash herramientas/simulacion/controles/viga/run.sh   # corre un control
ver ~/sim/corridas/<corrida>/beam.rmed               # lo abre en ParaView
saturne-gui                                          # GUI de Code_Saturne
salome-cfd                                           # SALOME con Code_Saturne
```

## Instalación en una PC nueva
Hace falta Windows 11, 16 GB de RAM o más y 40 GB libres.

1. PowerShell como administrador, en la raíz del repo: `powershell -ExecutionPolicy Bypass -File herramientas\simulacion\entorno\instalar_windows.ps1`. Reiniciar.
2. Abrir "Ubuntu 24.04", crear usuario y contraseña.
3. En Ubuntu, en la raíz del repo: `bash herramientas/simulacion/entorno/instalar_wsl.sh`. Baja unos 7 GB y termina con el verificador.
4. SALOME_MECA (GUI de Code_Aster), a mano porque pide aceptar condiciones: bajar el archivo `.sif` de la versión LGPL desde <https://open-simulation-center.org/downloads/salome/SALOME_MECA/2025> (5,3 GB) y copiarlo a `~/sim/imagenes` con el nombre que figura en `entorno/versiones.env`.

El entorno está listo cuando `verificar.sh` da 0 fallas.

## Pendientes antes de usarlo en una memoria
1. **Piloto FEA:** una unión ya resuelta con IDEA StatiCa, comparada fuerza por fuerza.
2. **Piloto CFD:** un caso con ensayo publicado, en OpenFOAM y en Code_Saturne. Con eso se decide si queda uno o los dos.
3. SALOME_MECA: instalar y comprobar que abre un `.comm` hecho por código, y qué versión de Code_Aster trae.

## Registro de cambios
| Fecha | Cambio |
|---|---|
| 22 dic 2026 | Primera versión. Estándar adoptado por el responsable del departamento |
