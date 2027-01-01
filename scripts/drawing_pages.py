"""Assembly drawings: TechDraw pages for the PDFs of the four antenna versions. build_quad.py calls build().

Pages, in the order of the build guide:
  Overview_<band>, Boom_<band>, Elements_<band>, Feed_<socket>, Coax_<band>_<socket>
Each page is one SVG symbol: the edges of the model, projected here with TechDraw.projectEx, and the text,
dimension lines and arrows. There are no TechDraw views, because TechDraw works on them in the background
for up to 20 s, and a PDF export that does not wait for it has empty views. The positions of the notes come from the model through View.at(), and the
dimensions from the values in build_quad.py, so nothing depends on edge or vertex numbers.
"""
import math
import os
import FreeCAD as App
import Part
import TechDraw
from FreeCAD import Vector as V
from matplotlib import get_data_path          # matplotlib and its fonts come with FreeCAD
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath

W, H, MARGIN = 297, 210, 5            # A4 landscape, mm
REGULAR, BOLD = (FontProperties(fname=os.path.join(get_data_path(), "fonts", "ttf", f)) for f in ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf"))
BLUE, GREY = "#0b57a4", "#555555"
NAMES = ("Reflector", "Driven element", "Director 1", "Director 2")
BANDS = {"2m": "2 m", "70cm": "70 cm"}
SOCKETS = {"BNC": "BNC", "SO239": "SO-239 or N"}



def glyphs(s, size, bold):
    return TextPath((0, 0), s, size=size, prop=BOLD if bold else REGULAR)


def text_width(s, size, bold=False):
    return glyphs(s, size, bold).get_extents().x1


def outline(s, size, bold, x, y):
    """SVG path of a line of text that starts at (x, y)."""
    out = []
    for points, code in glyphs(s, size, bold).iter_segments():
        if code == TextPath.CLOSEPOLY:
            out.append("Z")
        else:
            q = zip(points[::2], points[1::2])
            out.append({TextPath.MOVETO: "M", TextPath.LINETO: "L", TextPath.CURVE3: "Q", TextPath.CURVE4: "C"}[code]
                       + " ".join(f"{(x + a) * 10:.1f} {(H - y - b) * 10:.1f}" for a, b in q))
    return "".join(out)


class View:
    """Line drawing of some shapes. The middle of the projected shape is on (x, y)."""

    def __init__(self, page, shapes, direction, xdir, scale, x, y):
        """shapes: a list of shapes, or another View whose shapes are used again."""
        self.d, self.r = V(*direction).normalize(), V(*xdir).normalize()
        self.u, self.s, self.x, self.y = self.d.cross(self.r), scale, x, y
        self.shape = shapes.shape if isinstance(shapes, View) else Part.makeCompound(shapes)
        # the shape in the axes of the view: X to the right, Y up, Z to the reader
        m = App.Matrix(self.r.x, self.r.y, self.r.z, 0, self.u.x, self.u.y, self.u.z, 0, self.d.x, self.d.y, self.d.z, 0, 0, 0, 0, 1)
        turned = self.shape.transformed(m, True)
        lines = TechDraw.projectEx(turned, V(0, 0, 1))
        edges = [e for i in (0, 3) if not lines[i].isNull() for e in lines[i].Edges]      # sharp edges, outlines
        b = Part.makeCompound(edges).optimalBoundingBox(False, False)
        self.cx, self.cy = (b.XMin + b.XMax) / 2, (b.YMin + b.YMax) / 2
        self.box = (x - b.XLength * scale / 2, y - b.YLength * scale / 2, x + b.XLength * scale / 2, y + b.YLength * scale / 2)
        for e in edges:
            page.path([(x + (q.x - self.cx) * scale, y + (q.y - self.cy) * scale) for q in e.discretize(Deflection=0.02 / scale)])

    def at(self, p):
        """Model point -> page position in mm, y upwards."""
        return self.x + (p.dot(self.r) - self.cx) * self.s, self.y + (p.dot(self.u) - self.cy) * self.s


class Page:
    def __init__(self, b, name, title, subtitle):
        self.doc, self.name, self.svg = b["doc"], name, []
        self.obj = self.doc.addObject("TechDraw::DrawPage", name)
        template = self.doc.addObject("TechDraw::DrawSVGTemplate", name + "Template")
        template.Template = os.path.join(App.getResourceDir(), "Mod/TechDraw/Templates/ISO/A4_Landscape_blank.svg")
        self.obj.Template = template
        self.text(12, 198, title, 6, bold=True)
        self.text(12, 191.5, subtitle, 3.4, color=GREY)

    def path(self, points, width=0.18):
        d = "M" + "L".join(" ".join(self.xy(q)) for q in points)
        self.svg.append(f'<path d="{d}" fill="none" stroke="black" stroke-width="{width * 10:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')

    # ---- drawing helpers, all in mm with y upwards. The SVG uses 0.1 mm.
    @staticmethod
    def xy(p):
        return f"{p[0] * 10:.1f}", f"{(H - p[1]) * 10:.1f}"

    def line(self, a, b, color="black", width=0.18, dash=False):
        (x1, y1), (x2, y2) = self.xy(a), self.xy(b)
        self.svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width * 10:g}"'
                        + (' stroke-dasharray="20 10"' if dash else "") + "/>")

    def dot(self, p, radius, color):
        x, y = self.xy(p)
        self.svg.append(f'<circle cx="{x}" cy="{y}" r="{radius * 10:g}" fill="{color}"/>')

    def head(self, tip, frm, color="black", size=2.2):
        a = math.atan2(tip[1] - frm[1], tip[0] - frm[0])
        pts = [tip] + [(tip[0] - size * math.cos(a + t), tip[1] - size * math.sin(a + t)) for t in (0.24, -0.24)]
        self.svg.append('<polygon points="%s" fill="%s"/>' % (" ".join(",".join(self.xy(q)) for q in pts), color))

    def text(self, x, y, s, size=3.2, anchor="start", color="black", bold=False, turn=0):
        """Text as outlines, so that a sheet looks the same on a machine with other fonts."""
        px, py = self.xy((x, y))
        rotate = f' transform="rotate({-turn} {px} {py})"' if turn else ""
        for i, row in enumerate(s.split("\n")):
            width = text_width(row, size, bold)
            x0, y0 = x - {"start": 0, "middle": 0.5, "end": 1}[anchor] * width, y - i * size * 1.35
            assert turn or (MARGIN <= x0 and x0 + width <= W - MARGIN), f"{self.name}: text runs off the page: {row}"
            self.svg.append(f'<path d="{outline(row, size, bold, x0, y0)}" fill="{color}"{rotate}/>')

    def arrow(self, a, b, color=BLUE, width=0.5, size=3.5):
        self.line(a, b, color, width)
        self.head(b, a, color, size)

    def note(self, target, x, y, s, anchor="start", size=3.2):
        """Text with a leader line to the target. (x, y) is the start of the text's first line."""
        rows = s.split("\n")
        self.text(x, y, s, size, anchor)
        w = max(text_width(row, size) for row in rows)
        x0 = x - {"start": 0, "middle": w / 2, "end": w}[anchor]
        y0, y1 = y - (len(rows) - 1) * size * 1.35 - 1.2, y + size
        if target[0] < x0 - 3:
            start = (x0 - 1, y + size * 0.35)
        elif target[0] > x0 + w + 3 and len(rows) == 1:
            start = (x0 + w + 1, y + size * 0.35)
        else:
            start = (min(max(target[0], x0 + 3), x0 + w * 0.8), y1 + 0.4 if target[1] > y else y0)
        self.line(start, target, GREY, 0.15)
        self.dot(target, 0.55, GREY)

    def number(self, x, y, n):
        self.dot((x, y), 3.2, BLUE)
        self.text(x, y - 1.35, str(n), 3.8, "middle", "white", True)

    def hdim(self, a, b, y, s, from_y=None):
        """Horizontal dimension between the page points a and b, at height y."""
        for p in (a, b):
            self.line((p[0], p[1] if from_y is None else from_y), (p[0], y + (1.2 if y > p[1] else -1.2)), GREY, 0.12)
        self._dim((a[0], y), (b[0], y), s)

    def vdim(self, a, b, x, s):
        for p in (a, b):
            self.line(p, (x + (1.2 if x > p[0] else -1.2), p[1]), GREY, 0.12)
        self._dim((x, a[1]), (x, b[1]), s, 90)

    def _dim(self, a, b, s, turn=0):
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        if n < 7:                                    # arrows from the outside
            k = 5 / n
            o1, o2 = (a[0] - (b[0] - a[0]) * k, a[1] - (b[1] - a[1]) * k), (b[0] + (b[0] - a[0]) * k, b[1] + (b[1] - a[1]) * k)
            self.line(o1, a), self.line(b, o2)
            self.head(a, o1, size=1.8), self.head(b, o2, size=1.8)
            if turn:
                self.text(o2[0] - 1, o2[1] + (1 if o2[1] > a[1] else -1), s, 3.2, "start" if o2[1] > a[1] else "end", turn=90)
            else:
                self.text(o2[0] + 1, o2[1] - 1.1, s, 3.2)
            return
        self.line(a, b)
        self.head(a, b), self.head(b, a)
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        self.text(m[0] - (1 if turn else 0), m[1] + (0 if turn else 1), s, 3.2, "middle", turn=turn)

    def table(self, x, y, widths, rows, size=3.1, row_h=5.2):
        for i, row in enumerate(rows):
            cx = x
            for w, cell in zip(widths, row):
                self.text(cx + 1, y - i * row_h, cell, size, bold=i == 0)
                cx += w
            self.line((x, y - i * row_h - 1.6), (x + sum(widths), y - i * row_h - 1.6), "black" if i == 0 else "#bbbbbb", 0.2)

    def tag(self, target, x, y, n):
        """Number with a leader line to the target."""
        self.line((x, y), target, GREY, 0.12)
        self.dot(target, 0.5, GREY)
        self.number(x, y, n)

    def finish(self, kit="Quad antenna"):
        sym = self.doc.addObject("TechDraw::DrawViewSymbol", self.name + "Notes")
        self.obj.addView(sym)
        self.text(12, 11, f"{kit} OE1EBG. Draft: not built or measured yet. All dimensions in mm. CC BY-SA 4.0", 2.8, color=GREY)
        sym.Symbol = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W * 10} {H * 10}">'
                      f'<rect x="0" y="0" width="{W * 10}" height="{H * 10}" fill="white"/>' + "".join(self.svg) + "</svg>")
        sym.ScaleType, sym.Scale, sym.X, sym.Y = "Custom", 0.1, W / 2, H / 2      # TechDraw takes 1 unit as 1 mm


