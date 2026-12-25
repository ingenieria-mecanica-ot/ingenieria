# Handoff — Carro del redler: estructura V5, piezas y nomenclatura — 16 dic 2026

**Rama:** `claude/project-thread-p3uxis` · **Pedido de Fede (16 dic 14:28):** arrancar el diseño CAD de la estructura del carro desde el RISA V5: primera nomenclatura de perfiles, armar la estructura, reducir la cantidad de piezas distintas con cambios chicos de geometría y después aplicar lo registrado en el artefacto.

## Hecho
- Leído `Redler_V5.r3d` (Drive `10.04-Carro Redler\RISA`, modificado el 16 dic 14:28; no se guarda en el repo, normas §14.1). 155 barras: 95 de acero, el resto rígidos (redler, ruedas). Apoyos en N1, N2, N73 y N74 (y = 2200). Cargas: redler 45 kN en (0; 2759; 1676); contrapeso 35 kN en (0; 1850; −1500).
- Script `carro/piezas_v5.py`: une las barras colineales del mismo perfil en piezas físicas y las agrupa por tipo (perfil + largo + corte). Resultado: 78 piezas, 27 tipos (T120: 1, T80: 13, T50: 13), 1082 kg de tubo.
- Nomenclatura propuesta: marca corta `T80-06` (perfil + tipo); código CAD `10.04.01.01.NN` (familia Perfiles del Bastidor); módulos `10.04.01.08.01` Pórtico +Z, `.02` Pórtico −Z y frente de la torre, `.03` Trasera de la torre, `.04` Canasto (soldado al carro); piezas sueltas de arriostre y de unión carro–canasto. Reemplaza los módulos propuestos el 1 dic (Marco lateral / Anillo superior / Travesaños), que no corresponden a la geometría V5.
- Reducción: O1 (M9 de tubo 50 a 80) y O2 (M93/M94 de tubo 50 a 80) bajan a 25 tipos (+13 kg). O3: el nudo de M165 está en x −625, contra +612,5 en M166. O4: M141 es una diagonal de 80 sin par. Dos perfiles en lugar de tres: no conviene (+336 kg si todo el tubo 50 pasa a 80).
- Artefacto «Carro del redler» actualizado (v. 1797442576-1d11): sección nueva «Estructura del carro (RISA V5)» con visor 3D (color por perfil, módulo o tipo; HOY/PROPUESTA; rótulos), tablas de módulos, tipos, propuestas y «Para aplicar en el V5». Lo anterior quedó entero bajo «Antecedentes», con un recuadro de vigencia; el bloque de decisiones viejo del encabezado se movió ahí.

## Pendiente (Fede)
1. Aceptar o corregir la nomenclatura y los módulos.
2. Decidir O1–O4.
3. Aplicar en el V5: marcos ±612,5 o ±640; contrapeso máximo y repartido en el fondo del canasto; liberaciones de J1/J2. Después, correr y exportar el reporte para verificar las barras.

## Skills y herramientas
Context Mode (ctx_execute), conector de Drive, Python, Playwright (control visual del artefacto). Correspondía `solidworks-diseno-jerarquico` para la codificación: se siguió el árbol de `memoria-inicial/organizacion-cad-10.03-10.04.md` sin cargar la skill.
