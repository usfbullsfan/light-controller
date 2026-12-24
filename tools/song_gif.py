"""One GIF for a whole song: built-in countdown (red, blue, yellow, green, then BLANK = press play), then every
scene in order at its cue time, looping its own frames until the next cue. Needs no cloud switching at all: start
the GIF (Govee app or one cloud call), press play on the blank.   python3 tools/song_gif.py cancan OUT.gif"""
import os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, 'show')]
from shows import ALL, frame_secs, resolved_cues
from lib import to_img, blank, fill
import json

key, out = sys.argv[1], sys.argv[2]
beats = json.load(open(os.path.join(HERE, 'data', 'analysis', 'beats.json')))
import shows
a = beats[shows.SHOWS[key]['song']]
off = max(0.0, a['lead_in_s'] - a.get('silence_s', 0.0))
song_len = a['duration_s'] - a.get('silence_s', 0.0)
cues = resolved_cues(key)

TITLES = {'deck': 'DECK', 'wizards': 'WIZARDS', 'cancan': 'CAN CAN', 'madrussian': 'RUSSIAN', 'nutrocker': 'NUTROCKER', 'fancy': 'FANCY', 'rockin': 'ROCKIN', 'mchh': 'MERRY', 'grinch': 'MEAN ONE', 'sleigh': 'SLEIGH', 'holly': 'HOLLY'}
from thin import thin_text
title = blank(); thin_text(title, TITLES.get(key, key.upper()), 2)
frames = [(title, 2.0)]   # (frame, seconds): song name first, so it's clear which GIF started
for c in [(255, 0, 0), (0, 0, 255), (255, 200, 0), (0, 255, 0)]:
    frames.append((fill(c), 1.0))
frames.append((blank(), off))                       # blank = press play; dark through any pre-roll
_dp = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'song_drift.json')
drift = json.load(open(_dp)).get(key, 0.0) if os.path.exists(_dp) else 0.0
sc = 1 / (1 + drift)                                  # measured per-song drift on the real net (data/song_drift.json)
for i, (t, code) in enumerate(cues):
    end = cues[i + 1][0] if i + 1 < len(cues) else song_len - off
    frs, secs = ALL[code][1], frame_secs(code)
    el, k = 0.0, 0
    while el < end - t - 1e-6:
        d = min(secs[k % len(secs)], end - t - el)
        frames.append((frs[k % len(frs)], d * sc)); el += d; k += 1
frames.append((blank(), 30.0))                       # dark after the song
# merge identical neighbours, round to GIF's 10 ms steps keeping the running total exact
merged = []
for f, d in frames:
    if merged and merged[-1][0] == f:
        merged[-1][1] += d
    else:
        merged.append([f, d])
from govee_timing import compensate                    # the net adds ~16 ms per frame and runs ~0.5 % slow
comp = compensate(merged)
ims, delays = [to_img(f) for f, _ in comp], [d for _, d in comp]
ims[0].save(out, save_all=True, append_images=ims[1:], duration=delays, loop=0, disposal=1, optimize=False)
print(f'{key}: {len(ims)} frames, GIF {sum(delays)/1000:.1f} s (net-corrected), {os.path.getsize(out)/1e6:.2f} MB -> {out}')
