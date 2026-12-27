#!/bin/sh
# map.sh: plan -> kit map bundle, newest tiles
set -e; cd "$(dirname "$0")"; T=${SPRITE_FORGE:?set it to the folder with kit/, venv/ and renders/}; P=$T/venv/bin/python
$P layout.py specs/island.layout.json; v=1; while [ -e $T/renders/map-v$v ]; do v=$((v+1)); done
tiles=$(ls -d $T/renders/tiles-v* | sort -V | tail -1)
$P $T/kit/skills/codeart2d/scripts/layout_build.py --spec specs/island.layout.json $(for f in $tiles/*.tileset.json; do echo --tiles $f; done) --output-dir $T/renders/map-v$v --preview "$@"
