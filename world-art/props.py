"""Trees, plants, furniture, animals and structures. Anchor = where the thing touches the ground."""
import math, random, sys
from draw import Grid, spec, save, planks, bricks, SHADE


def canopy(g, lobes, ramp, seed=1):
    """Leaf clumps: each lobe lit from the top left, with leafy scalloped edges between tones."""
    dd, d, m, l, hi = ramp
    rnd = random.Random(seed)
    for cx, cy, r in lobes:
        g.ellipse(cx, cy, r, r * .9, d)
    for cx, cy, r in sorted(lobes, key=lambda b: b[1]):
        for x, y in g.cells(lambda x, y: ((x - cx) / r) ** 2 + ((y - cy) / (r * .9)) ** 2 <= 1):
            u, v = (x + .5 - cx) / r, (y + .5 - cy) / r
            s = u * .55 + v * .85 + .1 * math.sin(x * 1.1 + y * .5) + .07 * math.sin(y * 1.5 - x * .4)
            g.px(x, y, hi if s < -.78 else l if s < -.36 else m if s < .2 else d if s < .66 else dd)
    for _ in range(len(lobes) * 2):               # leaf glints
        cx, cy, r = rnd.choice(lobes)
        x, y = int(cx + rnd.uniform(-.6, .4) * r), int(cy + rnd.uniform(-.6, .3) * r)
        c = g.get(x, y)
        up = {dd: d, d: m, m: l, l: hi}.get(c)
        if up:
            g.px(x, y, up); g.px(x + 1, y, up); g.px(x, y + 1, up)


