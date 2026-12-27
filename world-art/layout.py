"""Island plan -> layout_build spec. Terrain in tiles, objects in tiles too (converted to px here)."""
import json, math, sys
T = 16   # planning unit in px; the kit draws 8 px tiles so the coast steps are finer
K = 2
W, H = 60, 40
GRASS = [(9, 6), (15, 3.6), (22, 4.4), (28, 3.2), (35, 4.2), (43, 3.4), (50, 5.5), (54, 10), (55, 16), (53, 22), (54.5, 27), (51.5, 32), (45, 34), (39, 33), (33, 34), (27, 32.4),
         (20, 34), (13, 33), (7, 30), (5.5, 25), (8, 19), (5, 13)]


def smooth(p, n=4):
    out = []
    for i in range(len(p)):
        a, b, c, d = (p[(i + k) % len(p)] for k in (-1, 0, 1, 2))
        for s in range(n):
            t = s / n
            out.append([round(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3), 2) for k in (0, 1)])
    return out


def beach(p):
    out = []
    for i, (x, y) in enumerate(p):
        dx, dy = x - 30, (y - 19.5) * 1.5
        r = math.hypot(dx, dy)
        k = 1.5 + 1.0 * max(0, dy / r) + .5 * math.sin(i * 1.9)
        out.append((x + dx / r * k, y + dy / r * k))
    return out


def road(i, w, *pts, m="path"):
    return {"id": i, "shape": "road", "material": m, "width": w, "points": [list(p) for p in pts]}


terrain = [
    {"id": "sea", "shape": "rect", "material": "water", "box": [-1, -1, W + 1, H + 1]},
    {"id": "beach", "shape": "polygon", "material": "sand", "points": smooth(beach(GRASS))},
    {"id": "land", "shape": "polygon", "material": "grass", "points": smooth(GRASS)},
    {"id": "pond", "shape": "ellipse", "material": "water", "center": [37.2, 21], "radius": [3.8, 2.6], "wobble": .4},
    road("brook-e", 2.4, (38, 21), (43, 20.2), (48, 21.2), (53, 20.4), (61, 20), m="water"),
    road("brook-s", 2.4, (36.4, 21), (35.4, 25), (35.8, 29), (35, 33), (35.4, 41), m="water"),
    {"id": "plaza", "shape": "ellipse", "material": "path", "center": [28.5, 19.6], "radius": [5.4, 3.7]},
    road("to-barreplay", 2, (26, 18), (21.5, 16.6), (18, 15.2), (17.5, 13)),
    {"id": "yard-b", "shape": "ellipse", "material": "path", "center": [17.5, 14], "radius": [2.6, 1.2]},
    road("to-sharewise", 2, (31, 18), (35, 16), (39, 15.2), (42, 14.8), (42, 13)),
    {"id": "yard-s", "shape": "ellipse", "material": "path", "center": [42, 14], "radius": [2.6, 1.2]},
    road("to-taskflow", 2, (26, 21), (23, 24.5), (20.5, 28.4), (18.5, 29.8), (16.5, 29.4), (16.5, 28)),
    {"id": "yard-t", "shape": "ellipse", "material": "path", "center": [16.5, 29.4], "radius": [2.6, 1.2]},
    road("to-timecamp", 2, (29.5, 22), (30.5, 25.4), (32.5, 28), (36, 28.4), (39.5, 28.6), (42, 30), (44.3, 30.2), (44.3, 28.5)),
    {"id": "yard-c", "shape": "ellipse", "material": "path", "center": [46, 30], "radius": [3, 1.2]},
    road("loop", 2, (43, 15), (46.4, 16.6), (48, 19), (48, 23), (48.6, 26.6), (47, 30)),
    road("to-pier", 2, (28.4, 22), (28, 27), (27, 30), (27, 33.6)),
    road("under-pier", 2, (27, 33.4), (27, 36), (27, 38.4), m="sand"),
]


for t in terrain:                     # tiles of 16 -> tiles of 8
    for k in ("box", "center", "radius"):
        if k in t:
            t[k] = [round(v * K, 2) for v in t[k]]
    if "points" in t:
        t["points"] = [[round(v * K, 2) for v in p] for p in t["points"]]
    for k in ("width", "wobble"):
        if k in t:
            t[k] = t[k] * K if k == "width" else t[k]


def fp(w, d, dy=None, shape="ellipse"):
    return {"shape": shape, "width": w, "depth": d, "offset": [0, -d / 2 if dy is None else dy]}


