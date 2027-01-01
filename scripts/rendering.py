"""Pictures for the guides, used by render_images.py (quad) and render_yagi.py. Needs the FreeCAD GUI.

IMAGE_DIR sets the target folder. IMAGES="rib_preview mount_preview" selects pictures, "sheets" the drawing sheets.
"""
import math
import os
import FreeCAD as App
import FreeCADGui as Gui
from FreeCAD import Vector as V
from PySide6 import QtCore, QtGui, QtSvg
from pivy import coin  # noqa: F401  getCameraNode() needs the loaded wrapper

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("IMAGE_DIR", os.path.join(ROOT, "img"))
ONLY = os.environ.get("IMAGES", "").split()
ORANGE, BLUE, GREEN = (0.85, 0.42, 0.07), (0.16, 0.42, 0.68), (0.25, 0.60, 0.27)
SAND, SAGE, GREY = (0.78, 0.60, 0.26), (0.45, 0.68, 0.45), (0.85, 0.85, 0.88)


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


def sheet(src, name):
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
