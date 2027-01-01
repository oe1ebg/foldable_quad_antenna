"""Builds Yagi_OE1EBG.FCStd: the printed parts, the reference assembly, the BOM and the drawing of the 2 m Yagi.

Run: just model-yagi   (or: freecad scripts/build_yagi.py; OUT_DIR sets the target folder)
Every dimension lives in the VarSet "Parameters"; the solids follow by expression.

Elements: bare aluminium tube. They clip onto a one-piece boom and travel inside it.
FeedHolder: two brass shaft couplings take the halves of the driven element. FeedCover keeps the rain off.
ElementClip: reflector and directors. MastSleeve: carries the shared MastAdapter. BoomCap: closes the boom.
"""
import os
import sys
import FreeCAD as App
import Part
from FreeCAD import Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from primitives import Model, XP, YP

OUT = os.environ.get("OUT_DIR", ".")
m = Model("Yagi_OE1EBG")
doc, P, g, length, derived = m.doc, m.P, m.g, m.param, m.derived
box, span, spans, cyl, bars, rbox, fuse, cut = m.box, m.span, m.spans, m.cyl, m.bars, m.rbox, m.fuse, m.cut

length("ElementDiameter", 6, "Tubes", "Outer diameter of the aluminium element tube")
length("ElementWall", 1, "Tubes")
length("BoomWidth", 15.5, "Tubes", "Square boom. Set it to the measured tube width")
length("BoomWall", 1.5, "Tubes", "Wall of the boom tube. Measure it: the four element tubes must fit inside")
length("BoomLength", 1000, "Tubes")

length("CouplingHex", 12, "Coupling", "ESTIMATED from a picture, measure it: width across the flats of the hexagonal end")
length("CouplingHexLength", 6, "Coupling", "ESTIMATED, measure it: length of the hexagonal end")
length("CouplingBody", 11.7, "Coupling", "ESTIMATED, measure it: diameter of the round body")
length("CouplingLength", 18.3, "Coupling", "ESTIMATED, measure it: whole length")
length("CouplingBore", 12.3, "Coupling", "ESTIMATED, measure it: depth of the hole for the element tube")
length("CouplingScrew", 4.9, "Coupling", "ESTIMATED, measure it: open end to the side screw")
length("CouplingThread", 4, "Coupling", "ESTIMATED, measure it: M4 side and end thread")
length("CouplingTurn", 18, "Coupling", "ESTIMATED, measure it: angle between the side screw and the nearest flat, 0 to 30 degrees. "
       "The pocket is turned by it, so that the thumbscrew points straight up", "Angle")

length("BoomPlay", 0.3, "Fit", "The boom bore is this much wider than the boom")
length("BoomGrip", 0.3, "Fit", "The crush ribs press this deep into the boom. Larger holds harder")
length("RibRadius", 1, "Fit", "Radius of the round crush ribs")
length("RibInset", 2, "Fit", "Sleeve end to the start of the crush ribs")
length("RibLead", 4, "Fit", "Length of the rounded rib ends")
length("SleeveWall", 2.45, "Fit")
length("SleeveCorner", 2, "Fit", "Radius of the outer sleeve corners")

length("HexPlay", 0.25, "FeedHolder", "Hexagonal pocket: added to the width across the flats")
length("BodyPlay", 0.2, "FeedHolder", "Round cradle and element guide: added to the diameter")
length("CouplingGap", 16, "FeedHolder", "Between the hexagonal ends. Room for the ring terminals, the wires and the BNC nut")
length("PocketFloor", 3, "FeedHolder", "Plastic between the sleeve and the lowest flat of an unturned hexagon")
length("HolderWidth", 19, "FeedHolder", "Along the boom")
length("GuideLength", 30, "FeedHolder", "Printed guide around the element. It takes the bending, not the coupling")
length("GuideWidth", 14, "FeedHolder", "Width of the guide along the boom")
length("GuideWall", 5.5, "FeedHolder", "Element axis to the top and bottom of the guide. The top is the print bed")
length("BlockEnd", 3, "FeedHolder", "Wall at the outer end of the couplings")
length("TieWidth", 2.5, "FeedHolder", "Cable tie")
length("TiePlay", 0.35, "FeedHolder", "On each side of the cable tie")
length("TieRib", 1.2, "FeedHolder", "Small ribs beside the cable tie, on the front and rear wall")
length("BncBoxLength", 15, "FeedHolder", "Along the boom, behind the couplings")
length("BncBoxWidth", 24, "FeedHolder")
length("BncWall", 2.5, "FeedHolder", "Thickness of the wall that carries the BNC socket, and of the side walls")
length("BncHole", 9.2, "FeedHolder", "D-hole of the BNC panel socket, same as in the quad feed box")
length("BncFlat", 4, "FeedHolder", "Hole centre to the flats of the hole")
length("BncRoom", 8.5, "FeedHolder", "BNC axis to the floor; the nut must turn in it")
length("DrainHole", 2.5, "FeedHolder")
length("TieHeadRoom", 3, "FeedCover", "The skirt ends this far below the element axis; the cable tie heads are below it")