NONE = {"shape": "none"}
DOOR = [{"name": "door", "offset": [0, 13], "reach": 30}]
P = lambda foot, occ="low", **k: {"occlusion": occ, "footprint": foot, **k}
props = {
    "barreplay": P(fp(104, 38, shape="rect"), "tall", flip=False, interactions=DOOR),
    "sharewise": P(fp(88, 38, shape="rect"), "tall", flip=False, interactions=DOOR),
    "taskflow": P(fp(98, 38, shape="rect"), "tall", flip=False, interactions=DOOR),
    "timecamp": P(fp(50, 30, shape="rect"), "tall", flip=False, interactions=DOOR),
    "oak": P(fp(11, 6), "tall"), "oaklet": P(fp(9, 5), "tall"), "blossom": P(fp(9, 5), "tall"), "pine": P(fp(9, 5), "tall"), "palm": P(fp(8, 5), "tall"),
    "bush": P(fp(20, 7)), "berrybush": P(fp(20, 7)), "boulder": P(fp(24, 10)), "rock": P(fp(12, 5)),
    **{n: P(NONE) for n in ("fpink", "fgold", "fblue", "tuft", "tuftlet", "lily", "reeds", "starfish", "shell")},
    "bench": P(fp(28, 7, shape="rect"), flip=False), "lamp": P(fp(7, 5), "tall"), "signpost": P(fp(8, 5), "tall", flip=False), "barrel": P(fp(13, 7)),
    "crate": P(fp(18, 9, shape="rect")), "coincrate": P(fp(18, 9, shape="rect")), "fence": P(fp(32, 5, shape="rect")), "podium": P(fp(40, 11, shape="rect"), flip=False),
    "cards": P(fp(58, 5, shape="rect"), flip=False), "books": P(fp(19, 8, shape="rect")), "tent": P(fp(52, 20, shape="rect"), "tall", flip=False), "campfire": P(fp(20, 9)),
    "log": P(fp(24, 7, shape="rect")), "fountain": P(fp(54, 25), flip=False), "bridgeh": P(NONE, flip=False), "bridgev": P(NONE, flip=False), "pier": P(NONE, flip=False),
    "mosaic": P(NONE, flip=False), "boat": P(NONE, "tall"), "parasol": P(fp(5, 4), "tall"), "cat": P(fp(11, 6)),
}
for n, p in props.items():
    p["pixelspec"] = f"{n}.pixelspec.json"

place = """barreplay 17.5 12.8 | sharewise 42 12.8 | taskflow 16.5 28 | timecamp 44.3 28.6 | mosaic 28.5 22.3 | fountain 28.5 21
bridgeh 35.6 30 | bridgev 48 23.1 | pier 27 39.2 | boat 22.6 39.2
lamp 23.2 18.2 | lamp 33.8 18.2 | lamp 14.2 15.6 | lamp 46.4 14.6 | lamp 21.4 30.2 | lamp 41.6 28.6 | lamp 25.2 33.4
signpost 31.4 23.6 | bench 25 16.4 | bench 32 16.4 | cards 36 12.6 | books 45.9 13.5 | cat 38.4 13.1 | barrel 13.4 13.6 | crate 22.2 12.6 | barrel 23.4 12.9
podium 21.6 26.9 | coincrate 12.6 28.8 | crate 11.4 29.4 | barrel 12.4 30.1 | tent 50.6 28.6 | campfire 49.8 31.4 | log 52.4 31.7 | log 47.4 32.4
fence 9.6 28 | fence 11.7 28 | fence 47.2 12.6 | fence 49.3 12.6 | fence 10.6 12.8 | fence 12.7 12.8
palm 9.2 32.8 | palm 5.2 27.6 | palm 23.4 34.6 | palm 31.6 35 | palm 40.4 35.3 | palm 54.6 31.4 | palm 56 18.2 | palm 5.4 17.4 | palm 4.4 12.2 | palm 55.6 11.4 | palm 16.4 35.6
parasol 19.6 35.4 | parasol 43 35.6 | starfish 18.4 34.8 | shell 13.8 34.4 | starfish 46 34.8 | shell 38.4 34.7 | shell 6.4 23.2 | starfish 54.6 25.4 | boulder 7 33 | rock 48.6 35 | boulder 56 14.6 | rock 4.4 20.4
lily 36 20.6 | lily 38.9 21.8 | lily 37.4 22.6 | lily 35.2 26 | reeds 33.4 21.6 | reeds 34 23.2 | reeds 41 22.6 | reeds 40.4 19.2 | reeds 37.6 25.6
blossom 24 14.6 | blossom 33.6 14 | blossom 22.6 21.8 | blossom 34 25 | oaklet 23.6 33 | oaklet 31.4 30.6 | bush 13.4 25.8 | berrybush 19.9 25.8 | bush 47 24.6 | berrybush 42 26.4 | bush 38.6 17.6
fpink 25.2 24 | fgold 32.6 22.8 | fblue 24.3 23.2 | fpink 32.8 20.8 | fgold 23 19.6 | fblue 30.6 15.6 | fpink 27.6 15.4 | fgold 39.6 16.8 | fblue 45 16.8 | fpink 20.3 14.8 | fgold 43.3 27.6 | fblue 39.4 30.4""".replace("\n", " | ").split(" | ")
objects, seen = [], {}
for item in place:
    n, x, y = item.split()
    seen[n] = seen.get(n, 0) + 1
    objects.append({"id": n if n in ("barreplay", "sharewise", "taskflow", "timecamp") else f"{n}-{seen[n]}", "prop": n, "x": round(float(x) * T), "y": round(float(y) * T),
                    **({"flip_x": True} if n in ("palm", "log", "lily", "starfish") and seen[n] % 2 == 0 else {})})

