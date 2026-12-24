"""Sleigh Ride (The Ronettes): a horse-drawn sleigh ride through the snow (sleigh bells, the galloping horse, the
wonderland of snow, friends waving, rosy cheeks, two birds of a feather, the road ahead) with the ring-a-ling /
ding-dong bells on the backing vocals. Real-net rules: few big objects, lit lines on black, gaps >= 2 px."""
from xmas2 import *
import fancy as fl

note, sparkle = fl.note, fl.sparkle

HORSE = [["          WW ", "         WWWW", "WWWWWWWWWWW  ", "WWWWWWWWWW   ", " W  W  W  W  ", " W  W  W  W  "],
         ["          WW ", "         WWWW", "WWWWWWWWWWW  ", "WWWWWWWWWW   ", "  W W   W W  ", " W   W W   W "]]
SLEIGH = ["R        ", "RR       ", "RRRRRRRRR", " RRRRRRR ", "YYYYYYYYYY"]


def horse_sleigh(f, x, y, t):
    spr(f, SLEIGH, x, y + 2)
    for k in range(3):
        put(f, x + 10 + k * 1, y + 3, GOLD)                  # harness with bells
    spr(f, HORSE[t % 2], x + 12, y)


def sc_sleigh_ride(t):
    """A red sleigh pulled by a white horse, gliding across the snow, bells on the harness."""
    f = blank()
    for x in range(W):
        put(f, x, 11, WHITE)
    snow(f, t, n=5, seed=51)
    horse_sleigh(f, (t * 4) % 66 - 26, 4, t)
    return f


BELL_S = [" YY ", "YYYY", "YYYY", " YY "]


def sc_sleigh_bells(t):
    """'Just hear those sleigh bells jingling': a red strap of gold sleigh bells shaking on the beat."""
    f = blank()
    sag = lambda x: 2 + round(2 * math.sin(math.pi * x / W))
    for x in range(W):
        put(f, x, sag(x), RED)
    for k in range(6):
        x = 2 + k * 6 + [0, 1, 0, -1][(t + k) % 4]
        spr(f, BELL_S, x, sag(x) + 1)
        if (t + k) % 2 == 0:
            put(f, x + 1, sag(x) + 6, WHITE)
    return f


FRIEND = [" SS ", " SS ", "XXXX", "XXXX", " XX ", " BB "]
FRIEND_WAVE = ["S SS", "XSS ", "XXXX", " XXX", " XX ", " BB "]


def sc_friends(t):
    """'Outside the snow is falling and friends are calling yoo-hoo': friends in the snow, waving."""
    f = blank()
    for x in range(W):
        put(f, x, 11, WHITE)
    snow(f, t, n=9, seed=13)
    for k, (x, c) in enumerate(((8, RED), (18, GREEN), (28, BLUE))):
        spr(f, FRIEND_WAVE if (t + k) % 2 == 0 else FRIEND, x, 5, X=c)
    return f


def sc_together(t):
    """'...a sleigh ride together with you': the sleigh with hearts floating up from it."""
    f = blank()
    for x in range(W):
        put(f, x, 11, WHITE)
    horse_sleigh(f, 6, 4, t)
    for k in range(3):
        p = (t + k * 3) % 8
        spr(f, fl.HEART_S, 6 + k * 4, 3 - p * 0.5 if p < 6 else -9, X=[RED, MAG, RED][k])
    return f


GALLOP = [["           WW  ", "          WWWW ", " WWWWWWWWWWWW  ", "WWWWWWWWWWWW   ", "W W      W W   ", "W  W    W   W  "],
          ["           WW  ", "          WWWW ", " WWWWWWWWWWWW  ", "WWWWWWWWWWWW   ", " W  W   W  W   ", "  W  W W  W    "],
          ["            WW ", "           WWWW", " WWWWWWWWWWWW  ", "WWWWWWWWWWWW   ", "  WW     WW    ", "   W     W     "]]


