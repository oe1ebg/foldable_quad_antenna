"""The two drawing sheets of the 2 m Yagi: positions and cut lengths, and the feed point. build_yagi.py calls build()."""
from FreeCAD import Vector as V
from drawing_pages import BLUE, GREY, Page, View, iso, moved, placed

TOP = dict(direction=(0, 0, 1), xdir=(1, 0, 0))            # boom to the right, seen from above


def shapes(b):
    return {n: placed(w.Shape, p) if c is None else w for n, (w, p, c) in b["parts"].items()}


def overview(b):
    s, g, first = shapes(b), b["g"], b["FIRST"]
    p = Page(b, "Yagi_2m_Overview", "1  Yagi 2 m: positions and cut lengths",
             "Seen from above, elements horizontal. The dimensions go from the rear end of the boom to the left end of each part.")
    v = View(p, [x for n, x in s.items() if n not in ("BncPlug", "BncSocket", "RingTerminals")], scale=1 / 7.5, x=92, y=112, **TOP)
    end = v.at(V(0, 0, 0))
    cp, n = g("ClipPlane"), b["PLANES"]
    starts = [("Reflector", first + n[0], first + n[0] - cp), ("Driven element", first + n[1], first + n[1] + g("HolderRear")),
              ("", None, b["MAST"]), ("Director 1", first + n[2], first + n[2] - cp),
              ("Director 2", first + n[3], first + n[3] + cp - g("ClipSleeveLength"))]
    for i, (name, axis, start) in enumerate(starts):
        if axis:
            p.text(v.at(V(axis, 0, 0))[0], v.box[3] + 2.5, name, 3.4, "middle", bold=True)
        x, y = v.at(V(start, 0, 0))[0], v.box[1] - 5 - 5.6 * i
        p.line((x, end[1] - 2), (x, y - 1.2), GREY, 0.12)
        p._dim((end[0], y), (x, y), f"{round(start, 1):g}" if i == 1 else f"{start:.0f}")
    p.line((end[0], end[1] - 2), (end[0], v.box[1] - 5 - 5.6 * 4 - 1.2), GREY, 0.12)
    m = v.at(V(b["MAST"] + 20, -g("SleeveOuter") / 2, 0))
    p.note(m, m[0] - 5, m[1] - 20, "MastSleeve")
    f = v.at(V(first + n[1] - 15, 0, 0))
    p.note(f, f[0] - 8, f[1] + 22, "FeedHolder: BNC\nto the reflector", "end")
    tip = v.at(V(b["L"], 0, 0))
    p.arrow((tip[0] + 5, tip[1]), (tip[0] + 22, tip[1]))
    p.text(tip[0] + 4, tip[1] + 3, "Radiation", 3.2, color=BLUE)
    a, k = b["LENGTHS"], b["DRIVEN"]
    p.table(192, 176, (58, 18, 18), [("Cut", "Pieces", "mm"), (f"Boom, square {g('BoomWidth'):g} x {g('BoomWall'):g}", "1", f"{b['L']:g}"),
            ("Reflector", "1", str(a[0])), ("Driven element, half", "2", str(k)), ("Director 1", "1", str(a[2])), ("Director 2", "1", str(a[3]))])
    p.table(192, 138, (76, 18), [("Distance from the reflector axis", "mm"), ("Driven element", str(n[1])), ("Director 1", str(n[2])), ("Director 2", str(n[3]))])
    p.text(192, 112, f"Elements: aluminium tube {g('ElementDiameter'):g} x {g('ElementWall'):g} mm.\n"
           f"Mark the middle of each element and clip it in there.\n"
           f"Each driven half goes in up to the stop; its end is\n{g('TubeStart'):.0f} mm from the middle of the antenna.\n"
           "Trim both halves in the same way, in steps of 2 mm.", 3)
    p.text(192, 84, "Turn the flat end of each ElementClip to the nearer\nend of the boom. This leaves room for the BoomCaps.", 3)
    View(p, v, scale=1 / 13, x=240, y=46, **iso(-60, 28))
    p.finish("Yagi 2 m")


def feed(b):
    s, g = shapes(b), b["g"]
    p = Page(b, "Yagi_2m_Feed", "2  Yagi 2 m: feed point", "Left: assembly, parts lifted. Right: closed, with the plug in place. Lower right: section through the element axis.")
    x0 = b["FIRST"] + b["PLANES"][1]
    box = b["block"]
    near = box(x0 - 75, x0 + 45, -95, 95, -40, 90)
    boom, el = s["Boom"].common(near), s["Elements"].common(near)
    lift = {"FeedCover_": 42, "ORings": 58, "Thumbscrews": 64, "Couplings": 0, "CableTies": 0, "RingTerminals": 0}
    items = [boom, s["FeedHolder_"], s["BncSocket"], el] + [moved(s[n], V(0, 0, z)) for n, z in lift.items()]
    v = View(p, items, scale=0.78, x=82, y=118, **iso(215, 32))
    at, a, yc = (lambda x, y, z: v.at(V(x0 + x, y, z))), g("FeedAxis"), g("ScrewPosition")
    for i, q in enumerate([(0, 18, a + 5), (0, -g("TiePosition"), a + 7), (0, yc, g("RoofTop") + 64 + 6), (0, 0, g("RoofTop") + 42), (-28, 0, g("BncAxis")), (0, -50, a + 5)]):
        t = at(*q)
        p.tag(t, *((14, 60 + 21 * i) if i in (2, 4) else (150, 62 + 19 * i)), i + 1)
    closed = [boom, el] + [s[n] for n in ("FeedHolder_", "FeedCover_", "Thumbscrews", "ORings", "CableTies", "BncPlug")]
    View(p, closed, scale=0.5, x=222, y=150, **iso(215, 32))
    half = box(x0, x0 + 90, -95, 95, -40, 90)
    View(p, [x.common(half) for n, x in s.items() if n in ("Boom", "Elements", "FeedHolder_", "FeedCover_", "Couplings", "Thumbscrews", "ORings", "RingTerminals")],
         direction=(-1, 0, 0), xdir=(0, -1, 0), scale=0.62, x=222, y=92)
    for i, row in enumerate(["Brass coupling: hexagon into the pocket, M4 ring terminal on its end thread", "Cable tie between the small ribs, head below the cover",
                             "Thumbscrew M4 with O-ring: clamps the element, holds the cover", "FeedCover, stays on in the field",
                             "BNC socket, points to the reflector", "Printed guide: takes the bending of the element"]):
        x, y = (18 if i % 2 == 0 else 158), 42 - (i // 2) * 8.5
        p.number(x, y + 1.2, i + 1), p.text(x + 5.5, y, row, 3)
    p.finish("Yagi 2 m")


def build(b):
    overview(b)
    feed(b)
