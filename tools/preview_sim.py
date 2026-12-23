"""Synced preview video of a show: each frame drawn the way the net renders it (tools/netsim.py), scene code/name,
time, next-scene countdown, with the song from its first note.  usage: preview_sim.py <show> <audio.wav> <out.mp4>"""
import sys, os, json, subprocess, bisect
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'show')]
from PIL import Image, ImageDraw, ImageFont
from shows import ALL, SHOWS, resolved_cues, frame_secs
from netsim import sim
key, audio, out = sys.argv[1:4]
b = json.load(open(os.path.join(HERE, '..', 'data', 'analysis', 'beats.json')))[SHOWS[key]['song']]
lead = b['lead_in_s']; dur = b['duration_s'] - lead
cues = resolved_cues(key); starts = [t for t, _ in cues]
FPS, SC = 20, 16
fnt = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
F1, F2 = fnt(28), fnt(20)
probe = sim(ALL[cues[0][1]][1][0], scale=SC); Wd, Hd = probe.width + 40, probe.height + 130
cache = {}
def img(code, i):
    if (code, i) not in cache:
        cache[(code, i)] = sim(ALL[code][1][i], scale=SC)
    return cache[(code, i)]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{Wd}x{Hd}', '-r', str(FPS), '-i', '-',
                      '-ss', str(lead), '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23',
                      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-shortest', out], stdin=subprocess.PIPE)
for fi in range(int(dur * FPS)):
    t = fi / FPS
    ci = bisect.bisect_right(starts, t) - 1
    code = cues[ci][1]; secs = frame_secs(code); el = t - starts[ci]
    cum, idx = 0.0, 0
    while True:                                           # step through the scene's frames (loops)
        d = secs[idx % len(secs)]
        if el < cum + d: break
        cum += d; idx += 1
    idx %= len(ALL[code][1])
    im = Image.new('RGB', (Wd, Hd), (14, 16, 20)); d = ImageDraw.Draw(im)
    im.paste(img(code, idx), (20, 20))
    y0 = probe.height + 34
    d.text((20, y0), f'{code}  {ALL[code][0]}', font=F1, fill=(255, 255, 255))
    m, s = divmod(t, 60); d.text((Wd - 130, y0 + 4), f'{int(m)}:{s:04.1f}', font=F2, fill=(170, 180, 190))
    if ci + 1 < len(cues):
        nt, nc = cues[ci + 1]; left = nt - t
        d.text((20, y0 + 44), f'Next: {nc}  {ALL[nc][0]}', font=F2, fill=(200, 205, 210))
        d.text((Wd - 130, y0 + 44), f'in {left:4.1f}s', font=F2, fill=(200, 205, 210))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print('done', out)