def placed(shape, placement):
    """The shape at another place. It shares the geometry, unlike copy(), which keeps the FreeCAD file small."""
    s = Part.Shape(shape)
    s.Placement = placement
    return s


def world(b, parts, skip=()):
    """Shapes of an antenna() dictionary with the boom along X and the mast vertical."""
    out = {}
    for name, (what, placement, color) in parts.items():
        if name in skip:
            continue
        s = placed(what.Shape, placement) if color is None else what
        out[name] = placed(s, App.Placement(V(0, 0, 0), b["TURN"]).multiply(s.Placement))
    return out


def moved(shape, v):
    return placed(shape, App.Placement(v, App.Rotation()).multiply(shape.Placement))


SIDE = dict(direction=(0, -1, 0), xdir=(1, 0, 0))          # boom to the right, front of the antenna on the right
FRONT = dict(direction=(1, 0, 0), xdir=(0, 1, 0))          # seen from the front, against the direction of radiation


def iso(yaw, pitch):
    """Direction and X direction for a look from the angle yaw (in the ground plane) and pitch."""
    a, p = math.radians(yaw), math.radians(pitch)
    return dict(direction=(math.cos(p) * math.cos(a), math.cos(p) * math.sin(a), math.sin(p)), xdir=(-math.sin(a), math.cos(a), 0))


