# Slicer profiles (Bambu Studio, Bambu Lab A1, 0.4 mm nozzle)

These are **flattened** Bambu Studio profiles: every inherited setting is written out, so the
Bambu Studio command-line slicer can use them directly. In the Bambu Studio app it's usually easier
to start from the matching Bambu system preset, change the values listed in SETUP_GUIDE.md, and
save it as your own preset. Use these files as the reference for exact values.

| File | Kind | Name in Bambu Studio | Notes |
|---|---|---|---|
| `machine_A1_hardened.json` | Printer | Bambu Lab A1 0.4 nozzle - Hardened Steel | Use with CF/GF filaments |
| `machine_A1.json` | Printer | Bambu Lab A1 0.4 nozzle (stock stainless) | Never use with CF filaments |
| `filament_Bambu_PETG-CF_A1.json` | Filament | Bambu PETG-CF @BBL A1 0.4 nozzle | 255 °C, flow 0.95, K 0.025 (my calibration) |
| `filament_eSUN_PLAplus_A1.json` | Filament | eSUN PLA+ @BBL A1 | 220 °C, flow 0.98 |
| `filament_PLA_basic_A1.json` | Filament | Bambu PLA Basic @BBL A1 | Stock |
| `process_A1_020_textured.json` | Process | 0.20mm Standard @BBL A1 | Textured PEI plate |
| `process_A1_020_textured_petgcf_fine.json` | Process | 0.20mm Standard @BBL A1 - PETG-CF Fine | 4 walls, 5/5 shells, 40 % gyroid, slow walls, avoid crossing walls, no brim, Textured PEI |
| `process_A1_020_textured_brim.json` | Process | 0.20mm Standard @BBL A1 - Brim | Only for parts that curl |

Command-line example (Mac; run it from the folder that contains `profiles/`. On Windows the slicer is `"C:\Program Files\Bambu Studio\bambu-studio.exe"`):

```
/Applications/BambuStudio.app/Contents/MacOS/BambuStudio \
  --load-settings "$PWD/profiles/machine_A1_hardened.json;$PWD/profiles/process_A1_020_textured_petgcf_fine.json" \
  --load-filaments "$PWD/profiles/filament_Bambu_PETG-CF_A1.json" \
  --slice 0 --export-3mf part_A1.gcode.3mf --outputdir "$PWD/out" part.stl
```

Use absolute paths for the settings files, and give `--export-3mf` a bare file name plus `--outputdir`.
Pressure advance (K) and flow ratio are from my spool and printer; calibrate your own.
