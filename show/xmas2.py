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
# 5-wide body, 2-row legs; X / Z are the two gumdrop buttons (coloured per gingerbread person)
GINGER = [
    ["   NNN   ", "  NNNNN  ", "  NWNWN  ", "  NNNNN  ", "N NWWWN N", "NNNNNNNNN", "  NNXNN  ",
     "  NNNNN  ", "  NNZNN  ", "  NNNNN  ", " NN   NN ", " NN   NN "],
    ["N  NNN  N", "N NNNNN N", "N NWNWN N", "NNNNNNNNN", "  NWWWN  ", "  NNNNN  ", "  NNXNN  ",
     "  NNNNN  ", "  NNZNN  ", "  NNNNN  ", "  NN  NN ", "  NN   NN"],
]
MINI_PRESENT = [" Y Y ", "XXYXX", "YYYYY", "XXYXX"]
BUTTONS = [(RED, GREEN), (WHITE, RED), (GREEN, WHITE)]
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
HO_SEQ = ['L', 'R', 'L', None, None, 'R', 'L', 'R', None, None]


H_ = ["XX  XX", "XX  XX", "XX  XX", "XXXXXX", "XXXXXX", "XX  XX", "XX  XX", "XX  XX"]
O_ = [" XXXX ", "XXXXXX", "XX  XX", "XX  XX", "XX  XX", "XX  XX", "XXXXXX", " XXXX "]
M_ = ["XX   XX", "XXX XXX", "XXXXXXX", "XX X XX", "XX   XX", "XX   XX", "XX   XX", "XX   XX"]
E_ = ["XXXXX", "XXXXX", "XX   ", "XXXX ", "XXXX ", "XX   ", "XXXXX", "XXXXX"]
R_ = ["XXXXX ", "XXXXXX", "XX  XX", "XXXXXX", "XXXXX ", "XX XX ", "XX  XX", "XX  XX"]
Y_ = ["XX  XX", "XX  XX", "XX  XX", "XXXXXX", " XXXX ", "  XX  ", "  XX  ", "  XX  "]
X_ = ["XX  XX", "XX  XX", " XXXX ", "  XX  ", "  XX  ", " XXXX ", "XX  XX", "XX  XX"]
A_ = [" XXXX ", "XXXXXX", "XX  XX", "XX  XX", "XXXXXX", "XXXXXX", "XX  XX", "XX  XX"]
S_ = [" XXXXX", "XXXXXX", "XX    ", "XXXXX ", " XXXXX", "    XX", "XXXXXX", "XXXXX "]
HO_W = [H_, O_]
MERRY = [M_, E_, R_, R_, Y_]
XMAS = [X_, M_, A_, S_]


