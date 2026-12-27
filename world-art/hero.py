"""The little hero: 4 directions x 8 walk frames plus idle. The stance foot moves back a fixed number
of pixels per frame and the game advances frames by distance walked, so feet do not slide."""
import sys
from draw import Grid, spec, save

HEAD_F = [
    "....XXXXXX....",
    "..XXYYYXXXXX..",
    ".XXYYYXXXXXXX.",
    ".XYYXXXXXXXXX.",
    "XXYXXXXXXXXXXX",
    "XXXXXXTXXXTXXX",
    "XXTXXTTXTTTTXX",
    "XTTTTTTTTTTTTX",
    "STTkTTTTTTkTTS",
    "STTkTTTTTTkTTS",
    ".TxTTTTTTTTxT.",
    ".STTTTSSTTTTS.",
    "...SSTTTTSS...",
]
HEAD_B = [
    "....XXXXXX....",
    "..XXYYYXXXXX..",
    ".XXYYYYXXXXXX.",
    ".XYYYXXXXXXXX.",
    "XXYYXXXXXXXXXX",
    "XXYXXXXXXXXXXX",
    "XXXXXXXXXXXXXX",
    "XXXXXXXXXXXXXX",
    "SXXXXXXXXXXXXS",
    "SXXXXXXXXXXXXS",
    ".XXXXXXXXXXXX.",
    "..XXXXXXXXXX..",
    "...XSSSSSSX...",
]
HEAD_S = [  # looks right
    "...XXXXXXX....",
    "..XYYYXXXXXX..",
    ".XYYYXXXXXXXX.",
    ".XYYXXXXXXXXXX",
    "XXYXXXXXXXXXXX",
    "XXXXXXXXXXTXTX",
    "XXXXXXXXTTTTT.",
    "XXXXXSTTTTTTT.",
    "XXXXSRTTTTkTT.",
    ".XXXSSTTTTkTTT",
    ".XXXXTTTTxTTT.",
    "..XXSTTTTTTT..",
    "....SSSTTTT...",
]
TORSO_F = ["..PMMO..", "POOMMOON", "PzOOOOzN", "PzOOOOzN", "POOOOOON", "POOOOONN", "NOOOONNN"]
TORSO_B = ["..zzzy..", "PzzzzzyN", "PxwwwwvN", "PwwwwwvN", "PzAzzzyN", "PwwwwwvN", "Nuvvvvu N".replace(" ", "")[:8]]
TORSO_S = [".POOO..", "wzPOOON", "wvzPOON", "wwzOOON", "wwvOOON", "vwuOONN", ".uuNNNN"]

W, H, CX, BASE = 26, 36, 13, 34  # BASE: first row under the soles
BOB = [0, -1, -1, 0] * 2


