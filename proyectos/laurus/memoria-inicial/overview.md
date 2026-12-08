---
name: overview
description: Invernadero Laurus / GrowthStructure — specs, objetivos, restricciones y estado de estructura, simulación, chiller y Pump Box
origen: copia fiel de /projects/019e6bbd…/overview.md del proyecto clásico "Laurus Fede" (última actualización 1 oct 2026)
aliases: [Invernadero Laurus, GrowthStructure, Laurus]
---
- [stated] Fede is a mechanical/structural engineer working on Invernadero Laurus, a large-scale controlled-environment agriculture project: a vertical hydroponic lettuce greenhouse in Hilo, Hawaiʻi
- [stated] The broader mechanical/structural work is tracked under the name GrowthStructure
- [stated] Facility: 81 towers × 90 plants = 7,290 plants total, under a double-layer TPU film cover on a 16×8×3m metal structure
- [stated] Facility volumes/areas: 650 m³ volume, 128 m² floor, ~300 m² cover
- [stated] Core objective — dimension climate control equipment loads (cooling, dehumidification, heating) as pure thermodynamic outputs, without referencing specific machines
- [stated] Core objective — design and validate the structural system, including custom fabricated nodes ("horquillas," L-unions, structural connections)
- [stated] Core objective — build a rigorous, traceable simulation model (migrating from MATLAB toward Python) anchored in peer-reviewed literature and physical first principles
- [stated] Success criteria: every parameter traceable to a cited source (full DOI, exact location, verbatim quote), all assumptions explicitly declared, outputs serving equipment dimensioning without premature equipment selection

## Constraints
- [stated] Hilo climate: high humidity (~80%), mean annual air temp ~23°C, municipal water ~21–24°C
- [stated] Non-hermetic, ventilated enclosure; no CO₂ injection (ventilation is the renewal source)
- [stated] Independent irrigation water circuit (18°C target) and air-side dehumidification circuits
- [stated] TPU optical properties remain a significant uncertainty — FTIR measurement of the actual film is the recommended path to resolution
- [stated] Structural fabrication and sourcing operate in an Argentine market context

## Current state — structural fabrication (horquilla / L-union nodes)
- [stated] ~592 L-union nodes require two stiffening ribs each (~2,300+ structural welds total) — a critical manufacturing bottleneck with a single machine and operator in training
- [stated] Estructura íntegramente de aluminio 6005-T5 (una sola pieza en 6061-T6); lo único de acero son los bulones comprados (corrige un registro previo de nodos en acero 1010)
- [stated] Laurus es un producto para vender: objetivo que cumpla las normas pertinentes de EE.UU., Europa y resto del mundo
- [stated] Uniones: abulonadas con placas/L de aluminio y soldadas por láser con aporte; se verifican con un programa MATLAB que procesa el STEP de la estructura y los resultados de RISA 3D aplicando ADM 2020
- [stated] Evaluando pasar a fundición piezas pequeñas que hoy llevan soldadura
- [stated] Process for the nodes: laser cutting + bending + hot-dip galvanizing (ISO 1461)
- [stated] El proyecto está pasando a producción (sep 2026): se generan archivos SAT (ACIS) para la máquina de corte láser; los perfiles (p. ej. de las cámaras laterales) se manejan como configuraciones de una pieza de SolidWorks, con la sección en la propiedad "Description" (nombre real de la propiedad, no "Descripcion") y las cantidades tomadas del BOM del ensamble maestro; la exportación quedó automatizada con un macro VBA que funcionó correctamente
- [stated] La actualización de planos y regeneración de PDFs entregables también quedó automatizada con otro macro VBA (recursivo por carpetas); los archivos del proyecto viven en una unidad compartida de Google Drive con estructura numerada por módulos y marcos (p. ej. 00.03-Side Modules > 00.03.01 - A Side Module > 00.03.01.02 - H Frame), con un plano (.SLDDRW) por configuración y su PDF en la misma carpeta
- [stated] Galvanizing constraints confirmed: galvanize after all welding/bending; clean weld spatter before the bath; design ribs/gussets as open sections to allow zinc flow and avoid explosion risk at 450°C
- [stated] Galvanic compatibility of zinc-coated steel against 6005-T6 aluminum confirmed acceptable; nylon/EPDM washers recommended at contact interfaces
- [stated] For the ~2,300-weld problem: structural blind rivets proposed as the primary alternative (holes cut in the same laser program, zero marginal drilling cost); rivet-bonding hybrid for higher-demand nodes; folded bracket (eliminating ribs entirely) as a design-level alternative — verification pending wall thickness and design load data
- [stated] Próximo paso (sep 2026): sacar la BOM de perfilería de aluminio desde el ensamble maestro (con peso, largo y cantidad) para luego optimizar la carga en pallets del container de envío

