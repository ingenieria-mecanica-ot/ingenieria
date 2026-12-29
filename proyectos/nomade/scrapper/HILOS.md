# Scrapper: cómo arranca un hilo

Un hilo por sistema. Los primeros mensajes de cada hilo, del 9 al 14 dic, quedaron en `handoffs/2026-12-14_hilos-primeros-mensajes.md` como historia.

## Primer mensaje

`Subproyecto Scrapper. Hacé git pull de main, leé proyectos/nomade/scrapper/HILOS.md y seguí su preámbulo antes de empezar. Decime qué marcas de normas cargaste.`

## Preámbulo común

1. Actualizar la rama con `main` (`git fetch origin main` y `git merge origin/main`), al empezar y al retomar.
2. Leer, en este orden: `CLAUDE.md` (normas, factores y restricciones), `ESTADO.md` §0 y la sección del sistema, `DECISIONES.md`, `DESCARTES.md`, `supuestos.csv` y el último archivo de `handoffs/` del tema.
3. Correr `ctx_doctor` e informar el resultado (normas §12).
4. Preguntar todo junto, una sola vez, y solo lo que el registro no contesta.
5. Los números, las corridas y las normas se toman de esos archivos, no de este ni de un handoff viejo. Si dos archivos se contradicen, vale la decisión más nueva de `DECISIONES.md`, y se corrige el otro.
6. El puente está terminado: nadie lo modifica (D-140). Los cambios de piezas se proponen al final de la memoria (D-141).
7. Una decisión nueva lleva el prefijo de su sistema (D-TR, D-CR, D-UC, D-RG o D) y el siguiente número libre de `main` recién actualizado. Si reemplaza a otra, la fila vieja se marca con «Reemplazada por».
8. Al cerrar: skill `handoff`, commit en la rama del hilo y PR.