clear = {"road": 16, "blocked": 44, "object": 9, "spawn": 40, "edge": 60}
low = {"road": 8, "blocked": 30, "object": 4, "spawn": 20, "edge": 40}
scatter = [
    {"id": "north-pines", "kinds": {"pine": 5, "oak": 2, "oaklet": 1}, "count": 34, "spacing": 25, "region": [110, 60, 860, 118], "clearance": {**clear, "blocked": 26}},
    {"id": "woods-0", "kinds": {"oak": 4, "oaklet": 3, "pine": 1, "blossom": 1}, "count": 7, "spacing": 30, "region": [95, 200, 225, 400], "attempts": 900, "clearance": {**clear, "blocked": 26}},
    {"id": "woods-1", "kinds": {"oak": 4, "oaklet": 3, "pine": 1, "blossom": 1}, "count": 2, "spacing": 30, "region": [150, 300, 250, 330], "attempts": 900, "clearance": {**clear, "blocked": 26}},
    {"id": "woods-2", "kinds": {"oak": 4, "oaklet": 3, "pine": 1, "blossom": 1}, "count": 2, "spacing": 30, "region": [95, 400, 190, 440], "attempts": 900, "clearance": {**clear, "blocked": 26}},
    {"id": "woods-3", "kinds": {"oak": 4, "oaklet": 3, "pine": 1, "blossom": 1}, "count": 7, "spacing": 30, "region": [370, 120, 600, 195], "attempts": 900, "clearance": {**clear, "blocked": 26}},
    {"id": "woods-4", "kinds": {"oak": 4, "oaklet": 3, "pine": 1, "blossom": 1}, "count": 5, "spacing": 30, "region": [790, 150, 880, 310], "attempts": 900, "clearance": {**clear, "blocked": 26}},
    {"id": "woods-5", "kinds": {"oak": 4, "oaklet": 3, "pine": 1, "blossom": 1}, "count": 3, "spacing": 30, "region": [340, 410, 410, 520], "attempts": 900, "clearance": {**clear, "blocked": 26}},
    {"id": "woods-6", "kinds": {"oak": 4, "oaklet": 3, "pine": 1, "blossom": 1}, "count": 3, "spacing": 30, "region": [480, 400, 540, 530], "attempts": 900, "clearance": {**clear, "blocked": 26}},
    {"id": "woods-7", "kinds": {"oak": 4, "oaklet": 3, "pine": 1, "blossom": 1}, "count": 2, "spacing": 30, "region": [590, 350, 660, 440], "attempts": 900, "clearance": {**clear, "blocked": 26}},
    {"id": "woods-8", "kinds": {"oak": 4, "oaklet": 3, "pine": 1, "blossom": 1}, "count": 2, "spacing": 30, "region": [790, 380, 880, 430], "attempts": 900, "clearance": {**clear, "blocked": 26}},
    {"id": "woods-9", "kinds": {"oak": 4, "oaklet": 3, "pine": 1, "blossom": 1}, "count": 2, "spacing": 30, "region": [600, 500, 680, 525], "attempts": 900, "clearance": {**clear, "blocked": 26}},
    {"id": "shrubs", "kinds": {"bush": 3, "berrybush": 2, "rock": 1}, "count": 22, "spacing": 24, "clearance": {**low, "road": 14}},
    {"id": "flowers", "kinds": {"fpink": 2, "fgold": 2, "fblue": 2}, "count": 26, "attempts": 6000, "spacing": 20, "clearance": low, "density": {"scale": 90, "octaves": 2, "threshold": .5}},
    {"id": "grass", "kinds": {"tuft": 2, "tuftlet": 3}, "count": 80, "spacing": 15, "attempts": 9000, "clearance": low},
]
json.dump({"schema": "codeart2d.layout_spec.v1", "map_id": "island", "size": [W * K, H * K], "tile_size": T // K, "seed": 7,
           "materials": {"grass": {"color": "#7dbb57", "priority": 1}, "sand": {"color": "#efd598", "priority": 0}, "path": {"color": "#dfb982", "priority": 2}, "water": {"color": "#2a6cab", "walkable": False, "priority": 3}},
           "base": "grass", "terrain": terrain, "actor": {"radius": 5, "ySquash": .7}, "props": props, "objects": objects, "scatter": scatter,
           "spawns": [{"id": "start", "x": 456, "y": 372, "facing": "south"}]}, open(sys.argv[1], "w"), indent=1)
