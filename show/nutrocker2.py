"""Nutrocker v2: bold shapes, black background, full-brightness colours only,
no 1-pixel details or dark gaps (the net shows dim colours as bright and
smears thin dark lines)."""
from lib import *

SK = (255, 120, 60)
SOLDIER = [
    " RRRRR ",
    " RRRRR ",
    " RRRRR ",
    "YYYYYYY",
    " SSSSS ",
    " SSSSS ",
    " WWWWW ",
    "RRRRRRR",
    "RRYYYRR",
    "RRRRRRR",
]
LEGS = {'A': [" BB    ", " BB BB "], 'B': ["    BB ", " BB BB "], 'S': [" BB BB ", " BB BB "]}


def soldier(f, x, legs='S', shades=False, dy=0):
    rows = SOLDIER + (LEGS[legs] if legs != 'S' else LEGS['S'])
    if legs == 'A':
        rows = SOLDIER + [" BB BB ", " BB    "]
    if legs == 'B':
        rows = SOLDIER + [" BB BB ", "    BB "]
    sprite(f, rows, x, dy, remap={'S': SK})
    if shades:
        for xx in range(x - 1, x + 8):
            put(f, xx, 4 + dy, K); put(f, xx, 5 + dy, K)


# Big head close-up, 13 wide x 12 tall
HEAD = [
    "  RRRRRRRRR  ",
    "  RRRRRRRRR  ",
    "  RRRRRRRRR  ",
    " YYYYYYYYYYY ",
    "  SSSSSSSSS  ",
    "  SCCSSSCCS  ",
    "  SSSSSSSSS  ",
]
JAW = ["  WWWWWWWWW  ", "  WWWWWWWWW  ", "   WWWWWWW   "]


def head(f, x, jaw_open=0, shades_row=None, glint=False, dy=0):
    sprite(f, HEAD, x, dy, remap={'S': SK, 'C': BLUE})
    # mustache row is part of the jaw block; jaw drops by jaw_open rows
    sprite(f, ["  WWWWWWWWW  "], x, 7 + dy)
    if jaw_open:
        sprite(f, ["   RRRRRRR   "], x, 8 + dy)   # open mouth = lit red, not a dark gap
        sprite(f, JAW, x, 9 + dy)
    else:
        sprite(f, JAW, x, 8 + dy)
    if shades_row is not None:
        for r in (0, 1):
            y = shades_row + r
            for xx in range(x, x + 13):
                if r == 1 and xx - x in (6,):
                    continue
                put(f, xx, y, K)
        if glint:
            put(f, x + 3, shades_row, WHITE); put(f, x + 4, shades_row, WHITE)


BIGNOTE = ["..YYY", "..Y..", "..Y..", "YYY..", "YYY.."]


def bignote(f, x, y, c):
    sprite(f, BIGNOTE, x, y, remap={'Y': c})


def march():
    out = []
    for t in range(N):
        f = blank()
        for x in (3, 16, 30):
            soldier(f, x, legs='A' if t % 2 == 0 else 'B')
        out.append(f)
    return out


def nut_crack():
    out = []
    X = 6
    nut_x = {0: 36, 1: 31, 2: 26}
    for t in range(N):
        f = blank()
        jo = 2 if t in (1, 2, 3, 7) else 0
        head(f, X, jaw_open=jo)
        if t in nut_x:
            for dx in (0, 1):
                for dy in (0, 1):
                    put(f, nut_x[t] + dx, 8 + dy, GOLD)
        if t == 3:
            for dx in (0, 1):
                put(f, X + 6 + dx, 9, GOLD)
        if t in (4, 5):
            r = 4 if t == 4 else 7
            for a in range(10):
                ang = a * math.pi / 5
                for rr in (r - 1, r):
                    put(f, X + 6 + rr * math.cos(ang) * 1.6, 8 + rr * math.sin(ang) * 0.7, GOLD if a % 2 else WHITE)
        out.append(f)
    return out


def deal_with_it():
    out = []
    X = 13
    rows = [None, 0, 1, 2, 3, 4, 5, 5, 5, 5]
    for t in range(N):
        f = blank()
        head(f, X)
        if rows[t] is not None:
            head(f, X, shades_row=rows[t], glint=t >= 7)
        out.append(f)
    return out


def head_bob():
    cols = [RED, GREEN, GOLD, BLUE, PAL['M']]
    out = []
    for t in range(N):
        f = blank()
        dy = t % 2
        head(f, 13, jaw_open=(2 if t % 4 == 1 else 0), shades_row=5 + dy, glint=(t % 4 == 0), dy=dy)
        # beat blocks on the sides, alternating
        c = cols[t % 5]
        side = range(0, 8) if t % 2 == 0 else range(32, 40)
        for x in side:
            for y in range(3, 9):
                put(f, x, y, c)
        out.append(f)
    return out


def keys(f, pressed, top=7):
    for k in range(8):
        c = pressed.get(k, WHITE)
        for x in range(k * 5, k * 5 + 5):
            for y in range(top, 12):
                put(f, x, y, c)


def boogie():
    left = [0, 1, 2, 1, 0, 1, 2, 3, 2, 1]
    right = [5, 6, 5, 7, 5, 6, 5, 7, 6, 7]
    out = []
    for t in range(N):
        f = blank()
        keys(f, {left[t]: RED, right[t]: GOLD})
        bignote(f, left[t] * 5 + 1, 1 - (t % 2), RED)
        bignote(f, right[t] * 5 + 1, 1 - ((t + 1) % 2), GOLD)
        out.append(f)
    return out