length("CoverWall", 1.6, "FeedCover")
length("CoverPlay", 0.3, "FeedCover", "Gap between holder and cover on each side")
length("CoverRoom", 9.9, "FeedCover", "Element axis to the inside of the roof")
length("CoverHood", 8, "FeedCover", "The roof sticks out this far over the BNC plug")
length("CoverScrewHole", 4.6, "FeedCover")
length("PlugRoom", 7.65, "FeedCover", "BNC axis to the edge of the cover above the plug")

length("ClipPlay", 0.1, "ElementClip", "Added to the element diameter")
length("ClipLip", 0.2, "ElementClip", "The slot is narrower than the bore by twice this; larger holds harder")
length("ClipWall", 1.8, "ElementClip", "Thickness of the jaws")
length("ClipFloor", 2, "ElementClip")
length("ClipSpan", 40, "ElementClip", "Length along the element. Longer keeps the element straighter")
length("ClipJaw", 8, "ElementClip", "Length of each of the two jaw pairs at the ends")
length("ClipSleeveLength", 24, "ElementClip", "Along the boom")

length("AdapterSquare", 15, "MastSleeve", "Square that fits the 15.2 mm socket of the shared MastAdapter")
length("AdapterCorner", 2, "MastSleeve")
length("AdapterSeat", 30.6, "MastSleeve", "MastAdapter width plus play")
length("AdapterRoom", 15.1, "MastSleeve", "Axis of the square to the sleeve: half the height of the MastAdapter (14.6) plus play")
length("MastPlate", 6, "MastSleeve", "Plate between sleeve and square")
length("MastTip", 6, "MastSleeve", "End of the square beyond the MastAdapter, with a hole for a cable tie")
length("MastTieHole", 3.2, "MastSleeve")

length("CapDepth", 9.5, "BoomCap", "Length on the boom")
length("CapRoom", 3, "BoomCap", "Free space in front of the boom for the tube ends and a piece of foam")
length("CapFloor", 2, "BoomCap")
length("CapRibLead", 1.5, "BoomCap")
length("CapRibInset", 1, "BoomCap")

derived("BoomBore", "BoomWidth + BoomPlay")
derived("SleeveOuter", "BoomBore + 2 * SleeveWall")
derived("FeedAxis", "SleeveOuter / 2 + PocketFloor + CouplingHex / 2", "Boom axis to the axis of the driven element")
derived("HexStart", "CouplingGap / 2", "Middle of the antenna to the coupling")
derived("BodyStart", "HexStart + CouplingHexLength")
derived("PocketEnd", "HexStart + CouplingLength + 0.2 mm")
derived("TubeStart", "HexStart + CouplingLength - CouplingBore", "Middle of the antenna to the end of the element tube")
derived("ScrewPosition", "HexStart + CouplingLength - CouplingScrew", "Middle of the antenna to the thumbscrew")
derived("TiePosition", "BodyStart + 1.2 mm + TieWidth / 2", "Middle of the antenna to the cable tie")
derived("BlockHalf", "PocketEnd + BlockEnd")
derived("BlockBottom", "SleeveOuter / 2 - 1 mm")
derived("HolderTop", "FeedAxis + GuideWall", "The flat top of the holder. It lies on the print bed")
derived("HolderRear", "-HolderWidth / 2 - BncBoxLength", "Outer face of the BNC wall, from the element axis")
derived("BncAxis", "FeedAxis - 0.3 mm")
derived("BncFloor", "BncAxis - BncRoom")
derived("RoofTop", "FeedAxis + CoverRoom + CoverWall")
derived("ElementBore", "ElementDiameter + ClipPlay")
derived("ClipOffset", "SleeveOuter / 2 + 0.3 mm + ElementBore / 2", "Boom axis to the element axis, reflector and directors")
derived("ClipPlane", "ClipFloor + ElementBore / 2", "Flat end of the ElementClip to the element axis")
derived("StubOffset", "SleeveOuter / 2 + AdapterRoom", "Boom axis to the axis of the square for the MastAdapter")
derived("MastSleeveLength", "MastPlate + AdapterSeat + MastTip")


