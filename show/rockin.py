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


GIRL = [" YY ", " SS ", "RRRR", "RRRR", "RRRRR", "RRRRRR", " S  S"]
BOY = [" NN ", " SS ", "GGGG", "GGGG", "GGGG", " BB ", " BB "]


def sc_mistletoe_couple(t):
    """'Mistletoe hung where you can see every couple...': a couple under the mistletoe leaning in, a heart pops."""
    f = blank()
    spr(f, fl.MISTLETOE, 15, 0)
    lean = 1 if t % 4 in (1, 2) or t >= 6 else 0
    spr(f, GIRL, 12 + lean, 5)
    spr(f, BOY, 24 - lean, 5)
    if t >= 6:
        for k, x in enumerate((3, 32)):
            spr(f, fl.HEART_S, x, 5 - ((t + k) % 2), X=[RED, MAG][k])
    return f


PIE = ["      WWW       ",
       "     WWWWW      ",
       "  YYYYYYYYYYYY  ",
       " YOOOOOOOOOOOOY ",
       " YOOOOOOOOOOOOY ",
       "  YYYYYYYYYYYY  ",
       "   WWWWWWWWWW   "]


def sc_pumpkin_pie(t):
    """'Later we'll have some pumpkin pie': a pumpkin pie with whipped cream on top, steam rising."""
    f = blank()
    spr(f, PIE, 12, 4)
    for k, x0 in enumerate((15, 24)):
        ph = (t + k) % 2
        put(f, x0 + ph, 2, WHITE); put(f, x0 + 1 - ph, 1, WHITE); put(f, x0 + ph, 0, WHITE)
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


def sc_hearts(t):
    """'You will get a sentimental feeling': hearts floating up."""
    f = blank()
    for k in range(5):
        x = 2 + k * 8
        p = (t + k * 2) % 10
        y = 11 - p * 1.4
        if k % 2 == 0:
            spr(f, fl.HEART, x, y, X=[RED, MAG, PINK][k % 3])
        else:
            spr(f, fl.HEART_S, x + 1, y, X=[PINK, RED][k % 2])
    return f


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
    if t >= 4:
        for k, (x, y) in enumerate(((5, 9), (15, 10), (25, 9), (35, 10))):
            if (k + t) % 2 == 0:
                sparkle(f, x, y, GOLD)
    return f


def sc_happy_holiday(t):
    """'Have a happy holiday': HAPPY / HOLIDAY on the beat."""
    f = blank()
    thin_text(f, ["HAPPY", "HOLIDAY"][t % 2], 2, swap=(t // 2) % 2)
    return f


DANCE = [
    [" SS  ", " SS  ", "XXXX ", "XXXXX", "XXXX ", " X X ", "X   X", "X   X"],
    ["  SS ", "  SS ", " XXXX", "XXXXX", " XXXX", " X X ", "  X X", " X  X"],
]


def sc_twist(t):
    """'Everyone dancing merrily': four dancers doing the twist, alternating poses on the beat."""
    f = blank()
    for k, (x, c) in enumerate(((3, RED), (13, GREEN), (23, MAG), (33, CYAN))):
        spr(f, DANCE[(t + k) % 2], x, 4 - ((t + k) % 2), X=c)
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
    spr(f, SAX, 12 + tilt, 1)
    for k in range(3):
        p = (t + k * 2) % 6
        note(f, 25 + p * 2, 6 - p, NOTE_C[(k + t) % len(NOTE_C)])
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
