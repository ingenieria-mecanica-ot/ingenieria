# Handoff, 28 dic 2026: tope del redler y altura de la tolva

**Hecho.** En G:, el redler frena en 520 y 723 mm al arrastrarlo en «Recorrido» y la tolva apoya en los largueros. Cambios, controles y respaldo: `cad-limites-carro/LEEME.md`.

**Abierto.**
1. Las 20 rutas viejas a `C:\ingenieria\carro-v8` se corrigieron en G:. Quedan 2 advertencias de superficies importadas en los dos modelos Lentax, y un código 2 en «Tensores» que sale solo por API.
2. El tope es un ángulo fijo: si se mueven el bulón o los ojos del cilindro, se recalcula con `scripts/limite.py`.
3. No se determinó por qué trababa el límite de distancia anterior.

**Para la próxima sesión de SolidWorks.** Abrir un ensamble vuelve a mostrar la ventana aunque la sesión arranque oculta: hay que ocultarla después de cada apertura y comprobarlo. `IDragOperator` con `DragMode = 2` contra un tope cuelga la sesión; con 0 anda bien.
