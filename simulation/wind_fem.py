"""FEM of the whole antenna as a beam frame: own weight, then wind of 20 and 50 km/h from the front and the side.
The support reactions then go to a telescopic mast (large deflection). Run: just fem

Axes: x along the boom (0 = rear end), y across, z up along the mast. Units: N, mm, MPa.
The mast holds the antenna at the middle of the BoomJoiner. Each spreader is bent on its own: the wires
only pass their weight and wind to the spreader tips, half to each end. That is on the safe side.
Nothing here is measured. Dimensions follow scripts/build_quad.py; update both together."""
import sys
import numpy as np
from scipy.integrate import solve_bvp

RHO, G = 1.225e-12, 9810.0                     # air at sea level t/mm3, gravity mm/s2
E_PVC, E_PETG = 3000.0, 1900.0                 # MPa; PETG in the layers (Ultimaker datasheet: 1939)
D_PVC, D_PETG = 1.40e-9, 1.27e-9               # t/mm3
CD_ROUND, CD_SQUARE = 1.2, 2.0                 # no shielding between the elements
SEAT, SPIGOT_LEN, OFFSET, MARGIN = 30.6, 40.0, 13.9, 8.0
BOOM, SPREADER, WIRE_D, COAX_D = 15.5, 7.0, 2.5, 5.0
WIRE_M, COAX_M = 14e-9, 37e-9                  # t/mm: H05V-K 1 mm2, RG-58 size
CROSS_M, FEED_M, JOINER_M = 14.3e-6, 35e-6, 22e-6      # t, solid prints; feed box with lid and BNC
CROSS_A = dict(front=1600.0, side=34 * 30.0)   # mm2, seen from the front and from the side
FEED_A = 32 * 30.0
ANTENNAS = {"2m": dict(loops=(2135, 2037, 2009, 2009), planes=(19, 343, 607, 989), boom=(489, 489)),
            "70cm": dict(loops=(718, 669, 657, 657), planes=(19, 145, 222, 379), boom=(169, 199))}
# name: (mass t, distance of the mast from the boom axis mm, wind area front mm2, side mm2)
MOUNTS = {"holes in the joiner": (0.0, 0.0, 0.0, 0.0),
          "MastAdapterSmall": (14e-6, 14.1, 21 * 32.0, 21 * 30.0),
          "MastAdapter, 15 mm hole": (76e-6, 57.5, 25 * 110.0, 25 * 30.0),
          "MastAdapter, 20 mm hole": (76e-6, 82.5, 25 * 110.0, 25 * 30.0)}
CASES = {"own weight": (0, "front"), "20 km/h front": (20, "front"), "20 km/h side": (20, "side"),
         "50 km/h front": (50, "front"), "50 km/h side": (50, "side")}
DIRS = {"front": np.array([-1.0, 0, 0]), "side": np.array([0, 1.0, 0])}


def square(b, wall=None):
    """Area, I, J, section modulus of a square bar or tube."""
    a = b - 2 * wall if wall else 0
    i = (b**4 - a**4) / 12
    j = (b - wall)**3 * wall if wall else 0.141 * b**4
    return b * b - a * a, i, j, 2 * i / b


def tube(d, wall):
    a = d - 2 * wall
    i = np.pi / 64 * (d**4 - a**4)
    return np.pi / 4 * (d * d - a * a), i, 2 * i, 2 * i / d