def word(f, letters, y0, x0=None, swap=0):
    """Letters alternate red / green (swap=1 starts green), 1-px gap between letters, 1-px white outline around the
    outside of each letter. Outline uses 4-neighbours and skips each letter's own box, so gaps and holes stay dark."""
    width = sum(len(g[0]) for g in letters) + len(letters) - 1
    if x0 is None:
        x0 = (W - width) // 2
    lit, boxes, x = {}, [], 0
    for i, g in enumerate(letters):
        w = len(g[0]); c = (RED, GREEN)[(i + swap) % 2]
        boxes.append((x, x + w))
        for yy, r in enumerate(g):
            for xx, ch in enumerate(r):
                if ch != ' ':
                    lit[(x + xx, yy)] = c
        x += w + 1
    hgt = len(letters[0])
    inside = lambda px, py: 0 <= py < hgt and any(a <= px < b for a, b in boxes)
    for px in range(-1, width + 1):
        for py in range(-1, hgt + 1):
            if (px, py) in lit or inside(px, py):
                continue
            if any((px + dx, py + dy) in lit for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                put(f, x0 + px, y0 + py, WHITE)
    for (px, py), c in lit.items():
        put(f, x0 + px, y0 + py, c)


HO = ["XX  XX  XXXX ", "XX  XX XXXXXX", "XX  XX XX  XX", "XXXXXX XX  XX", "XXXXXX XX  XX",
      "XX  XX XX  XX", "XX  XX XXXXXX", "XX  XX  XXXX "]


def ho_word(f, x0, y0):
    from thin import thin_text
    thin_text(f, "HO", y0, x0=x0)


HO_TEXT = [None, "HO", "HO HO", "HO HO HO", "HO HO HO", None, "HO", "HO HO", "HO HO HO", None]


def sc_santa_ho(t):
    """Santa laughing, then HO / HO HO / HO HO HO building up on its own (one word per beat, thin letters, H red /
    O green), then Santa again. Text and Santa never share a frame: 'HO (Santa) HO' read as 'NO HO'."""
    f = blank()
    text = HO_TEXT[t]
    if text is None:
        santa(f, 13, mouth=True, wink=t in (5, 9))
        return f
    from thin import thin_text, T4, _width
    x0 = (W - _width("HO HO HO", T4, 1)) // 2            # fixed start: each HO appears to the right of the last
    thin_text(f, text, 2, gap=1, x0=x0, swap=1 if t == 4 else 0)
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
        b1, b2 = BUTTONS[k]
        spr(f, pose, x, 0, X=b1, Z=b2)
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
    cols = [GREEN, BLUE, MAG, GOLD]
    for k in range(2):  # small presents drop in above the chimney and sink into it
        p = (t + k * 5) % 10
        if p < 8:
            spr(f, MINI_PRESENT, 15 + k * 5, -4 + p, X=cols[(k + t // 5) % 4])
    block(f, 14, 5, 12, 7, RED)                      # taller chimney: cap row 4, body rows 5-11 (was cap 6)
    for y in (6, 8, 10):                             # brick mortar, staggered
        for x in range(15 + (y // 2) % 2 * 2, 26, 4):
            put(f, x, y, WHITE)
    block(f, 13, 4, 14, 1, WHITE)                     # snow cap
    santa(f, 27, y=-4 + (t % 2))
    mini_shred(f, t)
    return f


def mini_shred(f, t):
    """Small guitar in the left 13 columns, shredding: body flashes red/green, rainbow sparks fly off the neck."""
    body = [" XXXXX ", "XXXXXXX", "XXXXXXX", "XXXXXXX", " XXXXX "]
    spr(f, body, 0, 7, X=(RED, GREEN)[(t // 2) % 2] if t % 2 else GOLD)
    for i in range(8):                                   # 2-px neck up to the headstock
        x, y = 5 + i * 0.75, 8 - i
        put(f, x, y, ORG); put(f, x + 1, y, ORG)
    block(f, 11, 0, 2, 2, WHITE)
    r = random.Random(200 + t)
    for k in range(4):                                   # sparks
        block(f, r.randrange(0, 4) + (k % 2) * 7, r.randrange(0, 5), 2, 2, RAINBOW[(t + k * 2) % len(RAINBOW)])
    if t % 2 == 0:                                       # strum burst from the body
        for a in range(5):
            ang = -math.pi / 2 + (a - 2) * 0.55
            put(f, 3 + 5 * math.cos(ang) * 1.2, 9 + 4 * math.sin(ang), WHITE)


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


ICONS = [(STAR, {'Y': GREEN}, 8), (BELL, {}, 8), (PRESENT, {'X': RED}, 6), (ORNAMENT, {'X': GREEN}, 6), (STOCKING, {}, 6)]


def sc_icons_pop(t):
    """One Christmas icon pops on per beat (star, bell, present, ornament, stocking), then all five dance."""
    f = blank()
    for i, ((rows, remap, w), x) in enumerate(zip(ICONS, (0, 9, 18, 26, 34))):
        if t >= i:
            if t < 5:
                dy = 0
            else:
                dy = (t + i) % 2                       # neighbours bob in opposite directions
            y = (12 - len(rows)) // 2 + dy
            if t == i:                                 # the newest icon flashes white for its first beat
                spr(f, rows, x, y, **{k: WHITE for k in 'RGYXWS'})
            else:
                spr(f, rows, x, y, **remap)
    return f


def sc_fireworks_big(t):
    """Bigger, flashier finale: colour flashes, big overlapping shells across the whole net, glitter, lit tree."""
    import random as _r
    fills = {0: GOLD, 3: RED, 5: WHITE, 8: GREEN}
    f = fill(fills[t]) if t in fills else blank()
    shells = [(7, 5, 0, RED), (32, 5, 1, GREEN), (20, 4, 3, MAG), (10, 6, 5, GOLD), (30, 6, 6, CYAN), (20, 5, 8, WHITE)]
    for cx, cy, st, c in shells:
        a = (t - st) % 10
        if a < 4:
            burst(f, cx, cy, 1.5 + a * 2.0, c, n=14, sx=1.6, sy=0.8)
            if a == 0:
                block(f, cx - 1, cy - 1, 2, 2, WHITE)
    rr = _r.Random(77 + t)
    for _ in range(10):
        put(f, rr.randrange(W), rr.randrange(H), [WHITE, GOLD][rr.randrange(2)])
    tree(f, 14, t=t * 2)
    return f



# ---------------- Christmas Eve show: one-shot builds (frame times in seconds, see shows.py)
def sc_tree_build_once(t):
    """Tree lights come on and never go back to unlit: no lights at frame 0, all 13 by frame 8, star at 8-9."""
    f = blank()
    snow(f, t, n=6, seed=8)
    tree(f, 14, lights=min(len(TREE_LIGHTS), round(t * 13 / 8)), t=0,
         star=GREEN if t < 8 else (GOLD if t == 8 else WHITE))
    return f


def sc_wreath_build(t):
    """Bare wreath (held until the build starts), then berries one per frame, bow, side ornaments, sparkle."""
    f = blank()
    cx, cy = 19.5, 5.5
    for y in range(H):
        for x in range(W):
            if 3.0 <= math.hypot((x - cx) / 1.25, y - cy) <= WREATH_R + 0.6:
                f[y][x] = GREEN
    for i in range(min(8, t)):
        a = i * math.pi / 4 - math.pi / 2
        put(f, cx + 3.9 * 1.25 * math.cos(a), cy + 3.9 * math.sin(a), [RED, GOLD][i % 2])
    if t >= 5:
        block(f, cx - 2, cy + 3, 4, 2, RED)            # bow
    if t >= 7:
        spr(f, ORNAMENT, 3, 3, X=RED); spr(f, ORNAMENT, 31, 3, X=GOLD)
    if t >= 9:
        burst(f, cx, cy, 7, WHITE, n=16, sx=1.7, sy=0.8)
    return f


def sc_star_rises_once(t):
    """Star rises from the bottom and slows as it nears the top (frames get longer as the music fades)."""
    f = blank()
    snow(f, t, n=8, seed=9, speed=-1.2, cols=(GOLD, WHITE))
    e = 1 - (1 - t / 9) ** 2                            # ease-out: big steps first, tiny steps at the top
    spr(f, STAR, 16, round(8 - 7 * e))
    return f


FLY = [["     Y Y ", "      NNR", "NNNNNNN  ", "NNNNNNN  ", "N     N  ", "N      N "],
       ["     Y Y ", "      NNR", "NNNNNNN  ", "NNNNNNN  ", " N    N  ", "N       N"]]


def sc_reindeer_fly(t):
    """Three reindeer flying in a wave across the night sky (legs stretched, no galloping); lead has the red nose."""
    f = blank()
    r = random.Random(7)
    for _ in range(12):
        x0, y = r.randrange(W), r.randrange(0, H)
        put(f, (x0 - t * 4) % W, y, WHITE)
    for k, x in enumerate((1, 14, 27)):
        y = 3 + round(2 * math.sin(2 * math.pi * t / 10 + k * 0.9))
        spr(f, FLY[(t // 2 + k) % 2], x, y, **({} if k == 2 else {'R': DEER}))
    return f


def sc_spiral_build(t):
    """Candy-cane spiral alternating with a gold star burst that grows each time; frames speed up (see shows.py)."""
    if t % 2 == 0:
        f = blank()
        for y in range(H):
            for x in range(W):
                v = (x + y - t * 2) % 10
                f[y][x] = RED if v < 4 else (WHITE if v < 7 else K)
        return f
    f = blank()
    k = t // 2                                          # 0..4: bigger every time
    for i in range(k + 1):
        burst(f, 19.5, 5.5, 5 + i * 1.8, [WHITE, RED, GREEN, GOLD, WHITE][i], n=18, sx=1.8, sy=0.75)
    spr(f, STAR, 16, 2)
    return f


def sc_tree_lights_out(t):
    """Lit snowy tree; lights go out, then the star, then the tree fades away to black (by removing pixels,
    since dim colours render bright on the net)."""
    f = blank()
    nl = len(TREE_LIGHTS)
    if t <= 4:
        snow(f, t, n=18 - t * 4, seed=5)
        tree(f, 14, lights=round(nl * (1 - t / 4)), t=0, star=GOLD)
    elif t == 5:
        tree(f, 14, lights=0, t=0, star=K)
    elif t <= 8:
        tree(f, 14, lights=0, t=0, star=K)
        keep = {6: 0.55, 7: 0.25, 8: 0.08}[t]
        rr = random.Random(40)
        for y in range(H):
            for x in range(W):
                if f[y][x] != K and rr.random() > keep:
                    f[y][x] = K
    return f



SP_BLOCKS = 6       # alternating 4-frame runs: spiral, peppermints, spiral, peppermints, spiral, peppermints
SP_RUN = 4
SP_SECS = [d for d in (0.8, 0.65, 0.55, 0.5, 0.45, 0.4) for _ in range(SP_RUN)]
SP_SECS[-1] += 1.9  # hold the last frame past the next cue


def peppermint(f, cx, cy, rot):
    """Round red/white peppermint swirl (8 sectors) rotated by rot radians."""
    for y in range(H):
        for x in range(W):
            dx, dy = (x - cx) / 1.25, y - cy
            r = math.hypot(dx, dy)
            if r <= 4.8:
                sec = int(((math.atan2(dy, dx) + rot) % (2 * math.pi)) / (math.pi / 4))
                f[y][x] = WHITE if r < 1.2 else (RED if sec % 2 == 0 else WHITE)


def sc_spiral_peppermints(i):
    """24 frames: a MOVING candy-cane spiral alternating with three rolling peppermints, every run faster
    (frame times in SP_SECS), building momentum into the next section."""
    block_ = i // SP_RUN
    f = blank()
    if block_ % 2 == 0:
        for y in range(H):
            for x in range(W):
                v = (x + y - i * 2) % 10
                f[y][x] = RED if v < 4 else (WHITE if v < 7 else K)
        return f
    shift = i * 2                                       # roll left-to-right, spinning as they roll
    for k in range(3):
        cx = (k * 13.3 + 6.5 + shift) % 40
        peppermint(f, cx, 5.5, -shift / 6.0 + k)
        if cx > 34:                                     # wrap: draw the part coming back in on the left
            peppermint(f, cx - 40, 5.5, -shift / 6.0 + k)
    return f
