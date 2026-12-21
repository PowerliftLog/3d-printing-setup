# 3D printing workspace (rules for the AI assistant)

Copy this file to the top of your 3D printing folder and edit it for your setup:
- **Codex (OpenAI):** save it as `AGENTS.md`. Codex reads it automatically.
- **Claude Code:** also create `CLAUDE.md` containing the single line `@AGENTS.md` (Claude Code reads
  CLAUDE.md and that line pulls in AGENTS.md), so both tools share one rules file.
- **ChatGPT / Claude in a browser:** paste it into the project's instructions (see SETUP_GUIDE.md section 9).

## How projects are organized

- Each project gets its own folder with a `HANDOFF.md`: goal, current status, locked decisions,
  measurements, next steps, and a dated session log. Read it before working on that project and
  add to its log before stopping.
- When starting a new project, create its folder and HANDOFF.md and add a line to the table below.
- Keep every version in its own subfolder (v1/, v2/ ...). Never overwrite a version that printed well.

| Folder | What | Status |
|---|---|---|
| `example_part/` | (describe it) | (status) |

## Printer and hard rules

- Printer: <your printer>, <nozzle size + type>. Plate: <plate type> (always slice for it).
- Filaments: <filament 1> (<use>), <filament 2> (<use>). Calibrated values in `calibration/HANDOFF.md`.
- Process presets: <name> for normal parts, <name> for strong/precise parts.
- **No brims** unless a part has actually curled or lifted.
- **Never press Print.** Load and slice in the slicer; I start the print myself. Ask before loading
  anything, because the printer may be busy.
- **Load the STL into a new slicer project**, never an old sliced .3mf.
- **After slicing, check the profiles** (printer, nozzle type, plate type, filament matches the loaded
  spool) and tell me the result before I print.
- Minimum wall/web thickness: 0.85 mm for PETG / CF filaments (no single-line features).
- Designs are original. Measuring a reference part for fit is fine; copying a commercial product is not.

## Design workflow

- Model in OpenSCAD (simple/prismatic parts) or build123d (fillets, STEP in/out). Put every important
  dimension as a named variable at the top; mark guesses as `[guess]` until a coupon confirms them.
- Every exported STL must be watertight with exactly 1 body. Run `tools/layer_check.py` (no floating
  islands) and `tools/clean_stl.py` for OpenSCAD exports before slicing.
- For anything that has to fit another object: print 2-3 small fit coupons first (e.g. -0.25 / 0 / +0.25 mm
  on the critical dimension), numbered with dots or notches.
- Horizontal holes: teardrop or pointed roof so the top doesn't sag.
- Show, then ask: with each new version, render it, run the checks, and show me before I print.
- When you need me to measure something, show a render with the exact points labeled A, B, C...
- After three failed fit rounds, stop and ask me for a real measurement.
- When I say a design or setting is final, write it in HANDOFF.md as LOCKED and don't change it
  unless I ask.

## Tools

- OpenSCAD: <path or "on PATH">, Manifold backend.
- Python venv: <path> (build123d, trimesh, manifold3d, shapely). Export build123d STLs with `Mesher`.
- Slicer: <Bambu Studio / other>. Shared profiles in `profiles/`.
