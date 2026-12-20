# Trabajo sin supervisión (noche) — carro del redler

Pedido de Fede, 20 dic 00:54 ART: que el trabajo siga toda la noche sin su seguimiento, con reglas.
Aplica a la sesión en la nube (diseño, cálculos, planos, artefacto) y a la sesión en la PC de Fede (SolidWorks y RISA).

## Reglas
1. **Nunca se pisa ni se borra nada de Fede.** CAD: se trabaja sobre una copia `V4_Tensores` / `V4_Pistones` dentro de `10.04-Carro Redler`; V3 y anteriores quedan intactas (solo lectura). RISA: carpetas nuevas `Finales_<fecha>`; los .r3d existentes no se tocan.
2. **Primero una prueba chica** (una pieza, un modelo) y recién después el lote. Si la prueba falla 2 veces, se para ese frente y se anota por qué.
3. **Respaldo y log**: cada acción en la PC deja una línea en `C:\ingenieria\...\carro\noche_log.md` (hora, archivo, qué se hizo, resultado).
4. **Solo lo definido**: el CAD se cambia únicamente según el archivo de cambios del repo (`carro/CAMBIOS-CAD.md`). Nada se inventa en el CAD; lo que no esté definido se anota como pendiente.
5. **Esfuerzos solo de RISA** (normas §6.8). Si RISA no se puede correr de forma automática, los modelos quedan listos y se le avisa a Fede a la mañana; no se arma ningún modelo propio para reemplazarlo.
6. **Todo queda "a verificar"** hasta que Fede lo revise. Nada se da por cerrado (norma 0).
7. **Sin acciones irreversibles**: no se borra, no se hace merge a main, no se envía nada fuera del proyecto, no se compra ni se escribe a proveedores.
8. **Git**: la PC commitea solo en `claude/project-thread-g51ogv`; la nube en `claude/project-thread-p3uxis`. Nada de archivos > 50 MB al repo.
9. **Artefacto**: regla permanente del 20 dic (se reemplaza en su lugar; un tema una vez; visores probados con captura).
10. **Parada**: si algo amenaza un archivo de Fede o el resultado no tiene sentido físico (orden de magnitud), se para ese frente y se reporta.

## Reporte de la mañana
Un solo mensaje en el hilo: qué quedó listo (con links), qué falló y por qué, qué necesita una decisión de Fede.
