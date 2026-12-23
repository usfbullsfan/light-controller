"""Timing check for Govee GIF playback. Solid RED for 2 s (start a stopwatch when it turns red), then a white bar
grows across the net for 120 s while a gold dot jumps every frame, then solid GREEN (stop the stopwatch).
Expected red -> green: 122.0 s. Made with two frame lengths to tell a per-frame delay from a slower clock:
  python3 tools/calibration_gif.py 0.2 OUT.gif   (600 frames, like the busy song parts)
  python3 tools/calibration_gif.py 1.0 OUT.gif   (120 frames)"""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, 'show')]
from lib import to_img, blank, fill, put, W, H

MIX = [0.15, 0.2, 0.4, 0.13, 0.3, 1.0, 0.2, 0.15, 0.6, 0.25]   # 'mix': song-like frame lengths
mix = sys.argv[1] == 'mix'
step, out = (sum(MIX) / len(MIX) if mix else float(sys.argv[1])), sys.argv[2]
corrected = '--corrected' in sys.argv   # apply tools/govee_timing.py; should then read 122.0 s on the net
n = len(MIX) * round(120 / sum(MIX)) if mix else round(120 / step)
ims, durs = [to_img(fill((255, 0, 0)))], [2000]
for i in range(n):
    f = blank()
    cols = int((i + 1) * W / n)
    for x in range(cols):
        for y in (5, 6):
            put(f, x, y, (255, 255, 255))
    put(f, i % W, 2, (255, 170, 0)); put(f, i % W, 9, (255, 170, 0))   # changes every frame
    ims.append(to_img(f)); durs.append(round((MIX[i % len(MIX)] if mix else step) * 1000))
ims.append(to_img(fill((0, 255, 0)))); durs.append(5000)
if corrected:
    from govee_timing import compensate
    durs = [d for _, d in compensate([(None, x / 1000) for x in durs[:-1]], drop=False)] + [5000]
ims[0].save(out, save_all=True, append_images=ims[1:], duration=durs, loop=0, disposal=1)
print(out, len(ims), 'frames, red->green expected', round(2 + (sum(MIX) * n / len(MIX) if mix else n * step), 2), 's')
