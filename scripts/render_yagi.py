"""Renders the Yagi pictures in img/ from Yagi_OE1EBG.FCStd. Run: just images-yagi"""
import os
import sys
import traceback
import FreeCAD as App
import FreeCADGui as Gui
import Part
from FreeCAD import Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rendering import BLUE, GREEN, GREY, ORANGE, ROOT, SAGE, SAND, at, render, sheet

try:
    src = App.openDocument(os.path.join(ROOT, "Yagi_OE1EBG.FCStd"), True)
    asm = src.getObject("Yagi2m")
    PRINTED = {"FeedCover_": SAGE, "MastSleeve_": BLUE, "BoomCapRear": SAND, "BoomCapFront": SAND}
    BOUGHT = {"Boom": GREY, "Elements": (0.72, 0.76, 0.8), "Couplings": (0.85, 0.65, 0.13), "Thumbscrews": (0.3, 0.3, 0.3), "ORings": (0.75, 0.2, 0.15),
              "RingTerminals": (0.6, 0.62, 0.66), "CableTies": (0.15, 0.15, 0.15), "BncSocket": (0.6, 0.62, 0.66), "BncPlug": (0.75, 0.75, 0.78)}
    scene = {o.Name: (Part.getShape(asm, o.Name + "."), {**PRINTED, **BOUGHT}.get(o.Name, ORANGE)) for o in asm.Group}
    O = asm.Placement.Base                                                 # rear boom end
    for name in ("Yagi_2m_Overview", "Yagi_2m_Feed"):
        sheet(src, name)
    render("yagi_assembly", list(scene.values()), O + V(-900, -1700, 1100), O + V(480, 20, -20), 27, edges=False)

    f = O + V(339, 0, 20)
    lift = {"FeedCover_": 34, "ORings": 48, "Thumbscrews": 54}
    near = Part.makeBox(150, 190, 140, O + V(339 - 75, -95, -40))
    close = {n: (s.common(near) if n in ("Boom", "Elements") else s, c) for n, (s, c) in scene.items()
             if n in ("Boom", "Elements", "FeedHolder_") or n in lift or n in ("Couplings", "RingTerminals", "CableTies", "BncSocket", "BncPlug")}
    render("yagi_feed_closed", list(close.values()), f + V(-190, -150, 190), f + V(-8, 0, -4), 26, edges=False)
    render("yagi_feed_open", [(at(s, 0, 0, lift.get(n, 0)), c) for n, (s, c) in close.items() if n != "BncPlug"],
           f + V(-190, -150, 190), f + V(-5, 0, 22), 31, edges=False)

    def part(name, turn=None):
        s = src.getObject(name).Shape.copy()
        b = s.BoundBox
        s.translate(-V(b.XMin, b.YMin, b.ZMin))
        return s

    render("yagi_parts", [(at(part("FeedHolder"), 0, 55), ORANGE), (at(part("FeedCover"), 125, 50), SAGE), (at(part("ElementClip"), 0, 0), ORANGE),
                          (at(part("MastSleeve"), 65, -5), BLUE), (at(part("BoomCap"), 110, 5), SAND), (at(part("BoomCap"), 140, 5), SAND)],
           V(-60, -260, 260), V(92, 35, 8), 30, (1600, 900))
except Exception:
    traceback.print_exc()      # FreeCAD stays open after an error, so report it and quit
finally:
    for name in list(App.listDocuments()):
        App.closeDocument(name)
    Gui.getMainWindow().close()