def sleeve_starts(b, band):
    """Reflector-side end of each cross sleeve, from the reflector end of the boom. The builder measures to it."""
    return [plane - (b["zl"] + b["zh"]) / 2 for plane in b["ANTENNAS"][band]["planes"]]


def overview(b, band):
    ant = b["ANTENNAS"][band]
    low = ant["loops"][0] * 0.177 + (40 if band == "2m" else 25)
    parts = world(b, b["antenna"](band, "BNC", low), ("Coax", "SocketAndPlug"))
    p = Page(b, f"Overview_{band}", f"1  Overview: {BANDS[band]} antenna",
             "Vertical polarization shown. The boom is at right angles to the mast. The dimensions go to the left end of each cross.")
    s = 1 / 6 if band == "2m" else 1 / 2.5
    v = View(p, list(parts.values()), scale=s, x=104, y=113 if band == "2m" else 118, **SIDE)
    total = sum(ant["boom"]) + b["seat"]
    z_low, z_top = v.box[1], v.box[3]
    base = v.at(V(0, 0, 0))
    for i, (plane, start, name) in enumerate(zip(ant["planes"], sleeve_starts(b, band), NAMES)):
        p.text(v.at(V(plane, 0, 0))[0], z_top + 2.5, name, 3.4, "middle", bold=True)
        x, y = v.at(V(start, 0, 0))[0], z_low - 3 - 6 * i
        if i == 0:                                   # less than 1 mm from the end
            p.line((base[0], base[1] - 3), (base[0], z_low - 3 - 6 * 3 - 1.2), GREY, 0.12)
            p.text(base[0] + 1.5, y + 1, "reflector cross: flush", 3.2)
        else:
            p.line((x, base[1] - 3), (x, y - 1.2), GREY, 0.12)
            p._dim((base[0], y), (x, y), str(round(start)))
    end = v.at(V(total, 0, 0))
    p.arrow((end[0] + 6, end[1]), (end[0] + 26, end[1]))
    p.text(end[0] + 6, end[1] + 3, "Direction of", 3.2, color=BLUE)
    p.text(end[0] + 6, end[1] - 6, "radiation", 3.2, color=BLUE)
    xm = ant["boom"][0] + b["seat"] / 2
    m = v.at(V(xm, 0, -low))
    p.note((m[0], m[1] + 7), m[0] - 6.5, m[1] + 6, "Mast", "end")
    w = View(p, v, scale=s / 2.6, x=246, y=143, **iso(-50, 22))
    cols = [("Part", "Pieces"), ("Boom, rear piece " + str(ant["boom"][0]), "1"), ("Boom, front piece " + str(ant["boom"][1]), "1"),
            ("ClipCross *", "4"), ("Spreaders with loops, sheet 3", "8 / 4"), ("BoomJoiner", "1"), ("MastAdapter", "1"),
            ("FeedBox with FeedLid", "1")]
    p.table(208, 88, (62, 16), cols)
    p.text(208, 45, "* SO-239/N version: 3 ClipCross, and 1 DrivenCross\n  with ConnectorLid at the driven element.", 2.9)
    p.text(208, 34, "Sheets: 1 overview, 2 boom, 3 elements,\n4 feed point, 5 coax.", 2.9)
    p.finish()


