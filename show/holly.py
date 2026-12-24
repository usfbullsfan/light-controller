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


# ---------------------------------------------------------------------------------------------- Dec 23 review redo
import thin as _thin
import sleigh as _sl
import rockin as _rk

BUILD_COLS = [RED, GREEN, GOLD, CYAN, MAG, WHITE]


def build_words(words, end_hold=2.0):
    """Letters appear one at a time, no spaces, each word its own colour; scrolls left when it runs off the edge.
    words = [(WORD, start_offset_seconds), ...]. Returns (frames, secs)."""
    letters, times = [], []
    for k, (w, t0) in enumerate(words):
        t1 = words[k + 1][1] if k + 1 < len(words) else t0 + 0.5
        for j, ch in enumerate(w):
            letters.append((ch, BUILD_COLS[k % len(BUILD_COLS)]))
            times.append(t0 + (t1 - t0) * j / len(w))
    frames = []
    for n in range(1, len(letters) + 1):
        f = blank()
        widths = [len(_thin.T4[c][0]) for c, _ in letters[:n]]
        total = sum(widths) + (n - 1)
        x = 1 if total <= W - 2 else W - 1 - total
        for (c, col), wd in zip(letters[:n], widths):
            for yy, row in enumerate(_thin.T4[c]):
                for xx, ch in enumerate(row):
                    if ch != ' ':
                        put(f, x + xx, 2 + yy, col)
            x += wd + 1
        frames.append(f)
    secs = [round(b - a, 3) for a, b in zip(times, times[1:])] + [end_hold]
    return frames, secs


KISS = build_words([("KISS", 0.0), ("HER", 0.94), ("ONCE", 1.16), ("FOR", 2.0), ("ME", 2.44)])
HEAR = build_words([("IN", 0.0), ("CASE", 0.14), ("YOU", 0.38), ("DIDNT", 0.76), ("HEAR", 1.5)])


def oh_by_golly(by, golly):
    """'Oh by golly': OH, the rocking tree, BY, GOLLY (times relative to 'oh')."""
    def oh():
        f = blank(); thin_text(f, "OH", 2); return f
    def word(w, s):
        f = blank(); thin_text(f, w, 2, swap=s); return f
    tree = [_rk.sc_rocking_tree(t) for t in range(4)]
    frames = [oh()] + tree + [word("BY", 1), word("GOLLY", 0)]
    t_tree = 0.6
    secs = [t_tree] + [(by - t_tree) / 4] * 4 + [golly - by, 2.0]
    return frames, secs


GOLLY1 = oh_by_golly(1.72, 2.2)
GOLLY2 = oh_by_golly(0.7, 1.34)


def sc_big_wave(t):
    """Big friends waving in the snow (for 'say hello to friends you know')."""
    return _sl.yoo_hoo(t % 4)


BIG_MISTLETOE = ["    RRR  RRR    ",
                 "   RRRRRRRRRR   ",
                 "     RRRRRR     ",
                 "  GGGG WW GGGG  ",
                 " GGGGGGWWGGGGGG ",
                 "GGGGG  WW  GGGGG",
                 " GGG        GGG "]


def sc_big_mistletoe(t):
    """'Oh ho, the mistletoe': a big sprig of mistletoe (red bow, leaves, white berries) swaying, hearts popping."""
    f = blank()
    spr(f, BIG_MISTLETOE, 12 + [0, 1, 0, -1][t % 4], 0)
    for k, x in enumerate((3, 32)):
        if (t + k) % 2 == 0:
            spr(f, fl.HEART_S, x, 6 - (t % 2), X=[RED, MAG][k])
    return f


def finale2(i):
    """Outro (the track fades from about 2:08): a holly wreath builds and twinkles, HOLLY / JOLLY, then dark."""
    f = blank()
    if i < 8:
        wreath(f, 19.5, 5.5, i)
        if i >= 5:
            for k, (x, y) in enumerate(((4, 2), (35, 2), (4, 9), (35, 9))):
                if (k + i) % 2 == 0:
                    sparkle(f, x, y, [GOLD, WHITE][k % 2])
    elif i < 12:
        thin_text(f, ["HOLLY", "JOLLY"][i % 2], 2, swap=i % 2)
    return f


FINALE2_SECS = [0.7] * 8 + [0.42] * 4 + [5.0]


# ---- second pass (timed to the vocal stem) --------------------------------------------------------------------
WAVER = [  # arm out to the side, then straight up: hand swings side to side = a wave
    ["        SS", "        SS", "    SS XX ", "    SS XX ", "   XXXXX  ", " XXXXXX   ", " XXXXXX   ",
     "  XXXX    ", "  XXXX    ", "  B  B    ", "  B  B    "],
    ["      SS  ", "      SS  ", "    SSXX  ", "    SSXX  ", "   XXXXX  ", " XXXXXX   ", " XXXXXX   ",
     "  XXXX    ", "  XXXX    ", "  B  B    ", "  B  B    "],
]


def sc_wavers(t):
    """'Say hello to friends you know': three big friends waving, out of step, light snow."""
    f = blank()
    for k, (x, c) in enumerate(((2, RED), (15, GREEN), (28, BLUE))):
        spr(f, WAVER[(t + k) % 2], x, 1, X=c)
    snow(f, t, n=5, seed=17)
    return f


