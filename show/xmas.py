"""Christmas sprite library + scene generators for a 40x12 net light.
Rules: black background, full-brightness colours, features >= 2px, dark gaps >= 2px."""
from lib import *

MAG = PAL['M']
ORG = (255, 90, 0)
DEER = (255, 120, 30)
SK = (255, 120, 60)
PINK = (255, 60, 140)
C = {'R': RED, 'G': GREEN, 'Y': GOLD, 'W': WHITE, 'B': BLUE, 'P': PURPLE, 'C': CYAN, 'M': MAG,
     'O': ORG, 'N': DEER, 'S': SK, 'I': ICE, 'K': K, 'p': PINK}


def spr(f, rows, x, y, flip=False, **remap):
    rm = {k: C[k] for k in C}
    rm.update({k: (C[v] if isinstance(v, str) else v) for k, v in remap.items()})
    sprite(f, rows, int(round(x)), int(round(y)), flip=flip, remap=rm)


def block(f, x, y, w, h, c):
    for yy in range(int(y), int(y) + h):
        for xx in range(int(x), int(x) + w):
            put(f, xx, yy, c)


# ---------------------------------------------------------------- sprites
TREE = [
    "     Y     ",
    "    YYY    ",
    "    GGG    ",
    "   GGGGG   ",
    "  GGGGGGG  ",
    "   GGGGG   ",
    "  GGGGGGG  ",
    " GGGGGGGGG ",
    "  GGGGGGG  ",
    " GGGGGGGGG ",
    "GGGGGGGGGGG",
    "    OOO    ",
]
# ornament light positions (dx, dy) on TREE
TREE_LIGHTS = [(5, 3), (3, 4), (7, 4), (4, 6), (6, 6), (2, 7), (8, 7), (5, 8), (3, 9), (7, 9), (1, 10), (5, 10), (9, 10)]
LIGHT_COLS = [RED, GOLD, BLUE, MAG, WHITE, CYAN]


def tree(f, x, y=0, lights=None, t=0, star=GOLD):
    spr(f, TREE, x, y, Y=star)
    for i, (dx, dy) in enumerate(TREE_LIGHTS):
        if lights is None or i < lights:
            put(f, x + dx, y + dy, LIGHT_COLS[(i + t) % len(LIGHT_COLS)])


PRESENT = [
    " Y  Y ",
    "  YY  ",
    "XXYYXX",
    "XXYYXX",
    "YYYYYY",
    "XXYYXX",
    "XXYYXX",
]


def line(f, x0, y0, x1, y1, c):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        put(f, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, c)


def present(f, x, y, col):
    spr(f, PRESENT, x, y, X=col)


CANE = [" XXXX ", "XX  XX", "XX  XX", "    XX", "    XX", "    XX", "    XX", "    XX", "    XX", "    XX", "    XX"]


