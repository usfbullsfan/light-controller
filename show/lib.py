import math, random, colorsys, os
from PIL import Image, ImageDraw

W, H, N = 40, 12, 10
K = (0, 0, 0)
PAL = {
    'R': (255, 0, 0), 'r': (110, 0, 0), 'Y': (255, 170, 0), 'y': (120, 75, 0),
    'W': (255, 255, 255), 'w': (110, 110, 110), 'S': (255, 130, 80),
    'G': (0, 200, 0), 'g': (0, 80, 0), 'B': (0, 70, 255), 'b': (0, 0, 90),
    'P': (150, 0, 255), 'p': (45, 0, 80), 'C': (0, 220, 255), 'c': (0, 70, 110),
    'N': (140, 60, 10), 'O': (255, 70, 0), 'M': (255, 0, 160), 'K': K,
}
RED, GOLD, WHITE, GREEN = PAL['R'], PAL['Y'], PAL['W'], PAL['G']
BLUE, PURPLE, CYAN, ICE = PAL['B'], PAL['P'], PAL['C'], (120, 180, 255)


def blank(c=K):
    return [[c] * W for _ in range(H)]


def fill(c):
    return blank(c)


def put(f, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        f[y][x] = c


def get(f, x, y):
    if 0 <= x < W and 0 <= y < H:
        return f[y][x]
    return K


def dim(c, a):
    return tuple(max(0, min(255, int(v * a))) for v in c)


def blend(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def hsv(h, s=1, v=1):
    return tuple(int(c * 255) for c in colorsys.hsv_to_rgb(h % 1, s, v))


def sprite(f, rows, x, y, flip=False, remap=None):
    """Draw sprite rows; ' ' or '.' transparent. remap: dict letter->color."""
    for dy, row in enumerate(rows):
        if flip:
            row = row[::-1]
        for dx, ch in enumerate(row):
            if ch in ' .':
                continue
            c = (remap or {}).get(ch, PAL.get(ch))
            put(f, x + dx, y + dy, c)


def copyf(f):
    return [row[:] for row in f]


def to_img(f, scale=10):
    im = Image.new('RGB', (W, H))
    im.putdata([c for row in f for c in row])
    return im.resize((W * scale, H * scale), Image.NEAREST)


def led_img(f, s=6):
    """LED-dot rendering for previews."""
    im = Image.new('RGB', (W * s, H * s), (8, 8, 10))
    d = ImageDraw.Draw(im)
    for y in range(H):
        for x in range(W):
            c = f[y][x]
            if c == K:
                c = (22, 22, 26)
            d.ellipse([x * s + 1, y * s + 1, x * s + s - 2, y * s + s - 2], fill=c)
    return im


def sheet(scenes, path, s=5):
    fw, fh = W * s, H * s
    rows = len(scenes) * 2
    im = Image.new('RGB', (5 * (fw + 4) + 4, rows * (fh + 4) + 4), (60, 60, 60))
    for i, (name, (frs, ms)) in enumerate(scenes):
        for j, f in enumerate(frs):
            r = i * 2 + j // 5
            im.paste(to_img(f, s), (4 + (j % 5) * (fw + 4), 4 + r * (fh + 4)))
    im.save(path)


def check(frs, name):
    assert 1 <= len(frs) <= N, (name, len(frs))
    for f in frs:
        assert len(f) == H and all(len(r) == W for r in f), name


def save_show(show, scenes, outdir='out2'):
    import zipfile
    d = f'{outdir}/{show}'
    os.makedirs(f'{d}/gifs', exist_ok=True)
    os.makedirs(f'{d}/previews', exist_ok=True)
    z = zipfile.ZipFile(f'{outdir}/{show}.zip', 'w')
    for name, (frs, ms) in scenes:
        check(frs, name)
        ims = [to_img(f) for f in frs]
        g = f'{d}/gifs/{name}.gif'
        ims[0].save(g, save_all=True, append_images=ims[1:], duration=ms, loop=0, disposal=1)
        z.write(g, f'{show}/gifs/{name}.gif')
        lp = [led_img(f) for f in frs]
        lp[0].save(f'{d}/previews/{name}.gif', save_all=True, append_images=lp[1:], duration=ms, loop=0)
        for i, im in enumerate(ims):
            p = f'{d}/frames/{name}/frame_{i + 1:02d}.png'
            os.makedirs(os.path.dirname(p), exist_ok=True)
            im.save(p)
            z.write(p, f'{show}/frames/{name}/frame_{i + 1:02d}.png')
    z.close()
    sheet(scenes, f'{outdir}/{show}_sheet.png')
