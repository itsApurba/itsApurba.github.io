"""Tiny pixel-drawing helper: paints a character grid and writes it out as a kit PixelSpec.

The drawing is ours; the Agent Sprite Forge kit (codeart2d) renders, outlines and checks the specs.
Light always comes from the top left.
"""
import json
import math

PAL = {
    "k": "#231b33", "K": "#17383a",                                              # outlines
    "a": "#1f5a4a", "b": "#2f7d4f", "c": "#55a24e", "d": "#8fc859", "e": "#cfe77a",  # leaves
    "f": "#4a2c33", "g": "#7a4a38", "h": "#a96f45", "i": "#d39a5c", "j": "#efc583",  # wood
    "l": "#3c3a55", "m": "#5f6080", "n": "#8a8da6", "o": "#b6bac9", "p": "#e1e3e6",  # stone
    "q": "#1b2140", "r": "#2b3560", "s": "#3f5087", "t": "#5f78b0",                  # slate
    "u": "#7a2740", "v": "#b83b48", "w": "#e2604d", "x": "#f59a72",                  # red
    "y": "#b8692a", "z": "#eda63a", "A": "#fbd864", "B": "#fff3b0",                  # gold
    "C": "#12604f", "D": "#23a06f", "E": "#6fdc96",                                  # candle green
    "F": "#3d2a5c", "G": "#64448c", "H": "#9166b5", "I": "#c49ad8",                  # purple
    "J": "#c9ab87", "L": "#ecd6ac", "M": "#fbf0d2", "W": "#ffffff",                  # cream
    "N": "#22507f", "O": "#2f7fb8", "P": "#5db7dc", "Q": "#b4e9ee",                  # blue
    "R": "#8c4f3e", "S": "#c07f57", "T": "#e3ab7b",                                  # skin
    "U": "#d8628f", "V": "#f5a3b5",                                                  # pink
    "X": "#2a2233", "Y": "#54425a",                                                  # hair
}
LEAF = "abcde"
OUTLINE = {"mode": "selout", "color": "k", "map": {**{c: "k" for c in PAL if c not in "kK"}, **{c: "K" for c in LEAF}}}


def lum(char):
    v = PAL[char]
    return int(v[1:3], 16) * 3 + int(v[3:5], 16) * 6 + int(v[5:7], 16)


class Grid:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = [["."] * w for _ in range(h)]

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h and c != " ":
            self.g[y][x] = c

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h else "."

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px(i, j, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(int(n * 2) + 1):
            f = k / (n * 2)
            x, y = round(x0 + (x1 - x0) * f), round(y0 + (y1 - y0) * f)
            self.rect(x, y, t, t, c)

    def cells(self, inside):
        return [(x, y) for y in range(self.h) for x in range(self.w) if inside(x + .5, y + .5)]

    def poly(self, pts, c):
        """c: a colour, or a function (x, y) -> colour."""
        def inside(px, py):
            hit = False
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 > py) != (y1 > py) and px < (x1 - x0) * (py - y0) / (y1 - y0) + x0:
                    hit = not hit
            return hit
        return self.fill(self.cells(inside), c)

    def ellipse(self, cx, cy, rx, ry, c):
        return self.fill(self.cells(lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1), c)

    def fill(self, cells, c):
        for x, y in cells:
            self.px(x, y, c(x, y) if callable(c) else c)
        return cells

    def stamp(self, x, y, rows, flip=False):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row[::-1] if flip else row):
                if ch != ".":
                    self.px(x + i, y + j, ch)

    def remap(self, x, y, w, h, table):
        """Shift colours inside a box, for cast shadows and side shading."""
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px(i, j, table.get(self.get(i, j), self.get(i, j)))

    def rows(self):
        return ["".join(r) for r in self.g]


SHADE = {}
for ramp in ("abcde", "fghij", "lmnop", "qrst", "uvwx", "yzAB", "CDE", "FGHI", "JLMW", "NOPQ", "RST"):
    for lo, hi in zip(ramp, ramp[1:]):
        SHADE[hi] = lo


def shingles(ramp, row=4, tile=6, light=None):
    d, m, l = ramp
    def c(x, y):
        r, ry = divmod(y, row)
        ox = (x + (r % 2) * (tile // 2)) % tile
        if ry == row - 1:
            return d
        if ox == tile - 1:
            return d
        if ry == 0 and ox < tile // 2:
            return l
        if light and light(x, y):
            return l if ry < 2 and ox > 0 else m
        return m
    return c


def planks(ramp, size=5, vertical=False):
    d, m, l = ramp
    def c(x, y):
        a, b = (x, y) if vertical else (y, x)
        k, r = divmod(a, size)
        if r == size - 1:
            return d
        if (b + k * 11) % 23 == 0:
            return d
        return l if r == 0 else m
    return c


def bricks(ramp, sparse=True):
    d, m, l = ramp
    def c(x, y):
        r, ry = divmod(y, 5)
        k, rx = divmod(x + (r % 2) * 5, 10)
        h = (k * 7 + r * 13 + k * r * 3) % 7
        if sparse and h > 3:
            return m
        if ry == 4 or rx == 9:
            return d
        return l if ry == 0 and rx < 6 else m
    return c


def spec(name, frames, anchor, clips=None, outline=True, extra=None):
    """frames: {frame name: Grid}. One full-canvas layer, swapped per frame."""
    names = list(frames)
    first = frames[names[0]]
    used = {c for g in frames.values() for r in g.g for c in r} - {"."}
    pal = {c: v for c, v in PAL.items() if c in used or c in "kK"}
    out = {"schema": "codeart2d.pixelspec.v1", "name": name, "canvas": [first.w, first.h], "anchor_px": list(anchor),
           "palette": pal, "poses": {n: g.rows() for n, g in frames.items()},
           "layers": [{"name": "art", "origin": [0, 0], "rows": names[0]}],
           "frames": [{"name": f"{name}-{n}", "layers": {"art": {"rows": n}}} for n in names]}
    if outline:
        out["outline"] = {**OUTLINE, "map": {c: o for c, o in OUTLINE["map"].items() if c in pal}}
    if clips:
        out["clips"] = {c: {**v, "frames": [f"{name}-{n}" for n in v["frames"]]} for c, v in clips.items()}
    out.update(extra or {})
    return out


def save(folder, s):
    with open(f"{folder}/{s['name']}.pixelspec.json", "w") as f:
        json.dump(s, f, indent=1)
