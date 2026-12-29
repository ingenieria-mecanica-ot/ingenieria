# Toolbox al día en DESKTOP-4L9MS8T (29 dic 2026)

**Resultado:** el carro y el puente abren desde G: sin pedir bulones.

## Hecho
- Biblioteca local instalada desde la maestra de G: con `toolbox.ps1 -Accion Instalar`. Faltaban 8 archivos: ISO 4017 M8, M12 y M16; ISO 4032 M16; ISO 7089 M8, M12 y M16; DIN 471 80 x 2.5. Después de las pruebas: 1899 archivos, 0 diferencias.
- Respaldo de la biblioteca anterior: `C:\SOLIDWORKS Data - respaldo 20261229-191324`. Se repone con `toolbox.bat Volver`.
- Tarea de Windows «Toolbox al día», aprobada por Fede: al iniciar sesión y cada 2 horas. Primera corrida 19:28, resultado 0, «0 copiadas». Registro y copia del script en `C:\ingenieria\toolbox-log`. Baja: `instalar-tarea.bat Baja`.
- Los scripts son los de la rama `claude/project-thread-yvcnnf`, `herramientas/toolbox`.

## Prueba de apertura (SolidWorks 33.1.2 oculto, solo lectura, sin guardar)

| | Carro | Puente |
|---|---|---|
| Pedidos de archivos | 0 | 0 |
| Referencias sin resolver | 0 | 0 |
| Componentes (suprimidos) | 1188 (136) | 14211 (275) |
| Piezas de Toolbox | 272 | 2993 |
| Configuraciones de Toolbox faltantes | 0 | 0 |

- Control positivo: un ensamble de ensayo sin su pieza hizo aparecer el pedido de archivo.
- Sin probar: los componentes suprimidos, que no se cargan.
- Leído del archivo, sin SolidWorks: el conjunto del carro guarda rutas a `C:\ingenieria\carro-v9-20261229`. En esta PC esa carpeta no existe y las piezas se resuelven igual. En una PC donde exista, falta comprobar de qué carpeta las toma.
