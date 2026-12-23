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