def sleeve(t, h, z="0 mm"):
    """Solid and bore of a sleeve along Z, and its crush ribs."""
    so, b = "SleeveOuter", "BoomBore"
    return (rbox(t + "Sleeve", so, so, h, "SleeveCorner", f"-{so} / 2", f"-{so} / 2", z),
            box(t + "BoomHole", b, b, f"{h} + 2 mm", f"-{b} / 2", f"-{b} / 2", f"{z} - 1 mm"),
            m.ribs(t, b, "BoomPlay", "BoomGrip", "RibRadius", "RibLead", "RibInset", h, z))


# ---- FeedHolder: boom along X, element along Y, up is Z, origin on the boom axis under the element ----------
# Print it upside down: the top is one flat face and all walls stand on it, so it needs no supports.
A, W2, top = "FeedAxis", "HolderWidth / 2", "HolderTop"
bw = "BncBoxWidth / 2"
tie0, tie1 = "TiePosition - TieWidth / 2 - TiePlay", "TiePosition + TieWidth / 2 + TiePlay"
outer = rbox("HolderSleeve", "SleeveOuter", "SleeveOuter", f"{W2} - HolderRear", "SleeveCorner", "-SleeveOuter / 2", "-SleeveOuter / 2")
outer.Placement = App.Placement(V(0, 0, 0), XP)
m.place(outer, "HolderRear")
solids = [outer,
          span("HolderBlock", f"-{W2}", W2, "-BlockHalf", "BlockHalf", "BlockBottom", top),
          rbox("HolderBncBox", f"-{W2} + 4 mm - HolderRear", "BncBoxWidth", f"{top} - BlockBottom", "3 mm", "HolderRear", f"-{bw}", "BlockBottom")]
for tag, sign in (("L", ""), ("R", "-")):           # 45 degree gussets between block and sleeve
    o = box("HolderGusset" + tag, "HolderWidth - 3 mm", "6 mm", "6 mm")
    o.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), 45))
    solids.append(m.place(o, f"-{W2} + 1.5 mm", f"{sign}SleeveOuter / 2", "BlockBottom - 6 mm / sqrt(2)"))
    y = "BlockHalf - 1 mm" if not sign else "-BlockHalf - GuideLength + BlockEnd"
    solids.append(rbox("HolderGuide" + tag, "GuideWidth", "GuideLength - BlockEnd + 1 mm", "2 * GuideWall", "2.5 mm", "-GuideWidth / 2", y, f"{A} - GuideWall"))
for i, (y0, y1) in enumerate(((f"{tie0} - TieRib", tie0), (tie1, f"{tie1} + TieRib"))):
    solids += spans(f"HolderTieRibFront{i}", f"{W2} - 0.5 mm", f"{W2} + TieRib", y0, y1, f"{A} - 5 mm", top)
    solids += spans(f"HolderTieRibRear{i}", f"-{W2} - TieRib", f"-{W2} + 0.5 mm", y0, y1, f"{A} - 5 mm", top)