def boom(b, band):
    ant, g, seat = b["ANTENNAS"][band], b["g"], b["seat"]
    rear, front = ant["boom"]
    P = world(b, b["antenna"](band))
    p = Page(b, f"Boom_{band}", f"2  Boom: {BANDS[band]} antenna",
             "Push the crosses on first, then join the boom. Mark the boom where the left end of each cross goes.")
    gap = 95 if band == "2m" else 62
    turn = App.Placement(V(0, 0, 0), b["TURN"])
    tube = lambda z0, n: placed(b["square_tube"](z0, n), turn)
    off = V(2 * gap, 0, 0)
    mid = V(gap, 0, 0)
    shapes = [tube(0, rear), moved(tube(rear + seat, front), off), P["Cross1"], P["Cross2"], moved(P["Cross3"], off), moved(P["Cross4"], off),
              moved(P["BoomJoiner_"], mid), moved(P["MastAdapter_"], mid)]
    s = 1 / 5 if band == "2m" else 1 / 2.5
    v = View(p, shapes, scale=s, x=W / 2, y=164, **SIDE)
    hb = b["bwid"] / 2
    x1, x2 = v.at(V(0, 0, -hb)), v.at(V(rear, 0, -hb))
    x3, x4 = v.at(off + V(rear + seat, 0, -hb)), v.at(off + V(rear + seat + front, 0, -hb))
    low = v.box[1] - 3
    r2 = lambda f: str(round(f))
    starts, inner = sleeve_starts(b, band), rear + seat          # the front piece is measured from its inner end
    pd, p1, p2 = v.at(V(starts[1], 0, -hb)), v.at(off + V(starts[2], 0, -hb)), v.at(off + V(starts[3], 0, -hb))
    p.text(x1[0] + 1.5, low - 3.5, "reflector cross: flush", 3.2)
    p.hdim(x1, pd, low - 11, r2(starts[1])), p.hdim(x1, x2, low - 18, r2(rear))
    p.hdim(x3, p1, low - 4, r2(starts[2] - inner)), p.hdim(x3, p2, low - 11, r2(starts[3] - inner)), p.hdim(x3, x4, low - 18, r2(front))
    top = v.box[3] + 3
    for i, (plane, name) in enumerate(zip(ant["planes"], NAMES)):
        x = v.at((off if i > 1 else V(0, 0, 0)) + V(plane, 0, 0))[0]
        p.text(max(x, 24) if i == 0 else x, top, name, 3.4, "middle", bold=True)
    c = v.at(mid + V(rear + seat / 2, 0, 0))
    p.text(c[0], top, "BoomJoiner, MastAdapter", 3.2, "middle")
    y0 = v.at(V(0, 0, 0))[1]
    a1, a2 = v.at(mid + V(rear + seat / 2 - g("JoinerLength") / 2, 0, 0))[0], v.at(mid + V(rear + seat / 2 + g("JoinerLength") / 2, 0, 0))[0]
    if a1 - x2[0] > 5:
        p.arrow((a1 - 1, y0), (x2[0] + 1, y0), size=2.4), p.arrow((x3[0] - 1, y0), (a2 + 1, y0), size=2.4)
    p.text((x1[0] + x2[0]) / 2, low - 24, "Rear piece", 3.4, "middle")
    p.text((x3[0] + x4[0]) / 2, low - 24, "Front piece", 3.4, "middle")
    # one cross on the boom, seen from the coax clip side
    sl = g("ClipSleeveLength")
    zc = 40
    cross = placed(b["clip"].Shape, turn.multiply(App.Placement(V(0, 0, zc), App.Rotation())))
    stub = tube(0, 110)
    k = View(p, [cross, stub], scale=1, x=70, y=74, **SIDE)
    e1, e2 = k.at(V(zc, 0, -hb - 3)), k.at(V(zc + sl, 0, -hb - 3))
    yb = k.box[1] - 5
    p.line((e1[0], k.box[3] + 5), (e1[0], yb - 3), BLUE, 0.25, True)
    p.text(e1[0] - 1.5, k.box[3] + 2.5, "mark = left end", 3.1, "end", color=BLUE)
    p.hdim(e1, e2, yb, r2(sl))
    p.text(k.box[0], 109, "Every cross, 1:1", 3.8, bold=True)
    p.arrow((k.box[2] + 2, k.y - 2), (k.box[2] + 12, k.y - 2), size=2.6)
    p.text(k.box[2] + 2, k.y + 1, "front", 3.2, color=BLUE)
    # the joint
    j = View(p, [tube(rear - 55, 55), moved(tube(rear + seat, 55), V(140, 0, 0)), moved(P["BoomJoiner_"], V(62, 0, 0)),
                                     moved(P["MastAdapter_"], V(62, -75, 0))], scale=0.42, x=202, y=76, **iso(-60, 28))
    p.text(148, 109, "Joint, 1:2.4", 3.8, bold=True)
    J = lambda x, y=0, z=0: j.at(V(rear + x, y, z))
    p.note(J(-30, -hb, 0), 156, 74, "Rear piece", "middle")
    p.note(J(62 + 35, 0, 6), 214, 101, "BoomJoiner")
    p.note(J(62 + seat / 2, -75 - 60, 0), 170, 45, "MastAdapter", "middle")
    p.arrow(J(62 + seat / 2, -46, 0), J(62 + seat / 2, -14, 0), size=2.6)
    p.note(J(seat + 140 + 40, -hb, 0), 244, 58, "Front piece")
    p.number(16, 27, 1), p.text(21, 25.8, "Push each cross on once: line it up on the first 2 mm, then push it to the mark. Coax slot to the left.", 3.1)
    p.number(16, 19, 2), p.text(21, 17.8, "Slide the MastAdapter on the middle of the joiner, then push both boom pieces on until they touch it.", 3.1)
    p.text(238, 101, "The adapter fits in four\npositions, 90° apart. Turn it\nfor the other polarization.\nMast tips of 5 to 7 mm go\nthrough the joiner itself.", 2.9)
    p.finish()


