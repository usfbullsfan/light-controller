"""Rockin' Around the Christmas Tree (Brenda Lee, 1958): a 1950s sock-hop show (jukebox, spinning record, sax solo,
twist dancers) mixed with the lyric moments (the rocking tree, mistletoe, the bells, pumpkin pie, carolers, hearts,
holly, HAPPY HOLIDAY). Real-net rules: few big objects, lit lines on black, gaps >= 2 px. Generic imagery only."""
from xmas2 import *
from parade import chase, CHASE
from thin import thin_text
import fancy as fl

note, sparkle, NOTE_C = fl.note, fl.sparkle, fl.NOTE_C
RAIN = [RED, ORG, GOLD, GREEN, CYAN, BLUE, PURPLE, MAG]


def sc_jukebox(t):
    """A 50s jukebox: rainbow lights chasing round the arch, bubbles rising in the side tubes, a record in the window."""
    f = blank()
    cx, x0 = 19.5, 12
    arch = []
    for y in range(H):
        for x in range(x0, x0 + 16):
            dx = (x - cx) / 8.0
            top = 0 + 4 * (1 - math.sqrt(max(0.0, 1 - dx * dx))) if abs(dx) <= 1 else 99
            if y >= top and (x in (x0, x0 + 15) or y == int(round(top)) or y == H - 1):
                arch.append((x, y))
    for k, (x, y) in enumerate(arch):
        put(f, x, y, RAIN[(k - t) % len(RAIN)])
    for x in (x0 + 2, x0 + 13):                              # bubble tubes
        for y in range(4, 11):
            if (y + t) % 3 == 0:
                put(f, x, y, WHITE)
    for a in range(0, 360, 30):                              # the record in the window
        r = math.radians(a + t * 30)
        put(f, cx + 3.2 * math.cos(r), 6 + 2.0 * math.sin(r), WHITE if a else GOLD)
    put(f, 19, 6, RED); put(f, 20, 6, RED)
    return f


