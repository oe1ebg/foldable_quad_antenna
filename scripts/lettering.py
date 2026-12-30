"""Text as flat faces for the engravings on the printed parts. build_quad.py uses it.

The outlines go into the FreeCAD file, so an export does not need the fonts.
"""
import os
import re
import Part
from FreeCAD import Vector as V
from matplotlib import get_data_path          # matplotlib and its fonts come with FreeCAD
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath

BOLD = FontProperties(fname=os.path.join(get_data_path(), "fonts", "ttf", "DejaVuSans-Bold.ttf"))

# OE1EBG as on the Moxon parts, taken from the engraving in Moxon_OE1EBG.FCStd. Capital height 1, baseline at 0.
OE1EBG = """
M0.4700 -0.0149C0.1629 -0.0149 0.0000 0.1666 0.0000 0.5000C0.0000 0.8334 0.1629 1.0149 0.4700 1.0149C0.7757 1.0149 0.9386 0.8334 0.9386 0.5000C0.9386 0.1666 0.7757 -0.0149 0.4700 -0.0149Z
M0.4700 0.8691C0.2600 0.8691 0.1543 0.7475 0.1543 0.5000C0.1543 0.2524 0.2600 0.1308 0.4700 0.1308C0.6786 0.1308 0.7843 0.2524 0.7843 0.5000C0.7843 0.7475 0.6786 0.8691 0.4700 0.8691Z
M1.8543 0.1428L1.8543 0.0000L1.1371 0.0000L1.1371 1.0000L1.8414 1.0000L1.8414 0.8571L1.2985 0.8571L1.2985 0.5940L1.7928 0.5940L1.7928 0.4583L1.2985 0.4583L1.2985 0.1428L1.8543 0.1428Z
M2.0848 0.7000L2.0848 0.8585L2.3605 1.0000L2.4990 1.0000L2.4990 0.0000L2.3419 0.0000L2.3419 0.8314L2.0848 0.7000Z
M3.5983 0.1428L3.5983 0.0000L2.8812 0.0000L2.8812 1.0000L3.5855 1.0000L3.5855 0.8571L3.0426 0.8571L3.0426 0.5940L3.5369 0.5940L3.5369 0.4583L3.0426 0.4583L3.0426 0.1428L3.5983 0.1428Z
M3.7859 0.0000L3.7859 1.0000L4.2517 1.0000C4.4631 1.0000 4.5731 0.9100 4.5731 0.7384C4.5731 0.6340 4.5331 0.5696 4.4416 0.5282L4.4416 0.5239C4.5474 0.4796 4.5931 0.4068 4.5931 0.2870C4.5931 0.0943 4.4774 0.0000 4.2431 0.0000L3.7859 0.0000Z
M4.4374 0.2955C4.4374 0.4054 4.3788 0.4554 4.2360 0.4554L3.9445 0.4554L3.9445 0.1414L4.2360 0.1414C4.3788 0.1414 4.4374 0.1856 4.4374 0.2955Z
M4.4188 0.7269C4.4188 0.8185 4.3645 0.8614 4.2417 0.8614L3.9445 0.8614L3.9445 0.5896L4.2345 0.5896C4.3631 0.5896 4.4188 0.6340 4.4188 0.7269Z
M5.2375 -0.0149C4.9261 -0.0149 4.7589 0.1638 4.7589 0.5003C4.7589 0.8363 4.9261 1.0149 5.2347 1.0149C5.4875 1.0149 5.6389 0.8949 5.6575 0.6776L5.5018 0.6776C5.4847 0.8034 5.3932 0.8691 5.2360 0.8691C5.0204 0.8691 4.9132 0.7448 4.9132 0.5003C4.9132 0.2555 5.0204 0.1308 5.2347 0.1308C5.4089 0.1308 5.5118 0.2140 5.5118 0.3544C5.5118 0.3717 5.5146 0.3889 5.5160 0.4075L5.2232 0.4075L5.2232 0.5446L5.6689 0.5446L5.6689 0.3946C5.6689 0.1294 5.5160 -0.0149 5.2375 -0.0149Z
"""


def wires(segments):
    """Closed wires from (command, points) segments: M, L, Q, C and Z as in SVG."""
    out, edges, start, here = [], [], None, None
    for cmd, pts in segments:
        if cmd == "M":
            start = here = pts[0]
            continue
        if cmd == "Z":
            pts = [start]
        if len(pts) > 1:
            curve = Part.BezierCurve()
            curve.setPoles([here] + pts)
            edges.append(curve.toShape())
        elif (pts[0] - here).Length > 1e-4:
            edges.append(Part.makeLine(here, pts[0]))
        here = pts[-1]
        if cmd == "Z":
            out.append(Part.Wire(edges))
            edges = []
    return out


def font_segments(text):
    for pts, code in TextPath((0, 0), text, size=100, prop=BOLD).iter_segments(simplify=False):
        cmd = {TextPath.MOVETO: "M", TextPath.LINETO: "L", TextPath.CURVE3: "Q", TextPath.CURVE4: "C", TextPath.CLOSEPOLY: "Z"}[code]
        yield cmd, [V(x, y, 0) for x, y in zip(pts[::2], pts[1::2])]


def svg_segments(path):
    for cmd, numbers in re.findall(r"([MLCZ])([^MLCZ]*)", path):
        n = [100 * float(v) for v in numbers.split()]
        yield cmd, [V(x, y, 0) for x, y in zip(n[::2], n[1::2])]


def faces(text, height):
    """The text in the XY plane, centred on the origin. height is the height of the capitals in mm."""
    brand = text == "OE1EBG"
    segments = list(svg_segments(OE1EBG) if brand else font_segments(text))
    capital = 100 if brand else Part.makeCompound(wires(font_segments("E"))).BoundBox.YLength
    k = height / capital
    b = Part.makeCompound(wires(segments)).BoundBox
    # scale and move the points, not the shape: a shape keeps a move in its Placement, which a document object replaces
    move = V(-(b.XMin + b.XMax) / 2, -capital / 2, 0)
    return Part.makeFace(wires([(cmd, [(p + move) * k for p in pts]) for cmd, pts in segments]), "Part::FaceMakerBullseye")