over = f"{top} + 1 mm"
hw = "((CouplingHex + HexPlay) / 2 / cos(30 deg) * cos(CouplingTurn))"          # half width of the turned hexagon
bh = "((CouplingBody + BodyPlay) / 2)"
tools = [span("HolderBoomHole", "HolderRear - 1 mm", f"{W2} + 1 mm", "-BoomBore / 2", "BoomBore / 2", "-BoomBore / 2", "BoomBore / 2")]
tools += m.hexes("HolderHexPocket", "CouplingHex + HexPlay", "CouplingHexLength + 0.1 mm", "HexStart", A, "CouplingTurn")
tools += spans("HolderHexOpening", f"-{hw}", hw, "HexStart", "BodyStart + 0.1 mm", A, over)
tools += bars("HolderCradle", f"2 * {bh}", "PocketEnd - BodyStart", "BodyStart", A)
tools += spans("HolderCradleOpening", f"-{bh}", bh, "BodyStart", "PocketEnd", A, over)
tools += bars("HolderGuideBore", "ElementDiameter + BodyPlay", "GuideLength + 2 mm", "PocketEnd - 0.5 mm", A)
tools += spans("HolderLugOpening", "-4.75 mm", "4.75 mm", "HexStart - 2.01 mm", "HexStart + 0.01 mm", f"{A} - 4.75 mm", over)
tools += spans("HolderTieNotch", f"-{W2} - 0.01 mm", f"{W2} + 0.01 mm", tie0, tie1, f"{A} + 3 mm", over)
tools += [span("HolderChamber", f"-{W2} - 1 mm", "7 mm", "-HexStart + 2 mm", "HexStart - 2 mm", f"{A} - GuideWall", over),
          span("HolderBncRoom", "HolderRear + BncWall", f"-{W2} + 0.01 mm", f"-{bw} + BncWall", f"{bw} - BncWall", "BncFloor", over)]
hole = doc.addObject("Part::MultiCommon", "HolderBncHole")
hole.Shapes = [cyl("HolderBncHoleRound", "BncHole", "BncWall + 2 mm", "HolderRear - 1 mm", z="BncAxis", rot=XP),
               span("HolderBncHoleFlats", "HolderRear - 1 mm", "HolderRear + BncWall + 1 mm", "-BncHole", "BncHole", "BncAxis - BncFlat", "BncAxis + BncHole")]
tools += [hole, cyl("HolderDrain", "DrainHole", "BncBoxWidth + 2 mm", "HolderRear + BncWall + DrainHole / 2 + 0.5 mm", f"-{bw} - 1 mm",
                    "BncFloor + DrainHole / 2", YP)]
ribs = fuse("HolderRibs", m.ribs("Holder", "BoomBore", "BoomPlay", "BoomGrip", "RibRadius", "RibLead", "RibInset", f"({W2} - HolderRear)"))
ribs.Placement = App.Placement(V(0, 0, 0), XP)       # the ribs are on the wall at the element and on one side wall
m.place(ribs, "HolderRear")
holder = fuse("FeedHolder", [cut("HolderCut", fuse("HolderSolid", solids), tools), ribs])

# ---- FeedCover: same axes as the holder. Print it on its roof -----------------------------------------------
# The thumbscrews go through the cover into the couplings. An O-ring under each head closes the hole.
xo, yo, rear, side = f"({W2} + TieRib + CoverPlay)", "(BlockHalf + CoverPlay)", "(HolderRear - CoverPlay)", f"({bw} + CoverPlay)"
low, roof, T = f"({A} - TieHeadRoom)", f"({A} + CoverRoom)", "CoverWall"
shell = fuse("CoverSolid", [
    rbox("CoverMain", f"2 * ({xo} + {T})", f"2 * ({yo} + {T})", f"RoofTop - {low}", "2 mm", f"-{xo} - {T}", f"-{yo} - {T}", low),
    rbox("CoverRear", f"{T} + 4 mm - {rear}", f"2 * ({side} + {T})", f"RoofTop - {low}", "2 mm", f"{rear} - {T}", f"-{side} - {T}", low),
    rbox("CoverHoodPlate", "CoverHood + 8 mm", f"2 * ({side} + {T})", T, "2 mm", "HolderRear - CoverHood", f"-{side} - {T}", roof)])
cover = cut("FeedCover", shell, [
    span("CoverInside", f"-{xo}", xo, f"-{yo}", yo, f"{low} - 1 mm", roof),
    span("CoverInsideRear", rear, "0 mm", f"-{side}", side, f"{low} - 1 mm", roof),
    span("CoverGuideSlot", "-GuideWidth / 2 - CoverPlay", "GuideWidth / 2 + CoverPlay", f"-{yo} - 5 mm", f"{yo} + 5 mm", f"{low} - 1 mm", f"{top} + CoverPlay"),
    span("CoverPlugSlot", f"{rear} - {T} - 1 mm", f"{rear} + 1 mm", f"-{bw} + BncWall", f"{bw} - BncWall", f"{low} - 1 mm", "BncAxis + PlugRoom"),
    cyl("CoverScrewL", "CoverScrewHole", "10 mm", y="ScrewPosition", z=f"{roof} - 2 mm"),
    cyl("CoverScrewR", "CoverScrewHole", "10 mm", y="-ScrewPosition", z=f"{roof} - 2 mm")])

