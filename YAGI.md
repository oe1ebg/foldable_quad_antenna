# 2 m Yagi with aluminium elements

A 4-element Yagi for 144-146 MHz on the boom positions of the 2 m quad. The elements are bare aluminium tubes of 6 x 1 mm. They clip onto the boom without tools and travel inside it, closed by two end covers. The transport length is about 1010 mm.

![The complete 2 m Yagi](img/yagi_assembly.png)

**Status: draft.** Nothing has been printed or measured yet. All antenna values are from a NEC2 model. The sizes of the brass couplings are estimated from a picture.

| | Model or estimate |
| --- | --- |
| Gain | about 9.6 dBi (the quad: 10.1 to 10.2 dBi, or about 9.6 dBi with the loss in its wire insulation) |
| Front-to-back | 10 to 12 dB |
| SWR, direct 50 ohm feed | 1.5 or lower after trimming |
| Weight | about 430 g plus about 95 g for the mast adapter |

## Parts

![Printed parts in print orientation](img/yagi_parts.png)

| Printed part | Pieces | Purpose |
| --- | --- | --- |
| `ElementClip` | 3 | Holds the reflector and the directors |
| `MastSleeve` | 1 | Carries the `MastAdapter` beside the boom |
| `MastAdapter` | 1 | The shared part of the quad and the Moxon kit |
| `BoomCap` | 2 | Closes the boom for transport |
| `FeedHolder` | 1 | Brass couplings, element guides and BNC socket |
| `FeedCover` | 1 | Rain cover of the feed point |

There are two print files. `Yagi_OE1EBG_2m_boom.3mf` has the parts on the boom, and its PDF has the drawings and the bill of materials. `Yagi_OE1EBG_2m_feed.3mf` has the feed point. Print settings are in [`INSTRUCTIONS_YAGI.md`](INSTRUCTIONS_YAGI.md).

## 1. Check the tubes

1. Push all four 6 mm tubes into the 15.5 mm boom tube. On paper they need 12.0 of 12.5 mm. If they do not fit, stop here: the alternative is a 23.5 mm boom with 8 mm tubes, and the element lengths change.
2. Print one `ElementClip` and push it on the boom. Check that it holds, that the tubes still slide inside, and that the element snaps in by hand.

| If | Change in `scripts/build_yagi.py` |
| --- | --- |
| the boom tube is not 15.5 mm wide, or its wall is not 1.5 mm | `BoomWidth`, `BoomWall` |
| the sleeve is too loose or too tight | `BoomGrip` |
| the element falls out or does not go in | `ClipLip` |

After a change run `just model-yagi` and export again.

## 2. Measure the brass couplings

Do this before you print the feed point.

| Measure | Parameter | Assumed |
| --- | --- | --- |
| Width across the flats of the hexagon | `CouplingHex` | 12 mm |
| Length of the hexagonal end | `CouplingHexLength` | 6 mm |
| Diameter of the round body | `CouplingBody` | 11.7 mm |
| Whole length | `CouplingLength` | 18.3 mm |
| Depth of the 6 mm hole | `CouplingBore` | 12.3 mm |
| Open end to the middle of the side screw | `CouplingScrew` | 4.9 mm |
| Angle between the side screw and the nearest flat | `CouplingTurn` | 18 degrees |

Check the thread too: the design needs M4 on the side and in the hexagonal end.

## 3. Cut the elements

| Element | Length | Distance from the reflector |
| --- | --- | --- |
| Reflector | 1000 mm, uncut | 0 |
| Driven element | 2 x 480 mm, trimmed later | 324 mm |
| Director 1 | 947 mm | 588 mm |
| Director 2 | 929 mm | 970 mm |

Mark the middle of the reflector and the directors. Anodised tube does not conduct on its surface: sand the inner 15 mm of both driven halves down to bare metal.

## 4. Build the feed point

![Feed point with the cover lifted](img/yagi_feed_open.png)

1. Solder a short wire to each contact of the BNC socket and crimp a ring terminal for M4 on the other end. Mount the socket in the rear wall.
2. Screw the ring terminals to the hexagonal ends of the couplings (M4 x 6 mm), with the tab upwards.
3. Lay both couplings into the pockets. The hexagon sets the angle, and the side thread points straight up. Put a cable tie around each, in the notch between the small ribs, with its head below the edge of the cover.
4. Put the cover on and turn in the two thumbscrews (M4 x 10 mm), each with an O-ring of 4 x 2 mm. They must press on the element tube, not on the cover.

The cover keeps rain and splashes off. It is not watertight. Small holes at the floor let water out with the elements horizontal or vertical.

## 5. Put the parts on the boom

![Sheet 1: positions and cut lengths](img/sheet_Yagi_2m_Overview.png)

Slide the parts on in this order, from the rear end: `ElementClip` of director 2, `ElementClip` of director 1, `MastSleeve`, `FeedHolder`, `ElementClip` of the reflector. The BNC socket points to the reflector. The flat end of each clip points to the nearer end of the boom, which leaves 10 mm for a `BoomCap` at both ends.

Slide the `MastAdapter` onto the square of the `MastSleeve` and put a cable tie through the hole in its end. Turn the adapter by 90 degrees for the other polarization.

## 6. Set up and trim

Clip in the reflector and the directors at their middle marks. Loosen the thumbscrews, push in the driven halves up to the stop and tighten.

Measure the SWR with the antenna clear of the ground and of metal. Trim both driven halves in the same way, in steps of 2 mm. The model expects about 472 mm for each half.

With vertical elements, lead the coax back along the boom and down behind the reflector. In the model, coax straight down between the elements costs up to 3 dB. A metal mast between vertical elements is not modelled.

For transport put all four lengths into the boom (the two driven halves lie one behind the other), add a piece of foam at the ends, and close it with the caps.