def rocking_tree(f, cx, sway, t, base=11):
    """Tree whose top swings sideways (sway -2..2) while the trunk stays put."""
    widths = [1, 3, 5, 3, 5, 7, 5, 7, 9, 11]
    mask = set()
    for i, w in enumerate(widths):
        y = base - len(widths) + i
        shift = sway * (len(widths) - i) / len(widths)
        for x in range(int(round(cx + shift - w // 2)), int(round(cx + shift + w // 2)) + 1):
            put(f, x, y, GREEN); mask.add((x, y))
    chase(f, mask, t, CHASE['xmas'])
    block(f, cx - 1, base, 3, 1, ORG)
    spr(f, [" Y ", "YYY"], cx + sway - 1, base - len(widths) - 2, Y=[GOLD, WHITE][t % 2])


def sc_rocking_tree(t):
    """'Rockin' around the Christmas tree': the tree rocks side to side on the beat, notes bouncing out."""
    f = blank()
    sway = [-2, 0, 2, 0][t % 4]
    rocking_tree(f, 19, sway, t)
    for k, x in enumerate((4, 31)):
        p = (t + k * 2) % 5
        note(f, x + (k * 2 - 1) * p // 2, 6 - p, NOTE_C[(k + t // 2) % len(NOTE_C)])
    return f


GIRL = ["  YYY  ",
        " YSSSY ",
        "  SSS  ",
        " WWWWW ",
        "  RRR  ",
        " RRRRR ",
        "RRRRRRR",
        "WWWWWWW",
        "  S S  "]
BOY = [" NNN ",
       " SSS ",
       " SSS ",
       "GGGGG",
       "GGGGG",
       "GGGGG",
       " BBB ",
       " B B ",
       " B B "]
SMALL_MISTLETOE = ["RR RR", " RRR ", "GGWGG", "G   G"]


def sc_mistletoe_couple(t):
    """'Mistletoe hung where you can see every couple...': a couple under the mistletoe leaning in, hearts pop."""
    f = blank()
    spr(f, SMALL_MISTLETOE, 17, 0)
    lean = 1 if t % 4 in (1, 2) or t >= 6 else 0
    spr(f, GIRL, 10 + lean, 3)
    spr(f, BOY, 25 - lean, 3)
    if t >= 6:
        for k, x in enumerate((3, 33)):
            spr(f, fl.HEART_S, x, 5 - ((t + k) % 2), X=[RED, MAG][k])
    return f


def sc_pumpkin_pie(t):
    """'Later we'll have some pumpkin pie': a whole pumpkin pie seen from above, gold crust, whipped-cream dollops."""
    f = blank()
    cx, cy = 19.5, 5.5
    for y in range(H):
        for x in range(W):
            d = math.hypot((x - cx) / 1.6, y - cy)
            if d <= 5.6:
                f[y][x] = (255, 215, 110) if d > 4.4 else (255, 55, 0)   # pale crust, deep orange filling
    for a in range(0, 360, 60):                              # dollops in a ring + one in the middle
        r = math.radians(a + 30)
        x, y = cx + 2.6 * 1.6 * math.cos(r), cy + 2.6 * math.sin(r)
        put(f, x, y, WHITE); put(f, x + 1, y, WHITE)
    block(f, 19, 5, 2, 2, WHITE)
    return f


CAROLER = [" SS ", " SS ", "XXXX", "XWWX", "XXXX", "XXXX", "XXXX", " XX "]


def sc_carolers(t):
    """'...and we'll do some caroling': three carolers with songbooks, notes floating up."""
    f = blank()
    for k, (x, c) in enumerate(((9, RED), (18, GREEN), (27, BLUE))):
        sway = 1 if (t + k) % 2 == 0 else 0
        spr(f, CAROLER, x + sway, 4, X=c)
        p = (t + k * 3) % 4
        note(f, x + 3 + sway, 2 - p, [GOLD, WHITE, CYAN][k]) if p < 2 else None
    return f


HEART_XS = ["X X", "XXX", " X "]
HEART_XL = [" XXX   XXX ",
            "XXXXX XXXXX",
            "XXXXXXXXXXX",
            "XXXXXXXXXXX",
            "XXXXXXXXXXX",
            " XXXXXXXXX ",
            "  XXXXXXX  ",
            "   XXXXX   ",
            "    XXX    ",
            "     X    "]


def growing_heart(i):
    """'Sentimental feeling': a little heart that grows three sizes, then glows and pulses, holly in the corners."""
    f = blank()
    for x in (0, 34):
        spr(f, HOLLY, x, 0)
    for k, (x, y) in enumerate(((3, 9), (36, 9), (7, 5), (32, 5))):
        if (k + i) % 2 == 0:
            put(f, x, y, [GREEN, WHITE][k % 2])
    size = min(i, 3)
    big = size == 3 and i % 2 == 1
    hearts = [(HEART_XS, 18, 5), (fl.HEART_S, 17, 4), (fl.HEART, 16, 3), (HEART_XL, 14, 1)]
    if big:
        hearts[3] = (HEART_XL, 14, 1)
    rows, x, y = hearts[size]
    spr(f, rows, x, y, X=RED)
    if size == 3 and i % 2 == 1:
        for k, (sx, sy) in enumerate(((11, 2), (28, 2), (10, 8), (29, 8))):
            sparkle(f, sx, sy, [GOLD, WHITE][k % 2])
    return f


HEART_SECS = [1.0, 1.0, 1.0] + [0.42] * 10 + [3.0]


def sc_voices(t):
    """'Voices singing...': notes bursting out from the middle in all directions."""
    f = blank()
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        r = (t % 5) * 2.4 + 2
        note(f, 18 + r * 1.6 * math.cos(a), 3 + r * 0.7 * math.sin(a), NOTE_C[k % len(NOTE_C)])
    return f


HOLLY = ["GG  GG", "GGGGGG", " GRRG ", "  RR  "]


def sc_holly(t):
    """'Deck the halls with boughs of holly': holly swags draping across, berries twinkling."""
    f = blank()
    n = min(4, 1 + t)
    for k in range(n):
        x0 = k * 10
        for x in range(x0, x0 + 10):
            y = 1 + 2.5 * math.sin(math.pi * (x - x0) / 10)
            put(f, x, y, GREEN)
        spr(f, HOLLY, x0 + 2, 3, R=RED if (k + t) % 2 else (255, 60, 60))
    m = max(0, min(4, t - 3))                               # second row: red/white tinsel swags
    for k in range(m):
        x0 = k * 10 + 5
        for x in range(x0 - 5, x0 + 5):
            y = 8 + 2.2 * math.sin(math.pi * (x - x0 + 5) / 10)
            put(f, x, y, RED if (x + t) % 2 else WHITE)
    return f


def sc_happy_holiday(t):
    """'Have a happy holiday': HAPPY / HOLIDAY on the beat."""
    f = blank()
    thin_text(f, ["HAPPY", "HOLIDAY"][t % 2], 2, swap=(t // 2) % 2)
    return f


DANCE = [
    ["   SS   ",
     "   SS   ",
     " XXXXXX ",
     "X XXXX X",
     "   XX   ",
     "  XXXX  ",
     "  X  X  ",
     " X    X "],
    ["X  SS  X",
     " X SS X ",
     "  XXXX  ",
     "   XX   ",
     "   XX   ",
     "  XXXX  ",
     "  X  X  ",
     "  X  X  "],
]


def sc_twist(t):
    """'Everyone dancing merrily': four dancers doing the twist, alternating poses on the beat."""
    f = blank()
    for k, (x, c) in enumerate(((1, RED), (11, GREEN), (21, MAG), (31, CYAN))):
        spr(f, DANCE[(t + k) % 2], x, 3 + ((t + k) % 2), X=c)
    return f


def sc_record(t):
    """'...the new old-fashioned way': a record spinning (white rim, a bright highlight going round, red label)."""
    f = blank()
    cx, cy = 19.5, 5.5
    for a in range(0, 360, 10):
        r = math.radians(a)
        put(f, cx + 8.6 * math.cos(r), cy + 5.2 * math.sin(r), WHITE)
    for d in (0, 1, 2):                                      # highlight sweeping round = spinning
        r = math.radians(t * 40 + d * 10)
        for rr in (3.4, 5.0, 6.6):
            put(f, cx + rr * math.cos(r), cy + rr * 0.6 * math.sin(r), GOLD)
    block(f, 18, 4, 4, 3, RED); put(f, 19, 5, K); put(f, 20, 5, K)
    return f


SAX = ["  WWW       ",
       "    YY      ",
       "     YY     ",
       "     YY     ",
       "     YY     ",
       "     YY  YYY",
       "     YY YYYY",
       "     YY YYY ",
       "     YYYYY  ",
       "      YYY   "]


def sc_sax(t):
    """Sax solo: a gold saxophone rocking, notes pouring out of the bell."""
    f = blank()
    tilt = [0, 1, 0, -1][t % 4]
    spr(f, SAX, 16 + tilt, 1, flip=True)                     # bell on the left
    for k in range(3):
        p = (t + k * 2) % 6
        note(f, 12 - p * 2, 6 - p, NOTE_C[(k + t) % len(NOTE_C)])
    return f


def finale(i):
    """Big ending: the tree rocking hard with colour flashes behind it, the last hit, then dark."""
    f = blank()
    if i < 12:
        if i % 2 == 0:
            c = RAIN[(i // 2) % len(RAIN)]
            for y in range(H):
                for x in range(0, W, 3):
                    if (x // 3 + y) % 2 == 0:
                        put(f, x, y, c)
        rocking_tree(f, 19, [-2, 2][i % 2], i)
    elif i == 12:
        f = fill(GOLD)
    return f


FINALE_SECS = [0.418] * 12 + [0.6, 5.0]