class Frame:
    """Straight Euler-Bernoulli beam elements in 3D, six degrees of freedom per node."""

    def __init__(self):
        self.xyz, self.el = [], []

    def node(self, *p):
        p = np.array(p, float)
        for i, q in enumerate(self.xyz):
            if np.abs(p - q).max() < 1e-6:
                return i
        self.xyz.append(p)
        return len(self.xyz) - 1

    def beam(self, a, b, E, sec, n=1, tag=""):
        """Beam from point a to point b in n elements."""
        a, b = np.array(a, float), np.array(b, float)
        ids = [self.node(*(a + (b - a) * i / n)) for i in range(n + 1)]
        self.el += [(i, j, E, sec, tag) for i, j in zip(ids, ids[1:])]
        return ids

    def stiffness(self, i, j, E, sec):
        d = self.xyz[j] - self.xyz[i]
        L = np.linalg.norm(d)
        x = d / L
        up = np.array([0, 0, 1.0]) if abs(x[2]) < 0.9 else np.array([0, 1.0, 0])
        y = np.cross(up, x); y /= np.linalg.norm(y)
        T = np.kron(np.eye(4), np.array([x, y, np.cross(x, y)]))
        A, I, J, _ = sec
        k = np.zeros((12, 12))
        for p, s in ((0, E * A / L), (3, E / 2.7 * J / L)):
            k[p, p] = k[p + 6, p + 6] = s; k[p, p + 6] = k[p + 6, p] = -s
        a, b, c, e = 12 * E * I / L**3, 6 * E * I / L**2, 4 * E * I / L, 2 * E * I / L
        for v, r, s in ((1, 5, 1), (2, 4, -1)):
            q = [v, r, v + 6, r + 6]
            k[np.ix_(q, q)] += np.array([[a, s * b, -a, s * b], [s * b, c, -s * b, e], [-a, -s * b, a, -s * b], [s * b, e, -s * b, c]])
        return T, k

    def solve(self, F, fixed):
        n = 6 * len(self.xyz)
        K = np.zeros((n, n))
        parts = []
        for i, j, E, sec, _ in self.el:
            T, k = self.stiffness(i, j, E, sec)
            q = np.r_[6 * i:6 * i + 6, 6 * j:6 * j + 6]
            K[np.ix_(q, q)] += T.T @ k @ T
            parts.append((T, k, q))
        f = F.reshape(-1)
        fix = np.r_[6 * fixed:6 * fixed + 6]
        free = np.setdiff1d(np.arange(n), fix)
        u = np.zeros(n)
        u[free] = np.linalg.solve(K[np.ix_(free, free)], f[free])
        react = (K @ u - f)[fix]
        ends = [(T.T @ (k @ (T @ u[q]))) for T, k, q in parts]      # forces on the element ends, global axes
        return u.reshape(-1, 6), react, ends


def drag(p, q, d, cd, speed, wind):
    """Wind force on a slender member: only the speed component across the member counts."""
    t = (q - p) / np.linalg.norm(q - p)
    un = wind - (wind @ t) * t
    return 0.5 * RHO * speed**2 * cd * d * np.linalg.norm(q - p) * np.linalg.norm(un) * un


