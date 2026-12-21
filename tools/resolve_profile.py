# Usage: python resolve_profile.py <machine|filament|process> "<system preset name>" out.json
import json, sys, os
# Flatten a Bambu system profile: follow "inherits" and expand "include" templates
# (newer Studio keeps start/end/layer G-code in separate template files; skipping them
# leaves the generic fdm_machine_common G-code, e.g. "M109 S205", in the output).
R = os.path.expanduser("~/Library/Application Support/BambuStudio/system/BBL")
if not os.path.isdir(R):
    R = "/Applications/BambuStudio.app/Contents/Resources/profiles/BBL"
def load(kind, name):
    d = json.load(open(f"{R}/{kind}/{name}.json"))
    parent = d.get("inherits")
    base = load(kind, parent) if parent else {}
    for inc in d.get("include", []):
        t = json.load(open(f"{R}/{kind}/{inc}.json"))
        base.update({k: v for k, v in t.items() if k not in ("name", "instantiation")})
    base.update(d)  # the profile's own values win over its templates
    return base
kind, name, out = sys.argv[1:4]
d = load(kind, name)
for k in ("inherits", "include"):
    d.pop(k, None)
json.dump(d, open(out, "w"), indent=1)
print(out, "->", d.get("type"), d.get("filament_density") or d.get("printable_area") or d.get("layer_height"))
