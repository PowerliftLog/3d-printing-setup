# 3D Printing Setup Guide: design, slice, calibrate, repeat

This is the setup I use to design my own parts and get them printing right, written up so you can copy whatever is useful. It covers the printer and slicer settings, the CAD tools, how I calibrate a new filament, the design rules I learned the hard way, and how I use an AI assistant (Claude Code; Codex or ChatGPT work too) to do most of the modeling and checking.

Everything here was tested on my machine, a Bambu Lab A1. **If you have a different printer, read section 10 first:** the tools, design rules and calibration method all carry over, but the profile files and my calibration numbers don't.

**What's in this folder**

| Path | What it is |
|---|---|
| `SETUP_GUIDE.md` | This guide |
| `profiles/` | Bambu Studio profiles (printer, filament, process) as JSON |
| `tools/` | Small helper scripts: mesh cleanup, pre-slice checks, profile flattener, stress comparison (`tools/fea/`) |
| `profiles/README.md` | Which profile file is which |
| `ai/` | Rules template, skills and plug-in configs for Claude Code, Codex or ChatGPT (see `ai/README.md`) |

---

## 1. The short version

1. **Design in code** (OpenSCAD for simple parts, build123d for smooth filleted parts). Every dimension is a named number, so a fit change is a one-line edit.
2. **Print a fit coupon before the real part**: a small cut-down section that tests only the fit, in 2 or 3 sizes.
3. **Check the STL before slicing**: one solid body, watertight, right size, nothing floating in mid-air.
4. **Slice in Bambu Studio** with known-good presets, then double-check the sliced file uses the right printer, plate and filament.
5. **Calibrate each new filament once** (pressure advance, temperature, flow) and write the numbers down.
6. **Keep notes**: one folder per project with a `HANDOFF.md` that records what you tried, what fit, and what's next.

---

## 2. Install list (checked December 2026)

| Tool | Get it | Notes |
|---|---|---|
| **Bambu Studio** (slicer) | https://bambulab.com/en/download/studio | 2.9.1 is current. Newer versions have more built-in calibration tests than the one I used; check the Calibration tab |
| **OpenSCAD** (code CAD) | https://openscad.org/downloads | Get the **2026.11 release candidate or a nightly snapshot**, not the old 2021.01 stable (no Manifold, very slow). Mac: `brew install --cask openscad@snapshot` |
| **BOSL2** (OpenSCAD library) | https://github.com/BelfrySCAD/BOSL2 | Unzip into `Documents/OpenSCAD/libraries/` (Linux: `~/.local/share/OpenSCAD/libraries/`) and rename the folder to exactly `BOSL2` |
| **Python 3.12+** and **uv** | https://docs.astral.sh/uv/getting-started/installation/ | Mac: `brew install uv` or `curl -LsSf https://astral.sh/uv/install.sh \| sh`. Windows: `winget install --id=astral-sh.uv -e` |
| **build123d** (Python CAD) | https://build123d.readthedocs.io | `pip install build123d` in its own virtual environment (section 7.2). Latest is 0.15, needs Python 3.12+ |
| **VS Code + OCP CAD Viewer** | VS Code Marketplace, "OCP CAD Viewer" | Live 3D preview of build123d parts. The extension has a "Quickstart build123d" button |
| **ScanRuler** | https://scanruler.com | Runs in the browser, nothing to install |
| **Codex** (optional, AI assistant) | https://developers.openai.com/codex | Comes with ChatGPT paid plans. CLI, VS Code extension or desktop app |
| **Claude Code** (optional, AI assistant) | https://code.claude.com/docs/en/setup | Needs a paid Claude plan. Mac: `curl -fsSL https://claude.ai/install.sh \| bash`. Windows PowerShell: `irm https://claude.ai/install.ps1 \| iex`. There's also a desktop app if you'd rather not use a terminal |

---

## 3. Hardware and materials