def elements(b, band):
    ant, g = b["ANTENNAS"][band], b["g"]
    P = b["antenna"](band)
    p = Page(b, f"Elements_{band}", f"3  Elements: {BANDS[band]} antenna",
             "Each element has two spreaders that cross beside the boom, and one wire loop.")
    turn = App.Placement(V(0, 0, 0), b["TURN"])
    off, zl, zh, rt, rw = b["off"], b["zl"], b["zh"], b["rt"], b["rw"]
    C, m = ant["loops"][0], g("WireHoleMargin")
    D = C * math.sqrt(2) / 4
    T = lambda s: placed(s, turn.multiply(s.Placement))
    E, N, W_, S_ = V(off + D / 2, off, zl), V(off, off + D / 2, zh), V(off - D / 2, off, zl), V(off, off - D / 2, zh)
    low = b["rod"](W_ - V(m, 0, 0), E + V(m, 0, 0), rt, rt - 1)
    high = b["rod"](S_ - V(0, m, 0), N + V(0, m, 0), rt, rt - 1)
    cross, stub = placed(b["clip"].Shape, App.Placement()), b["square_tube"](-25, 95)
    s = 1 / 7 if band == "2m" else 1 / 2.5
    v = View(p, [T(x) for x in [low, high, cross, b["square_tube"](-10, 60)] + b["path"]([E, N, W_, S_, E], rw)],
             scale=s, x=72, y=105, **FRONT)
    q = lambda pt: v.at(turn.multVec(pt))
    p.text(12, 178, "Reflector, seen from the front, " + ("1:7" if band == "2m" else "1:2.5"), 3.8, bold=True)
    a, c = q(W_ - V(m, 0, 0)), q(E + V(m, 0, 0))
    p.hdim(a, c, v.box[1] - 9, str(round(D + 2 * m)), a[1] - 2)
    p.hdim(q(E), c, a[1] + 11, str(round(m)))
    n1, n2 = q((N + E) * 0.5), q((W_ + N) * 0.5)
    p.text(n1[0] + 3, n1[1] + 3, f"side {C / 4:.0f}", 3.2)
    p.note(n2, 14, n2[1] + 16, f"wire loop {C}")
    p.text(72, v.box[1] - 16, "Lengths of the other elements: see the table.", 2.9, "middle", GREY)
    rows = [("Element", "Spreaders", "Loop", "Cut wire")]
    drv = ant["loops"][1]
    diag = lambda L: round(L * math.sqrt(2) / 4 + 2 * m)
    rows += [("Reflector", f"2 x {diag(ant['loops'][0])}", str(ant["loops"][0]), str(ant["loops"][0] + 30)),
             ("Driven", f"{diag(drv)} and {round(drv * math.sqrt(2) / 4 + m - g('FeedCornerOffset'))} *", str(drv), str(drv + 80)),
             ("Director 1", f"2 x {diag(ant['loops'][2])}", str(ant["loops"][2]), str(ant["loops"][2] + 30)),
             ("Director 2", f"2 x {diag(ant['loops'][3])}", str(ant["loops"][3]), str(ant["loops"][3] + 30))]
    p.table(158, 58, (28, 38, 22, 24), rows)
    p.text(158, 28, "* The short one is the feed spreader: one wire hole only, the other end goes\n  into the FeedBox (sheet 4). All lengths are provisional until the single-loop\n  test in BUILD.md.", 2.9)
    # clip in: spreaders pulled out to the front
    cut = lambda dz, ax, half: b["rod"](V(off, off, dz) - ax * half, V(off, off, dz) + ax * half, rt, rt - 1)
    up1, up2 = 45, 78
    w = View(p, [T(x) for x in (stub, cross, cut(zl + up1, V(1, 0, 0), 62), cut(zh + up2, V(0, 1, 0), 55))],
             scale=0.66, x=208, y=126, **iso(-38, 25))
    z = lambda x, y, zz: w.at(turn.multVec(V(x, y, zz)))
    p.text(158, 178, "Clip in from the front, 1:1.5", 3.8, bold=True)
    p.arrow(z(off, off, zl + up1 - 6), z(off, off, zl + 9), size=3), p.arrow(z(off, off + 32, zh + up2 - 5), z(off, off + 32, zh + 14), size=3)
    e = z(off + 62, off, zl + up1)
    p.number(e[0] + 1, e[1] + 7, 1), p.text(e[0] + 5.5, e[1] + 5.7, "horizontal spreader first", 3.1)
    e = z(off, off + 55, zh + up2)
    p.number(e[0] + 6, e[1] + 3, 2), p.text(e[0] + 10.5, e[1] + 1.7, "then the vertical one", 3.1)
    p.note(z(-20, 4, 5), 158, 88, "V-slot for the coax")
    p.note(z(-b["bwid"] / 2, 2, -18), 158, 158, "boom, reflector end")
    p.finish()