# ---- ElementClip: boom along Z (print direction), element along X on the +Y side ------------------------------
# Two pairs of jaws at the ends, free of the stiff sleeve, so that they can open for the hard aluminium tube.
body, hole, rib = sleeve("Clip", "ClipSleeveLength")
half, eb, zc = "ClipSpan / 2", "ElementBore", "ClipPlane"
y0, y1 = f"ClipOffset - {eb} / 2 - ClipWall", f"ClipOffset + {eb} / 2 + ClipWall"
clip = fuse("ElementClip", [cut("ClipCut", fuse("ClipSolid", [
    body, span("ClipBlock", f"-{half}", half, y0, y1, "0 mm", f"{zc} + 0.45 * {eb}")]), [
    hole, cyl("ClipElementBore", eb, "ClipSpan + 2 mm", f"-{half} - 1 mm", "ClipOffset", zc, XP),
    span("ClipSlot", f"-{half} - 1 mm", f"{half} + 1 mm", f"ClipOffset - {eb} / 2 + ClipLip", f"ClipOffset + {eb} / 2 - ClipLip", zc, f"{zc} + {eb}"),
    span("ClipMiddle", f"-{half} + ClipJaw", f"{half} - ClipJaw", "SleeveOuter / 2", f"{y1} + 1 mm", zc, f"{zc} + {eb}"),
    span("ClipMark", "-0.4 mm", "0.4 mm", f"{y1} - 0.6 mm", f"{y1} + 1 mm", "-1 mm", f"{zc} + 1 mm")])] + rib)

# ---- MastSleeve: boom along Z (print direction), the square for the MastAdapter beside it ---------------------
# The MastAdapter slides onto the square from the open end. Turn it by 90 degrees for the other polarization.
body, hole, rib = sleeve("MastTube", "MastSleeveLength")
S, so = "AdapterSquare", "SleeveOuter"
mastsleeve = fuse("MastSleeve", [cut("MastCut", fuse("MastSolid", [
    body, rbox("MastSquare", S, S, "MastSleeveLength", "AdapterCorner", f"-{S} / 2", f"-StubOffset - {S} / 2"),
    rbox("MastPlateBody", so, f"StubOffset + {S} / 2 + {so} / 2", "MastPlate", "SleeveCorner", f"-{so} / 2", f"-StubOffset - {S} / 2")]), [
    hole, cyl("MastTieCut", "MastTieHole", f"{S} + 2 mm", f"-{S} / 2 - 1 mm", "-StubOffset", "MastPlate + AdapterSeat + MastTieHole / 2 + 0.4 mm", XP)])] + rib)

# ---- BoomCap: two end covers. Boom along Z, floor on the bed ----------------------------------------------------
inner, z = "(BoomWidth - 2 * BoomWall)", "(CapFloor + CapRoom)"
cap = fuse("BoomCap", [cut("CapCut", rbox("CapSolid", so, so, f"{z} + CapDepth", "SleeveCorner", f"-{so} / 2", f"-{so} / 2"), [
    box("CapBoomHole", "BoomBore", "BoomBore", "CapDepth + 1 mm", "-BoomBore / 2", "-BoomBore / 2", z),
    box("CapHollow", inner, inner, "CapRoom + 1 mm", f"-{inner} / 2", f"-{inner} / 2", "CapFloor")])] +
    m.ribs("Cap", "BoomBore", "BoomPlay", "BoomGrip", "RibRadius", "CapRibLead", "CapRibInset", "CapDepth", z))

doc.recompute()
ALL = [holder, cover, clip, mastsleeve, cap]
bad = [o.Name for o in doc.Objects if not o.isValid()]
assert not bad, bad
WEIGHT = {}
for o in ALL:
    b = o.Shape.BoundBox
    WEIGHT[o.Name] = o.Shape.Volume * 1.27e-3
    print("PART", o.Name, "valid", o.Shape.isValid(), "solids", len(o.Shape.Solids), "g PETG %.1f" % WEIGHT[o.Name],
          [round(v, 1) for v in (b.XLength, b.YLength, b.ZLength)])
    assert o.Shape.isValid() and len(o.Shape.Solids) == 1, o.Name
for o in doc.Objects:
    if hasattr(o, "Visibility"):
        o.Visibility = o in ALL

