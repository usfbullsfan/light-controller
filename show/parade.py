"""Deck the Halls (Mannheim Steamroller): Christmas floats in Main Street Electrical Parade / Electrical Water Pageant
style. Each float is a bold shape whose outline is a string of bulbs that chases (period 5 frames, so a 10-frame loop
is seamless), on black, with the parade route twinkling along the bottom row."""
from xmas2 import *
import nutrocker2 as n2

CHASE = {
    'warm': [WHITE, GOLD, GOLD, RED, GOLD],
    'xmas': [RED, WHITE, GREEN, WHITE, GOLD],
    'cool': [WHITE, CYAN, BLUE, CYAN, WHITE],
    'candy': [RED, WHITE, RED, WHITE, MAG],
}


def mask_of(rows, x, y):
    return {(x + dx, y + dy) for dy, r in enumerate(rows) for dx, ch in enumerate(r) if ch not in ' .'}


def chase(f, mask, t, pal):
    """Recolour the outline pixels of mask (pixels with a 4-neighbour outside it) as chasing bulbs."""
    for (x, y) in mask:
        if any((x + dx, y + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            put(f, x, y, pal[(x + y - t) % len(pal)])


def lit(f, rows, x, y, t, pal='warm', **remap):
    spr(f, rows, x, y, **remap)
    chase(f, mask_of(rows, int(round(x)), int(round(y))), t, CHASE[pal] if isinstance(pal, str) else pal)


def route(f, t, row=11, cols=(BLUE, WHITE)):
    """Parade route: bulbs every 5 px drifting left (the floats roll right)."""
    for x in range(W):
        k = (x + t) % 5
        if k == 0:
            put(f, x, row, cols[(x + t) // 5 % len(cols)])


def border(f, t, pal='xmas', n=None):
    """Bulbs all around the edge of the net, chasing. n = how many are lit (for build-ups)."""
    ring = [(x, 0) for x in range(W)] + [(W - 1, y) for y in range(1, H)] + \
           [(x, H - 1) for x in range(W - 2, -1, -1)] + [(0, y) for y in range(H - 2, 0, -1)]
    p = CHASE[pal]
    for i, (x, y) in enumerate(ring[:n if n is not None else len(ring)]):
        if i % 2 == 0:
            put(f, x, y, p[(i // 2 - t) % len(p)])


# ---------------------------------------------------------------- floats
LOCO = ["      MM          ",
        "      MM    CCCC  ",
        " BBBBBBBBB  CCCC  ",
        " BBBBBBBBB  CWWC  ",
        "BBBBBBBBBBBBCCCCC ",
        "RRRRRRRRRRRRRRRRRR"]
CAR = ["XXXXXXXX", "XXXXXXXX", "XXXXXXXX", "RRRRRRRR"]


def sc_train(t):
    f = blank()
    route(f, t, row=11)
    lit(f, LOCO, 21, 3, t, 'warm', M=RED, B=GREEN, C=RED, W=GOLD)
    for k, (x, c) in enumerate(((11, MAG), (1, BLUE))):
        lit(f, CAR, x, 5, t + k, 'xmas', X=c)
        spr(f, [" Y Y ", "YYYYY"], x + 1, 3, Y=GOLD)            # present bows on the cars
    for wx in (3, 7, 13, 17, 23, 28, 34):                        # wheels turn: alternate rows
        block(f, wx, 9 + 0, 2, 1, WHITE if (t + wx) % 2 == 0 else GOLD)
        block(f, wx, 10, 2, 1, GOLD if (t + wx) % 2 == 0 else WHITE)
    for k in range(3):                                           # smoke puffs drifting up/back
        p = (t + k * 3) % 9
        if p < 6:
            block(f, 27 - p, 1 - p // 2 - k, 2, 1, WHITE)
    return f



def big_tree(f, cx, t, pal='xmas', star=True, lights=True, base=10):
    rows = []
    for i in range(9):                                           # rows 1..9: widening triangle with steps
        w = 3 + i * 2 - (2 if i in (3, 6) else 0)
        rows.append(w)
    mask = set()
    for i, w in enumerate(rows):
        y = 1 + i
        for x in range(int(cx - w // 2), int(cx + w // 2) + 1):
            put(f, x, y, GREEN); mask.add((x, y))
    chase(f, mask, t, CHASE[pal])
    block(f, cx - 1, base, 3, 2, ORG)
    if lights:
        for i, (dx, dy) in enumerate([(0, 3), (-2, 5), (2, 5), (-3, 7), (1, 7), (4, 8), (-5, 9), (0, 9)]):
            put(f, cx + dx, 1 + dy, LIGHT_COLS[(i + t) % len(LIGHT_COLS)])
    if star:
        spr(f, [" Y ", "YYY", " Y "], cx - 1, -1 + 0, Y=[GOLD, WHITE][t % 2])


def sc_tree_float(t):
    f = blank()
    big_tree(f, 19, t)
    plat = ["PPPPPPPPPPPPPPPPPPPPPPPPPPPPPP"]
    lit(f, plat, 5, 10, t, 'warm', P=PURPLE)
    route(f, t)
    for x, c in ((3, RED), (33, GOLD)):                         # presents riding the float
        lit(f, ["XXXX", "XXXX", "XXXX"], x, 7, t, 'xmas', X=c)
    return f


def sc_soldiers_lit(t):
    f = blank()
    for k, x in enumerate((3, 16, 29)):
        g = blank(); n2.soldier(g, x, legs='A' if (t + k) % 2 == 0 else 'B')
        m = {(xx, yy) for yy in range(H) for xx in range(W) if g[yy][xx] != K}
        for (xx, yy) in m:
            f[yy][xx] = g[yy][xx]
        chase(f, m, t + k, CHASE['warm'])
    route(f, t)
    return f


SNOWMAN_BIG = ["    KKK    ", "   KKKKK   ", "  WWWWWWW  ", "  WWBWBWW  ", "  WWWOWWW  ", "   WWWWW   ",
               "  RRRRRRR  ", " WWWWWWWWW ", " WWWYWWWWW ", " WWWWWWWWW ", "  WWWWWWW  "]


def sc_snowman_float(t):
    f = blank()
    snow(f, t, n=10, seed=21)
    for k, x in enumerate((2, 29)):                              # two snowmen, waving lights
        lit(f, SNOWMAN_BIG, x, 0 + (t + k) % 2, t + k, 'cool', K=PURPLE)
    lit(f, ["XXXXXXXXXXXX", "XXXXXXXXXXXX"], 14, 8, t, 'cool', X=BLUE)   # float deck
    spr(f, STAR, 16, 1 + 0, Y=[GOLD, WHITE][t % 2])
    route(f, t, cols=(CYAN, WHITE))
    return f


BIGBELL = ["    RR    ", "   YYYY   ", "  YYYYYY  ", "  YYYYYY  ", "  YYYYYY  ", " YYYYYYYY ",
           "YYYYYYYYYY", "YYYYYYYYYY", "    WW    "]


def sc_bells_float(t):
    f = blank()
    sw = [-1, 0, 1, 0][t % 4]
    for k, x in enumerate((6, 24)):
        lit(f, BIGBELL, x + (sw if k == 0 else -sw), 1, t + k * 2, 'warm', Y=GOLD)
    for x in range(3, 37):                                       # ribbon between them
        put(f, x, 1 + abs((x - 20) // 6) % 2, RED if (x + t) % 2 else GREEN)
    route(f, t)
    return f


HOUSE = ["     RR     ", "    RRRR    ", "   RRRRRR   ", "  RRRRRRRR  ", " RRRRRRRRRR ", "RRRRRRRRRRRR",
         " NNNNNNNNNN ", " NYYNNNNYYN ", " NYYNWWNYYN ", " NNNNWWNNNN ", " NNNNWWNNNN "]


def sc_gingerbread_house(t):
    f = blank()
    lit(f, HOUSE, 14, 0, t, 'candy', N=DEER)
    for k, x in enumerate((2, 30)):                              # gingerbread people waving beside it
        spr(f, GINGER[(t + k) % 2], x, 0, X=RED, Z=GREEN)
    return f


def sc_sea_serpent(t):
    """Electrical Water Pageant nod: a lit sea serpent in a Santa hat swimming through the waves."""
    f = blank()
    for x in range(W):                                           # waves rows 10-11
        put(f, x, 10 + ((x + t) // 2) % 2, BLUE if (x + t) % 3 else CYAN)
    body = set()
    for x in range(2, 30):                                       # humps travel right
        y = 7 - 3.2 * max(0, math.sin((x - t * 2) * math.pi / 8))
        for d in (0, 1):
            body.add((x, int(round(y)) + d))
    for (x, y) in body:
        put(f, x, y, GREEN)
    head = ["  GGGG ", " GGGGGG", "GGWGGGG", "GGGGGGR", " GGGG  "]
    hm = mask_of(head, 29, 3)
    spr(f, head, 29, 3)
    spr(f, ["  RRW", " RRR ", "WWWW "], 29, 0)                   # Santa hat
    chase(f, body | hm, t, CHASE['xmas'])
    return f


def sc_sleigh_float(t):
    f = blank()
    bob = t % 2
    lit(f, SLEIGH, 2, 5 + bob, t, 'warm')
    spr(f, ["  WW ", " SSS ", "RRRRR"], 3, 2 + bob, W=WHITE)      # Santa in the sleigh
    for k, x in enumerate((15, 27)):
        rows = REINDEER[(t + k) % 2]
        lit(f, rows, x, 4 + (1 - bob if k == 0 else bob), t + k, 'warm', **({'R': DEER} if k == 0 else {}))
    line(f, 11, 7 + bob, 15, 7, GOLD); line(f, 23, 7, 27, 7, GOLD)
    route(f, t)
    return f


def sc_carousel(t):
    f = blank()
    roof = set()
    for y in range(0, 4):
        for x in range(19 - (y * 4 + 3), 21 + (y * 4 + 3)):
            if 0 <= x < W:
                put(f, x, y, RED if ((x - t) // 2) % 2 else WHITE); roof.add((x, y))
    chase(f, roof, t, CHASE['warm'])
    horse = ["    WW", "WWWWWW", "WWWWW ", "W   W "]
    for k, x in enumerate((3, 12, 21, 30)):
        block(f, x + 2, 4, 1, 6, GOLD)                            # poles
        lit(f, horse, x, 4 + ((t + k) % 2) * 2, t + k, 'candy', W=[WHITE, CYAN, MAG, GOLD][k])
    route(f, t, cols=(GOLD, WHITE))
    return f


def sc_presents_float(t):
    f = blank()
    boxes = [(2, 5, 9, 6, RED), (12, 2, 7, 9, GREEN), (20, 6, 8, 5, BLUE), (29, 3, 9, 8, MAG)]
    for k, (x, y, w, h, c) in enumerate(boxes):
        rows = ["X" * w] * h
        lit(f, rows, x, y + (1 if (t + k) % 4 == 0 else 0), t + k, 'warm', X=c)
        block(f, x + w // 2, y, 1, h, GOLD)                       # ribbon
    return f


def sc_reindeer_lit(t):
    f = blank()
    for k, x in enumerate((2, 16, 29)):
        y = 3 + round(2 * math.sin(2 * math.pi * t / 10 + k * 1.3))
        lit(f, FLY[(t // 2 + k) % 2], x, y, t + k, 'warm', **({} if k == 2 else {'R': DEER}))
    r = random.Random(5)
    for _ in range(8):
        put(f, (r.randrange(W) - t * 3) % W, r.randrange(0, 3), WHITE)
    route(f, t)
    return f


def sc_star_float(t):
    f = blank()
    for k in range(10):                                          # rays rotating
        a = (k + t * 0.5) * math.pi / 5
        for rr in range(6, 12):
            put(f, 19.5 + rr * math.cos(a) * 1.6, 5.5 + rr * math.sin(a) * 0.8,
                [GOLD, WHITE, RED, GREEN][(k + t) % 4])
    star = ["     YY     ", "     YY     ", "    YYYY    ", "YYYYYYYYYYYY", " YYYYYYYYYY ", "  YYYYYYYY  ",
            "   YYYYYY   ", "  YYYY YYYY ", " YYY    YYY ", "YYY      YYY"]
    lit(f, star, 14, 1, t, 'xmas', Y=GOLD)
    return f


def sc_parade_lights_on(t):
    """Opening: a garland of bulbs lights up left to right across the top, then the bottom, then all chase."""
    f = blank()
    n = int((t + 1) * len(range(W)) * 2 / 9)
    for x in range(W):
        y = 1 + round(math.sin(x * math.pi / 5) * 1.0) + 1
        if x < n:
            put(f, x, y, CHASE['xmas'][(x - t) % 5])
        if x < n - W:
            put(f, W - 1 - x, 9 - (y - 2), CHASE['warm'][(x + t) % 5])
    if t >= 8:
        border(f, t, 'xmas')
    if t >= 6:
        spr(f, STAR, 16, 3 + 0, Y=[GOLD, WHITE][t % 2])
    return f


def sc_parade_finale(t):
    f = blank()
    border(f, t, 'xmas')
    big_tree(f, 19, t * 2)
    for cx, cy, st, c in ((7, 5, 0, RED), (32, 5, 2, GREEN), (9, 3, 5, GOLD), (30, 3, 7, MAG)):
        a = (t - st) % 10
        if a < 4:
            burst(f, cx, cy, 1 + a * 1.4, c, n=10, sx=1.4, sy=0.8)
    return f


def sc_parade_lights_out(t):
    """Ending as the song fades: the float's bulbs go out, then the border, until it is dark."""
    f = blank()
    keep = max(0.0, 1 - t / 7)
    g = blank(); big_tree(g, 19, t, star=t < 5, lights=t < 3); border(g, t, 'xmas')
    rr = random.Random(9)
    for y in range(H):
        for x in range(W):
            if g[y][x] != K and rr.random() < keep:
                f[y][x] = g[y][x]
    return f
