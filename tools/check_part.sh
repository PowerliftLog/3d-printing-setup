#!/usr/bin/env bash
# Check an exported STL against its part spec before it goes to Bambu Studio.
# Usage: tools/check_part.sh part.stl spec.json
# spec.json: copy tools/spec_template.json next to the part as <part>.spec.json and fill in the
# bounding box (X Y Z mm, as exported). Optional keys: "expected_genus" (number of through-openings),
# "expected_holes" + "expected_hole_spacing" (round Z through-holes in a flat plate only).
# Gate (exit 1 if any fails): topology, closed, one body, dimensions, genus, holes, spacing.
# Advisory only: self_intersections and minimum_thickness. In mesh-repair-mcp 0.5.0 they
# false-fail or return "unknown" on good printed parts (tested on real printed parts, Dec 2026).
# Read-only: never writes the STL. Uses mesh-repair-mcp 0.5.0 (pinned) through uvx.
set -uo pipefail
[ $# -eq 2 ] || { echo "usage: $0 part.stl spec.json" >&2; exit 2; }
out=$(uvx --python 3.12 --from mesh-repair-mcp==0.5.0 mesh-repair check --json --contract "$2" "$1" 2>/dev/null)
[ -n "$out" ] || { echo "mesh-repair failed (is uv installed?)" >&2; exit 2; }
python3 - "$out" <<'PY'
import json, sys
r = json.loads(sys.argv[1]); checks = r.get("checks", {})
advisory = {"self_intersections", "minimum_thickness", "surface_distance"}
bad = []
for name, c in checks.items():
    st = c.get("status")
    extra = ""
    if name == "dimensions": extra = f" expected {c.get('expected')} actual {[round(x,3) for x in c.get('actual',[])]}"
    tag = "advisory" if name in advisory else "gate"
    print(f"{st:8} {name} ({tag}){extra}")
    if tag == "gate" and st != "pass": bad.append(name)
t = r.get("topology", {})
print(f"bodies {t.get('num_components')}, genus {t.get('genus')}, faces {t.get('num_faces')}")
print("READY" if not bad else "FAILED: " + ", ".join(bad))
sys.exit(1 if bad else 0)
PY
