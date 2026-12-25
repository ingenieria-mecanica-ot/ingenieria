# Handoff 22 dic 2026: ciclos de fatiga del puente

- Definido: norma, rango, ciclos, bulones M20 a 179 kN en uniones con fatiga, simetría y mordida completa (D-125 a D-128). Página y conteo actualizados.
- Corregido: la frenada del simulador con rampa de 10 s. El carro pasa de 7 207 h y 1 886 km a 2 856 h y 862 km. Las memorias de Traslación que usan T6 quedan del lado seguro.
- Corregido: el dibujo de la página pintaba la zona tomada unos 3 m corta. Ahora muestra la altura real de la pila.
- A verificar con 179 kN (hilo de verificación): barrido de la rosca en F-36 y par de apriete con el K del lote (S-B01). Revisión independiente hecha; correcciones aplicadas.
- Siguiente (hilo de verificación): aplicar D-125 y D-127 en las memorias; listar las uniones cuya fuerza se invierte en el ciclo; cambiar 4,88e5 en `memorias/puente/lib/base.py` y UA5.
- Supuesto abierto: S-063, recorrido del simulador.
- Fuentes secundarias leídas solo por extracto web: AD 352 y guía de MacCrimmon.
