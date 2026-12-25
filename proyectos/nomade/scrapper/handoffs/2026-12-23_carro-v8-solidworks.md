# Handoff 23 dic 2026: carro V8 en SolidWorks y plugin solidworks-estructural

**CONTIENE SUPUESTOS A VERIFICAR:** S-CR1 a S-CR4.

## Estado
- V8 armada en Pistones y Tensores. Sin choques; ejes sobre RISA V15 (V14 con los 18 nudos de D-CR10). Peso: 9116,0 y 9211,5 kg, sin contar motores ni ejes comprados, que no tienen material asignado. Jerarquía por componentes y 2 motorreductores (D-CR13): árbol en `carro/ARBOL-CAD.md`, nombres anteriores y nuevos en `carro/mapa-nombres-jerarquia.csv`. La testera Libre (z = −750) conserva los agujeros del eje y la rueda DRS 200 - A50, hasta definir las ruedas.
- Los 48 errores de la V7 están resueltos en geometría o definidos (D-CR12). No es una verificación por cálculo: la V8 no sirve todavía para fabricar.
- Plugin 0.1.0 con las reglas al día: en la rama principal (PR 50).
- Propiedades cargadas en piezas y conjuntos: proyecto, subconjunto y cantidades. Donde la cantidad cambia entre versiones, la propiedad dice las dos ("Pistones: 1 / Tensores: 3").
- RISA V15 (V14 con los 18 nudos nuevos): uso máximo 0,653 en Pistones y 0,871 en Tensores; ninguna barra pasa de 1. El V14 vuelto a correr reproduce los reportes de Drive.

## Dónde está
- **CAD V8, copia de trabajo:** Drive `10.04-Carro Redler\V_Actual\10.04 - Carro Redler.SLDASM` (23 dic; la anterior quedó en `V7`), con Pistones y Tensores como configuraciones, y los STEP en la misma carpeta. Las copias de `C:\ingenieria\carro-v8` (DESKTOP) y OneDrive `6_Laurus\SOLIDWORKS\carro-v8` no se actualizan solas.
- Medidas, controles y capturas: rama `claude/project-thread-2avns4`, `proyectos/nomade/scrapper/carro/auditoria-v7/`. No fusionar esa rama: duplica las reglas del plugin.
- Planilla de nudos para RISA: archivos del proyecto, `scrapper/carro/v8/nudos-risa-testera-2336.xlsx`.
- Visor de uniones: `artefactos/carro-cartelas-v7/`, https://claude.ai/artifact/7ALU4QcismAoj78JRFVcTQ
- RISA V15, corrido el 23 dic con los 18 nudos en su altura nueva: Drive `10.04-Carro Redler\RISA` (`Redler_V15 - Piston` y `- Tensores`, .r3d y .txt) y `carro/datos-v15/`. El uso máximo casi no cambia.

## Falta
1. Decidir si se corrige el perfil de la testera en RISA. En el modelo, la testera figura como tubo 160×160×4,8; el cajón real es de 180 × 231 mm.
2. En otro hilo, no en el del CAD (Fede, 23 dic 20:50 ART): calcular con esa corrida placas de brida, cartelas, nervios y cordones.
3. Definir el cordón entre alma y ala de la testera.
4. Decidir si se colocan las tapas de los tubos.
5. Bulones de las bridas sin modelar; sin planos ni DXF.