## Current state — simulation model
- [stated] Two-pass simulation structure established: Pass A (unlimited capacity, no economics) generates load duration curves; Pass B (fixed capacity with economics) generates OPEX and meaningful out-of-band hours
- [stated] Missing condensation term in the vapor balance identified (Stanghellini §3.4.4, eq. 3.4.18–3.4.22)
- [stated] Existing MATLAB model condemned as structurally flawed: mixed nomenclature, hardcoded values, τ=0.77 applied uniformly across all 8,760 hours (likely incorrect), no coherent crop-condition analysis — rebuild underway

## Current state — chiller selection
- [stated] P99 load: ~6.1 kW electrical, ~25.5 kW thermal
- [stated] Candidate models from Argentine supplier (Alfaliq HTI series): HTI-7.5A and HTI-10AD
- [stated] Sensitivity analysis across the 21–28°C inlet temperature band recommended before finalizing

## Current state — sistema de bombeo (Pump Box)
- [stated] Se compró y llegó la electrobomba centrífuga Elektrim LE 200 (sep 2026) para el sistema de bombeo; está en diseño la "Pump Box", el gabinete que contiene todo el sistema de bombeo, buscando reproducir en CAD los componentes comprados lo más fiel posible (el fabricante no responde pedidos de modelos 3D)
- [stated] Se compraron varias electroválvulas Hunter PGV-100G-B (globo, 1") para el circuito hidráulico del sistema de bombeo
- [stated] Como stand-in CAD de la bomba, descargó el modelo 3D oficial de la Ebara CMA 2.00 M (gemela dimensional de la LE 200: mismas bocas G1¼"×1", 1,5 kW, monorodete) y la considera una muy buena aproximación
- [stated] Para la válvula optó por modelarla por código a partir del DXF oficial de Hunter (lámina de instalación con la silueta del producto), tras descartar los stand-ins oficiales de otras marcas; los fabricantes de válvulas de riego de 1" no publican 3D de ingeniería
- [stated] La cañería del circuito hidráulico de la Pump Box es de PPR por termofusión; Fede mantiene los accesorios (tees, codos y tubo macho con inserto roscado metálico) como piezas de SolidWorks parametrizadas por tablas de diseño en Excel con las configuraciones del catálogo del fabricante

## On the horizon
- [stated] Close the structural blind rivet verification (requires wall thickness and design load data for the L-union ribs)
- [stated] Obtain formal galvanizing quotes with full project weight
- [stated] Finalize chiller selection after running Pass B simulation with both fixed capacities
- [stated] Resolve TPU LWIR optical properties — ε, τ_LW, ρ_LW — ideally via FTIR measurement of the actual supplier film
- [stated] Complete Python migration of the simulation model; Phase 0 decision gate on GreenLight 2.0 (Wageningen, pip-installable) as a platform to evaluate
- [stated] Validate K_CO₂ for lettuce — no direct Michaelis-Menten source found; flagged as open
- [stated] Investigate QR-code + WebGL 3D viewer system for assembly tracking (Speckle identified as highest result-to-effort option for the SolidWorks pipeline)
- [stated] Locate or build a simplified STEP envelope model for the StepperOnline F6D250-48GU-18S/6GU200K DC gear motor
- [stated] Planea empezar simulaciones CFD en OpenFOAM (barridos paramétricos, transitorios, con radiación) y evalúa comprar un servidor Linux físico en Argentina para eso (sep 2026: por ahora solo opción física, no alquiler)
