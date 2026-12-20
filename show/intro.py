"""Opening pageant for the full show, timed to the announcer intro (data/intro.m4a, ~25 s).
Electrical-parade style: bulbs chasing on black, building to FRONT / YARD / LIGHT / SHOW on the spoken words.
Frame times (seconds) are in INTRO_SECS; the words land on Michael's reading (aligned from his recording)."""
from xmas2 import *
from parade import border, lit, chase, mask_of, CHASE, HOUSE, big_tree, sc_star_float
import nutrocker2 as n2

F_ = ["XXXXX", "XXXXX", "XX   ", "XXXX ", "XXXX ", "XX   ", "XX   ", "XX   "]
N_ = ["XX   XX", "XXX  XX", "XXXX XX", "XX XXXX", "XX  XXX", "XX   XX", "XX   XX", "XX   XX"]
D_ = ["XXXXX ", "XXXXXX", "XX  XX", "XX  XX", "XX  XX", "XX  XX", "XXXXXX", "XXXXX "]
L_ = ["XX   ", "XX   ", "XX   ", "XX   ", "XX   ", "XX   ", "XXXXX", "XXXXX"]
I_ = ["XX"] * 8
G_ = [" XXXXX", "XXXXXX", "XX    ", "XX XXX", "XX XXX", "XX  XX", "XXXXXX", " XXXX "]
W_ = ["XX   XX", "XX   XX", "XX   XX", "XX X XX", "XXXXXXX", "XXX XXX", "XX   XX", "XX   XX"]
T_ = ["XXXXXX", "XXXXXX", "  XX  ", "  XX  ", "  XX  ", "  XX  ", "  XX  ", "  XX  "]
WORDS = {'FRONT': [F_, R_, O_, N_, T_], 'YARD': [Y_, A_, R_, D_], 'LIGHT': [L_, I_, G_, H_, T_],
         'SHOW': [S_, H_, O_, W_]}


def _border_build(f, k):
    ring = 2 * (W + H) - 4
    border(f, k, 'xmas', n=int(ring * (k + 1) / 4))


def _sparkles(f, k):
    r = random.Random(30 + k)
    for _ in range(18):
        put(f, r.randrange(1, W - 1), r.randrange(1, H - 1), [WHITE, GOLD, RED, GREEN, CYAN][r.randrange(5)])


def _house(f, k):
    lit(f, HOUSE, 14, 0, k, 'xmas', N=BLUE)                  # a front-yard house with its roofline in lights
    for x, c in ((3, GREEN), (31, GREEN)):
        spr(f, ["  G  ", " GGG ", "GGGGG", " GGG ", "GGGGG", "  O  "], x, 5, G=c, O=ORG)
        put(f, x + 2, 4, [GOLD, WHITE][(k + x) % 2])


def _spotlights(f, k):
    for side, x0 in ((0, 1), (1, 38)):
        ang = (0.35 + 0.25 * ((k + side) % 2)) * (1 if side == 0 else -1)
        for i in range(14):
            x = x0 + i * math.sin(ang) * 2.2 * (1 if side == 0 else 1)
            y = 11 - i * math.cos(ang) * 0.85
            put(f, x, y, WHITE); put(f, x + (1 if side == 0 else -1), y, GOLD)


def _night(f, k):
    block(f, 33, 1, 4, 3, (255, 220, 120)); block(f, 33, 1, 2, 2, K)        # crescent moon
    r = random.Random(4)
    for i in range(12):
        if (i + k) % 3:
            put(f, r.randrange(0, 30), r.randrange(0, 10), WHITE)
    for j in range(2):
        n2.bignote(f, 6 + j * 13, 6 - ((k + j) % 3), [RED, GREEN][j])


def _lights_pop(f, k):
    r = random.Random(77)
    pts = [(r.randrange(1, W - 1), r.randrange(1, H - 1)) for _ in range(60)]
    for i, (x, y) in enumerate(pts[:12 + k * 16]):
        put(f, x, y, LIGHT_COLS[(i + k) % len(LIGHT_COLS)])


def _notes(f, k):
    for j in range(4):
        n2.bignote(f, 2 + j * 10, 6 - ((k + j) % 3) * 2, [RED, GREEN, GOLD, WHITE][(j + k) % 4])


def _word(f, w, k, flash=False):
    from xmas2 import word
    border(f, k, 'xmas')
    if flash:
        for x in range(1, W - 1):
            put(f, x, 0, [RED, WHITE, GREEN][(x + k) % 3]); put(f, x, 11, [RED, WHITE, GREEN][(x - k) % 3])
    word(f, WORDS[w], 2, swap=k % 2)


def intro_frame(i):
    f = blank()
    if i < 4:
        _border_build(f, i)
    elif i < 6:
        _sparkles(f, i)
    elif i < 8:
        _house(f, i)
    elif i < 10:
        _spotlights(f, i)
    elif i < 13:
        return sc_star_float(i)                                 # "spectacular festive pageant": a lit float
    elif i < 16:
        _night(f, i)
    elif i < 20:
        _lights_pop(f, i - 16)
    elif i < 23:
        _notes(f, i)
    else:
        seq = ['FRONT', 'YARD', 'LIGHT', 'SHOW', 'FRONT', 'YARD', 'LIGHT', 'SHOW', 'SHOW']
        _word(f, seq[i - 23], i, flash=i >= 27)
    return f


# 0 music | 2.8 "Ladies and gentlemen" | 4.2 "happy place" | 6.8 "Remy proudly presents" | 8.8 "pageant" |
# 11.5 "nighttime music" | 14.3 "sparkling lights" | 16.7 "classic and new sounds" | 18.75 FRONT 19.59 YARD
# 20.35 LIGHT 20.77 SHOW | then the four words cycle with a flashing border until the countdown takes over
# frame 0 is held 0.8 s longer: the time between the opening appearing on the net and tapping Start announcer
INTRO_SECS = [1.5] + [0.7] * 3 +  [0.68] * 2 + [1.31] * 2 + [1.0] * 2 + [0.9] * 3 + [0.93] * 3 + [0.6] * 4 + [0.68] * 3 + \
             [0.84, 0.76, 0.42, 1.0] + [0.55] * 4 + [2.5]
INTRO_FRAMES = 32