def antenna(band, case, boom_wall=1.5, spreader_wall=1.0, mount="holes in the joiner"):
    """Loads and deflections of one antenna in one case. Returns the frame, the displacements and a result dict."""
    kmh, wd = CASES[case]
    speed, wind = kmh / 3.6 * 1000, DIRS[wd]
    ant = ANTENNAS[band]
    rear, front = ant["boom"]
    x1, x2, xe = rear, rear + SEAT, rear + SEAT + front
    fr = Frame()
    tub, spig, seat = square(BOOM, boom_wall), square(BOOM - 2 * boom_wall - 0.3), square(15.0)
    both = tuple(a + b * E_PETG / E_PVC for a, b in zip(tub, spig))
    rigid = square(40.0)
    stops = sorted({0, x1 - SPIGOT_LEN, x1, (x1 + x2) / 2, x2, x2 + SPIGOT_LEN, xe, *ant["planes"]})
    forces = []                                          # (node, force)

    def weight(n, m):
        forces.append((n, np.array([0, 0, -m * G])))

    def line(p, q, ids, d, cd, m):
        """Weight and wind of a member, half to each end."""
        f = drag(p, q, d, cd, speed, wind) + np.array([0, 0, -m * np.linalg.norm(q - p) * G])
        for n in ids:
            forces.append((n, f / 2))

    for a, b in zip(stops, stops[1:]):
        mid = (a + b) / 2
        if x1 < mid < x2:
            E, sec, tag, m = E_PETG, seat, "joiner", JOINER_M / SEAT
        elif x1 - SPIGOT_LEN < mid < x2 + SPIGOT_LEN:
            E, sec, tag, m = E_PVC, both, "joint", tub[0] * D_PVC
        else:
            E, sec, tag, m = E_PVC, tub, "boom", tub[0] * D_PVC
        ids = fr.beam((a, 0, 0), (b, 0, 0), E, sec, max(2, int((b - a) / 20)), tag)
        for i, j in zip(ids, ids[1:]):
            line(fr.xyz[i], fr.xyz[j], (i, j), BOOM, CD_SQUARE, m)
    q = 0.5 * RHO * speed**2
    rs = tube(SPREADER, spreader_wall)
    for k, (C, x) in enumerate(zip(ant["loops"], ant["planes"])):
        half = C * 2**0.5 / 8
        hub = fr.beam((x, 0, 0), (x, OFFSET, 0), E_PETG, rigid)
        weight(hub[1], CROSS_M)
        forces.append((hub[1], q * CD_SQUARE * CROSS_A[wd] * wind))
        ends = {}
        # the two spreaders cross 7.5 mm apart along the boom; the model puts both into one plane
        for name, e in (("y+", (0, 1, 0)), ("y-", (0, -1, 0)), ("z+", (0, 0, 1)), ("z-", (0, 0, -1))):
            c, e = np.array([x, OFFSET, 0]), np.array(e, float)
            ids = fr.beam(c, c + e * half, E_PVC, rs, 10, f"spreader{k}{name}")
            for i, j in zip(ids, ids[1:]):
                line(fr.xyz[i], fr.xyz[j], (i, j), SPREADER, CD_ROUND, rs[0] * D_PVC)
            weight(ids[-1], MARGIN * rs[0] * D_PVC)
            forces.append((ids[-1], drag(c, c + e * MARGIN, SPREADER, CD_ROUND, speed, wind)))
            ends[name] = ids
            if k == 1 and name == "y+":                  # vertical polarization: feed box at the side corner
                weight(ids[-1], FEED_M)
                forces.append((ids[-1], q * CD_ROUND * FEED_A * wind))
                for i, j in zip(ids, ids[1:]):           # coax along the feed spreader
                    line(fr.xyz[i], fr.xyz[j], (i, j), COAX_D, CD_ROUND, COAX_M)
        for a, b in (("y+", "z+"), ("z+", "y-"), ("y-", "z-"), ("z-", "y+")):
            i, j = ends[a][-1], ends[b][-1]
            line(fr.xyz[i], fr.xyz[j], (i, j), WIRE_D, CD_ROUND, WIRE_M)
    # coax from the driven cross to the mast
    line(np.array([ant["planes"][1], -15.0, 0]), np.array([(x1 + x2) / 2, -15.0, 0]),
         (fr.node(ant["planes"][1], 0, 0), fr.node((x1 + x2) / 2, 0, 0)), COAX_D, CD_ROUND, COAX_M)
    F = np.zeros((len(fr.xyz), 6))
    for n, f in forces:
        F[n, :3] += f
    xm = (x1 + x2) / 2
    u, react, ends = fr.solve(F, fr.node(xm, 0, 0))
    load, moment = -react[:3], -react[3:]                # what the antenna puts on the joiner middle

    def cut_at(x, side):
        """Force and moment that the part outside the cut at x puts on the joiner side, at the boom axis."""
        f, m = np.zeros(3), np.zeros(3)
        for n, p in enumerate(fr.xyz):
            if (p[0] - x) * side > 1e-6:
                f += F[n, :3]; m += np.cross(p - np.array([x, 0, 0]), F[n, :3])
        return f, m
    bend = lambda m: float(np.hypot(m[1], m[2]))
    M_joint = max(bend(cut_at(x1, -1)[1]), bend(cut_at(x2, 1)[1]))
    M_tube = max(bend(cut_at(x1 - SPIGOT_LEN, -1)[1]), bend(cut_at(x2 + SPIGOT_LEN, 1)[1]))
    M_spr = 0.0
    for (i, j, E, sec, tag), e in zip(fr.el, ends):
        if tag.startswith("spreader"):
            t = fr.xyz[j] - fr.xyz[i]; t /= np.linalg.norm(t)
            for m in (e[3:6], e[9:12]):
                M_spr = max(M_spr, np.linalg.norm(m - (m @ t) * t))
    mm, dist, af, as_ = MOUNTS[mount]
    f_add = q * CD_SQUARE * (af if wd == "front" else as_) * wind + np.array([0, 0, -mm * G])
    on_mast = load + f_add
    # moment about the mast axis: the mast stands at y = -dist
    m_mast = moment + np.cross([0, dist, 0], load) + np.cross([0, dist / 2, 0], f_add)
    ax = [abs(cut_at(x1, -1)[0][0]) if wd == "front" else 0, abs(cut_at(x2, 1)[0][0]) if wd == "front" else 0]
    spread_u = max(np.linalg.norm(u[n, :3] - u[fr.node(p[0], 0, 0), :3]) for n, p in enumerate(fr.xyz) if abs(p[1] - OFFSET) + abs(p[2]) > 50)
    boom_u = max(np.linalg.norm(u[n, :3]) for n, p in enumerate(fr.xyz) if abs(p[1]) + abs(p[2]) < 1e-6)
    res = dict(mass_g=-sum(f[2] for _, f in forces) / G * 1e6 + mm * 1e6, wind_N=float(np.hypot(*on_mast[:2])), weight_N=-on_mast[2],
               M_joint_Nmm=M_joint, boom_MPa=M_tube / tub[3], spigot_MPa=M_joint / spig[3], spreader_MPa=M_spr / rs[3],
               boom_end_mm=float(boom_u), spreader_tip_mm=float(spread_u), pull_apart_N=float(max(ax)),
               tilt_Nmm=bend([0, m_mast[0], m_mast[1]]), yaw_Nmm=float(abs(m_mast[2])),
               left=[*map(float, np.r_[cut_at(x1, -1)])], right=[*map(float, np.r_[cut_at(x2, 1)])])
    return fr, u, res