def cane(f, x, y, flip=False, t=0):
    for dy, row in enumerate(CANE):
        if flip:
            row = row[::-1]
        for dx, ch in enumerate(row):
            if ch == 'X':
                put(f, x + dx, y + dy, RED if ((dy - dx + t) // 2) % 2 else WHITE)


BELL = ["   RR   ", "  YYYY  ", " YYYYYY ", " YYYYYY ", " YYYYYY ", "YYYYYYYY", "YYYYYYYY", "   WW   "]
ORNAMENT = ["  YY  ", " XXXX ", "XXXXXX", "XWXXXX", "XXXXXX", " XXXX "]
STAR = ["   YY   ", "   YY   ", "YYYYYYYY", " YYYYYY ", "  YYYY  ", " YY  YY ", "YY    YY"]
SNOWMAN = ["  KKK  ", " KKKKK ", "  WWW  ", " WWWWW ", " WWOOW ", "  WWW  ", " WWWWW ", "WWWRWWW", "WWWWWWW", "WWWRWWW", "WWWWWWW", " WWWWW "]
REINDEER = [["     Y Y ", "      NNR", "NNNNNNN  ", "NNNNNNN  ", "N  N N  N"],
            ["     Y Y ", "      NNR", "NNNNNNN  ", "NNNNNNN  ", " N N  NN "]]
SLEIGH = ["  RR     ", "  WS     ", "R RR    R", "RRRRRRRRR", "RRRRRRRRR", "YYYYYYYYY"]
MOUSE = [["  M   ", " WWWW ", "WWWWWW", " W  W "], ["  M   ", " WWWW ", "WWWWWW", "W    W"]]
MOUSEKING = ["  Y Y Y ", "  YYYYY ", " pWWWWWp", "WWWWWWWW", "WWWWWWWW", "WWWWWWWW", " WW  WW "]
PEPPERMINT = [" RWR ", "RWRWR", "WRWRW", "RWRWR", " RWR "]
GUMDROP = ["  X  ", " XXX ", "XXXXX", "XXXXX"]
WIZ = [
    "    PP   ", "   PPP   ", "   PPPP  ", "  PPPPP  ", "PPPPPPPPP", "  SSSSS  ",
    " WWWWWWW ", " WWWWWWW ", "BBWWWWWBB", "BBBWWWBBB", "BBBBBBBBB", "BBBBBBBBB"]
FROST = [  # Ded Moroz
    "   BBB    ", "  BBBBB   ", "  WWWWW   ", "  SSSSS   ", "  WWWWW   ", " WWWWWWW  ",
    "BWWWWWWWB ", "BBWWWWWBB ", "BBBWWWBBB ", "BBBBBBBBB ", "BBBBBBBBB ", "WWWWWWWWW "]
HORSE = [["       WW ", "      WWWW", "WWWWWWWW  ", "WWWWWWWW  ", "WWWWWWW   ", "W  W  W W ", "W  W  W W "],
         ["       WW ", "      WWWW", "WWWWWWWW  ", "WWWWWWWW  ", "WWWWWWW   ", " W W W  W ", "W   W  W  "]]
DOLL_L = ["  RRR  ", " RRRRR ", "RRSSSRR", "RRSSSRR", " RRRRR ", "RRYYYRR", "RYYGYYR", "RYGGGYR", "RYYGYYR", "RRYYYRR", " RRRRR "]
DOLL_M = [" RRR ", "RSSSR", "RSSSR", " RRR ", "RYYYR", "RYGYR", "RYYYR", " RRR "]
DOLL_S = ["RRR", "SSS", "RRR", "RYR", "RRR"]
COSSACK = [
    "    WWWWW    ", "    WWWWW    ", "    SSSSS    ", "    SSSSS    ", "   RRRRRRR   ", "   YYYYYYY   ",
    "   RRRRRRR   ", "    BBBBB    ", "    BBBBBBBNN", "    BBBBBBBNN", "    BB       ", "    NNN      "]
COSSACK_J = COSSACK[:8] + ["    BB BB    ", "    BB BB    ", "    BB BB    ", "    NN NN    "]
D9 = ["    Y    ", "    Y    ", "   DDD   ", "  DDDDD  ", " DDDDDDD ", "DDDDDDDDD", " DDDDDDD ", "  DDDDD  "]
D7 = ["   Y   ", "  DDD  ", " DDDDD ", "DDDDDDD", " DDDDD ", "  DDD  "]
NOTE = ["..YYY", "..Y..", "..Y..", "YYY..", "YYY.."]


def flake(f, cx, cy, R, c=WHITE, tip=CYAN):
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 2
        for r in range(0, R + 1):
            x, y = cx + r * math.cos(a) * 1.2, cy - r * math.sin(a) * 0.9
            col = tip if r >= R - 1 and R > 2 else c
            put(f, x, y, col); put(f, x + 0.5, y, col)


def burst(f, cx, cy, r, c, n=10, sx=1.3, sy=0.75):
    for k in range(n):
        a = k * 2 * math.pi / n
        put(f, cx + r * math.cos(a) * sx, cy + r * math.sin(a) * sy, c)
        put(f, cx + (r - 1) * math.cos(a) * sx, cy + (r - 1) * math.sin(a) * sy, c)


def snow(f, t, n=12, seed=1, speed=1.2, cols=(WHITE,)):
    r = random.Random(seed)
    for i in range(n):  # one flake per equal-width column band, so snow covers the full width
        x, y0 = int((i + r.random()) * W / n), r.random() * H
        put(f, x, (y0 + speed * t) % H, cols[i % len(cols)])


def flames(f, x0, x1, t, seed):
    r = random.Random(seed * 100 + t)
    for x in range(x0, x1, 2):
        h = r.randint(5, 12)
        for i in range(h):
            fr = i / max(1, h - 1)
            c = (255, 220, 80) if fr < 0.3 else (ORG if fr < 0.65 else RED)
            put(f, x, H - 1 - i, c); put(f, x + 1, H - 1 - i, c)


def frames(fn):
    return [fn(t) for t in range(N)]


# ---------------------------------------------------------------- shared scenes
def sc_tree_twinkle(t):
    f = blank()
    tree(f, 14, t=t)
    for x, c in ((0, RED), (8, MAG), (26, GREEN), (34, BLUE)):
        present(f, x, 5, c)
    return f


def sc_tree_grows(t):
    f = blank()
    h = min(12, 3 + t)  # tree rises out of the ground
    tree(f, 14, y=12 - h, lights=max(0, t - 4) * 3, t=t)
    if t >= 8:
        burst(f, 19, 1, 3, WHITE, n=8)
    return f


def sc_snowy_tree(t):
    f = blank()
    snow(f, t, n=18, seed=5)
    tree(f, 14, t=t // 3, star=GOLD if t % 4 < 2 else WHITE)
    return f


STAR_TWINKLE = [GOLD, (255, 235, 40), WHITE]


def sc_lights_pop(t):
    f = blank()
    for k, x in enumerate((1, 14, 28)):
        tree(f, x, lights=max(0, t * 2 - k * 4), t=0, star=STAR_TWINKLE[(t + k) % 3])  # stars twinkle from the start
    return f


def tree_burst(t):
    f = blank()
    if t % 5 == 0:
        f = fill(GOLD)
    tree(f, 14, t=t)
    r = (t % 5) * 2 + 2
    if t % 5:
        burst(f, 19, 1, r, [RED, GREEN, WHITE, MAG][t % 4], n=12, sx=1.6, sy=0.9)
    return f


def sc_tree_explosion(t):
    """Tree bursts with MERRY / XMAS flashed in between (red/green letters, white outline), like Santa's HO HO HO."""
    from xmas2 import word, MERRY, XMAS
    seq = {2: (MERRY, 0), 3: (MERRY, 1), 7: (XMAS, 0), 8: (XMAS, 1)}
    if t in seq:
        letters, swap = seq[t]
        f = blank()
        word(f, letters, 2, swap=swap)
        return f
    return tree_burst(t)


def sc_present_unwrap(t):
    f = blank()
    lid = [0, 0, 1, 2, 3, 3, 3, 3, 3, 3][t]
    block(f, 13, 6, 14, 6, RED); block(f, 19, 6, 2, 6, GOLD)
    block(f, 12, 5 - lid, 16, 2, RED); block(f, 19, 5 - lid, 2, 2, GOLD)
    if t >= 4:
        r = (t - 3) * 1.6
        burst(f, 20, 4 - lid, r, [GOLD, WHITE, MAG, CYAN, GREEN, GOLD][t - 4], n=10, sx=1.8, sy=0.8)
        spr(f, STAR, 16, max(0, 5 - (t - 3) * 2))
    return f


def sc_ornaments_bounce(t):
    f = blank()
    cols = [RED, BLUE, GOLD, MAG, GREEN]
    for i, x in enumerate((1, 9, 17, 25, 33)):
        ph = (t + i * 2) % 4
        y = [6, 3, 1, 3][ph]
        spr(f, ORNAMENT, x, y, X=cols[i])
    return f


def sc_candy_flash(t):
    f = blank()
    on = t % 2 == 0
    if on:
        for i, x in enumerate((2, 12, 22, 32)):
            cane(f, x, 0, flip=bool(i % 2), t=t)
    else:
        for y in range(H):
            for x in range(W):
                if ((x + y + t) // 3) % 2 == 0:
                    f[y][x] = RED
    return f


def sc_candy_spiral(t):
    f = blank()
    for y in range(H):
        for x in range(W):
            v = (x + y * 1 - t * 2) % 10
            f[y][x] = RED if v < 4 else (WHITE if v < 7 else K)
    return f


def sc_bells(t, cols=(GOLD, GOLD)):
    f = blank()
    sw = [-1, 0, 1, 0][t % 4]
    spr(f, BELL, 9 + sw, 2, Y=cols[0])
    spr(f, BELL, 23 - sw, 2, Y=cols[1])
    block(f, 16, 0, 8, 2, RED)  # bow
    put(f, 15, 2, RED); put(f, 24, 2, RED)
    if t % 4 in (0, 2):
        for dx in (-2, 0):
            for dy in range(4, 9):
                put(f, 7 + sw + dx, dy, WHITE if dy % 2 else K)
                put(f, 33 - sw - dx, dy, WHITE if dy % 2 else K)
    return f


def sc_star_rises(t):
    f = blank()
    y = 7 - t * 0.8
    snow(f, t, n=8, seed=9, speed=-1.2, cols=(GOLD, WHITE))
    spr(f, STAR, 16, y)
    if t >= 8:
        burst(f, 20, 2, 4, WHITE, n=12, sx=1.8)
    return f


def sc_fireworks(t, base=None):
    f = blank()
    bursts = [(7, 3, 0, RED), (31, 3, 2, GOLD), (19, 2, 4, GREEN), (12, 4, 6, WHITE), (34, 2, 7, MAG), (25, 4, 8, CYAN)]
    for bx, by, st, c in bursts:
        a = (t - st) % N
        if a < 3:
            burst(f, bx, by, (a + 1) * 1.6, c, n=8)
            put(f, bx, by, c)
    if base:
        base(f, t)
    return f


# ---------------------------------------------------------------- Nutrocker extras
def sc_soldiers(t):
    from nutrocker2 import soldier
    f = blank()
    for x in (3, 16, 30):
        soldier(f, x, legs='A' if t % 2 == 0 else 'B')
    return f


def sc_mice(t):
    f = blank()
    for i, x0 in enumerate((0, 14, 27)):
        x = (x0 + t * 4) % 44 - 4
        spr(f, MOUSE[t % 2], x, 8)
    spr(f, MOUSEKING, 16, 0 + (t % 2))
    return f


def sc_sugar_plum(t):
    f = blank()
    for k in range(6):
        a = k * math.pi / 3 + t * 2 * math.pi / N
        x, y = 19.5 + 14 * math.cos(a), 5.5 + 4.5 * math.sin(a)
        c = [MAG, PURPLE, PINK, WHITE][k % 4]
        block(f, x, y, 2, 2, c)
    spr(f, ORNAMENT, 17, 3, X=PURPLE)
    if t % 2 == 0:
        put(f, 19, 2, WHITE); put(f, 20, 2, WHITE)
    return f


def sc_sweets(t):
    f = blank()
    items = [('cane', 0), ('mint', 8), ('drop', 14), ('cane', 20), ('mint', 28), ('drop', 34)]
    for i, (kind, x0) in enumerate(items):
        x = (x0 - t * 4) % 40
        for wrap in (0, -40, 40):
            xx = x + wrap
            if kind == 'cane':
                cane(f, xx, 1, t=t)
            elif kind == 'mint':
                spr(f, PEPPERMINT, xx, 4 + (t % 2))
            else:
                spr(f, GUMDROP, xx, 7, X=[GREEN, MAG, GOLD][i % 3])
    return f


def sc_guitar_flames(t):
    from nutrocker2 import guitar_moment
    f = guitar_moment()[t]
    flames(f, 34, 40, t, 3)
    return f


def sc_rock_finale(t):
    f = blank()
    flames(f, 0, 8, t, 1); flames(f, 32, 40, t, 2)
    tree(f, 14, t=t)
    if t % 3 == 0:
        burst(f, 19, 1, 4, WHITE, n=10, sx=1.6)
    return f


# ---------------------------------------------------------------- Wizards extras
def wizard(f, x, flip=False, glow=False):
    spr(f, WIZ, x, 0, flip=flip)
    sx = x + 9 if not flip else x - 3
    block(f, sx, 3, 2, 9, GOLD)
    oc = WHITE if glow else CYAN
    block(f, sx, 0, 2, 3, oc); put(f, sx - 1, 1, CYAN); put(f, sx + 2, 1, CYAN)


def sc_ice_storm(t):
    f = fill(ICE) if t == 0 else blank()
    if t:
        r = random.Random(4)
        for _ in range(5):
            y, x0 = r.randrange(0, H - 1), r.randrange(W)
            hx = (x0 + 4 * t) % W
            for i in range(7):
                c = WHITE if i < 2 else (ICE if i < 5 else CYAN)
                put(f, (hx - i) % W, y, c); put(f, (hx - i) % W, y + 1, c)
    return f


def sc_light_string(t):
    f = blank()
    for x in range(W):
        y = 2 + 2.5 * math.sin(math.pi * (x % 20) / 20)
        put(f, x, y, GREEN)
    for i, x in enumerate(range(2, 40, 5)):
        y = 2 + 2.5 * math.sin(math.pi * (x % 20) / 20)
        c = LIGHT_COLS[(i + t) % 5] if (i + t) % 3 else WHITE
        block(f, x, y + 1, 2, 3, c)
    return f


def sc_wizard_presents(t):
    f = blank()
    wizard(f, 0, glow=t % 2 == 0)
    for k in range(3):
        p = (t * 3 + k * 10) % 30
        x, y = 13 + p * 0.6, 4 + 3 * math.sin(p / 5)
        block(f, x, y, 2, 2, [GOLD, MAG, WHITE][k])
    n = min(3, t // 3 + 1)
    for i in range(n):
        present(f, 24 + i * 6 - (i == 1), 5, [RED, GREEN, BLUE][i])
    return f


def sc_snowflakes(t):
    f = blank()
    if t < 5:
        flake(f, 19.5, 5.5, t + 1)
    else:
        flake(f, 19.5, 5.5, 5, c=WHITE if t % 2 else ICE)
        if t >= 6:
            flake(f, 5, 5.5, 3, tip=RED); flake(f, 34, 5.5, 3, tip=GREEN)
    return f


def sc_spell_duel(t):
    f = blank()
    wizard(f, 0, glow=t in (0, 9)); wizard(f, 31, flip=True, glow=t in (0, 9))
    if t in (1, 2, 3):
        for i in range({1: 3, 2: 6, 3: 9}[t]):
            for dy in (0, 1):
                put(f, 11 + i, 1 + dy, RED); put(f, 28 - i, 1 + dy, GREEN)
    if t == 4:
        spr(f, STAR, 16, 1)
    if t in (5, 6, 7):
        burst(f, 19.5, 3, (t - 4) * 2.5, [GOLD, WHITE, GOLD][t - 5], n=12, sx=1.4)
    return f


def sc_lightning(t):
    def bolt(f, x0, c, seed):
        r = random.Random(seed); x = x0
        for y in range(H):
            put(f, x, y, c); put(f, x + 1, y, c); x += r.choice([-1, 0, 1, 1])
    f = fill(WHITE) if t == 4 else blank()
    if t == 0: bolt(f, 6, WHITE, 1); bolt(f, 28, PURPLE, 2)
    if t == 2: bolt(f, 16, ICE, 6)
    if t == 5: bolt(f, 20, WHITE, 3)
    if t == 7: bolt(f, 3, WHITE, 4); bolt(f, 24, RED, 5); bolt(f, 35, GREEN, 7)
    return f


def sc_sleigh(t, flakes=0):
    """Sleigh low on the left, two reindeer climbing up and to the right; only the lead reindeer has the red nose.
    flakes > 0 adds that many snowflakes (drawn behind everything)."""
    f = blank()
    if flakes:
        snow(f, t, n=flakes, seed=31, speed=1.5)
        if flakes > 30:                                  # heavy snow: a second, faster layer
            snow(f, t, n=flakes // 2, seed=57, speed=2.4)
    # moon + stars scroll left to show motion
    block(f, 35, 0, 3, 3, (255, 220, 120)); put(f, 35, 0, K)
    r = random.Random(3)
    for _ in range(9):
        x0, y = r.randrange(W), r.randrange(0, 4)
        put(f, (x0 - t * 4) % W, y, WHITE)
    bob = t % 2
    sy, my, ly = 6 + bob, 3 + (1 - bob), 2 + bob          # sleigh, middle reindeer, lead reindeer (top row)
    spr(f, SLEIGH, 2, sy)
    spr(f, REINDEER[t % 2], 15, my, R=DEER)             # middle: brown nose
    spr(f, REINDEER[(t + 1) % 2], 26, ly)               # lead: red nose
    line(f, 11, sy + 2, 15, my + 3, GOLD)               # reins: sleigh -> middle -> lead
    line(f, 23, my + 3, 26, ly + 3, GOLD)
    return f


def sc_vortex(t):
    f = blank()
    for y in range(H):
        for x in range(W):
            dx, dy = (x - 19.5) * 0.5, (y - 5.5)
            a, r = math.atan2(dy, dx), math.hypot(dx, dy)
            v = math.sin(2 * a + r * 0.9 - t * 2 * math.pi / N)
            if v > 0.6:
                f[y][x] = WHITE
            elif v > 0.1:
                f[y][x] = PURPLE if (x + t) % 20 < 10 else GREEN
    return f


def sc_wiz_finale(t):
    f = fill(WHITE) if t == 0 else blank()
    tree(f, 14, t=t)
    if 1 <= t <= 4:
        for y in range(H):
            for x in range(W):
                d = math.hypot((x - 19.5) * 0.6, y - 5.5)
                if abs(d - (t * 3 + 4)) < 1.0:
                    f[y][x] = [CYAN, RED, GREEN, GOLD][t - 1]
    if t >= 5:
        r = random.Random(9)
        for i in range(10):
            x = r.randrange(0, W - 1); y = r.uniform(-4, 4) + (t - 5) * 2
            if not (13 <= x <= 26):
                block(f, x, y, 2, 2, [WHITE, RED, GOLD, GREEN, MAG][i % 5])
    return f


# ---------------------------------------------------------------- Mad Russian extras
PAIRS = [(RED, GOLD), (GREEN, WHITE), (BLUE, WHITE)]
DOMES = [(D7, 2, 3), (D9, 15, 0), (D7, 31, 3)]


def stripes(i, dx, dy, t=0):
    a, b = PAIRS[i]
    return a if ((dx + dy + t) // 2) % 2 == 0 else b


def skyline(f, dome_c, tower=None, window=GOLD, domes=DOMES):
    for i, (tpl, x0, top) in enumerate(domes):
        w = len(tpl[0])
        for dy, row in enumerate(tpl):
            for dx, ch in enumerate(row):
                if ch == 'Y':
                    put(f, x0 + dx, top + dy, GOLD)
                elif ch == 'D':
                    put(f, x0 + dx, top + dy, dome_c(i, dx, dy))
        if tower:
            block(f, x0 + 1, top + len(tpl), w - 2, H - top - len(tpl), tower)
        cx = x0 + w // 2
        block(f, cx - (1 if w % 2 else 0), 9, 2, 2, window)


def sc_domes_snow(t):
    f = blank()
    snow(f, t, n=10, seed=21)
    skyline(f, lambda i, dx, dy: BLUE, window=GOLD if t % 4 else ORG)
    return f


def sc_domes_awaken(t):
    f = blank()
    lit = {0, 1, 2} if t >= 6 else ({0} if t >= 2 else set()) | ({2} if t >= 4 else set())
    skyline(f, lambda i, dx, dy: stripes(i, dx, dy) if i in lit else BLUE, tower=RED if t >= 6 else None)
    return f


def sc_basil(t):
    f = blank()
    skyline(f, lambda i, dx, dy: stripes(i, dx, dy, t), tower=RED, window=WHITE if t % 2 else GOLD)
    return f


def sc_frost(t):
    f = blank()
    snow(f, t, n=10, seed=33, speed=-1.2 if t % 2 else 1.2, cols=(ICE, WHITE))
    spr(f, FROST, 15, 0)
    block(f, 25, 2, 2, 10, GOLD)  # staff
    sc = WHITE if t % 2 else CYAN
    block(f, 24, 0, 4, 2, sc)
    if t % 4 == 0:
        flake(f, 30, 2, 2, c=ICE)
    return f


def sc_yolka(t):
    f = blank()
    snow(f, t, n=8, seed=44)
    tree(f, 14, t=t, star=RED)
    for x in (2, 31):
        present(f, x, 5, [RED, BLUE][x > 20])
    return f


def sc_troika(t):
    f = blank()
    r = random.Random(7)
    for _ in range(10):  # snow streaming past
        x0, y = r.randrange(W), r.randrange(H)
        put(f, (x0 - t * 4) % W, y, WHITE)
    for i in range(0, W, 8):  # ground markers rush by
        put(f, (i - t * 4) % W, 11, ICE); put(f, (i + 1 - t * 4) % W, 11, ICE)
    spr(f, SLEIGH, 1, 4 + t % 2)
    for k, (x, y) in enumerate(((12, 3), (21, 4), (30, 3))):
        spr(f, HORSE[(t + k) % 2], x, y, W=[WHITE, GOLD, WHITE][k])
    block(f, 22, 0, 8, 1, RED); put(f, 22, 1, RED); put(f, 29, 1, RED)  # duga arch
    put(f, 25, 1, GOLD); put(f, 26, 1, GOLD)  # bells under arch
    return f


def sc_matryoshka(t):
    f = blank()
    dolls = [(DOLL_L, 3, RED), (DOLL_M, 15, BLUE), (DOLL_M, 25, GREEN), (DOLL_S, 35, MAG)]
    show = min(4, t // 2 + 1)
    for k, (tpl, x, col) in enumerate(dolls[:show]):
        hop = 1 if (t >= 8 and (k + t) % 2 == 0) else 0
        spr(f, tpl, x, H - len(tpl) - hop, R=col, G=GREEN if col != GREEN else RED)
    return f


def sc_cossack(t):
    f = blank()
    seq = ['R', 'L', 'R', 'L', 'J', 'R', 'L', 'R', 'L', 'J']
    for x in (0, 13, 27):
        if seq[t] == 'J':
            spr(f, COSSACK_J, x, -1)
        else:
            spr(f, COSSACK, x, 0, flip=(seq[t] == 'L'))
    return f


def sc_whirl(t):
    f = blank()
    for y in range(H):
        for x in range(W):
            dx, dy = (x - 19.5) * 0.6, y - 5.5
            a, r = math.atan2(dy, dx), math.hypot(dx, dy)
            ph = (a * 6 / (2 * math.pi) + r * 0.2 - t * 2 / N) % 2
            f[y][x] = (RED if ph < 1 else GREEN) if r > 1.5 else WHITE
    return f


def sc_rus_bells(t):
    f = blank()
    # belfry beam + three bells of different sizes swinging in turn
    block(f, 2, 0, 36, 1, GOLD)
    for k, (x, w) in enumerate(((4, 8), (16, 8), (29, 6))):
        sw = [-1, 0, 1, 0][(t + k) % 4]
        tpl = BELL if w == 8 else ["  RR  ", " YYYY ", " YYYY ", "YYYYYY", "YYYYYY", "  WW  "]
        spr(f, tpl, x + sw, 1, Y=[GOLD, GOLD, WHITE][k])
    if t % 2 == 0:
        for y in range(9, 12, 2):
            block(f, 2 + (t % 4) * 9, y, 4, 1, WHITE)
    return f


def low_domes(f, t):
    for i, (tpl, x0, top) in enumerate([(D7, 2, 6), (D7, 16, 6), (D7, 31, 6)]):
        for dy, row in enumerate(tpl):
            for dx, ch in enumerate(row):
                if ch == 'Y':
                    put(f, x0 + dx, top + dy, GOLD)
                elif ch == 'D':
                    put(f, x0 + dx, top + dy, stripes(i, dx, dy, t))


def sc_kremlin_fireworks(t):
    return sc_fireworks(t, base=low_domes)


def sc_rus_finale(t):
    f = blank()
    if t % 5 == 0:
        f = fill(GOLD)
    tree(f, 14, t=t, star=RED)
    for bx, st, c in ((5, 0, RED), (33, 3, GOLD), (5, 6, GREEN), (33, 8, WHITE)):
        a = (t - st) % N
        if a < 3:
            burst(f, bx, 4, (a + 1) * 1.5, c, n=8)
    return f
