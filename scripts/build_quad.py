"""Builds Quad_OE1EBG.FCStd: the printed parts, the reference assembly and the BOM of the SOTA quad.

Run: just model   (or: freecad scripts/build_quad.py; OUT_DIR sets the target folder)
Every dimension lives in the VarSet "Parameters"; the solids follow by expression.
The cut lengths of the BOM sheets come from the loop lengths in ANTENNAS.

ClipCross (2 m and 70 cm): one part per element, pressed on the 15.5 mm boom. Two one-piece
diagonals clip in; they cross beside the boom, one above the other.
PlugCross: alternative for a 23.5 mm boom with four half spreaders. Not used in the assembly.
Axes: boom along Z, which is also the print direction.
"""
import os
import re
import sys
import FreeCAD as App
import Part
from FreeCAD import Vector as V

sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[-1] if "__file__" not in globals() else __file__)))
import lettering

OUT = os.environ.get("OUT_DIR", ".")
doc = App.newDocument("Quad_OE1EBG")
P = doc.addObject("App::VarSet", "Parameters")


def length(name, value, group, tip=""):
    P.addProperty("App::PropertyLength", name, group, tip)
    setattr(P, name, value)


g = lambda n: getattr(P, n).Value


def derived(name, expr, tip=""):
    P.addProperty("App::PropertyLength", name, "Derived", tip)
    P.setExpression(name, expr)


length("SpreaderDiameter", 7, "Tubes", "Outer diameter of the round spreader tube")
length("SpreaderWall", 1, "Tubes")
length("PlugBoomWidth", 23.5, "Tubes", "Square boom of the PlugCross alternative")
length("ClipBoomWidth", 15.5, "Tubes", "Square boom, 2 m and 70 cm. Set it to the measured tube width")
length("PlugLoopLength", 2037, "Loop", "Wire loop length, 2 m element shown in the view")
length("ClipLoopLength", 2037, "Loop", "Wire loop length of the element for the derived cut lengths (2 m driven: 2037, 70 cm driven: 669)")
length("WireHoleMargin", 8, "Loop", "Tube end to the hole drilled for the wire")
length("WireHoleDiameter", 3.2, "Loop")
length("BoomClearance", 0.4, "Fit", "PlugCross only: total play between boom and sleeve")
length("ClipPlay", 0.3, "Fit", "ClipCross bore is this much wider than the boom")
length("BoomGrip", 0.3, "Fit", "The crush ribs in the ClipCross bore press this deep into the boom fit. Larger holds harder")
length("RibRadius", 1, "Fit", "Radius of the round crush ribs")
length("RibInset", 2, "Fit", "Sleeve end to the start of the crush ribs. The boom enters and aligns here before it meets the ribs")
length("RibLead", 4, "Fit", "Length of the rounded rib ends. Longer makes the start softer and the grip shorter")
length("ClipSleeveLength", 34, "Clip", "Length of the closed sleeve on the boom. Longer tilts less")
length("SpigotGrip", 0.5, "Fit", "Joiner prongs are this much wider than the boom tube inside. Larger holds harder")
length("SpreaderClearance", 0.1, "Fit", "Added to the spreader diameter")
length("TaperReduction", 0.3, "Fit", "Socket gets this much narrower at its end and grips the tube")
length("SleeveWall", 2.4, "Hub")
length("ScrewHole", 3.2, "Hub", "M3 screw that fixes the part on the boom")
length("PlugSleeveHeight", 22, "Plug")
length("SocketDepth", 25, "Plug")
length("SocketWall", 2.5, "Plug")
length("ClipWall", 1.8, "Clip", "Outer jaw; thicker holds harder")
length("ClipLip", 0.35, "Clip", "Slot is narrower than the bore by twice this; larger holds harder")
length("ClipFloor", 2, "Clip")
length("StackGap", 0.5, "Clip", "Gap between the two crossing tubes")
length("BoomWall", 1.5, "Tubes", "Wall of the 15.5 mm boom tube. Measure it: the joiner spigots depend on it")
length("AdapterSquare", 15, "Joiner", "Square that fits the 15.2 mm socket of the Moxon MastAdapter")
length("AdapterCorner", 2, "Joiner", "Corner radius of that square")
length("AdapterSeat", 30.6, "Joiner", "MastAdapter width plus play")
length("SpigotLength", 40, "Joiner", "Length inside each boom half")
length("SpigotClearance", 0.3, "Joiner", "Total play between spigot and boom tube")
length("SpigotSlot", 2, "Joiner", "Slot between the two prongs of a spigot")
length("SpigotSlotDepth", 30, "Joiner")
length("MastSocket", 15.2, "MastAdapter", "Square socket, same as the Moxon MastAdapter")
length("MastSocketCorner", 2.1, "MastAdapter", "Corner radius of the socket")
length("MastAdapterWidth", 30, "MastAdapter", "Length of the socket along the boom")
length("MastHoleA", 8, "MastAdapter")
length("MastHoleB", 10, "MastAdapter")
length("MastHoleC", 15, "MastAdapter")
length("MastHoleD", 20, "MastAdapter")
length("MastHoleAX", 20.5, "MastAdapter", "Socket axis to the hole axis")
length("MastHoleBX", 37.5, "MastAdapter")
length("MastHoleCX", 57.5, "MastAdapter")
length("MastHoleDX", 82.5, "MastAdapter")
length("SmallHoleA", 5, "MastAdapterSmall", "Nominal size without play, like the holes of the MastAdapter")
length("SmallHoleB", 6, "MastAdapterSmall")
length("SmallHoleC", 7, "MastAdapterSmall")
length("SmallWall", 3, "MastAdapterSmall", "Wall around the socket and between the holes")
length("TipSocketDepth", 15, "Feed")
length("BncHole", 9.2, "Feed", "D-hole of the BNC panel socket, same as in the Moxon feed")
length("BncFlat", 4, "Feed", "Hole centre to the flat of the D-hole")
length("FeedFloor", 2.5, "Feed", "Thickness of the floor and of the wall that carries the connector")
length("FeedWall", 2, "Feed")
length("FeedInner", 28, "Feed", "Inner diameter of the round chamber; the BNC nut must turn in it")
length("FeedPanel", 10, "Feed", "Loop corner to the inner face of the flat wall that carries the BNC socket")
length("FeedCornerOffset", 8, "Feed", "Tube end to the loop corner. The loop corner is the centre of the round box")
length("FeedFillet", 3, "Feed", "Fillet radius where the tube socket meets the round box")
length("FeedWell", 10, "Feed", "Width of the well in which the two wire ends are knotted")
length("SpigotCorner", 1.5, "Joiner", "Corner radius of the spigots; the tube has round inner corners")
length("SleeveCorner", 2, "Clip", "Radius of the outer sleeve corners")
length("BoreCorner", 0.5, "Fit", "Radius of the inner sleeve corners; lowers the stress there")
length("BoxCorner", 3, "Connector", "Inner corner radius of the SO-239/N chamber")
length("BncRoom", 8.5, "Feed", "BNC axis to the chamber floor and to the lid")
length("CoaxMin", 5, "CoaxClip", "Thinnest coax that the clip on each cross holds")
length("CoaxMax", 7, "CoaxClip", "Thickest coax that the clip on each cross holds")
length("CoaxSlotDepth", 14, "CoaxClip", "Depth of the V-slot")
length("CoaxClipLength", 10, "CoaxClip", "Length of the clip along the boom")
length("CoaxLip", 0.9, "CoaxClip", "Each lip at the slot mouth; larger keeps the coax in harder")
length("LidClearance", 0.2, "Feed", "Total play of the lid plug; smaller holds harder")
length("BigHole", 16.2, "Connector", "Round hole for single-hole SO-239 or N sockets with 5/8 inch-24 thread")
length("BigChamber", 27, "Connector", "Inner length and width; the nut must turn in it")
length("BigChamberDepth", 20, "Connector")
length("CoaxHole", 3.2, "Connector", "Hole for the thin coax to the feed box")
length("JigLength", 34, "DrillJig")
length("JigGuide", 10, "DrillJig", "Length of the drill guide above the tube")
length("JigFloor", 5, "DrillJig", "Solid floor under the drill; it keeps the drill out of the table")
length("JigTipRoom", 4, "DrillJig", "Free space under the tube for the drill tip and the chips")
length("JigStop", 4, "DrillJig", "End wall; the tube end rests against it")
length("JigPlay", 0.3, "DrillJig", "Added to the spreader diameter; the tube must slide in by hand")
length("JigChamfer", 1, "DrillJig", "Chamfer on the drill guide and on the tube entry")
length("JigEndFunnel", 10, "DrillJig", "Outer diameter of the hole in the end wall. It widens outwards, so chips do not jam")
length("JigEndLand", 0.5, "DrillJig", "Straight part of that hole")
length("JigEndChamfer", 0.3, "DrillJig", "Chamfer of that hole at the tube. Larger leaves less stop face")
length("JigGrooveWidth", 1, "DrillJig", "Groove around the tube end; chips and burrs go there and not under the tube end")
length("JigGrooveDepth", 0.5, "DrillJig")
length("JigChipHole", 3.6, "DrillJig", "Cross hole under the tube")
length("JigChipFlare", 7, "DrillJig", "Diameter of the cross hole at the side faces")
length("JigWindow", 4, "DrillJig", "Windows at the end wall: they show if the tube touches it")
length("JigWindowFlare", 0.75, "DrillJig", "The windows get this much higher outwards at top and bottom, and twice as much longer. The side at the end wall is straight")