def sc_giddyup(t):
    """'Giddy-yap, giddy-yap...': a big white horse galloping, mane flying, snow kicked up behind."""
    f = blank()
    spr(f, GALLOP[t % 3], 12, 3 - (t % 3 == 2))
    for k in range(3):
        put(f, 10 - k * 3 - (t % 2), 9 - k % 2, WHITE)
    for x in range(W):
        if (x + t * 3) % 4 == 0:
            put(f, x, 11, WHITE)
    return f


HAND_L = ["XXX   ", "XXXX  ", "XXXXXX", "XXXXXX", "XXXX  "]


def sc_holding_hands(t):
    """'...it's grand, just holding your hand': two mittened hands meeting in the middle, a heart above."""
    f = blank()
    gap = max(0, 4 - t)
    spr(f, HAND_L, 12 - gap, 5, X=RED)
    spr(f, [r[::-1] for r in HAND_L], 22 + gap, 5, X=GREEN)
    if gap == 0:
        spr(f, fl.HEART_S, 18, 0 + (t % 2), X=RED)
    return f


def sc_gliding_song(t):
    """'We're gliding along with a song': the sleigh gliding, notes trailing behind it."""
    f = sc_sleigh_ride(t)
    x = (t * 4) % 66 - 26
    for k in range(3):
        note(f, x - 6 - k * 6, 1 + (t + k) % 3, fl.NOTE_C[k])
    return f


FACE = [" SSSS ", "SSSSSS", "SKSSKS", "PSSSSP", "SSKKSS", " SSSS "]


def sc_rosy(t):
    """'Our cheeks are nice and rosy and comfy cozy are we': two round faces in hats and scarves, rosy cheeks glowing."""
    f = blank()
    for k, (x, hat) in enumerate(((10, RED), (24, GREEN))):
        spr(f, ["  XXXX  ", " XXXXXX "], x - 1, 0, X=hat)
        spr(f, FACE, x, 2, P=(255, 60, 140) if (t + k) % 2 else (255, 120, 170))
        block(f, x - 1, 8, 8, 2, [GREEN, RED][k])
    snow(f, t, n=4, seed=8)
    return f


BIRD = [" XX  ", "XXXXY", " XXX ", "  XX "]


def sc_two_birds(t):
    """'...snuggled up together like two birds of a feather': two little birds on a branch, cuddling, hearts popping."""
    f = blank()
    for x in range(6, 34):
        put(f, x, 8, (150, 90, 10))
    lean = 1 if t % 4 in (1, 2) else 0
    spr(f, BIRD, 14 + lean, 4, X=RED)
    spr(f, [r[::-1] for r in BIRD], 21 - lean, 4, X=CYAN)
    if lean:
        spr(f, fl.HEART_S, 18, 0, X=MAG)
    snow(f, t, n=4, seed=19)
    return f


def sc_road(t):
    """'Let's take that road before us and sing a chorus or two': a snowy road stretching into the distance, trees
    sliding past, notes floating up."""
    f = blank()
    for y in range(4, H):
        half = (y - 3) * 2.2
        put(f, 19.5 - half, y, WHITE); put(f, 19.5 + half, y, WHITE)
        if (y + t) % 3 == 0:
            put(f, 19.5, y, GOLD)
    for k in range(2):
        d = (t + k * 5) % 10
        y = 4 + d * 0.7
        for side in (-1, 1):
            x = 19.5 + side * (4 + d * 2)
            spr(f, ["  G  ", " GGG ", "GGGGG"], x - 2, y - 3, G=GREEN)
    note(f, 4, 1 + t % 2, RED); note(f, 31, 2 - t % 2, GOLD)
    return f


def finale(i):
    """Fade-out: the sleigh rides off toward the horizon, getting smaller, snow falling, then dark."""
    f = blank()
    snow(f, i, n=6, seed=61)
    if i < 6:
        horse_sleigh(f, 4 + i * 3, 4, i)
    elif i < 11:
        s = i - 6
        x = 24 + s * 2
        block(f, x, 7, max(1, 4 - s), 2, RED); block(f, x + 4 - s, 6, max(1, 3 - s // 2), 2, WHITE)
    elif i < 13:
        put(f, 36, 8, GOLD)
    else:
        f = blank()
    return f


FINALE_SECS = [0.65] * 6 + [1.0] * 5 + [1.2, 1.2, 4.0]
