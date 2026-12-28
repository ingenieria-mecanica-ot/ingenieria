# Carro del redler: tope del cilindro y altura de la tolva

28 dic 2026. Pasado a `V_Actual` de G:. Solo cambió `10.04 - Carro Redler.SLDASM`; no se tocó ninguna pieza ni medida.

## Qué estaba mal

- **Redler.** El archivo abre en «Recorrido». Ahí la relación «Cilindro - límites de carrera» estaba suprimida, así que giraba sin tope.
- **Tolva.** Estaba quieta, pero 40 mm más arriba que en V7. Su plano horizontal iba a un punto del croquis maestro a 740 mm, y las chapas TV4 ya están 40 mm por encima de ese plano. Quedaban a 780, con el larguero de 80×80 terminando en 740.

## Qué cambió en el general

| Relación | Cambio |
|---|---|
| Redler - límite de giro (cilindro 520 a 723) | Nueva. Ángulo entre el plano frontal de los enganches y el frontal del carro, de 25,5402° a 35,6241°, con el plano derecho como referencia. Activa solo en «Recorrido» |
| Cilindro - límites de carrera | Borrada: la reemplaza la anterior |
| Tolva - altura (eje del larguero) | Nueva, en lugar de Coincident15. Lleva el plano horizontal de la tolva al punto YLarguero (700 mm). Activa en todas |

Los ángulos salen de las posiciones medidas del bulón del redler y de los dos ojos del cilindro (`scripts/limite.py`). Si cambian esos puntos, hay que recalcularlos: el tope es un ángulo fijo, no sigue solo al cilindro.

La causa por la que trababa el límite de distancia no quedó determinada: al activarlo no da error propio.

## Control, abriendo desde G: en solo lectura

| Configuración | Entre ojos [mm] | Piezas activas | Peso [kg] | Choques | FIX |
|---|---|---|---|---|---|
| Recorrido (abre en esta) | 520 a 723, arrastrando | 779 | 9 115,5 | 0 (medido a 633,8) | 0 |
| Recorrido mínimo | 520,0 | 779 | 9 115,5 | 0 | 0 |
| Recorrido actual | 633,8 | 779 | 9 115,5 | 0 | 0 |
| Recorrido máximo | 723,0 | 779 | 9 115,5 | 0 | 0 |
| Pistones | 633,8 | 779 | 9 115,5 | 0 | 0 |
| Tensores | sin cilindro | 815 | 9 211,0 | 0 | 0 |

- Piezas y peso del archivo anterior, medidos en Recorrido y en Tensores: iguales.
- Tolva: totalmente definida y las 4 chapas TV4 a 0,0 mm del larguero.
- Arrastre con mouse simulado: no pasa de 520 ni de 723. Si el mouse cruza al otro lado del bulón, el redler salta al otro extremo, siempre dentro del rango.
- Saltos de 60°, 180° y −90° por API: al reconstruir vuelve al rango.

## Lo que ya estaba y sigue

- «Tensores» abre con el error 2 (archivo no encontrado). El archivo anterior da lo mismo. En la copia local, 9 rutas apuntaban a `C:\ingenieria\carro-v8`, que ya no existe. No se corrigió.
- Al forzar la reconstrucción aparecen 2 advertencias, en Testera-1 y en el redler 10.06. El archivo anterior da las mismas. Al abrir hay 0.

## Volver atrás

`C:\ingenieria\respaldo-G-20261228\10.04 - Carro Redler.SLDASM`, sha1 `8dd1cd8b80cbdc6320a602d8cba76357bf9be771`. El nuevo de G: es `2411170299b905328948eddad25444a27b3536a4`.

Capturas: `tolva-antes-despues.png` y `redler-extremos.png`.
