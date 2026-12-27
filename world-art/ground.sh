#!/bin/sh
# ground.sh: terrain tiles and the two baked effects, each into a new folder. Effects start one Chrome per frame, so they run side by side.
set -e; cd "$(dirname "$0")"; T=${SPRITE_FORGE:?set it to the folder with kit/, venv/ and renders/}; S=$T/kit/skills/codeart2d/scripts; P=$T/venv/bin/python
export CHROME_PATH=${CHROME_PATH:-$PWD/chrome-retry.sh}
new() { v=1; while [ -e "$T/renders/$1-v$v" ]; do v=$((v+1)); done; echo "$T/renders/$1-v$v"; }
$P $S/autotile_build.py --material-spec specs/ground.material.json --output-dir "$(new tiles)" --strict-qc &
for e in step open; do $P $S/fx_build.py --spec specs/fx.json --effects $e --output-dir "$(new fx-$e)" --strict-qc & done
wait
