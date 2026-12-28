# ingenieria

Repo de trabajo de la oficina técnica (`ingenieria-mecanica-ot`).

- **Manual de uso (empezar acá):** `CONTRIBUTING.md`
- **Normas de trabajo:** `.claude/rules/normas-de-trabajo.md`
- **Plugin `ingenieria`:** `plugin/` (skills y reglas para usar Claude igual en todos lados)
- **Plantillas:** `plantillas/`
- **Proyectos:** `proyectos/laurus`, `proyectos/nomade`, `proyectos/arien`

## Instalar el plugin en claude.ai
1. claude.ai → Customize → Plugins → Add → Add marketplace.
2. Repositorio: `ingenieria-mecanica-ot/ingenieria`.
3. Instalar el plugin `ingenieria`. Queda en la cuenta: chat, Cowork y Claude Code (se sincroniza solo).

## Cambiar una regla
Editar `.claude/rules/normas-de-trabajo.md`, agregar una fila al registro de cambios (§16), actualizar el resumen en `plugin/hooks/reglas-sesion.md` y `plugin/skills/normas-de-trabajo/SKILL.md` si corresponde, subir la versión en `plugin/.claude-plugin/plugin.json` y abrir un PR.
