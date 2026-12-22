# Handoff 22 dic 2026: ciclos de fatiga del puente

- Hecho: esquemas en planta del recorrido, conteo de ciclos con la traza del simulador, revisión de alcance de ISO 5049-1 y AISC 360-22, artefacto.
- Espera decisión: aplicar n = 1,05e5 con rango total (completa D-123 y modifica D-111). No se cargó en DECISIONES.md.
- Corregido: pasadas en la vida, 9,7e5 en lugar de 4,88e5. `memorias/puente/lib/base.py` y UA5 (rama del PR 44) todavía usan el valor viejo.
- Abierto: carrera del carro 18,04 m (simulador) contra 16,08 m (RISA V22); tensión local del riel HEB bajo la rueda; pretensado 155 kN contra 179 kN de la tabla J3.1M.
- Fuentes secundarias leídas solo por extracto web: AD 352 y guía de MacCrimmon.