def trunk(g, cx, y, w, h):
    for i in range(w):
        g.rect(cx - w // 2 + i, y, 1, h, "i" if i == 0 else "h" if i < w * .5 else "g")
    g.rect(cx - w // 2 - 1, y + h - 2, 2, 2, "h"); g.rect(cx + w - w // 2 - 1, y + h - 2, 2, 2, "g")


def oak(big=True):
    if big:
        g = Grid(50, 58); trunk(g, 25, 38, 7, 18)
        g.rect(22, 38, 7, 5, "f")
        canopy(g, [(25, 14, 12), (13, 22, 11), (37, 22, 11), (19, 31, 11), (32, 31, 11), (25, 23, 12)], "abcde", 3)
        return spec("oak", {"a": g}, (25, 57))
    g = Grid(36, 44); trunk(g, 18, 28, 5, 14); g.rect(16, 28, 5, 4, "f")
    canopy(g, [(18, 11, 9), (10, 18, 8), (26, 18, 8), (18, 22, 10)], "abcde", 5)
    return spec("oaklet", {"a": g}, (18, 43))


def blossom():
    g = Grid(46, 50); trunk(g, 23, 32, 5, 16); g.rect(21, 32, 5, 4, "f")
    canopy(g, [(23, 12, 10), (12, 19, 10), (34, 19, 10), (18, 26, 9), (29, 26, 9), (23, 19, 10)], ("G", "U", "V", "V", "W"), 7)
    for y in range(g.h):
        for x in range(g.w):
            if g.get(x, y) == "G":
                g.px(x, y, "u")
    return spec("blossom", {"a": g}, (23, 49))


def pine():
    g = Grid(36, 60); trunk(g, 18, 48, 5, 10)
    for y0, y1, half in ((5, 20, 8), (15, 33, 12), (27, 51, 15)):
        for y in range(y0, y1):
            f = (y - y0 + 1) / (y1 - y0)
            w = max(1, round(half * f ** .85))
            for x in range(18 - w, 18 + w):
                u = (x - 18) / max(w, 1)
                s = u + .25 * math.sin(y * 1.3 + x)
                g.px(x, y, "c" if s < -.55 else "b" if s < .15 else "a")
        g.rect(18 - half + 2, y1, half * 2 - 4, 1, "a")
        for y in range(y1 + 1, y1 + 3):
            for x in range(18 - half, 18 + half):
                if g.get(x, y) in "bc":
                    g.px(x, y, "a")
    return spec("pine", {"a": g}, (18, 59))


def palm():
    g = Grid(50, 58)
    for y in range(20, 56):
        t = (y - 20) / 36
        x = round(25 + 5 * math.sin(t * 1.6))
        w = 3 + (y > 48) + (y > 52)
        g.rect(x - 1, y, w, 1, "h"); g.px(x - 1, y, "i"); g.px(x + w - 2, y, "g")
        if y % 4 == 0:
            g.rect(x - 1, y, w, 1, "g")
    cx, cy = 26, 19
    for a, L, c in ((-2.75, 19, "ab"), (-.4, 19, "ab"), (-1.9, 15, "bc"), (-1.2, 15, "bc"), (2.75, 20, "bc"), (.4, 20, "ab"), (-2.35, 20, "cd"), (-.78, 19, "bc")):
        for k in range(L * 2):
            t = k / (L * 2)
            x = cx + math.cos(a) * L * t; y = cy + math.sin(a) * L * .75 * t + 13 * t * t
            w = 1 + 4.6 * math.sin(math.pi * min(1, t * .9 + .12))
            for j in range(int(w)):
                yy = int(y + j - w * .3)
                if True:
                    g.px(int(x), yy, c[1] if j < w * .5 else c[0])
    g.ellipse(24, 21.5, 2.5, 2.5, "g"); g.ellipse(29, 21.5, 2.5, 2.5, "h"); g.px(23, 20, "i"); g.px(28, 20, "i")
    return spec("palm", {"a": g}, (30, 57))


def bush(berries):
    g = Grid(26, 20)
    canopy(g, [(8, 11, 6), (18, 11, 6), (13, 9, 7), (13, 13, 6)], "abcde", 2)
    if berries:
        for x, y in ((7, 9), (12, 6), (16, 11), (10, 13), (20, 9)):
            g.rect(x, y, 2, 2, "v"); g.px(x, y, "x")
    return spec("berrybush" if berries else "bush", {"a": g}, (13, 19))


FLOWER = [".12.", "1#12", ".21.", "..g.", ".gg.", "..g."]


def flowers(name, cols):
    g = Grid(18, 13)
    for n, (x, y) in enumerate(((1, 4), (6, 1), (12, 3), (9, 6))):
        a, b = cols
        g.stamp(x, y, [r.replace("1", a).replace("2", b).replace("#", "z" if a != "A" else "h").replace("g", "b") for r in FLOWER])
    return spec(name, {"a": g}, (9, 12), outline=False)


def tuft(name, tall):
    g = Grid(12, 10)
    for x, h, b in ((2, 4, -1), (4, 7, 0), (6, 8, 0), (8, 6, 1), (9, 4, 1)) if tall else ((3, 3, -1), (5, 5, 0), (7, 4, 1)):
        for k in range(h):
            g.px(x + (b if k > h * .5 else 0), 9 - k, "b" if k < h * .55 else "c" if k < h - 1 else "e")
    return spec(name, {"a": g}, (6, 10), outline=False)


def rock(big):
    g = Grid(28, 20) if big else Grid(16, 12)
    w, h = g.w - 2, g.h - 2
    g.poly([(1 + w * .1, h + 1), (1, h * .6), (1 + w * .25, h * .15), (1 + w * .6, 1), (w * .95, h * .4), (w + 1, h * .85), (w * .9, h + 1)], "n")
    g.fill([(x, y) for x, y in g.cells(lambda x, y: x / g.w * .8 + y / g.h * .9 > 1.02) if g.get(x, y) == "n"], "m")
    g.fill([(x, y) for x, y in g.cells(lambda x, y: x / g.w * .6 + y / g.h * 1.1 < .52) if g.get(x, y) == "n"], "o")
    g.fill([(x, y) for x, y in g.cells(lambda x, y: y > g.h - 4 and x < g.w * .5) if g.get(x, y) in "mn"], "c")
    g.line(int(w * .55), int(h * .45), int(w * .7), int(h * .7), "l")
    return spec("boulder" if big else "rock", {"a": g}, (g.w // 2, g.h - 1))


def bench():
    g = Grid(32, 18)
    for y, c in ((2, "i"), (6, "h")):
        g.rect(2, y, 28, 3, c); g.rect(2, y, 28, 1, "j"); g.rect(2, y + 2, 28, 1, "g")
    g.rect(1, 10, 30, 4, "h"); g.rect(1, 10, 30, 1, "j"); g.rect(1, 13, 30, 1, "g")
    for x in (3, 26):
        g.rect(x, 1, 3, 1, "l"); g.rect(x, 14, 3, 3, "l"); g.rect(x, 9, 3, 1, "l")
    return spec("bench", {"a": g}, (16, 17))


def lamp():
    g = Grid(14, 42)
    g.rect(6, 14, 2, 26, "m"); g.rect(6, 14, 1, 26, "n"); g.rect(4, 37, 6, 4, "l"); g.rect(4, 37, 6, 1, "m")
    g.rect(3, 4, 8, 10, "l"); g.rect(4, 5, 6, 8, "z"); g.rect(5, 6, 4, 6, "A"); g.rect(5, 6, 2, 3, "B"); g.rect(4, 2, 6, 2, "m"); g.rect(6, 1, 2, 1, "n")
    return spec("lamp", {"a": g}, (7, 41))


def signpost():
    g = Grid(34, 36)
    g.rect(15, 3, 4, 31, "h"); g.rect(15, 3, 1, 31, "i"); g.rect(18, 3, 1, 31, "g")
    for y, left in ((5, True), (13, False), (21, True)):
        x0 = 2 if left else 8
        g.rect(x0 + 2, y, 21, 6, "i"); g.rect(x0 + 2, y, 21, 1, "j"); g.rect(x0 + 2, y + 5, 21, 1, "h")
        tip = x0 if left else x0 + 23
        g.rect(tip + (1 if left else 0), y + 1, 1, 4, "i"); g.rect(tip + (0 if left else 1), y + 2, 1, 2, "i")
        for k in range(5):
            g.rect(x0 + 5 + k * 3, y + 2 + k % 2, 2, 1, "g")
    return spec("signpost", {"a": g}, (17, 35))


def barrel():
    g = Grid(16, 19)
    g.rect(2, 4, 12, 12, "h"); g.rect(1, 6, 14, 8, "h"); g.rect(1, 6, 3, 8, "i"); g.rect(11, 5, 3, 11, "g"); g.rect(14, 6, 1, 8, "g")
    g.ellipse(8, 4, 6, 3, "i"); g.ellipse(8, 4, 4.5, 2, "g"); g.rect(1, 8, 14, 2, "m"); g.rect(2, 14, 12, 1, "m"); g.rect(3, 16, 10, 2, "h"); g.rect(10, 16, 3, 2, "g"); g.rect(2, 8, 3, 1, "o")
    return spec("barrel", {"a": g}, (8, 18))


def crate(coins=False):
    g = Grid(20, 21)
    g.rect(1, 1, 18, 7, "i"); g.rect(1, 1, 18, 1, "j"); g.rect(1, 8, 18, 12, "h"); g.rect(1, 8, 18, 2, "i"); g.rect(1, 18, 18, 2, "g")
    g.line(3, 11, 15, 16, "g", 2); g.rect(1, 8, 2, 12, "i"); g.rect(17, 8, 2, 12, "g")
    if coins:
        g.rect(3, 2, 14, 5, "f")
        for x, y in ((4, 3), (8, 2), (12, 3), (6, 4), (10, 4)):
            g.rect(x, y, 4, 2, "z"); g.rect(x, y, 3, 1, "A")
    else:
        g.rect(3, 4, 14, 1, "h")
    return spec("coincrate" if coins else "crate", {"a": g}, (10, 20))


def fence():
    g = Grid(34, 18)
    for y in (5, 10):
        g.rect(1, y, 32, 3, "i"); g.rect(1, y, 32, 1, "j"); g.rect(1, y + 2, 32, 1, "h")
    for x in (5, 23):
        g.rect(x, 2, 5, 15, "h"); g.rect(x, 2, 2, 15, "i"); g.rect(x, 2, 5, 1, "j"); g.rect(x + 4, 3, 1, 14, "g")
    return spec("fence", {"a": g}, (17, 17))


def podium():
    g = Grid(44, 34)
    for x, y, n in ((2, 20, "2"), (15, 13, "1"), (28, 24, "3")):
        g.rect(x, y, 14, 32 - y, "n"); g.rect(x, y, 14, 3, "p"); g.rect(x + 11, y + 3, 3, 29 - y, "m")
        g.stamp(x + 5, y + (4 if n != "3" else 3), {"1": [".A.", "AA.", ".A.", ".A.", "AAA"], "2": ["AA.", "..A", ".A.", "A..", "AAA"], "3": ["AA.", "..A", "AA.", "..A", "AA."]}[n])
    g.stamp(17, 1, ["AAAAAAAAA", "A.BAAAz.A", ".AAAAAzA.", "..AAAAz..", "...AAz...", "....z....", "....z....", "...zzz...", "..yyyyy..", "..yyyyy..", "..yyyyy..", "..yyyyy.."])
    return spec("podium", {"a": g}, (22, 33))


def cards():
    """A washing line of flash cards."""
    g = Grid(62, 34)
    for x in (2, 56):
        g.rect(x, 3, 4, 30, "h"); g.rect(x, 3, 1, 30, "i"); g.rect(x + 3, 3, 1, 30, "g")
    for x in range(6, 56):
        y = 6
        g.px(x, y, "L"); g.px(x, y + 1, "J")
    for k, c in enumerate("VQAE"):
        x = 7 + k * 12 + (k > 1); y = 7
        g.rect(x, y, 11, 13, "W"); g.rect(x, y, 11, 3, c); g.rect(x + 10, y, 1, 13, "L"); g.rect(x, y + 12, 11, 1, "J")
        for j in (5, 7, 9):
            g.rect(x + 2, y + j, 5 if j != 9 else 3, 1, "n")
        g.rect(x + 5, y, 1, 2, "h")
    return spec("cards", {"a": g}, (31, 33))


def books():
    g = Grid(24, 20)
    for y, x, w, c in ((14, 1, 20, "vuw"), (9, 3, 18, "ONP"), (4, 2, 17, "DCE")):
        g.rect(x, y, w, 5, c[0]); g.rect(x, y, w, 1, c[2]); g.rect(x, y + 4, w, 1, c[1]); g.rect(x + 3, y + 1, w - 3, 3, "M"); g.rect(x + 3, y + 2, w - 3, 1, "J"); g.rect(x + w - 1, y, 1, 1, c[0])
    return spec("books", {"a": g}, (11, 19))


def tent():
    g = Grid(60, 46)
    g.poly([(30, 3), (57, 44), (3, 44)], lambda x, y: "x" if x < 30 - (y - 3) * .22 else "w")
    g.poly([(30, 3), (57, 44), (46, 44)], "v")
    for k in range(4):
        g.line(30, 3, 3 + k, 44, "M" if k < 2 else "x")
    g.poly([(30, 12), (41, 44), (19, 44)], "u"); g.poly([(30, 16), (36, 44), (23, 44)], "k")
    g.poly([(30, 12), (24, 44), (19, 44)], "x"); g.line(30, 4, 30, 12, "v")
    g.rect(29, 1, 2, 4, "g")
    g.rect(24, 41, 12, 3, "D"); g.rect(24, 41, 12, 1, "E")
    return spec("tent", {"a": g}, (30, 45))


def campfire():
    fr = {}
    shapes = [[(12, 3), (17, 11), (18, 17), (6, 17), (7, 10), (10, 8)], [(10, 5), (13, 8), (15, 4), (18, 12), (17, 17), (6, 17), (6, 11)],
              [(13, 2), (15, 9), (18, 13), (18, 17), (6, 17), (8, 9), (9, 11)], [(11, 5), (16, 9), (18, 14), (17, 17), (6, 17), (6, 8), (9, 10)]]
    for n, s in enumerate(shapes):
        g = Grid(24, 24)
        g.poly(s, "w")
        mid = lambda k: [(12 + (x - 12) * k, 17 + (y - 17) * k) for x, y in s]
        g.poly(mid(.72), "z"); g.poly(mid(.48), "A"); g.poly(mid(.26), "B")
        g.line(4, 20, 18, 16, "g", 2); g.line(5, 16, 18, 20, "h", 2); g.rect(4, 16, 2, 2, "j"); g.rect(18, 20, 2, 2, "j")
        for x, y in ((2, 18), (6, 21), (11, 21), (16, 21), (20, 18)):
            g.rect(x, y, 3, 2, "n"); g.rect(x, y, 2, 1, "o")
        fr[str(n)] = g
    return spec("campfire", fr, (12, 23), {"burn": {"frames": list(fr), "duration_ms": 120, "loop": True}})


def log():
    g = Grid(28, 14)
    g.rect(4, 3, 21, 9, "h"); g.rect(4, 3, 21, 2, "i"); g.rect(4, 9, 21, 3, "g"); g.ellipse(5, 7.5, 4, 5, "j"); g.ellipse(5, 7.5, 2.5, 3, "i"); g.px(4, 7, "g"); g.px(5, 7, "g")
    g.rect(12, 6, 5, 1, "g"); g.rect(19, 7, 4, 1, "g"); g.rect(14, 2, 6, 2, "c")
    return spec("log", {"a": g}, (14, 13))


def fountain():
    fr = {}
    for n in range(4):
        g = Grid(56, 48)
        g.ellipse(28, 34, 26.5, 12.5, "m"); g.ellipse(28, 31, 26.5, 12.5, "n"); g.ellipse(27.5, 30.5, 25, 11.5, "o")
        for x in range(6, 50, 8):
            for y in range(36, 46):
                if g.get(x, y) in "mn":
                    g.px(x, y, "l")
        g.ellipse(28, 31, 22, 9.5, "N"); g.ellipse(28, 32, 21, 8.5, "O")
        r = 8 + n * 3
        for k in range(120):
            a = k / 120 * math.tau
            x, y = 28 + r * math.cos(a), 32 + r * .42 * math.sin(a)
            if (k + n * 5) % 15 < 10 and g.get(int(x), int(y)) == "O":
                g.px(int(x), int(y), "P")
        g.rect(25, 17, 6, 15, "n"); g.rect(25, 17, 2, 15, "p"); g.rect(29, 17, 2, 15, "m"); g.ellipse(28, 31, 6, 2.5, "m")
        g.ellipse(28, 18, 11, 4.5, "n"); g.ellipse(27.5, 17, 11, 4, "p"); g.ellipse(28, 17, 9, 2.8, "O"); g.rect(27, 10, 3, 7, "o")
        fr[str(n)] = g
    return spec("fountain", fr, (28, 47), {"flow": {"frames": list(fr), "duration_ms": 130, "loop": True}})


def mosaic():
    """Flat stone rings in the plaza, around the fountain."""
    g = Grid(124, 76)
    cx, cy = 62, 38
    for x, y in g.cells(lambda x, y: ((x - cx) / 60) ** 2 + ((y - cy) / 36) ** 2 <= 1):
        r = math.hypot((x + .5 - cx) / 60, (y + .5 - cy) / 36); a = math.atan2((y + .5 - cy) / 36, (x + .5 - cx) / 60)
        for r0, r1, n, tone in ((.90, 1.01, 40, "yz"), (.74, .885, 32, "LJ"), (.60, .725, 26, "op")):
            if r0 <= r < r1:
                k = (a / math.tau + .5) * n + (r0 * 7) % 1
                if k % 1 > .1:
                    q = int(k)
                    g.px(x, y, {"yz": "ihi"[q % 3], "LJ": "LJL"[q * 5 % 3], "op": "opo"[q * 7 % 3]}[tone])
    return spec("mosaic", {"a": g}, (62, 75), outline=False)


def jet():
    fr = {}
    for n in range(4):
        g = Grid(56, 48)
        for k in range(8):                       # jet and falling water
            t = ((k + n / 4) % 8) / 8
            for s in (-1, 1):
                x = 28 + s * (1 + 11 * t); y = 9 - 22 * t * (1 - t) * 1.1 + 22 * max(0, t - .5) ** 1.4 * 2.2
                g.rect(int(x), int(max(1, y)), 1, 2, "Q" if (k + n) % 2 else "P")
        g.rect(27, 6 - n % 2, 2, 5, "Q"); g.px(27, 5 - n % 2, "W")
        fr[str(n)] = g
    return spec("jet", fr, (28, 47), {"flow": {"frames": list(fr), "duration_ms": 130, "loop": True}}, outline=False)


def bridge(vertical):
    if vertical:
        g = Grid(46, 62)
        g.fill(g.cells(lambda x, y: 6 <= x < 40 and 1 <= y < 61), planks(("g", "h", "i"), 6))
        for x in (3, 39):
            g.rect(x, 1, 4, 60, "h"); g.rect(x, 1, 1, 60, "j"); g.rect(x + 3, 1, 1, 60, "f")
            for y in (1, 28, 55):
                g.rect(x - 1, y, 6, 6, "i"); g.rect(x - 1, y, 6, 1, "j"); g.rect(x - 1, y + 4, 6, 2, "g")
        return spec("bridgev", {"a": g}, (23, 61))
    g = Grid(78, 46)
    g.fill(g.cells(lambda x, y: 1 <= x < 77 and 8 <= y < 41), planks(("g", "h", "i"), 6, True))
    g.rect(1, 40, 76, 3, "f")
    for y in (4, 35):
        g.rect(1, y, 76, 4, "h"); g.rect(1, y, 76, 1, "j"); g.rect(1, y + 3, 76, 1, "f")
        for x in (1, 24, 48, 71):
            g.rect(x, y - 3, 6, 10, "i"); g.rect(x, y - 3, 6, 1, "j"); g.rect(x + 4, y - 2, 2, 9, "g")
    return spec("bridgeh", {"a": g}, (39, 45))


def pier():
    g = Grid(40, 72)
    g.fill(g.cells(lambda x, y: 4 <= x < 36 and 1 <= y < 64), planks(("g", "h", "i"), 6))
    g.rect(4, 64, 32, 3, "f")
    for x in (2, 33):
        for y in (4, 30, 56):
            g.rect(x, y, 5, 12, "h"); g.rect(x, y, 5, 3, "j"); g.rect(x + 3, y + 3, 2, 9, "g")
    return spec("pier", {"a": g}, (20, 67))


def boat():
    g = Grid(54, 60)
    g.rect(26, 3, 3, 42, "h"); g.rect(26, 3, 1, 42, "i")
    g.poly([(30, 6), (49, 36), (30, 36)], lambda x, y: "W" if x < 35 else "M"); g.poly([(25, 11), (25, 36), (10, 36)], "x"); g.poly([(25, 24), (25, 36), (18, 36)], "w")
    g.rect(30, 28, 16, 3, "w")
    g.poly([(3, 42), (51, 42), (45, 56), (11, 56)], planks(("g", "h", "i"), 5)); g.rect(3, 41, 49, 3, "j"); g.rect(3, 43, 49, 1, "h"); g.rect(12, 53, 32, 4, "f")
    return spec("boat", {"a": g}, (27, 58))


def parasol():
    g = Grid(38, 38)
    g.rect(18, 14, 2, 22, "L"); g.rect(19, 14, 1, 22, "J")
    for x, y in g.cells(lambda x, y: ((x - 19) / 17.5) ** 2 + ((y - 17) / 15) ** 2 <= 1 and y < 18):
        u = (x + .5 - 19) / max(1, 17.5 * math.sqrt(max(0, 1 - ((y + .5 - 17) / 15) ** 2)))
        k = int((math.asin(max(-1, min(1, u))) / math.pi + .5) * 7)
        g.px(x, y, ("w" if k < 5 else "v") if k % 2 == 0 else ("W" if k < 4 else "L"))
    return spec("parasol", {"a": g}, (19, 37))


def small():
    out = []
    g = Grid(18, 11); g.ellipse(9, 6, 7.5, 4.5, "a"); g.ellipse(8.5, 5.5, 7, 4, "c"); g.ellipse(7, 4.5, 4, 2, "d"); g.poly([(9, 6), (17, 3), (17, 7)], "."); g.stamp(4, 1, [".V.", "VWV", "UVU"])
    out.append(spec("lily", {"a": g}, (9, 10), outline=False))
    g = Grid(18, 28)
    for x, h in ((3, 16), (6, 23), (9, 19), (12, 25), (15, 14)):
        g.rect(x, 27 - h, 1, h, "b" if x % 2 else "c"); g.rect(x - 1 + x % 2, 27 - h, 2, 5, "g"); g.px(x - 1 + x % 2, 27 - h, "h")
    out.append(spec("reeds", {"a": g}, (9, 27), outline=False))
    g = Grid(12, 12); g.stamp(1, 1, ["....z.....", "...zAz....", "zzzAAAzzz.", ".zAABAAz..", "..zAAAz...", ".zAzzAAz..", ".zz...zz.."]); out.append(spec("starfish", {"a": g}, (6, 9)))
    g = Grid(12, 11); g.stamp(1, 1, ["...VVV....", ".VWVWVV...", "VVWVWVVU..", "VWVVWVVU..", ".VVVVVU...", "..UUUU...."]); out.append(spec("shell", {"a": g}, (5, 8)))
    fr = {}
    for n in range(2):                            # duck
        g = Grid(20, 16)
        g.ellipse(8, 10, 6.5, 4, "W"); g.ellipse(9, 11, 5, 2.6, "L"); g.rect(2, 7 - n, 3, 2, "W"); g.ellipse(14, 5.5, 3, 3, "D"); g.px(15, 5, "k"); g.rect(17, 6, 2, 1, "z"); g.rect(12, 8, 3, 2, "W")
        fr[str(n)] = g
    out.append(spec("duck", fr, (9, 15), {"swim": {"frames": ["0", "1"], "duration_ms": 420, "loop": True}}))
    fr = {}
    for n in range(3):                            # sitting cat, tail flick
        g = Grid(22, 24)
        g.ellipse(9, 16, 5.5, 6.5, "z"); g.rect(5, 19, 9, 3, "z"); g.rect(11, 13, 3, 9, "y"); g.ellipse(9, 7.5, 5.5, 4.8, "z")
        g.rect(4, 2, 2, 3, "z"); g.rect(12, 2, 2, 3, "z"); g.px(5, 3, "V"); g.px(12, 3, "V"); g.rect(6, 7, 1, 2, "k"); g.rect(11, 7, 1, 2, "k"); g.rect(8, 9, 2, 1, "U")
        g.rect(7, 14, 4, 5, "M"); g.rect(6, 20, 2, 2, "M"); g.rect(10, 20, 2, 2, "M")
        for x, y in ((7, 4), (9, 4), (11, 4)): g.rect(x - 1, y, 1, 2, "y")
        for x, y in ([(14, 20), (15, 20), (16, 19), (17, 18), (17, 17)], [(14, 20), (15, 20), (16, 19), (16, 18), (15, 16), (16, 17)], [(14, 20), (15, 20), (16, 20), (17, 20), (18, 19)])[n]:
            g.rect(x, y, 2, 2, "y")
        fr[str(n)] = g
    out.append(spec("cat", fr, (9, 23), {"sit": {"frames": ["0", "1", "2", "1"], "duration_ms": 260, "loop": True}}))
    fr = {}
    for n in range(2):                            # gull
        g = Grid(24, 14)
        for s in (-1, 1):
            for k in range(9):
                y = 6 - (round(4 * math.sin(k / 9 * 2.2)) if n == 0 else -round(k * .45))
                g.rect(12 + s * (k + 1) - (s < 0), y, 1, 2, "W" if k < 6 else "m")
        g.ellipse(12, 7, 2.5, 3, "W"); g.rect(11, 9, 2, 2, "o"); g.px(12, 11, "z")
        fr[str(n)] = g
    out.append(spec("gull", fr, (12, 13), {"fly": {"frames": ["0", "1"], "duration_ms": 260, "loop": True}}))
    fr = {}
    for v, c in (("w", "VW"), ("y", "AB")):       # butterflies
        for n in range(2):
            g = Grid(9, 8)
            g.stamp(1, 1, ["1.k.1", "12k21", ".1k1.", "12k21"] if n == 0 else [".1k1.", ".2k2.", ".1k1.", ".1k1."])
            g.g = [[c[0] if x == "1" else c[1] if x == "2" else x for x in r] for r in g.g]
            fr[v + str(n)] = g
    out.append(spec("butterfly", fr, (3, 6), {"w": {"frames": ["w0", "w1"], "duration_ms": 130, "loop": True}}, outline=False))
    fr = {}
    for n in range(4):                            # pennant
        g = Grid(26, 32)
        g.rect(2, 2, 2, 28, "g"); g.px(2, 2, "A"); g.px(3, 2, "A"); g.rect(2, 1, 2, 1, "A")
        for x in range(18):
            y = 3 + round(1.6 * math.sin(x / 18 * 5 - n * math.pi / 2) * (x / 14))
            h = 10 - (abs(x - 17) < 4) * 0
            for j in range(h):
                if x > 13 and abs(j - 4.5) < (x - 13): continue
                g.px(4 + x, y + j, ("x" if j < 2 else "w") if math.cos(x / 18 * 5 - n * math.pi / 2) > -.2 else "v")
            if 5 <= x <= 9: g.rect(4 + x, y + 3, 1, 4, "A" if x != 9 else "z")
        fr[str(n)] = g
    out.append(spec("flag", fr, (3, 30), {"wave": {"frames": list(fr), "duration_ms": 140, "loop": True}}))
    return out


ALL = [oak(), oak(False), blossom(), pine(), palm(), bush(False), bush(True), flowers("fpink", "UV"), flowers("fgold", "AB"), flowers("fblue", "PQ"),
       tuft("tuft", True), tuft("tuftlet", False), rock(True), rock(False), bench(), lamp(), signpost(), barrel(), crate(), crate(True), fence(), podium(),
       cards(), books(), tent(), campfire(), log(), fountain(), mosaic(), jet(), bridge(False), bridge(True), pier(), boat(), parasol(), *small()]
if __name__ == "__main__":
    for s in ALL:
        save(sys.argv[1], s)
    print(" ".join(s["name"] for s in ALL))