derived("JigWidth", "SpreaderDiameter + 11 mm")
derived("JigHeight", "JigFloor + JigTipRoom + SpreaderDiameter + JigPlay + JigGuide")
length("JigMarkWidth", 0.7, "DrillJig", "Width of the engraved lines")
length("JigMarkDepth", 0.6, "DrillJig", "Depth of the engraved lines and text")
derived("JigEndHole", "SpreaderDiameter - 2 * SpreaderWall", "Hole in the end wall, as wide as the tube inside. The tube wall rests on the end wall around it")
derived("JigDrillDepth", "JigHeight - JigFloor - 1 mm", "Mark the drill with tape at this length from its tip. The tape then stops at the top face")
derived("Bore", "SpreaderDiameter + SpreaderClearance")
derived("FeedOuter", "FeedInner + 2 * FeedWall", "Outer diameter of the round feed box")
derived("CoaxBottom", "CoaxMin - 0.6 mm", "V-slot width at its bottom")
derived("CoaxMouth", "CoaxMax + 1.4 mm", "V-slot width at its mouth")
derived("ClipBore", "ClipBoomWidth + ClipPlay")
derived("ArmWidth", "Bore + 2 * SocketWall")
derived("PlugSleeveOuter", "PlugBoomWidth + BoomClearance + 2 * SleeveWall")
derived("ClipSleeveOuter", "ClipBoomWidth + BoomClearance + 2 * SleeveWall")
derived("PlugWireRadius", "PlugLoopLength / 4 / sqrt(2)", "Boom centre to wire")
derived("PlugTubeLength", "PlugWireRadius - PlugSleeveOuter / 2 + WireHoleMargin", "Cut length of a 2 m half spreader")
derived("PlugFeedTubeLength", "PlugWireRadius - PlugSleeveOuter / 2 - FeedCornerOffset", "Cut length of the arm with the feed tip")
derived("ClipDiagonal", "ClipLoopLength / 4 * sqrt(2)", "Wire to wire")
derived("ClipTubeLength", "ClipDiagonal + 2 * WireHoleMargin", "Cut length of a whole diagonal")
derived("ClipFeedTubeLength", "ClipDiagonal + WireHoleMargin - FeedCornerOffset", "Cut length of the diagonal with the feed tip")
derived("ClipOffset", "ClipSleeveOuter / 2 + Bore / 2", "Boom centre to tube centre")
derived("ClipLowZ", "ClipFloor + Bore / 2")
derived("ClipHighZ", "ClipLowZ + SpreaderDiameter + StackGap")
derived("ClipJawTop", "0.45 * Bore", "Jaw height above the tube centre")
derived("ClipSleeveHeight", "ClipHighZ + ClipJawTop")
derived("ClipBase", "(ClipSleeveLength - ClipSleeveHeight) / 2", "Sleeve end to the clips: the clips sit in the middle of the sleeve")
derived("SmallThickness", "MastSocket + 2 * SmallWall", "Length of the mast holes")
derived("SmallHoleX", "SmallThickness / 2 + SmallHoleC / 2", "Socket axis to the row of holes. The row is parallel to the boom")
derived("SmallHoleAY", "SmallWall + SmallHoleA / 2", "Side face to the hole axis, along the boom")
derived("SmallHoleCY", "MastAdapterWidth - SmallWall - SmallHoleC / 2")
derived("SmallHoleBY", "(SmallHoleAY + SmallHoleA / 2 + SmallHoleCY - SmallHoleC / 2) / 2", "In the middle between the two other holes")
derived("Spigot", "ClipBoomWidth - 2 * BoomWall - SpigotClearance", "Spigot width")
derived("JoinerHoleGap", "(AdapterSeat - SmallHoleA - SmallHoleB - SmallHoleC) / 4", "Plastic beside and between the mast holes in the middle of the joiner")
derived("JoinerLength", "AdapterSeat + 2 * SpigotLength")
NAMES = sorted(P.PropertiesList, key=len, reverse=True)


def q(expr):
    return re.sub(r"\b(" + "|".join(NAMES) + r")\b", r"Parameters.\1", expr)


def place(o, x="0 mm", y="0 mm", z="0 mm", rot=None):
    if rot:
        o.Placement = App.Placement(V(0, 0, 0), rot)
    for a, e in zip("xyz", (x, y, z)):
        if e != "0 mm":
            o.setExpression("Placement.Base." + a, q(e))


def box(name, l, w, h, x="0 mm", y="0 mm", z="0 mm"):
    o = doc.addObject("Part::Box", name)
    for prop, e in (("Length", l), ("Width", w), ("Height", h)):
        o.setExpression(prop, q(e))
    place(o, x, y, z)
    return o


def cyl(name, d, h, x="0 mm", y="0 mm", z="0 mm", rot=None):
    o = doc.addObject("Part::Cylinder", name)
    o.setExpression("Radius", q(f"({d}) / 2"))
    o.setExpression("Height", q(h))
    place(o, x, y, z, rot)
    return o


def cone(name, d1, d2, h, x="0 mm", y="0 mm", z="0 mm", rot=None):
    o = doc.addObject("Part::Cone", name)
    o.setExpression("Radius1", q(f"({d1}) / 2"))
    o.setExpression("Radius2", q(f"({d2}) / 2"))
    o.setExpression("Height", q(h))
    place(o, x, y, z, rot)
    return o


def flare(name, l, h, depth, grow, x, y, z, rot):
    """Window that starts l x h at (x, y, z) and gets wider outwards on three sides; the side at x stays straight."""
    o = doc.addObject("Part::Wedge", name)
    for prop, e in (("Xmin", "0 mm"), ("Xmax", l), ("Zmin", f"-({h}) / 2"), ("Zmax", f"({h}) / 2"), ("Ymin", "0 mm"),
                    ("Ymax", depth), ("X2min", "0 mm"), ("X2max", f"({l}) + 2 * ({grow})"),
                    ("Z2min", f"-({h}) / 2 - ({grow})"), ("Z2max", f"({h}) / 2 + ({grow})")):
        o.setExpression(prop, q(e))
    place(o, x, y, z, rot)
    return o