def mast(d0, horizontal, vertical, tilt, kmh, length=4000.0, taper=5.4e-3, wall=(0.7, 1.4), E=25000.0):
    """Telescopic GRP mast below the antenna, clamped at `length` below it, with large deflection.

    Taper and wall as the Spiderbeam 10 m mini pole (6 mm to 60 mm over 10 m, 0.7 to 1.4 mm). A smooth cone,
    without the overlaps. Returns tip angle (degrees), tip sideways (mm), largest stress (MPa) and its place."""
    dia = lambda s: d0 + taper * s
    wal = lambda s: wall[0] + (wall[1] - wall[0]) * np.clip((dia(s) - 6) / 54, 0, 1)
    I = lambda s: np.pi / 64 * (dia(s)**4 - (dia(s) - 2 * wal(s))**4)
    qw = 0.5 * RHO * (kmh / 3.6 * 1000)**2 * CD_ROUND
    # state from the tip down: angle from vertical, moment, horizontal force, x, z
    s = np.linspace(0, length, 200)
    guess = np.zeros((5, s.size)); guess[4] = length - s
    for scale in np.linspace(0.05, 1, 20):              # load steps
        h, v, t, w = horizontal * scale, vertical * scale, tilt * scale, scale
        f = lambda s, y: np.array([-y[1] / (E * I(s)), y[2] * np.cos(y[0]) + v * np.sin(y[0]), w * qw * dia(s) * np.cos(y[0])**2,
                                   -np.sin(y[0]), -np.cos(y[0])])
        b_ = lambda a, b: np.array([b[0], a[1] - t, a[2] - h, b[3], b[4]])
        r = solve_bvp(f, b_, s, guess, tol=1e-4, max_nodes=20000)
        if not r.success:
            return dict(angle=float("nan"), side=float("nan"), stress=float("nan"), at=float("nan"))
        s, guess = r.x, r.y
    sig = np.abs(guess[1]) / (2 * I(s) / dia(s))
    k = sig.argmax()
    return dict(angle=float(np.degrees(guess[0][0])), side=float(guess[3][0]), stress=float(sig[k]), at=float(s[k]))


def buckling(d0, length=4000.0, taper=5.4e-3, wall=(0.7, 1.4), E=25000.0, n=80):
    """Weight in N on the tip at which the bare mast falls over by itself."""
    from scipy.linalg import eigh
    L = length / n
    K, S = np.zeros((2 * n + 2,) * 2), np.zeros((2 * n + 2,) * 2)
    for e in range(n):
        d = d0 + taper * (e + 0.5) * L
        w = wall[0] + (wall[1] - wall[0]) * np.clip((d - 6) / 54, 0, 1)
        EI = E * np.pi / 64 * (d**4 - (d - 2 * w)**4)
        q = np.r_[2 * e:2 * e + 4]
        K[np.ix_(q, q)] += EI / L**3 * np.array([[12, 6*L, -12, 6*L], [6*L, 4*L*L, -6*L, 2*L*L], [-12, -6*L, 12, -6*L], [6*L, 2*L*L, -6*L, 4*L*L]])
        S[np.ix_(q, q)] += 1 / (30 * L) * np.array([[36, 3*L, -36, 3*L], [3*L, 4*L*L, -3*L, -L*L], [-36, -3*L, 36, -3*L], [3*L, -L*L, -3*L, 4*L*L]])
    return float(1 / eigh(S[:-2, :-2], K[:-2, :-2], eigvals_only=True)[-1])


