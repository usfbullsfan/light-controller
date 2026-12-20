"""Traditional Christmas characters for the 40x12 net (bold rules)."""
from xmas import *

SANTA = [
    "    RRRRRWW   ",
    "   RRRRRRRWW  ",
    "  RRRRRRRR    ",
    " WWWWWWWWWW   ",
    "  SSSSSSSS    ",
    "  SBBSSBBS    ",
    "  SSSRRSSS    ",
    " WWWWWWWWWW   ",
    " WWWWWWWWWW   ",
    "  WWWWWWWW    ",
    "   WWWWWW     ",
    "    WWWW      ",
]
RUDOLPH = [
    " Y Y      Y Y ",
    " YYY      YYY ",
    "  YYY    YYY  ",
    "   NNNNNNNN   ",
    "  NNNNNNNNNN  ",
    "  NWWNNNNWWN  ",
    "   NNNNNNNN   ",
    "    NNXXNN    ",
    "    NXXXXN    ",
    "    NXXXXN    ",
    "    NNXXNN    ",
    "     NNNN     ",
]
SNOWMAN = [
    "  RRRRR  ",
    "  RRRRR  ",
    " RRRRRRR ",
    "  WWWWW  ",
    "  WBWBW  ",
    "  WWOOO  ",
    "  GGGGGG ",
    " WWWWWWW ",
    "WWWRRWWWW",
    "WWWWWWWWW",
    "WWWRRWWWW",
    " WWWWWWW ",
]
GINGER = [
    ["   NNN   ", "  NNNNN  ", "  NWNWN  ", "  NNNNN  ", "N NWWWN N", "NNNNRNNNN", "   NNN   ",
     "   NRN   ", "  NNNNN  ", "  NN NN  ", " NN   NN ", " NN   NN "],
    ["N  NNN  N", "N NNNNN N", "N NWNWN N", "NNNNNNNNN", "   NWN   ", "   NRN   ", "   NNN   ",
     "   NRN   ", "  NNNNN  ", "  NN NN  ", "  NN  NN ", "  NN   NN"],
]
STOCKING = ["WWWWW ", "WWWWW ", " RRRR ", " RRRR ", " RGRR ", " RRRR ", " RRRRR", "RRRRRR", "RRRRR "]
WREATH_R = 4.6


def santa(f, x, y=0, mouth=False, wink=False):
    spr(f, SANTA, x, y)
    if mouth:
        block(f, x + 4, y + 8, 4, 2, RED)
    if wink:
        put(f, x + 6, y + 5, SK); put(f, x + 7, y + 5, SK)


def wreath(f, cx, cy, t=0):
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - cx) / 1.25, y - cy)
            if 3.0 <= d <= WREATH_R + 0.6:
                f[y][x] = GREEN
    for i in range(8):
        a = i * math.pi / 4 + t * 0.3
        put(f, cx + 3.9 * 1.25 * math.cos(a), cy + 3.9 * math.sin(a), [RED, GOLD][i % 2])
    block(f, cx - 2, cy + 3, 4, 2, RED)


# ---------------- scenes
HO = ["XX  XX  XXXX ", "XX  XX XXXXXX", "XX  XX XX  XX", "XXXXXX XX  XX", "XXXXXX XX  XX",
      "XX  XX XX  XX", "XX  XX XXXXXX", "XX  XX  XXXX "]
HO_SEQ = ['L', 'R', 'L', None, None, 'R', 'L', 'R', None, None]


HO_LETTERS = ((0, 6, RED), (7, 13, GREEN))  # (first col, end col, colour) within HO: H red, O green