def rbox(name, l, w, h, r, x="0 mm", y="0 mm", z="0 mm"):
    """Box with rounded vertical edges (radius r)."""
    parts = [box(name + "A", l, f"({w}) - 2 * ({r})", h, x, f"({y}) + ({r})", z),
             box(name + "B", f"({l}) - 2 * ({r})", w, h, f"({x}) + ({r})", y, z)]
    for i, (ex, ey) in enumerate(((f"({x}) + ({r})", f"({y}) + ({r})"), (f"({x}) + ({l}) - ({r})", f"({y}) + ({r})"),
                                  (f"({x}) + ({r})", f"({y}) + ({w}) - ({r})"),
                                  (f"({x}) + ({l}) - ({r})", f"({y}) + ({w}) - ({r})"))):
        parts.append(cyl(f"{name}C{i}", f"2 * ({r})", h, ex, ey, z))
    return fuse(name, parts)


def fuse(name, parts):
    o = doc.addObject("Part::MultiFuse", name)
    o.Shapes, o.Refine = parts, True
    return o


def cut(name, base, tools):
    o = doc.addObject("Part::Cut", name)
    o.Base, o.Tool, o.Refine = base, fuse(name + "Tools", tools), True
    return o


XP = App.Rotation(V(0, 1, 0), 90)    # cylinder axis Z -> +X
XM = App.Rotation(V(0, 1, 0), -90)   # -> -X
YP = App.Rotation(V(1, 0, 0), -90)   # -> +Y
YM = App.Rotation(V(1, 0, 0), 90)    # -> -Y

# ---- PlugCross ---------------------------------------------------------------
so, zc = "PlugSleeveOuter", "ArmWidth / 2"
solids = [box("PlugSleeve", so, so, "PlugSleeveHeight", f"-{so} / 2", f"-{so} / 2")]
holes = [box("PlugBoomHole", "PlugBoomWidth + BoomClearance", "PlugBoomWidth + BoomClearance",
             "PlugSleeveHeight + 2 mm", "-(PlugBoomWidth + BoomClearance) / 2",
             "-(PlugBoomWidth + BoomClearance) / 2", "-1 mm"),
         cyl("PlugScrewHole", "ScrewHole", f"{so} + 2 mm", y=f"-{so} / 2 - 1 mm",
             z="ArmWidth + (PlugSleeveHeight - ArmWidth) / 2", rot=YP)]
for tag, rot, sx, sy in (("E", XP, 1, 0), ("W", XM, -1, 0), ("N", YP, 0, 1), ("S", YM, 0, -1)):
    lo = f"{so} / 2 - 0.5 mm"
    if sx:
        x = lo if sx > 0 else f"-{so} / 2 - SocketDepth"
        solids.append(box("PlugArm" + tag, "SocketDepth + 0.5 mm", "ArmWidth", "ArmWidth", x, "-ArmWidth / 2"))
    else:
        y = lo if sy > 0 else f"-{so} / 2 - SocketDepth"
        solids.append(box("PlugArm" + tag, "ArmWidth", "SocketDepth + 0.5 mm", "ArmWidth", "-ArmWidth / 2", y))
    sign = "" if (sx + sy) > 0 else "-"
    a, b = (f"{sign}{so} / 2", "0 mm") if sx else ("0 mm", f"{sign}{so} / 2")
    a5, b5 = (f"{sign}({so} / 2 + 5 mm)", "0 mm") if sx else ("0 mm", f"{sign}({so} / 2 + 5 mm)")
    holes.append(cone("PlugTaper" + tag, "Bore - TaperReduction", "Bore", "5 mm", a, b, zc, rot))
    holes.append(cyl("PlugSocket" + tag, "Bore", "SocketDepth - 5 mm + 1 mm", a5, b5, zc, rot))
plug = cut("PlugCross", fuse("PlugSolid", solids), holes)

# ---- ClipCross ---------------------------------------------------------------
so, half = "ClipSleeveOuter", "(ClipSleeveOuter / 2 - 1 mm)"
depth = "Bore + ClipWall"
slot = "(Bore - 2 * ClipLip)"
S = "(2 * (Bore + ClipWall))"
RX45 = App.Rotation(V(1, 0, 0), 45)
RY45 = App.Rotation(V(0, 1, 0), -45)


def ribs(tag, grip, h):
    """Round crush ribs on the two walls away from the clips. They press the boom against the other two walls.
    They start RibInset inside both sleeve ends and rise out of the wall as half ellipsoids, so that the
    boom aligns first and then slides onto them. The slope is less than 45 degrees and prints without supports."""
    p = f"(ClipPlay + ({grip}))"                       # rib height above the wall
    c = f"-(ClipBore / 2 + RibRadius - {p})"
    # the ellipsoid leaves the wall at this distance from its centre
    rise = f"(RibLead * sqrt(1 - pow(1 - {p} / RibRadius; 2)))"
    out = []
    for i, e in enumerate(("ClipBoomWidth / 4", "-ClipBoomWidth / 4")):
        for axis, x, y in (("X", c, e), ("Y", e, c)):
            t = f"{tag}Rib{axis}{i}"
            out.append(cyl(t, "2 * RibRadius", f"{h} - 2 * (RibInset + {rise})", x, y, f"RibInset + {rise}"))
            for end, z in (("Bottom", f"RibInset + {rise}"), ("Top", f"{h} - RibInset - {rise}")):
                o = doc.addObject("Part::Ellipsoid", t + end)
                o.setExpression("Radius1", q("RibLead"))       # along the boom
                o.setExpression("Radius2", q("RibRadius"))
                o.setExpression("Radius3", q("RibRadius"))
                place(o, x, y, z)
                out.append(o)
    return out


def wedge(name):
    """V-slot for the coax: narrow at the sleeve, wide at the mouth. The coax jams where the slot is as wide as the coax."""
    o = doc.addObject("Part::Wedge", name)
    grow = "(CoaxMouth - CoaxBottom) / 2 / CoaxSlotDepth * 1 mm"
    for prop, e in (("Xmin", "-CoaxBottom / 2"), ("Xmax", "CoaxBottom / 2"),
                    ("X2min", f"-CoaxMouth / 2 - {grow}"), ("X2max", f"CoaxMouth / 2 + {grow}"),
                    ("Ymin", "0 mm"), ("Ymax", "CoaxSlotDepth + 1 mm"),
                    ("Zmin", "-1 mm"), ("Zmax", "CoaxClipLength + 1 mm"),
                    ("Z2min", "-1 mm"), ("Z2max", "CoaxClipLength + 1 mm")):
        o.setExpression(prop, q(e))
    o.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), 90))   # slot depth towards -X
    o.setExpression("Placement.Base.x", q(f"-{so} / 2"))
    return o


