"""FEM of the BoomJoiner as a solid part, with its mast holes of 5, 6 and 7 mm and, to compare, without them.

The shape comes from Quad_OE1EBG.FCStd and the loads from wind_fem.py (2 m antenna). For the
version without holes this script fills them.
Run: just fem

Axes: x along the boom, z along the mast and across the printed layers, origin in the middle of the part.
Both load sides are in balance, so the part needs no fixed point that would hide stress. The boom presses on the
spigots with a linear pressure field; the mast presses on the wall of its hole, on one side only."""
import logging
import os
import sys
import tempfile
import zipfile
from concurrent.futures import ProcessPoolExecutor

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(k, "1")                      # the variants run side by side
import gmsh
import numpy as np
import pyamg
import scipy.sparse
import skfem as fem
from skfem.helpers import ddot, sym_grad, trace, eye
import wind_fem

logging.getLogger("skfem").setLevel(logging.ERROR)
E, NU = wind_fem.E_PETG, 0.38
SEAT = wind_fem.SEAT
# hole diameter: place along the boom, as in scripts/build_quad.py, with 3.15 mm of plastic between and beside the holes
HOLES = {5: -9.15, 7: 0.0, 6: 9.65}
CASES = ("own weight", "50 km/h front", "50 km/h side")
FCSTD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Quad_OE1EBG.FCStd")


def mesh(holes, size=1.9, fine=0.8, bar=None):
    """Tetrahedra of the joiner from the FreeCAD file, or of a plain bar (l, b, h) for the check."""
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
    occ = gmsh.model.occ
    with tempfile.TemporaryDirectory() as t:
        if bar:
            occ.addBox(-bar[0] / 2, -bar[1] / 2, -bar[2] / 2, *bar)
        else:
            with zipfile.ZipFile(FCSTD) as z, open(t + "/j.brep", "wb") as f:
                f.write(z.read("BoomJoiner.Shape.brp"))
            occ.importShapes(t + "/j.brep")
        occ.synchronize()
        b = gmsh.model.getBoundingBox(-1, -1)
        occ.translate(occ.getEntities(3), *[-(b[i] + b[i + 3]) / 2 for i in range(3)])
        if bar and holes:
            occ.cut(occ.getEntities(3), [(3, occ.addCylinder(x, 0, -20, 0, 0, 40, d / 2)) for d, x in holes.items()])
        elif not bar and not holes:
            occ.fuse(occ.getEntities(3), [(3, occ.addCylinder(x, 0, -7.5, 0, 0, 15, d / 2)) for d, x in HOLES.items()])
            occ.removeAllDuplicates()
            assert len(occ.getEntities(3)) == 1
        occ.synchronize()
        volume = occ.getMass(3, occ.getEntities(3)[0][1])
        fld = gmsh.model.mesh.field
        tags = []
        # fine mesh around the holes and at the two shoulders where the spigots start
        for args in ([dict(XMin=-14, XMax=14, YMin=-5.5, YMax=5.5, ZMin=-9, ZMax=9)] if holes else []) + [
                dict(XMin=s * 15.3 - 1.2, XMax=s * 15.3 + 1.2, YMin=-9, YMax=9, ZMin=-9, ZMax=9) for s in (-1, 1)]:
            f = fld.add("Box"); tags.append(f)
            for k, v in dict(args, VIn=fine, VOut=size, Thickness=3).items():
                fld.setNumber(f, k, v)
        m = fld.add("Min"); fld.setNumbers(m, "FieldsList", tags); fld.setAsBackgroundMesh(m)
        for o in ("MeshSizeFromPoints", "MeshSizeFromCurvature", "MeshSizeExtendFromBoundary"):
            gmsh.option.setNumber("Mesh." + o, 0)
        gmsh.model.mesh.generate(3)
        _, xyz, _ = gmsh.model.mesh.getNodes(); ids = gmsh.model.mesh.getNodes()[0]
        tets = gmsh.model.mesh.getElementsByType(4)[1].reshape(-1, 4)
    gmsh.finalize()
    look = np.zeros(int(ids.max()) + 1, int); look[ids.astype(int)] = np.arange(len(ids))
    P, T = xyz.reshape(-1, 3), look[tets.astype(int)]
    used = np.unique(T); back = np.zeros(len(P), int); back[used] = np.arange(len(used))
    return fem.MeshTet(P[used].T, back[T].T), volume


