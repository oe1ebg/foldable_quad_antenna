set shell := ["bash", "-cu"]
config := ".freecad_tools/config.yml"
freecad := env("FREECAD_GUI_BINARY", "/Applications/FreeCAD.app/Contents/MacOS/FreeCAD")
freecadcmd := env("FREECAD_CMD", "/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd")

default:
    # list the available targets
    just --list

# setup the virtual environment and install dependencies
init:
    uv venv .venv --clear
    uv sync --locked

# rebuild Quad_OE1EBG.FCStd from scripts/build_quad.py (overwrites changes made by hand)
model:
    QUAD_BUILD_QUIT=1 "{{freecad}}" scripts/build_quad.py

# rebuild Yagi_OE1EBG.FCStd from scripts/build_yagi.py (overwrites changes made by hand)
model-yagi:
    YAGI_BUILD_QUIT=1 "{{freecad}}" scripts/build_yagi.py

# check that the copies of the shared parts in Quad_OE1EBG.FCStd match ../Mast_accessories ("just model" refreshes them)
check-shared:
    FCSTD=Quad_OE1EBG.FCStd "{{freecadcmd}}" ../Mast_accessories/scripts/check_shared_parts.py

# render the pictures in img/ from Quad_OE1EBG.FCStd
images:
    "{{freecad}}" scripts/render_images.py

# render the Yagi pictures in img/ from Yagi_OE1EBG.FCStd
images-yagi:
    "{{freecad}}" scripts/render_yagi.py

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

# strength under own weight and wind: beam model of the antenna, then solid FEM of the BoomJoiner (about two minutes)
fem:
    cd simulation && uv run --group fem python wind_fem.py ../img/fem_antenna.png
    cd simulation && uv run --group fem python joiner_fem.py ../img/fem_joiner.png