def clipcross(name, t, more_solids=(), more_holes=()):
    """Closed sleeve with the two clips in the middle of its length. A 45 degree slope under
    each clip block lets it print without supports and stiffens it."""
    zl, zh = "ClipBase + ClipLowZ", "ClipBase + ClipHighZ"
    solids = [rbox(t + "Sleeve", so, so, "ClipSleeveLength", "SleeveCorner", f"-{so} / 2", f"-{so} / 2"),
              # low tube runs along X on the +Y face, high tube along Y on the +X face
              box(t + "BlockLow", f"2 * {half}", depth + " + 0.5 mm", zl + " + ClipJawTop",
                  f"-{half}", f"{so} / 2 - 0.5 mm"),
              box(t + "BlockHigh", depth + " + 0.5 mm", f"2 * {half}", zh + " + ClipJawTop",
                  f"{so} / 2 - 0.5 mm", f"-{half}"),
              # coax clip on the -X face: V-slot along the boom, open towards -X
              box(t + "CoaxBlock", "CoaxSlotDepth + 0.5 mm", "CoaxMouth + 5 mm", "CoaxClipLength",
                  f"-{so} / 2 - CoaxSlotDepth", "-(CoaxMouth + 5 mm) / 2")] + list(more_solids)
    holes = [rbox(t + "BoomHole", "ClipBore", "ClipBore", "ClipSleeveLength + 2 mm", "BoreCorner", "-ClipBore / 2", "-ClipBore / 2", "-1 mm"),
             cyl(t + "BoreLow", "Bore", f"{so} + 2 mm", f"-{so} / 2 - 1 mm", "ClipOffset", zl, XP),
             box(t + "SlotLow", f"{so} + 2 mm", slot, "ClipJawTop + 1 mm", f"-{so} / 2 - 1 mm",
                 f"ClipOffset - {slot} / 2", zl),
             cyl(t + "BoreHigh", "Bore", f"{so} + 2 mm", "ClipOffset", f"-{so} / 2 - 1 mm", zh, YP),
             box(t + "SlotHigh", slot, f"{so} + 2 mm", "ClipJawTop + 1 mm", f"ClipOffset - {slot} / 2",
                 f"-{so} / 2 - 1 mm", zh),
             # slopes under the two blocks
             box(t + "SlopeLow", f"2 * {half} + 0.4 mm", f"2 * {S}", S, f"-{half} - 0.2 mm", f"{so} / 2",
                 f"-{S} * sqrt(2)"),
             box(t + "SlopeHigh", f"2 * {S}", f"2 * {half} + 0.4 mm", S, f"{so} / 2", f"-{half} - 0.2 mm",
                 f"-{S} * sqrt(2)"),
             wedge(t + "CoaxSlot")] + list(more_holes)
    doc.getObject(t + "SlopeLow").Placement.Rotation = RX45
    doc.getObject(t + "SlopeHigh").Placement.Rotation = RY45
    lips = [cyl(t + f"CoaxLip{i}", "2 * CoaxLip", "CoaxClipLength", f"-{so} / 2 - CoaxSlotDepth + CoaxLip",
                f"{sg}CoaxMouth / 2") for i, sg in enumerate(("", "-"))]
    return fuse(name, [cut(t + "Cut", fuse(t + "Solid", solids), holes)] + ribs(t, "BoomGrip", "ClipSleeveLength") + lips)


clip = clipcross("ClipCross", "Clip")

# ---- DrivenCross: ClipCross with a chamber for an SO-239 or N socket ---------------
# The socket points along the boom (-Z). Mount this cross with the socket towards the reflector.
bo = "(BigChamber + 2 * FeedWall)"
cy = f"(-{so} / 2 - {bo} / 2 + 0.5 mm)"
cx = f"({so} / 2 - 1 mm - {bo} / 2)"    # the chamber stays clear of the high diagonal
driven = clipcross("DrivenCross", "Drv", [
    rbox("DrvChamberOuter", bo, bo, "FeedFloor + BigChamberDepth", "BoxCorner + FeedWall", f"{cx} - {bo} / 2", f"{cy} - {bo} / 2")], [
    rbox("DrvChamber", "BigChamber", "BigChamber", "BigChamberDepth + 20 mm", "BoxCorner", f"{cx} - BigChamber / 2",
         f"{cy} - BigChamber / 2", "FeedFloor"),
    cyl("DrvHole", "BigHole", "FeedFloor + 2 mm", cx, cy, "-1 mm"),
    cyl("DrvCoaxHole", "CoaxHole", "FeedWall + 2 mm", f"{cx} + {bo} / 2 - FeedWall - 1 mm", cy,
        "FeedFloor + BigChamberDepth - 5 mm", XP)])

# ---- FitRings: three test rings, the taller the tighter ---------------------------
# Same rib ends as in the crosses. The rings are high enough to keep 7 to 11 mm of full rib.
rings = []
for i, (dg, h) in enumerate((("- 0.2 mm", "18 mm"), ("", "20 mm"), ("+ 0.2 mm", "22 mm"))):
    body = cut(f"FitRingCut{i + 1}", rbox(f"FitRingBody{i + 1}", so, so, h, "SleeveCorner", f"-{so} / 2", f"-{so} / 2"), [
        rbox(f"FitRingHole{i + 1}", "ClipBore", "ClipBore", h + " + 2 mm", "BoreCorner", "-ClipBore / 2", "-ClipBore / 2", "-1 mm"),
        box(f"FitRingDummy{i + 1}", "1 mm", "1 mm", "1 mm", z="-5 mm")])
    rings.append(fuse(f"FitRing{i + 1}", [body] + ribs(f"Fit{i + 1}", f"BoomGrip {dg}", h)))

# ---- FeedBox: round box at the feed corner of the driven loop ---------------------
# Tube end at the origin, tube towards -X, floor on Z = 0. The centre of the round box is the loop
# corner: the two wire ends enter along radii at 45 degrees to the tube, in line with the loop sides,
# at the height of the tube axis. They are knotted in the well and go up to the BNC socket. The
# socket sits above the tube in a flat wall and points back along the tube, towards the boom.
w = "(Bore + 2 * SocketWall)"
xc, FR = "FeedCornerOffset", "(FeedOuter / 2)"
top = f"({w} + 2 * BncRoom)"
zb = f"({w} + BncRoom)"
xp = "(FeedCornerOffset - FeedPanel - FeedFloor)"                     # outer face of the BNC wall
fx = f"(FeedCornerOffset - sqrt(({FR} + FeedFillet)^2 - ({w} / 2 + FeedFillet)^2))"
fy = f"(({w} / 2 + FeedFillet) * {FR} / ({FR} + FeedFillet))"
py = f"sqrt({FR}^2 - (FeedPanel + FeedFloor)^2)"
feedcut = cut("FeedBoxCut", fuse("FeedBoxBody", [
    box("FeedSocketBlock", "TipSocketDepth + FeedCornerOffset", w, w, "-TipSocketDepth", f"-{w} / 2"),
    cone("FeedFoot", "FeedOuter - 1.6 mm", "FeedOuter", "0.8 mm", xc),
    cyl("FeedBoxOuter", "FeedOuter", f"{top} - 0.8 mm", xc, z="0.8 mm"),
    box("FeedFilletWeb", f"FeedCornerOffset - {fx}", f"2 * {fy}", w, fx, f"-{fy}")]), [
    cyl("FeedSocket", "Bore + 0.2 mm", "TipSocketDepth - 5 mm + 1 mm", "-TipSocketDepth - 1 mm", z=f"{w} / 2", rot=XP),
    cone("FeedTaper", "Bore + 0.2 mm", "Bore - 0.1 mm", "5 mm", "-5 mm", z=f"{w} / 2", rot=XP),
    cyl("FeedFilletCutA", "2 * FeedFillet", f"{w} + 2 mm", fx, f"{w} / 2 + FeedFillet", "-1 mm"),
    cyl("FeedFilletCutB", "2 * FeedFillet", f"{w} + 2 mm", fx, f"-{w} / 2 - FeedFillet", "-1 mm"),
    cyl("FeedChamber", "FeedInner", "2 * BncRoom + 1 mm", xc, z=w),
    box("FeedFlatCut", f"{FR} + 1 mm", "FeedOuter + 2 mm", "2 * BncRoom + 1 mm", f"{xp} - {FR} - 1 mm", f"-{FR} - 1 mm", w),
    box("FeedWellCut", "FeedWell", "FeedInner - 8 mm", f"{w} / 2 + WireHoleDiameter / 2 + 1.5 mm",
        "FeedCornerOffset - FeedWell / 2", "-(FeedInner - 8 mm) / 2", f"{w} / 2 - WireHoleDiameter / 2 - 0.5 mm"),
    cyl("FeedWireHoleA", "WireHoleDiameter", f"{FR} + 1 mm", xc, z=f"{w} / 2", rot=App.Rotation(V(0, 0, 1), V(-1, 1, 0))),
    cyl("FeedWireHoleB", "WireHoleDiameter", f"{FR} + 1 mm", xc, z=f"{w} / 2", rot=App.Rotation(V(0, 0, 1), V(-1, -1, 0)))])
feedwall = cut("FeedBoxWall", fuse("FeedBoxWithWall", [feedcut,
    box("FeedBncWall", "FeedFloor", f"2 * {py}", "2 * BncRoom", xp, f"-{py}", w)]), [
    cyl("FeedBncHole", "BncHole", "FeedFloor + 2 mm", f"{xp} - 1 mm", z=zb, rot=XP),
    box("FeedBncDummy", "1 mm", "1 mm", "1 mm", z="-5 mm")])
