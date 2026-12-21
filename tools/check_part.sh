#!/usr/bin/env bash
# Check an exported STL against its part spec before it goes to Bambu Studio.
# Usage: tools/check_part.sh part.stl spec.json
# spec.json: copy tools/spec_template.json next to the part as <part>.spec.json and fill in the
# bounding box (X Y Z mm, as exported). Optional keys: "expected_genus" (number of through-openings),
# "expected_holes" + "expected_hole_spacing" (round Z through-holes in a flat plate only).
# The spec must give a real bounding box and body count; no READY without them (exit 2: nothing was checked).
# Gate (exit 1 if any fails): topology, closed, one body, dimensions, genus, holes, spacing.
# Advisory only: self_intersections and minimum_thickness. In mesh-repair-mcp 0.5.0 they
# false-fail or return "unknown" on good printed parts (tested on real printed parts, Dec 2026).
# Read-only: never writes the STL. Uses mesh-repair-mcp 0.5.0 (pinned) through uvx.
set -uo pipefail
[ $# -eq 2 ] || { echo "usage: $0 part.stl spec.json" >&2; exit 2; }
out=$(uvx --python 3.12 --from mesh-repair-mcp==0.5.0 mesh-repair check --json --contract "$2" "$1" 2>/dev/null)
[ -n "$out" ] || { echo "FAILED: mesh-repair gave no output (is uv installed?)" >&2; exit 2; }
python3 - "$out" "$2" <<'PY'
import json, sys
def stop(msg):
    print("FAILED: not checked, " + msg); sys.exit(2)
try: r = json.loads(sys.argv[1])
except ValueError: stop("mesh-repair output was not readable")
if not isinstance(r, dict): stop("mesh-repair output was not readable")
if r.get("status") == "error": stop(str(r.get("error", "mesh-repair reported an error")))
try: spec = json.load(open(sys.argv[2]))
except (OSError, ValueError) as e: stop(f"cannot read the spec: {e}")
if not isinstance(spec, dict): stop("the spec is not a JSON object")
num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0
dims = spec.get("expected_dimensions")
if not (isinstance(dims, list) and len(dims) == 3 and all(map(num, dims))):
    stop("the spec needs expected_dimensions [X, Y, Z] in mm")
if not num(spec.get("expected_components")): stop("the spec needs expected_components (usually 1)")
checks = r.get("checks") or {}
missing = [n for n in ("topology", "closed", "components", "dimensions") if n not in checks]
if missing: stop("no result for " + ", ".join(missing))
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