def sc_big_mistletoe2(t):
    """'Oh ho, the mistletoe': the mistletoe sprig drawn at double size, swaying, hearts popping either side."""
    f = blank()
    sw = [0, 1, 0, -1][t % 4]
    rows = fl.MISTLETOE
    x0 = 11 + sw
    put(f, 20, 0, WHITE)                                     # string
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            c = {'R': RED, 'G': GREEN, 'W': WHITE}.get(ch)
            if c:
                block(f, x0 + dx * 2, 1 + dy * 2, 2, 2, c)
    for k, x in enumerate((2, 33)):
        if (t + k) % 2 == 0:
            spr(f, fl.HEART_S, x, 5 - (t % 2), X=[RED, MAG][k])
    return f


KISS2 = build_words([("KISS", 0.0), ("HER", 0.42), ("ONCE", 0.7), ("FOR", 1.42), ("ME", 1.6)], end_hold=2.0)
HEAR2 = build_words([("IN", 0.0), ("CASE", 0.32), ("YOU", 0.58), ("DIDNT", 0.94), ("HEAR", 1.64)], end_hold=2.0)


def tree_golly(tree_s, by, golly):
    """Rocking tree for tree_s seconds, then OH / BY / GOLLY on the words (by, golly relative to OH)."""
    def word(w, s):
        f = blank(); thin_text(f, w, 2, swap=s); return f
    n = max(2, round(tree_s / 0.42))
    frames = [_rk.sc_rocking_tree(t) for t in range(n)] + [word("OH", 0), word("BY", 1), word("GOLLY", 0)]
    secs = [round(tree_s / n, 3)] * n + [by, golly - by, 2.0]
    return frames, secs


GOLLY_A = tree_golly(1.8, 0.54, 0.9)      # tree from 60.4, OH 62.2
GOLLY_B = tree_golly(1.8, 0.54, 0.9)      # tree from 115.1, OH 116.9


def finale3(i):
    """Outro, done before the track fades (~2:08): wreath builds and twinkles, HOLLY / JOLLY, dark."""
    f = blank()
    if i < 6:
        wreath(f, 19.5, 5.5, i)
        if i >= 3:
            for k, (x, y) in enumerate(((4, 2), (35, 2), (4, 9), (35, 9))):
                if (k + i) % 2 == 0:
                    sparkle(f, x, y, [GOLD, WHITE][k % 2])
    elif i < 8:
        thin_text(f, ["HOLLY", "JOLLY"][i % 2], 2, swap=i % 2)
    return f


FINALE3_SECS = [0.4] * 6 + [0.6, 0.6] + [4.0]


WAVER = [
    ["      SS  ", " SS   SS  ", " SS   XX  ", "XXXXXXXX  ", "XXXX      ", "XXXX      ", "XXXX      ", "XXXX      ",
     "B  B      ", "B  B      ", "B  B      "],
    ["        SS", " SS     SS", " SS    XX ", "XXXXXXX   ", "XXXX      ", "XXXX      ", "XXXX      ", "XXXX      ",
     "B  B      ", "B  B      ", "B  B      "],
]


def sc_wavers(t):
    f = blank()
    for k, (x, c) in enumerate(((4, RED), (17, GREEN), (30, BLUE))):
        spr(f, WAVER[(t + k) % 2], x, 1, X=c)
    snow(f, t, n=5, seed=17)
    return f


def build_words(words, end_hold=2.0, min_s=0.15):
    """Letters appear left to right, no spaces, each word its own colour, timed to the words; when letters would come
    faster than min_s apart, a word is revealed in chunks. words = [(WORD, offset_s), ...]."""
    letters, steps = [], []          # steps: (n_letters_shown, time)
    for k, (w, t0) in enumerate(words):
        t1 = words[k + 1][1] if k + 1 < len(words) else t0 + 0.5
        for ch in w:
            letters.append((ch, BUILD_COLS[k % len(BUILD_COLS)]))
        chunks = max(1, min(len(w), int((t1 - t0) / min_s)))
        base = len(letters) - len(w)
        for j in range(chunks):
            steps.append((base + round(len(w) * (j + 1) / chunks), t0 + (t1 - t0) * j / chunks))
    frames = []
    for n, _ in steps:
        f = blank()
        widths = [len(_thin.T4[c][0]) for c, _ in letters[:n]]
        total = sum(widths) + (n - 1)
        x = 1 if total <= W - 2 else W - 1 - total
        for (c, col), wd in zip(letters[:n], widths):
            for yy, row in enumerate(_thin.T4[c]):
                for xx, ch in enumerate(row):
                    if ch != ' ':
                        put(f, x + xx, 2 + yy, col)
            x += wd + 1
        frames.append(f)
    ts = [t for _, t in steps]
    return frames, [round(b - a, 3) for a, b in zip(ts, ts[1:])] + [end_hold]


KISS2 = build_words([("KISS", 0.0), ("HER", 0.42), ("ONCE", 0.7), ("FOR", 1.42), ("ME", 1.6)])
HEAR2 = build_words([("IN", 0.0), ("CASE", 0.32), ("YOU", 0.58), ("DIDNT", 0.94), ("HEAR", 1.64)])


def finale4(i):
    """Outro to the real end of the track (~128.7 s): wreath builds and twinkles, HOLLY / JOLLY, dark."""
    f = blank()
    if i < 8:
        wreath(f, 19.5, 5.5, i)
        if i >= 4:
            for k, (x, y) in enumerate(((4, 2), (35, 2), (4, 9), (35, 9))):
                if (k + i) % 2 == 0:
                    sparkle(f, x, y, [GOLD, WHITE][k % 2])
    elif i < 10:
        thin_text(f, ["HOLLY", "JOLLY"][i % 2], 2, swap=i % 2)
    return f


FINALE4_SECS = [0.5] * 8 + [0.7, 0.7] + [1.0]
