"""Thin lettering for the real net (1-px strokes, no outline): bold outlined letters looked chunky on the net.
thin_text(f, "MERRY", y0) centres a word; letters alternate red / green. 4-wide letters, or 3-wide if the word
would not fit (CHRISTMAS)."""
from lib import put, W, RED, GREEN

T4 = {
    'A': [" XX ", "X  X", "X  X", "X  X", "XXXX", "X  X", "X  X", "X  X"],
    'C': [" XXX", "X   ", "X   ", "X   ", "X   ", "X   ", "X   ", " XXX"],
    '1': [" X  ", "XX  ", " X  ", " X  ", " X  ", " X  ", " X  ", "XXX "],
    '2': [" XX ", "X  X", "   X", "   X", "  X ", " X  ", "X   ", "XXXX"],
    'B': ["XXX ", "X  X", "X  X", "XXX ", "X  X", "X  X", "X  X", "XXX "],
    'D': ["XXX ", "X  X", "X  X", "X  X", "X  X", "X  X", "X  X", "XXX "],
    'E': ["XXXX", "X   ", "X   ", "XXX ", "X   ", "X   ", "X   ", "XXXX"],
    'F': ["XXXX", "X   ", "X   ", "XXX ", "X   ", "X   ", "X   ", "X   "],
    'G': [" XXX", "X   ", "X   ", "X XX", "X  X", "X  X", "X  X", " XXX"],
    'H': ["X  X", "X  X", "X  X", "XXXX", "X  X", "X  X", "X  X", "X  X"],
    'I': ["XXX", " X ", " X ", " X ", " X ", " X ", " X ", "XXX"],
    'J': ["  XX", "   X", "   X", "   X", "   X", "X  X", "X  X", " XX "],
    'K': ["X  X", "X  X", "X X ", "XX  ", "XX  ", "X X ", "X  X", "X  X"],
    'L': ["X   ", "X   ", "X   ", "X   ", "X   ", "X   ", "X   ", "XXXX"],
    'M': ["X   X", "XX XX", "X X X", "X   X", "X   X", "X   X", "X   X", "X   X"],
    'N': ["X  X", "XX X", "XX X", "X XX", "X XX", "X  X", "X  X", "X  X"],
    'O': [" XX ", "X  X", "X  X", "X  X", "X  X", "X  X", "X  X", " XX "],
    'P': ["XXX ", "X  X", "X  X", "XXX ", "X   ", "X   ", "X   ", "X   "],
    'R': ["XXX ", "X  X", "X  X", "XXX ", "X X ", "X  X", "X  X", "X  X"],
    'S': [" XXX", "X   ", "X   ", " XX ", "   X", "   X", "   X", "XXX "],
    'T': ["XXXXX", "  X  ", "  X  ", "  X  ", "  X  ", "  X  ", "  X  ", "  X  "],
    'U': ["X  X", "X  X", "X  X", "X  X", "X  X", "X  X", "X  X", " XX "],
    'V': ["X   X", "X   X", "X   X", "X   X", " X X ", " X X ", "  X  ", "  X  "],
    'W': ["X   X", "X   X", "X   X", "X   X", "X X X", "X X X", "XX XX", "X   X"],
    'X': ["X  X", "X  X", " XX ", " XX ", " XX ", " XX ", "X  X", "X  X"],
    'Y': ["X   X", "X   X", " X X ", "  X  ", "  X  ", "  X  ", "  X  ", "  X  "],
    'Z': ["XXXX", "   X", "  X ", "  X ", " X  ", " X  ", "X   ", "XXXX"],
    ' ': ["  "] * 8,
}
T3 = {
    'A': [" X ", "X X", "X X", "XXX", "X X", "X X", "X X", "X X"],
    'C': ["XXX", "X  ", "X  ", "X  ", "X  ", "X  ", "X  ", "XXX"],
    'E': ["XXX", "X  ", "X  ", "XX ", "X  ", "X  ", "X  ", "XXX"],
    'G': ["XXX", "X  ", "X  ", "X  ", "X XX"[:3], "X X", "X X", "XXX"],
    'H': ["X X", "X X", "X X", "XXX", "X X", "X X", "X X", "X X"],
    'I': ["X"] * 8,
    'K': ["X X", "X X", "X X", "XX ", "XX ", "X X", "X X", "X X"],
    'N': ["X  X", "XX X", "XX X", "X XX", "X XX", "X  X", "X  X", "X  X"],   # 4 wide: a 3-wide N reads as M
    'O': ["XXX", "X X", "X X", "X X", "X X", "X X", "X X", "XXX"],
    'M': T4['M'],
    'R': ["XX ", "X X", "X X", "XX ", "X X", "X X", "X X", "X X"],
    'S': ["XXX", "X  ", "X  ", "XXX", "  X", "  X", "  X", "XXX"],
    'T': ["XXX", " X ", " X ", " X ", " X ", " X ", " X ", " X "],
    'U': ["X X", "X X", "X X", "X X", "X X", "X X", "X X", "XXX"],
    ' ': [" "] * 8,
}


def _width(text, font, gap):
    return sum(len(font[c][0]) for c in text) + gap * (len(text) - 1)


def thin_text(f, text, y0=2, swap=0, x0=None, gap=1):
    # The net smears each lit pixel into its neighbour, so 3-wide letters (1-px holes) fill in and become unreadable.
    # Always use the 4-wide letters; a word that doesn't fit with 1-px gaps drops the gaps (letters alternate colour,
    # so they still read apart). 3-wide letters only as a last resort.
    font = T4
    if _width(text, T4, gap) > W - 1:
        gap = 0
    if _width(text, T4, gap) > W and all(c in T3 for c in text):
        font, gap = T3, 1
    width = _width(text, font, gap)
    x = (W - width) // 2 if x0 is None else x0
    k = 0
    for c in text:
        g = font[c]
        col = (RED, GREEN)[(k + swap) % 2]
        for yy, row in enumerate(g):
            for xx, ch in enumerate(row):
                if ch != ' ':
                    put(f, x + xx, y0 + yy, col)
        if c != ' ':
            k += 1
        x += len(g[0]) + gap
