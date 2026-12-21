"""Compare how stiff two versions of a part are, using voxel_fea.py.

Example load case: the part sits with its bottom face fixed to something (z = bed level is
held still) and a sideways push is spread over its top. Prints how far the top moves and the
highest stress, so you can compare design A vs design B. Not a pass/fail strength rating:
no layer-bond, impact or fatigue model, and absolute numbers are estimates.

Usage:  python fea_example.py part_a.stl [part_b.stl ...] [--h 0.6] [--force 20]
Needs:  pip install numpy scipy numba vtk
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voxel_fea import voxelize, Model

ap = argparse.ArgumentParser()
ap.add_argument("stl", nargs="+")
ap.add_argument("--h", type=float, default=0.6, help="voxel size in mm (smaller = slower, finer)")
ap.add_argument("--force", type=float, default=20.0, help="sideways push in newtons (+X)")
ap.add_argument("--E", type=float, default=2400.0, help="stiffness in MPa (PLA ~2400-3500, PETG ~2000)")
a = ap.parse_args()

for path in a.stl:
    solid, org = voxelize(path, a.h)
    m = Model(solid, org, a.h, E=a.E)
    z = m.X[:, 2]
    fixed = np.repeat((z <= z.min() + 1e-6)[:, None], 3, 1)       # bottom face held
    top = z >= z.max() - 1e-6
    F = np.zeros((m.N, 3)); F[top, 0] = a.force / top.sum()          # push spread over the top
    u = m.solve(F, fixed)
    s1, szz = m.stress(u)
    print(f"{os.path.basename(path)}: {solid.sum()} voxels, top moves {u[top, 0].mean():.3f} mm, "
          f"peak stress ~{np.percentile(s1, 99.5):.1f} MPa, peak tension across layers ~{np.percentile(szz, 99.5):.1f} MPa")
