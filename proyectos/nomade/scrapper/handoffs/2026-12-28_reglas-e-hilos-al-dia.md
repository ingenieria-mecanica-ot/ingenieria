# Reglas e hilos al día (28 dic 2026)

**Pedido:** que todos los hilos estén al día con `main` y que no haya reglas superpuestas o contradictorias.

## Integrado a `main`
PR 58 (FEA e IDEA StatiCa), 60 (testera del carro, borrador de diseño, no apto para fabricar), 61 (verificación analítica), 64 (traslación con RISA V26) y los STEP rehechos de las uniones del carro. Afuera: PR 59 (GitHub de la empresa), espera el OK de Fede.

## Contradicciones corregidas
| Tema | Decía | Vale |
|---|---|---|
| Norma que decide | ISO 5049-1 y CIRSOC; AISC solo para traducir IDEA StatiCa | AISC 360-22 en resistencia y fatiga; ISO en cargas y de control, también en la unión cinta–puente (D-97, D-98, D-122, D-UC6) |
| Corridas de RISA | V19, V22, V23, V24 y V15 como vigentes | V26 en puente y traslación, V16 en el carro (D-154, D-TR70) |
| Espesor 0.93 de los tubos | Corregir el code check de RISA | V26 y V16 ya lo traen: no se corrige otra vez (D-154) |
| Segundo programa de FEA | CalculiX de control | No se usa (D-145) |
| Tubos | Sin costura | Con costura, TE-20 (D-119) |
| Garra del puente | A diseñar | Eliminada (D-TR68) |
| Testera del carro | Bloques Demag DRS 200 | Diseño propio completo (D-CR24, D-CR25) |
| Clip de la cinta | Sin definir | VA 105/36/13 (D-UC3 a D-UC5) |
| Skill de uniones | `verificacion-uniones` | `verificacion-analitica` |

En `DECISIONES.md` las filas reemplazadas quedan, marcadas al principio de su texto. `HILOS.md` se reescribió; los primeros mensajes viejos están en `2026-12-14_hilos-primeros-mensajes.md`.

## Pendiente
1. Fede: pegar las instrucciones nuevas del proyecto (`herramientas/proyectos-claude.md`, bloque común más Nómade).
2. Fede: OK al PR 59.
3. Reemitir una sola vez las memorias del puente y del carro con V26 y V16 (D-151).
4. Las memorias del carro usan diagonales sin momento (D-107, extendida por D-CR18); la prueba del 28 dic no lo respalda en el carro. Lo revisa el hilo de verificación.
5. Calcular la fatiga de la unión cinta–puente por AISC 360-22, apéndice 3; la Rev. 7 la tiene solo por ISO (D-UC6).
6. Actualizar los plugins en cada PC (`ingenieria` 0.3.10).
