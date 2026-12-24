"""A Holly Jolly Christmas (Burl Ives): warm and classic. HOLLY / JOLLY / CHRISTMAS on every title line, plus the lyric
moments (the tree, snow, a cup of cheer, walking down the street, friends, mistletoe, a kiss, 'in case you didn't hear',
'oh by golly'), with a generic snowman for the instrumental. Real-net rules: few big objects, lit lines on black."""
from xmas2 import *
from thin import thin_text
import fancy as fl

sparkle = fl.sparkle


def holly_words(i):
    """'Have a holly jolly Christmas': HOLLY, JOLLY, CHRISTMAS on the words, then sparkles."""
    f = blank()
    thin_text(f, ["HOLLY", "JOLLY", "CHRISTMAS"][min(i, 2)], 2, swap=i % 2)
    if i >= 3:
        for k, (x, y) in enumerate(((1, 1), (38, 10), (38, 1), (1, 10))):
            if (k + i) % 2 == 0:
                put(f, x, y, [GOLD, WHITE][k % 2])
    return f


HOLLY_WORD_SECS = [0.6, 0.55] + [0.42] * 8 + [2.0]

LAMP_POST = [" YYY ", " YYY ", "  W  ", "  W  ", "  W  ", "  W  ", "  W  ", "  W  ", " WWW "]
WALKER = [[" SS ", " SS ", "RRRR", "RRRR", " BB ", " B B"], [" SS ", " SS ", "RRRR", "RRRR", " BB ", "B  B"]]


def sc_street(t):
    """'...and when you walk down the street': lamp posts glowing along a snowy street, a figure strolling past."""
    f = blank()
    for x in range(W):
        put(f, x, 11, WHITE)
    for k in range(3):
        x = (k * 15 - t) % 45 - 3
        spr(f, LAMP_POST, x, 2)
    spr(f, WALKER[t % 2], 18, 5)
    snow(f, t, n=4, seed=71)
    return f


LIPS = ["  RRR   RRR  ", " RRRRR RRRRR ", "RRRRRRRRRRRRR", " RRRRRRRRRRR ", "   RRRRRRR   "]


def sc_kiss(t):
    """'...kiss her once for me': big red lips puckering, hearts floating off."""
    f = blank()
    spr(f, LIPS, 13, 4 - (t % 2))
    for k in range(3):
        p = (t + k * 2) % 6
        spr(f, fl.HEART_S, [4, 31, 24][k], 7 - p, X=[MAG, RED, (255, 60, 140)][k])
    return f


MEGAPHONE = ["      XX", "    XXXX", "XXXXXXXX", "XXXXXXXX", "    XXXX", "      XX"]


def sc_megaphone(t):
    """'...and in case you didn't hear': a megaphone with sound waves rippling out."""
    f = blank()
    spr(f, MEGAPHONE, 8, 3, X=RED)
    for k in range(3):
        r = 2 + ((t + k * 2) % 6) * 2
        for dy in range(-3, 4):
            put(f, 17 + r - abs(dy) * 0.5, 5.5 + dy, [WHITE, GOLD, WHITE][k])
    return f


def finale(i):
    """Outro: a holly wreath builds and twinkles, HOLLY / JOLLY flash, then dark."""
    f = blank()
    if i < 10:
        wreath(f, 19.5, 5.5, i)
        if i >= 6:
            for k, (x, y) in enumerate(((4, 2), (35, 2), (4, 9), (35, 9))):
                if (k + i) % 2 == 0:
                    sparkle(f, x, y, [GOLD, WHITE][k % 2])
    elif i < 16:
        thin_text(f, ["HOLLY", "JOLLY"][i % 2], 2, swap=i % 2)
    return f


FINALE_SECS = [0.84] * 10 + [0.42] * 6 + [5.0]
