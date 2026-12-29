# Handoff: carro V20, puente V28 y paquete CAD (29 dic 2026, tarde)

**Qué quedó hecho**
- RISA: carro V20 y puente V28 Pistón (7 posiciones) corridos y exportados (D-CR46). Resultados en `memorias/_cargas-v28/RESULTADOS.md`. El puente no cambia; largueros del carro 0.80.
- Paquete CAD para el hilo de SolidWorks, solo pistones (D-CR45): `carro/CAMBIOS-CAD.md` sobre la V8, plano de los agarres del cilindro (`carro/plano_soporte_rexroth.py`) y contorno de EN7 en DXF. Copia en `/mnt/project-files/scrapper/carro/cambios-cad-pistones/`.
- Agarres para el Rexroth CDT3 MP1 80/36/100 LY 105: `carro/soporte_rexroth.py`. Propuesta sin revisión independiente; se dibuja, no se corta.
- Bridas BR1-G de 12.7: queda fija la cara contra la base roscada; los tubos se alargan 3.18 mm (4.73 en los largueros). En el pie de la diagonal se alarga la cartela G16, no el tubo.
- Artefacto del carro actualizado.

**Abierto**
1. Fede: si se sacan los 4 rodillos repetidos del redler, que es de terceros.
2. Fede: modelo de cilindro, material del perno Ø28 (S-CR63) y luz mínima de la punta sobre el piso.
3. Recalcular cartelas y bridas del carro dentro del puente con la V28 al reemitir las memorias; control con IDEA StatiCa.
4. Comparar el STEP nuevo de SolidWorks, en 539 y 639 mm, contra esta lista y contra RISA.
