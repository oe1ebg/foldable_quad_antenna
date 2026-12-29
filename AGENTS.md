# AGENTS.md

This file provides guidance to AI coding agents when working with this repository.

## What this repo is

The OE1EBG quad antenna kit (4 elements, 2 m or 70 cm, for SOTA): a FreeCAD model of the 3D-printed parts, the script that builds it, a NEC2 model, and the written guides. Licence CC BY-SA 4.0. The setup follows [oe1ebg/SOTA_Moxon](https://github.com/oe1ebg/SOTA_Moxon).

The design is a draft: nothing has been printed or measured. Do not present model values or estimates as measured, and keep the provisional notes in the guides until the owner reports a measurement.

## Commands

- `just init`, then `just export-list`, `just export <name>`, `just export-all`: exports through `freecad-tools`. They need FreeCAD 1.1. Output goes to `prints/` (3MF, STL) and `docs/` (PDF, BOM CSV), both git-ignored.
- `just model`: rebuilds `Quad_OE1EBG.FCStd`. It needs the FreeCAD GUI binary; set `FREECAD_GUI_BINARY` if it is not at the macOS default. On a machine without a display use `xvfb-run`.
- `just simulate`: runs the NEC2 model for both bands.
- `freecad_tools_version` in the `Justfile`, `pyproject.toml` and `.pre-commit-config.yaml` should move together.

There is no test suite. After a change to the model or the config, export all items and check that every part is on the 180 x 180 mm bed, at Z = 0 and clear of its neighbours. `--dry-run` (and so CI) finds wrong body labels and missing BOM sheets, but not parts that overlap or leave the bed.

## The model

- `scripts/build_quad.py` is the source of `Quad_OE1EBG.FCStd`. Change the script, run `just model`, and commit both files. Changes made by hand in FreeCAD are lost on the next build.
- Dimensions are in the VarSet `Parameters`. Loop lengths, boom pieces and coax lengths of both bands are in `ANTENNAS`.
- The BOM sheets (`BOM_<band>_<socket>`) are computed from those values. The tables in `README.md`, `BUILD.md` and `DESIGN.md` and the loop lengths in `simulation/assembly_nec.py` are written by hand: update them in the same change.
- `Antenna2m` is a reference assembly, not for printing. `OverviewShape` is a hidden copy of it for the TechDraw page, because TechDraw ignores the place of links inside an `App::Part`.

## CAD export config

`.freecad_tools/config.yml` has one export (print plate) per band and socket, and one for the tools.

- `position` is added to the part's place in the FreeCAD document. If you move a part in the script, the plates move too.
- freecad_tools writes a BOM only for exports with a `techdraw:` section, and the PDF only if the model has a TechDraw page.
- `bom:` must be a single mapping. freecad_tools does not apply `--output-root` to a list of BOMs, so the release would miss them.
- The BOM sheet columns are fixed: label, integer quantity, then the config `fields` in order.
- The 3MF files hold geometry only. The `template` adds metadata, not slicer settings.

## Release bundle and the website contract

- `project.yml` is the project descriptor for `oe1ebg/oe1ebg_at`: title, licence, page sources, and display names per export and body label. A new export or body label needs a name there.
- What a release contains is set by `bundle_paths` and `generated_paths` in `.github/workflows/tag.yml` and `nightly.yml`. Every path in `bundle_paths` must exist, or the release fails.
- Releasing: bump `version` in `pyproject.toml` and `uv.lock`, merge to `main`, push an annotated `vX.Y.Z` tag at a `main` commit with green CI. Only tag when asked.

## CI

- `commit.yml` runs the export dry run when the CAD inputs changed, and always on `main`. `tag.yml` and `nightly.yml` publish releases. All three call the reusable workflows of `ebirn/freecad_tools` at a fixed release.
- To move to another freecad_tools version, change the `uses:` ref and `container_image` in all three workflows, `freecad_tools_version` in the `Justfile`, `pyproject.toml` with `uv lock`, and `rev` in `.pre-commit-config.yaml` together. Check first that the image `freecad-vX.Y.Z` exists.
- `asset_paths` in `nightly.yml` and `tag.yml` attaches the print plates and the BOMs (CSV and PDF) to the release one by one. A nightly run deletes every other file on the `nightly` release.
- Other actions are pinned to full commit SHAs with `# vX.Y.Z` comments.
