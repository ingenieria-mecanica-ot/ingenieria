---
name: lectura-normas
description: Buscar, leer y citar normas, manuales y libros técnicos de la bibliografía de la oficina (Google Drive 02 - Bibliografía Técnica, .md Docling + PDF + CATALOGO.md). Usar antes de aplicar o citar cualquier cláusula, tabla, ecuación o valor normativo, y cuando haga falta un dato de material o de diseño de una norma.
---

# Lectura de normas y bibliografía

Fuente: `.claude/rules/normas-de-trabajo.md` §3 y §13.

## Regla principal
Nunca se cita algo que no se haya leído en esta sesión. Antes de aplicar una cláusula, se abre y se lee el texto. Si una norma necesaria no está, se pide: no se reconstruye de memoria.

## Dónde buscar
Estado: el acceso por Drive con catálogo está **en piloto** (normas §0). Si el catálogo todavía no existe, buscar el documento por nombre en la carpeta y decir que el catálogo falta.
1. **Catálogo:** `CATALOGO.md` en la raíz de `02 - Bibliografía Técnica` (Drive): qué documento hay, su edición y dónde está su .md.
2. **Texto:** el .md (Docling), con el conector de Google Drive. El conector no lee entero un .md muy grande: si se corta, buscar dentro o pedir la parte.
3. **Verificación:** si una tabla o ecuación del .md aparece rota, cotejar con la página del PDF original.
4. Respaldo versionado: repo `ingenieria-mecanica-ot/biblioteca`, solo a demanda (no se agrega por defecto a un proyecto).
5. Claude Code local: `G:\Mi unidad\02 - Bibliografía Técnica`.

La bibliografía personal (`FedeAllegri79/biblioteca-personal`) no se mezcla con la de trabajo.

## Cómo citar
Norma + edición + cláusula/tabla/ecuación/figura, más una cita textual breve si ayuda. Ejemplo: "IRAM-IAS U 500-503:2012, tabla 1: F-24, Rm 340–470 MPa para 3–100 mm". Para papers: DOI + ubicación exacta + cita textual. Las fuentes secundarias se rotulan como tales. En memorias, `\cite{}` con la clave de Zotero (Better BibTeX exporta `referencias.bib` al repo).

## Uso de las normas
- Solo las indispensables, más las que aportan datos (IRAM, aceros). Antes que sumar normas, a lo sumo un manual.
- No mezclar normas en una verificación: una rige y otra va como control, rotulada.
- Interpretaciones: se discuten con el responsable antes de aplicarlas y quedan en `DECISIONES.md`.
- Extrapolaciones declaradas. "No encontrado" es un veredicto válido.

## Si el documento no está en el catálogo
Decirlo, pedir el PDF y anotarlo como pendiente. Un documento nuevo entra en dos versiones: PDF y .md de Docling, y se agrega al catálogo (lo hace el proceso local del responsable).
