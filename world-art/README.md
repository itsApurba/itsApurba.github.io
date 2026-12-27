# Project island

Source of `public/world/index.html`, a small walk-around pixel island with one house per project.
The art is drawn with code, no image model.

## Changing a project or the page

Run `node world-art/build.mjs` and commit the result. It inlines `page/` and `baked/` into one file and takes the project
names, lines and links from `src/data/projects.js`. A project without a house still appears in the list under the island.

`node world-art/check.mjs <url> keys|touch|walls|a11y` walks the island in real Chrome.

## Changing the art

- `draw.py`, `hero.py`, `houses.py`, `props.py` draw the sprites and write them to `specs/` (generated, not committed).
- `layout.py` is the island plan; `specs/ground.material.json` and `specs/fx.json` describe the terrain and the effects.
- `bake.py` packs the newest renders into `baked/`: ground, sprite atlas and map data.

Rendering uses the `codeart2d` skill of [Agent Sprite Forge](https://github.com/0x0funky/agent-sprite-forge) (MIT licence,
Copyright (c) 2026 0x0funky, commit `dfdb450`). None of its code is in this repository or in the page. To set it up:

    mkdir sprite-forge && cd sprite-forge
    git clone https://github.com/0x0funky/agent-sprite-forge kit && git -C kit checkout dfdb450
    python3 -m venv venv && venv/bin/pip install numpy Pillow

Then, with Chrome installed, `SPRITE_FORGE=/path/to/sprite-forge world-art/art.sh` redraws everything into `sprite-forge/renders`
and updates `baked/`. `chrome-retry.sh` covers for headless Chrome sometimes hanging while effects are baked.