def head_body(g, d, bob, phase, blink=False):
    top = BASE - 27 + bob
    ty = top + 12
    swing = [2, 1, 0, -1, -2, -1, 0, 1][phase] if phase is not None else 0
    if d == "side":
        # far arm first, then body, then the near arm over it (opposite to the near leg)
        ax = CX + 1 + (swing if phase is not None else 0)
        if phase is not None:
            g.line(CX + 1, ty + 2, ax + swing // 2, ty + 5, "N", 2)
            g.rect(ax + swing // 2, ty + 6, 2, 2, "S")
        g.stamp(CX - 4, ty, TORSO_S)
        nx = CX - 1 - swing
        g.line(CX - 1, ty + 2, nx - swing // 2, ty + 5, "P", 2)
        g.rect(nx - swing // 2, ty + 6, 2, 2, "T")
        g.stamp(CX - 7, top, HEAD_S)
        if blink:
            g.rect(CX + 3, top + 8, 1, 1, "T")
        return
    g.stamp(CX - 4, ty, TORSO_F if d == "down" else TORSO_B)
    up = [0, 0, -1, -1, -2, -1, -1, 0][phase] if phase is not None else 0
    up2 = [-2, -1, -1, 0, 0, 0, -1, -1][phase] if phase is not None else 0
    for x, dy, c in ((CX - 6, up, "P"), (CX + 4, up2, "N")):
        g.rect(x, ty + 2, 2, 4 + dy, c)
        g.rect(x, ty + 1, 2, 1, "P" if c == "P" else "O")
        g.rect(x, ty + 6 + dy, 2, 2, "T" if c == "P" else "S")
    g.stamp(CX - 7, top, HEAD_F if d == "down" else HEAD_B)
    if blink and d != "up":
        for x in (CX - 4, CX + 3):
            g.rect(x, top + 8, 1, 1, "T")


def legs_side(g, phase, bob):
    if phase is None:
        shoe(g, CX - 1, 0, True); g.rect(CX - 1, BASE - 8, 4, 5, "r")
        shoe(g, CX - 3, 0, False); g.rect(CX - 3, BASE - 8, 4, 5, "s"); return
    # x of the foot for each phase: 3 px back per frame on the ground, then a lifted swing forward
    path = [(5, 0), (2, 0), (-1, 0), (-4, 0), (-6, 2), (-3, 3), (1, 3), (4, 1)]
    for near, ph in ((False, (phase + 4) % 8), (True, phase)):
        fx, lift = path[ph]
        ax, ay = CX - 2 + fx, BASE - 3 - lift
        hx, hy = CX - 2 + (0 if near else 1), BASE - 9 + max(bob, -1)
        c = "s" if near else "q"
        knee = (1 if ph >= 4 else 0) + (1 if ph in (5, 6) else 0)
        mx, my = round((hx + ax) / 2) + knee, round((hy + ay) / 2)
        g.line(hx, hy, mx, my, c, 3)
        g.line(mx, my, ax, ay - 1, c, 3)
        shoe(g, ax, lift, not near, toe=ph == 0, heel=ph in (3, 4))


def shoe(g, x, lift, far, toe=False, heel=False):
    y = BASE - 3 - lift
    a, b = ("v", "u") if far else ("w", "v")
    g.rect(x, y, 4, 2, a)
    g.rect(x + 3, y + 1, 2, 1, a)
    g.rect(x, y + 2, 5, 1, "J" if far else "M")
    if heel:
        g.rect(x, y, 3, 1, a)
        g.px(x, y + 2, ".")


def legs_front(g, d, phase):
    """Forward is down the screen for `down` and up for `up`. The planted foot moves 2 px per frame."""
    stance, swing = [1, -1, -3, -5], [-5, -4, -2, 0]
    path = [(o, 0) for o in stance] + [(o, 1) for o in swing]
    if d == "up":
        path = [(o, 0) for o in stance[::-1]] + [(o, 1) for o in (0, -2, -4, -5)]
    for i, x in enumerate((CX - 4, CX + 1)):
        off, air = path[(phase + 4 * i) % 8] if phase is not None else (0, 0)
        sole, hip = BASE - 1 + off, BASE - 9
        g.rect(x, hip, 3, max(1, sole - 2 - hip), "s" if not air else "r")
        g.rect(x + 2, hip, 1, max(1, sole - 2 - hip), "r")
        g.rect(x, sole - 2, 3, 2, "w" if not air else "v")
        g.px(x + 2, sole - 1, "v" if not air else "u")
        g.rect(x, sole, 3, 1, "M" if d == "down" and not air else "J")


def build():
    frames = {}
    for d in ("down", "up", "right"):
        side = d == "right"
        for f in range(8):
            g = Grid(W, H)
            (legs_side(g, f, BOB[f]) if side else legs_front(g, d, f))
            head_body(g, "side" if side else d, BOB[f], f)
            frames[f"{d}-{f}"] = g
        for n, bob, blink in (("idle0", 0, False), ("idle1", 1, False), ("blink", 0, True)):
            g = Grid(W, H)
            (legs_side(g, None, 0) if side else legs_front(g, d, None))
            head_body(g, "side" if side else d, bob, None, blink)
            frames[f"{d}-{n}"] = g
    clips = {f"walk_{d}": {"frames": [f"{d}-{f}" for f in range(8)], "duration_ms": 45, "loop": True}
             for d in ("down", "up", "right")}
    return spec("hero", frames, (CX, BASE + 1), clips)


if __name__ == "__main__":
    save(sys.argv[1], build())
