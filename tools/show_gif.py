"""One GIF for a whole show (several songs back to back).
Start: show title (e.g. SHOW1), red/blue/yellow/green countdown, blank = press play on the first song.
Between songs: dark, then 3, 2, 1, PLAY = press play on the next song (PLAY shows for the first 0.6 s of the song).
Each song restarts the sync, so timing errors never add up across songs.
    python3 tools/show_gif.py SHOW1 OUT.gif deck wizards cancan madrussian nutrocker"""
import os, sys, json
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, 'show'), os.path.join(HERE, 'tools')]
import shows
from shows import ALL, frame_secs, resolved_cues
from lib import to_img, blank, fill, put
from thin import thin_text
from govee_timing import compensate

args = sys.argv[1:]
scale = 10
if args[0].startswith('--scale='):
    scale = int(args.pop(0).split('=')[1])
title, out, keys = args[0], args[1], args[2:]
beats = json.load(open(os.path.join(HERE, 'data', 'analysis', 'beats.json')))
_dp = os.path.join(HERE, 'data', 'song_drift.json')
drifts = json.load(open(_dp)) if os.path.exists(_dp) else {}

BIG = {'3': ["XXXXXX", "XXXXXX", "    XX", "    XX", " XXXXX", " XXXXX", "    XX", "    XX", "XXXXXX", "XXXXXX"],
       '2': ["XXXXXX", "XXXXXX", "    XX", "    XX", "XXXXXX", "XXXXXX", "XX    ", "XX    ", "XXXXXX", "XXXXXX"],
       '1': ["  XX  ", " XXX  ", "XXXX  ", "  XX  ", "  XX  ", "  XX  ", "  XX  ", "  XX  ", "XXXXXX", "XXXXXX"]}


def big_digit(d, c):
    f = blank()
    for y, row in enumerate(BIG[d]):
        for x, ch in enumerate(row):
            if ch == 'X':
                put(f, 17 + x, 1 + y, c)
    return f


def song_frames(key):
    """[(frame, seconds)] from the press of play to the end of the song."""
    a = beats[shows.SHOWS[key]['song']]
    off = max(0.0, a['lead_in_s'] - a.get('silence_s', 0.0))
    song_len = a['duration_s'] - a.get('silence_s', 0.0)
    cues = resolved_cues(key)
    sc = 1 / (1 + drifts.get(key, 0.0))
    fr = [(blank(), off)] if off > 0 else []
    for i, (t, code) in enumerate(cues):
        end = cues[i + 1][0] if i + 1 < len(cues) else song_len - off
        frs, secs = ALL[code][1], frame_secs(code)
        el, k = 0.0, 0
        while el < end - t - 1e-6:
            d = min(secs[k % len(secs)], end - t - el)
            fr.append((frs[k % len(frs)], d * sc)); el += d; k += 1
    return fr


def overlay_front(fr, f0, s):
    """Show f0 for the first s seconds, then carry on from where the song is at that point."""
    out, left = [(f0, s)], s
    for f, d in fr:
        if left >= d:
            left -= d
            continue
        out.append((f, d - left)); left = 0
    return out


t = blank(); thin_text(t, title, 2)
frames = [(t, 2.0)]
for c in [(255, 0, 0), (0, 0, 255), (255, 200, 0), (0, 255, 0)]:
    frames.append((fill(c), 1.0))
for n, key in enumerate(keys):
    fr = song_frames(key)
    if n == 0:
        frames.append((blank(), 0.01))                       # blank = press play (as in the single-song GIFs)
        frames += fr
    else:
        frames.append((blank(), 1.0))
        for d, c in (('3', (255, 0, 0)), ('2', (0, 255, 0)), ('1', (255, 200, 0))):
            frames.append((big_digit(d, c), 1.0))
        p = blank(); thin_text(p, "PLAY", 2)
        frames += overlay_front(fr, p, 0.6)                  # PLAY = press play
frames.append((blank(), 30.0))

merged = []
for f, d in frames:
    if merged and merged[-1][0] == f:
        merged[-1][1] += d
    else:
        merged.append([f, d])
comp = compensate(merged)
ims, delays = [to_img(f, scale) for f, _ in comp], [d for _, d in comp]
ims[0].save(out, save_all=True, append_images=ims[1:], duration=delays, loop=0, disposal=1, optimize=False)
print(f'{title}: {len(keys)} songs, {len(ims)} frames, GIF {sum(delays)/1000/60:.1f} min, '
      f'{os.path.getsize(out)/1e6:.2f} MB -> {out}')