feed = fuse("FeedBox", [feedwall, box("FeedBncFlat", "FeedFloor", "BncHole", "BncHole / 2 - BncFlat + 0.3 mm",
                                      xp, "-BncHole / 2", f"{zb} + BncFlat")])
# FeedLid: origin on the box axis, outer face on Z = 0
lid = cut("FeedLid", fuse("FeedLidBody", [
    cone("FeedLidEdge", "FeedOuter - 1.2 mm", "FeedOuter", "0.6 mm"),
    cyl("FeedLidPlate", "FeedOuter", "1 mm", z="0.6 mm"),
    cyl("FeedLidPlug", "FeedInner - LidClearance", "2.5 mm", z="1.5 mm")]), [
    cyl("FeedLidHollow", "FeedInner - LidClearance - 3.2 mm", "3 mm", z="1.6 mm"),
    box("FeedLidFlatA", f"{FR} + 1 mm", "FeedOuter + 2 mm", "6 mm", f"-FeedPanel - FeedFloor - {FR} - 1 mm", f"-{FR} - 1 mm", "-1 mm"),
    box("FeedLidNotch", "3 mm", "6 mm", "1 mm", f"{FR} - 2 mm", "-3 mm", "0.8 mm"),   # for a fingernail or a screwdriver
    box("FeedLidFlatB", "FeedFloor + 1 mm", "FeedOuter + 2 mm", "4 mm", "-FeedPanel - FeedFloor - 0.5 mm + LidClearance / 2 - 0.5 mm", f"-{FR} - 1 mm", "1.6 mm")])

# ---- ConnectorLid: lid of the DrivenCross chamber -----------------------------
connlid = fuse("ConnectorLid", [
    # 0.7 mm narrower on two sides: the chamber reaches 0.5 mm into the sleeve, which stands higher than the lid
    rbox("ConnLidPlate", bo, f"{bo} - 1.4 mm", "1.6 mm", "BoxCorner + FeedWall", y=f"-{bo} / 2 + 0.7 mm"),
    rbox("ConnLidPlug", "BigChamber - LidClearance", "BigChamber - LidClearance", "2.5 mm", "BoxCorner",
         "FeedWall + LidClearance / 2", "-(BigChamber - LidClearance) / 2", "1.5 mm")])

# ---- BoomJoiner: boom along X. The middle carries the Moxon MastAdapter -----------
A, R, C = "AdapterSquare", "AdapterCorner", "AdapterSeat"
SR = "SpigotCorner"
solids = [box("JoinerSpigotsA", "JoinerLength", "Spigot", f"Spigot - 2 * {SR}", "-JoinerLength / 2", "-Spigot / 2", f"-Spigot / 2 + {SR}"),
          box("JoinerSpigotsB", "JoinerLength", f"Spigot - 2 * {SR}", "Spigot", "-JoinerLength / 2", f"-Spigot / 2 + {SR}", "-Spigot / 2"),
          cyl("JoinerSpigotC0", f"2 * {SR}", "JoinerLength", "-JoinerLength / 2", f"Spigot / 2 - {SR}", f"Spigot / 2 - {SR}", XP),
          cyl("JoinerSpigotC1", f"2 * {SR}", "JoinerLength", "-JoinerLength / 2", f"-(Spigot / 2 - {SR})", f"Spigot / 2 - {SR}", XP),
          cyl("JoinerSpigotC2", f"2 * {SR}", "JoinerLength", "-JoinerLength / 2", f"Spigot / 2 - {SR}", f"-(Spigot / 2 - {SR})", XP),
          cyl("JoinerSpigotC3", f"2 * {SR}", "JoinerLength", "-JoinerLength / 2", f"-(Spigot / 2 - {SR})", f"-(Spigot / 2 - {SR})", XP),
          box("JoinerSeatA", C, A, f"{A} - 2 * {R}", f"-{C} / 2", f"-{A} / 2", f"-{A} / 2 + {R}"),
          box("JoinerSeatB", C, f"{A} - 2 * {R}", A, f"-{C} / 2", f"-{A} / 2 + {R}", f"-{A} / 2")]
