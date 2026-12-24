"""Fancy Like Christmas (Walker Hayes): scenes that follow the lyric moments (bells, Santa, mistletoe, karaoke,
peppermint mocha, the chorus list, the second verse's movie night / new phone / traffic / office / delivery boxes, the
bridge's buck, lamp and breaker-tripping lights). Built for the real net: few big objects, thin lit lines on black,
gaps >= 2 px, no fine interior detail. Generic imagery only (no logos, characters or likenesses)."""
from xmas2 import *
from parade import big_tree, chase, CHASE
from thin import thin_text
import nutrocker2 as n2

THIN_NOTE = ["  XX ", "  X X", "  X  ", "  X  ", "XXX  ", "XX   "]
NOTE_C = [RED, GREEN, GOLD, CYAN, MAG]


def note(f, x, y, c):
    spr(f, THIN_NOTE, x, y, X=c)


def sparkle(f, x, y, c=WHITE):
    put(f, x, y, c); put(f, x - 1, y, c); put(f, x + 1, y, c); put(f, x, y - 1, c); put(f, x, y + 1, c)


# ------------------------------------------------------------------------------------------------ intro + text
def sc_bounce_lights(t):
    """Intro groove: three strings of Christmas lights (green wire, big coloured bulbs hanging off it) swaying and
    bouncing to the beat like they're dancing."""
    f = blank()
    for row, (y0, ph) in enumerate(((1, 0), (6, 2))):
        sway = math.sin((t + ph) * math.pi / 2)                         # whole string swings on the beat
        pts = []
        for x in range(W):
            sag = 2.2 * math.sin(math.pi * ((x + row * 7) % 20) / 20)    # loops of wire between hooks
            y = y0 + sag * (1 + 0.35 * sway) + 0.5 * math.sin((x + t * 3 + row * 5) * 0.4)
            pts.append(y)
            put(f, x, y, (0, 110, 0))                                    # wire
        for i, x in enumerate(range(1 + row, W, 3)):                     # bulbs hang just under the wire
            c = LIGHT_COLS[(i + row + t // 2) % len(LIGHT_COLS)]
            yb = round(pts[x]) + 1
            put(f, x, yb, c); put(f, x, yb + 1, c)
    return f


WORDS = ["FANCY", "LIKE", "XMAS"]


def sc_fancy_words(t):
    """FANCY / LIKE / XMAS on the beat (thin letters, no border)."""
    f = blank()
    thin_text(f, WORDS[t % 3], 2, swap=t % 2)
    return f


def fancy_chorus(i):
    """Chorus opener: FANCY, LIKE, then XMAS with sparkles."""
    f = blank()
    if i == 0:
        thin_text(f, "FANCY", 2)
    elif i == 1:
        thin_text(f, "LIKE", 2, swap=1)
    else:
        thin_text(f, "XMAS", 2, swap=i % 2)
        for k, (x, y) in enumerate(((3, 2), (36, 9), (35, 2), (4, 9))):
            if (k + i) % 2 == 0:
                sparkle(f, x, y, [GOLD, WHITE][k % 2])
    return f


FANCY_CHORUS_SECS = [0.37, 0.37, 0.5, 0.5, 0.5, 0.5, 3.0]


# ------------------------------------------------------------------------------------------------ verse 1
def sc_bells(t):
    """'Christmas is back, bells...': two big jingle bells swinging toward each other on the beat."""
    f = blank()
    sw = [0, 1, 0, -1][t % 4]
    for k, x in enumerate((9, 23)):
        d = sw if k == 0 else -sw
        spr(f, BELL, x + d, 2)
        line(f, x + 3, 0, x + 3 + d, 1, GREEN); line(f, x + 4, 0, x + 4 + d, 1, GREEN)
    if t % 4 in (1, 3):
        for x, y in ((19, 2), (21, 5), (19, 8)):
            put(f, x, y, WHITE)
    return f


def sc_santa_laugh(t):
    """Santa (big face) laughing: mouth opens on the beat, snow behind."""
    f = blank()
    snow(f, t, n=5, seed=31)
    santa(f, 13, 0, mouth=t % 2 == 0)
    return f


MISTLETOE = ["  RR RR  ",
             "   RRR   ",
             " GG W GG ",
             "GGGGWGGGG",
             " GG   GG "]
HEART = [" XX XX ", "XXXXXXX", "XXXXXXX", " XXXXX ", "  XXX  ", "   X   "]
HEART_S = ["XX XX", "XXXXX", " XXX ", "  X  "]


def sc_mistletoe(t):
    """Mistletoe hanging from the top; a heart pops in and pulses."""
    f = blank()
    spr(f, MISTLETOE, 15, 0)
    line(f, 19, 0, 19, 0, GREEN)
    if t >= 2:
        if t % 2 == 0:
            spr(f, HEART, 16, 6, X=RED)
        else:
            spr(f, HEART_S, 17, 7, X=RED)
    if t >= 4:
        for k, (x, y) in enumerate(((6, 6), (31, 7))):
            spr(f, HEART_S, x, y + (t + k) % 2, X=[MAG, RED][k])
    return f


DIVA = ["RR          RR",
        " WW        WW ",
        "  RR  RRW RR  ",
        "   RR WWWWRR  ",
        "    RYSSSSY   ",
        "     YSSSSY   ",
        "    WWWWWWW   ",
        "     RRRRR    ",
        "     YYYYY    ",
        "    RRRRRRR   ",
        "   RRRRRRRRR  ",
        "  WWWWWWWWWWW "]


def sc_diva(t):
    """Karaoke: a singer in a red Santa dress with white fur trim, arms thrown up, notes bursting out."""
    f = blank()
    sway = [0, 1, 0, -1][t % 4]
    spr(f, DIVA, 13 + sway, 0)
    for k in range(4):
        p = (t + k * 2) % 6
        side = -1 if k % 2 == 0 else 1
        x = (11 - p * 2 - 4) if side < 0 else (28 + p * 2)
        note(f, x, 6 - p - (k // 2) * 2 + 2, NOTE_C[(k + t) % len(NOTE_C)])
    if t >= 6:                                               # the big high note: stars burst
        for k, (x, y) in enumerate(((3, 1), (36, 1), (6, 9), (33, 9))):
            if (k + t) % 2 == 0:
                sparkle(f, x, y, [GOLD, WHITE][k % 2])
    return f


CUP = ["  WWWWWWWWWW  ",
       " WWWWWWWWWWWW ",
       "  RRRRRRRRRR  ",
       "  RRRRRRRRRR  ",
       "  RRRGGGGRRR  ",
       "   RRGGGGRR   ",
       "   RRGGGGRR   ",
       "   RRRRRRRR   ",
       "    RRRRRR    "]
PEPPERMINT = [" RWR ", "WRWRW", "RWRWR", "WRWRW", " RWR "]


def sc_coffee(t):
    """Peppermint mocha: red holiday cup with a plain green circle, steam rising, peppermints bouncing."""
    f = blank()
    spr(f, CUP, 13, 3)
    for k, x0 in enumerate((16, 21)):                        # two steam wisps, wiggling up
        ph = (t + k) % 2
        put(f, x0 + ph, 2, WHITE); put(f, x0 + 1 - ph, 1, WHITE); put(f, x0 + ph, 0, WHITE)
    for k, x in enumerate((3, 32)):
        spr(f, PEPPERMINT, x, 5 - ((t + k) % 2) * 2)
    return f


# ------------------------------------------------------------------------------------------------ chorus list
def sc_tree_nutcracker(t):
    """Fake tree and a nutcracker side by side; the tree's lights chase, the nutcracker marches."""
    f = blank()
    big_tree(f, 12, t)
    n2.soldier(f, 25, legs='A' if t % 2 else 'B')
    return f


def sc_candy_cane(t):
    """One big candy cane, stripes rolling."""
    f = blank()
    pts = []
    for y in range(11, 3, -1):
        for dx in range(3):
            pts.append((17 + dx, y, y))
    for a in range(0, 181, 12):                              # hook: half circle to the right, 3 px thick
        r = math.radians(180 - a)
        for rr in (2.0, 3.0, 4.0):
            x = 22 + rr * math.cos(r); y = 4 - rr * math.sin(r) * 0.95
            pts.append((round(x), round(y), 4 - a / 20))
    for x, y, s in pts:
        stripe = int((s + x * 0.5 + t) // 2) % 2
        put(f, x, y, RED if stripe else WHITE)
    for k, (x, y) in enumerate(((6, 3), (32, 8), (8, 9), (33, 2))):
        if (k + t) % 3 == 0:
            sparkle(f, x, y, GOLD)
    return f


CAKE = ["  WWWWWWWWWWWWWW  ",
        " WWWWWWWWWWWWWWWW ",
        " WMMWMMWWMMWMMWWM ",
        " MMMMMMMMMMMMMMMM ",
        " MMMMMMMMMMMMMMMM ",
        " WWWWWWWWWWWWWWWW ",
        "  YYYYYYYYYYYYYY  "]


def sc_birthday_cake(t):
    """'...it's your birthday': a birthday cake (white icing dripping over pink), candles with flickering flames."""
    f = blank()
    spr(f, CAKE, 11, 5)
    for k, x in enumerate((14, 18, 22, 26)):
        block(f, x, 3, 1, 2, [RED, WHITE, GREEN, WHITE][k])                 # candle
        fl_ = [GOLD, ORG, (255, 235, 120)][(t + k) % 3]
        put(f, x, 2, fl_)
        put(f, x + (t + k) % 2, 1, fl_ if (t + k) % 3 else K)               # flame tip flickers
    for k, (x, y) in enumerate(((4, 3), (35, 3), (6, 9), (33, 9))):
        if (k + t) % 2 == 0:
            sparkle(f, x, y, [GOLD, WHITE][k % 2])
    return f


def inflated_snowman(f, x, s, lean=0):
    """Draw SNOWMAN squashed to a fraction s of its height, standing on the ground (row 11)."""
    h = len(SNOWMAN)
    n = max(1, round(h * s))
    for i in range(n):
        src = SNOWMAN[min(h - 1, int(i * h / n))]
        spr(f, [src], x + (lean if i < n / 2 else 0), H - n + i)


def blowup(i):
    """Inflatable snowman in the front yard: flat on the grass, puffing up, then wobbling."""
    f = blank()
    for x in range(0, W, 3):
        put(f, x, 11, GREEN)
    if i < 6:
        inflated_snowman(f, 15, [0.15, 0.3, 0.5, 0.7, 0.88, 1.0][i])
        if i < 5:
            put(f, 12, 10, WHITE); put(f, 26, 9 - i, WHITE)       # air puffs
    else:
        inflated_snowman(f, 15 + [0, 1, 0, -1][i % 4], 1.0)
    return f


BLOWUP_SECS = [0.25] * 6 + [0.37] * 8


APPLE = ["    N    ",
         "    NGG  ",
         " RRR RRR ",
         "RRRRRRRRR",
         "RRRRRRRRR",
         "RRRRRRRRR",
         " RRRRRRR ",
         "  RR RR  "]
BEE = ["WW ", "YYY", "YYY"]
CARD = ["WWWWWWW", "WRRRRRW", "WWWWWWW"]


def apple_bee_card(i):
    """'...gift card': an apple with a bee buzzing around it (0-7), then a gift card drops into a stocking (8+)."""
    f = blank()
    if i < 8:
        spr(f, APPLE, 15, 3)
        a = i * math.pi / 4                                  # bee loops back and forth above the apple
        bx, by = 18 + 13 * math.cos(a), 0 + (i % 2)
        spr(f, BEE, bx, by)
        put(f, bx - 2 if math.sin(a) > 0 else bx + 4, by + 1, GOLD)              # buzz trail
    else:
        spr(f, STOCKING, 24, 3)
        k = min(i - 8, 3)
        spr(f, CARD, 8 + k * 5, 1 + k)
        if k == 3:
            for x, y in ((22, 1), (32, 2)):
                sparkle(f, x, y, GOLD)
    return f


APPLE_BEE_SECS = [0.28] * 8 + [0.2, 0.2, 0.2, 3.0]


def sc_naughty(t):
    """'...naughty all night': NAUGHTY flashing red / white."""
    f = blank()
    thin_text(f, "NAUGHTY", 2)
    if t % 2:
        for y in range(H):
            for x in range(W):
                if f[y][x] != K:
                    f[y][x] = WHITE if (x + y) % 2 else RED
    return f


def sc_dance_bars(t):
    """'That's how we do': equalizer bars dancing to the beat."""
    f = blank()
    r = random.Random(t * 7 + 1)
    for k in range(9):
        x = 1 + k * 4 + (1 if k > 4 else 0)
        h = 3 + r.randrange(9) if t % 2 == 0 else 2 + r.randrange(6)
        c = [RED, GREEN, GOLD, CYAN, MAG][k % 5]
        block(f, x, H - h, 3, h, c)
    return f


# ------------------------------------------------------------------------------------------------ verse 2
PJ = [" SS ", " SS ", "RRRR", "RWWR", "RRRR", "RRRR", "R  R", "W  W"]          # 8 tall, white collar + feet


def sc_jammies(t):
    """Matching jammies: three of us in the same red PJs with white trim, bouncing in turn."""
    f = blank()
    for k, (x, tall) in enumerate(((9, 0), (18, 0), (27, 2))):     # third one is the kid (shorter)
        hop = 1 if (t + k) % 3 == 0 else 0
        rows = PJ if tall == 0 else PJ[:2] + PJ[3:]
        spr(f, rows, x, H - len(rows) - hop)
        spr(f, ["RRRRW"], x - 1 + (k % 2), H - len(rows) - hop - 1)           # Santa hat brim tip
    return f


HOUSE = ["        WWWWWWWWWWWWWWWW        ",
         "      WW                WW      ",
         "    WW                    WW    ",
         "  WWWWWWWWWWWWWWWWWWWWWWWWWWWW  ",
         "  RRRRRRRRRRRRRRRRRRRRRRRRRRRR  ",
         "  RR11RR22RRRRRRRRRR33RR44RRRR  ",
         "  RR11RR22RRRRRRRRRR33RR44RRRR  ",
         "  RRRRRRRRRRRRRRRRRRRRRRRRRRRR  ",
         "  RR55RRRRRRRRWWRRRRRRRRR66RRR  ",
         "  RR55RRRRRRRRWWRRRRRRRRR66RRR  ",
         "  RRRRRRRRRRRRWWRRRRRRRRRRRRRR  ",
         "  WWWWWWWWWWWWWWWWWWWWWWWWWWWW  "]


def sc_movie_house(t):
    """Movie night: a two-story brick house with white trim, windows flickering (TV light), lights on the roof."""
    f = blank()
    r = random.Random(t)
    win = {str(k): [GOLD, WHITE, CYAN, GOLD][r.randrange(4)] for k in range(1, 7)}
    spr(f, HOUSE, 4, 0, **win)
    for i, x in enumerate(range(13, 29, 3)):               # string of lights along the roof
        put(f, x, 0, LIGHT_COLS[(i + t) % len(LIGHT_COLS)])
    return f


PHONE = ["WWWWWWWWWW",
         "W        W",
         "W CC  MM W",
         "W CC  MM W",
         "W        W",
         "W GG  YY W",
         "W GG  YY W",
         "W        W",
         "W   WW   W",
         "WWWWWWWWWW"]


def phone_drop(i):
    """A new phone drops in, the screen lights up, sparkles."""
    f = blank()
    y = [-9, -6, -3, 1, 1, 1, 1, 1, 1, 1][min(i, 9)]
    spr(f, PHONE, 15, y)
    if i >= 4:
        for k, (x, yy) in enumerate(((11, 2), (28, 3), (12, 9), (29, 8))):
            if (k + i) % 2 == 0:
                sparkle(f, x, yy, [GOLD, WHITE][k % 2])
    return f


PHONE_SECS = [0.15, 0.15, 0.15] + [0.37] * 7


def sc_traffic(t):
    """Traffic: three lanes of red tail lights, stop and go, a few blinking brakes and turn signals."""
    f = blank()
    for lane, (y, sp) in enumerate(((2, 1), (6, 0), (10, 1))):
        for k in range(5):
            x = (k * 9 + lane * 3 + (t // 2) * sp) % 45 - 4
            on = not (k == (t + lane) % 5 and t % 2)
            c = RED if on else K
            block(f, x, y, 2, 1, c); block(f, x + 5, y, 2, 1, c)
            if k == 2 and lane == 1 and t % 2 == 0:
                put(f, x + 8, y, GOLD)
    return f


def sc_office(t):
    """Dad at the office: a tall building, windows lighting up one by one into the night."""
    f = blank()
    x0 = 12
    for y in range(H):
        put(f, x0, y, WHITE); put(f, x0 + 15, y, WHITE)
    for x in range(x0, x0 + 16):
        put(f, x, 0, WHITE)
    wins = [(x0 + 2 + c * 4, 2 + r * 3) for r in range(4) for c in range(3)]
    order = random.Random(5).sample(range(len(wins)), len(wins))
    n = min(len(wins), 3 + t)
    for j in order[:n]:
        x, y = wins[j]
        block(f, x, y, 3, 2, GOLD if j % 3 else WHITE)
    return f


BOX = ["NNNNYNNN", "N   Y  N", "NNNNYNNN"]          # outlined box (lit lines read better), tape down the middle


def boxes(i):
    """Delivery boxes stacking up, one per beat, then a little wobble."""
    f = blank()
    spots = [(5, 9), (16, 9), (27, 9), (10, 5), (21, 5), (16, 1)]
    n = min(i + 1, len(spots))
    for k in range(n):
        x, y = spots[k]
        if k == n - 1 and i < len(spots):
            y -= 1                                           # still dropping in
        spr(f, BOX, x + (([0, 1, 0, -1][i % 4]) if i >= len(spots) else 0), y)
    return f


BOXES_SECS = [0.37] * 6 + [0.37] * 4 + [3.0]


# ------------------------------------------------------------------------------------------------ bridge
LAMP = ["   YYYYYY   ",
        "  YYYYYYYY  ",
        " YYYYYYYYYY ",
        "     WW     ",
        "     WW     ",
        "     WW     ",
        "     WW     ",
        "   WWWWWW   "]


def lamp(i):
    """A lamp clicks on and glows."""
    f = blank()
    on = i >= 2
    spr(f, LAMP, 14, 3, Y=GOLD if on else (90, 60, 0))
    if on:
        for k, (x, y) in enumerate(((12, 1), (27, 1), (9, 4), (30, 4), (19, 0), (20, 0))):
            if (i + k) % 2 == 0 or i == 2:
                put(f, x, y, (255, 235, 140))
    return f


LAMP_SECS = [0.4, 0.4] + [0.37] * 8 + [3.0]

def breaker(i):
    """So many lights: bulbs fill the whole net, more and more, twinkling... then the breaker trips and it all goes dark."""
    f = blank()
    if i < 7:
        spots = [(x, y) for y in range(0, H, 2) for x in range((y // 2) % 2, W, 2)]
        n = int(len(spots) * min(1.0, 0.18 + i * 0.16))
        order = random.Random(9).sample(range(len(spots)), len(spots))
        for k, j in enumerate(order[:n]):
            x, y = spots[j]
            put(f, x, y, LIGHT_COLS[(j + i) % len(LIGHT_COLS)])
    return f                                                 # i >= 7: dark


BREAKER_SECS = [0.35] * 7 + [3.0]


def sc_kiss_santa(t):
    """'...kissin' Daddy Claus': Santa under the mistletoe, hearts floating up."""
    f = blank()
    santa(f, 3, 0)
    spr(f, MISTLETOE, 18, 0)
    for k in range(3):
        p = (t + k * 3) % 8
        spr(f, HEART_S, 21 + k * 6, 11 - p, X=[RED, MAG, RED][k])
    return f


def sc_sweep_up(t):
    """'Ooh' build: rows of lights filling from the bottom up."""
    f = blank()
    n = min(H, 2 + t * 2)
    for y in range(H - n, H):
        for x in range(0, W, 2):
            if (x // 2 + y) % 2 == 0:
                put(f, x + (y % 2), y, LIGHT_COLS[(y + t) % len(LIGHT_COLS)])
    return f


def finale(i):
    """Last 'fancy like': FANCY cut out of big flashes of colour, then black."""
    f = blank()
    if i < 6:
        txt = blank(); thin_text(txt, "FANCY", 2)
        bg = [RED, GREEN, BLUE, MAG, RED, GREEN][i]
        if i % 2 == 0:
            f = [[WHITE if txt[y][x] != K else bg for x in range(W)] for y in range(H)]
        else:
            f = txt
    return f


FINALE_SECS = [0.25] * 6 + [5.0]
