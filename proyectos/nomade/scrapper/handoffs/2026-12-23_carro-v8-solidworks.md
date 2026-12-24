# Handoff 23 dic 2026: carro V8 en SolidWorks y plugin solidworks-estructural

**CONTIENE SUPUESTOS A VERIFICAR:** S-CR1 a S-CR4.

## Estado
- V8 armada en Pistones y Tensores. Sin choques; ejes sobre RISA V14 salvo 18 nudos corridos a propósito (D-CR10). Peso: 9155,6 y 9251,1 kg.
- Los 48 errores de la V7 están resueltos en geometría o definidos (D-CR12). No es una verificación por cálculo: la V8 no sirve todavía para fabricar.
- Plugin 0.1.0 con las reglas al día: en la rama principal (PR 50).
- Propiedades cargadas en piezas y conjuntos: proyecto, subconjunto y cantidades. Donde la cantidad cambia entre versiones, la propiedad dice las dos ("Pistones: 1 / Tensores: 3").
- RISA V15 (V14 con los 18 nudos nuevos): uso máximo 0,653 en Pistones y 0,871 en Tensores; ninguna barra pasa de 1. El V14 vuelto a correr reproduce los reportes de Drive.

## Dónde está
- PC DESKTOP: `C:\ingenieria\carro-v8\10.04 - Carro Redler.SLDASM`. Copia final en OneDrive `6_Laurus\SOLIDWORKS\carro-v8`: toma las variables de su propia carpeta y no depende de la PC. El soporte SKF comprado conserva un vínculo a su archivo original de Drive.
- STEP de Pistones (107 MB) y de Tensores (108 MB): en esa copia, `Archivos Exportados\STEP`. Coinciden con el ensamble en cantidad de sólidos y en volumen (0,011 %), sin contar los 5 motorreductores comprados, que salen como superficies igual que en la V7.
- RISA V15: modelos en `C:\ingenieria\risa-carro-v15`; reportes comprimidos y comparación contra V14 en `carro/datos-v15/`.
- Medidas, controles y capturas: rama `claude/project-thread-2avns4`, `proyectos/nomade/scrapper/carro/auditoria-v7/`.
- Planilla de nudos para RISA: archivos del proyecto, `scrapper/carro/v8/nudos-risa-testera-2336.xlsx`.
- Visor de uniones: `artefactos/carro-cartelas-v7/`, https://claude.ai/artifact/7ALU4QcismAoj78JRFVcTQ

## Falta
1. En RISA la testera figura como tubo 160×160×4,8; el cajón real es de 180 × 231 mm. La V15 no cambia esa sección.
2. En otro hilo, no en el del CAD (Fede, 23 dic 20:50 ART): calcular con la V15 placas de brida, cartelas, nervios y cordones.
3. Definir el cordón entre alma y ala de la testera.
4. Decidir si se colocan las tapas de los tubos.