def check():
    """Compare the code with closed formulas. Stops if one is off by more than 1 %."""
    fr = Frame(); sec = tube(7, 1); L = 400.0
    ids = fr.beam((0, 0, 0), (0, L, 0), 3000, sec, 10)
    F = np.zeros((11, 6)); F[ids[-1], 2] = -1.0
    u, react, _ = fr.solve(F, ids[0])
    pairs = [("cantilever tip", -u[ids[-1], 2], L**3 / (3 * 3000 * sec[1])), ("cantilever moment", abs(react[3]), L)]
    r = mast(20, 0.05, 0, 0, 0, 1000, 0, (1, 1), 25000)
    pairs.append(("straight mast tip", r["side"], 0.05 * 1000**3 / (3 * 25000 * tube(20, 1)[1])))
    pairs.append(("Euler buckling", buckling(20, 1000, 0, (1, 1)), np.pi**2 * 25000 * tube(20, 1)[1] / (4 * 1000**2)))
    # boom moment at the joint by hand, 2 m, own weight: rear half with reflector and driven element
    per = lambda C: 2 * (C * 2**0.5 / 4 + 16) * tube(7, 1)[0] * D_PVC + C * WIRE_M + CROSS_M
    coax = COAX_M * (2037 * 2**0.5 / 8 * (489 - 343) + (489 - 343) * (489 - 343) / 2)
    hand = G * (489**2 / 2 * square(15.5, 1.5)[0] * D_PVC + per(2135) * (489 - 19) + (per(2037) + FEED_M) * (489 - 343) + coax)
    f = antenna("2m", "own weight")[2]["left"]
    pairs.append(("boom moment at the joint", abs(f[4]), hand))
    q = 0.5 * RHO * (50 / 3.6e-3)**2
    hand = sum(q * CD_ROUND * (2 * 7 * (C * 2**0.5 / 4 + 16) + C * 2.5) + q * CD_SQUARE * 1600 for C in ANTENNAS["2m"]["loops"]) + q * CD_ROUND * (FEED_A + 5 * 2037 * 2**0.5 / 8)
    pairs.append(("front wind force", antenna("2m", "50 km/h front")[2]["wind_N"], hand))
    for n, a, b in pairs:
        print(f"check {n:26s} FEM {a:10.4g}  by hand {b:10.4g}  {100 * (a / b - 1):+.1f} %")
        assert abs(a / b - 1) < 0.02, n


def picture(path):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Line3DCollection
    scale, limit = 5, 50.0
    fig = plt.figure(figsize=(15, 5.6))
    for k, case in enumerate(("own weight", "50 km/h front", "50 km/h side")):
        fr, u, r = antenna("2m", case)
        P = np.array(fr.xyz); Q = P + scale * u[:, :3]
        ax = fig.add_subplot(1, 3, k + 1, projection="3d")
        F = [(i, j) for i, j, *_ in fr.el]
        ax.add_collection3d(Line3DCollection([P[[i, j]] for i, j in F], colors="#c8c8c8", lw=0.8))
        ax.add_collection3d(Line3DCollection([Q[[i, j]] for i, j in F], colors="#1f5fa8", lw=1.8))
        tips = [n for n, p in enumerate(P) if abs(np.hypot(p[1] - OFFSET, p[2]) - {19: 2135, 343: 2037}.get(int(p[0]), 2009) * 2**0.5 / 8) < 0.1]
        for x in ANTENNAS["2m"]["planes"]:
            t = sorted((n for n in tips if P[n][0] == x), key=lambda n: np.arctan2(P[n][2], P[n][1] - OFFSET))
            ax.add_collection3d(Line3DCollection([Q[[a, b]] for a, b in zip(t, t[1:] + t[:1])], colors="#e0a100", lw=1))
        xm = 489 + SEAT / 2
        ax.plot([xm, xm], [0, 0], [-520, 0], color="#333333", lw=3)
        ax.set_xlim(0, 1009); ax.set_ylim(-450, 450); ax.set_zlim(-520, 420); ax.set_box_aspect((1009, 900, 940), zoom=1.12)
        ax.view_init(18, -62); ax.set_axis_off()
        ax.set_title(f"{case}\nboom ends {r['boom_end_mm']:.0f} mm, spreader tips {r['spreader_tip_mm']:.0f} mm\n"
                     f"boom {r['boom_MPa']:.1f} MPa, spreaders {r['spreader_MPa']:.1f} MPa", fontsize=11)
    fig.text(0.5, 0.03, f"2 m antenna. Grey: unloaded. Blue: loaded, movement drawn {scale} times larger. PVC yields at about 50 MPa.", ha="center", fontsize=11)
    fig.subplots_adjust(0, 0.05, 1, 0.86, 0, 0)
    fig.savefig(path, dpi=130); plt.close(fig)


