"""You're a Mean One (Thurl Ravenscroft): a green, gross show that follows each insult in the lyrics (heel, cactus, eel,
banana peel, spiders, garlic, the long pole, termites, the seasick crocodile, the skunk, socks and gunk,
STINK/STANK/STUNK, the moldy tomato, the dump heap, the sandwich and the arsenic), with a green flash on every
refrain. No character art: the song's own images carry it. Real-net rules: few big objects, lit lines, gaps >= 2 px."""
from xmas2 import *
from thin import thin_text
import fancy as fl

sparkle = fl.sparkle
SLIME = (90, 255, 0)
STINK = (120, 255, 60)


def green_words(f, word, swap=0):
    thin_text(f, word, 2, swap=swap)
    for y in range(H):
        for x in range(W):
            if f[y][x] == RED:
                f[y][x] = WHITE


def stink_lines(f, x, y, t):
    for k in range(2):
        for i in range(4):
            put(f, x + k * 3 + ((i + t) % 2), y - i, STINK)


def words_scene(words):
    def sc(t):
        f = blank()
        green_words(f, words[t % len(words)], swap=t % 2)
        return f
    return sc


def sc_green_hit(t):
    """Refrain hit: the whole net flashes green, then green sparkles fade out."""
    if t == 0:
        return fill(GREEN)
    f = blank()
    r = random.Random(t)
    for k in range(max(0, 14 - t * 3)):
        put(f, r.randrange(W), r.randrange(H), [GREEN, SLIME, WHITE][k % 3])
    return f


HOUSES = [(1, 6, 7), (10, 4, 8), (20, 7, 6), (28, 5, 9)]


