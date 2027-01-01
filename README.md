# Quad antenna kit for 2 m and 70 cm

by OE1EBG

A lightweight 4-element quad (reflector, driven element, two directors) for SOTA activations. It comes apart for the backpack: the wire loops stay on their spreaders, the spreaders clip out of 3D-printed crosses, and the 2 m boom is in two halves.

![The complete 2 m antenna](img/assembly_preview.png)

**Status: draft.** Nothing has been printed or measured yet. All antenna values are from a NEC2 model. The tube and wire lengths are provisional until the [single-loop test](BUILD.md#3-test-one-loop-before-you-cut-all-tubes).

| | 2 m, 144-146 MHz | 70 cm, 430-440 MHz |
| --- | --- | --- |
| Gain (model) | 10.1 to 10.2 dBi | 9.8 to 9.9 dBi |
| Front-to-back (model) | 19 dB or more | 14 dB or more |
| SWR (model) | 1.3 or lower | 1.3 or lower |
| Boom | 2 x 489 mm | 169 mm + 199 mm |
| Longest part | 771 mm | 270 mm |
| Weight (estimate) | about 515 g plus mast adapter | not estimated |

## Print files

Each antenna file is one plate for a 180 x 180 mm bed with all printed parts of one antenna, including the mast adapter. Get them from the [releases](https://github.com/oe1ebg/foldable_quad_antenna/releases), or make them with `just export-all`.

| File | Antenna | Coax socket |
| --- | --- | --- |
| `Quad_OE1EBG_2m_BNC.3mf` | 2 m | BNC at the loop corner |
| `Quad_OE1EBG_2m_SO239.3mf` | 2 m | SO-239 or N on the boom |
| `Quad_OE1EBG_70cm_BNC.3mf` | 70 cm | BNC at the loop corner |
| `Quad_OE1EBG_70cm_SO239.3mf` | 70 cm | SO-239 or N on the boom. Use N: SO-239 is a poor match at 430 MHz. |
| `Quad_OE1EBG_mast_adapter_small.3mf` | accessory, for 70 cm | Light mast adapter with holes of 5, 6 and 7 mm |
| `Quad_OE1EBG_tools.3mf` | both | Fit test rings and drill jigs. Print this first. |

Both bands use the same printed parts, so the 2 m and 70 cm files with the same socket differ only in name. The bill of materials differs. Print settings are in [`INSTRUCTIONS.md`](INSTRUCTIONS.md).

## Yagi variant

[`YAGI.md`](YAGI.md) describes a 2 m Yagi with aluminium elements that travel inside the boom. It uses the same mast adapter and has its own model, `Yagi_OE1EBG.FCStd`, and two print files: `Yagi_OE1EBG_2m_boom.3mf` and `Yagi_OE1EBG_2m_feed.3mf`. It is a draft too.

## Tubing and wire

PVC tubes, cut lengths in mm:

| Part | Tube | 2 m | 70 cm |
| --- | --- | --- | --- |
| Boom | square 15.5 x 15.5 x 1.5 mm | 2 x 489 | 169 + 199 |
| Reflector spreaders | round 7 x 1 mm | 2 x 771 | 2 x 270 |
| Driven spreader | round 7 x 1 mm | 736 | 253 |
| Driven feed spreader | round 7 x 1 mm | 720 | 237 |
| Director spreaders | round 7 x 1 mm | 4 x 726 | 4 x 248 |

To buy:

| | 2 m | 70 cm |
| --- | --- | --- |
| Square tube, 1 m bars | 1 | 1 |
| Round tube, 1 m bars | 8 | 3 |
| Round tube, 2 m bars instead | 4 | 2 |
| Wire, Helukabel 29121 (H05V-K 1 mm²) | 9 m | 3 m |

The 1.5 mm wall of the square tube is an assumption. Measure your tube before you print.

The complete bill of materials for each version is a sheet in the FreeCAD file (`BOM_2m_BNC` and so on). The export writes it to `docs/` as CSV and PDF.

## Build guide

[`BUILD.md`](BUILD.md) covers printing, the loop test, drilling, feed point and assembly. [`DESIGN.md`](DESIGN.md) explains the design, the model results and the open points.

## Project descriptor

[`project.yml`](project.yml) describes the project for its pages on [oe1ebg.at](https://oe1ebg.at/), in the same format as the [Moxon kit](https://github.com/oe1ebg/SOTA_Moxon).

## Licence

[CC BY-SA 4.0](LICENSE.txt)
