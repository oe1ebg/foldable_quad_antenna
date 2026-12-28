"""Effect of the feed coax on the antenna: gain, SWR and front-to-back for several coax routes.

The outside of the coax shield is a bare 5 mm wire. "joined": it is connected to one side of the feed,
as with a coax socket without a choke. "isolated": it starts 30 mm from the feed, as with a perfect
choke. The far end is open, so the result depends on the coax length; the table gives the range
over 0.5 to 6 m of coax on the mast. Free space, no mast, no ground.

Run: python coax_nec.py 2m 70
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from PyNEC import nec_context
from assembly_nec import B, STR
from quad_nec import np, swr, wire_model

DZ, LEAD, GAP, NSEG = 0.00375, 0.0145, 0.006, 15
CLIP = (-0.029, -0.014)            # coax in the clips, from the loop centre: sideways, up
MAST_SIDE = -0.0964                # mast axis from the loop centre, sideways
# boom position of the coax on the mast from the reflector loop; coax reaches the mast this far down;
# lowest point behind the reflector (m)
SHAPE = {"2m": (0.473, 1.2, 0.42), "70": (0.153, 0.5, 0.17)}


def place(x, side, down, pol):
    """Vertical polarization: the feed corner is at the side. Horizontal: the antenna is turned by 90 degrees."""
    return (x, side, -down) if pol == "V" else (x, -down, side)


def coax_points(band, route, pol, length):
    """Coax axis after the driven cross, in m: x along the boom, y towards the feed corner, z."""
    xm, h, low = SHAPE[band]
    if route == "mast":            # along the boom to the mast and straight down
        return [(xm, *CLIP), place(xm, MAST_SIDE, .05, pol), place(xm, MAST_SIDE, .05 + length, pol)]
    back = 0.08                    # "reflector": the route of the build guide
    return [(-back, *CLIP), place(-back - .02, CLIP[0], low * .55, pol), place(-back, CLIP[0], low, pol),
            place(xm, MAST_SIDE, h, pol), place(xm, MAST_SIDE, h + length, pol)]


def simulate(case):
    band, route, joined, pol, length = case
    per, pos, freqs = B[band]
    rad, Lp, sig = wire_model(STR)
    out = []
    for f in freqs:
        c = nec_context(); g = c.get_geometry(); t = 1
        for li, (x, C) in enumerate(zip(pos, per)):
            x /= 1000; R = C / 1000 / (4 * np.sqrt(2))
            E, N, W, S = (x - DZ, R, 0), (x + DZ, 0, R), (x - DZ, -R, 0), (x + DZ, 0, -R)
            if li == 1:
                xf = x - DZ - LEAD
                Ea, Eb, La, Lb = (x - DZ, R, GAP / 2), (x - DZ, R, -GAP / 2), (xf, R, GAP / 2), (xf, R, -GAP / 2)
                wires = ((La, Ea, 3), (Ea, N, NSEG), (N, W, NSEG), (W, S, NSEG), (S, Eb, NSEG), (Eb, Lb, 3), (Lb, La, 1))
            else:
                wires = ((E, N, NSEG), (N, W, NSEG), (W, S, NSEG), (S, E, NSEG))
            for a, b, n in wires:
                g.wire(t, n, *a, *b, rad, 1, 1); t += 1
            if li == 1:
                feed = t - 1
        last = t - 1
        if route:
            start = Lb if joined else (xf, Lb[1] - .03, Lb[2])
            points = [start, (xf, *CLIP)] + coax_points(band, route, pol, length)
            for a, b in zip(points, points[1:]):
                n = max(1, int(np.ceil(np.linalg.norm(np.subtract(a, b)) / (.05 if band == "2m" else .02))))
                g.wire(t, n, *a, *b, .0025, 1, 1); t += 1
        c.geometry_complete(0); c.gn_card(-1, 0, 0, 0, 0, 0, 0, 0)
        for k in range(1, last + 1):                      # insulation and copper loss of the loops only
            c.ld_card(5, k, 0, 0, sig, 0, 0); c.ld_card(2, k, 0, 0, 0, Lp, 0)
        c.fr_card(0, 1, f, 0); c.ex_card(0, feed, 1, 0, 1, 0, 0, 0, 0, 0)
        c.rp_card(0, 1, 2, 0, 5, 0, 0, 90, 0, 1, 180, 0, 0)
        z = c.get_input_parameters(0).get_impedance()[0]
        G = c.get_radiation_pattern(0).get_gain()
        out.append((G[0][0], swr(z), G[0][0] - G[0][1]))
    return out


if __name__ == "__main__":
    lengths = np.arange(.5, 6.01, .25)
    print("band pol  coax route  shield    gain dBi (range, median)   SWR max  F/B min dB")
    with ProcessPoolExecutor() as pool:
        for band in sys.argv[1:] or B:
            for pol in "VH":
                for route, joined in ((None, True), ("reflector", True), ("reflector", False), ("mast", True), ("mast", False)):
                    cases = [(band, route, joined, pol, L) for L in (lengths if route else [0])]
                    r = np.array([row for rows in pool.map(simulate, cases) for row in rows])
                    print("%-4s %-4s %-11s %-9s %5.2f to %5.2f, %5.2f %13.2f %9.1f" % (
                        band, pol, route or "no coax", ("joined" if joined else "isolated") if route else "-",
                        r[:, 0].min(), r[:, 0].max(), np.median(r[:, 0]), r[:, 1].max(), r[:, 2].min()), flush=True)
