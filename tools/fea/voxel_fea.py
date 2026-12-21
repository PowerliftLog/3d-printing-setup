"""Small linear-elastic voxel FEA (8-node cubes, numpy/scipy/numba/vtk only, no extra installs).
Good for COMPARING designs and finding weak spots; absolute numbers are estimates: isotropic material,
solid infill, stair-stepped surfaces, stress read at element centres (surface peaks are under-read)."""
import numpy as np, numba as nb, vtk
from vtk.util.numpy_support import vtk_to_numpy

def voxelize(stl, h):
    r = vtk.vtkSTLReader(); r.SetFileName(stl); r.Update(); pd = r.GetOutput()
    b = np.array(pd.GetBounds()).reshape(3, 2)
    n = np.ceil((b[:, 1] - b[:, 0]) / h).astype(int) + 2
    # keep x = 0 on a cell boundary (slit/symmetry); z starts on the bed
    org = b[:, 0] - h * np.array([1, 1, 0]); n[0] = 2 * int(np.ceil(b[0].max() / h) + 1); org[0] = -n[0] / 2 * h
    st = vtk.vtkPolyDataToImageStencil(); st.SetInputData(pd); st.SetTolerance(0)
    st.SetOutputOrigin(*(org + h / 2)); st.SetOutputSpacing(h, h, h)
    st.SetOutputWholeExtent(0, n[0]-1, 0, n[1]-1, 0, n[2]-1)
    im = vtk.vtkImageData(); im.SetOrigin(*(org + h/2)); im.SetSpacing(h, h, h); im.SetDimensions(*map(int, n))
    im.AllocateScalars(vtk.VTK_UNSIGNED_CHAR, 1); im.GetPointData().GetScalars().Fill(1)
    s = vtk.vtkImageStencil(); s.SetInputData(im); s.SetStencilConnection(st.GetOutputPort())
    s.SetBackgroundValue(0); s.Update()
    a = vtk_to_numpy(s.GetOutput().GetPointData().GetScalars()).reshape(n[::-1]).transpose(2, 1, 0).astype(bool)
    from scipy.ndimage import label
    lab, k = label(a)
    if k > 1: a = lab == np.bincount(lab[lab > 0]).argmax()
    return a, org

C8 = np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]])
def Bmat(p, h):
    s = 2 * C8 - 1; d = np.empty((8, 3))
    for i in range(3):
        o = [j for j in range(3) if j != i]
        d[:, i] = s[:, i] * (1 + s[:, o[0]] * p[o[0]]) * (1 + s[:, o[1]] * p[o[1]]) / 8 * 2 / h
    B = np.zeros((6, 24))
    for a in range(8):
        x, y, z = d[a]; B[:, 3*a:3*a+3] = [[x,0,0],[0,y,0],[0,0,z],[y,x,0],[0,z,y],[z,0,x]]
    return B
def Dmat(E, nu):
    l, m = E*nu/((1+nu)*(1-2*nu)), E/(2*(1+nu)); D = np.zeros((6, 6)); D[:3, :3] = l
    D[range(3), range(3)] += 2*m; D[range(3, 6), range(3, 6)] = m; return D

@nb.njit(parallel=True, fastmath=True)
def matvec(Ke, ed, n2e, u, y):
    # node-wise gather, so threads never write the same entry
    for n in nb.prange(n2e.shape[0]):
        s0 = s1 = s2 = 0.0
        for c in range(8):
            e = n2e[n, c]
            if e < 0: continue
            for b in range(8):
                m = 3 * ed[e, b]
                for k in range(3):
                    v = u[m + k]; j = 3*b + k
                    s0 += Ke[3*c, j]*v; s1 += Ke[3*c+1, j]*v; s2 += Ke[3*c+2, j]*v
        y[3*n] = s0; y[3*n+1] = s1; y[3*n+2] = s2

class Model:
    def __init__(s, solid, org, h, E=2400., nu=0.38):
        s.h, s.E = h, E; ijk = np.argwhere(solid); s.cen = org + (ijk + .5) * h
        dim = np.array(solid.shape) + 1
        nid = lambda q: (q[..., 0]*dim[1] + q[..., 1])*dim[2] + q[..., 2]
        g = nid(ijk[:, None, :] + C8[None]); un, inv = np.unique(g, return_inverse=True)
        s.ed = inv.reshape(g.shape).astype(np.int64); s.N = len(un)
        q = np.stack([un // (dim[1]*dim[2]), un // dim[2] % dim[1], un % dim[2]], 1); s.X = org + q*h
        s.n2e = -np.ones((s.N, 8), np.int64)
        for c in range(8): s.n2e[s.ed[:, c], c] = np.arange(len(ijk))
        s.D = Dmat(E, nu); gp = 1/np.sqrt(3)
        s.Ke = sum(Bmat(np.array([a,b,c])*gp, h).T @ s.D @ Bmat(np.array([a,b,c])*gp, h)
                   for a in (-1,1) for b in (-1,1) for c in (-1,1)) * (h/2)**3
        s.diag = np.zeros((s.N, 3)); kd = np.diag(s.Ke).reshape(8, 3)
        for c in range(8): s.diag[s.n2e[:, c] >= 0] += kd[c]
    def solve(s, F, fixed, tol=1e-5, maxit=30000):
        free = (~fixed).astype(float).ravel(); F = F.ravel()*free; M = free/s.diag.ravel()
        u = np.zeros_like(F); r = F.copy(); z = M*r; p = z.copy(); rz = r@z; Ap = np.empty_like(F); f0 = np.linalg.norm(F)
        for it in range(maxit):
            matvec(s.Ke, s.ed, s.n2e, p, Ap); Ap *= free
            al = rz/(p@Ap); u += al*p; r -= al*Ap
            if np.linalg.norm(r) < tol*f0: break
            z = M*r; rn = r@z; p = z + rn/rz*p; rz = rn
        else: raise RuntimeError("CG did not converge")
        s.its = it; return u.reshape(-1, 3)
    def stress(s, u):
        sig = u[s.ed].reshape(-1, 24) @ (s.D @ Bmat(np.zeros(3), s.h)).T
        T = np.empty((len(sig), 3, 3)); xx,yy,zz,xy,yz,zx = sig.T
        T[:,0,0],T[:,1,1],T[:,2,2]=xx,yy,zz; T[:,0,1]=T[:,1,0]=xy; T[:,1,2]=T[:,2,1]=yz; T[:,0,2]=T[:,2,0]=zx
        return np.linalg.eigvalsh(T)[:, 2], zz      # max principal, tension across print layers

if __name__ == "__main__":   # check against beam theory: cantilever 40 x 6 x 3 mm, 10 N at the tip
    for h in (1.0, .6, .5):
        n = np.round(np.array([40, 6, 3])/h).astype(int); L, b, t = n*h
        m = Model(np.ones(n, bool), np.zeros(3), h, nu=0.0); F = np.zeros((m.N, 3)); tip = m.X[:, 0] > L-1e-6
        F[tip, 2] = -10/tip.sum(); fx = np.repeat((m.X[:, 0] < 1e-6)[:, None], 3, 1); u = m.solve(F, fx)
        print(f"h {h}: FEA tip {-u[tip,2].mean():.3f} mm, theory {10*L**3/(3*2400*b*t**3/12):.3f} mm, iters {m.its}")
