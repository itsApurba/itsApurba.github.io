#!/bin/sh
# render.sh <spec name>: render one PixelSpec with the kit into a new folder under $SPRITE_FORGE/renders.
set -e
T=${SPRITE_FORGE:?set it to the folder with kit/, venv/ and renders/}; here=$(dirname "$0"); n=$1
v=1; while [ -e "$T/renders/$n-v$v" ]; do v=$((v+1)); done
"$T/venv/bin/python" "$T/kit/skills/codeart2d/scripts/render_pixelspec.py" --spec "$here/specs/$n.pixelspec.json" \
  --output-dir "$T/renders/$n-v$v" --preview-scale "${SCALE:-4}" --allow-duplicate-half-cycle --strict-qc
