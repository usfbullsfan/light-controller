"""Sleigh Ride (The Ronettes): a horse-drawn sleigh ride through the snow (sleigh bells, the galloping horse, the
wonderland of snow, friends waving, rosy cheeks, two birds of a feather, the road ahead) with the ring-a-ling /
ding-dong bells on the backing vocals. Real-net rules: few big objects, lit lines on black, gaps >= 2 px."""
from xmas2 import *
import fancy as fl

note, sparkle = fl.note, fl.sparkle

HORSE = [["          WW ", "         WWWW", "WWWWWWWWWWW  ", "WWWWWWWWWW   ", " W  W  W  W  ", " W  W  W  W  "],
         ["          WW ", "         WWWW", "WWWWWWWWWWW  ", "WWWWWWWWWW   ", "  W W   W W  ", " W   W W   W "]]
SLEIGH = ["R        ", "RR       ", "RRRRRRRRR", " RRRRRRR ", "YYYYYYYYYY"]


def horse_sleigh(f, x, y, t):
    spr(f, SLEIGH, x, y + 2)
    for k in range(3):
        put(f, x + 10 + k * 1, y + 3, GOLD)                  # harness with bells
    spr(f, HORSE[t % 2], x + 12, y)


def sc_sleigh_ride(t):
    """A red sleigh pulled by a white horse, gliding across the snow, bells on the harness."""
    f = blank()
    for x in range(W):
        put(f, x, 11, WHITE)
    snow(f, t, n=5, seed=51)
    horse_sleigh(f, (t * 4) % 66 - 26, 4, t)
    return f


BELL_S = [" YY ", "YYYY", "YYYY", " YY "]


def sc_sleigh_bells(t):
    """'Just hear those sleigh bells jingling': a red strap of gold sleigh bells shaking on the beat."""
    f = blank()
    sag = lambda x: 2 + round(2 * math.sin(math.pi * x / W))
    for x in range(W):
        put(f, x, sag(x), RED)
    for k in range(6):
        x = 2 + k * 6 + [0, 1, 0, -1][(t + k) % 4]
        spr(f, BELL_S, x, sag(x) + 1)
        if (t + k) % 2 == 0:
            put(f, x + 1, sag(x) + 6, WHITE)
    return f


FRIEND = [" SS ", " SS ", "XXXX", "XXXX", " XX ", " BB "]
FRIEND_WAVE = ["S SS", "XSS ", "XXXX", " XXX", " XX ", " BB "]


def sc_friends(t):
    """'Outside the snow is falling and friends are calling yoo-hoo': friends in the snow, waving."""
    f = blank()
    for x in range(W):
        put(f, x, 11, WHITE)
    snow(f, t, n=9, seed=13)
    for k, (x, c) in enumerate(((8, RED), (18, GREEN), (28, BLUE))):
        spr(f, FRIEND_WAVE if (t + k) % 2 == 0 else FRIEND, x, 5, X=c)
    return f


def sc_together(t):
    """'...a sleigh ride together with you': the sleigh with hearts floating up from it."""
    f = blank()
    for x in range(W):
        put(f, x, 11, WHITE)
    horse_sleigh(f, 6, 4, t)
    for k in range(3):
        p = (t + k * 3) % 8
        spr(f, fl.HEART_S, 6 + k * 4, 3 - p * 0.5 if p < 6 else -9, X=[RED, MAG, RED][k])
    return f


GALLOP = [["           WW  ", "          WWWW ", " WWWWWWWWWWWW  ", "WWWWWWWWWWWW   ", "W W      W W   ", "W  W    W   W  "],
          ["           WW  ", "          WWWW ", " WWWWWWWWWWWW  ", "WWWWWWWWWWWW   ", " W  W   W  W   ", "  W  W W  W    "],
          ["            WW ", "           WWWW", " WWWWWWWWWWWW  ", "WWWWWWWWWWWW   ", "  WW     WW    ", "   W     W     "]]


def sc_giddyup(t):
    """'Giddy-yap, giddy-yap...': a big white horse galloping, mane flying, snow kicked up behind."""
    f = blank()
    spr(f, GALLOP[t % 3], 12, 3 - (t % 3 == 2))
    for k in range(3):
        put(f, 10 - k * 3 - (t % 2), 9 - k % 2, WHITE)
    for x in range(W):
        if (x + t * 3) % 4 == 0:
            put(f, x, 11, WHITE)
    return f


HAND_L = ["XXX   ", "XXXX  ", "XXXXXX", "XXXXXX", "XXXX  "]


def sc_holding_hands(t):
    """'...it's grand, just holding your hand': two mittened hands meeting in the middle, a heart above."""
    f = blank()
    gap = max(0, 4 - t)
    spr(f, HAND_L, 12 - gap, 5, X=RED)
    spr(f, [r[::-1] for r in HAND_L], 22 + gap, 5, X=GREEN)
    if gap == 0:
        spr(f, fl.HEART_S, 18, 0 + (t % 2), X=RED)
    return f