def feed(b, conn):
    g, off = b["g"], b["off"]
    p = Page(b, f"Feed_{conn}", f"4  Feed point: {SOCKETS[conn]}",
             "The same for 2 m and 70 cm. The driven feed spreader ends in the FeedBox, whose centre is the loop corner.")
    A = b["antenna"]("70cm", conn)
    turn = App.Placement(V(0, 0, 0), b["TURN"])
    # local frame of the FeedBox: tube along X, floor on Z = 0, lid on top
    box = placed(b["feed"].Shape, App.Placement())
    co, wb = g("FeedCornerOffset"), g("Bore") + 2 * g("SocketWall")
    top, zb = wb + 2 * g("BncRoom"), wb + g("BncRoom")
    lid = placed(b["lid"].Shape, App.Placement(V(co, 0, top + 1.5 + 22), App.Rotation(V(1, 0, 0), 180)))
    tube = b["rod"](V(-62, 0, wb / 2), V(0, 0, wb / 2), b["rt"], b["rt"] - 1)
    c = V(co, 0, wb / 2)
    s2 = math.sqrt(0.5)
    wires = [b["rod"](c + V(-s2, sg * s2, 0) * 6, c + V(-s2, sg * s2, 0) * 52, b["rw"]) for sg in (1, -1)]
    ends = [b["rod"](c + V(-1.5, sg * 4, 0), V(co - 1.5, sg * 2.5, zb), b["rw"]) for sg in (1, -1)]
    xp = co - g("FeedPanel") - g("FeedFloor")
    R = b["rod"]
    if conn == "BNC":
        plug = [R(V(xp - 12, 0, zb), V(xp + 9, 0, zb), 4.7), R(V(xp + 2.5, 0, zb), V(xp + 4.5, 0, zb), 7), R(V(xp - 1.5, 0, zb), V(xp, 0, zb), 7)]
    else:
        plug = [R(V(xp - 46, 0, zb), V(xp + 8, 0, zb), 1.3)]
    v = View(p, [box, lid, tube] + wires + ends + plug, scale=1.25, x=83, y=112, **iso(-125, 32))
    p.text(12, 178, "FeedBox with open lid, 1.25:1", 3.8, bold=True)
    q = lambda x, y, z: v.at(V(x, y, z))
    p.note(q(co, 0, top + 1.5 + 22), 98, 171, "FeedLid, on the reflector\nside. Press it in last.")
    p.note(q(-50, 0, wb / 2 + 2), 14, 44, "Driven feed spreader: push it in to the stop,\nfix the box with a drop of superglue")
    k = c + V(-s2, -s2, 0) * 44
    p.note(q(k.x, k.y, k.z), 14, 33, "Loop wire, through the 3.2 mm hole at the tube side")
    p.note(q(xp - 8, 0, zb) if conn == "BNC" else q(xp - 30, 0, zb), 14, 166, "BNC socket, points to the boom" if conn == "BNC" else "Thin coax through the BNC hole,\ncable tie inside")
    # section in the plane of tube and socket
    half = Part.makeBox(200, 100, 100, V(-100, 0, -10))
    sec = [x.common(half) for x in [box, tube]] + [x for x in plug + ends[:1]]
    lid2 = placed(b["lid"].Shape, App.Placement(V(co, 0, top + 1.5), App.Rotation(V(1, 0, 0), 180)))
    sec.append(lid2.common(half))
    if conn == "BNC":
        w = View(p, sec, (0, -1, 0), (1, 0, 0), 1.45, 214, 126)
        S = lambda x, z: w.at(V(x, 0, z))
        p.text(158, 178, "Cut through the middle, 1.45:1", 3.8, bold=True)
        p.note(S(co, wb / 2), 176, 82, "Well: knot or cable tie on both wire ends")
        p.note(S(co - 1, zb - 5), 216, 74, "About 15 mm of wire up to the socket")
        p.note(S(xp + 3.5, zb + 6), 160, 168, "Nut and ground tag inside")
        p.note(S(0, wb / 2 + 2), 160, 90, "Tube stop")
        p.text(158, 62, "One wire end goes to the centre pin, the other to the ground tag.\nAdd the coax plug from the boom side.", 3.2)
    else:
        # the driven cross with the socket, pulled apart along the boom
        cross = placed(b["driven"].Shape, turn)
        base = A["ConnectorLid_"][1]
        zc = A["Cross2"][1].Base.z
        cl = placed(b["connlid"].Shape, turn.multiply(App.Placement(base.Base - V(0, 0, zc) + V(0, 0, 32), base.Rotation)))
        bw = g("BigChamber") + 2 * g("FeedWall")
        bx, by = b["sov"] / 2 - 1 - bw / 2, -b["sov"] / 2 - bw / 2 + 0.5
        T = lambda s: placed(s, turn.multiply(s.Placement))
        sock = [T(R(V(bx, by, -55), V(bx, by, -34), 7.9)), T(R(V(bx, by, -37), V(bx, by, -34), 11))]
        stub = T(b["square_tube"](-60, 150))
        th = T(R(V(bx + 15, by, 17.5), V(bx + 55, by, 17.5), 1.3))
        w = View(p, [cross, cl, stub, th] + sock, scale=0.8, x=216, y=128, **iso(112, 22))
        S = lambda px, py, pz: w.at(turn.multVec(V(px, py, pz)))
        p.text(158, 178, "DrivenCross on the boom, 1:1.25", 3.8, bold=True)
        p.note(S(bx, by, -45), 222, 82, "SO-239 or N socket, 5/8 inch-24 thread,\npoints to the reflector")
        p.note(S(bx, by, 57), 158, 92, "ConnectorLid")
        p.note(S(bx + 50, by, 17.5), 176, 78, "Thin coax to the FeedBox")
        p.note(S(4, 7.7, 80), 160, 166, "Boom, front end")
        p.text(158, 62, "The nut is inside the chamber. Solder the thin coax to the socket and in the\nFeedBox to the two wire ends. Put a cable tie on it inside both boxes, and tape\n"
               "it to the spreader. Length: 450 mm for 2 m, 230 mm for 70 cm, trim to fit.", 3.1)
    p.finish()


