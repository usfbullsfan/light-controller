"""Write the GIFs one show needs, named by their Govee upload title ("S1 - Blizzard.gif"), into OUT_DIR.
Also refreshes gifs/<code>_<name>.gif. Scenes reused from another show (e.g. N2 in the Santa show) are skipped:
they are already uploaded.   python3 tools/export_uploads.py wizards OUT_DIR"""
import json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, 'show')]
from shows import ALL, frame_secs
from lib import to_img

def delays(secs):
    """GIF delays in 10 ms steps, corrected for the net's per-frame delay and slow clock (tools/govee_timing.py)."""
    from govee_timing import compensate
    return [d for _, d in compensate([(None, s) for s in secs], drop=False)]

def save(code, path):
    ims = [to_img(f) for f in ALL[code][1]]
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=delays(frame_secs(code)), loop=0, disposal=1)

key, out = sys.argv[1], sys.argv[2]
prefix = {'nutrocker': 'N', 'wizards': 'S', 'madrussian': 'C', 'deck': 'D', 'cancan': 'K', 'intro': 'I'}[key]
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
