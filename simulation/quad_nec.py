"""NEC2 quad model: diamond loops, corner feed, bare or insulated wire (K6OIK method)."""
import numpy as np
from PyNEC import nec_context
MU0 = 4e-7 * np.pi
BARE15 = dict(a=0.75e-3)
PVC1 = dict(a=0.5642e-3, b=1.3e-3, er=3.5)   # H05V-K 1 mm2, 2.6 mm OD (assumed)

def wire_model(w, sigma=5.8e7):
    a = w["a"]
    if "b" not in w:
        return a, 0.0, sigma
    k = 1 - 1 / w["er"]
    ae = a * (w["b"] / a) ** k
    return ae, MU0 / (2 * np.pi) * k * np.log(w["b"] / a), sigma * (a / ae) ** 2

def run(loops, freqs, feed=1, wire=BARE15, nseg=15, bevel=None, extra=()):
    """loops: (x along boom [m], perimeter [m]). Returns (f, Z, gain dBi, F/B dB) per frequency."""
    rad, Lp, sig = wire_model(wire)
    out = []
    for f in freqs:
        c = nec_context(); g = c.get_geometry(); t = 1; ftag = None
        for li, (x, C) in enumerate(loops):
            side = C / 4
            d = bevel if bevel is not None else side / nseg / 2      # bevel half-length
            R = C / (4 * np.sqrt(2))
            if li == feed:
                R += 2 * d * (np.sqrt(2) - 1) / (4 * np.sqrt(2))     # keep the wire length
                P = [(R - d, d), (0, R), (-R, 0), (0, -R), (R - d, -d)]
                n_end = max(3, round((side - d * np.sqrt(2)) / (side / nseg)))
                segs = [n_end, nseg, nseg, n_end]
                for i in range(4):
                    g.wire(t, segs[i], x, *P[i], x, *P[i + 1], rad, 1, 1); t += 1
                g.wire(t, 1, x, *P[4], x, *P[0], rad, 1, 1); ftag = t; t += 1
            else:
                P = [(R, 0), (0, R), (-R, 0), (0, -R)]
                for i in range(4):
                    g.wire(t, nseg, x, *P[i], x, *P[(i + 1) % 4], rad, 1, 1); t += 1
        for a_, b_ in extra:
            L = np.linalg.norm(np.subtract(a_, b_)); g.wire(t, int(np.ceil(L / .08)), *a_, *b_, .0025, 1, 1); t += 1
        c.geometry_complete(0); c.gn_card(-1, 0, 0, 0, 0, 0, 0, 0)
        c.ld_card(5, 0, 0, 0, sig, 0, 0)
        if Lp:
            c.ld_card(2, 0, 0, 0, 0, Lp, 0)
        c.fr_card(0, 1, f, 0)
        c.ex_card(0, ftag, 1, 0, 1, 0, 0, 0, 0, 0)
        c.rp_card(0, 1, 2, 0, 5, 0, 0, 90, 0, 1, 180, 0, 0)
        z = c.get_input_parameters(0).get_impedance()[0]
        G = c.get_radiation_pattern(0).get_gain()
        out.append((f, z, G[0][0], G[0][0] - G[0][1]))
    return out

def swr(z, z0=50):
    r = abs((z - z0) / (z + z0)); return (1 + r) / (1 - r)

def show(tag, r):
    print(tag, " | ".join("%g: %5.1f%+6.1fj swr %.2f g %.2f fb %.1f" % (f, z.real, z.imag, swr(z), g, fb) for f, z, g, fb in r), flush=True)

def design(per, pos):
    return [(x / 1000, p / 1000) for x, p in zip(pos, per)]