def coax(b, band, conn):
    ant = b["ANTENNAS"][band]
    P = world(b, b["antenna"](band, conn))
    c = [V(p.z, p.x, p.y) for p in b["COAX_PATH"][band, conn]]          # corners of the coax, as TURN places them
    p = Page(b, f"Coax_{band}_{conn}", f"5  Coax: {BANDS[band]} antenna, {SOCKETS[conn]}",
             "The coax goes through the V-slot of the driven cross, along the boom to the mast, and straight down.")
    s = 1 / 9 if band == "2m" else 1 / 4
    v = View(p, list(P.values()), scale=s, x=72, y=112, **SIDE)
    q = lambda x, z: v.at(V(x, 0, z))
    p.text(12, 182, "Whole antenna, " + ("1:9" if band == "2m" else "1:4"), 3.8, bold=True)
    xm, tape = c[-1].x, ant["tape"]
    t = q(xm, -tape)
    p.tag(t, t[0] - 14, t[1] - 9, 5)
    t = q((ant["planes"][1] + xm) / 2, 0) if band == "2m" else q(ant["planes"][1] + 14, -4)
    p.tag(t, t[0] + 4, t[1] + (14 if band == "2m" else 26), 4)
    p.note((q(xm, 0)[0], v.box[1] + 5), q(xm, 0)[0] + 10, v.box[1] + 4, "down the mast to the radio")
    # detail at the driven cross
    r = 150 if band == "2m" else 105
    zc = ant["planes"][1]
    keep = Part.makeBox(r + 48, 1.55 * r, 1.25 * r, V(zc - r, -r * 0.6, -r * 0.45))
    names = [n for n in P if n in ("Cross2", "BoomTubes", "Diagonals", "Coax", "ConnectorLid_", "SocketAndPlug", "ThinCoax")]
    near = [P[n].common(keep) for n in names]
    near = [x for x in near if x.Solids]
    w = View(p, near, scale=0.5 if band == "2m" else 0.67, x=214, y=122, **iso(-58, 24))
    S = lambda x, y, z: w.at(V(x, y, z))
    p.text(140, 182, "At the driven cross, " + ("1:2" if band == "2m" else "1:1.5"), 3.8, bold=True)
    if conn == "BNC":
        n = ["Tape the coax to the reflector side of the feed spreader.",
             "Lead it over the boom behind the driven cross, about 5 cm high. Bend radius: 25 mm or more.",
             "Press it into the V-slot of the driven cross, from the reflector side to the front."]
        t = S(c[-7].x, r * 0.65, c[-7].z)
        p.tag(t, t[0] + 10, t[1] + 12, 1)
        t = S(c[-5].x, (c[-5].y + c[-6].y) / 2, c[-5].z)
        p.tag(t, t[0] - 14, t[1] + 8, 2)
    else:
        n = ["The coax plugs into the socket on the driven cross.",
             "Lead it back in a turn beside the plug. Bend radius: 25 mm or more.",
             "Press it into the V-slot of the driven cross, from the reflector side to the front."]
        t = S(c[0].x + 20, c[0].y, c[0].z - 11)
        p.tag(t, t[0] + 2, t[1] - 14, 1)
        t = S(c[2].x + 9, c[2].y, c[2].z)
        p.tag(t, t[0] - 14, t[1] - 8, 2)
    slot = ant["planes"][1] - (b["zl"] + b["zh"]) / 2 + 5
    t = S(slot, -b["sov"] / 2 - 14, 0)
    p.tag(t, t[0] - 6 if conn == "BNC" else t[0] + 26, t[1] - 16 if conn == "BNC" else t[1] - 20, 3)
    n += ["Lead it beside the boom to the mast. Up to here, not more than about 10 cm of extra coax."
          if conn == "BNC" else "Lead it beside the boom to the mast, without extra length.",
          "Tape it to the mast just below the adapter and lead it straight down."]
    if conn == "SO239":
        n.append("The thin coax runs to the FeedBox. Tape it to the feed spreader.")
        t = S(ant["planes"][1] - 8, 85 if band == "70cm" else 150, b["off"])
        p.tag(t, t[0] + 12, t[1] + 9, 6)
    for i, row in enumerate(n):
        y = 58 - i * 7.6
        p.number(143, y + 1.2, i + 1), p.text(148.5, y, row, 2.9)
    p.finish()


def build(b):
    for band in b["ANTENNAS"]:
        overview(b, band)
        boom(b, band)
        elements(b, band)
    for conn in SOCKETS:
        feed(b, conn)
        for band in b["ANTENNAS"]:
            coax(b, band, conn)