for i, (sy, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
    solids.append(cyl(f"JoinerCorner{i}", f"2 * {R}", C, f"-{C} / 2",
                      f"{'' if sy > 0 else '-'}({A} / 2 - {R})", f"{'' if sz > 0 else '-'}({A} / 2 - {R})", XP))
for t, sg in (("L", "-"), ("R", "")):
    for u, su in (("a", ""), ("b", "-")):     # bump near each prong tip, rounded for easy entry
        solids.append(cyl(f"JoinerBump{t}{u}", "6 mm", "Spigot", f"{sg}(JoinerLength / 2 - 5 mm)",
                          f"{su}(Spigot / 2 - 3 mm + SpigotClearance / 2 + SpigotGrip / 2)", "-Spigot / 2"))
holes = [box("JoinerSlot" + t, "SpigotSlotDepth + 1 mm", "SpigotSlot", "Spigot + 2 mm",
             "JoinerLength / 2 - SpigotSlotDepth" if sg == "" else "-JoinerLength / 2 - 1 mm",
             "-SpigotSlot / 2", "-Spigot / 2 - 1 mm") for t, sg in (("L", "-"), ("R", ""))]
# Mast holes for thin tips, same sizes as in the MastAdapterSmall. The largest is in the middle. They run
# across the printed layers, so they print round and need no supports.
for h, x in (("A", "-(SmallHoleC / 2 + JoinerHoleGap + SmallHoleA / 2)"), ("B", "SmallHoleC / 2 + JoinerHoleGap + SmallHoleB / 2"), ("C", "0 mm")):
    holes.append(cyl("JoinerMastHole" + h, "SmallHole" + h, f"{A} + 2 mm", x, z=f"-{A} / 2 - 1 mm"))
joiner = cut("BoomJoiner", fuse("JoinerSolid", solids), holes)

# ---- MastAdapter: the shared part of ../Mast_accessories, also used by the Moxon kit -----------
# Socket along Y for the joiner middle, mast holes along Z, origin in the socket centre. The binder stores
# a copy of the shape, so the finished file works without that repository. A link to another file
# needs a saved file, so the document is saved here for the first time.
SHARED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Mast_accessories", "MastAdapter.FCStd")
SHARED = os.path.normpath(SHARED)
if not os.path.exists(SHARED):
    raise RuntimeError(f"{SHARED} is missing. Run: git clone https://github.com/oe1ebg/Mast_accessories {os.path.dirname(SHARED)}")
doc.saveAs(os.path.abspath(os.path.join(OUT, "Quad_OE1EBG.FCStd")))
shared_doc = App.openDocument(SHARED)
App.setActiveDocument(doc.Name)
mast = doc.addObject("PartDesign::SubShapeBinder", "MastAdapter")
mast.Support = [(shared_doc.getObjectsByLabel("MastAdapter")[0], ("",))]
doc.recompute()
# The coax route, the joiner and the drawings use these parameters, so they must match the shared part.
bores = [f.Surface for f in mast.Shape.Faces if isinstance(f.Surface, Part.Cylinder) and abs(f.Surface.Axis.z) > 0.99]
for h in "ABCD":
    assert any(abs(2 * c.Radius - g("MastHole" + h)) < 0.01 and abs(c.Center.x - g(f"MastHole{h}X")) < 0.01 for c in bores), \
        f"MastHole{h} does not match Mast_accessories/MastAdapter.FCStd"
box_ = mast.Shape.optimalBoundingBox(True, False)
assert g("MastAdapterWidth") - 0.1 < box_.YLength < g("AdapterSeat"), "MastAdapterWidth or AdapterSeat does not match"

# ---- MastAdapterSmall: light accessory for thin mast tips, same socket ----------------
# The holes lie beside each other along the boom, so each mast stands equally close to the boom.
ST = "SmallThickness"
MS, MR, MW = "MastSocket", "MastSocketCorner", "MastAdapterWidth"


def mast_socket(t):
    """The square hole for the joiner middle, along Y."""
    out = [box(t + "SocketA", MS, MW + " + 2 mm", f"{MS} - 2 * {MR}", f"-{MS} / 2", f"-{MW} / 2 - 1 mm", f"-{MS} / 2 + {MR}"),
           box(t + "SocketB", f"{MS} - 2 * {MR}", MW + " + 2 mm", MS, f"-{MS} / 2 + {MR}", f"-{MW} / 2 - 1 mm", f"-{MS} / 2")]
    for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        out.append(cyl(f"{t}SocketCorner{i}", f"2 * {MR}", MW + " + 2 mm", f"{'' if sx > 0 else '-'}({MS} / 2 - {MR})",
                       f"-{MW} / 2 - 1 mm", f"{'' if sz > 0 else '-'}({MS} / 2 - {MR})", YP))
    return out


tools = mast_socket("Small")
for h in "ABC":
    tools.append(cyl("SmallHoleCut" + h, "SmallHole" + h, ST + " + 2 mm", "SmallHoleX", f"SmallHole{h}Y - {MW} / 2", f"-{ST} / 2 - 1 mm"))
small = cut("MastAdapterSmall", rbox("SmallBlock", f"{ST} / 2 + SmallHoleX + SmallHoleC / 2 + SmallWall", MW, ST, "3 mm",
                                     f"-{ST} / 2", f"-{MW} / 2", f"-{ST} / 2"), tools)

# ---- DrillJig: wire hole in a spreader tube, WireHoleMargin from the tube end ----------
# The tube goes in up to the end wall. Drill down through the guide. The guide hole is blind: under
# the tube there is room for the drill tip, then a solid floor, so the drill does not reach the table.
# The flat base keeps the holes at both tube ends in the same direction: put a jig on each end and lay
# both on the table.
# The chips leave through the end wall, a cross hole under the tube and two windows. All of them get
# wider outwards. The tube rests on the ring around the end hole; the groove keeps chips away from it.
jz = "(JigFloor + JigTipRoom + (SpreaderDiameter + JigPlay) / 2)"
jx = "JigStop + WireHoleMargin"
chip = "(JigFloor + JigTipRoom / 2)"
tools = [
    cyl("JigBore", "SpreaderDiameter + JigPlay", "JigLength", "JigStop", z=jz, rot=XP),
    cone("JigEntry", "SpreaderDiameter + JigPlay", "SpreaderDiameter + JigPlay + 2 * JigChamfer", "JigChamfer",
         "JigLength - JigChamfer", z=jz, rot=XP),
    cyl("JigGuideHole", "WireHoleDiameter", "JigHeight", jx, z="JigFloor"),
    cone("JigGuideChamfer", "WireHoleDiameter", "WireHoleDiameter + 2 * JigChamfer", "JigChamfer", jx, z="JigHeight - JigChamfer"),
    cyl("JigEnd", "JigEndHole", "JigStop", z=jz, rot=XP),
    cone("JigEndCone", "JigEndFunnel", "JigEndHole", "JigStop - JigEndChamfer - JigEndLand", z=jz, rot=XP),
    cone("JigEndInside", "JigEndHole", "JigEndHole + 2 * JigEndChamfer", "JigEndChamfer", "JigStop - JigEndChamfer", z=jz, rot=XP),
    cyl("JigGroove", "SpreaderDiameter + JigPlay + 2 * JigGrooveDepth", "JigGrooveWidth", "JigStop", z=jz, rot=XP),
    cyl("JigChipHoleCut", "JigChipHole", "JigWidth", jx, "-JigWidth / 2", chip, YP)]
for tag, sign, rot, turn in (("Front", "-", YM, App.Rotation(V(1, 0, 0), 180)), ("Back", "", YP, None)):
    tools.append(cone("JigChipCone" + tag, "JigChipHole", "JigChipFlare", "JigWidth / 2 - 3 mm", jx, f"{sign}3 mm", chip, rot))
    tools.append(flare("JigWindow" + tag, "JigWindow", "JigWindow", "JigWidth / 2 - 2 mm", "JigWindowFlare",
                       "JigStop", f"{sign}2 mm", jz, turn))

# Markings: the depth mark lies in the plane of the end wall, where the tube end must be. The cross
# lines point at the drill guide. Each face has its own axes: X as the text runs, Y up, Z outwards.
FACES = {"Front": (V(1, 0, 0), V(0, 0, 1), V(0, -1, 0), ("0 mm", "-JigWidth / 2", "0 mm")),
         "Back": (V(-1, 0, 0), V(0, 0, 1), V(0, 1, 0), ("0 mm", "JigWidth / 2", "0 mm")),
         "Top": (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), ("0 mm", "0 mm", "JigHeight")),
         "Entry": (V(0, 1, 0), V(0, 0, 1), V(1, 0, 0), ("JigLength", "0 mm", "0 mm"))}


def engrave(name, face, shape, x, y):
    """Flat shape, centred on its origin, cut JigMarkDepth deep into a face of the jig.

    x counts along the jig (or across it on the entry face), y up (or across it on the top face)."""
    right, up, out, origin = FACES[face]
    f = doc.addObject("Part::Feature", name + "Outline")
    f.Shape = shape
    pos = [o if not r and not u else f"{o} + ({x}) * {abs(r):g} + ({y}) * {u:g}" for o, r, u in zip(origin, right, up)]
    place(f, *pos, rot=App.Rotation(right, up, out, "ZXY"))
    e = doc.addObject("Part::Extrusion", name)
    e.Base, e.DirMode, e.Dir, e.Solid = f, "Custom", out, True
    e.LengthFwd = 0.1                                  # sticks out a little, for a clean cut
    e.setExpression("LengthRev", q("JigMarkDepth"))
    return e


mm = lambda v: f"{v:g} mm"
mw, md, mh = "JigMarkWidth", "JigMarkDepth", "JigHeight"
arrow_z = 17.4                                         # above the windows, below the text
arrow = Part.Face(Part.makePolygon([V(-1.7, 0, 0), V(1.7, 1.5, 0), V(1.7, -1.5, 0), V(-1.7, 0, 0)]))
for tag, y, turned in (("Front", "-JigWidth / 2", False), ("Back", f"JigWidth / 2 - {md}", True)):
    tools += [box("JigDepthLine" + tag, mw, md, f"{mh} - ({jz} + JigWindow / 2 + JigWindowFlare + 0.15 mm)", f"JigStop - {mw} / 2", y,
                  f"{jz} + JigWindow / 2 + JigWindowFlare + 0.15 mm"),
              box("JigFeedLine" + tag, "JigLength - JigStop - 5.5 mm", md, mw, "JigStop + 3 mm", y, f"{mm(arrow_z)} - {mw} / 2"),
              engrave("JigFeedArrow" + tag, tag, arrow.mirror(V(), V(1, 0, 0)) if turned else arrow, "JigStop + 2.5 mm", mm(arrow_z))]
tools += [box("JigDepthLineTop", mw, "JigWidth", md, f"JigStop - {mw} / 2", "-JigWidth / 2", f"{mh} - {md}"),
          box("JigCrossFront", mw, "JigWidth / 2 - 3.6 mm", md, f"{jx} - {mw} / 2", "-JigWidth / 2", f"{mh} - {md}"),
          box("JigCrossBack", mw, "JigWidth / 2 - 3.6 mm", md, f"{jx} - {mw} / 2", "3.6 mm", f"{mh} - {md}"),
          box("JigCrossLeft", "1.6 mm", mw, md, f"{jx} - 5.2 mm", f"-{mw} / 2", f"{mh} - {md}"),
          box("JigCrossRight", "1.6 mm", mw, md, f"{jx} + 3.6 mm", f"-{mw} / 2", f"{mh} - {md}")]
