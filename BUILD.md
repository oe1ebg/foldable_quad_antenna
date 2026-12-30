# Build guide

This is a draft. Nothing has been printed or measured yet. Work in the order of the sections, so that a wrong assumption costs one part and not a whole antenna.

![Clip cross, driven cross with connector chamber and lid, feed box and lid](img/mount_preview.png)

| Printed part | BNC version | SO-239/N version | Purpose |
| --- | --- | --- | --- |
| `ClipCross` | 4 | 3 | Holds the two diagonals of one element on the boom |
| `DrivenCross` | - | 1 | `ClipCross` with a chamber for the SO-239 or N socket |
| `ConnectorLid` | - | 1 | Lid of that chamber |
| `FeedBox`, `FeedLid` | 1 each | 1 each | Loop corner with the feed point |
| `BoomJoiner` | 1 | 1 | Joins the two boom pieces and carries the mast adapter. Its own holes of 5, 6 and 7 mm take thin mast tips. |
| `MastAdapter` | 1 | 1 | Fits masts through holes of 8, 10, 15 and 20 mm. It is the same part as in the Moxon kit. |
| `MastAdapterSmall` | optional | optional | Accessory in place of the `MastAdapter`, with the same holes as the joiner, but beside the boom. It has its own print file. |

The PDF of each antenna version in the [releases](https://github.com/oe1ebg/foldable_quad_antenna/releases) has five drawing sheets for the bench: overview, boom, elements, feed point and coax. This guide shows the 2 m sheets. The 70 cm sheets are the same with the 70 cm dimensions.

![Sheet 1: overview of the 2 m antenna with loop positions and part list](img/sheet_Overview_2m.png)

All parts hold by friction. The antenna needs no screws, except the nut of the coax socket.

![Mast adapter, small mast adapter and boom joiner with its mast holes, same scale](img/mast_adapters.png)

## 1. Print the tools and check the fit

Print `Quad_OE1EBG_tools.3mf` first.

- **Rings:** push the three rings on your boom tube. The 18 mm ring has 0.1 mm grip, the 20 mm ring 0.3 mm and the 22 mm ring 0.5 mm. Choose the ring that needs a firm push and then does not move when you shake the boom. If it is the 20 mm ring, print the antenna plate as it is. If not, change `BoomGrip` in `scripts/build_quad.py` to its value. The ribs in a cross are longer than in a ring (23 mm against 8 to 11 mm at full height), so a cross holds harder than its ring.
- **Tube width:** if your tube is not 15.5 mm wide, set `ClipBoomWidth` first and print the rings again.
- **Tube wall:** measure it. The joiner assumes 1.5 mm (`BoomWall`).
- **Socket holes:** the BNC D-hole (9.2 mm, flat 4.0 mm from the centre) is the one of the Moxon kit. The 16.2 mm hole for SO-239 and N comes from the 5/8 inch-24 thread, not from a datasheet. Compare both with your socket (`BncHole`, `BncFlat`, `BigHole`).

After a change run `just model` and export again.

## 2. Print the antenna plate

Print settings are in [`INSTRUCTIONS.md`](INSTRUCTIONS.md). Then check:

- Does the 7 mm tube go into the `FeedBox` up to the stop? The socket narrows from 7.3 to 7.0 mm. Ream it if the tube stops early.
- Does the clip hold the tube, and can you open it without tools? If not, change `ClipLip` or `ClipWall`.

## 3. Test one loop before you cut all tubes

The tube lengths fix the loop sizes, so tubes that are too short cannot be corrected. The loop length depends on how the stranded wire behaves, and two wire models differ by 1 %. The lengths in this guide use the model with the real strand bundle (1.3 mm conductor, 2.5 mm outer diameter), which gives the longer loops.

1. Cut and drill only the two driven spreaders (section 4) and cut the driven wire.
2. Clip them into one cross, put on the loop and connect it in the `FeedBox` (sections 6 and 7). Keep it away from metal and from the other loops.
3. Measure its resonance (reactance zero) with a NanoVNA, calibrated at the end of the coax.

| Result, 2 m loop of 2037 mm | Result, 70 cm loop of 669 mm | Meaning |
| --- | --- | --- |
| near 151.4 MHz | near 460 MHz | The lengths in this guide are right. |
| near 149.5 MHz | near 452 MHz | Make all loops shorter, see below. |

The values are from the model, with the two 14.5 mm wire ends to the BNC socket. The model leaves out the plastic parts and the thin coax of the SO-239/N version, so do this test with the BNC socket if you can.

Lengths for the second case:

| | 2 m | 70 cm |
| --- | --- | --- |
| Loops (reflector, driven, directors) | 2114 / 2017 / 1989 mm | 711 / 662 / 650 mm |
| Spreaders (reflector, driven, directors) | 763 / 729 / 719 mm | 267 / 250 / 246 mm |
| Driven feed spreader | 713 mm | 234 mm |

The wrong choice gives an SWR of about 5 at 146 MHz, or about 4 at 440 MHz.

## 4. Cut and drill

The cut lengths are in the [README](README.md#tubing-and-wire) and in the BOM. From 1 m bars, each bar gives one 2 m spreader. For 70 cm, one bar gives the four director spreaders. Its cuts leave only 8 mm for the saw.

Wire lengths:

| | 2 m | 70 cm |
| --- | --- | --- |
| Reflector (loop + 30 mm for the splice) | 2165 mm | 748 mm |
| Driven (loop + 80 mm for knots and ends) | 2117 mm | 749 mm |
| Directors, 2 pieces (loop + 30 mm) | 2039 mm | 687 mm |

Each spreader gets a 3.2 mm wire hole 8 mm from each end. The driven feed spreader gets one hole only, because its other end goes into the `FeedBox`.

![Drill jig from the tube side, from the end wall side, and cut open with a tube](img/jig_preview.png)

1. Wrap tape around the drill 20 mm from its tip. When the tape reaches the top face of the jig, the tip is 1 mm above the floor. The printed floor does not stop a drill that you push hard.
2. Push one jig on each end of the tube in the direction of the arrow, until the tube touches the end wall. The line around the jig marks this point, 30 mm from the entry. Look into the window at the line: there must be no gap between the tube and the end wall.
3. Lay both jigs flat on the table, so that both holes get the same direction.
4. Drill through the guide with a 3 or 3.2 mm drill at low speed. The cross lines on top point at the guide.
5. Shake the chips out of the openings before you put in the next tube.

## 5. Boom

1. Mark on the boom pieces where the reflector-side end of each cross goes. In the drawings this is the left end. Measure each piece from its own left end:

| Cross | 2 m | 70 cm |
| --- | --- | --- |
| Reflector, at the outer end of the rear piece | flush | flush |
| Driven, from the outer end of the rear piece | 325 mm | 127 mm |
| Director 1, from the inner end of the front piece | 69 mm | 4 mm |
| Director 2, from the inner end of the front piece | 451 mm | 161 mm |

2. Push each cross on once, straight, and leave it there. The first 2 mm of the sleeve have no friction ribs: put the cross on the boom, line it up, then push it over the rounded rib ends until its reflector-side end is at the mark. The V-slot for the coax is at that end. The clip slots point to the front on all crosses.
3. SO-239/N version: put the `DrivenCross` at the driven position, with the socket towards the reflector.
4. Push the `BoomJoiner` into the rear piece, put the `MastAdapter` on its middle square, and push the front piece on.

If a cross gets loose later, two turns of PVC tape on the boom under it make it tight again.

![Sheet 2: boom pieces, loop marks, cross and joint](img/sheet_Boom_2m.png)

![Clip cross cut open: the friction ribs start inside the sleeve and have rounded ends](img/rib_preview.png)

![Boom joint with mast adapter, driven cross and coax](img/assembly_detail.png)

## 6. Loops

Thread each wire through the holes of its two spreaders, solder the splice of the parasitic loops, and turn the tubes so that the holes lie in the loop plane.

![Sheet 3: spreaders, wire loop and the order of the clips](img/sheet_Elements_2m.png)

## 7. Feed point

![Feed box at the loop corner, lid removed](img/assembly_feed.png)

The driven feed spreader ends in the `FeedBox`. The centre of the box is the loop corner.

![Sheet 4 for BNC: feed box and cut through the middle](img/sheet_Feed_BNC.png)

1. Push the box on the tube, with the socket and the lid on the reflector side. Fix it with a drop of superglue, because it can turn on the round tube.
2. Lead both wire ends through the 3.2 mm holes into the well. Tie a knot or put a small cable tie on each end, so that the loop does not pull on the solder joints.
3. Lead the ends about 15 mm up into the chamber.

**BNC:** put the socket into the D-hole and tighten the nut. Solder one wire end to the centre pin and the other to the ground tag. Press the lid in. Tape the coax to the reflector side of the feed spreader.

**SO-239 or N:** these sockets are too heavy for the end of a 7 mm tube, so they sit in the `DrivenCross` on the boom.

- Use a single-hole socket with a nut and 5/8 inch-24 thread. Flange sockets with four screws do not fit.
- Connect the `FeedBox` and the socket with thin coax (RG-316 or RG-174), 450 mm for 2 m and 230 mm for 70 cm. Cut it long, lay it, then trim it. It enters the `FeedBox` through the BNC hole.
- Hold the thin coax with a cable tie inside each box, and tape it to the spreader.
- It stays soldered at both ends. For transport take the driven diagonals out of their clips and lay the loop beside the boom.
- On 70 cm prefer N, because SO-239 is a poor match at 430 MHz.

![Sheet 4 for SO-239 and N: feed box and driven cross with the socket](img/sheet_Feed_SO239.png)

## 8. Set up

![The coax goes over the boom, through the clip of the driven cross and along the boom to the mast](img/coax_clip.png)

1. Push the boom pieces together with the mast adapter between them. For the other polarization, pull the front piece off, turn the adapter 90 degrees and push the piece back.
2. Put each loop over the boom end. Press the lower diagonal into its clip, then the upper one. On the driven element the feed spreader is the lower one. A ring of tape on each side of the clip stops the tube from sliding.
3. Lay the coax for vertical polarization. The V-slot of the driven cross holds coax from 5 to 7 mm.
   - BNC version: lead the coax along the feed spreader, then over the boom behind the driven cross (about 5 cm high, bend radius 25 mm or more).
   - SO-239/N version: lead the coax from the plug back in a turn beside the plug (bend radius 25 mm or more).
   - Press it into the V-slot of the driven cross, from the reflector side to the front.
   - Lead it beside the boom to the mast. Up to here, do not add more than about 10 cm of extra coax: a longer loop costs gain.
   - Tape it to the mast just below the adapter and lead it straight down.
   - Do not put a single choke on the coax at the boom or at the top of the mast. In the model it can cost more than 3 dB with vertical polarization.

   ![Sheet 5 for BNC: way of the coax](img/sheet_Coax_2m_BNC.png)

   ![Sheet 5 for SO-239 and N: way of the coax](img/sheet_Coax_2m_SO239.png)

4. For horizontal polarization, turn the antenna so that the feed corner is at the bottom.
   - 2 m: use the same route over the boom, or lead the coax from the feed corner straight to the mast.
   - 70 cm with BNC: lead the coax from the feed corner straight to the mast. The route up to the boom can cost gain.
   - 70 cm with SO-239 or N: use the route over the boom.
5. On the Spiderbeam 10 m mini pole use the 20 mm hole, or the 15 mm hole in calm weather. Do not use the 8 and 10 mm holes for the 2 m quad. Guy the pole just below the antenna in wind.
6. Thin mast tips of 5, 6 and 7 mm are for the 70 cm antenna, and only in light wind. In the model such a tip tilts 19° in 20 km/h wind. Do not put the 2 m quad on such a tip: for the 2 m quad this guide uses 15 mm or thicker.
   - Put the tip through a hole in the middle of the `BoomJoiner`. No adapter is needed. For the other polarization, pull both boom pieces off, turn the joiner 90 degrees and push them on again.
   - Or use the `MastAdapterSmall` on the joiner. It turns like the `MastAdapter`, but the mast stands 14 mm beside the boom.
   - The holes have the nominal size without play, like those of the `MastAdapter`. Printed holes often come out narrower, so open them with a drill of 5, 6 or 7 mm if the mast does not go in.
7. Put tape around the mast below the joiner or adapter, so that the wind does not turn the antenna. Put tape around both ends of the boom joint too: strong wind along the boom can pull a boom piece off.

To tune a loop later, move a wire hole or shorten a spreader. The driven loop can also be trimmed at the feed box.