- **Printer:** Bambu Lab A1, single color (no AMS).
- **Nozzle:** 0.4 mm **hardened steel**. You need hardened steel for carbon-fiber (CF) or glass-filled filaments; they wear out a stock stainless nozzle quickly. For plain PLA/PETG the stock nozzle is fine.
- **Plate:** Textured PEI, always. Slicing for the wrong plate type (Cool Plate) once caused a failed print, so I make Textured PEI the default everywhere.
- **Filaments I use:**
  - **eSUN PLA+** for prototypes and fit coupons. Cheap, easy, forgiving.
  - **Bambu Lab PETG-CF** for final functional parts. Stiff, tough, matte finish, handles heat better than PLA. Needs a hardened nozzle, a dry spool and a little care (section 6).
- **Glue stick** (any washable PVP school glue stick) on the textured plate for PETG. It's a *release* layer: PETG can bond so hard to PEI that it pulls chunks out of the plate.
- **Filament dryer / dry box.** Wet PETG strings no matter what you do in the slicer.
- **Calipers.** Cheap digital calipers are fine. They pay for themselves on the first fit part. Before I had them I was guessing from a ruler and it cost several reprints.

---

## 4. Slicer: Bambu Studio presets

### 4.1 The presets

| Preset | Used for | Key settings |
|---|---|---|
| Printer: **Bambu Lab A1 0.4 nozzle - Hardened Steel** | Everything | A user copy of Bambu's "Bambu Lab A1 0.4 nozzle" with Nozzle type = Hardened steel (the only difference). File: `profiles/machine_A1_hardened.json` |
| Filament: **Bambu PETG-CF @BBL A1 0.4** | Final PETG-CF parts | 255 °C, plate 70 °C, flow ratio 0.95, pressure advance K 0.025, fan 5-40 %, max volumetric speed 9 mm³/s. File: `profiles/filament_Bambu_PETG-CF_A1.json` |
| Filament: **eSUN PLA+ @BBL A1** | Prototypes, coupons | 220 °C, plate 65 °C, flow 0.98. File: `profiles/filament_eSUN_PLAplus_A1.json` |
| Process: **0.20mm Standard @BBL A1** (textured) | PLA+ parts | Bambu's stock 0.20 mm profile, Textured PEI. File: `profiles/process_A1_020_textured.json` |
| Process: **0.20mm Standard @BBL A1 - PETG-CF Fine** | All PETG-CF parts | Strength and precision over speed (table below). File: `profiles/process_A1_020_textured_petgcf_fine.json` |
| Process: **0.20mm Standard @BBL A1 - Brim** | Only if a part curls | Standard plus a 5 mm outer brim and a slower first layer (30 / 50 mm/s). File: `profiles/process_A1_020_textured_brim.json` |

### 4.2 "PETG-CF Fine": what I changed from Bambu's stock 0.20 mm profile

The goal was the strongest, most accurate part, and I don't care how long it takes.

| Setting | Stock | Fine | Why |
|---|---|---|---|
| Wall loops | 2 | **4** | Walls carry most of a part's strength |
| Top / bottom shell layers | 5 / 3 | **5 / 5** | Stronger, flatter bottoms |
| Sparse infill | 15 % grid | **40 % gyroid** | Strong in every direction; gyroid lines never cross on one layer, so the nozzle doesn't drag through PETG |
| Infill/wall overlap | 15 % | **25 %** | Better bond between infill and walls |
| Outer / inner wall speed | 200 / 300 mm/s | **60 / 80** | Precision; thin features bond and cool |
| Sparse / solid infill speed | 270 / 250 | **80 / 80** | Better layer fusion, stays under the melt limit |
| Top surface speed | 200 | **60** | Cleaner tops |
| Gap infill speed | 250 | **60** | Matches the slow walls |
| First layer walls / infill | 50 / 105 | **30 / 60** | Small features grip the plate |
| Acceleration (default / inner / outer / top) | 6000 / same / 5000 / 2000 | **3000 / 3000 / 1500 / 1500** | Less ringing and overshoot |
| Travel speed | 700 | **300** | Gentler on thin features |
| Avoid crossing walls | off | **on** | Nozzle goes around holes instead of over them: far fewer strings |
| Brim | auto | **none** | See the brim rule below |

