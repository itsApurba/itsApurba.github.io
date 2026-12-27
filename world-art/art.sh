#!/bin/sh
# art.sh: redraw everything: sprites, terrain, effects, island, then baked/.
set -e; cd "$(dirname "$0")"; T=${SPRITE_FORGE:?set it to the folder with kit/, venv/ and renders/}; P=$T/venv/bin/python
mkdir -p "$T/renders"
for f in hero houses props; do $P $f.py specs; done
ls specs/*.pixelspec.json | sed 's|.*/||; s|\.pixelspec\.json$||' | xargs -n1 -P4 ./render.sh
./ground.sh; ./map.sh; $P bake.py