for name, face, text, height, x, y in (
        ("JigTextDepth", "Front", f"TUBE {g('JigLength') - g('JigStop'):g} mm", 2.7, 18.7, 22),
        ("JigTextBrand", "Back", "OE1EBG", 4.6, 18.5, 22),
        ("JigTextDrill", "Top", "DRILL", 3.2, 25, 3.2), ("JigTextDrillSize", "Top", f"{g('WireHoleDiameter'):g} mm", 2.5, 25, -3.2),
        ("JigTextTube", "Entry", "TUBE", 3.3, 0, 21.4), ("JigTextTubeSize", "Entry", f"{g('SpreaderDiameter'):g} mm", 3, 0, 4)):
    tools.append(engrave(name, face, lettering.faces(text, height), mm(x), mm(y)))
jig = cut("DrillJig", rbox("JigBlock", "JigLength", "JigWidth", "JigHeight", "2 mm", y="-JigWidth / 2"), tools)

doc.recompute()
bad = [o.Name for o in doc.Objects if not o.isValid()]
print("objects", len(doc.Objects), "invalid", bad)
ALL = [plug, clip, driven, feed, lid, connlid, joiner, mast, small, jig] + rings
for o in ALL:
    b = o.Shape.BoundBox
    print(o.Name, "valid", o.Shape.isValid(), "solids", len(o.Shape.Solids), "g PETG %.1f" % (o.Shape.Volume * 1.27e-3),
          [round(v, 1) for v in (b.XLength, b.YLength, b.ZLength)])
for o in doc.Objects:
    if hasattr(o, "Visibility"):
        o.Visibility = o in ALL
plug.Visibility = False
for o, (x, y) in zip([clip, driven, feed, lid, connlid, joiner, mast] + rings,
                     ((0, 0), (70, 0), (150, 0), (150, 45), (70, -95), (60, 75), (20, 120), (-50, -40), (-50, -10), (-50, 20))):
    o.Placement.Base = V(x, y, 7.5 if o is joiner else (14.6 if o is mast else 0))
jig.Placement.Base = V(-50, 60, 0)
small.Placement.Base = V(-50, 110, g("SmallThickness") / 2)
printed = doc.addObject("App::DocumentObjectGroup", "PrintedParts")
printed.addObjects([plug] + ALL[1:])
doc.recompute()

# ---- Assemblies: reference only, not for printing --------------------------------------
# Local frame: boom along Z, reflector at low Z. The feed diagonal is along X. TURN brings the boom
# to world X and the mast to the vertical.
import math

# Wire loop lengths (reflector, driven, director 1, director 2), loop positions from the rear boom end,
# the two boom pieces (rear, front), the thin coax of the SO-239/N version, and the depth below the
# boom at which the coax is taped to the mast, all in mm. The BOM sheets and the drawings use both bands.
ANTENNAS = {"2m": dict(loops=(2135, 2037, 2009, 2009), planes=(19, 343, 607, 989), boom=(489, 489), coax=450, tape=110),
            "70cm": dict(loops=(718, 669, 657, 657), planes=(19, 145, 222, 379), boom=(169, 199), coax=230, tape=110)}
TURN = App.Rotation(V(1, 1, 1), 120)
bwid, bwall, off, sov = g("ClipBoomWidth"), g("BoomWall"), g("ClipOffset"), g("ClipSleeveOuter")
zl, zh = g("ClipBase") + g("ClipLowZ"), g("ClipBase") + g("ClipHighZ")
rt, rw = g("SpreaderDiameter") / 2, 1.3
seat = g("AdapterSeat")
COAX_R, COAX_BEND = 2.5, 25               # radius and bend radius of the coax, mm
COAX_PATH = {}                            # corners of the coax per band and socket, filled by antenna()


def rod(p1, p2, r, ri=0):
    d = p2 - p1
    s = Part.makeCylinder(r, d.Length, p1, d)
    return s.cut(Part.makeCylinder(ri, d.Length, p1, d)) if ri else s


def path(points, r):
    return [rod(a, b, r) for a, b in zip(points, points[1:])] + [Part.makeSphere(r, p) for p in points[1:-1]]


def cable(points, r, bend):
    """Round cable along a polyline whose corners are rounded with the given bend radius."""
    edges, start = [], points[0]
    for a, b, c in zip(points, points[1:], points[2:]):
        u, v = (a - b).normalize(), (c - b).normalize()
        angle = u.getAngle(v)                    # inner angle at the corner b
        t = bend / math.tan(angle / 2)           # corner to the start of the arc
        p1, p2 = b + u * t, b + v * t
        mid = b + (u + v).normalize() * (bend / math.sin(angle / 2) - bend)
        assert (p1 - start).dot(b - start) > 0 and t < (c - b).Length, "the cable corners are too close"
        edges += [Part.LineSegment(start, p1).toShape(), Part.Arc(p1, mid, p2).toShape()]
        start = p2
    wire = Part.Wire(edges + [Part.LineSegment(start, points[-1]).toShape()])
    ring = Part.Wire(Part.Circle(points[0], points[1] - points[0], r).toShape())
    return wire.makePipeShell([ring], True, False)


def square_tube(z0, length):
    o = Part.makeBox(bwid, bwid, length, V(-bwid / 2, -bwid / 2, z0))
    return o.cut(Part.makeBox(bwid - 2 * bwall, bwid - 2 * bwall, length, V(-bwid / 2 + bwall, -bwid / 2 + bwall, z0)))


