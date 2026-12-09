# Unión cinta–puente — datos para los planos (Rev. 3, 9 dic 2026)

**Estado:** a verificar (D-30). Sale de `calc.py` y de la memoria Rev. 3 (borrador). El rozamiento del apoyo fijo sigue pendiente: estos datos no cambian por eso, pero la memoria no se emite hasta cerrarlo.

Formatos de hoja: "Laurus - a3 - iso" / "Laurus - a4 - iso" (normas §10.1). Medidas en mm.

## 1. Tipos de apoyo

| Tipo | Cantidad | Diferencia |
|---|---|---|
| Deslizante | 20 | Chapa vertical **½″ (12,7)**; M20 10.9 sin pretensar en ovalado 22 × 50 + arandela-placa 8 mm |
| Fijo (punta del puente, M306 y M308 en RISA) | 2 | Chapa vertical **5/8″ (15,9)**; M20 10.9 pretensado en agujero Ø22; caras de contacto sin pintura |

La chapa de 5/8″ conserva la cara de contacto con el alma de la cinta: crece 3,2 mm hacia el lado del HEB. **Revisar en el CAD el largo del bulón del fijo** (M20 × 60 con ½″; con 5/8″ el paquete crece 3,2 mm).

## 2. Piezas por apoyo

| Pieza | Medidas | Material | Origen |
|---|---|---|---|
| Poste | Tubo 80×80×6,35, 165,3 de alto sobre el TS | F-24 | Tubo 80×80 |
| Cartelas (2) | 100 × 90 × 6,35 | F-24 | Tubo 120×120 |
| Cubrejuntas (2) | 50 × 120 × 6,35 (60 sobre el poste, 60 sobre el TS): la de producción, no cambia | F-24 | Tubo 120×120 |
| Asiento | 90 × 214 × ½″ | F-24 | Chapa láser |
| Chapa vertical | 90 × 214 × ½″ (deslizante) / × 5/8″ (fijo); 2 ovalados 22 × 50 (deslizante) o 2 Ø22 (fijo) | F-24 | Chapa láser |
| Arandela-placa (deslizante) | 8 mm (S19-4, a verificar) | F-24 | Chapa 8 |
| Bulón | M20 10.9 + tuerca + arandela | 10.9 | Comercial |
| Calces | 1 y 2 mm | F-24 | Chapa fina |

## 3. Tabla de soldaduras

Calidad K3 en todo (CLAUDE.md del subproyecto); solo inspección visual. Los marcados **calidad especial** son detalles de fatiga en K3 que se pierden con un filete común: borde sin entalla, sin socavación (CIRSOC 304 t.6.1, socavación ≤ 0,25 mm), amolado si hace falta.

| N.º | Unión | Tipo | Cateto [mm] | Largo | Caso ISO t.18 | Nota |
|---|---|---|---|---|---|---|
| W1 | Poste – cara superior del TS | Filete, todo el perímetro | 6 en los frentes | perímetro | — | Calculado solo en los frentes (parte plana 54,6); el cateto de los laterales se define en el CAD |
| W2 | Cartela – TS | Filete doble | 5 | 100 | 342 (K3) | **Calidad especial** en la punta |
| W3 | Cartela – poste | Filete doble | 5 | 90 | 342 (K3) | **Calidad especial** en la punta |
| W4 | Cubrejunta – TS | Filete: borde 50 + 2 laterales de 47 | 5 | 144 | 345 (K3) | **Calidad especial** en el fin de la cubrejunta |
| W5 | Cubrejunta – poste | Filete, 2 laterales | 5 | 60 | 345 (K3) | **Calidad especial** en el fin de la cubrejunta |
| W6 | Asiento – poste | Filete, contorno (partes planas) | 5 | contorno | K4 (SUPUESTO S-U01) | En el fijo es el filete más exigido de la unión (estático 0,88, fatiga 0,69): **calidad especial** y sin cortes en las esquinas |
| W7 | Chapa vertical – asiento, lado HEB | Filete | 8 | 214 | 452 (K4) | |
| W8 | Chapa vertical – asiento, lado cinta | Filete | 4 | 214 | 452 (K4) | Queda traccionado por el empuje. **Pendiente:** tamaño mínimo de filete de CIRSOC 304 sobre asiento ½″; si pide 5, va 5 (el cálculo con 4 queda del lado seguro) |

## 4. Notas de plano

1. Acero F-24 (IRAM-IAS U 500-503:2012) en chapas y tubos.
2. Soldaduras W2 a W5: calidad especial (sin entalla ni socavación en el pie; amolar si hace falta). Inspección visual del 100 %.
3. Apoyos fijos: chapa vertical 5/8″; caras de contacto del par fijo sin pintura ni óxido (μ = 0,30, ISO 5049-1 t.12); bulón M20 10.9 pretensado a 155 kN (ISO 5049-1).
4. Apoyos deslizantes: bulón M20 10.9 sin pretensar (interpretación I18-1); arandela-placa de 8 mm sobre el ovalado. El apriete lo define Fede (no está en el registro).
5. Regla de taller: todo lo que esté en contacto o a ≤ 2 mm se suelda, salvo las placas abulonadas.
6. Llave para la tuerca dentro de la U: la elige el taller según el espacio libre del CAD (Fede, 9 dic: "con lo que convenga").