if __name__ == "__main__":
    check()
    for band in ANTENNAS:
        print(f"\n{band}: " + "force on the mast, bending at the joiner, stress, movement")
        for case in CASES:
            r = antenna(band, case)[2]
            print(f"  {case:14s} {r['mass_g']:4.0f} g  wind {r['wind_N']:5.2f} N  joint {r['M_joint_Nmm']:5.0f} Nmm  boom {r['boom_MPa']:4.1f} MPa  "
                  f"spigot {r['spigot_MPa']:4.1f} MPa  spreader {r['spreader_MPa']:4.1f} MPa  boom end {r['boom_end_mm']:4.1f} mm  "
                  f"spreader tip {r['spreader_tip_mm']:4.1f} mm  pull on joint {r['pull_apart_N']:4.1f} N")
    print("\nTube walls, 2 m, 50 km/h side for the boom and front for the spreaders")
    for w in (1.0, 1.5, 2.0):
        r = antenna("2m", "50 km/h side", boom_wall=w)[2]
        print(f"  boom wall {w} mm: boom {r['boom_MPa']:.1f} MPa, end {r['boom_end_mm']:.0f} mm, spigot {r['spigot_MPa']:.1f} MPa")
    for w in (0.6, 0.8, 1.0, 1.5):
        r = antenna("2m", "50 km/h front", spreader_wall=w)[2]
        print(f"  spreader wall {w} mm: {r['spreader_MPa']:.1f} MPa, tip {r['spreader_tip_mm']:.0f} mm")
    print("\nTurning moment about the mast, Nmm")
    for band in ANTENNAS:
        for mount in MOUNTS:
            print(f"  {band:5s}{mount:26s}" + "  ".join(f"{c}: {antenna(band, c, mount=mount)[2]['yaw_Nmm']:.0f}" for c in list(CASES)[1:]))
    print("\nMast below the antenna: tip angle, sideways, stress, and place of that stress below the antenna")
    for band in ANTENNAS:
        for d, mount in ((5, "holes in the joiner"), (6, "holes in the joiner"), (7, "holes in the joiner"), (7, "MastAdapterSmall"),
                         (15, "MastAdapter, 15 mm hole"), (20, "MastAdapter, 20 mm hole")):
            print(f"  {band:5s}{d:2d} mm, {mount}; falls over at {buckling(d) / G * 1e6:.0f} g")
            for case, (kmh, wd) in CASES.items():
                r = antenna(band, case, mount=mount)[2]
                m = mast(d, r["wind_N"], r["weight_N"], r["tilt_Nmm"], kmh)
                print(f"      {case:14s} {m['angle']:5.1f} deg  {m['side']:6.0f} mm  {m['stress']:5.0f} MPa at {m['at']:.0f} mm")
    print("\nTip angle in degrees for other masts, own weight / 20 / 50 km/h front")
    for band, d, mount in (("2m", 7, "holes in the joiner"), ("2m", 20, "MastAdapter, 20 mm hole"), ("70cm", 7, "holes in the joiner")):
        for text, kw in (("E 25 GPa, clamped 4 m below", {}), ("E 18 GPa", dict(E=18000.0)), ("E 35 GPa", dict(E=35000.0)),
                         ("clamped 2 m below", dict(length=2000.0)), ("clamped 1 m below", dict(length=1000.0))):
            a = []
            for case in ("own weight", "20 km/h front", "50 km/h front"):
                r = antenna(band, case, mount=mount)[2]
                a.append(f"{mast(d, r['wind_N'], r['weight_N'], r['tilt_Nmm'], CASES[case][0], **kw)['angle']:.0f}")
            print(f"  {band:5s}{d:2d} mm  {text:28s}{' / '.join(a)}")
    if len(sys.argv) > 1:
        picture(sys.argv[1])