Left at stock on purpose: 0.20 mm layers, classic wall generator, seam aligned, arc fitting on, elephant-foot compensation 0.075, ironing off, no XY compensation. My fits are tuned with these, and changing them shifts dimensions.

### 4.3 Using the profile files

- The JSONs in `profiles/` are **flattened** Bambu profiles (every inherited value written out). They work directly with the Bambu Studio **command-line** slicer. `tools/resolve_profile.py` is how I made them from Bambu's system profiles.
- In the **Bambu Studio app**, the easiest route is to create the presets by hand: pick the Bambu system preset, change the values in the tables above, and "Save as" a user preset. Use the JSONs as the reference for exact values. Importing a flattened JSON into the app can work, but it's version-sensitive, so building the preset yourself is more reliable.
- Your pressure advance K and flow ratio come from **your** calibration, not mine.

### 4.4 Slicer habits that saved me trouble

- **No brims by default, especially with PETG.** A brim on a PETG part fuses to the part and leaves a rough edge. Add one only after a part has actually curled or lifted off the plate.
- **Load the STL into a new project, not an old sliced `.3mf`.** Opening an old project file (especially one made by the command line) can flip the app back to "Default Filament / Default Setting / PLA" and even overwrite your saved defaults when you quit.
- **Check the sliced file every time.** After slicing, confirm the printer is the hardened-steel preset, the plate is Textured PEI, and the filament matches the spool actually loaded. A 10-second check beats a ruined print. (My AI assistant does this check for me by reading the sliced G-code header.)
- **Set the app's defaults** so a new project opens as your printer + your usual filament + Textured PEI. Edit Bambu Studio's settings only while the app is closed; it rewrites its config when it quits.
- **Pressure advance on the A1:** the printer uses the K value stored for the filament slot on the printer, not the value in the slice. (The K in my filament JSON is just a reference; the number that matters is the one saved on the printer.) Save your calibrated K as a named profile on the printer (Device tab, filament slot, edit) and turn **off** "Flow Dynamics Calibration" in the print dialog so it doesn't overwrite it.
- **Print one part as a fit check before a full plate**, and don't put two small detailed parts on one plate if quality matters (more travel = more strings).

---

## 5. Calibrating a new filament

Do this once per new filament type (and again if you change nozzles). It takes about 1.5 hours of printing. Always use a dried spool.

Two terms: **pressure advance (K)** makes the printer push a little extra plastic as it speeds up and a little less as it slows down, so corners and line ends aren't blobby or thin. **Flow ratio** scales how much plastic comes out overall.