class Solid:
    def __init__(self, m):
        self.m = m
        self.basis = fem.Basis(m, fem.ElementVector(fem.ElementTetP2()), intorder=3)
        lam, mu = E * NU / (1 + NU) / (1 - 2 * NU), E / 2 / (1 + NU)
        self.stress = lambda e: 2 * mu * e + lam * eye(trace(e), 3)
        self.K = fem.BilinearForm(lambda u, v, w: ddot(self.stress(sym_grad(u)), sym_grad(v))).assemble(self.basis)
        self.comp = np.zeros(self.K.shape[0], int)                  # direction of each unknown
        for k in range(3):
            self.comp[self.basis.get_dofs(elements=True).all([f"u^{k + 1}"])] = k

    def faces(self, test):
        """Boundary faces whose midpoint and outer normal pass the test."""
        f = self.m.boundary_facets()
        fb = fem.FacetBasis(self.m, fem.ElementTetP1(), facets=f, intorder=1)
        return fem.FacetBasis(self.m, self.basis.elem, facets=f[test(self.m.p[:, self.m.facets[:, f]].mean(1), fb.normals.value[:, :, 0])], intorder=4)

    def push(self, fb, field):
        return fem.LinearForm(lambda v, w: sum(t * c for t, c in zip(field(w.x, w.n), v.value if hasattr(v, "value") else v))).assemble(fb)

    def resultant(self, f):
        """Force and moment about the origin of a load vector."""
        x, F, M = self.basis.doflocs, np.zeros(3), np.zeros(3)
        for k in range(3):
            i = self.comp == k
            F[k] = f[i].sum(); M += np.cross(x[:, i].T, np.eye(3)[k]).T @ f[i]
        return np.r_[F, M]

    def balance(self, fields, target):
        """Mix the given load vectors so that their force and moment are the target."""
        A = np.array([self.resultant(f) for f in fields]).T
        c, *_ = np.linalg.lstsq(A, target, rcond=None)
        assert np.abs(A @ c - target).max() < 1e-6 * (1 + np.abs(target).max()), (A @ c, target)
        return sum(a * f for a, f in zip(c, fields))

    def linear(self, fb):
        """The six traction fields a + b x r on a set of faces."""
        out = []
        for e in np.eye(3):
            out.append(self.push(fb, lambda x, n, e=e: [e[k] + 0 * x[0] for k in range(3)]))
            out.append(self.push(fb, lambda x, n, e=e: [e[1] * x[2] - e[2] * x[1], e[2] * x[0] - e[0] * x[2], e[0] * x[1] - e[1] * x[0]]))
        return out

    def solve(self, f):
        """Multigrid with conjugate gradients. The loads are in balance, so the free body needs no support."""
        assert np.abs(self.resultant(f)).max() < 1e-5, self.resultant(f)
        if not hasattr(self, "grid"):
            x = self.basis.doflocs.T; n = np.arange(f.size)
            B = np.zeros((f.size, 6)); B[n, self.comp] = 1          # rigid shifts and turns
            for k in range(3):
                B[n, 3 + k] = np.cross(np.eye(3)[k], x)[n, self.comp]
            # very soft springs make the matrix regular; the loads are in balance, so they carry nothing
            self.K = self.K + scipy.sparse.diags(1e-7 * self.K.diagonal())
            self.grid = pyamg.smoothed_aggregation_solver(self.K.tocsr().tobsr((3, 3)), B=B, smooth="jacobi", strength=("symmetric", {"theta": 0.0}))
        left = []
        u = self.grid.solve(f, tol=1e-5, accel="cg", maxiter=300, residuals=left)
        res = np.linalg.norm(f - self.K @ u) / np.linalg.norm(f)
        assert res < 2e-5, f"no convergence: {res:.1e} after {len(left)} steps"
        return u

    def tensor(self, u):
        """Stress in the middle of each tetrahedron: positions and 3 x 3 tensors."""
        b = fem.Basis(self.m, self.basis.elem, quadrature=(np.full((3, 1), 0.25), np.array([1 / 6])))
        return b.global_coordinates().value[:, :, 0], np.asarray(self.stress(sym_grad(b.interpolate(u))))[:, :, :, 0]


