# Registro de uniones, dic 2026 (copia fiel)

Copia textual de tres archivos de memoria del proyecto clásico "Laurus Fede", exportada el 8 dic 2026. Cada línea es algo que Fede dijo o decidió.

## Memorias de uniones del puente (`areas/memorias-uniones-puente.md`)
- [stated] 7 dic 2026: para las memorias de uniones del puente, las cargas de RISA se toman solo de los datos que dejó en su Google Drive (no de otros archivos subidos al chat)

## Unión cinta–puente (`areas/union-cinta-puente.md`)
Apoyos de la cinta UPN 140 sobre el puente redler. Alias: unión cinta puente, apoyos de la cinta, U6.
- [stated] 4 dic 2026 (decisión): descartó la grapa (no lo convence por montaje y cantidad de piezas); retención al levantamiento en los 20 postes deslizantes con M20 10.9 sin pretensar en ovalado (opción R2); aprobó registrarlo como interpretación de ISO 5049-1 §6.2.2 (sin carga cíclica en servicio); par fijo en la punta del puente con M20 pretensado
- [stated] 4 dic 2026 (decisión): aprobó el criterio de fatiga clase B (barrida del carro) para la unión; pidió verificar todo por norma con memoria LaTeX y después, si es posible, verificar la unión en IDEA StatiCa
- [stated] Busca que las piezas chicas salgan de corte láser del tubo 120×120×6,35 del taller; el poste es sí o sí 80×80×6,35
- [stated] 7 dic 2026 (decisión): se mantienen las cubrejuntas en la unión poste–TS (descartó sacarlas y el poste 50×50)
- [stated] 7 dic 2026: no se vuelve a correr RISA para esta unión (sí IDEA); considera que el contacto alma–chapa vertical se reparte en toda la superficie; pide cerrar sin supuestos abiertos; subió datos de RISA a su Drive (carpeta "Datos RISA")

## Uniones carro–redler (`areas/uniones-carro-redler.md`)
J1/J2 con el fabricante del redler. Alias: unión carro redler, anclajes redler, regulación redler.
- [stated] 7 dic 2026: el fabricante del redler mandó una nueva propuesta de sujeción (STEP R01) para confirmarle; Fede quiere cerrar qué proponerle y después adaptarse a lo que respondan
- [stated] 7 dic 2026 (criterio): la regulación de altura del redler debe ser solo mecánica (nada hidráulico ni neumático), con la placa de 4 bulones y una placa con ranuras en arco ("sonrisa") o encastre por posición
- [stated] 7 dic 2026: el fabricante no va a verificar la flexión de su placa/lateral ni a informarla; la verifican ellos suponiendo F-24
- [stated] 7 dic 2026: la FEA y el contorno final de las cartelas del carro se hacen cuando tengan el STEP del carro diseñado en SolidWorks

## Automatización RISA → IDEA StatiCa (`areas/automatizacion-idea-risa.md`)
- [stated] Armando un flujo automatizado de diseño/verificación de nudos y conexiones con IDEA StatiCa + RISA-3D usando Claude Code en VS Code (nov 2026)
- [stated] Tiene la versión de prueba oficial de IDEA StatiCa (~15 días); si la prueba sale bien, se evaluará la compra del software
- [stated] Nov 2026: busca importar el modelo completo de RISA a Checkbot y diseñar/verificar las uniones ahí; para eso modela el puente en dos mitades unidas solo por larguero inferior y riel (luz 126 mm, nodos en las caras Y = ±63; columnas centrales de cada mitad sueltas)
- [stated] Nov 2026: la importación del modelo completo a Checkbot no le funcionó; decidió modelar a mano en IDEA Connection un nudo por tipo y cargarle las cargas de todos los nudos iguales para verificar