# ---- Reference parts: bought parts as simple solids, in the axes of the holder ---------------------------------
a, hs, bs, cl = g("FeedAxis"), g("HexStart"), g("BodyStart"), g("CouplingLength")
er, th = g("ElementDiameter") / 2, g("CouplingThread") / 2
Y, Z, X = V(0, 1, 0), V(0, 0, 1), V(1, 0, 0)


def rod(r, l, p, d=Y, ri=0):
    s = Part.makeCylinder(r, l, p, d)
    return s.cut(Part.makeCylinder(ri, l, p, d)) if ri else s


def block(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def both(s):
    t = s.copy()
    t.rotate(V(), Z, 180)
    return Part.makeCompound([s, t])


def feed_hardware():
    """name -> (shape, color)"""
    hexagon = Part.Face(Part.makePolygon([V(0, hs, a) + App.Rotation(Y, g("CouplingTurn") + 60 * i).multVec(
        V(g("CouplingHex") / 2 / 0.8660254, 0, 0)) for i in range(7)])).extrude(V(0, g("CouplingHexLength"), 0))
    ys = g("ScrewPosition")
    coupling = hexagon.fuse(rod(g("CouplingBody") / 2, hs + cl - bs, V(0, bs, a))).cut(rod(er, 50, V(0, g("TubeStart"), a)))
    coupling = coupling.cut(rod(th, 9, V(0, hs - 1, a))).cut(rod(th, 40, V(0, ys, a - 20), Z))
    knob = g("RoofTop") + 1.5                                   # underside of the thumbscrew, with the O-ring pressed to 1.5 mm
    screw = rod(th, knob - a - er, V(0, ys, a + er), Z).fuse(rod(6, 7, V(0, ys, knob), Z))
    oring = rod(3.9, 1.5, V(0, ys, knob - 1.5), Z, 2.02)
    lug = rod(4, .8, V(0, hs - .8, a)).fuse([rod(3.5, 2.6, V(0, hs - 3.4, a)), rod(th, 5.5, V(0, hs - .8, a)), block(-1.5, 1.5, hs - .8, hs, a + 2, a + 9)])
    w, tw, ty, zb, zw, t = g("HolderWidth") / 2, g("TieWidth"), g("TiePosition"), g("BlockBottom"), a + 3, a + g("CouplingBody") / 2
    loop = lambda pts: Part.Face(Part.makePolygon([V(x, ty - tw / 2, z) for x, z in pts + pts[:1]])).extrude(V(0, tw, 0))
    tie = loop([(-w - 1.1, zb - 1.1), (w + 1.1, zb - 1.1), (w + 1.1, zw), (4, t + 1.2), (-4, t + 1.2), (-w - 1.1, zw)]).cut(
        loop([(-w, zb), (w, zb), (w, zw), (3.6, t + .05), (-3.6, t + .05), (-w, zw)])).fuse(block(w + 1, w + 4, ty - 2, ty + 2, zb, zb + 4.5))
    xr, zn = g("HolderRear"), g("BncAxis")
    thread = rod(4.5, 9, V(xr - .5, 0, zn), X).common(block(xr - 1, xr + 20, -9, 9, zn - 3.9, zn + 9))
    bnc = thread.fuse([rod(5.5, 14, V(xr - 14, 0, zn), X), rod(7.5, 2.2, V(xr + g("BncWall"), 0, zn), X), rod(1, 3.5, V(xr + 8, 0, zn), X)])
    plug = rod(7.25, 22, V(xr - 25, 0, zn), X, 5.6).fuse(rod(3, 25, V(xr - 50, 0, zn), X))
    brass, steel, black = (0.85, 0.65, 0.13), (0.6, 0.62, 0.66), (0.12, 0.12, 0.12)
    return {"Couplings": (both(coupling), brass), "Thumbscrews": (both(screw), (0.3, 0.3, 0.3)), "ORings": (both(oring), (0.75, 0.2, 0.15)),
            "RingTerminals": (both(lug), steel), "CableTies": (both(tie), black), "BncSocket": (bnc, steel), "BncPlug": (plug, (0.75, 0.75, 0.78))}


# ---- Antenna: element positions on the boom and element lengths (NEC2 model, 6 mm tube), mm ----------------------
# PLANES count from the reflector. FIRST is the distance of the reflector axis from the rear end of the boom: it
# leaves the same free length for a BoomCap at both ends. DRIVEN is the cut length of each half before trimming.
PLANES, LENGTHS, DRIVEN = (0, 324, 588, 970), (1000, None, 947, 929), 480
FIRST, MAST = (g("BoomLength") - PLANES[-1]) / 2, 430          # MAST: rear boom end to the plate of the MastSleeve
ALU, PVC = (0.72, 0.76, 0.8), (0.93, 0.93, 0.95)
bw_, bi, L = g("BoomWidth") / 2, g("BoomWidth") / 2 - g("BoomWall"), g("BoomLength")
# local axes of a sleeve (boom along Z, element or stub along Y) -> boom along X, elements up
FORWARD = App.Rotation(App.Matrix(0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1))
BACKWARD = App.Rotation(App.Matrix(0, 0, -1, 0, -1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1))


def antenna():
    """All parts of the antenna, boom along +X from its rear end: name -> (printed part or shape, placement, color)."""
    out, here = {}, App.Placement()
    out["Boom"] = (block(0, L, -bw_, bw_, -bw_, bw_).cut(block(0, L, -bi, bi, -bi, bi)), here, PVC)
    tubes = []
    for i, (plane, l) in enumerate(zip(PLANES, LENGTHS)):
        x = FIRST + plane
        if l is None:
            at = App.Placement(V(x, 0, 0), App.Rotation())
            out["FeedHolder_"], out["FeedCover_"] = (holder, at, None), (cover, at, None)
            for name, (s, color) in feed_hardware().items():
                s.Placement = at
                out[name] = (s, here, color)
            tubes += [rod(er, DRIVEN, V(x, g("TubeStart"), a), Y, er - g("ElementWall")), rod(er, DRIVEN, V(x, -g("TubeStart"), a), -Y, er - g("ElementWall"))]
            continue
        # the flat end of the clip points to the nearer boom end, so that the cap has room there
        back = i == 3
        out[f"ElementClip{i + 1}"] = (clip, App.Placement(V(x + (g("ClipPlane") if back else -g("ClipPlane")), 0, 0), BACKWARD if back else FORWARD), None)
        tubes.append(rod(er, l, V(x, -l / 2, g("ClipOffset")), Y, er - g("ElementWall")))
    out["Elements"] = (Part.makeCompound(tubes), here, ALU)
    out["MastSleeve_"] = (mastsleeve, App.Placement(V(MAST, 0, 0), FORWARD), None)
    zcap = g("CapFloor") + g("CapRoom")
    out["BoomCapRear"] = (cap, App.Placement(V(-zcap, 0, 0), FORWARD), None)
    out["BoomCapFront"] = (cap, App.Placement(V(L + zcap, 0, 0), BACKWARD), None)
    return out


asm = doc.addObject("App::Part", "Yagi2m")
asm.Label = "Yagi 2 m (reference assembly)"
parts = antenna()
for name, (what, placement, color) in parts.items():
    if color is None:
        o = doc.addObject("App::Link", name)
        o.LinkedObject, o.Placement = what, placement
    else:
        o = doc.addObject("Part::Feature", name)
        o.Shape = what
        if App.GuiUp:
            o.ViewObject.ShapeColor = color
    asm.addObject(o)
asm.Placement.Base = V(0, 800, 300)

# ---- Checks: no part may run into another one ---------------------------------------------------------------------
# Meant to overlap: the crush ribs and the boom; the ring terminal screw and the plain hole of the brass part.
solid = {}
for name, (what, placement, color) in parts.items():
    s = (what.Shape if color is None else what).copy()
    if color is None:
        s.Placement = placement
    solid[name] = s
RIBBED = ("FeedHolder_", "ElementClip1", "ElementClip3", "ElementClip4", "MastSleeve_", "BoomCapRear", "BoomCapFront")
names, clashes = list(solid), []
for i, n1 in enumerate(names):
    for n2 in names[i + 1:]:
        if not solid[n1].BoundBox.intersect(solid[n2].BoundBox):
            continue
        v = solid[n1].common(solid[n2]).Volume
        if v > 0.3:
            print("OVERLAP", n1, n2, round(v, 2))
            if not ({n1, n2} & {"Boom"} and {n1, n2} & set(RIBBED)):
                clashes.append((n1, n2))
assert not clashes, clashes
lane = 2 * g("ElementDiameter")
print("BUNDLE four tubes", lane, "in", 2 * bi)
assert lane < 2 * bi, "the element tubes do not fit into the boom"
assert max(l or 2 * DRIVEN for l in LENGTHS) <= L + 2 * g("CapRoom"), "an element is longer than the closed boom"

# ---- Print plates: the places in the document are the places on a 180 x 180 mm bed, see .freecad_tools/config.yml ----
# Plate 1 holds the parts on the boom. Plate 2 is the feed point: it depends on the measured coupling.
FLIP = App.Rotation(V(0, 0, 1), 90).multiply(App.Rotation(V(1, 0, 0), 180))       # upside down, long side along X
holder.Placement = App.Placement(V(90, 110, g("HolderTop")), FLIP)
cover.Placement = App.Placement(V(90, 65, g("RoofTop")), FLIP)
clip.Placement.Base = V(35, 120, 0)
mastsleeve.Placement.Base = V(140, 78, 0)
cap.Placement.Base = V(35, 80, 0)
printed = doc.addObject("App::DocumentObjectGroup", "PrintedParts")
printed.addObjects(ALL)
doc.recompute()

# ---- Bill of materials, read by freecad_tools: label, integer quantity, then the fields of the export config -------
alu = f"Aluminium tube {g('ElementDiameter'):g} x {g('ElementWall'):g} mm"
rows = [("Boom", 1, f"{L:g}", f"PVC square tube {g('BoomWidth'):g} x {g('BoomWidth'):g} x {g('BoomWall'):g} mm", "One piece"),
        ("Reflector", 1, LENGTHS[0], alu, "1 m bar, uncut"),
        ("Driven half", 2, DRIVEN, alu, "Bare metal on the inner 15 mm. Trim both in the same way"),
        ("Director 1", 1, LENGTHS[2], alu, ""), ("Director 2", 1, LENGTHS[3], alu, ""),
        ("Shaft coupling", 2, "", f"Brass, {g('ElementDiameter'):g} mm hole, hexagonal end", "Measure it before printing the holder"),
        ("Thumbscrew", 2, 10, "M4, stainless steel", "Clamps the element and holds the cover"),
        ("O-ring", 2, "", "4 x 2 mm, EPDM", "Under the thumbscrews"),
        ("Ring terminal", 2, "", "For M4", "In the hexagonal end"), ("Screw", 2, 6, "M4", "For the ring terminals"),
        ("BNC panel socket", 1, "", "Single-hole with nut, D-hole 9.2 mm", "Sits in the FeedHolder"),
        ("Cable tie", 3, "", "2.5 mm wide, UV-resistant", "Two at the couplings, one at the MastAdapter")]
rows += [(o.Label, n, "", "PETG, printed", "") for o, n in ((holder, 1), (cover, 1), (clip, 3), (mastsleeve, 1), (cap, 2))]
rows += [("MastAdapter", 1, "", "PETG, printed", "Shared part, from the quad model")]
sheet = doc.addObject("Spreadsheet::Sheet", "BOM_Yagi_2m")
for y, row in enumerate([("Label", "Quantity", "Length_mm", "Material", "Note")] + rows, 1):
    for col, value in zip("ABCDE", row):
        if value != "":
            sheet.set(f"{col}{y}", str(value))
for col, width in zip("ABCDE", (170, 70, 80, 290, 290)):
    sheet.setColumnWidth(col, width)
doc.recompute()

tube = (sum(l or 2 * DRIVEN for l in LENGTHS)) / 1000 * 42.4
boom_g = L / 1000 * ((2 * bw_) ** 2 - (2 * bi) ** 2) * 1.4
plastic = WEIGHT["FeedHolder"] + WEIGHT["FeedCover"] + 3 * WEIGHT["ElementClip"] + WEIGHT["MastSleeve"] + 2 * WEIGHT["BoomCap"]
print("WEIGHT g: elements %.0f, boom %.0f, printed parts solid %.0f, without MastAdapter" % (tube, boom_g, plastic))

if App.GuiUp:
    import yagi_drawing
    yagi_drawing.build(globals())
    doc.recompute()
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.activeDocument().activeView().fitAll()
doc.saveAs(os.path.abspath(os.path.join(OUT, "Yagi_OE1EBG.FCStd")))
print("SAVED")
if App.GuiUp and os.environ.get("YAGI_BUILD_QUIT"):     # set by "just model-yagi"
    App.closeDocument(doc.Name)
    Gui.getMainWindow().close()