def sc_gliding_song(t):
    """'We're gliding along with a song': the sleigh gliding, notes trailing behind it."""
    f = sc_sleigh_ride(t)
    x = (t * 4) % 66 - 26
    for k in range(3):
        note(f, x - 6 - k * 6, 1 + (t + k) % 3, fl.NOTE_C[k])
    return f


FACE = [" SSSS ", "SSSSSS", "SKSSKS", "PSSSSP", "SSKKSS", " SSSS "]


def sc_rosy(t):
    """'Our cheeks are nice and rosy and comfy cozy are we': two round faces in hats and scarves, rosy cheeks glowing."""
    f = blank()
    for k, (x, hat) in enumerate(((10, RED), (24, GREEN))):
        spr(f, ["  XXXX  ", " XXXXXX "], x - 1, 0, X=hat)
        spr(f, FACE, x, 2, P=(255, 60, 140) if (t + k) % 2 else (255, 120, 170))
        block(f, x - 1, 8, 8, 2, [GREEN, RED][k])
    snow(f, t, n=4, seed=8)
    return f


BIRD = [" XX  ", "XXXXY", " XXX ", "  XX "]


def sc_two_birds(t):
    """'...snuggled up together like two birds of a feather': two little birds on a branch, cuddling, hearts popping."""
    f = blank()
    for x in range(6, 34):
        put(f, x, 8, (150, 90, 10))
    lean = 1 if t % 4 in (1, 2) else 0
    spr(f, BIRD, 14 + lean, 4, X=RED)
    spr(f, [r[::-1] for r in BIRD], 21 - lean, 4, X=CYAN)
    if lean:
        spr(f, fl.HEART_S, 18, 0, X=MAG)
    snow(f, t, n=4, seed=19)
    return f


def sc_road(t):
    """'Let's take that road before us and sing a chorus or two': a snowy road stretching into the distance, trees
    sliding past, notes floating up."""
    f = blank()
    for y in range(4, H):
        half = (y - 3) * 2.2
        put(f, 19.5 - half, y, WHITE); put(f, 19.5 + half, y, WHITE)
        if (y + t) % 3 == 0:
            put(f, 19.5, y, GOLD)
    for k in range(2):
        d = (t + k * 5) % 10
        y = 4 + d * 0.7
        for side in (-1, 1):
            x = 19.5 + side * (4 + d * 2)
            spr(f, ["  G  ", " GGG ", "GGGGG"], x - 2, y - 3, G=GREEN)
    note(f, 4, 1 + t % 2, RED); note(f, 31, 2 - t % 2, GOLD)
    return f


