# AGENTS.md

This file provides guidance to AI coding agents when working with this repository.

## What this repo is

The OE1EBG quad antenna kit (4 elements, 2 m or 70 cm, for SOTA): a FreeCAD model of the 3D-printed parts, the script that builds it, a NEC2 model, and the written guides. Licence CC BY-SA 4.0. The setup follows [oe1ebg/SOTA_Moxon](https://github.com/oe1ebg/SOTA_Moxon).

The design is a draft: nothing has been printed or measured. Do not present model values or estimates as measured, and keep the provisional notes in the guides until the owner reports a measurement.

## Commands

- `just init`, then `just export-list`, `just export <name>`, `just export-all`: exports through `freecad-tools`. They need FreeCAD 1.1. Output goes to `prints/` (3MF, STL) and `docs/` (PDF, BOM CSV), both git-ignored.
- `just model`: rebuilds `Quad_OE1EBG.FCStd`. It needs the FreeCAD GUI binary; set `FREECAD_GUI_BINARY` if it is not at the macOS default. On a machine without a display use `xvfb-run`.
- `just images`: renders pictures in `img/` from the FreeCAD file with `scripts/render_images.py`. Run it after `just model` when a part or a drawing sheet changed (`IMAGES=sheets just images` for the sheets only).
- `just model-yagi`, `just images-yagi`: the same for the 2 m Yagi (`Yagi_OE1EBG.FCStd`).
- `just simulate`: runs the NEC2 model for both bands, then the coax routes (`simulation/coax_nec.py`).
- `just fem`: beam model of the whole antenna in wind and on the mast, then solid FEM of the `BoomJoiner` (about two minutes, needs no FreeCAD). It writes `img/fem_antenna.png` and `img/fem_joiner.png`. The tables under "Strength and wind" in `DESIGN.md` are copied from its output by hand.

There is no test suite. After a change to the model or the config, export all items and check that every part is on the 180 x 180 mm bed, at Z = 0 and clear of its neighbours. `--dry-run` (and so CI) finds wrong body labels and missing BOM sheets, but not parts that overlap or leave the bed.

## The model

- `scripts/build_quad.py` is the source of `Quad_OE1EBG.FCStd`. Change the script, run `just model`, and commit both files. Changes made by hand in FreeCAD are lost on the next build.
- `MastAdapter` is a shared part from [Mast_accessories](https://github.com/oe1ebg/Mast_accessories), which the Moxon kit uses too. The model holds it as a SubShapeBinder with a stored copy of the shape, so exports and releases work without that repository. `just model` needs it: clone it into the same folder as this one, under the name `Mast_accessories`. Change the part there, then run `just model` and commit the model. `just check-shared` finds an old copy.
- Dimensions are in the VarSet `Parameters`. Loop lengths, boom pieces and coax lengths of both bands are in `ANTENNAS`.
- The BOM sheets (`BOM_<band>_<socket>`) are computed from those values. The tables in `README.md`, `BUILD.md` and `DESIGN.md` and the dimensions in `simulation/assembly_nec.py` and `simulation/wind_fem.py` are written by hand: update them in the same change.
- `Antenna2m` is a reference assembly, not for printing.
- `scripts/drawing_pages.py` makes the drawing sheets (TechDraw pages) for both bands and sockets from the same `antenna()` function. Each sheet is one SVG symbol, so it cannot be edited in TechDraw. Text is drawn as outlines, because the release image has other, wider fonts than a desktop; the build stops if a line of text runs off the page. Do not go back to `DrawViewPart`: TechDraw works on such views in the background, and freecad_tools waits only 3 s, so views in the PDF were empty.
- `scripts/lettering.py` makes the engraved text: OE1EBG as an outline taken from the Moxon model, other text in DejaVu Sans Bold. The `text_stamp` macro of freecad_tools does not fit here, because it needs a PartDesign body and a face picked by hand.
- If the coax route changes, change `ANTENNAS` and the points in `antenna()`, then the texts in `coax()` in `drawing_pages.py`.

### The Yagi

- `scripts/build_yagi.py` is the source of `Yagi_OE1EBG.FCStd`, with `scripts/primitives.py` for the solids and `scripts/yagi_drawing.py` for its two sheets. The quad build does not use these files. The Yagi sheets use `Page` and `View` of `drawing_pages.py`, and both picture scripts use `rendering.py`.
- The build stops if two parts of the reference assembly run into each other, or if the element tubes do not fit into the boom.
- The places of the printed parts in the document are their places on the print plate. `FeedHolder` and `FeedCover` are upside down there.
- The `Coupling...` parameters are estimates from a shop picture until the owner measures the part.
- The `MastAdapter` on the Yagi plate comes from `Quad_OE1EBG.FCStd` (`documents:` in the config).
- Element lengths and positions are in `build_yagi.py` (`PLANES`, `LENGTHS`, `DRIVEN`). The tables in `YAGI.md` are written by hand: update them in the same change.

## CAD export config

`.freecad_tools/config.yml` has one export (print plate) per band and socket, one for the tools and one for the small mast adapter. The Yagi has two: the parts on the boom, and the feed point.

- `position` is added to the part's place in the FreeCAD document. If you move a part in the script, the plates move too.
- freecad_tools writes a BOM only for exports with a `techdraw:` section, and the PDF only if the model has a TechDraw page. `techdraw.pages` lists the five sheets of the version.
- `bom:` must be a single mapping. freecad_tools does not apply `--output-root` to a list of BOMs, so the release would miss them.
- The BOM sheet columns are fixed: label, integer quantity, then the config `fields` in order.
- The 3MF files hold geometry only. Do not set `template`: freecad_tools copies its slicer settings (printer, filament, infill) into the plates, against `INSTRUCTIONS.md`.

## Release bundle and the website contract

- `project.yml` is the project descriptor for `oe1ebg/oe1ebg_at`: title, licence, page sources, and display names per export and body label. A new export or body label needs a name there.
- What a release contains is set by `bundle_paths` and `generated_paths` in `.github/workflows/tag.yml` and `nightly.yml`. Every path in `bundle_paths` must exist, or the release fails.
- Releasing: bump `version` in `pyproject.toml` and `uv.lock`, merge to `main`, push an annotated `vX.Y.Z` tag at a `main` commit with green CI. Only tag when asked.

## CI

- `commit.yml` runs the export dry run when the CAD inputs changed, and always on `main`. It also compares the stored copy of the shared part with `Mast_accessories` and warns if the copy is old. `tag.yml` and `nightly.yml` publish releases. `diff.yml` comments the changes of the FreeCAD file on each pull request; read that comment to check that only the intended objects changed. All of them call the reusable workflows of `ebirn/freecad_tools` at a fixed release.
- `.github/dependabot.yml` opens one pull request per freecad_tools release. It changes the `uses:` refs of the workflows, `pyproject.toml` with `uv.lock`, and `rev` in `.pre-commit-config.yaml`; these must move together. Do not set `container_image`: the ref selects the matching image. Read the freecad_tools changelog before a merge, because CI only does the dry run.
- `asset_paths` in `nightly.yml` and `tag.yml` attaches the print plates and the BOMs (CSV and PDF) to the release one by one. A nightly run deletes every other file on the `nightly` release.
- Other actions are pinned to full commit SHAs with `# vX.Y.Z` comments.
