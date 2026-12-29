set shell := ["bash", "-cu"]
freecad_tools_version := "v0.8.0"
config := ".freecad_tools/config.yml"
freecad := env("FREECAD_GUI_BINARY", "/Applications/FreeCAD.app/Contents/MacOS/FreeCAD")

default:
    # list the available targets
    just --list

# setup the virtual environment and install dependencies
init:
    uv venv .venv --clear
    uv pip install "freecad-tools @ git+https://github.com/ebirn/freecad_tools@{{freecad_tools_version}}"

# rebuild Quad_OE1EBG.FCStd from scripts/build_quad.py (overwrites changes made by hand)
model:
    QUAD_BUILD_QUIT=1 "{{freecad}}" scripts/build_quad.py

# render the pictures in img/ from Quad_OE1EBG.FCStd
images:
    "{{freecad}}" scripts/render_images.py

# export a named config entry
export name:
    source .venv/bin/activate && freecad-export --config {{config}} --name {{name}}

# export all items defined in the config
export-all:
    source .venv/bin/activate && freecad-export --config {{config}}

# list all available exports defined in the config
export-list:
    source .venv/bin/activate && freecad-export --config {{config}} --list-exports

# run the NEC2 model for both bands
simulate:
    cd simulation && uv run --group simulation python assembly_nec.py 2m 70
    cd simulation && uv run --group simulation python coax_nec.py 2m 70