def ho_word(f, x0, y0):
    """'HO' with H red, O green and a 1-px white outline around the outside of each letter.
    Outline uses 4-neighbours and skips each letter's own box, so the H gaps and O hole stay dark."""
    lit = {(x, y) for y, r in enumerate(HO) for x, ch in enumerate(r) if ch != ' '}
    inside = lambda x, y: 0 <= y < len(HO) and any(a <= x < b for a, b, _ in HO_LETTERS)
    for x in range(-1, len(HO[0]) + 1):
        for y in range(-1, len(HO) + 1):
            if (x, y) in lit or inside(x, y):
                continue
            if any((x + dx, y + dy) in lit for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                put(f, x0 + x, y0 + y, WHITE)
    for x, y in lit:
        put(f, x0 + x, y0 + y, next(c for a, b, c in HO_LETTERS if a <= x < b))


def sc_santa_ho(t):
    f = blank()
    side = HO_SEQ[t]
    # Santa leans away from the side he shouts on, leaving a 2-px dark gap so the white outline doesn't merge with his beard
    santa(f, {'L': 16, 'R': 9, None: 13}[side], mouth=side is not None, wink=t in (3, 8))
    if side:
        ho_word(f, 1 if side == 'L' else 26, 2)
    return f


def sc_rudolph(t):
    f = blank()
    # round red nose in the middle of the muzzle; blinks on/off (off = brown, so the face stays whole)
    snow(f, t, n=6, seed=12)  # behind Rudolph, so flakes never sit on his face
    spr(f, RUDOLPH, 13, 0, X=RED if t % 2 == 0 else 'N')
    return f


def sc_snowman(t):
    f = blank()
    snow(f, t, n=12, seed=17)
    spr(f, SNOWMAN, 15, 0)
    arm = t % 4 < 2  # waving stick arm
    for i in range(4):
        put(f, 24 + i, (7 - i) if arm else (8 - i // 2), ORG)
    for i in range(3):
        put(f, 14 - i, 8 + (i // 2), ORG)
    return f


def sc_gingerbread(t):
    f = blank()
    for k, x in enumerate((2, 15, 29)):
        pose = GINGER[(t + k) % 2]
        spr(f, pose, x, (t + k) % 2 * 0)
    return f


def sc_stockings(t):
    f = blank()
    for x in range(W):
        put(f, x, 0, GOLD)
    for k, x in enumerate((3, 13, 23, 33)):
        dy = 1 + ((t + k) % 2)
        spr(f, STOCKING, x, dy, G=[GREEN, GOLD, WHITE, GREEN][k])
    return f


def sc_wreath(t):
    f = blank()
    wreath(f, 19.5, 5.5, t)
    for x, c in ((3, RED), (34, GOLD)):
        if (t + (x > 20)) % 2 == 0:
            spr(f, ORNAMENT, x, 3, X=c)
    return f


def sc_chimney(t):
    f = blank()
    block(f, 14, 7, 12, 5, RED)
    for y in (8, 10):
        for x in range(14, 26, 3):
            put(f, x, y, WHITE)
    block(f, 13, 6, 14, 1, WHITE)
    cols = [GREEN, BLUE, MAG, GOLD]
    for k in range(2):
        p = (t + k * 5) % 10
        if p < 7:
            present(f, 17, -6 + p * 1.5, cols[(k + t // 5) % 4])
    santa(f, 27, y=-4 + (t % 2))
    return f


def sc_flash_hits(t):
    seq = [RED, K, GREEN, K, WHITE, K, GOLD, K, RED, K]
    f = fill(seq[t]) if seq[t] != K else blank()
    if seq[t] == K:
        spr(f, STAR, 16, 2)
    return f


def sc_starry(t):
    f = blank()
    r = random.Random(77)
    for i in range(16):
        x, y = r.randrange(W), r.randrange(H)
        if (i + t // 2) % 3:
            put(f, x, y, [WHITE, GOLD, ICE][i % 3])
    spr(f, STAR, 16, 2, Y=GOLD if t % 4 < 2 else WHITE)
    return f


def sc_gentle_snow(t):
    f = blank()
    snow(f, t, n=14, seed=41, speed=1.2, cols=(WHITE, ICE))
    return f


def sc_tree_build(t):
    f = blank()
    snow(f, t, n=6, seed=8)
    tree(f, 14, lights=int(t * 1.5), t=0, star=GOLD if t >= 8 else GREEN)
    return f


def sc_reindeer_gallop(t):
    f = blank()
    r = random.Random(7)
    for _ in range(10):
        x0, y = r.randrange(W), r.randrange(0, 6)
        put(f, (x0 - t * 4) % W, y, WHITE)
    for k, x in enumerate((2, 15, 28)):
        spr(f, REINDEER[(t + k) % 2], x, 6 + (t + k) % 2)
    for i in range(0, W, 6):
        block(f, (i - t * 4) % W, 11, 2, 1, ICE)
    return f


def sc_presents_bounce(t):
    f = blank()
    cols = [RED, GREEN, BLUE, MAG, GOLD]
    for k, x in enumerate((1, 9, 17, 25, 33)):
        y = 5 - (2 if (t + k) % 2 == 0 else 0)
        present(f, x, y, cols[k])
    return f


def sc_santa_finale(t):
    f = sc_rock_finale(t) if False else blank()
    if t % 5 == 0:
        f = fill(GOLD)
    tree(f, 14, t=t)
    for bx, st, c in ((5, 0, RED), (34, 3, GREEN), (5, 6, WHITE), (34, 8, GOLD)):
        a = (t - st) % N
        if a < 3:
            burst(f, bx, 4, (a + 1) * 1.5, c, n=8)
    return f


SMALL_NOTE = ["..X", "..X", "XXX", "XX."]
BLACK_AFTER = {0, 1, 3, 4, 5}  # white-key index (mod 7) followed by a black key


def piano_keyboard(f, white_press=None, black_press=None, top=5):
    white_press = white_press or {}; black_press = black_press or {}
    for k in range(10):                      # 10 white keys, 4 px each
        block(f, k * 4, top, 4, H - top, white_press.get(k, WHITE))
    for k in range(9):                       # black keys straddle the boundary, 2 px wide
        if k % 7 in BLACK_AFTER:
            block(f, k * 4 + 3, top, 2, 4, black_press.get(k, K))
    block(f, 0, top - 1, W, 1, GOLD)        # piano case edge


def sc_piano_boogie(t):
    f = blank()
    left = [0, 2, 3, 4, 3, 2, 0, 2, 3, 4]                     # red walking bass
    right = [(6, 8), (), (6, 8), (7, 9), (), (6, 8), (7, 9), (), (6, 8), ()]  # green chords
    wp = {left[t]: RED}
    for k in right[t]:
        wp[k] = GREEN
    bp = {7: GREEN} if t in (4, 9) else {}
    piano_keyboard(f, wp, bp)
    spr(f, SMALL_NOTE, left[t] * 4, 0 - (t % 2), X=RED)
    if right[t]:
        spr(f, SMALL_NOTE, right[t][0] * 4 + 3, 0 - (t % 2), X=GREEN)
    return f


def sc_nutcracker_piano(t):
    import nutrocker2 as n2
    f = blank()
    # upright piano: gold outline lid/body, keyboard below
    block(f, 10, 1, 30, 1, GOLD); block(f, 10, 1, 1, 7, GOLD); block(f, 39, 1, 1, 7, GOLD)
    keys = {}
    hand_key = [0, 2, 4, 2, 1, 3, 5, 3, 6, 4][t]
    col = RED if t % 2 == 0 else GREEN
    keys[hand_key] = col
    for k in range(8):
        block(f, 10 + k * 4, 8, 4, 4, keys.get(k, WHITE))
    for k in range(7):
        if k % 7 in BLACK_AFTER:
            block(f, 10 + k * 4 + 3, 8, 2, 2, K)
    block(f, 10, 7, 30, 1, GOLD)
    # notes rising inside the piano body
    for i in range(2):
        p = (t + i * 5) % 10
        spr(f, SMALL_NOTE, 14 + i * 12 + (hand_key % 3), 5 - p * 0.5, X=[RED, GREEN][(i + t) % 2])
    # nutcracker (full figure) with blue eyes, arm reaching the pressed key
    sprite(f, n2.SOLDIER + [" BB BB ", " BB BB "], 1, 0, remap={'S': SK})
    put(f, 3, 4, BLUE); put(f, 5, 4, BLUE)
    hx = 10 + hand_key * 4 + 1
    for x in range(8, hx):
        put(f, x, 7, RED)
    block(f, hx, 7, 2, 2, SK)
    return f


def _guitarist(f):
    import nutrocker2 as n2
    n2.soldier(f, 4, shades=True)
    sprite(f, [" YYYYY ", "YYYYYYY", "YYYYYYY", "YYYYYYY", " YYYYY "], 6, 7)
    for i in range(14):
        x, y = 13 + i, 8 - i * 0.5
        put(f, x, y, ORG); put(f, x, y + 1, ORG)
    block(f, 27, 1, 3, 2, WHITE)


RAINBOW = [RED, ORG, GOLD, GREEN, CYAN, BLUE, PURPLE, MAG]
FLASH = [RED, GREEN, MAG, CYAN, GOLD]


def _silhouette_on(bg, fig):
    f = fill(bg)
    for y in range(H):
        for x in range(W):
            if fig[y][x] != K:
                f[y][x] = K
    return f


def sc_guitar_shred(t):
    fig = blank(); _guitarist(fig)
    if t % 2 == 1:
        return _silhouette_on(FLASH[(t // 2) % len(FLASH)], fig)
    f = blank()
    r = random.Random(t)
    for k in range(6):  # rays fanning out from the headstock
        ty = r.uniform(-1, 12); c = RAINBOW[(k + t) % len(RAINBOW)]
        for i in range(12):
            x = 30 + i; y = 2 + (ty - 2) * i / 11
            put(f, x, y, c)
    for k in range(8):  # sparks
        block(f, r.randrange(16, 39), r.randrange(0, 11), 2, 2, RAINBOW[r.randrange(8)])
    for y in range(H):
        for x in range(W):
            if fig[y][x] != K:
                f[y][x] = fig[y][x]
    return f


def sc_grand_finale(t):
    if t % 2 == 0:  # full-screen colour flash with the tree cut out
        fig = blank(); tree(fig, 14)
        return _silhouette_on([WHITE, RED, GREEN, GOLD, MAG][t // 2], fig)
    f = blank()
    flames(f, 0, 8, t, 1); flames(f, 32, 40, t, 2)
    r = (t // 2) * 3 + 3
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - 19.5) * 0.6, y - 1)
            if abs(d - r) < 1.0:
                f[y][x] = RAINBOW[(x // 3 + t) % len(RAINBOW)]
    rr = random.Random(t)
    for k in range(6):
        block(f, rr.randrange(8, 31), rr.randrange(0, 11), 2, 2, RAINBOW[rr.randrange(8)])
    tree(f, 14, t=t, star=WHITE if t % 4 == 1 else GOLD)
    return f