def sc_village(t):
    """Snowy village at night: little houses with glowing windows and lights along the roofs, snow falling."""
    f = blank()
    for x0, y0, w in HOUSES:
        for x in range(x0, x0 + w):
            put(f, x, y0 + 1, WHITE)
        put(f, x0 + w // 2, y0, WHITE)
        for y in range(y0 + 2, H):
            put(f, x0, y, WHITE); put(f, x0 + w - 1, y, WHITE)
        block(f, x0 + w // 2 - 1, y0 + 3, 2, 2, GOLD if (t + x0) % 4 else (255, 235, 140))
        for i, x in enumerate(range(x0, x0 + w, 2)):
            put(f, x, y0 + 1, LIGHT_COLS[(i + t + x0) % len(LIGHT_COLS)])
    snow(f, t, n=6, seed=3)
    return f


HEEL = ["          RR",
        "         RRR",
        "       RRRR ",
        "RRRRRRRRRR  ",
        "RRRRRRRR    ",
        " RR    RR   ",
        " RR    RR   "]


def sc_heel(t):
    """'...you really are a heel': a big red high heel stomping."""
    f = blank()
    spr(f, HEEL, 14, 3 + (t % 2))
    return f


CACTUS = ["  GG    ", "  GG    ", "G GG  G ", "G GG  G ", "GGGGGGG ", "  GG    ", "  GG    ", "  GG    ", " NNNN   ", " NNNN   "]


def sc_cactus(t):
    """'...as cuddly as a cactus': a cactus with prickles twinkling."""
    f = blank()
    spr(f, [r.replace('G', 'X') for r in CACTUS], 16, 1, X=GREEN)
    for k, (x, y) in enumerate(((15, 3), (24, 3), (18, 0), (21, 6), (15, 7))):
        if (k + t) % 2 == 0:
            put(f, x, y, WHITE)
    return f


def sc_eel(t):
    """'...as charming as an eel': an eel wriggling across."""
    f = blank()
    head = (t * 4) % 60 - 10
    for i in range(16):
        x = head - i
        y = 6 + 2.5 * math.sin((x + t * 2) * 0.6)
        put(f, x, y, SLIME if i else GOLD); put(f, x, y + 1, SLIME if i else GOLD)
    return f


def sc_banana(t):
    """'...a bad banana with a greasy black peel': a banana going bad, dark spots spreading."""
    f = blank()
    pts = []
    for i in range(22):
        x = 9 + i
        yc = 3 + 0.03 * (i - 11) ** 2
        for d in range(3):
            pts.append((x, yc + d))
    for k, (x, y) in enumerate(pts):
        put(f, x, y, GOLD)
    put(f, 8, 3, (120, 80, 0)); put(f, 31, 3, (120, 80, 0))
    n = min(8, t + 1)
    for k in range(n):
        x = 11 + (k * 7) % 18
        put(f, x, 4 + (k % 2), K); put(f, x + 1, 4 + (k % 2), K)
    return f


def sc_teeth(t):
    """'You're a monster': big jagged teeth chomping."""
    f = blank()
    gap = [3, 1, 3, 0][t % 4]
    for i in range(10):
        x = 5 + i * 3
        for d in range(3):                                   # top tooth pointing down
            for w in range(3 - d):
                put(f, x + w + d // 2, 1 + d + (0 if gap else 1), WHITE)
        for d in range(3):                                   # bottom tooth pointing up
            for w in range(3 - d):
                put(f, x + 1 + w + d // 2, 10 - d - (0 if gap else 1), WHITE)
    for x in range(4, 36):
        put(f, x, 0, GREEN); put(f, x, 11, GREEN)
    return f


HEART_OUT = [" XXX   XXX ",
             "X   X X   X",
             "X    X    X",
             "X         X",
             " X       X ",
             "  X     X  ",
             "   X   X   ",
             "    X X    ",
             "     X     "]


def sc_empty_heart(t):
    """'Your heart is an empty hole': just the outline of a heart, flickering."""
    f = blank()
    spr(f, HEART_OUT, 14, 1, X=RED if t % 3 else (120, 0, 0))
    return f


SPIDER = ["X X X", " XXX ", "XXXXX", " XXX ", "X X X"]


def sc_spiders(t):
    """'...your brain is full of spiders': spiders bobbing down on their threads."""
    f = blank()
    for k, x in enumerate((6, 17, 29)):
        drop = [2, 4, 6, 4][(t + k) % 4]
        for y in range(drop):
            put(f, x + 2, y, WHITE)
        spr(f, SPIDER, x, drop, X=[PURPLE, MAG, PURPLE][k])
    return f


GARLIC = ["   W   ", "  WWW  ", " WWWWW ", "WWWWWWW", "WWWWWWW", " WWWWW "]


def sc_garlic(t):
    """'...you've got garlic in your soul': a garlic bulb with stink wafting up."""
    f = blank()
    spr(f, GARLIC, 16, 5)
    stink_lines(f, 12, 9, t); stink_lines(f, 24, 9, t + 1)
    return f


def sc_pole(t):
    """'...wouldn't touch you with a thirty-nine-and-a-half-foot pole': a long striped pole poking in and pulling back."""
    f = blank()
    reach = [8, 18, 30, 38, 30, 18, 30, 38, 38, 38][t % 10]
    for x in range(reach):
        c = RED if (x // 2) % 2 else WHITE
        put(f, x, 5, c); put(f, x, 6, c)
    return f


def sc_termites(t):
    """'...termites in your smile': a big grin (white lips, teeth), termites crawling along it."""
    f = blank()
    for i in range(25):
        x = 7 + i
        put(f, x, 6 - 0.017 * (i - 12) ** 2, WHITE)            # upper lip
        put(f, x, 9 - 0.04 * (i - 12) ** 2, WHITE)             # lower lip
    for i in range(3, 22, 3):
        put(f, 7 + i, 7 - 0.01 * (i - 12) ** 2, WHITE)         # teeth
    for k in range(4):
        i = (k * 6 + t * 2) % 25
        block(f, 7 + i, round(9 - 0.04 * (i - 12) ** 2) + 1, 2, 1, ORG)
    return f


CROC = ["          GGGGGGGGGGGGGG",
        "    GGGGGGGWGGGGGGGGGGGGGG",
        "  GG WW WW WW              ",
        "  GG                       ",
        "  GG WW WW WW              ",
        "    GGGGGGGGGGGGGGGGGGGGGGG",
        "        GG  GG    GG  GG   "]


def sc_croc(t):
    """'...a seasick crocodile': a crocodile rocking on the waves, jaws open."""
    f = blank()
    tilt = [0, 1, 0, -1][t % 4]
    spr(f, [r.replace('G', 'X') for r in CROC], 8, 2 + tilt, X=GREEN if t % 4 < 2 else SLIME)
    for x in range(W):
        y = 10 + round(math.sin((x + t * 2) * 0.5))
        put(f, x, y, BLUE)
    return f


SKUNK = ["         WWWW",
         "        W    W",
         "  WWW  W      ",
         " WWWWWWWWWWWW ",
         " WW  WWWWWWW  ",
         " W W  W  W    "]


def sc_skunk(t):
    """'...a nasty wasty skunk': a skunk (white stripe and tail) with a green stink cloud."""
    f = blank()
    spr(f, SKUNK, 12, 4)
    for k in range(3):
        stink_lines(f, 27 + k * 3, 4 + (t + k) % 2, t + k)
    return f


SOCK = ["XXX ", "XXX ", "XXX ", "XXX ", "XXXX", "XXXX"]


def sc_socks(t):
    """'...your heart is full of unwashed socks': socks on a line, stink rising."""
    f = blank()
    for x in range(W):
        put(f, x, 2, WHITE)
    for k, (x, c) in enumerate(((5, RED), (15, GREEN), (25, PURPLE))):
        spr(f, SOCK, x + ((t + k) % 2), 3, X=c)
        stink_lines(f, x + 5, 4, t + k)
    return f


def sc_gunk(t):
    """'...your soul is full of gunk': green goo dripping down from the top."""
    f = blank()
    r = random.Random(11)
    for x in range(W):
        base = 1 + r.randrange(2)
        drip = r.randrange(9) if x % 3 == 0 else 0
        length = base + min(drip, max(0, t - r.randrange(4)))
        for y in range(min(H, length)):
            put(f, x, y, SLIME if y < length - 1 else GREEN)
    return f


SCROLL = ["YY            YY", "Y WWWWWWWWWWWW Y", "Y              Y", "Y WWWWWWWWW    Y", "Y              Y",
          "Y WWWWWWWWWWW  Y", "YY            YY"]


def sc_scroll(t):
    """'The three words that best describe you are as follows, and I quote': a scroll unrolling."""
    f = blank()
    rows = SCROLL[:min(len(SCROLL), 2 + t)]
    spr(f, rows, 12, 2)
    return f


STINK_WORDS = [(0.0, "STINK"), (1.32, "STANK"), (2.52, "STUNK")]


def stink_word(i):
    f = blank()
    green_words(f, STINK_WORDS[min(i, 2)][1], swap=i % 2)
    if i >= 3:
        for x in (2, 35):
            stink_lines(f, x, 9, i)
    return f


STINK_SECS = [1.32, 1.2, 0.6] + [0.45] * 8 + [3.0]


def sc_crown(t):
    """'...the king of sinful sots': a gold crown, tilted, jewels glinting, a little stink."""
    f = blank()
    rows = ["Y   Y   Y", "YY YYY YY", "YYYYYYYYY", "YRYYGYYRY", "YYYYYYYYY"]
    spr(f, rows, 15 + (t % 2), 3 - (t % 2))
    stink_lines(f, 27, 9, t)
    return f


def sc_tomato(t):
    """'...a dead tomato splotched with moldy purple spots': a red tomato, purple spots spreading."""
    f = blank()
    cx, cy = 19.5, 6
    for y in range(H):
        for x in range(W):
            if math.hypot((x - cx) / 1.5, y - cy) <= 5.0:
                f[y][x] = RED
    spr(f, ["G G G", " GGG "], 17, 0, G=GREEN)
    r = random.Random(2)
    spots = [(r.randrange(13, 27), r.randrange(3, 10)) for _ in range(8)]
    for x, y in spots[:min(8, 2 + t)]:
        block(f, x, y, 2, 1, PURPLE)
    return f


def sc_dump(t):
    """'...an appalling dump heap...': a heap of junk with flies buzzing over it."""
    f = blank()
    r = random.Random(6)
    for x in range(4, 36):
        top = 11 - round(6 * math.sin(math.pi * (x - 4) / 32))
        for y in range(top, H):
            if (x + y) % 3:
                put(f, x, y, [ORG, (140, 90, 20), GREEN, PURPLE, WHITE][r.randrange(5)])
    for k in range(4):
        a = t * 0.9 + k * 1.6
        put(f, 20 + 9 * math.cos(a), 3 + 2 * math.sin(a * 1.3), WHITE)
    return f


def sc_knots(t):
    """'...mangled up in tangled up knots': coloured strings tangling round each other."""
    f = blank()
    for k, c in enumerate((GREEN, RED, GOLD)):
        for x in range(W):
            y = 5.5 + 4 * math.sin(x * 0.35 + k * 2.1 + t * 0.7) * math.cos(x * 0.11 + k)
            put(f, x, y, c)
    return f


def sc_swirl(t):
    """'You nauseate me': a green swirl spinning."""
    f = blank()
    for i in range(70):
        a = i * 0.35 + t * 0.8
        r = i * 0.09
        put(f, 19.5 + r * 1.7 * math.cos(a), 5.5 + r * math.sin(a), SLIME if i % 2 else GREEN)
    return f


HORSE = ["          WW ",
         "         WWWW",
         "WWWWWWWWWWW  ",
         " WWWWWWWWW   ",
         " W  W  W  W  ",
         " W  W  W  W  "]


def sc_crooked_horse(t):
    """'...you drive a crooked horse': a horse zig-zagging, tilting every which way."""
    f = blank()
    x = 4 + [0, 6, 2, 10, 5, 14, 8, 18, 12, 20][t % 10]
    rows = [r if (t + i) % 2 else " " + r for i, r in enumerate(HORSE)]
    spr(f, rows, x, 3 + [0, 1, -1, 1][t % 4])
    return f


SANDWICH = ["  YYYYYYYYYYYY  ",
            " YYYYYYYYYYYYYY ",
            "  WWWWWWWWWWWW  ",
            "  YYYYYYYYYYYY  ",
            "  RWRRWRRWRRWR  ",
            "  YYYYYYYYYYYY  ",
            "   GGGGGGGGGG   ",
            "  YYYYYYYYYYYY  "]


def sc_sandwich(t):
    """'...a three-decker sauerkraut and toadstool sandwich': bread, sauerkraut, spotted toadstool layers stacking."""
    f = blank()
    n = min(len(SANDWICH), 2 + 2 * t)                       # layers stack up from the bottom
    spr(f, SANDWICH[-n:], 12, 2 + len(SANDWICH) - n)
    return f


BOTTLE = ["  WW  ", "  PP  ", " PPPP ", "PWPPWP", "PPWWPP", "PWPPWP", "PPPPPP", " PPPP "]


def sc_poison(t):
    """'...with arsenic sauce': a poison bottle with a white X, green drips oozing."""
    f = blank()
    spr(f, BOTTLE, 17, 2)
    for k, x in enumerate((15, 24)):
        for y in range(2, 2 + (t + k) % 6):
            put(f, x, y + 3, SLIME)
    return f


# ---------------------------------------------------------------------------------------------- Dec 23 review redo
def mr_flash(t):
    """Refrain: a green flash, then MR GRINCH in green and white."""
    if t == 0:
        return fill(GREEN)
    f = blank()
    green_words(f, "MR GRINCH", swap=(t // 3) % 2)
    return f


def footprints(f, t, row=10, n=6, step=4, col=SLIME):
    """Green footprints sneaking left to right: the newest n prints show, alternating up/down like steps."""
    head = (t * 2) % (W + n * step)
    for k in range(n):
        x = head - k * step
        y = row - (k % 2)
        if 0 <= x < W - 1:
            put(f, x, y, col); put(f, x + 1, y, col)


def sc_sneak(t):
    """Something sneaky is about: green footprints creeping across the dark, a few snowflakes."""
    f = blank()
    snow(f, t, n=5, seed=17)
    footprints(f, t, row=8, n=7, step=4)
    return f


def sc_village2(t):
    """Snowy village at night with green footprints sneaking along the street."""
    f = sc_village(t)
    footprints(f, t, row=11, n=6, step=4)
    return f


CACTUS_S = ["  X  ", "X X  ", "X X X", "XXX X", "  XXX", "  X  ", "  X  "]


def sc_cacti(t):
    """'...as cuddly as a cactus': a row of cacti, prickles twinkling."""
    f = blank()
    for k, (x, big) in enumerate(((3, False), (13, True), (24, False), (32, True))):
        if big:
            spr(f, [r.replace('G', 'X') for r in CACTUS], x - 1, 1, X=GREEN)
        else:
            spr(f, CACTUS_S, x, 4, X=GREEN)
            block(f, x + 1, 11, 3, 1, ORG)
    r = random.Random(1)
    for k in range(8):
        if (k + t) % 2 == 0:
            put(f, r.randrange(W), r.randrange(1, 10), WHITE)
    return f


def sc_banana2(t):
    """'...a bad banana with a greasy black peel': a big thick banana going bad, dark spots spreading."""
    f = blank()
    for i in range(30):
        x = 5 + i
        yc = 2 + 0.019 * (i - 15) ** 2
        for d in range(5 - (1 if i in (0, 29) else 0) - (1 if i in (1, 28) else 0)):
            put(f, x, yc + d, GOLD)
    block(f, 3, 6, 2, 2, (120, 80, 0)); block(f, 35, 6, 2, 1, (120, 80, 0))
    n = min(12, 2 + t * 2)
    r = random.Random(5)
    for k in range(n):
        i = r.randrange(2, 28)
        y = round(2 + 0.019 * (i - 15) ** 2) + 1 + r.randrange(3)
        put(f, 5 + i, y, K); put(f, 6 + i, y, K)
    return f


def sc_storm(t):
    """'...you've got garlic in your soul': a dark storm cloud rumbling, green lightning striking."""
    f = blank()
    cloud = [(x, y) for y in range(0, 5) for x in range(6, 34)
             if math.hypot((x - 13) / 6, (y - 3) / 2.5) < 1 or math.hypot((x - 21) / 7, (y - 2) / 2.6) < 1
             or math.hypot((x - 28) / 6, (y - 3) / 2.4) < 1]
    for x, y in cloud:
        put(f, x, y, (110, 110, 130) if (x + y) % 2 else (70, 70, 90))
    if t % 3 != 2:
        x = [12, 22, 29][t % 3]
        for y, dx in zip(range(5, 12), (0, 1, 2, 1, 2, 3, 2)):
            put(f, x + dx, y, SLIME)
    return f


def sc_termites2(t):
    """'...termites in your smile': a big row of white teeth, termites crawling in and out of the gaps."""
    f = blank()
    for i in range(7):
        x = 5 + i * 4 + (1 if i > 3 else 0)
        block(f, x, 3, 3, 6, WHITE)                          # teeth; bugs crawl in the gaps
    for k in range(6):
        gx = 8 + ((k * 4 + (1 if k > 2 else 0)) % 28)
        y = 3 + (t + k * 2) % 6
        put(f, gx, y, ORG)
    for x in range(4, 36):
        put(f, x, 2, RED); put(f, x, 9, RED)                # lips
    return f


CROC2 = ["              XX XX                    ",
         "  XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX     ",
         " XWWXWXWXWXWXX XXXXXXXXXXXXXXXXXXXXXXXX ",
         "XX                X X X X X X XXXXXXXXXX",
         " XWXWXWXWXWWXX                          ",
         "  XXXXXXXXXXXXXXXXXXXXXXXXXXXXX         ",
         "     XX   XX        XX   XX            "]


def sc_croc2(t):
    """'...a seasick crocodile': a long crocodile (snout with teeth, ridged back, tail, legs) bobbing on the waves,
    jaws snapping, turning from green to queasy yellow-green."""
    f = blank()
    jaw = t % 2
    rows = list(CROC2)
    if jaw:                                                  # mouth closed: drop the gap row
        rows = rows[:3] + [rows[3].replace("XX                ", "XXXXXXXXXXXXXX    ", 1)] + rows[4:]
    spr(f, rows, 0, 2 + [0, 1, 0, -1][t % 4], X=GREEN if t % 4 < 2 else (180, 255, 0))
    for x in range(W):
        put(f, x, 10 + round(math.sin((x + t * 2) * 0.5)), BLUE)
    return f


def sc_dump2(t):
    """'...an appalling dump heap': a drab heap of rotting junk, stink rising, flies circling."""
    f = blank()
    r = random.Random(6)
    drab = [(110, 80, 20), (80, 90, 30), (120, 100, 60), (70, 60, 40), (100, 120, 40)]
    for x in range(4, 36):
        top = 11 - round(6 * math.sin(math.pi * (x - 4) / 32))
        for y in range(top, H):
            if (x + y) % 3:
                put(f, x, y, drab[r.randrange(len(drab))])
    for x in (9, 30):
        stink_lines(f, x, 5, t)
    for k in range(5):
        a = t * 0.9 + k * 1.3
        put(f, 20 + 10 * math.cos(a), 3 + 2 * math.sin(a * 1.3), WHITE)
    return f


def sc_queasy(t):
    """'You nauseate me': a queasy green face (closed squinting eyes, puffed cheeks, wobbly mouth), swaying."""
    f = blank()
    cx = 19.5 + [0, 1, 0, -1][t % 4]
    for y in range(H):
        for x in range(W):
            if math.hypot((x - cx) / 1.6, y - 5.5) <= 5.6:
                f[y][x] = (110, 220, 40)
    for ex in (-5, 4):                                       # squeezed-shut eyes
        for dx in range(3):
            put(f, cx + ex + dx, 3 + (1 if dx == 1 else 0), K)
    for dx in range(-4, 5):                                  # wobbly mouth
        put(f, cx + dx, 8 + (dx + t) % 2, K)
    put(f, cx - 7, 6, (200, 255, 120)); put(f, cx + 7, 6, (200, 255, 120))
    return f


HOUSE_S = ["   WW     ", "   WW W   ", "  W    W  ", " W      W ", "WWWWWWWWWW", "W  YY    W", "W  YY    W",
           "W        W", "W   WW   W", "WWWWWWWWWW"]


def rooftops(i):
    """'...you drive a crooked horse': one house at a time; green footprints creep over its roof and round the
    chimney, then its window goes dark, and the next house appears."""
    f = blank()
    house, k = divmod(i, 6)
    x0 = [4, 15, 26][min(house, 2)]
    spr(f, HOUSE_S, x0, 2, Y=GOLD if k < 5 else K)
    path = [(x0, 5), (x0 + 1, 4), (x0 + 2, 3), (x0 + 3, 1), (x0 + 6, 2), (x0 + 7, 3), (x0 + 8, 4), (x0 + 9, 5)]
    for j in range(min(len(path), k * 2)):
        x, y = path[j]
        put(f, x, y, SLIME)
    snow(f, i, n=4, seed=29)
    return f


ROOF_SECS = [0.44] * 18 + [3.0]

BOTTLE2 = ["  WW  ", "  NN  ", " NNNN ", "NNNNNN", "NWNNWN", "NNWWNN", "NWNNWN", "NNNNNN", " NNNN "]


def sc_poison2(t):
    """'...with arsenic sauce': a brown poison bottle marked XX."""
    f = blank()
    spr(f, BOTTLE2, 12, 1)
    spr(f, BOTTLE2, 22, 1)
    if t % 2:
        for x in (10, 29):
            stink_lines(f, x, 9, t)
    return f


def village_dark(i):
    """Fade-out: the village under falling snow, windows going dark one by one, then black."""
    f = sc_village(i)
    for k, (x0, y0, w) in enumerate(HOUSES):
        if i >= 2 + k * 2:
            block(f, x0 + w // 2 - 1, y0 + 3, 2, 2, K)
            for x in range(x0, x0 + w, 2):
                put(f, x, y0 + 1, WHITE)
    if i >= 11:
        f = blank()
    return f


VILLAGE_DARK_SECS = [0.5] * 11 + [3.0]


def sc_termites3(t):
    """'...termites in your smile': a row of big white teeth with clear gaps, orange termites crawling in the gaps."""
    f = blank()
    for i in range(7):
        block(f, 3 + i * 5, 3, 3, 6, WHITE)
    for x in range(2, 38):
        put(f, x, 1, RED); put(f, x, 10, RED)                # lips
    for k in range(6):
        gx = 6 + k * 5
        y = 3 + (t + k * 2) % 5
        put(f, gx, y, ORG); put(f, gx + 1, y, ORG)
    return f


CROC3 = ["         XX                             ",
         " XXXXXXXXXXXX X X X X X X X X X         ",
         "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX     ",
         "W W W W W   XXXXXXXXXXXXXXXXXXXXXXXXXXX ",
         "            XXXXXXXXXXXXXXXXXXXXXXXXXXXX",
         " W W W W W  XXXXXXXXXXXXXXXXXXXXXXX     ",
         "XXXXXXXXXXXXXXXXXXXXXXXXXXXXX           ",
         "             XX   XX      XX   XX       "]
CROC3_SHUT = CROC3[:3] + ["XXXXXXXXXXXX" + CROC3[3][12:], "XXXXXXXXXXXX" + CROC3[4][12:],
                          "XXXXXXXXXXXX" + CROC3[5][12:]] + CROC3[6:]


def sc_croc3(t):
    """'...a seasick crocodile': snout with teeth, eye bump, ridged back, tail and legs, jaws snapping, bobbing on
    the waves and going queasy yellow-green."""
    f = blank()
    rows = CROC3 if t % 2 == 0 else CROC3_SHUT
    spr(f, rows, 0, 1 + [0, 1, 0, 0][t % 4], X=GREEN if t % 4 < 2 else (180, 255, 0))
    for x in range(W):
        put(f, x, 10 + round(math.sin((x + t * 2) * 0.5)), BLUE)
    return f


def sc_queasy2(t):
    """'You nauseate me': a queasy face drawn in lit lines on black: green outline, squeezed-shut eyes, a wobbly mouth,
    a sweat drop, swaying."""
    f = blank()
    cx = 19.5 + [0, 1, 0, -1][t % 4]
    for a in range(0, 360, 8):
        r = math.radians(a)
        put(f, cx + 8.5 * math.cos(r), 5.5 + 5.2 * math.sin(r), GREEN)
    for ex, d in ((-4, 1), (3, -1)):                          # > <  eyes
        put(f, cx + ex, 3, WHITE); put(f, cx + ex + d, 4, WHITE); put(f, cx + ex, 5, WHITE)
    for dx in range(-4, 5):
        put(f, cx + dx, 8 + (dx + t) % 2, SLIME)
    put(f, cx + 7, 2 + t % 2, CYAN); put(f, cx + 7, 3 + t % 2, CYAN)
    return f


BOTTLE3 = ["   NNN   ",
           "   N N   ",
           "  NN NN  ",
           " N     N ",
           "N W   W N",
           "N  W W  N",
           "N   W   N",
           "N  W W  N",
           "N W   W N",
           " NNNNNNN "]


def sc_poison3(t):
    """'...with arsenic sauce': brown poison bottles (outline) with a big white X on each."""
    f = blank()
    for k, x in enumerate((8, 23)):
        spr(f, BOTTLE3, x, 1 + ((t + k) % 2 == 0 and 0 or 0))
    if t % 2:
        for x in (4, 34):
            stink_lines(f, x, 9, t)
    return f


SNEAK = [
    ["  XX   ", "  XX   ", " XXXXX ", "X XX  X", "  XX   ", " X  X  ", "X    X "],     # tiptoe stride
    ["  XX   ", "  XX   ", "XXXXX  ", "  XX X ", "  XX   ", "  XX   ", "  X X  "],     # tiptoe together
]


def sneaker(f, x, y, t, flip=False):
    spr(f, SNEAK[t % 2], x, y, flip=flip, X=GREEN)


def sc_sneak2(t):
    """Something sneaky: a little green figure tiptoeing across the dark, snow falling."""
    f = blank()
    snow(f, t, n=5, seed=17)
    sneaker(f, (t * 2) % (W + 8) - 7, 4, t)
    return f


def sc_village3(t):
    """Snowy village at night with a little green figure sneaking along the street."""
    f = sc_village(t)
    x = (t * 2) % (W + 8) - 7
    block(f, x, 5, 7, 7, K)                                  # clear a little space so the figure reads
    sneaker(f, x, 5, t)
    return f


def rooftops2(i):
    """One house at a time: the little green figure creeps up over its roof and round the chimney, its window goes
    dark, and the next house appears."""
    f = blank()
    house, k = divmod(i, 6)
    x0 = [3, 15, 27][min(house, 2)]
    spr(f, HOUSE_S, x0, 2, Y=GOLD if k < 5 else K)
    path = [(x0 - 6, 4), (x0 - 3, 2), (x0, 0), (x0 + 4, -1), (x0 + 8, 0), (x0 + 11, 3)]
    px, py = path[min(k, 5)]
    sneaker(f, px, py, k)
    snow(f, i, n=4, seed=29)
    return f


SNEAK2 = [
    ["   XX  ", "   XX  ", "  XXXX ", " X XX X", "  XX   ", " X  X  ", "X    X "],     # long tiptoe stride, leaning in
    ["   XX  ", "   XX  ", "  XXXXX", " X XX  ", "  XXX  ", "  X X  ", "  X    "],     # knee up, on tiptoe
]


def sneaker2(f, x, y, k):
    spr(f, SNEAK2[k % 2], x, y, X=GREEN)


def sneak_across(i):
    """A little green figure tiptoeing all the way across, leaning forward, knees up, stride by stride."""
    f = blank()
    snow(f, i, n=5, seed=17)
    sneaker2(f, -7 + i * 2.75, 4 + (i % 2 == 1 and 0 or 0), i)
    return f


SNEAK_SECS = [0.29] * 18 + [3.0]


def sc_village4(t):
    f = sc_village(t)
    x = (t * 2) % (W + 8) - 7
    block(f, x, 5, 7, 7, K)
    sneaker2(f, x, 5, t)
    return f


def rooftops3(i):
    f = blank()
    house, k = divmod(i, 6)
    x0 = [3, 15, 27][min(house, 2)]
    spr(f, HOUSE_S, x0, 2, Y=GOLD if k < 5 else K)
    px, py = [(x0 - 6, 4), (x0 - 3, 2), (x0, 0), (x0 + 4, -1), (x0 + 8, 0), (x0 + 11, 3)][min(k, 5)]
    sneaker2(f, px, py, k)
    snow(f, i, n=4, seed=29)
    return f


def sc_eel2(t):
    """'...as charming as an eel': an eel wriggling slowly across."""
    f = blank()
    head = (t * 2.5) % 56 - 8
    for i in range(16):
        x = head - i
        y = 6 + 2.5 * math.sin((x + t) * 0.6)
        put(f, x, y, SLIME if i else GOLD); put(f, x, y + 1, SLIME if i else GOLD)
    return f


APPLE_R = ["    N    ", "    N    ", " NNN NNN ", "NNNNNNNNN", "NNNNNNNNN", "NNNNNNNNN", " NNNNNNN ", "  NN NN  "]


def sc_rotten_apple(t):
    """'...you're the king of sinful sots': a rotten brown apple with a worm poking in and out, stink rising."""
    f = blank()
    spr(f, APPLE_R, 15, 3, N=(150, 90, 10))
    for x, y in ((17, 6), (21, 8), (19, 5)):
        put(f, x, y, (60, 40, 0))
    w = [0, 1, 2, 3, 2, 1][t % 6]
    for k in range(w):
        put(f, 24 + k, 6 - (k % 2), (255, 120, 160))
    stink_lines(f, 11, 6, t); stink_lines(f, 27, 4, t + 1)
    return f


def sc_tomato2(t):
    """'...a dead tomato splotched with moldy purple spots': purple mould spreading fast over a sagging tomato."""
    f = blank()
    cx, cy = 19.5, 6 + min(1, t // 5)
    for y in range(H):
        for x in range(W):
            if math.hypot((x - cx) / 1.5, (y - cy) / (1.0 if t < 5 else 0.85)) <= 5.0:
                f[y][x] = RED
    spr(f, ["G G G", " GGG "], 17, max(0, int(cy) - 6), G=GREEN if t < 4 else (120, 140, 0))
    r = random.Random(2)
    spots = [(r.randrange(13, 27), r.randrange(2, 11)) for _ in range(30)]
    for x, y in spots[:min(30, 3 + t * 3)]:
        if f[y][x] == RED:
            block(f, x, y, 2, 1, PURPLE)
    return f


def sc_hoagie(t):
    """'...a three-decker sauerkraut and toadstool sandwich': a long hoagie, layers stacking up end to end."""
    f = blank()
    n = min(5, 1 + t)
    layers = [(9, 2, (230, 170, 60)), (8, 1, GREEN), (7, 1, (240, 230, 140)), (6, 1, RED), (4, 2, (230, 170, 60))]
    for k, (y, h, c) in enumerate(layers[:n]):
        for x in range(3, 37):
            for yy in range(y, y + h):
                round_end = (x in (3, 36)) and yy in (4, 10)
                if not round_end:
                    put(f, x, yy, c)
    if n >= 4:                                               # toadstool spots on the red layer
        for x in range(6, 36, 5):
            put(f, x, 6, WHITE)
    if n >= 5:
        for x in range(8, 34, 6):
            put(f, x, 4, WHITE)                              # seeds on the roll
    return f


def walk_away(i):
    """Fade-out: the little green figure tiptoes off into the distance, getting smaller, then gone; dark."""
    f = blank()
    snow(f, i, n=4, seed=41)
    if i < 6:
        sneaker2(f, 14 + i * 2, 4, i)
    elif i < 10:
        for k, (x, y) in enumerate([(27, 6), (29, 6), (31, 7), (33, 7)][i - 6:i - 5]):
            block(f, x, y, 2, 3, GREEN); put(f, x, y - 1, GREEN)
    elif i < 12:
        put(f, 35, 7, GREEN)
    else:
        f = blank()
    return f


WALK_AWAY_SECS = [0.45] * 12 + [3.0]


def sc_termites4(t):
    """Teeth with green lips (as in the monster scene), termites crawling in the gaps."""
    f = sc_termites3(t)
    for x in range(2, 38):
        put(f, x, 1, GREEN); put(f, x, 10, GREEN)
    return f


EYE = {
    'open':   ["  XXXXX  ", " XXXXXXX ", "XXXKKXXXX", "XXXKKXXXX", " XXXXXXX ", "  XXXXX  "],
    'narrow': ["         ", " XXXXXXX ", "XXXKKXXXX", " XXXXXXX ", "         ", "         "],
    'slit':   ["         ", "         ", "XXXXXXXXX", "         ", "         ", "         "],
    'shut':   ["         ", "         ", "         ", "         ", "         ", "         "],
}
EYE_SEQ = ['open', 'shut', 'open', 'shut', 'open', 'narrow', 'slit', 'shut']


def eyes_in_dark(i):
    """Fade-out: two white eyes peering out of the dark, blinking slowly, narrowing, then closing."""
    f = blank()
    st = EYE_SEQ[min(i, len(EYE_SEQ) - 1)]
    spr(f, EYE[st], 7, 3, X=WHITE)
    spr(f, [r[::-1] for r in EYE[st]], 24, 3, X=WHITE)
    return f


EYES_SECS = [1.0, 0.2, 1.1, 0.2, 0.9, 0.7, 0.5, 3.0]


SLY = {     # left eye; the right one is mirrored. Brow slants down toward the middle, eye narrow and pointed.
    'open':   ["XX         ", " XXX       ", "   XXXX    ", "XX    XXXX ", "XXXXXX   XX", " XXXXXXXXX ", "   XXXXX   "],
    'narrow': ["XX         ", " XXX       ", "   XXXX    ", "      XXXX ", "XXXXXXXXXXX", "  XXXXXXX  ", "           "],
    'slit':   ["XX         ", " XXX       ", "   XXXX    ", "      XXXX ", "           ", " XXXXXXXXX ", "           "],
    'shut':   ["           "] * 7,
}


def sly_eyes(i):
    """Fade-out: two sly, slanted white eyes with angry brows glaring out of the dark, blinking slowly, narrowing,
    then closing."""
    f = blank()
    st = EYE_SEQ[min(i, len(EYE_SEQ) - 1)]
    spr(f, SLY[st], 6, 2, X=WHITE)
    spr(f, [r[::-1] for r in SLY[st]], 23, 2, X=WHITE)
    return f


def finale_village(i):
    """Fade-out: the dark snowy village; windows and roof lights come on one by one (Christmas came anyway); a red
    heart rises over the rooftops and grows three sizes; then the whole scene dissolves into falling snow and black."""
    f = blank()
    lit = 0 if i < 3 else min(len(HOUSES), i - 2)            # i 3..6: houses light up one by one
    for k, (x0, y0, w) in enumerate(HOUSES):
        for x in range(x0, x0 + w):
            put(f, x, y0 + 1, WHITE)
        put(f, x0 + w // 2, y0, WHITE)
        for y in range(y0 + 2, H):
            put(f, x0, y, WHITE); put(f, x0 + w - 1, y, WHITE)
        if k < lit:
            block(f, x0 + w // 2 - 1, y0 + 3, 2, 2, GOLD)
            for j, x in enumerate(range(x0, x0 + w, 2)):
                put(f, x, y0 + 1, LIGHT_COLS[(j + i + x0) % len(LIGHT_COLS)])
    if 7 <= i < 20:                                          # heart over the middle, growing three sizes
        size = min(3, (i - 7) // 2)
        rows, w = [(HEART_XS3, 3), (fl.HEART_S, 5), (fl.HEART, 7), (HEART_XL3, 11)][size]
        hx = 20 - w // 2
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch != ' ':
                    put(f, hx + x, y, RED if (i % 2 or size < 3) else (255, 60, 60))
        if size == 3:
            for k, (x, y) in enumerate(((12, 1), (28, 1), (11, 6), (29, 6))):
                if (k + i) % 2 == 0:
                    sparkle(f, x, y, [GOLD, WHITE][k % 2])
    snow(f, i, n=6, seed=47)
    if i >= 16:                                              # dissolve: lit pixels drop out until black
        keep = max(0.0, 1 - (i - 15) / 7)
        r = random.Random(i)
        for y in range(H):
            for x in range(W):
                if f[y][x] != K and r.random() > keep:
                    f[y][x] = K
    return f


HEART_XS3 = ["X X", "XXX", " X "]
HEART_XL3 = [" XXX   XXX ", "XXXXX XXXXX", "XXXXXXXXXXX", "XXXXXXXXXXX", " XXXXXXXXX ", "  XXXXXXX  ", "   XXXXX   ",
             "    XXX    ", "     X     "]
FINALE_SECS = [0.8, 0.8, 0.8] + [0.6] * 4 + [0.7] * 8 + [0.6] * 7 + [3.0]


def lights_out(i):
    """Fade-out: the village all lit up; a green dot appears in the leftmost window and that window goes dark, then
    the 2nd, the 3rd, the 4th; then the last roof lights go and it's black."""
    f = blank()
    house, step = divmod(max(0, i - 1), 2)                  # frame 0: all lit; then (dot, out) per house
    for k, (x0, y0, w) in enumerate(HOUSES):
        out = k < house or (k == house and step == 1 and i >= 1)
        for x in range(x0, x0 + w):
            put(f, x, y0 + 1, WHITE)
        put(f, x0 + w // 2, y0, WHITE)
        for y in range(y0 + 2, H):
            put(f, x0, y, WHITE); put(f, x0 + w - 1, y, WHITE)
        wx, wy = x0 + w // 2 - 1, y0 + 3
        if not out:
            block(f, wx, wy, 2, 2, GOLD)
            for j, x in enumerate(range(x0, x0 + w, 2)):
                put(f, x, y0 + 1, LIGHT_COLS[(j + i + x0) % len(LIGHT_COLS)])
        if k == house and step == 0 and i >= 1:
            put(f, wx, wy + 1, SLIME); put(f, wx + 1, wy + 1, SLIME)    # the green dot in the window
    snow(f, i, n=5, seed=47)
    if i >= 9:
        f = blank()
        if i == 9:
            snow(f, i, n=5, seed=47)
    return f


LIGHTS_OUT_SECS = [1.2] + [1.0, 0.7] * 4 + [1.2, 3.0]