def mises(s):
    d = s - np.eye(3)[:, :, None] * np.trace(s) / 3
    return np.sqrt(1.5 * (d**2).sum((0, 1)))


def spigots(solid, left, right):
    out = 0
    for side, load in ((-1, left), (1, right)):
        fb = solid.faces(lambda p, n: (p[0] * side > SEAT / 2) & (np.abs(n[0]) < 0.1) & ((np.abs(p[1]) > 4) | (np.abs(p[2]) > 4)))
        F, M = np.array(load[:3]), np.array(load[3:])
        out = out + solid.balance(solid.linear(fb), np.r_[F, M + np.cross([side * SEAT / 2, 0, 0], F)])
    return out


def support(solid, need, hole):
    """The mast (hole = diameter) or the socket of the mast adapter (None) takes the load `need`."""
    if hole is None:
        return solid.balance(solid.linear(solid.faces(lambda p, n: (np.abs(p[0]) < SEAT / 2) & (np.abs(n[0]) < 0.1))), need)
    x0 = HOLES[hole]
    fb = solid.faces(lambda p, n: (np.hypot(p[0] - x0, p[1]) < hole / 2 + 0.05) & (np.abs(n[2]) < 0.1))
    F, M = need[:3], need[3:] - np.cross([x0, 0, 0], need[:3])
    pos = lambda a: np.maximum(a, 0)
    fields = [solid.push(fb, lambda x, n: [0 * x[0], 0 * x[0], 1 + 0 * x[0]]),                      # weight, by friction
              solid.push(fb, lambda x, n: [-(x[1]), x[0] - x0, 0 * x[0]])]                          # turning, by friction
    # one-sided pressure against the wall (n points into the hole)
    d = np.array(F[:2]) / (np.hypot(*F[:2]) or 1)
    if np.hypot(*F[:2]) > 1e-9:
        fields.append(solid.push(fb, lambda x, n: [-n[k] * pos(-(n[0] * d[0] + n[1] * d[1])) if k < 2 else 0 * x[0] for k in range(3)]))
    t = np.array([M[1], -M[0]]) / (np.hypot(*M[:2]) or 1)
    fields.append(solid.push(fb, lambda x, n: [-n[k] * pos(-x[2] * (n[0] * t[0] + n[1] * t[1])) if k < 2 else 0 * x[0] for k in range(3)]))
    # small two-sided rest, because the pressure on facets is not exactly symmetric
    rest = [solid.push(fb, lambda x, n, e=e: [e[0] * n[0] * n[0], e[1] * n[1] * n[1], 0 * x[0]]) for e in np.eye(2)]
    rest += [solid.push(fb, lambda x, n, e=e: [e[0] * x[2] * n[0] * n[0], e[1] * x[2] * n[1] * n[1], 0 * x[0]]) for e in np.eye(2)]
    A = np.array([solid.resultant(f) for f in fields]).T
    c = np.linalg.lstsq(A, need, rcond=None)[0]
    f = sum(a * g for a, g in zip(c, fields))
    return f + solid.balance(rest + fields[:2], need - solid.resultant(f))


def check():
    """Plain bar of 15 x 15 mm and the same bar with a 7 mm hole in pure bending, against closed formulas."""
    M = 1000.0
    for hole in (None, 7):
        m, _ = mesh({7: 0.0} if hole else {}, bar=(80, 15, 15))
        s = Solid(m)
        f = sum(s.balance(s.linear(s.faces(lambda p, n, k=k: n[0] * k > 0.9)), np.array([0, 0, 0, 0, k * M, 0])) for k in (-1, 1))
        x, sig = s.tensor(s.solve(f))
        if hole:         # section through the hole: the mean bending stress must carry the moment
            near = np.abs(x[0]) < 0.6
            fit = np.sum(np.abs(sig[0, 0, near])) / np.sum(np.abs(x[2, near]))
            hand = M / ((15 - 7) * 15**3 / 12)
            print(f"check bar with 7 mm hole, net section: FEM {fit * 7.5:.2f} MPa  by hand {hand * 7.5:.2f} MPa")
            assert abs(fit / hand - 1) < 0.06
        else:
            near = np.abs(x[0]) < 15
            fit = np.sum(sig[0, 0, near] * x[2, near]) / np.sum(x[2, near]**2)
            print(f"check plain bar: FEM {abs(fit) * 7.5:.3f} MPa  by hand {M * 6 / 15**3:.3f} MPa")
            assert abs(abs(fit) * 7.5 / (M * 6 / 15**3) - 1) < 0.02


