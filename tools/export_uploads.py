"""Write the GIFs one show needs, named by their Govee upload title ("S1 - Blizzard.gif"), into OUT_DIR.
Also refreshes gifs/<code>_<name>.gif. Scenes reused from another show (e.g. N2 in the Santa show) are skipped:
they are already uploaded.   python3 tools/export_uploads.py wizards OUT_DIR"""
import json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, 'show')]
from shows import ALL, BEAT
from lib import to_img

def delays(beat, bpf, n):
    tot = round(beat * bpf * n * 100); b = [tot // n] * n
    for i in range(tot - sum(b)): b[i] += 1
    return [x * 10 for x in b]

def save(code, path):
    name, frs, bpf = ALL[code]
    beat = BEAT['nutrocker'] if code.startswith('N') else (0.395 + 0.441) / 2  # shared X scenes: average Christmas beat
    ims = [to_img(f) for f in frs]
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=delays(beat, bpf, len(ims)), loop=0, disposal=1)

key, out = sys.argv[1], sys.argv[2]
prefix = {'nutrocker': 'N', 'wizards': 'S', 'madrussian': 'C'}[key]
names = json.load(open(os.path.join(HERE, 'data', 'upload_names.json')))[key]
os.makedirs(out, exist_ok=True)
for code, title in sorted(names.items(), key=lambda kv: int(kv[1][1:])):
    fn = code + '_' + ''.join(ch if ch.isalnum() else '_' for ch in ALL[code][0]).strip('_') + '.gif'
    save(code, os.path.join(HERE, 'gifs', fn))
    if title.startswith(prefix):
        save(code, os.path.join(out, f"{title} - {ALL[code][0].replace(chr(39), '')}.gif"))
        print(title, '-', ALL[code][0])
    else:
        print(f'({title} - {ALL[code][0]}: already uploaded with another show)')
