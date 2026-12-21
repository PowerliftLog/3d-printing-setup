"""Clean an OpenSCAD export so slicers see no non-manifold edges.
Recent OpenSCAD (Manifold backend) can leave vertices a few microns apart; STL float32 + vertex
merging then makes 4-way edges (Bambu Studio: "Error: N non-manifold edges").
Usage: ~/.venvs/3d/bin/python tools/clean_stl.py in.off|in.stl out.stl
Export from OpenSCAD as .off for best results (indexed, no merge loss)."""
import sys, numpy as np, trimesh, manifold3d as mf
src, out = sys.argv[1], sys.argv[2]
m = trimesh.load(src, process=False, force='mesh')
M = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))
assert M.status() == mf.Error.NoError, M.status()
for tol in (0.005, 0.01, 0.02):
    g = M.simplify(tol).to_mesh()
    trimesh.Trimesh(g.vert_properties[:, :3], g.tri_verts, process=False).export(out)
    r = trimesh.load(out)
    _, c = np.unique(r.edges_sorted, axis=0, return_counts=True)
    if r.is_watertight and r.body_count == 1 and (c == 2).all():
        print(f"{out}: clean (tol {tol}), volume {M.volume():.1f} -> {r.volume:.1f}")
        sys.exit(0)
sys.exit(f"{out}: still not clean")