| # | Test | How | What to look for |
|---|---|---|---|
| 1 | **Pressure advance (K)** | Bambu Studio > Calibration > Flow Dynamics. Auto failed twice on my A1 with PETG-CF, so I used **Manual, PA Line**, K 0 to 0.05, step 0.005 | Lines with no bulge or gap where the speed changes. Mine: 0.02-0.03 looked even, picked **0.025**. Save it on the printer as a named K profile |
| 2 | **Temperature tower** | My older Studio version had no built-in temperature tower, so I modeled one (6 blocks of 10 mm, 265 down to 240 °C, each with a bridge and a 45° overhang) and changed the temperature per block with Studio's per-layer custom G-code | Coolest block with crisp overhangs, flat bridges and no strings, that won't split when you snap it. Mine: 250-255 clean, 240-245 stringy, 260+ curled. Picked **255 °C** (Bambu's stock) |
| 3 | **Flow rate, coarse** | Calibration > Flow Rate > Manual > Coarse | Smoothest top surface: no gaps (under) and no ridges (over). Run a fingertip over them. Mine: the "0" block, so flow stayed **0.95** |
| 4 | **Retraction** | Skipped: the tower showed no stringing at the chosen temperature with stock 0.8 mm | Only run it if real parts string after drying |
| 5 | **20 mm check cube** | Slice a plain 20 mm cube with your real profiles | Sharp corners (bulging corners = pressure advance off), 20 mm on a ruler or calipers, flat top with no gaps, no elephant foot, won't delaminate when you squeeze it with pliers |

Things I deliberately skipped: max volumetric speed (Bambu's 9 mm³/s for PETG-CF is conservative), VFA and the fine flow pass. Add them only if something above looks wrong.

**Final PETG-CF numbers on my machine** (0.4 hardened, Bambu PETG-CF): 255 °C, Textured PEI 70 °C + glue stick, flow 0.95, K 0.025, retraction 0.8 mm.

---

## 6. PETG-CF tips

1. **Keep it dry.** Dry each new spool (65 °C, 8-12 h) and print from a dry box. Signs it's wet: popping at the nozzle, fuzzy surface, stringing that gets worse during a long print.
2. **Design for it.** No single-line walls or webs: make every wall at least **0.85 mm** (two 0.42 mm lines). Single 0.4-0.5 mm lines grip the plate poorly, snap easily, and get dragged by the nozzle. PLA+ forgives thin lines; PETG-CF does not. If a part needs thin features in PLA+, keep separate PLA+ and PETG-CF files.
3. **Stringing** comes mostly from travel moves: turn on *avoid crossing walls*, keep *wipe on retract* on. If strings remain after drying, try 250 °C, then a retraction test (0.6-1.6 mm; don't go long with PETG, it jams).
4. **Cooling:** Bambu's 5-40 % fan is right. More fan weakens layer bonding.
5. **Removal:** let the plate cool completely, then flex it.
6. **Cleanup:** a heat gun on low, a few inches away, takes off fine whiskers. A deburring tool or hobby knife cleans small holes.
7. **Nozzle:** 0.4 hardened is fine for detailed parts. A 0.6 hardened nozzle is worth having for big CF parts (faster, stronger, fewer clogs).
8. **Fits tuned in PLA+ usually carry over to PETG-CF**, but always print one fit check first.

---

## 7. CAD tools

All free. I run them on a Mac; everything here also runs on Windows and Linux.

### 7.1 OpenSCAD (code CAD, simple parts)

- Use the 2026.11 release candidate or a nightly snapshot (section 2). They render with the **Manifold** backend by default, which turns minutes into seconds. (On the command line, `--backend=manifold` makes sure.)
- Great for prismatic parts, patterns (honeycombs, grids, ribs), and anything driven by a few parameters.
- **BOSL2 library** (github.com/BelfrySCAD/BOSL2): real rounded and chamfered edges (`cuboid(..., rounding=)`, `cyl(..., chamfer2=)`), attachments, threads. Clone it into your OpenSCAD libraries folder and `include <BOSL2/std.scad>`.
- **Gotcha:** recent OpenSCAD can leave vertices a few microns apart, which Bambu Studio reports as "non-manifold edges". Export as `.off` and run `tools/clean_stl.py part.off part.stl`.

### 7.2 build123d (Python code CAD, refined parts)

- Python library on a real CAD kernel (OpenCascade), so it does **true fillets, chamfers and drafts**, and reads/writes **STEP**. Use it when a part needs smooth, finished-looking shapes, or when you start from someone else's STEP file.
- Install in its own virtual environment (Python 3.12+):
  ```
  python3 -m venv ~/.venvs/3d
  ~/.venvs/3d/bin/pip install build123d trimesh manifold3d shapely rtree networkx scipy
  ```
  Don't install **cadquery** into the same environment as build123d 0.13 or newer: they need different versions of the same CAD kernel and one breaks the other. (I'm pinned on build123d 0.12 for exactly that reason. If you start fresh with only build123d, use the latest.)
- **Export STLs with `Mesher`**, not `export_stl` (in 0.12, `export_stl` can leave gaps where fillets meet):
  ```python
  from build123d import Mesher, export_step
  m = Mesher(); m.add_shape(part, linear_deflection=0.01, angular_deflection=0.1); m.write("part.stl")
  export_step(part, "part.step")
  ```
- **Live preview:** VS Code + the "OCP CAD Viewer" extension (`pip install ocp_vscode`), then `from ocp_vscode import show; show(part)`.
- **bd_warehouse** add-on: printable threads, fasteners, bearings. Gotcha: the thread's core cylinder must overlap the thread by 0.01 mm, or the union silently drops the core. Check the volume.

### 7.3 ScanRuler (STL to STEP, in the browser)

- scanruler.com, by CNC Kitchen. Free, open source, runs locally in your browser (nothing uploaded).
- Turns an STL into a real CAD solid with exact planes, cylinders and cones. In my tests the result was within about 0.001 mm of the mesh and hole diameters came out exact.
- **Use it to measure a reference design**: download someone's STL, convert, read the exact hole sizes, widths and angles, then build your own part from real numbers. Also handy for adding a STEP file to a model you publish, so others can remix it.
- Not great on organic/sculpted models; fillets come out as many small faces.
- Steps: STL to CAD tab, open the file, units Millimetres, Find faces, Build solid, Save STEP.

### 7.4 Checks before slicing (`tools/`)

| Script | What it does |
|---|---|
| `clean_stl.py in.off out.stl` | Merges near-duplicate vertices from OpenSCAD exports and confirms watertight, 1 body, clean edges |
| `layer_check.py part.stl` | Slices the part every 0.2 mm and flags anything that starts in mid-air. Caught a cover where the whole grid was floating above a solid cone, which looked fine in the viewer |
| `check_part.sh part.stl part.spec.json` | Pass/fail gate: closed, one body, bounding box matches the spec (copy `spec_template.json` and fill in X Y Z). Needs `uv` installed |
| `resolve_profile.py` | Flattens a Bambu system profile into one JSON for the command-line slicer (expands Bambu's "include" G-code templates; without that, start G-code comes out generic and wrong) |

Run the Python scripts with the virtual environment from 7.2, e.g. `~/.venvs/3d/bin/python tools/layer_check.py part.stl`. `resolve_profile.py` usage: `python tools/resolve_profile.py process "0.20mm Standard @BBL A1" out.json` (it looks for Bambu Studio's profile folder in the Mac locations).

Rule of thumb: **every part must be watertight with exactly 1 body** before it goes to the slicer.

### 7.5 Other things worth knowing

- **Blender** (free) renders nice pictures for publishing a model.
- **mesh2cad** (on PyPI): turns a *simple* flat bracket or plate STL back into an editable script with named dimensions. It failed on everything with curves or fillets; use ScanRuler for those.
- **Stress comparison** (`tools/fea/`): `fea_example.py part_a.stl part_b.stl` fixes the bottom of each part, pushes sideways on the top, and prints how far it bends and the peak stress, so you can see which version is stiffer and where it's weakest. About 1-2 minutes per part. It's for comparing designs, not a pass/fail strength rating (no layer-bond, impact or fatigue model). Needs `pip install numpy scipy numba vtk`. `voxel_fea.py` run by itself checks the solver against textbook beam theory.

---

## 8. Design rules I learned

**Fit and tolerances**
- **Printed holes come out small.** Plan for it and test. A tapered hole is extra sensitive: a tiny diameter change moves how deep something seats by a lot.
- **Clearances don't scale.** Don't test a fit on a 25 % scale model; print a full-size cut-down section instead.
- **Fit coupons:** print 2-3 small test pieces of only the fitting feature, each a little different (for example a slot at 0.05 / 0.10 / 0.15 mm clearance), numbered with raised dots or notches so you can tell them apart. Pick the winner, lock that number, then print the full part. My sliding lid came out best at **0.10 mm** play per side; my first guess (0.2-0.4) was far too loose.
- **Crush ribs** for press fits: a few small ribs (0.15-0.30 mm tall) inside a sleeve with a lead-in chamfer. They squash to fit and hold much better than a plain tight bore, and they forgive small size errors. For a slip-on cover, rib height 0.20 mm was "snug, won't fall off"; 0.15 was a little loose.
- **Measure, don't guess.** When asking someone to measure a part, show them a picture with the exact points labeled A, B, C, D. It removes all the "which edge did you mean?" back and forth.
- After **three failed fit rounds, stop and take a real measurement** instead of iterating blind.

**Printability**
- **Orient for the bed**: put the big flat face down; print boxes and covers upside down (top face on the plate) so there are no bridges.
- **Holes on their side sag at the top.** Make horizontal screw holes and counterbores **teardrop or pointed-roof** shaped so they print without support.
- **No floating islands**: every feature has to connect to something on the layer below (run `layer_check.py`).
- **Keep raised details joined to the surface.** Lettering or logos isolated by grooves turn into tiny first-layer islands that peel off.
- **Minimum wall 0.85 mm** for PETG-CF (two lines on a 0.4 nozzle).
- **Flexing clips crack.** Snap tabs that flex every time you put the part on crack after a few cycles. A clamp screw (with a slit so it actually pinches) or a hook that latches once lasted much better.
- **Removable inserts:** a snug insert is hard to get out. Easy trick: turn the box over and tap the bottom.

**Workflow**
- Name every important dimension at the top of the file. Mark guesses as guesses until a coupon confirms them.
- Keep each version in its own folder (v1, v2, ...). Never overwrite a version that printed well.
- Back up a profile before changing it.
- Make your own designs rather than copying commercial products; measuring a reference for fit is fine.

---

## 9. Using an AI assistant (Claude, Codex or ChatGPT)

I use **Claude Code** with my 3D printing folder. It writes and edits the OpenSCAD / build123d code, renders pictures for me to review, runs the checks above, and slices or loads parts into Bambu Studio for me to look at. **I always press Print myself.** Everything in this section works the same with **OpenAI Codex**, and most of it with plain ChatGPT. Setup files for each are in `ai/` (see `ai/README.md`).

**Which one to use**

| Tool | What it can do | Setup |
|---|---|---|
| **Claude Code** (Anthropic, paid plan) | Works directly in your folder: edits files, runs OpenSCAD/Python/slicer, renders, checks | Rules in `CLAUDE.md`, skills in `.claude/skills/`, plug-ins in `.mcp.json` |
| **Codex** (OpenAI, included with ChatGPT paid plans) | Same idea: an agent that works in your folder and runs commands | Rules in `AGENTS.md`, skills in `.agents/skills/`, plug-ins in `~/.codex/config.toml` |
| **ChatGPT or Claude in the browser/app** | Can't touch your files or run tools. It writes the OpenSCAD/Python code and you paste it in, run it, and send back screenshots and measurements | Make a Project, paste `ai/AGENTS_TEMPLATE.md` into its instructions, and upload `SETUP_GUIDE.md` as a project file |

To share one rules file between Claude Code and Codex: keep the rules in `AGENTS.md`, and make `CLAUDE.md` a one-line file that says `@AGENTS.md`.

**Folder layout**
```
3D Printing/
  AGENTS.md          <- rules for the whole workspace (Codex reads it; CLAUDE.md points to it)
  CLAUDE.md          <- one line: @AGENTS.md
  profiles/          <- shared slicer profiles
  tools/             <- shared scripts
  calibration/       <- filament calibration notes + test files
  my_part/
    HANDOFF.md       <- this project's status, decisions, measurements, next steps, log
    my_part.scad / my_part.py
    stl/ renders/ coupons/
```

**What makes it work**
- **A top-level rules file** holds the standing rules: printer and nozzle, which presets to use, "no brims", "never press Print", "ask before loading a print", "check the sliced profile". A starter version is `ai/AGENTS_TEMPLATE.md`. Edit it for your printer.
- **One `HANDOFF.md` per project.** Every session reads it first and adds to its log before stopping. That way a new chat picks up exactly where the last one ended: which coupon won, what you measured, what's next. (This matters even more with ChatGPT in the browser: paste the HANDOFF at the start of a new chat.)
- **Show, then ask.** For every new version, the assistant renders it and runs the checks, and you look before anything gets printed.
- **Give it real numbers.** Caliper readings, photos of the fit, and "too tight / too loose / perfect" for each coupon get you to a good part in 2-3 rounds.
- **Lock decisions.** When a fit or setting is final, say so and have it written in the HANDOFF as locked, so later sessions don't "improve" it.
- **Plug-ins (MCP servers)** give the assistant extra tools: [build123d-mcp](https://github.com/pzfreo/build123d-mcp) lets it build, measure and render build123d parts step by step, and `mesh-repair-mcp` (on PyPI) checks and repairs meshes. Ready-made configs: `ai/mcp/claude.mcp.json` and `ai/mcp/codex.config.toml`. Both run through `uv`.
- **Skills** are instruction packs the assistant loads when a task matches. `ai/skills/` has four for the build123d loop (model, edit, repair, drawing) and six engineering ones: design-for-manufacturing review, FDM printability on a STEP, tolerance stack-up for fit chains, quick FEA, bolt/pin sizing and material selection. Claude Code and Codex use the same skill format; copy the folders where `ai/README.md` says.

A good first prompt for a new part: *"New project: a [what it is] that fits [what it attaches to]. Here are my measurements, with a photo: A = ..., B = .... Make a folder and HANDOFF.md, model it in OpenSCAD, render it, and make three fit coupons at -0.1 / 0 / +0.1 mm on the critical width."*

---

## 10. Using a different printer

My profiles are for a Bambu Lab A1. Most of this guide still applies to any FDM printer. Here's what carries over and what you redo.

**Carries over unchanged**
- All the CAD tools and helper scripts (section 7). They don't care what printer you have.
- The design rules (section 8): fit coupons, crush ribs, teardrop holes, minimum 0.85 mm walls in CF, no floating islands.
- The calibration *method* (section 5): pressure advance, temperature tower, flow rate, check cube, in that order.
- The *ideas* behind "PETG-CF Fine" (section 4.2): more walls, gyroid infill, slow outer walls, lower acceleration, avoid crossing walls, no brim. Apply the same changes to your printer's stock 0.20 mm profile.

**Redo for your printer**
- **Profiles:** don't import my JSON files for another printer. Start from your slicer's own preset for your printer and filament, then make the changes from the tables. My JSONs are only a reference for values.
- **Calibration numbers:** your K, flow ratio and temperature come from your own tests. Mine (K 0.025, flow 0.95, 255 °C) only fit my printer and spool.
- **Slicer:** Bambu printers use Bambu Studio. Prusa printers use PrusaSlicer. Most others (Creality, Elegoo, Anycubic, Voron, Qidi, Sovol, Flashforge and so on) work well in **OrcaSlicer**: free, with built-in calibration tests (temperature tower, flow, pressure advance, retraction, max volumetric speed), and the same setting names as Bambu Studio.
- **Pressure advance** goes by different names: *Pressure Advance* (Klipper, Bambu) or *Linear Advance* (Marlin, Prusa). Same idea.
- **Nozzle:** CF/GF filaments need a hardened nozzle on any printer.
- **Plate:** use whatever plate your printer has. The glue-stick release layer for PETG works on any PEI sheet.
- **Bambu-only notes** in section 4.4 (where the A1 stores K, Studio's config file) don't apply elsewhere.

---

## 11. Good references

- Bambu Lab filament guide: https://wiki.bambulab.com/en/general/filament-guide-material-table
- Prusa guide to composite (CF/GF) filaments: https://help.prusa3d.com/article/composite-materials-filled-with-carbon-kevlar-or-glass_167387
- OpenSCAD: https://openscad.org · BOSL2: https://github.com/BelfrySCAD/BOSL2
- build123d docs: https://build123d.readthedocs.io
- ScanRuler: https://scanruler.com (source: https://github.com/CNCKitchen/scanruler)
- Claude Code: https://claude.com/claude-code · Codex: https://developers.openai.com/codex
- OrcaSlicer (most non-Bambu printers): https://github.com/SoftFever/OrcaSlicer

---

## 12. Glossary

- **Watertight / manifold:** the mesh is a fully closed skin with no holes or doubled edges. Slicers need this to know what's inside the part.
- **Body:** one separate solid. A part should be exactly 1 body; 2 means something isn't connected.
- **Fit coupon:** a small, quick test print of just the feature that has to fit something, in a few sizes.
- **Crush ribs:** small bumps inside a hole or sleeve that squash a little to make a snug press fit.
- **Bridge:** a horizontal span printed in mid-air between two supports.
- **Elephant foot:** the first layer squishing out wider than the rest of the part.
- **Genus:** the number of through-holes in a part (a ring has 1).
- **STEP:** the standard CAD file format with exact geometry (STL is just triangles).

