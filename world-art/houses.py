"""One landmark per project shown on the portfolio site. Anchor = bottom centre of the front wall."""
import math, sys
from draw import Grid, spec, save, shingles, planks, bricks, SHADE


def door(g, x, y, w, h, ramp, arch=True, frame="g"):
    d, m, l = ramp
    if arch:
        g.ellipse(x + w / 2, y + w / 2, w / 2 + 2, w / 2 + 2, frame)
        g.rect(x - 2, y + w // 2, w + 4, h - w // 2, frame)
        g.ellipse(x + w / 2, y + w / 2, w / 2, w / 2, m)
        g.rect(x, y + w // 2, w, h - w // 2, m)
    else:
        g.rect(x - 2, y - 2, w + 4, h + 2, frame)
        g.rect(x, y, w, h, m)
    for i in range(x + 3, x + w - 1, 4):
        for j in range(y, y + h):
            if g.get(i, j) == m:
                g.px(i, j, d)
    for j in range(y + 1, y + h):
        if g.get(x, j) == m:
            g.px(x, j, l)
    g.rect(x + w - 4, y + h // 2 + 1, 2, 2, "A")


def window(g, x, y, w, h, frame="i", glass="OPQ", sill="g"):
    g.rect(x - 2, y - 2, w + 4, h + 4, frame)
    g.rect(x - 2, y + h + 2, w + 4, 1, sill)
    g.rect(x, y, w, h, glass[0])
    for k in range(w + h):                    # diagonal glint
        for t in range(3):
            i, j = x + k + t - h // 2 + 1, y + h - 1 - k
            if x <= i < x + w and y <= j < y + h:
                g.px(i, j, glass[1] if t else glass[2])
    g.rect(x + w // 2, y, 1, h, frame)
    g.rect(x, y + h // 2, w, 1, frame)


def candle(g, x, y, w, h, wick, ramp):
    """A candlestick from a price chart, built as a tower."""
    d, m, l, hi = ramp
    g.rect(x + w // 2 - 1, y - wick, 2, wick, d)
    g.rect(x + w // 2 - 1, y - wick, 1, wick, l)
    for i in range(w):
        f = i / w
        c = hi if .12 <= f < .28 else l if f < .4 else m if f < .75 else d
        g.rect(x + i, y, 1, h, c)
    g.rect(x + 1, y, w - 2, 1, hi)
    g.rect(x, y + 1, w, 1, l)


def barreplay():
    g = Grid(116, 108)
    b = 106
    # two candle towers
    candle(g, 6, 34, 18, b - 34, 20, ("C", "D", "E", "Q"))
    candle(g, 92, 50, 18, b - 50, 18, ("u", "v", "w", "x"))
    for x, y, lit in ((11, 48, "B"), (11, 66, "A"), (97, 66, "A")):
        g.rect(x, y, 7, 9, "q"); g.rect(x + 1, y + 1, 5, 7, lit); g.rect(x + 3, y + 1, 1, 7, "q"); g.rect(x + 1, y + 4, 5, 1, "q")
    # hall
    g.rect(24, 58, 68, b - 58, "s")
    g.fill(g.cells(lambda x, y: 24 <= x < 92 and 58 <= y < b), bricks(("r", "s", "t")))
    g.rect(24, 58, 68, 4, "q")                       # shadow under the screen
    g.rect(24, b - 5, 68, 5, "m"); g.rect(24, b - 5, 68, 1, "n")
    g.remap(84, 62, 8, b - 62, SHADE)
    # the chart screen; the page draws the candles into it (x 28..87, y 20..53)
    g.rect(22, 14, 72, 46, "l"); g.rect(22, 14, 72, 2, "n"); g.rect(22, 14, 2, 46, "m")
    g.rect(26, 18, 64, 38, "q")
    for y in (26, 34, 42):
        for x in range(28, 88, 3):
            g.px(x, y, "r")
    # play / pause sign over the door
    g.rect(44, 63, 28, 11, "k"); g.rect(45, 64, 26, 9, "l")
    for i in range(5):
        g.rect(49 + i, 65 + (i + 1) // 2, 1, 7 - 2 * ((i + 1) // 2), "E")
    g.rect(60, 65, 2, 7, "B"); g.rect(64, 65, 2, 7, "B")
    door(g, 49, 78, 18, b - 78, ("u", "v", "w"), arch=False, frame="l")
    g.rect(51, 81, 6, 9, "P"); g.rect(59, 81, 6, 9, "O"); g.rect(51, 81, 2, 4, "Q")
    window(g, 30, 76, 10, 12, "n", "zAB", "l"); window(g, 76, 76, 10, 12, "n", "zAB", "l")
    g.rect(44, b - 2, 28, 2, "o"); g.rect(44, b - 2, 28, 1, "p")
    return spec("barreplay", {"a": g}, (58, 107))


def sharewise():
    g = Grid(116, 112)
    b = 110
    # chimney
    g.rect(88, 22, 11, 30, "v"); g.fill(g.cells(lambda x, y: 88 <= x < 99 and 22 <= y < 52), bricks(("u", "v", "w"), False))
    g.rect(86, 19, 15, 4, "n"); g.rect(86, 19, 15, 1, "p"); g.rect(96, 23, 3, 29, "u")
    # walls
    wall = lambda x, y: "L" if (x * 5 + y * 3) % 37 < 2 else "M"
    g.fill(g.cells(lambda x, y: 16 <= x < 100 and 56 <= y < b), wall)
    g.rect(90, 58, 10, b - 58, "L")
    for x in (16, 97):
        g.rect(x, 58, 3, b - 58, "g"); g.rect(x, 58, 1, b - 58, "h")
    g.rect(16, b - 6, 84, 6, "m"); g.rect(16, b - 6, 84, 1, "o")
    for x in range(20, 98, 9):
        g.rect(x, b - 5, 1, 5, "l")
    # open book as the roof: cover, page edges, two curved pages
    cx = 58
    top = lambda u: 30 - 13 * math.sin(math.pi * min(1, u * 1.02)) ** .8 - 6 * u          # u: 0 spine .. 1 edge
    for x in range(4, 112):
        u = min(1, abs(x + .5 - cx) / 54)
        y0, y1 = round(top(u)), round(64 + 6 * (1 - u) - 6 * u)
        g.rect(x, y0 + 3, 1, y1 - y0 + 3, "G" if x < cx else "F")
        g.px(x, y1 + 5, "F"); g.px(x, y1 + 4, "H" if x < cx else "G")
        if u < .95:
            left = x < cx
            for k in range(3):
                g.px(x, y1 - k + 1, "J" if k % 2 == 0 else "L")
            for y in range(y0, y1 - 1):
                g.px(x, y, "W" if left and u > .25 else "M" if left or u > .3 else "L")
            g.px(x, y0, "W")
            if u < .09:
                for y in range(y0, y1 - 1):
                    g.px(x, y, "J" if u < .04 else "L")
            # lines of writing follow the page curve
            if .16 < u < .86:
                for n, off in enumerate((9, 14, 19, 24, 29)):
                    if not (n == 4 and u > (.55 if left else .7)) and not (not left and n < 3 and u < .5) and (x * 7 + n * 5) % 13 > 1:
                        g.rect(x, y0 + off, 1, 2 if n == 0 and left else 1, "H" if n == 0 and left else "n")
    # a small idea-bulb picture on the right page
    g.ellipse(73, 32, 6, 6, "A"); g.ellipse(71.5, 30.5, 2.5, 2.5, "B"); g.rect(71, 38, 5, 3, "n"); g.rect(71, 39, 5, 1, "m")
    # bookmark
    g.rect(cx + 24, 60, 6, 16, "w"); g.rect(cx + 28, 60, 2, 16, "v"); g.px(cx + 26, 75, "M"); g.px(cx + 27, 75, "M"); g.px(cx + 26, 74, "M")
    # shadow under the roof
    for x in range(19, 97):
        for y in range(62, 80):
            if g.get(x, y) in "LM" and g.get(x, y - 3) in "FGH":
                g.px(x, y, "J")
    door(g, 48, 80, 20, b - 80, ("F", "G", "H"))
    window(g, 26, 83, 13, 13, "h", "zAB"); window(g, 77, 83, 13, 13, "h", "zAB")
    for x in (24, 75):                                # flower boxes
        g.rect(x, 100, 17, 4, "h"); g.rect(x, 100, 17, 1, "i")
        for k in range(6):
            g.rect(x + 1 + k * 3, 98 - k % 2, 2, 2, "UVA"[k % 3]); g.px(x + k * 3, 99, "c")
    g.rect(44, b - 2, 28, 2, "o"); g.rect(44, b - 2, 28, 1, "p")
    return spec("sharewise", {"a": g}, (58, 111))


def taskflow():
    g = Grid(124, 108)
    b = 106
    # walls: timber frame
    g.fill(g.cells(lambda x, y: 14 <= x < 110 and 44 <= y < b), lambda x, y: "L" if (x * 3 + y * 7) % 41 < 3 else "M")
    # roof
    g.poly([(26, 14), (98, 14), (118, 50), (6, 50)], shingles(("N", "O", "P"), 5, 8, lambda x, y: x < 40 and y < 30))
    g.poly([(92, 14), (98, 14), (118, 50), (104, 50)], shingles(("N", "N", "O"), 5, 8))
    g.rect(24, 12, 76, 4, "h"); g.rect(24, 12, 76, 1, "j"); g.rect(24, 15, 76, 1, "g")
    g.rect(5, 48, 114, 4, "h"); g.rect(5, 48, 114, 1, "i"); g.rect(5, 51, 114, 1, "f")
    g.rect(14, 52, 96, 5, "J")
    for x in (14, 34, 86, 106):
        g.rect(x, 52, 4, b - 52, "h"); g.rect(x, 52, 1, b - 52, "i"); g.rect(x + 3, 52, 1, b - 52, "g")
    # coin sign on the roof
    g.rect(60, 34, 4, 4, "g")
    g.ellipse(62, 24, 13, 13, "y"); g.ellipse(61.5, 23.5, 11.5, 11.5, "z"); g.ellipse(61, 23, 9.5, 9.5, "A"); g.ellipse(62, 24, 9, 9, "z")
    g.stamp(56, 18, ["....B.......", "...BBB......", "...BAA......", "BBBBAAAAAy..", ".BBAAAAAy...", "..BAAAAy....",
                     "..BAAAAy....", ".BAAyyAAy...", ".BAy..yAy...", ".Ay....yy..."])
    # striped awning over the market counter
    for x in range(18, 106):
        k = (x - 18) // 8
        drop = 74 + (1 if (x - 18) % 8 in (0, 7) else 3)
        for y in range(58, drop):
            f = "x" if k % 2 == 0 and y < 61 else "w" if k % 2 == 0 else "W" if y < 61 else "M"
            g.px(x, y, SHADE.get(f, f) if y > 70 else f)
    g.rect(18, 58, 88, 1, "g")
    # openings below the awning
    g.rect(20, 78, 28, 18, "f"); g.rect(76, 78, 28, 18, "f")
    # task board (left): three columns of notes
    g.rect(18, 77, 32, 22, "g"); g.rect(19, 78, 30, 20, "i")
    for x, col in ((21, "AAx"), (31, "PQ"), (41, "EEE")):
        for k, c in enumerate(col):
            g.rect(x, 80 + k * 6, 6, 4, c); g.rect(x, 83 + k * 6, 6, 1, SHADE.get(c, c)); g.px(x + 2, 80 + k * 6, "v")
    # reward shelf (right)
    g.rect(76, 77, 30, 22, "g"); g.rect(77, 78, 28, 20, "f"); g.rect(77, 87, 28, 2, "h")
    g.stamp(79, 80, [".AAA.", "BAAAz", ".AAz.", "..z..", ".yyy."])
    g.rect(87, 82, 5, 5, "v"); g.rect(89, 82, 1, 5, "A"); g.rect(87, 81, 5, 1, "x")
    g.ellipse(98, 84, 3, 3, "P"); g.px(97, 83, "Q")
    for k in range(5):
        g.rect(79 + k * 5, 94 - k % 2, 4, 4, "z"); g.rect(79 + k * 5, 94 - k % 2, 4, 1, "B")
    door(g, 53, 80, 18, b - 80, ("f", "g", "h"), arch=False, frame="i")
    g.rect(14, b - 5, 38, 5, "m"); g.rect(14, b - 5, 38, 1, "o"); g.rect(72, b - 5, 38, 5, "m"); g.rect(72, b - 5, 38, 1, "o")
    g.rect(48, b - 2, 28, 2, "o"); g.rect(48, b - 2, 28, 1, "p")
    return spec("taskflow", {"a": g}, (62, 107))


def timecamp():
    g = Grid(68, 134)
    b = 132
    g.fill(g.cells(lambda x, y: 14 <= x < 54 and 44 <= y < b), bricks(("m", "n", "o"), True))
    g.remap(44, 44, 10, b - 44, SHADE); g.rect(14, 44, 2, b - 44, "o")
    # plinth and band
    g.rect(10, b - 12, 48, 12, "m"); g.rect(10, b - 12, 48, 2, "o"); g.rect(48, b - 10, 10, 10, "l")
    g.rect(12, 86, 44, 4, "n"); g.rect(12, 86, 44, 1, "p"); g.rect(12, 89, 44, 1, "l")
    # roof
    g.poly([(34, 6), (62, 44), (6, 44)], shingles(("C", "D", "E"), 5, 7, lambda x, y: x < 28))
    g.poly([(34, 6), (62, 44), (44, 44)], shingles(("a", "C", "D"), 5, 7))
    g.rect(5, 42, 58, 4, "h"); g.rect(5, 42, 58, 1, "j"); g.rect(5, 45, 58, 1, "f"); g.rect(14, 46, 40, 3, "l")
    g.rect(33, 2, 2, 7, "y"); g.rect(33, 2, 1, 7, "A"); g.ellipse(34, 3, 2.5, 2.5, "A")
    # clock face; the page draws the hands (centre 34,67)
    g.ellipse(34, 67, 17, 17, "y"); g.ellipse(33.5, 66.5, 16, 16, "z"); g.ellipse(34, 67, 14, 14, "L"); g.ellipse(33.5, 66.5, 13, 13, "M")
    for k in range(12):
        a = k * math.pi / 6
        x, y = 34 + 11.5 * math.sin(a), 67 - 11.5 * math.cos(a)
        g.rect(math.floor(x - (.5 if k % 3 else 1)), math.floor(y - (.5 if k % 3 else 1)), *((1, 1) if k % 3 else (2, 2)), "l" if k % 3 == 0 else "n")
    door(g, 25, 100, 18, b - 100, ("f", "g", "h"), frame="l")
    g.rect(20, b - 2, 28, 2, "o"); g.rect(20, b - 2, 28, 1, "p")
    return spec("timecamp", {"a": g}, (34, 133))


if __name__ == "__main__":
    for s in (barreplay(), sharewise(), taskflow(), timecamp()):
        save(sys.argv[1], s)
