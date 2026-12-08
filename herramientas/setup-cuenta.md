# Setup estándar de la cuenta (plugins, skills, conectores)

**Relevado:** 7 dic 2026, desde la cuenta de claude.ai (lo activado en la cuenta llega a chat, celular, Cowork, Claude Code en cada PC y sesiones en la nube).
**Por qué importa:** cada skill activa suma su descripción a la lista que Claude recibe al empezar cada sesión. Hoy hay **312 skills** activas, unos 106 000 caracteres de descripciones. Desactivando los plugins que no se usan se quitan **180 skills** (54 % de esa lista).

## 1. Conectores (se quedan todos)
| Conector | Para qué |
|---|---|
| Google Drive | Bibliografía, CAD exportado, datos de RISA |
| Notion | Tablero del equipo (Proyecto > Subproyecto > Tarea) |
| OpenAlex | Verificar papers y DOI |
| Wolfram | Cálculo simbólico y verificación numérica |
| Context7 | Documentación al día de librerías (Python, API de SolidWorks) |
| Claude Academy | Cursos de Anthropic (opcional) |

## 2. Skills de Anthropic incluidas (se quedan)
`docx`, `xlsx`, `pptx`, `pdf`, `docs`, `deep-research`, `skill-creator`, `mcp-builder`, `web-artifacts-builder`, `artifact-emulator`, `doc-coauthoring`, `built-in-browser`, `chrome-browser`, `computer-use`, `video-making`, `canvas-design`, `theme-factory`, `algorithmic-art`, `internal-comms`, `brand-guidelines`, `slack-gif-creator`, `morning`, `import-memory`. Son las del producto; no se desactivan una por una.

## 3. Plugins: qué hace cada uno y qué hacer
| Plugin | Qué hace | Decisión |
|---|---|---|
| `ideastatica` | Automatiza IDEA StatiCa Connection por su API | **Quedar** |
| `caveman` (completo, 21 skills) | Respuestas cortas + herramientas de ahorro de tokens | **Quedar** |
| `caveman` (copia "Talk like caveman. Short words…", id `a4b36886…`) | Duplicado | **Desactivar** |
| Notion (`b2be6e33…`) | Skills de Notion + servidor MCP | **Quedar** |
| pdf-viewer (`aab3308b…`) | Ver, anotar, completar y firmar PDF | **Quedar** |
| claude-md-management | Mantener los `CLAUDE.md` | **Quedar** |
| code-review, commit-commands, code-simplifier, feature-dev | Flujo de git y revisión de código (scripts, macros, herramientas) | **Quedar** |
| GitHub (`8cc1afaf…`) | Servidor MCP oficial de GitHub: issues, PR, repos | **Quedar** (permite abrir PR sin `gh`) |
| frontend-design | Diseño de páginas y artefactos | **Quedar** |
| project-artifact | Página de estado de un proyecto | **Quedar** |
| claude-for-manufacturing (`45112ff2…`) | Planta: NCR, causa raíz/CAPA, estudios de alternativas, cotizaciones | **Quedar** (útil para producción y fabricación) |
| data | Análisis, gráficos, estadística | **Quedar** |
| engineering (2 copias) | Arquitectura de software, standups, incidentes | **Quedar una**, desactivar la copia |
| operations | Procedimientos, runbooks, riesgos, proveedores | Opcional; **quedar** si se documentan procesos |
| session-report, receipts | Informes de uso de Claude Code | Opcional |
| cowork-plugin-management | Crear y adaptar plugins | **Quedar** (lo usamos para `ingenieria`) |
| equity-research, investment-banking, private-equity, financial-advisors, market-researcher | Finanzas e inversiones | **Desactivar** |
| sales, apollo, marketing, customer-support, legal, product-management | Ventas, marketing, soporte, legales, producto | **Desactivar** |
| finance (2 copias), brand-voice (2), enterprise-search (2), design (2) | Contabilidad, marca, búsqueda corporativa, diseño UX | **Desactivar** |
| productivity | Tareas y memoria propias | **Desactivar** (se superpone con el repo y la memoria) |
| code-modernization | Migrar código legado | **Desactivar** |

## 4. Plugins a agregar
| Plugin | Marketplace |
|---|---|
| `ingenieria` | `ingenieria-mecanica-ot/ingenieria` |
| `context-mode` | `mksglu/context-mode` |
| `i-have-adhd` | `ayghri/i-have-adhd` |
| `ponytail` | `DietrichGebert/ponytail` |

Pasos en `herramientas/instalar-entorno.md`.

## 5. En cada PC (Claude Code local)
Revisar con `claude plugin list` y `claude mcp list`. En la PC principal hay rastros de `claude-mem` (`~/.claude-mem`), Serena (`~/.serena`), Codex y Copilot. Lo instalado solo en la PC no llega a la nube ni a otra PC: lo que tenga que estar en todos lados se activa en la cuenta.

## Limpieza ejecutada — 7 dic 2026

Quitados de la cuenta (pedido del responsable: borrar lo que no sirve para el trabajo):
Apollo.io, Brand Voice (×2), caveman (akramsystems, duplicado), Claude for Financial Advisors, Claude for Manufacturing, code-modernization, code-simplifier, Customer Support, Data, Design (×2), Engineering (×2), Enterprise Search (×2), equity-research, feature-dev, Finance (×2), frontend-design, investment-banking, Legal, market-researcher, Marketing, Notion (plugin), Operations, private-equity, Product Management, Productivity, project-artifact, receipts, Sales, session-report.

Conectores conservados (se destildaron en cada diálogo de "Quitar"): Google Drive, Notion, OpenAlex, Wolfram, Context7, Claude Academy, GitHub.

Agregados: context-mode, i-have-adhd, ponytail (aviso de claude.ai: ejecutan código local sin pedir permiso en sesiones de la PC).

Quedan: caveman (completo), context-mode, i-have-adhd, ponytail, IDEA StatiCa, PDF Viewer, commit-commands, code-review, claude-md-management.
Falta: `ingenieria` (después del merge del PR, agregar el marketplace `ingenieria-mecanica-ot/ingenieria`).
