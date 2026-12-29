# Design

This is a draft. All electrical values are from a NEC2 model in free space, not from measurements.

## Electrical

Diamond loops, fed at a side corner, direct 50 ohm feed, one antenna per band.

| Element | 2 m position | 2 m loop | 70 cm position | 70 cm loop |
| --- | --- | --- | --- | --- |
| Reflector | 0 mm | 2135 mm | 0 mm | 718 mm |
| Driven | 324 mm | 2037 mm | 126 mm | 669 mm |
| Director 1 | 588 mm | 2009 mm | 203 mm | 657 mm |
| Director 2 | 970 mm | 2009 mm | 360 mm | 657 mm |

- **Model:** `simulation/assembly_nec.py` uses the wire geometry of the CAD assembly, with one diagonal 7.5 mm in front of the other and two 14.5 mm wire ends to the BNC socket. Run it with `just simulate`.
- **Wire:** Helukabel 29121, H05V-K 1 mm², PVC insulation. The model uses a 1.3 mm conductor (the strand bundle), 2.5 mm outer diameter and a relative permittivity of 3.5. An earlier model with the solid equivalent (1.13 mm) gives loops that are 1 % shorter. A resonance test of one loop decides between them, see [`BUILD.md`](BUILD.md).
- **70 cm driven loop:** it is 10 mm shorter than the ideal model asks for, because the two wire ends in the feed box add inductance.
- **Tolerance on 2 m:** random errors of 5 mm in loop length and position keep the SWR at 1.5 or lower. Dimensions for bare wire do not work on insulated wire.
- **Not modelled:** the PVC tubes and printed parts near the wire, and the socket, plug and thin coax of the SO-239/N version.
- **Choke:** the model shows no gain from a choke at the feed box, see [Coax route](#coax-route). The design has none.

### Coax route

The coax goes from the feed corner to the boom, through the clip of the driven cross, along the boom to the mast and straight down. `simulation/coax_nec.py` models the outside of the shield as a wire along the coax of the CAD model, for 0.5 to 6 m of coax on the mast. The effect depends on that length, so the table gives the range.

| Vertical polarization | 2 m gain | 2 m front-to-back | 70 cm gain | 70 cm front-to-back |
| --- | --- | --- | --- | --- |
| No coax | 10.2 dBi | 19 dB | 9.8 to 9.9 dBi | 14 dB |
| This route, BNC | 9.3 to 10.2 dBi | 18 dB or more | 9.0 to 10.0 dBi | 13 dB or more |
| This route, SO-239/N | 9.1 to 10.2 dBi | 17 dB or more | 8.5 to 10.0 dBi | 14 dB or more |
| Back along the boom and down behind the reflector | 9.7 to 10.4 dBi | 13 dB or more | 9.4 to 10.2 dBi | 13 dB or more |

- **Why this route:** it is the easiest to build, no coax hangs free, and it keeps the front-to-back ratio on 2 m. The route behind the reflector has a little more gain.
- **SWR:** 1.3 or less with BNC. With SO-239/N it is 1.3 or less on 2 m and up to 1.5 on 70 cm.
- **Extra coax:** a long loop between the feed and the mast costs gain. In a separate study, 20 cm of extra coax gave 9.0 dBi at worst on 2 m, and 30 cm gave 8.4 dBi.
- **Choke:** a perfect choke at the feed does not help: 9.1 dBi at worst on 2 m, 8.4 dBi on 70 cm. In that study a single choke of 1000 ohm at the driven cross gave 7.6 dBi at worst on 2 m, and one at the top of the mast 6.9 dBi.
- **Mast position:** that study found no gain from moving the mast closer to the driven loop, and a clear loss from moving it forward.
- **Horizontal polarization, feed corner at the bottom:** on 2 m this route loses nothing. On 70 cm it gives 9.4 dBi at worst with BNC and 9.6 dBi with SO-239/N. The study found up to 1.8 dB of loss for a slightly different way up to the boom, so the build guide leads the BNC coax straight from the corner to the mast.
- **Older figures:** an earlier version of this page gave a loss of 1.3 to 4.4 dB for coax at the mast. That was a model of a loose vertical wire, without the coax on the boom and the feed spreader.
- The model has no ground, no mast and an open coax end. A real coax ends at the radio, so treat the numbers as a guide.

2 m and 70 cm loops on the same spreaders do not work: the model gave about 2 dBi on 70 cm.

## Mechanical

- **Cross:** a closed 34 mm sleeve with four crush ribs that are 0.3 mm tighter than the boom. The ribs start 2 mm inside both sleeve ends and rise over about 4 mm, so that the boom aligns before it meets them. This leaves 23 mm of full rib. If the test rings hold but a cross slips, raise `BoomGrip`. It has no screw and no part that stays bent, because PETG creeps under constant load. The clips sit in the middle of the sleeve, so the loop does not tilt it.
- **Boom:** the 15.5 mm tube does not pass the 15.2 mm socket of the mast adapter. The printed `BoomJoiner` therefore carries the adapter on a 15 mm square between the two boom pieces.
- **Mast adapter:** same socket and holes as the one of the [Moxon kit](https://github.com/oe1ebg/SOTA_Moxon), so either one fits.
- **Small mast adapter:** an accessory with the same socket, holes of 5, 6 and 7 mm and 3 mm walls. The holes lie in a row parallel to the boom, so each mast stands 14 mm from the boom axis. It weighs about 14 g if printed solid, against 76 g. No load on a thin mast tip is calculated or tested.
- **70 cm with SO-239 or N:** the plug fits between the crosses. In the CAD model, a plug of 22 mm diameter and its coax stay 21 mm away from the reflector cross.
- **Plug-in cross:** the FreeCAD file also has the `PlugCross`, an alternative with four half spreaders per element for a 23.5 mm boom. All its parts stay under 60 cm. It has no mast mount and is in no print plate.

Estimates for the 2 m boom, held in the middle: the ends droop 5 mm, and 50 km/h wind bends them 17 mm sideways at a stress of 6 MPa. PVC yields at about 50 MPa. The tip of a horizontal spreader sags about 8 mm.

| Part, 2 m BNC version | Weight |
| --- | --- |
| Boom | 115 g |
| Spreaders | 154 g |
| Wire | 118 g |
| Four crosses | 57 g |
| Boom joiner | 22 g |
| Feed box with lid and BNC (estimate) | 35 g |
| Mast adapter | 60 to 76 g |
| Small mast adapter, instead | 14 g or less |

## Open points

- Nothing is printed. The fits, the clip force and the stiffness are untested.
- The tube wall and the holes for the BNC, SO-239 and N sockets are not measured.
- The 2 m spreaders are up to 771 mm long, longer than the 60 cm goal for packed parts.
- The 70 cm boom is two pieces. One piece was the goal, but it does not pass the mast adapter.
- The coax loop at the driven cross is held only by the clip and the tape. Its shape will differ from the drawing.
- The maker of the Spiderbeam 10 m mini pole allows 800 g only 2 to 3 segments below the tip.
