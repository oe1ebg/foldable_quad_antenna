"""Renders the pictures in img/ from Quad_OE1EBG.FCStd.

Run: just images   (all pictures; IMAGES="rib_preview mount_preview" selects some, "sheets" the drawing sheets)
"""
import math
import os
import traceback
import FreeCAD as App
import FreeCADGui as Gui
import Part
from FreeCAD import Vector as V
from PySide6 import QtCore, QtGui, QtSvg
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


def render(name, items, eye, target, angle, size=(1600, 1000), up=V(0, 0, 1), edges=True):
    """items: (shape, color). Camera at eye, looking at target, vertical opening angle in degrees."""
    if ONLY and name not in ONLY:
        return
    doc = App.newDocument("Scene")
    for shape, color in items:
        o = doc.addObject("Part::Feature", "Item")
        o.Shape = shape
        v = o.ViewObject
        v.ShapeColor, v.DisplayMode, v.Deviation, v.AngularDeflection = color, "Flat Lines" if edges else "Shaded", 0.05, 10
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


def sheet(name):
    """A drawing sheet as a picture. The whole page is one SVG symbol, see drawing_pages.py."""
    if ONLY and "sheets" not in ONLY:
        return
    image = QtGui.QImage(1782, 1260, QtGui.QImage.Format_RGB32)          # A4, 6 pixels per mm
    image.fill(QtCore.Qt.white)
    painter = QtGui.QPainter(image)
    painter.setRenderHint(QtGui.QPainter.Antialiasing)
    QtSvg.QSvgRenderer(src.getObject(name + "Notes").Symbol.encode()).render(painter)
    painter.end()
    image.save(os.path.join(OUT, "sheet_" + name + ".png"))
    print("rendered", name)


def at(shape, x, y, z=0):
    s = shape.copy()
    s.translate(V(x, y, z))
    return s


try:
    # ---- the drawing sheets that BUILD.md shows
    for name in ("Overview_2m", "Boom_2m", "Elements_2m", "Feed_BNC", "Feed_SO239", "Coax_2m_BNC", "Coax_2m_SO239"):
        sheet(name)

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
           V(-90, -260, 210), V(36, -22, 10), 21, (1400, 800))

    # ---- the 2 m assembly: boom along X, reflector at low X, mast down
    asm = src.getObject("Antenna2m")
    COLORS = {"BoomTubes": GREY, "Diagonals": (0.93, 0.93, 0.93), "WireLoops": (0.95, 0.75, 0.05),
              "SocketAndPlug": (0.7, 0.7, 0.72), "Coax": (0.1, 0.1, 0.1), "Mast": (0.35, 0.35, 0.38)}
    scene = {o.Name: (Part.getShape(asm, o.Name + "."), COLORS.get(o.Name, ORANGE)) for o in asm.Group}
    O = asm.Placement.Base                                                 # rear boom end
    whole = list(scene.values())
    render("assembly_preview", whole, O + V(-2100, -2700, 900), O + V(440, 0, -470), 27, (1200, 1400), edges=False)
    render("assembly_detail", whole, O + V(-60, -760, 330), O + V(270, 0, 0), 38, edges=False)
    c = O + V(325, 0, 0)
    render("coax_clip", whole, c + V(200, -270, 150), c + V(12, 0, 14), 32, (1400, 1000), edges=False)
    feed = [v for k, v in scene.items() if k != "FeedLid_"]
    f = scene["FeedBox_"][0].BoundBox.Center
    render("assembly_feed", feed, f + V(-260, -110, 120), f + V(-5, -25, 0), 26, edges=False)

except Exception:
    traceback.print_exc()      # FreeCAD stays open after an error, so report it and quit
finally:
    for name in list(App.listDocuments()):
        App.closeDocument(name)
    Gui.getMainWindow().close()
