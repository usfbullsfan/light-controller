"""Christmas Can-Can (Straight No Chaser): scenes that follow what the lyrics are about (shopping, the same songs on
repeat, decorations in October, the mall, eggnog, the kick line, the tree/lights/presents list, Christmas sweaters,
the dreidel, Hanukkah and Kwanzaa), plus one generic group of singers (not likenesses of anyone)."""
from xmas2 import *
from parade import big_tree, chase, mask_of, lit, CHASE
import nutrocker2 as n2

NOTE_COLS = [RED, GREEN, GOLD, WHITE, CYAN]


def sc_harmony_notes(t):
    """A cappella intro: notes drifting up, a few twinkles."""
    f = blank()
    r = random.Random(3)
    for k in range(6):
        x = 1 + k * 7 + r.randrange(2)
        y = 11 - ((t + k * 3) % 10) * 1.2
        n2.bignote(f, x, y, NOTE_COLS[k % len(NOTE_COLS)])
    for k in range(5):
        if (t + k) % 3 == 0:
            put(f, r.randrange(W), r.randrange(H), WHITE)
    return f


def sc_christmas_cheer(t):
    f = blank()
    big_tree(f, 19, t)
    for k, (x0, dirx) in enumerate(((13, -1), (25, 1))):
        p = (t + k * 5) % 10
        n2.bignote(f, x0 + dirx * p * 1.3 - (4 if dirx < 0 else 0), 6 - p * 0.6, NOTE_COLS[(t // 2 + k) % 4])
    return f


BAG = ["  WWW  ", " W   W ", "XXXXXXX", "XXXXXXX", "XXWWWXX", "XXXXXXX", "XXXXXXX", "XXXXXXX"]


def sc_shopping_bags(t):
    f = blank()
    for k, (x, c) in enumerate(((1, RED), (11, GREEN), (21, GOLD), (31, MAG))):
        hop = 2 if (t + k) % 2 == 0 else 3
        spr(f, BAG, x, hop + (1 if k % 2 else 0) - 1, X=c)
    return f


RADIO = ["    WWWWWWWWWWWWWWWW    ",
         "    W              W    ",
         "BBBBBBBBBBBBBBBBBBBBBBBB",
         "BBBBBBBBBBBBBBBBBBBBBBBB",
         "BBYYYYYBBWWWWWWBBYYYYYBB",
         "BYYYYYYYBWWWWWWBYYYYYYYB",
         "BYYYYYYYBBBBBBBBYYYYYYYB",
         "BBYYYYYBBBBBBBBBBYYYYYBB",
         "BBBBBBBBBBBBBBBBBBBBBBBB"]


def sc_radio_repeat(t):
    """The same songs on repeat: a boombox with pulsing speakers, notes pouring out both sides."""
    f = blank()
    pulse = t % 2 == 0
    spr(f, RADIO, 8, 2, Y=(GOLD if pulse else RED))
    if pulse:
        for cx in (12, 27):
            block(f, cx - 1, 6, 3, 2, WHITE)
    for k, x in enumerate((2, 33)):
        p = (t + k * 5) % 10
        n2.bignote(f, x + (p * 0.3 if k else -p * 0.3), 7 - p * 0.8, NOTE_COLS[(k + t // 3) % 4])
    # a little "repeat" arrow chasing around the tape window
    loop = [(17, 6), (18, 6), (19, 6), (20, 6), (21, 6), (22, 6), (22, 7), (17, 7)]
    put(f, *loop[t % len(loop)], RED)
    return f


C_ = [" XXXXX", "XXXXXX", "XX    ", "XX    ", "XX    ", "XX    ", "XXXXXX", " XXXXX"]
T_ = ["XXXXXX", "XXXXXX", "  XX  ", "  XX  ", "  XX  ", "  XX  ", "  XX  ", "  XX  "]
OCT = [O_, C_, T_]


def plastic_tree(f, x):
    spr(f, TREE, x, 0, Y=GOLD)
    block(f, x + 3, 11, 5, 1, WHITE)                               # store shelf
    spr(f, ["WW", "WW"], x + 9, 7, W=WHITE)                        # price tag


def sc_october_trees(t):
    """Christmas in October: OCT flashes (red/green, white outline) between plastic trees on store shelves."""
    f = blank()
    if t in (0, 1, 4, 5, 8):
        from thin import thin_text
        thin_text(f, "OCT", 2, swap=t % 2, gap=2)
        return f
    for x in (1, 14, 27):
        plastic_tree(f, x)
    return f


CART = ["W          ",
        " WWWWWWWWWW",
        " W XYZXYZW ",
        "  WXYZXYZW ",
        "  WWWWWWWW ",
        "  W     W  ",
        " RR    RR  "]


def sc_mall_rush(t):
    """Shopping cart racing through the mall with speed lines and bags flying."""
    f = blank()
    x = -5 + t * 4.4
    for k in range(4):                                             # speed lines behind the cart
        block(f, x - 4 - k * 3, 4 + k * 2 % 6, 3, 1, WHITE if k % 2 else GOLD)
    spr(f, CART, x, 3, X=RED, Y=GREEN, Z=GOLD)
    for k in range(3):                                             # bags tumbling out
        bx = x - 6 - k * 6
        spr(f, ["XXX", "XXX"], bx, 1 + (t + k) % 3, X=[MAG, CYAN, GOLD][k])
    return f


MUG = [" WWWWWW  ", " YYYYYY  ", "XXXXXXXXX", "XXXXXX XX", "XXXXXX XX", "XXXXXXXX ", "XXXXXX   ", " XXXX    "]


def sc_eggnog(t):
    """Two mugs of eggnog clinking on the beat, with steam and a sparkle at the clink."""
    f = blank()
    clink = t % 2 == 0
    gap = 0 if clink else 3
    spr(f, [r[::-1] for r in MUG], 9 - gap, 3, X=RED, Y=GOLD)      # handle on the left
    spr(f, MUG, 22 + gap, 3, X=GREEN, Y=GOLD)                       # handle on the right
    if clink:
        burst(f, 19.5, 3, 3, WHITE, n=8, sx=1.4, sy=0.8)
    for k, sx in enumerate((11 - gap, 27 + gap)):                  # steam
        for i in range(3):
            put(f, sx + ((i + t + k) % 2), 2 - i, WHITE)
    return f


def dancer(f, x, kick, skirt, y=0):
    """Can-can dancer, 8 wide x 12 tall. kick = 'R', 'L' or None (both legs down)."""
    spr(f, ["  SS  ", "  SS  ", " XXXX ", "  XX  ", "S XX S"], x + 1, y, S=SK, X=skirt)
    spr(f, [" WWWWWW ", "XXXXXXXX"], x, y + 5, X=skirt)            # petticoat + skirt
    if kick is None:
        for lx in (2, 5):
            block(f, x + lx, y + 7, 1, 4, SK)
        return
    stand = 2 if kick == 'R' else 5
    block(f, x + stand, y + 7, 1, 5, SK)
    hip, toe = (x + 5, y + 7), ((x + 9, y + 2) if kick == 'R' else (x - 2, y + 2))
    hx = hip[0] if kick == 'R' else x + 2
    line(f, hx, hip[1], toe[0], toe[1], SK); line(f, hx, hip[1] + 1, toe[0], toe[1] + 1, SK)   # 2-px thick leg
    put(f, toe[0], toe[1] - 1 + 0, RED)                             # shoe
    if kick == 'R':
        spr(f, ["WWWW"], x + 3, y + 7, W=WHITE)                     # petticoat flips up
    else:
        spr(f, ["WWWW"], x + 1, y + 7, W=WHITE)



def dude(f, x, kick, jacket, y=0, walk=None):
    """Kick-line guy, 8 wide: jacket (red/green), white shirt, gold bow tie, blue trousers, white shoes.
    kick = 'R' / 'L' / None; walk = 0/1 for a walking stride instead."""
    spr(f, ["  SS  ", "  SS  ", "XXYYXX", "XXWWXX", "XXWWXX", " XXXX "], x + 1, y, S=SK, X=jacket)
    if walk is not None:
        a, b = ((2, 5), (3, 4))[walk]
        for lx in (a, b):
            block(f, x + lx, y + 6, 1, 5, BLUE)
        put(f, x + a, y + 11, WHITE); put(f, x + b + 1, y + 11, WHITE)
        return
    if kick is None:
        for lx in (2, 5):
            block(f, x + lx, y + 6, 1, 5, BLUE); put(f, x + lx, y + 11, WHITE)
        return
    stand = 2 if kick == 'R' else 5
    block(f, x + stand, y + 6, 1, 5, BLUE); put(f, x + stand, y + 11, WHITE)
    hx, toe = (x + 5, (x + 9, y + 2)) if kick == 'R' else (x + 2, (x - 2, y + 2))
    line(f, hx, y + 6, toe[0], toe[1], BLUE); line(f, hx, y + 7, toe[0], toe[1] + 1, BLUE)   # 2-px leg
    put(f, toe[0], toe[1] - 1, WHITE)                                               # shoe


def arms(f, xs, y=2):
    """Arms linked over the shoulders between neighbours."""
    for a, b in zip(xs, xs[1:]):
        for x in range(a + 7, b + 1):
            put(f, x, y, SK)


def sc_kick_line(t):
    """Four guys kicking (alternating); from frame 11 ("not going to do the kick line") the one on the right
    walks off while the other three keep kicking. 15 frames, one per beat."""
    f = blank()
    xs = [1, 11, 21, 31]
    leaving = t >= 11
    stay = xs[:3] if leaving else xs
    arms(f, stay)
    for k, x in enumerate(stay):
        dude(f, x, ['R', None, 'L', None][(t + (k % 2)) % 4], (RED, GREEN)[k % 2])
    if leaving:
        dude(f, 31 + (t - 10) * 3, None, GREEN, walk=t % 2)
    return f


def sc_kick_line_finale(t):
    """Faster, flashier kick line: all kick together, jackets change colour, spotlights flash between them."""
    f = blank()
    cols = [RED, GREEN, GOLD, MAG, CYAN]
    xs = [1, 11, 21, 31]
    arms(f, xs)
    for k, x in enumerate(xs):
        dude(f, x, ['R', 'L'][t % 2] if t % 4 != 3 else None, cols[(k + t) % len(cols)])
    if t % 2 == 0:
        for sx in (9, 19, 29):
            spr(f, [" W ", "WWW", " W "], sx, 0, W=GOLD)
    return f


# "All you need is a tree, some lights, a thousand presents ..." one-shot build, frame times in shows.py
def sc_all_you_need(t):
    f = blank()
    if t >= 6:
        snow(f, t, n=14, seed=4)
    if t == 0:
        for x, y in ((8, 3), (19, 5), (31, 2)):
            put(f, x, y, WHITE)
        return f
    big_tree(f, 19, t, star=t >= 2, lights=t >= 2)
    if t >= 3:
        for k, (x, c) in enumerate(((4, RED), (30, GREEN), (9, GOLD))):
            spr(f, ["XXXX", "XXXX", "XXXX"], x, 8, X=c)
    if t >= 4:
        for k, (x, c) in enumerate(((25, MAG), (34, BLUE), (0, CYAN))):
            spr(f, ["XXXX", "XXXX", "XXXX"], x, 8, X=c)
        spr(f, ["XXX", "XXX"], 5, 6, X=BLUE); spr(f, ["XXX", "XXX"], 31, 6, X=RED)
    if t >= 5:
        for x in (5, 31, 10, 26, 35, 1):
            put(f, x + 1, 7 + (1 if x in (10, 26, 35, 1) else 0) - (0 if x in (5, 31) else 0), WHITE)  # bows
    return f


def sc_ugly_sweater(t):
    """Christmas sweater knit on red: white bands, white/green zigzags, white dotted rows, big white snowflakes and
    small white stars between them, scrolling."""
    f = fill(RED)
    for x in range(W):
        f[0][x] = WHITE; f[11][x] = WHITE
        put(f, x, 1, WHITE if (x + t) % 4 < 2 else GREEN)
        put(f, x, 10, WHITE if (x - t) % 4 < 2 else GREEN)
        if (x + t) % 2 == 0:
            put(f, x, 2, WHITE); put(f, x, 9, WHITE)
    for k in range(4):
        cx = (k * 10 + t) % 40
        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, -2), (2, 2), (-2, 2), (2, -2), (-3, 0), (3, 0)):
            put(f, (cx + dx) % 40, 5.5 + dy, WHITE)
        sx = (cx + 5) % 40
        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
            put(f, (sx + dx) % 40, 5 + dy, WHITE if k % 2 else GREEN)
    return f


DREIDEL = ["    WW    ", "    WW    ", " XXXXXXXX ", " XXXXXXXX ", " XXXXXXXX ", " XXXXXXXX ",
           "  XXXXXX  ", "   XXXX   ", "    XX    "]


def sc_dreidel(t):
    """Spinning dreidel: a white stripe sweeps round the body, it wobbles, sparkles fly off."""
    f = blank()
    wob = [-1, 0, 1, 0][t % 4]
    x0 = 15 + wob
    spr(f, DREIDEL, x0, 1, X=BLUE)
    sx = x0 + 2 + (t * 2) % 7
    for y in range(3, 7):
        put(f, sx, y, WHITE); put(f, sx + 1, y, WHITE)
    r = random.Random(t)
    for _ in range(4):
        put(f, r.choice([r.randrange(2, 12), r.randrange(28, 38)]), r.randrange(1, 10), [WHITE, CYAN, GOLD][r.randrange(3)])
    return f


def singers(f, t):
    for k in range(7):
        x = 2 + k * 5.5
        bob = (t + k) % 2
        spr(f, ["SS", "SS"], x, 4 + bob, S=SK)
        spr(f, ["WXW", "WWW", "WWW", "WWW"], x - 0.5, 6 + bob, X=[RED, GREEN][k % 2])


def sc_singers(t):
    """The one appearance of a generic a cappella group: seven singers in white shirts and bow ties swaying,
    notes rising above them."""
    f = blank()
    if t % 4 >= 2:                                                 # alternate with FA LA LA
        from thin import thin_text
        thin_text(f, "FA LA LA", 2, swap=t % 2)
        return f
    singers(f, t)
    for k in range(3):
        p = (t + k * 3) % 9
        if p < 6:
            n2.bignote(f, 5 + k * 13, 3 - p * 0.5, NOTE_COLS[(k + t) % 4])
    return f


MEN_X = (3, 7, 11, 15, 23, 27, 31, 35)


def menorah(f, lit_n, t, x0=0, small=False):
    """9-branch menorah. lit_n: 0 = none, 1 = shamash, 2..9 = shamash + candles (left to right)."""
    block(f, x0 + 3, 8, 34, 1, GOLD)
    block(f, x0 + 19, 8, 2, 3, GOLD); block(f, x0 + 15, 11, 10, 1, GOLD)
    for x in MEN_X:
        block(f, x0 + x, 4, 2, 4, WHITE if x < 20 else WHITE)
    block(f, x0 + 19, 2, 2, 6, WHITE)                                # shamash, raised
    flames = [(19, 0)] + [(x, 2) for x in MEN_X]
    for i in range(min(lit_n, 9)):
        fx, fy = flames[i]
        put(f, x0 + fx, fy + (t % 2 == 0 and i % 2), GOLD); put(f, x0 + fx + 1, fy + 1, ORG)
        put(f, x0 + fx, fy + 1, GOLD); put(f, x0 + fx + 1, fy + (t % 2), GOLD)


def sc_menorah_lighting(t):
    """Hanukkah: shamash, then the eight candles light one by one (timed in shows.py)."""
    f = blank()
    menorah(f, t, t)
    return f


def kinara(f, t, x0=0):
    block(f, x0 + 4, 9, 32, 2, DEER)
    for i, c in enumerate((RED, RED, RED, None, GREEN, GREEN, GREEN)):
        x = x0 + 6 + i * 4 + (1 if i > 3 else 0) - (1 if i < 3 else 0)
        if c is None:                                                 # the black candle: white rim, dark centre
            block(f, x - 1, 3, 3, 6, WHITE); block(f, x, 4, 1, 4, K)
        else:
            block(f, x, 4, 2, 5, c)
        put(f, x, 2 + (t + i) % 2, GOLD); put(f, x + (1 if c else 0), 3, ORG)


def sc_holiday_trio(t):
    """Merry Christmas, Happy Hanukkah, Happy Kwanzaa: tree, menorah, kinara in turn, then all flash."""
    f = blank()
    k = t % 3 if t < 9 else 3
    if k == 0:
        big_tree(f, 19, t)
    elif k == 1:
        menorah(f, 9, t)
    elif k == 2:
        kinara(f, t)
    else:
        big_tree(f, 19, t); border_flash(f, t)
    return f


def border_flash(f, t):
    for x in range(W):
        put(f, x, 0, [RED, GREEN, GOLD][(x + t) % 3]); put(f, x, 11, [RED, GREEN, GOLD][(x - t) % 3])



# ---------------------------------------------------------------- 1:18 - 1:33 one-shot: fa la la -> Maine to
# California -> "most wonderful time" (frame times in shows.py: FALALA_SECS)
SMALL = {'M': ["X   X", "XX XX", "X X X", "X   X", "X   X"], 'E': ["XXX", "X  ", "XXX", "X  ", "XXX"],
         'C': ["XXX", "X  ", "X  ", "X  ", "XXX"], 'A': [" X ", "X X", "XXX", "X X", "X X"]}


def small_text(f, text, x, y, c):
    for ch in text:
        spr(f, SMALL[ch], x, y, X=c)
        x += len(SMALL[ch][0]) + 1


def coast_to_coast(f, k):
    """String of lights lighting from Maine (right) to California (left); k = 0..11."""
    small_text(f, "CA", 1, 0, WHITE)
    small_text(f, "ME", 30, 0, WHITE)
    n = min(W, int((k + 1) * W / 8))
    for x in range(W):
        y = 8 + round(math.sin((x + 2) * math.pi / 6.5))
        if W - 1 - x < n:
            put(f, x, y, LIGHT_COLS[(x + k) % len(LIGHT_COLS)])
            if W - 1 - x == n - 1:
                put(f, x, y - 1, WHITE)                      # the leading light


def snow_globe(f, k):
    """A snow globe with a little tree, snow swirling inside: the most wonderful time of the year."""
    cx, cy = 19.5, 4.8
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - cx) / 1.3, y - cy)
            if 5.0 <= d <= 5.7:
                f[y][x] = WHITE
    spr(f, ["  G  ", " GGG ", "GGGGG", "  O  "], 17, 4, G=GREEN, O=ORG)
    put(f, 19, 3, GOLD)
    block(f, 13, 10, 14, 2, RED); block(f, 13, 10, 14, 1, GOLD)
    r = random.Random(11)
    for i in range(9):
        a = r.random() * 6.28 + k * 0.7 * (1 if i % 2 else -1)
        rr = 1.5 + r.random() * 3
        x, y = round(cx + rr * 1.3 * math.cos(a)), round(cy + rr * math.sin(a))
        if math.hypot((x - cx) / 1.3, y - cy) < 4.8 and get(f, x, y) == K:
            put(f, x, y, WHITE)


def falala_maine_wonderful(i):
    f = blank()
    if i < 4:
        from thin import thin_text
        thin_text(f, "FA LA LA", 2, swap=i % 2)
    elif i < 16:
        coast_to_coast(f, i - 4)
    else:
        snow_globe(f, i - 16)
    return f


FALALA_SECS = [0.34] * 4 + [0.553] * 12 + [0.8] * 7 + [2.3]           # 78.63 -> 80.0 -> 86.64 -> 93.05 (+hold)


TAKEOUT = ["    YYYYY    ",
           "   Y     Y   ",
           " WWWWWWWWWWW ",
           "  WWWWWWWWW  ",
           "  WWRRRRRWW  ",
           "  WWRRRRRWW  ",
           "   WWWWWWW   ",
           "   WWWWWWW   ",
           "    WWWWW    "]


def sc_takeout(t):
    """Quick gag: a Chinese takeout box with chopsticks and steam (on screen for about two seconds)."""
    f = blank()
    hop = t % 2
    spr(f, TAKEOUT, 13, 3 - hop)
    line(f, 22, 3 - hop, 27, 0, GOLD); line(f, 23, 4 - hop, 28, 1, GOLD)     # chopsticks
    for k, x in enumerate((15, 19)):
        for i in range(2):
            put(f, x + ((i + t + k) % 2), 1 - i - hop, WHITE)
    return f



def curtain(f, k):
    """Theatre curtains closing from both sides (k = 0..7, closed at 7), gold valance and fringe, a spotlight on
    the stage until they meet: 'wait for our ending'."""
    open_w = round(19 * (1 - k / 7))                    # half-width of the opening
    if open_w > 3:
        for y in range(3, 11):
            for x in range(W):
                if math.hypot((x - 19.5) / 1.6, (y - 8) / 1.0) < 3.2:
                    f[y][x] = WHITE                      # spotlight pool
    for x in range(W):
        if x < 20 - open_w or x >= 20 + open_w:
            for y in range(1, 11):
                f[y][x] = GOLD if (x % 4 == 1) else RED   # folds
            f[11][x] = GOLD                               # fringe
    for x in range(W):                                    # valance with scallops
        f[0][x] = GOLD
        if x % 5 in (1, 2, 3):
            f[1][x] = RED


def falala_curtain(i):
    f = blank()
    if i < 9:
        from thin import thin_text
        thin_text(f, "FA LA LA", 2, swap=i % 2)
    else:
        curtain(f, i - 9)
    return f


FALALA_CURTAIN_SECS = [0.4] * 9 + [0.8] * 7 + [2.3]     # 2:08.25 fa la la -> 2:11.85 curtain closes -> menorah


# =====================================================================================================================
# Redo for the real net (Dec 22): it renders much chunkier than crisp dots, so: few big objects, 1-px lit lines on
# black, holes/gaps >= 2-3 px, no tiny interior detail, no stray white specks. Checked with tools/netsim.py.
THIN_NOTE = ["  XX ", "  X X", "  X  ", "  X  ", "XXX  ", "XX   "]


def note(f, x, y, c):
    spr(f, THIN_NOTE, x, y, X=c)


def sc_harmony_notes(t):
    """A cappella intro: four thin notes drifting up, no specks."""
    f = blank()
    for k in range(4):
        x = 3 + k * 10
        y = 11 - ((t + k * 2.5) % 10) * 1.4
        note(f, x, y, [RED, GREEN, GOLD, CYAN][k])
    return f


def sc_christmas_cheer(t):
    f = blank()
    big_tree(f, 19, t)
    for k, (x0, dirx) in enumerate(((11, -1), (26, 1))):
        p = (t + k * 5) % 10
        note(f, x0 + dirx * p * 1.0 - (4 if dirx < 0 else 0), 5 - p * 0.5, [RED, GREEN, GOLD, CYAN][(t // 2 + k) % 4])
    return f


BAG2 = [" XXXX ", "X    X", "X    X", "XXXXXXXX", "XXXXXXXX", "XXXXXXXX", "XXXXXXXX", "XXXXXXXX", "XXXXXXXX"]


def sc_shopping_bags(t):
    """Three big shopping bags with big hollow handles (hole 4 x 2), hopping in turn."""
    f = blank()
    for k, (x, c) in enumerate(((2, RED), (16, GREEN), (30, GOLD))):
        rows = [r if i >= 3 else " " + r for i, r in enumerate(BAG2)]
        spr(f, rows, x, 3 - (1 if (t + k) % 3 == 0 else 0), X=c)
    return f


BOOM = ["   XXXXXXXXXXXXXXXX   ",
        "   X              X   ",
        "   X              X   ",
        "BBBBBBBBBBBBBBBBBBBBBB",
        "BYYYYBBBBBBBBBBBBYYYYB",
        "BYYYYBBBBWWWWBBBBYYYYB",
        "BYYYYBBBBBBBBBBBBYYYYB",
        "BBBBBBBBBBBBBBBBBBBBBB"]


def sc_radio_repeat(t):
    """Boombox with a big hollow handle (hole 14 x 2), speakers pulsing, thin notes coming out both sides."""
    f = blank()
    spr(f, BOOM, 9, 2, X=WHITE, Y=GOLD if t % 2 == 0 else RED)
    for k, x in enumerate((2, 34)):
        p = (t + k * 5) % 10
        note(f, x, 6 - p * 0.6, [RED, GREEN, GOLD, CYAN][(k + t // 3) % 4])
    return f


CART2 = ["X               ",
         " X              ",
         "  XXXXXXXXXXXXXX",
         "  X            X",
         "   X          X ",
         "    X        X  ",
         "     XXXXXXXXX  ",
         "     X       X  ",
         "    RR      RR  "]


def sc_mall_rush(t):
    """A shopping cart drawn as a white outline (lit lines on black read well), two presents inside, racing across."""
    f = blank()
    x = -6 + t * 4.4
    spr(f, CART2, x, 2, X=WHITE, R=RED)
    spr(f, ["GGG", "GGG"], x + 5, 5, G=GREEN)
    spr(f, ["YYY", "YYY"], x + 10, 3, Y=GOLD)
    for k in range(2):                                      # two speed lines well behind
        block(f, x - 6 - k * 5, 4 + k * 3, 3, 1, GOLD)
    return f


MUG2 = ["WWWWWWW   ", "WWWWWWW   ", "XXXXXXXXXX", "XXXXXXX  X", "XXXXXXX  X", "XXXXXXX  X", "XXXXXXXXXX", "XXXXXXX   ",
        "XXXXXXX   "]


def sc_eggnog(t):
    """Two big mugs (white foam, big hollow handle on the outside) clinking, gold sparks well above."""
    f = blank()
    clink = t % 2 == 0
    gap = 0 if clink else 3
    spr(f, [r[::-1] for r in MUG2], 9 - gap, 3, X=RED)
    spr(f, MUG2, 21 + gap, 3, X=GREEN)
    if clink:
        for dx, dy in ((-4, -2), (0, -3), (4, -2)):
            put(f, 20 + dx, 3 + dy, GOLD); put(f, 20 + dx + 1, 3 + dy, GOLD)
    return f


SWEATER = ["      RRRRR    RRRRR      ",
           "    RRRRRRRRRRRRRRRRRR    ",
           "  RRRRRRRRRRRRRRRRRRRRRR  ",
           "RRRR  RRRRRRRRRRRRRR  RRRR",
           "RRR   RRRRRRRRRRRRRR   RRR",
           "RRR   RRRRRRRRRRRRRR   RRR",
           "RR    RRRRRRRRRRRRRR    RR",
           "WW    RRRRRRRRRRRRRR    WW",
           "      RRRRRRRRRRRRRR      ",
           "      WWWWWWWWWWWWWW      "]


def sc_ugly_sweater(t):
    """One big Christmas sweater: red body and sleeves, white cuffs and hem, a big green tree with a gold star on the
    chest; the ornaments blink and the sweater sways."""
    f = blank()
    x0 = 7 + [0, 1, 0, -1][t % 4]
    spr(f, SWEATER, x0, 1)
    cx = x0 + 13
    for i, w in enumerate((1, 3, 5, 7)):
        block(f, cx - w // 2, 3 + i, w, 1, GREEN)
    put(f, cx, 2, GOLD)
    put(f, cx - 2, 5, [GOLD, WHITE][t % 2]); put(f, cx + 2, 6, [WHITE, GOLD][t % 2])
    return f


def falala_maine_wonderful(i):
    """1:18 FA LA LA -> 1:20 ME (big) -> lights run right to left -> CA (big) -> 1:26 snow globe."""
    from thin import thin_text
    f = blank()
    if i < 4:
        thin_text(f, "FA LA LA", 2, swap=i % 2)
    elif i == 4:
        thin_text(f, "ME", 2, gap=2)
    elif i < 11:
        k = i - 5                                           # 0..5: garland lights up from the right
        n = int((k + 1) * W / 6)
        for x in range(0, W, 3):
            y = 5 + round(2 * math.sin((x + 2) * math.pi / 13))
            if W - 1 - x < n:
                put(f, x, y, LIGHT_COLS[(x // 3 + k) % len(LIGHT_COLS)])
    elif i == 11:
        thin_text(f, "CA", 2, gap=2)
    else:
        snow_globe2(f, i - 12)
    return f


FALALA_SECS = [0.34] * 4 + [1.2] + [0.7] * 6 + [1.24] + [0.8] * 7 + [2.3]   # 78.63 FA LA LA, 80.0 ME, 81.2 lights,
                                                                             # 85.4 CA, 86.64 snow globe (+hold)


def snow_globe2(f, k):
    """Big snow globe: white ring, solid green tree, a few snowflakes kept away from the tree, red/gold base."""
    cx, cy = 19.5, 4.8
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - cx) / 1.6, y - cy)
            if 4.5 <= d <= 5.1:
                f[y][x] = WHITE
    for i, w in enumerate((1, 3, 5, 7)):
        block(f, cx - w // 2, 2 + i, w, 1, GREEN)
    put(f, cx, 6, ORG); put(f, cx, 1, GOLD)
    block(f, 12, 10, 16, 2, RED); block(f, 12, 10, 16, 1, GOLD)
    for j, (sx, sy) in enumerate(((14, 2), (25, 3), (15, 6), (24, 6))):
        if (k + j) % 2 == 0:
            put(f, sx, sy + (k % 2), WHITE)


TAKEOUT2 = ["       YYYYYYYY       ",
            "     YY        YY     ",
            "    Y            Y    ",
            "   Y   WWWW  WWWW  Y  ",
            "   Y  WWWWWWWWWWWW Y  ",
            "   YWWWWWWWWWWWWWWWY  ",
            "    WWWWWWWRRWWWWWW   ",
            "     WWWWWRRRRWWWWW   ",
            "     WWWWWWRRWWWWWW   ",
            "      WWWRRRRRRWWW    ",
            "      WWWWRRRRWWWW    ",
            "      WWWWWWWWWWWW    "]


def sc_takeout(t):
    """Classic Chinese takeout box: white, folded flaps on top, wire handle arching over, red pagoda on the front;
    it rocks side to side."""
    f = blank()
    spr(f, TAKEOUT2, 9 + t % 2, 0)
    return f