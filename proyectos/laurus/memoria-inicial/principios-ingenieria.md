---
name: principios-ingenieria
description: Principios de modelado y fabricación del Invernadero Laurus — estructura de la simulación, dimensionado, galvanizado, citas
origen: copia fiel de /projects/019e6bbd…/engineering-principles.md del proyecto clásico "Laurus Fede" (6 sep 2026)
---
- [stated] Simulation structure discipline: a dimensioning model must not apply operational control policies (e.g. "do nothing when outside band") during load calculation — that censors the peak load used for sizing; Pass A / Pass B separation is the structural fix
- [stated] MATLAB is a diagnostic contrast, not a truth oracle: the existing model has known structural flaws and is unvalidated against measured data, so porting it faithfully would certify known errors — physics layers must be rewritten from first principles, while I/O parsing may be ported faithfully
- [stated] The CO₂ constraint is not the binding ventilation driver: even 3–5 ACH sustains ~364–386 ppm without injection
- [stated] Humidity is the binding constraint: Hilo exterior air is wetter than interior (ΔW ≈ +10.5 g/kg), so ventilation adds latent load rather than relieving it
- [stated] Chiller sizing is driven by thermal capacity, not electrical consumption; catalog conditions must be adjusted for actual operating temperatures
- [stated] The irrigation water chiller is sized by pull-down load, not recirculation flow rate — a common calculation error explicitly identified and corrected
- [stated] COP is a simulation output, not a fixed input: it is a function of thermal lift, part-load ratio, and cycling behavior; seasonal metrics (SEER, SCOP, IPLV) emerge from the simulation
- [stated] Galvanizing sequence is non-negotiable: all welding and bending before the zinc bath; open sections only, for trapped-volume risk; spatter cleaned beforehand
- [stated] SolidWorks Sheet Metal: the flat pattern DXF is reference only — the provider's actual bend deduction controls final blank length; K=0.50 as initial value pending supplier calibration
- [stated] Every parameter requires a traceable citation (DOI, exact location, verbatim quote); extrapolations must be explicitly declared; "not found" is the correct verdict when no direct source exists

## Referencias y herramientas propias de Laurus (de ways-of-working.md)
- [stated] Simulation: MATLAB (current, being migrated); Python target stack — psychrolib, CoolProp, pvlib, ht, pydantic, SALib, uv, indeterminatebeam; GreenLight 2.0 under evaluation
- [stated] Climate data: ESP-r/EnergyPlus `.clm` format (Data2018.txt, 8760 hours, hour-local); TMY3 removed due to data quality concerns
- [stated] Structural references: EN 1993-1-8, CIDECT guides, DIN 6885-1 (keyways), DIN 6892 Method B
- [stated] Simulation standards: ANSI/AHRI 550/590, AHRI 210/240, EN 14511/14825, AHAM DH-1-2022, ASHRAE 90.1
- [stated] Key literature: van Henten (1994) canonical lettuce greenhouse growth model; Zhou et al. (2020, Photosynthetica); Bakker et al. (1995); Stanghellini; Zolnier et al. (ASAE 2004); López Mora et al. (Horticulturae 2024); Kreith & Bohn (thermodynamics/heat transfer)
- [stated] Supplier context: Argentine market for laser cutting, bending, and hot-dip galvanizing; Argentine chiller supplier todochiller.com (Alfaliq HTI series)
- [stated] 3D viewer / assembly tracking: Speckle (open source) is the leading candidate
- [stated] Citation management: Zotero MCP, at a rigorous DOI-level standard
