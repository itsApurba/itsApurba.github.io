"""Newest kit renders -> baked/ (ground.png, atlas.png, world.json) for the page. Ours, not the kit's."""
import base64, glob, json, math, os, re
import numpy as np
from PIL import Image
R = os.environ["SPRITE_FORGE"] + "/renders"
HERE = os.path.dirname(os.path.abspath(__file__))
newest = lambda n: max(glob.glob(f"{R}/{n}-v[0-9]*"), key=lambda p: int(p.rsplit("-v", 1)[1]))


def main():
    M = newest("map"); b = json.load(open(M + "/map-bundle.json"))
    W, H, T = b["world"]["width"], b["world"]["height"], b["tile_size"]

    # --- ground from the kit's tile layers
    ground = Image.new("RGBA", (W, H))
    sets = {}
    for t in glob.glob(M + "/tilesets/*/*.tileset.json"):
        m = json.load(open(t)); sets[m["id"]] = (m, Image.open(os.path.join(os.path.dirname(t), m["image"])).convert("RGBA"))
    for layer in b["layers"]:
        if layer["kind"] != "tiles":
            continue
        m, im = sets[layer["tileset"]]
        for y, row in enumerate(layer["data"]):
            for x, i in enumerate(row):
                if i >= 0:
                    sx, sy = i % m["columns"] * T, i // m["columns"] * T
                    ground.paste(im.crop((sx, sy, sx + T, sy + T)), (x * T, y * T))
    a = np.array(ground)
    hexes = lambda *h: [tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for v in h]
    mats = json.load(open(HERE + "/specs/ground.material.json"))["materials"]
    isin = lambda cols: np.any([np.all(a[..., :3] == c, axis=-1) for c in cols], axis=0)
    water = isin(hexes(*mats["water"]["ramp"]))
    # under the bridges and the pier the plan has land (so the deck is walkable); show water there instead
    obj = {o["id"]: o for o in b["objects"]}
    for i, (x0, y0, x1, y1) in (("bridgeh-1", (-26, -44, 26, -1)), ("bridgev-1", (-21, -54, 21, -8)), ("pier-1", (-18, -62, 18, 0))):
        o = obj[i]; x, y = o["x"], o["y"]
        water[y + y0:y + y1, x + x0:x + x1] = True
    # broad soft-edged patches of lighter and darker grass, so big lawns do not read as one flat fill
    yy, xx = np.mgrid[0:H, 0:W]
    n = np.sin(xx / 41 + 1.3 * np.sin(yy / 37)) + np.sin(yy / 29 + 1.7 * np.sin(xx / 53 + 2)) + .22 * np.sin(xx / 5.1 + yy / 3.7) + .2 * np.sin(yy / 4.3 - xx / 6.1)
    base = np.all(a[..., :3] == hexes(mats["grass"]["ramp"][2])[0], axis=-1)
    a[base & (n > .95), :3] = hexes("#86c25a")[0]
    a[base & (n < -.95), :3] = hexes("#74b254")[0]
    a[water] = 0
    Image.fromarray(a).quantize(64, method=Image.Quantize.FASTOCTREE, dither=0).save(HERE + "/baked/ground.png", optimize=True)

    # --- collision: the bundle's own blocked rectangles on their own grid
    c = b["collision"]; cell = c["rectCell"]
    grid = np.zeros((H // cell, W // cell), np.uint8)
    for x, y, w, h in c["rects"]:
        grid[y // cell:(y + h) // cell, x // cell:(x + w) // cell] = 1

    # --- atlas
    frames = {}
    def add(key, path, anchor):
        im = Image.open(path).convert("RGBA"); box = im.getbbox(); frames[key] = (im.crop(box), anchor[0] - box[0], anchor[1] - box[1])
    spec = lambda n: json.load(open(f"{HERE}/specs/{n}.pixelspec.json"))
    used = sorted({o["prop"] for o in b["objects"]} | {"hero", "jet", "duck", "gull", "butterfly", "flag"})
    for name in used:
        s = spec(name); d = newest(name);
        names = [f["name"] for f in s["frames"]]
        for f in names:
            p = f"{d}/base/frames/{f}.png"
            if os.path.exists(p):
                add(f, p, s["anchor_px"])
        missing = [f for f in names if f not in frames]
        if missing and missing != ["hero-up-blink"]:      # drawn the same as up-idle0, so the kit stores it once
            raise SystemExit(f"{name}: frames stored under another name: {missing}")
    for e in ("step", "open"):
        for i, p in enumerate(sorted(glob.glob(newest("fx-" + e) + "/frames/*.png"))):
            add(f"{e}-{i}", p, (28, 32))
    order = sorted(frames, key=lambda k: -frames[k][0].height)
    AW, x, y, rowh, pos = 512, 0, 0, 0, {}
    for k in order:
        w, h = frames[k][0].size
        if x + w > AW:
            x, y, rowh = 0, y + rowh, 0
        pos[k] = (x, y); x += w; rowh = max(rowh, h)
    atlas = Image.new("RGBA", (AW, y + rowh))
    for k, p in pos.items():
        atlas.paste(frames[k][0], p)
    colours = len(atlas.getcolors(1 << 20)); assert colours <= 256, colours
    atlas.quantize(256, method=Image.Quantize.FASTOCTREE, dither=0).save(HERE + "/baked/atlas.png", optimize=True)
    back = np.array(Image.open(HERE + "/baked/atlas.png").convert("RGBA")); src = np.array(atlas); src[src[..., 3] == 0] = 0; back[back[..., 3] == 0] = 0
    assert (back == src).all(), "atlas quantising changed a colour"

    FLAT = {"mosaic", "bridgeh", "bridgev", "pier", "lily", "starfish", "shell"}
    world = {"w": W, "h": H, "cell": cell, "grid": base64.b64encode(np.packbits(grid).tobytes()).decode(),
             "actor": {"r": c["actorRadius"], "sq": c["ySquash"]}, "spawn": [b["spawns"][0]["x"], b["spawns"][0]["y"]],
             "doors": {i["id"].split(".")[0]: [i["x"], i["y"], i["reach"]] for i in b["interactions"]},
             "frames": {k: [*pos[k], *frames[k][0].size, frames[k][1], frames[k][2]] for k in sorted(pos)},
             "objects": [[o["prop"], round(o["x"]), round(o["y"]), int(o["flip_x"]), 2 if o["prop"] in FLAT else 1 if o["occlusion"] == "tall" else 0,
                          round((o.get("footprint") or {}).get("width", 0))] for o in b["objects"]]}
    json.dump(world, open(HERE + "/baked/world.json", "w"), separators=(",", ":"))
    print(os.path.basename(M), "cell", cell, "colours", colours, {f: os.path.getsize(f"{HERE}/baked/{f}") for f in ("ground.png", "atlas.png", "world.json")})


if __name__ == "__main__":
    main()
