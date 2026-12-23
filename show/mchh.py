"""Merry Christmas, Happy Holidays (NSYNC): a 90s pop party show built on the hook (MERRY / XMAS / HAPPY / HOLIDAYS
words on the beat) and the lyric moments (night sky, kids and gifts under the tree, lights filling floor to ceiling,
blessings from above, school's out, love in the air, the world by your side). Real-net rules: few big objects, lit
lines on black, gaps >= 2 px. Generic imagery only."""
from xmas2 import *
from thin import thin_text
import fancy as fl

note, sparkle = fl.note, fl.sparkle
HOOK = ["MERRY", "XMAS", "HAPPY", "HOLIDAYS"]


def sc_intro_twinkle(t):
    """'Mmm...': stars twinkling on, more each beat."""
    f = blank()
    r = random.Random(4)
    pts = [(r.randrange(1, W - 1), r.randrange(1, H - 1)) for _ in range(14)]
    for k, (x, y) in enumerate(pts[:3 + t]):
        if (k + t) % 3:
            put(f, x, y, [WHITE, GOLD, CYAN][k % 3])
        else:
            sparkle(f, x, y, WHITE)
    return f


def sc_hook_words(t):
    """The hook: MERRY / XMAS / HAPPY / HOLIDAYS on the beat, colours swapping, sparkles in the corners."""
    f = blank()
    thin_text(f, HOOK[t % 4], 2, swap=(t // 4) % 2)
    if t % 2:
        for k, (x, y) in enumerate(((1, 1), (38, 10), (38, 1), (1, 10))):
            put(f, x, y, [GOLD, WHITE][k % 2])
    return f


def sc_chant(t):
    """'Let me hear you': the hook words cut out of big flashes of colour."""
    txt = blank(); thin_text(txt, HOOK[t % 4], 2)
    if t % 2 == 0:
        bg = [RED, GREEN, GOLD, MAG, CYAN][(t // 2) % 5]
        return [[K if txt[y][x] != K else bg for x in range(W)] for y in range(H)]
    return txt


def sc_night_sky(t):
    """'Waiting all year for this night': a crescent moon and twinkling stars."""
    f = blank()
    for y in range(H):
        for x in range(W):
            if math.hypot((x - 31) / 1.6, y - 4.5) <= 4.2 and math.hypot((x - 33.2) / 1.6, y - 3.6) > 3.6:
                f[y][x] = (255, 235, 150)
    r = random.Random(8)
    for k in range(10):
        x, y = r.randrange(0, 24), r.randrange(0, H)
        if (k + t) % 3:
            put(f, x, y, WHITE)
        elif k % 2:
            sparkle(f, x, y, GOLD)
    return f


KID = [" SS ", " SS ", "XXXX", "XXXX", " XX ", " B B"]
KID_UP = ["S  S", "XSSX", "XXXX", "XXXX", " XX ", " B B"]


def sc_kids(t):
    """'...all the kids will see': kids jumping with excitement, arms up on the beat."""
    f = blank()
    for k, (x, c) in enumerate(((5, RED), (14, GREEN), (23, MAG), (32, CYAN))):
        up = (t + k) % 2 == 0
        spr(f, KID_UP if up else KID, x, (4 if up else 6), X=c)
    for k, (x, y) in enumerate(((10, 2), (28, 2))):
        if t % 2:
            sparkle(f, x, y, GOLD)
    return f


def sc_tree_gifts(t):
    """'...the gifts under the tree': a lit tree with presents piled around it."""
    f = blank()
    tree(f, 14, t=t)
    for x, c in ((1, RED), (7, MAG), (27, GREEN), (33, BLUE)):
        present(f, x, 5 + (1 if (t + x) % 4 == 0 else 0), c)
    return f


def sc_floor_ceiling(t):
    """'...feel the love from the floor to the ceiling': lights filling up from the floor to the top."""
    f = blank()
    n = min(H, 1 + t + t // 2)
    for y in range(H - n, H):
        for x in range((y % 2) * 2, W, 4):
            put(f, x, y, LIGHT_COLS[(x // 4 + y + t) % len(LIGHT_COLS)])
            put(f, x + 1, y, LIGHT_COLS[(x // 4 + y + t) % len(LIGHT_COLS)])
    return f


TIME_WORDS = ["XMAS", "TIME", "IS", "HERE"]


def sc_time_words(t):
    """'Christmas time is here': XMAS / TIME / IS / HERE."""
    f = blank()
    thin_text(f, TIME_WORDS[t % 4], 2, swap=t % 2)
    return f


def star_sends_love(i):
    """'Blessings from above, God sends you His love': a star shines at the top and a heart floats down from it."""
    f = blank()
    spr(f, [" Y ", "YYY", " Y "], 18, 0, Y=[GOLD, WHITE][i % 2])
    for k, (dx, dy) in enumerate(((-3, 0), (3, 0), (-2, 2), (2, 2))):
        if (i + k) % 2 == 0:
            put(f, 19 + dx, 1 + dy, (255, 235, 140))
    if i >= 3:
        y = min(5, (i - 3) * 1.0 + 1)
        spr(f, fl.HEART, 16, 2 + y * 0.6 if i < 8 else 5, X=RED)
    if i >= 8:
        for k, (x, y) in enumerate(((10, 5), (29, 5), (12, 10), (27, 10))):
            if (k + i) % 2 == 0:
                sparkle(f, x, y, [GOLD, WHITE][k % 2])
    return f


STAR_LOVE_SECS = [0.58] * 12 + [3.0]

BUS = ["  YYYYYYYYYYYYYYYYYY  ",
       " YY  YY  YY  YY  YYYY ",
       " YY  YY  YY  YY  YYYYY",
       " YYYYYYYYYYYYYYYYYYYYY",
       " YYYYYYYYYYYYYYYYYYYYR",
       "   WW          WW     "]


def sc_school_bus(t):
    """'...cuz school's out': a yellow school bus rolling across, kids waving out the windows."""
    f = blank()
    x = -22 + (t * 6) % 64
    spr(f, BUS, x, 4)
    for k, wx in enumerate((3, 7, 11, 15)):
        if (t + k) % 2 == 0:
            put(f, x + wx, 5, SK); put(f, x + wx + 1, 5, SK)
    return f


def sc_love_air(t):
    """'...love is in the air': hearts floating up."""
    f = blank()
    for k in range(5):
        p = (t + k * 2) % 10
        y = 11 - p * 1.4
        if k % 2 == 0:
            spr(f, fl.HEART, 2 + k * 8, y, X=[RED, MAG, (255, 60, 140)][k % 3])
        else:
            spr(f, fl.HEART_S, 3 + k * 8, y, X=[(255, 60, 140), RED][k % 2])
    return f


def sc_globe(t):
    """'...see the world right by your side': a spinning globe (blue with green land sliding round)."""
    f = blank()
    cx, cy, R = 19.5, 5.5, 5.4
    for y in range(H):
        for x in range(W):
            dx, dy = (x - cx) / 1.7, y - cy
            d = math.hypot(dx, dy)
            if d <= R:
                lon = math.asin(max(-1, min(1, dx / math.sqrt(max(0.01, R * R - dy * dy))))) + t * 0.6
                land = math.sin(lon * 2) + 0.6 * math.cos(dy * 0.9 + lon) > 0.4
                f[y][x] = GREEN if land else BLUE
                if R - d < 0.7:
                    f[y][x] = WHITE
    return f


def finale(i):
    """Last hook: MERRY XMAS / HAPPY HOLIDAYS in flashes of colour, then dark."""
    f = blank()
    if i < 8:
        txt = blank(); thin_text(txt, HOOK[i % 4], 2)
        if i % 2 == 0:
            bg = [RED, GREEN, GOLD, WHITE][(i // 2) % 4]
            f = [[K if txt[y][x] != K else bg for x in range(W)] for y in range(H)]
        else:
            f = txt
    return f


FINALE_SECS = [0.58] * 8 + [6.0]
