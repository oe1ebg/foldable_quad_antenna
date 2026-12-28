"""Renders the pictures in img/ from Quad_OE1EBG.FCStd.

Run: just images   (all pictures; IMAGES="rib_preview mount_preview" selects some)
"""
import math
import os
import traceback
import FreeCAD as App
import FreeCADGui as Gui
import Part
from FreeCAD import Vector as V
from pivy import coin  # noqa: F401  getCameraNode() needs the loaded wrapper

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("IMAGE_DIR", os.path.join(ROOT, "img"))
ONLY = os.environ.get("IMAGES", "").split()
ORANGE, BLUE, GREEN = (0.85, 0.42, 0.07), (0.16, 0.42, 0.68), (0.25, 0.60, 0.27)
SAND, SAGE, GREY = (0.78, 0.60, 0.26), (0.45, 0.68, 0.45), (0.85, 0.85, 0.88)

src = App.openDocument(os.path.join(ROOT, "Quad_OE1EBG.FCStd"), True)
P = src.Parameters
g = lambda n: getattr(P, n).Value


def part(name):
    s = src.getObject(name).Shape.copy()
    s.Placement = App.Placement()
    return s


def render(name, items, eye, target, angle, size=(1600, 1000), up=V(0, 0, 1)):
    """items: (shape, color). Camera at eye, looking at target, vertical opening angle in degrees."""
    if ONLY and name not in ONLY:
        return
    doc = App.newDocument("Scene")
    for shape, color in items:
        o = doc.addObject("Part::Feature", "Item")
        o.Shape = shape
        v = o.ViewObject
        v.ShapeColor, v.DisplayMode, v.Deviation, v.AngularDeflection = color, "Flat Lines", 0.05, 10
        v.LineWidth, v.LineColor = 1, (0.15, 0.15, 0.15)
    doc.recompute()
    view = Gui.getDocument(doc.Name).activeView()
    view.setCameraType("Perspective")
    z = (eye - target).normalize()
    x = up.cross(z).normalize()
    y = z.cross(x)
    cam = view.getCameraNode()
    cam.position.setValue(*eye)
    cam.orientation.setValue(*App.Rotation(x, y, z, "ZXY").Q)
    cam.heightAngle.setValue(math.radians(angle))
    dist = (eye - target).Length
    cam.focalDistance.setValue(dist)
    cam.nearDistance.setValue(dist / 20)
    cam.farDistance.setValue(dist * 20)
    view.saveImage(os.path.join(OUT, name + ".png"), *size, "White")
    App.closeDocument(doc.Name)
    print("rendered", name)


def at(shape, x, y, z=0):
    s = shape.copy()
    s.translate(V(x, y, z))
    return s


try:
    # ---- crosses, feed box and their lids
    render("mount_preview", [
        (at(part("ClipCross"), 0, 0), BLUE), (at(part("DrivenCross"), 70, 0), GREEN),
        (at(part("FeedBox"), 150, 0), ORANGE), (at(part("FeedLid"), 158, 45), SAND),
        (at(part("ConnectorLid"), 105, -45), SAGE)],
        V(-190, -330, 250), V(80, 0, 14), 17, (1400, 750))

    # ---- ClipCross cut open: view on the wall with two crush ribs, and the boom end before it goes in
    cross, w, L, b = part("ClipCross"), g("ClipBoomWidth"), g("ClipSleeveLength"), g("ClipBore")
    half = cross.common(Part.makeBox(100, 100, 100, V(-100, -50, -10)))
    ribs = half.common(Part.makeBox(b, b - 2, L, V(-b / 2, 1 - b / 2, 0)))        # the part that stands out of the walls
    boom = Part.makeBox(w, w, 30, V(-w / 2, -w / 2, 0)).cut(
        Part.makeBox(w - 2 * g("BoomWall"), w - 2 * g("BoomWall"), 30, V(-w / 2 + g("BoomWall"), -w / 2 + g("BoomWall"), 0)))
    render("rib_preview", [(half.cut(ribs), BLUE), (ribs, ORANGE), (at(boom, 0, 0, L + 6), GREY)],
           V(170, -75, 75), V(-8, 0, 33), 22, (1000, 1000))

    # ---- both mast adapters, same scale
    render("mast_adapters", [(at(part("MastAdapter"), 0, 0, 12.6), ORANGE),
                             (at(part("MastAdapterSmall"), 0, -55, g("SmallThickness") / 2), BLUE)],
           V(-90, -260, 210), V(38, -24, 10), 24, (1400, 800))

except Exception:
    traceback.print_exc()      # FreeCAD stays open after an error, so report it and quit
finally:
    for name in list(App.listDocuments()):
        App.closeDocument(name)
    Gui.getMainWindow().close()