def glissando():
    out = []
    for t in range(N):
        f = blank()
        hot = {}
        for i in range(4):
            k = (t - i) % 10
            if k < 8:
                hot[k] = hsv(0.0 + i * 0.12) if i else WHITE
        keys(f, {k: (c if c != WHITE else GOLD) for k, c in hot.items()})
        k = t % 10
        if k < 8:
            for y in range(1, 6):
                for x in range(k * 5 + 1, k * 5 + 4):
                    put(f, x, y + (0 if y > 2 else 0), GOLD if y > 2 else WHITE)
        out.append(f)
    return out


def bouncing_notes():
    cols = [RED, GREEN, GOLD, BLUE, PAL['M'], WHITE]
    xs = [1, 8, 15, 22, 29, 35]
    out = []
    for t in range(N):
        f = blank()
        for i, x in enumerate(xs):
            ph = (t + i * 2) % 4
            y = [7, 4, 2, 4][ph]
            bignote(f, x, y, cols[i])
        out.append(f)
    return out


def piano_player():
    out = []
    left = [1, 2, 1, 2, 1, 3, 1, 2, 1, 3]
    right = [5, 6, 5, 6, 7, 6, 5, 6, 7, 6]
    for t in range(N):
        f = blank()
        # head only, rows 0-6 (hat, band, face with shades)
        sprite(f, HEAD, 13, 0, remap={'S': SK, 'C': BLUE})
        for xx in range(13, 26):
            put(f, xx, 5, K); put(f, xx, 6, K)
        put(f, 16, 5, WHITE) if t % 4 == 0 else None
        keys(f, {left[t]: RED, right[t]: GOLD}, top=8)
        out.append(f)
    return out


def guitar_moment():
    out = []
    for t in range(N):
        f = blank()
        soldier(f, 4, shades=True)
        # big guitar: body 7x5 gold, neck 2px thick diagonal, headstock
        body = [" YYYYY ", "YYYYYYY", "YYYYYYY", "YYYYYYY", " YYYYY "]
        sprite(f, body, 6, 7)
        for i in range(14):
            x, y = 13 + i, 8 - i * 0.5
            put(f, x, y, PAL['O']); put(f, x, y + 1, PAL['O'])
        for dx in (0, 1, 2):
            put(f, 27 + dx, 1, WHITE); put(f, 27 + dx, 2, WHITE)
        if t % 2 == 0:
            for a in range(6):
                ang = -math.pi / 2 + a * math.pi / 5
                put(f, 9 + 6 * math.cos(ang) * 1.3, 9 + 4 * math.sin(ang), WHITE)
        bignote(f, 31 + (t % 2), 6 - (t % 5), [RED, GREEN, BLUE, PAL['M'], CYAN][t % 5])
        out.append(f)
    return out


def flames(f, x0, x1, t, seed):
    r = random.Random(seed * 100 + t)
    for x in range(x0, x1, 2):
        h = r.randint(5, 12)
        for i in range(h):
            y = H - 1 - i
            fr = i / max(1, h - 1)
            c = (255, 220, 80) if fr < 0.3 else ((255, 90, 0) if fr < 0.65 else RED)
            put(f, x, y, c); put(f, x + 1, y, c)


def finale():
    out = []
    for t in range(N):
        f = blank()
        flames(f, 0, 8, t, 1)
        flames(f, 32, 40, t, 2)
        head(f, 13, jaw_open=2 if t % 2 else 0, shades_row=5, glint=t % 3 == 0)
        out.append(f)
    return out


SCENES = [
    ('N1_toy_soldier_march', (march(), 300)),
    ('N2_nut_crack', (nut_crack(), 200)),
    ('N3_deal_with_it_shades', (deal_with_it(), 220)),
    ('N4_shades_head_bob', (head_bob(), 170)),
    ('N5_boogie_keys', (boogie(), 170)),
    ('N6_piano_glissando', (glissando(), 90)),
    ('N7_bouncing_notes', (bouncing_notes(), 170)),
    ('N8_nutcracker_at_piano', (piano_player(), 170)),
    ('N9_guitar_moment', (guitar_moment(), 130)),
    ('N10_rock_finale', (finale(), 120)),
]


def calibration():
    fr = []
    f = blank()  # 1: border + center cross
    for x in range(W):
        put(f, x, 0, WHITE); put(f, x, 11, WHITE)
    for y in range(H):
        put(f, 0, y, WHITE); put(f, 39, y, WHITE)
    for x in range(17, 23):
        put(f, x, 5, RED); put(f, x, 6, RED)
    fr.append(f)
    f = blank()  # 2: 1-px stripes
    for x in range(0, W, 2):
        for y in range(H):
            put(f, x, y, WHITE)
    fr.append(f)
    f = blank()  # 3: 2-px stripes
    for x in range(W):
        if (x // 2) % 2 == 0:
            for y in range(H):
                put(f, x, y, WHITE)
    fr.append(f)
    f = blank()  # 4: corners + every 5th column marker
    for (x, y, c) in ((0, 0, RED), (39, 0, GREEN), (0, 11, BLUE), (39, 11, WHITE)):
        for dx in (0, 1):
            for dy in (0, 1):
                put(f, x + (dx if x == 0 else -dx), y + (dy if y == 0 else -dy), c)
    for x in range(4, W, 5):
        put(f, x, 5, GOLD); put(f, x, 6, GOLD)
    fr.append(f)
    return fr


if __name__ == '__main__':
    import shutil
    shutil.rmtree('out3', ignore_errors=True)
    save_show('nutrocker_v2', SCENES, outdir='out3')
    cal = calibration()
    a = [to_img(f, 10) for f in cal]
    a[0].save('out3/test_pattern_400x120.gif', save_all=True, append_images=a[1:], duration=2000, loop=0)
    b = [to_img(f, 1) for f in cal]
    b[0].save('out3/test_pattern_40x12.gif', save_all=True, append_images=b[1:], duration=2000, loop=0)