def antenna(band, conn="BNC", mast_below=None):
    """All parts of one antenna in the local frame: name -> (printed part or shape, placement, color)."""
    ant = ANTENNAS[band]
    rear, front = ant["boom"]
    zmast, tape = rear + seat / 2, ant["tape"]
    mast_below = mast_below or ant["loops"][0] * 0.177 + 150     # mast shown below the boom
    big = conn == "SO239"
    out, tubes, wires = {}, [], []
    here = App.Placement()
    m, fco = g("WireHoleMargin"), g("FeedCornerOffset")
    for i, (C, zp) in enumerate(zip(ant["loops"], ant["planes"])):
        zc = zp - (zl + zh) / 2                      # sleeve start, so that the loop is at zp
        part = driven if big and i == 1 else clip
        out[f"Cross{i + 1}"] = (part, App.Placement(V(0, 0, zc), App.Rotation()), None)
        D = C * math.sqrt(2) / 4
        E, N = V(off + D / 2, off, zc + zl), V(off, off + D / 2, zc + zh)
        W_, S_ = V(off - D / 2, off, zc + zl), V(off, off - D / 2, zc + zh)
        tubes.append(rod(S_ - V(0, m, 0), N + V(0, m, 0), rt, rt - 1))
        wires += path([E, N, W_, S_, E], rw)
        if i != 1:
            tubes.append(rod(W_ - V(m, 0, 0), E + V(m, 0, 0), rt, rt - 1))
            continue
        # driven element: feed box on the +X end, turned so that the socket and the lid are on the reflector side
        wb = g("Bore") + 2 * g("SocketWall")
        xe = E.x - fco                               # tube end; the loop corner E is the centre of the feed box
        tubes.append(rod(W_ - V(m, 0, 0), V(xe, off, zc + zl), rt, rt - 1))
        fb = V(xe, off, zc + zl + wb / 2)
        out["FeedBox_"] = (feed, App.Placement(fb, App.Rotation(V(1, 0, 0), 180)), None)
        out["FeedLid_"] = (lid, App.Placement(V(E.x, off, fb.z - wb - 2 * g("BncRoom") - 1.6), App.Rotation()), None)
        zf = fb.z - wb - g("BncRoom")                # BNC axis
        xp = E.x - g("FeedPanel") - g("FeedFloor")   # outer face of the BNC wall
        wires += [rod(E, V(E.x, E.y, zf), rw)]       # the two wire ends go up to the socket
        # Coax: over the boom behind the driven cross, from the reflector side through its clip, along the
        # boom to the mast, which is on the same side of the boom as the clips, and straight down.
        xc, zs = -sov / 2 - 4.6, zc + zl - rt - 2.6  # axis in the V-slots; axis beside the feed spreader
        xmast, zcm = -g("MastHoleDX"), zmast - 10 - COAX_R - 0.1
        rest = [V(xc, 0, min(zc + 90, zmast - 21)), V(xmast, -tape * 0.7, zcm), V(xmast, -mast_below, zcm)]
        if big:
            bx = sov / 2 - 1 - (g("BigChamber") + 2 * g("FeedWall")) / 2      # axis of the socket
            by = -sov / 2 - (g("BigChamber") + 2 * g("FeedWall")) / 2 + 0.5
            out["ConnectorLid_"] = (connlid, App.Placement(
                V(bx + (g("BigChamber") + 2 * g("FeedWall")) / 2, by, zc + g("FeedFloor") + g("BigChamberDepth") + 1.6),
                App.Rotation(V(0, 1, 0), 180)), None)
            plug = [rod(V(bx, by, zc - 12), V(bx, by, zc + 14), 7.9), rod(V(bx, by, zc - 35), V(bx, by, zc), 11)]
            z1 = zc - 35
            # back from the plug, in a turn of 25 mm radius beside the plug, and into the clip
            points = [V(bx, by, z1), V(bx, by, z1 - 41), V(-56, by / 2, z1 - 41), V(-56, by / 2, zc - 36), V(xc, 0, zc - 4)] + rest
            xa, xb = (34, 56) if band == "70cm" else (45, 80)
            thin = [V(bx + 15, by, zc + 17.5), V(xa, by, zc + 8), V(xb, off, zs + 1), V(xp - 45, off, zs + 1),
                    V(xp - 22, off, zf), V(xp + 6, off, zf)]
            out["ThinCoax"] = (cable(thin, 1.3, 6), here, (0.55, 0.3, 0.1))
        else:
            plug = [rod(V(xp - 12, off, zf), V(xp + 14, off, zf), 4.7), rod(V(xp - 1.5, off, zf), V(xp, off, zf), 7),
                    rod(V(xp - 34, off, zf), V(xp - 1.5, off, zf), 7.25)]
            points = [V(xp - 34, off, zf)] + ([V(xp - 70, off, zf), V(xp - 120, off, zs), V(75, off, zs)] if band == "2m" else [V(66, off, zf)])
            points += [V(32, 52, zc - 38), V(xc, 52, zc - 38), V(xc, 0, zc - 38)] + rest
        out["SocketAndPlug"] = (Part.makeCompound(plug), here, (0.7, 0.7, 0.72))
        COAX_PATH[band, conn] = points
        out["Coax"] = (cable(points, COAX_R, COAX_BEND), here, (0.1, 0.1, 0.1))
    out["BoomTubes"] = (Part.makeCompound([square_tube(0, rear), square_tube(rear + seat, front)]), here, (0.85, 0.85, 0.88))
    out["Diagonals"] = (Part.makeCompound(tubes), here, (0.95, 0.95, 0.95))
    out["WireLoops"] = (Part.makeCompound(wires), here, (0.95, 0.8, 0.1))
    out["Mast"] = (rod(V(-g("MastHoleDX"), -mast_below, zmast), V(-g("MastHoleDX"), 25, zmast), 10, 9), here, (0.25, 0.25, 0.25))
    out["BoomJoiner_"] = (joiner, App.Placement(V(0, 0, zmast), App.Rotation(V(0, 1, 0), -90)), None)
    out["MastAdapter_"] = (mast, App.Placement(App.Matrix(-1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, zmast, 0, 0, 0, 1)), None)
    return out


asm = doc.addObject("App::Part", "Antenna2m")
asm.Label = "Antenna 2 m (reference assembly)"
for name, (what, placement, color) in antenna("2m").items():
    if color is None:                                # printed part
        o = doc.addObject("App::Link", name)
        o.LinkedObject, o.Placement = what, placement
    else:
        o = doc.addObject("Part::Feature", name)
        o.Shape = what
        if App.GuiUp:
            o.ViewObject.ShapeColor = color
    asm.addObject(o)
asm.Placement = App.Placement(V(0, 300, 800), TURN)

# ---- Bill of materials: one sheet per band and connector, read by freecad_tools --------
# freecad_tools reads column A as label, B as integer quantity, then the config "fields" in order.


def bom_rows(ant, big_socket):
    margin, corner = g("WireHoleMargin"), g("FeedCornerOffset")
    spreader = f"PVC round tube {g('SpreaderDiameter'):g} x {g('SpreaderWall'):g} mm"
    square = f"PVC square tube {bwid:g} x {bwid:g} x {bwall:g} mm"
    wire = "Helukabel 29121, H05V-K 1 mm2"
    refl, driven_, dir1, dir2 = ant["loops"]
    assert dir1 == dir2, "the directors share one BOM row"
    diag = lambda c: round(c * math.sqrt(2) / 4 + 2 * margin)
    feed_diag = round(driven_ * math.sqrt(2) / 4 + margin - corner)
    rear, front = ant["boom"]
    boom = ([("Boom half", 2, rear, square, "")] if rear == front else
            [("Boom rear piece", 1, rear, square, "Reflector and driven element"),
             ("Boom front piece", 1, front, square, "Directors")])
    rows = boom + [
        ("Reflector spreader", 2, diag(refl), spreader, "Wire hole at both ends"),
        ("Driven spreader", 1, diag(driven_), spreader, "Wire hole at both ends"),
        ("Driven feed spreader", 1, feed_diag, spreader, "Wire hole at one end, FeedBox at the other"),
        ("Director spreader", 4, diag(dir1), spreader, "Wire hole at both ends"),
        ("Reflector wire", 1, refl + 30, wire, f"Loop {refl} mm plus splice"),
        ("Driven wire", 1, driven_ + 80, wire, f"Loop {driven_} mm plus two ends"),
        ("Director wire", 2, dir1 + 30, wire, f"Loop {dir1} mm plus splice")]
    if big_socket:
        rows += [("SO-239 or N socket", 1, "", "Single-hole, 5/8 inch-24 thread, with nut", "Sits in the DrivenCross"),
                 ("Thin coax", 1, ant["coax"], "RG-316 or RG-174", "FeedBox to DrivenCross, trim to fit")]
    else:
        rows += [("BNC panel socket", 1, "", "Single-hole with nut, D-hole 9.2 mm", "Sits in the FeedBox")]
    printed_parts = [(clip, 3 if big_socket else 4)] + ([(driven, 1), (connlid, 1)] if big_socket else [])
    printed_parts += [(feed, 1), (lid, 1), (joiner, 1), (mast, 1)]
    return rows + [(o.Label, n, "", "PETG, printed", "") for o, n in printed_parts]


boms = doc.addObject("App::DocumentObjectGroup", "BillsOfMaterials")
for band, ant in ANTENNAS.items():
    for conn in ("BNC", "SO239"):
        sheet = doc.addObject("Spreadsheet::Sheet", f"BOM_{band}_{conn}")
        boms.addObject(sheet)
        for y, row in enumerate([("Label", "Quantity", "Length_mm", "Material", "Note")] + bom_rows(ant, conn == "SO239"), 1):
            for col, value in zip("ABCDE", row):
                if value != "":
                    sheet.set(f"{col}{y}", str(value))
        for col, width in zip("ABCDE", (170, 70, 80, 290, 290)):
            sheet.setColumnWidth(col, width)
doc.recompute()

# ---- Drawing pages for the PDFs that freecad_tools writes: see scripts/drawing_pages.py -----
import drawing_pages
drawing_pages.build(globals())
doc.recompute()

if App.GuiUp:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.activeDocument().activeView().fitAll()
doc.saveAs(os.path.abspath(os.path.join(OUT, "Quad_OE1EBG.FCStd")))
if App.GuiUp and os.environ.get("QUAD_BUILD_QUIT"):     # set by "just model"
    App.closeDocument(doc.Name)
    App.closeDocument(shared_doc.Name)
    Gui.getMainWindow().close()