def variant(hole, size=2.4, fine=1.1):
    """All cases for one place of the mast: None = held by the adapter. A finer mesh of 1.9 and 0.8 mm gives up to 8 % more
    in the middle and next to the shoulders."""
    m, vol = mesh(HOLES if hole else {}, size, fine)
    s, fields = Solid(m), {}
    text = [f"\n{f'joiner with holes, mast in the {hole} mm hole' if hole else 'joiner without holes, held by the adapter'}: "
            f"{vol * wind_fem.D_PETG * 1e6:.1f} g solid, {m.nelements} tetrahedra"]
    for case in CASES:
        r = wind_fem.antenna("2m", case)[2]
        f = spigots(s, r["left"], r["right"])
        x, sig = s.tensor(s.solve(f + support(s, -s.resultant(f), hole)))
        v = mises(sig); mid = np.abs(x[0]) < 13.5
        # the inner corner at the shoulder is sharp, so its peak has no fixed value: leave out 0.5 mm around it
        root = np.abs(x[0]) > SEAT / 2 + 0.5
        fields[hole, case] = x, v
        text.append(f"  {case:14s} middle {v[mid].max():5.1f} MPa   spigots {v[root].max():5.1f} MPa   "
                    f"pull between layers, middle {sig[2, 2, mid].max():4.1f} MPa, anywhere {sig[2, 2].max():4.1f} MPa")
    return "\n".join(text), fields, m


def picture(path, fields, meshes):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    top = 10.0
    fig = plt.figure(figsize=(14, 6.4))
    cmap = plt.get_cmap("viridis")
    for i, hole in enumerate((None, 7)):
        m = meshes[hole]
        bf = m.boundary_facets()
        el = m.f2t[0, bf]
        for j, case in enumerate(("own weight", "50 km/h side")):
            v = fields[hole, case][1]
            # mean of the elements at each point, for smooth colors
            pt = np.bincount(m.t.ravel(), np.tile(v, 4)) / np.bincount(m.t.ravel())
            c = pt[m.facets[:, bf]].mean(0)
            ax = fig.add_subplot(2, 2, 2 * i + j + 1, projection="3d")
            tri = m.p[:, m.facets[:, bf]].transpose(2, 1, 0)
            ax.add_collection3d(Poly3DCollection(tri, facecolors=cmap(np.clip(c / top, 0, 1)), edgecolor="none", antialiased=False))
            ax.set_xlim(-56, 56); ax.set_ylim(-14, 14); ax.set_zlim(-14, 14); ax.set_box_aspect((112, 28, 28), zoom=1.25)
            ax.view_init(38, -62); ax.set_axis_off()
            x = fields[hole, case][0]
            ax.set_title(f"{'Without holes' if hole is None else 'With holes, mast in the 7 mm hole'}, {case}: middle {v[np.abs(x[0]) < 13.5].max():.1f} MPa", fontsize=12, y=0.93)
    fig.subplots_adjust(0, 0.12, 1, 0.97, 0, 0)
    bar = fig.colorbar(plt.cm.ScalarMappable(plt.Normalize(0, top), cmap), cax=fig.add_axes([0.3, 0.085, 0.4, 0.02]), orientation="horizontal")
    bar.set_label("von Mises stress in MPa, 2 m antenna. Printed PETG breaks at about 38 MPa along the layers and 19 MPa across them.")
    fig.savefig(path, dpi=130); plt.close(fig)


if __name__ == "__main__":
    fields, meshes = {}, {}
    with ProcessPoolExecutor(4) as pool:                 # one process per variant, about a minute
        jobs = {h: pool.submit(variant, h) for h in (7, None, 6, 5)}
        test = pool.submit(check)
        test.result()
        for h in (None, 5, 6, 7):
            text, f, meshes[h] = jobs[h].result()
            print(text); fields.update(f)
    if len(sys.argv) > 1:
        picture(sys.argv[1], fields, meshes)
