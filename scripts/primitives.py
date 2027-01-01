"""Parametric Part primitives for build_yagi.py: every size and position is an expression on the VarSet "Parameters".

build_quad.py has its own, older copy of the same helpers.
"""
import re
import FreeCAD as App
from FreeCAD import Vector as V

XP = App.Rotation(V(0, 1, 0), 90)    # cylinder axis Z -> +X
YP = App.Rotation(V(1, 0, 0), -90)   # -> +Y
YM = App.Rotation(V(1, 0, 0), 90)    # -> -Y
HALF_TURN = App.Rotation(V(0, 0, 1), 180)


class Model:
    def __init__(self, name):
        self.doc = App.newDocument(name)
        self.P = self.doc.addObject("App::VarSet", "Parameters")

    # ---- parameters
    def param(self, name, value, group, tip="", kind="Length"):
        self.P.addProperty("App::Property" + kind, name, group, tip)
        setattr(self.P, name, value)

    def derived(self, name, expr, tip=""):
        self.P.addProperty("App::PropertyLength", name, "Derived", tip)
        self.P.setExpression(name, expr)

    def g(self, name):
        return getattr(self.P, name).Value

    def q(self, expr):
        names = sorted(self.P.PropertiesList, key=len, reverse=True)
        return re.sub(r"\b(" + "|".join(names) + r")\b", r"Parameters.\1", expr)

    # ---- solids
    def place(self, o, x="0 mm", y="0 mm", z="0 mm", rot=None):
        if rot:
            o.Placement = App.Placement(V(0, 0, 0), rot)
        for a, e in zip("xyz", (x, y, z)):
            if e != "0 mm":
                o.setExpression("Placement.Base." + a, self.q(e))
        return o

    def box(self, name, l, w, h, x="0 mm", y="0 mm", z="0 mm"):
        o = self.doc.addObject("Part::Box", name)
        for prop, e in (("Length", l), ("Width", w), ("Height", h)):
            o.setExpression(prop, self.q(e))
        return self.place(o, x, y, z)

    def span(self, name, x0, x1, y0, y1, z0, z1):
        """Box between two corners."""
        return self.box(name, f"({x1}) - ({x0})", f"({y1}) - ({y0})", f"({z1}) - ({z0})", x0, y0, z0)

    def cyl(self, name, d, h, x="0 mm", y="0 mm", z="0 mm", rot=None):
        o = self.doc.addObject("Part::Cylinder", name)
        o.setExpression("Radius", self.q(f"({d}) / 2"))
        o.setExpression("Height", self.q(h))
        return self.place(o, x, y, z, rot)

    def rbox(self, name, l, w, h, r, x="0 mm", y="0 mm", z="0 mm"):
        """Box with rounded vertical edges (radius r)."""
        parts = [self.box(name + "A", l, f"({w}) - 2 * ({r})", h, x, f"({y}) + ({r})", z),
                 self.box(name + "B", f"({l}) - 2 * ({r})", w, h, f"({x}) + ({r})", y, z)]
        xs, ys = (f"({x}) + ({r})", f"({x}) + ({l}) - ({r})"), (f"({y}) + ({r})", f"({y}) + ({w}) - ({r})")
        parts += [self.cyl(f"{name}C{i}", f"2 * ({r})", h, xs[i % 2], ys[i // 2], z) for i in range(4)]
        return self.fuse(name, parts)

    def fuse(self, name, parts):
        o = self.doc.addObject("Part::MultiFuse", name)
        o.Shapes, o.Refine = parts, True
        return o

    def cut(self, name, base, tools):
        o = self.doc.addObject("Part::Cut", name)
        o.Base, o.Tool, o.Refine = base, self.fuse(name + "Tools", tools), True
        return o

    # ---- both sides of a part that looks the same after half a turn around Z
    def spans(self, name, x0, x1, y0, y1, z0, z1):
        return [self.span(name + "L", x0, x1, y0, y1, z0, z1),
                self.span(name + "R", f"-({x1})", f"-({x0})", f"-({y1})", f"-({y0})", z0, z1)]

    def bars(self, name, d, h, y, z):
        """Cylinders along +Y and -Y that start at y and -y."""
        return [self.cyl(name + "L", d, h, y=y, z=z, rot=YP), self.cyl(name + "R", d, h, y=f"-({y})", z=z, rot=YM)]

    def hexes(self, name, flats, h, y, z, turn):
        """Hexagonal prisms along +Y and -Y, a flat on top and then turned around their axis."""
        out = []
        for tag, sign in (("L", ""), ("R", "-")):
            p = self.doc.addObject("Part::Prism", f"{name}{tag}Prism")
            p.Polygon = 6
            p.setExpression("Circumradius", self.q(f"({flats}) / 2 / cos(30 deg)"))
            p.setExpression("Height", self.q(h))
            p.Placement = App.Placement(V(0, 0, 0), YP if tag == "L" else HALF_TURN.multiply(YP))
            c = self.doc.addObject("Part::Compound", name + tag)
            c.Links = [p]
            c.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(0, 1, 0), 1))
            c.setExpression("Placement.Rotation.Angle", self.q(f"{sign}{turn}"))
            out.append(self.place(c, y=f"{sign}({y})", z=z))
        return out

    def ribs(self, tag, bore, play, grip, radius, lead, inset, h, z0="0 mm"):
        """Round crush ribs along Z on the -X and -Y walls of a square bore. They press the boom against the
        other two walls. They start `inset` inside both ends and rise as half ellipsoids, so the boom aligns first."""
        p = f"({play} + {grip})"                                    # rib height above the wall
        c = f"-({bore} / 2 + {radius} - {p})"
        rise = f"({lead} * sqrt(1 - pow(1 - {p} / {radius}; 2)))"   # the ellipsoid leaves the wall here
        lo, hi = f"{z0} + {inset} + {rise}", f"{z0} + {h} - {inset} - {rise}"
        out = []
        for i, e in enumerate((f"{bore} / 4", f"-{bore} / 4")):
            for axis, x, y in (("X", c, e), ("Y", e, c)):
                t = f"{tag}Rib{axis}{i}"
                out.append(self.cyl(t, f"2 * {radius}", f"({hi}) - ({lo})", x, y, lo))
                for end, z in (("Bottom", lo), ("Top", hi)):
                    o = self.doc.addObject("Part::Ellipsoid", t + end)
                    for prop, v in (("Radius1", lead), ("Radius2", radius), ("Radius3", radius)):
                        o.setExpression(prop, self.q(v))
                    out.append(self.place(o, x, y, z))
        return out
