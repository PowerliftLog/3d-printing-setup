"""Layer-by-layer "floating island" check for an STL before you slice it.

Slices the part every layer height (default 0.2 mm) in the orientation it will print
(Z up, bottom on the bed) and flags any area in a layer that has nothing under it in the
layer below. Catches the classic CAD mistake where a feature looks attached in the
viewer but actually starts in mid-air (and prints as spaghetti).

It allows a normal overhang: anything within `--overhang` mm (default 0.4 = one line
width, about a 63 degree overhang at 0.2 mm layers) of the layer below counts as supported.
Bridges and steep overhangs will still be reported; read the list, decide which are
intended bridges, and fix the rest.

Usage:
    python layer_check.py part.stl [--layer 0.2] [--overhang 0.4] [--min-area 0.5]

Needs: pip install trimesh shapely rtree networkx
"""
import argparse
import sys

import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely.ops import unary_union


def layer_polys(mesh, z):
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None:
        return None
    planar, _ = sec.to_2D(to_2D=np.eye(4))
    polys = [p for p in planar.polygons_full if p.is_valid and p.area > 0]
    return unary_union(polys) if polys else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stl")
    ap.add_argument("--layer", type=float, default=0.2)
    ap.add_argument("--overhang", type=float, default=0.4)
    ap.add_argument("--min-area", type=float, default=0.5, help="ignore islands smaller than this (mm^2)")
    a = ap.parse_args()

    m = trimesh.load(a.stl, force="mesh")
    print(f"{a.stl}: watertight={m.is_watertight} bodies={m.body_count} "
          f"size={np.round(m.extents, 2).tolist()} mm")
    problems = 0
    if m.body_count != 1:
        print(f"WARNING: {m.body_count} separate bodies (should be 1)")
        problems += 1
    z0, z1 = m.bounds[:, 2]
    zs = np.arange(z0 + a.layer / 2, z1, a.layer)
    prev = None
    for z in zs:
        cur = layer_polys(m, z)
        if cur is None:
            prev = Polygon() if prev is not None else None  # an air gap still counts as 'nothing below'
            continue
        if prev is not None:
            unsupported = cur.difference(prev.buffer(a.overhang))
            parts = getattr(unsupported, "geoms", [unsupported])
            for p in parts:
                if p.area >= a.min_area:
                    problems += 1
                    c = p.centroid
                    print(f"  z={z:6.2f}  unsupported {p.area:7.2f} mm^2 at x={c.x:7.2f} y={c.y:7.2f}")
        prev = cur
    if problems:
        print(f"{problems} unsupported region(s). Intended bridges are fine; anything else will print in mid-air.")
        sys.exit(1)
    print("OK: every layer sits on the one below.")


if __name__ == "__main__":
    main()
