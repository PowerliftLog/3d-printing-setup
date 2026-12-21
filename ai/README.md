# AI assistant files

Works with **Claude Code** and **OpenAI Codex**; ChatGPT or Claude in the browser can use the rules file too.

| File | Claude Code | Codex | ChatGPT / Claude web |
|---|---|---|---|
| `AGENTS_TEMPLATE.md` | Save as `AGENTS.md`, plus a `CLAUDE.md` with the line `@AGENTS.md` | Save as `AGENTS.md` in your printing folder | Paste into the Project's instructions |
| `skills/` | Copy the folders into `.claude/skills/` in your printing folder | Copy into `.agents/skills/` in your printing folder (or `~/.agents/skills/` for all projects) | Not used |
| `mcp/claude.mcp.json` | Rename to `.mcp.json` in your printing folder | - | - |
| `mcp/codex.config.toml` | - | Add to `~/.codex/config.toml` | - |

**Skills** are instruction folders (a `SKILL.md` plus scripts/references) the assistant loads when a task matches:
- `b123d-modeling`, `b123d-edit`, `b123d-repair`, `b123d-drawing`: the build / measure / render / export loop with the build123d MCP server (from github.com/pzfreo/build123d-mcp, Apache-2.0).
- `me-dfm-review` (design-for-manufacturing review), `me-agentscad-fdm-dfam` (FDM printability on a STEP), `me-tolerance-stackup` (fit chains), `me-quick-fea` (quick stress check on a STEP), `me-machine-element-sizing` (bolts, pins), `me-material-selection` (from github.com/BaratiLab/mechanical-engineering-skills, MIT). Use these for load-bearing or fit-critical parts, not simple covers.

Licenses for both skill sets are in `skills/`.