def finale(i):
    """Fade-out: the sleigh rides off toward the horizon, getting smaller, snow falling, then dark."""
    f = blank()
    snow(f, i, n=6, seed=61)
    if i < 6:
        horse_sleigh(f, 4 + i * 3, 4, i)
    elif i < 11:
        s = i - 6
        x = 24 + s * 2
        block(f, x, 7, max(1, 4 - s), 2, RED); block(f, x + 4 - s, 6, max(1, 3 - s // 2), 2, WHITE)
    elif i < 13:
        put(f, 36, 8, GOLD)
    else:
        f = blank()
    return f


FINALE_SECS = [0.65] * 6 + [1.0] * 5 + [1.2, 1.2, 4.0]


# ---------------------------------------------------------------------------------------------- Dec 23 review redo
from thin import thin_text


def horse_sleigh(f, x, y, t):
    """Sleigh with two riders (hats, faces) pulled by the white horse, bells on the harness."""
    spr(f, SLEIGH, x, y + 2)
    spr(f, ["RR GG", "SS SS"], x + 2, y, R=RED, G=GREEN)     # two riders sitting in the sleigh
    for k in range(3):
        put(f, x + 10 + k, y + 3, GOLD)
    spr(f, HORSE[t % 2], x + 12, y)


def sleigh_cross(n):
    """A full crossing (sleigh enters at the left, leaves at the right) spread over n frames."""
    def frame(i):
        f = blank()
        for x in range(W):
            put(f, x, 11, WHITE)
        snow(f, i, n=5, seed=51)
        horse_sleigh(f, -26 + i * 66 / (n - 1), 4, i)
        return f
    return frame


def sc_gliding2(i, n=13):
    f = sleigh_cross(n)(min(i, n - 1))
    x = -26 + min(i, n - 1) * 66 / (n - 1)
    for k in range(3):
        note(f, x - 6 - k * 6, 1 + (i + k) % 3, fl.NOTE_C[k])
    return f


BIG_FRIEND = ["  SS  ", "  SS  ", "XXXXXX", "XXXXXX", "XXXXXX", " XXXX ", " B  B ", " B  B "]
BIG_FRIEND_WAVE = ["S SS  ", "XSSS  ", "XXXXXX", " XXXXX", " XXXXX", " XXXX ", " B  B ", " B  B "]


def yoo_hoo(i):
    """'...friends are calling yoo-hoo': big friends waving in heavy snow, then YOO HOO."""
    f = blank()
    if i < 4:
        for x in range(W):
            put(f, x, 11, WHITE)
        for k, (x, c) in enumerate(((7, RED), (17, GREEN), (27, BLUE))):
            spr(f, BIG_FRIEND_WAVE if (i + k) % 2 == 0 else BIG_FRIEND, x, 3, X=c)
        snow(f, i, n=16, seed=13)
    else:
        thin_text(f, "YOO HOO", 2, swap=i % 2)
        snow(f, i, n=6, seed=13)
    return f


YOO_SECS = [0.65] * 4 + [0.65] * 4 + [2.0]


def sc_fireplace(t):
    """'...comfy cozy are we': a full-screen fireplace: brick surround, mantel with a lit garland, stockings hanging,
    candles, and a crackling fire."""
    f = blank()
    for y in range(3, H):                                    # brick surround
        for x in range(4, 36):
            if not (12 <= x <= 27 and y >= 6):
                f[y][x] = (170, 40, 20) if (x + (y % 2) * 2) % 4 else (120, 25, 10)
    for x in range(2, 38):                                   # mantel
        put(f, x, 3, WHITE)
    for x in range(2, 38):                                   # garland with lights on top of the mantel
        put(f, x, 2, GREEN)
        if (x + t) % 4 == 0:
            put(f, x, 2, LIGHT_COLS[(x // 4) % len(LIGHT_COLS)])
    for x in (8, 31):                                        # candles
        put(f, x, 1, WHITE); put(f, x, 0, [GOLD, ORG][(t + x) % 2])
    for x0, c in ((5, RED), (30, GREEN)):                    # stockings hanging off the mantel
        spr(f, ["WWWW ", " XXX ", " XXX ", " XXXX", "XXXXX"], x0, 4, X=c)
    r = random.Random(t)                                     # fire
    for x in range(13, 27):
        h = 2 + r.randrange(5)
        for k in range(h):
            fr = k / max(1, h - 1)
            put(f, x, 11 - k, (255, 230, 90) if fr < 0.3 else (ORG if fr < 0.7 else RED))
    for x in range(12, 28):
        put(f, x, 11, (150, 90, 10))                         # logs
    return f


BIG_BIRD = ["  XXX   ", " XXXXX  ", "XXXXXXYY", "XXXXXXX ", " XXXXX  ", "   XX   "]


def sc_two_birds2(t):
    """'...like two birds of a feather': two big birds on a branch, leaning in to cuddle, a heart between them."""
    f = blank()
    for x in range(2, 38):
        put(f, x, 9, (150, 90, 10))
    lean = 1 if t % 4 in (1, 2) else 0
    spr(f, BIG_BIRD, 10 + lean, 3, X=RED)
    spr(f, [r[::-1] for r in BIG_BIRD], 22 - lean, 3, X=CYAN)
    if lean:
        spr(f, fl.HEART_S, 18, 0, X=MAG)
    for x in (12, 14, 24, 26):
        put(f, x + lean * (1 if x < 20 else -1), 9, GOLD)   # feet
    return f


def finale2(i):
    """Fade-out: the sleigh rides off toward the horizon, smaller and smaller, then MERRY CHRISTMAS, then dark."""
    f = blank()
    snow(f, i, n=6, seed=61)
    if i < 6:
        horse_sleigh(f, 4 + i * 3, 4, i)
    elif i < 11:
        s = i - 6
        x = 24 + s * 2
        block(f, x, 7, max(1, 4 - s), 2, RED); block(f, x + 4 - s, 6, max(1, 3 - s // 2), 2, WHITE)
    elif i < 13:
        put(f, 36, 8, GOLD)
    elif i < 17:
        f = blank()
        thin_text(f, ["MERRY", "CHRISTMAS"][i % 2], 2, swap=i % 2)
    else:
        f = blank()
    return f


FINALE2_SECS = [0.65] * 6 + [1.0] * 5 + [1.0, 1.0] + [1.3] * 4 + [3.0]


def sc_fireplace2(t):
    """'...comfy cozy are we': full-screen fireplace: mantel with a lit garland and candles, stockings hanging at the
    sides, red brick pillars and lintel framing a crackling fire."""
    f = blank()
    for x in range(1, 39):
        put(f, x, 3, WHITE)                                  # mantel
        put(f, x, 2, GREEN)                                  # garland
        if (x + t) % 4 == 0:
            put(f, x, 2, LIGHT_COLS[(x // 4) % len(LIGHT_COLS)])
    for x in (12, 27):
        put(f, x, 1, WHITE); put(f, x, 0, [GOLD, ORG][(t + x) % 2])     # candles
    for x in range(9, 31):
        put(f, x, 4, RED)                                    # lintel
    for y in range(4, H):
        for x in (9, 10, 29, 30):
            put(f, x, y, RED)                                # pillars
    for x0, c in ((2, RED), (33, GREEN)):
        spr(f, ["WWWW ", " XXX ", " XXX ", " XXXX", "XXXXX"], x0, 4, X=c)   # stockings
    r = random.Random(t)
    for x in range(12, 28):
        h = 2 + r.randrange(5)
        for k in range(h):
            fr = k / max(1, h - 1)
            put(f, x, 10 - k, (255, 230, 90) if fr < 0.3 else (ORG if fr < 0.7 else RED))
        put(f, x, 11, (150, 90, 10))                         # logs
    return f


# ---- Dec 23 second review -------------------------------------------------------------------------------------
def sc_together2(t):
    """'...a sleigh ride together with you': the sleigh, hearts bobbing in the sky above the riders (not over them)."""
    f = blank()
    for x in range(W):
        put(f, x, 11, WHITE)
    horse_sleigh(f, 6, 5, t)
    for k, x in enumerate((5, 11, 30)):
        if (t + k) % 3 != 2:
            spr(f, fl.HEART_S, x, (t + k) % 2, X=[RED, MAG, RED][k])
    return f


TALL_BIRD = ["      XX  ",
             "     XXXYY",
             "     XXXX ",
             "    XXXX  ",
             "  XXXXXX  ",
             " XXXXXXX  ",
             "XXXXXXX   ",
             "XX XXX    ",
             "X   Y Y   ",
             "    Y Y   "]


def sc_two_birds3(t):
    """'...like two birds of a feather': two songbirds (head, beak, tail, legs) on a branch, leaning in, heart."""
    f = blank()
    for x in range(2, 38):
        put(f, x, 11, (150, 90, 10))
    lean = 1 if t % 4 in (1, 2) else 0
    spr(f, TALL_BIRD, 8 + lean, 1, X=RED, Y=GOLD)
    spr(f, [r[::-1] for r in TALL_BIRD], 22 - lean, 1, X=CYAN, Y=GOLD)
    if lean:
        spr(f, fl.HEART_S, 18, 0, X=MAG)
    return f


def finale3(i):
    f = finale2(i)
    if 13 <= i < 17:
        f = blank()
        thin_text(f, ["MERRY", "CHRISTMAS"][(i - 13) % 2], 2, swap=(i - 13) % 2)
    return f


RING_WORDS = ["RING", "A LING", "A LING", "A LING", "JING", "A LING"]


def ring_icons(icon_frames):
    """'Ring-a-ling-a-ling-a-ling-a-jing-a-ling': Christmas icons alternating with the ring-a-ling words."""
    out = []
    for k in range(12):
        if k % 2 == 0:
            out.append(icon_frames[(k // 2) % len(icon_frames)])
        else:
            f = blank()
            thin_text(f, RING_WORDS[(k // 2) % len(RING_WORDS)], 2, swap=(k // 2) % 2)
            out.append(f)
    return out


from thin import _width, T4


def tow_merry(n=16):
    """Finale: the sleigh drives in from the left towing MERRY on a rope; MERRY stops in the middle, the rope drops
    and the sleigh drives off the right edge."""
    tw = _width("MERRY", T4, 1)
    final = (W - tw) // 2
    rope = 3
    start = -(tw + rope + 26)
    end = W + 1 - (tw + rope)          # sleigh fully off the right edge
    frames = []
    for i in range(n):
        d = round(start + (end - start) * i / (n - 1))
        tx = min(d, final)
        f = blank()
        snow(f, i, n=4, seed=71)
        thin_text(f, "MERRY", 2, x0=tx)
        sx = d + tw + rope
        horse_sleigh(f, sx, 4, i)
        if tx == d:                    # still hitched: rope from the Y to the sleigh's back
            for x in range(tx + tw, sx):
                put(f, x, 7, GOLD)
        frames.append(f)
    return frames


def finale4():
    frames = tow_merry(16)
    secs = [0.5] * 16
    for k, w in enumerate(["MERRY", "CHRISTMAS", "MERRY", "CHRISTMAS"]):
        if k:
            f = blank(); thin_text(f, w, 2, swap=k % 2); frames.append(f); secs.append(1.3)
    secs[-4 + 0] = secs[-4]           # (keep list lengths aligned)
    secs[15] = 2.0                     # MERRY settles in the middle before CHRISTMAS
    frames.append(blank()); secs.append(3.0)
    return frames, secs


FINALE4 = finale4()
