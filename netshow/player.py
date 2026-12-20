"""Show engine: countdown on the net, then every scene/cue on a single clock.

Timeline (seconds, t=0 is when the ▶ icon appears and you press play on the phone):
  -5..0   digits 5 4 3 2 1 on the net
   0..    ▶ icon for 0.6 s, then the show (cue times are 'music time' from the first note)
  audio_offset (per show, data/audio_offsets.json) shifts the show to absorb the delay between
  tapping play and the first note in Apple Music; nudge() adjusts live.
"""
import json, os, sys, threading, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "show"))
import shows  # noqa: E402
from lib import W, H, K  # noqa: E402

COUNT_FROM = 5
PLAY_ICON_SECS = 0.6

DIGITS = {
    '5': ["XXXXXX", "XX    ", "XX    ", "XXXXX ", "    XX", "    XX", "XX  XX", " XXXX "],
    '4': ["XX  XX", "XX  XX", "XX  XX", "XXXXXX", "    XX", "    XX", "    XX", "    XX"],
    '3': [" XXXX ", "XX  XX", "    XX", "  XXX ", "    XX", "    XX", "XX  XX", " XXXX "],
    '2': [" XXXX ", "XX  XX", "    XX", "   XX ", "  XX  ", " XX   ", "XX    ", "XXXXXX"],
    '1': ["  XX  ", " XXX  ", "  XX  ", "  XX  ", "  XX  ", "  XX  ", "  XX  ", " XXXX "],
}
DIGIT_COLORS = {'5': (255, 0, 0), '4': (0, 200, 0), '3': (255, 170, 0), '2': (0, 200, 255), '1': (255, 255, 255)}


def _blank():
    return [[K] * W for _ in range(H)]


def digit_frame(d):
    f = _blank()
    for y, row in enumerate(DIGITS[d]):
        for x, ch in enumerate(row):
            if ch == 'X':
                f[2 + y][17 + x] = DIGIT_COLORS[d]
    return f


def play_frame():
    f = _blank()
    for y in range(H):  # green ▶ triangle, 10 rows tall
        half = 5 - abs(y - 5.5) + 0.5
        for x in range(int(16), int(16 + max(0, half) * 1.6)):
            if 1 <= y <= 10:
                f[y][x] = (0, 220, 0)
    return f


class Player:
    def __init__(self, sender, layout):
        self.sender, self.layout = sender, layout
        self.offsets = self._load(os.path.join(HERE, "data", "audio_offsets.json"), None) or \
            self._load(os.path.join(HERE, "data", "audio_offsets.default.json"), {})
        self.lock = threading.Lock()
        self.running = None; self.t0 = None; self.nudge_s = 0.0; self.stop_ev = threading.Event()

    @staticmethod
    def _load(p, default):
        try:
            return json.load(open(p))
        except Exception:
            return default

    def status(self):
        with self.lock:
            if not self.running:
                return {"running": None}
            t = time.monotonic() - self.t0
            return {"running": self.running, "t": round(t, 1), "nudge": self.nudge_s,
                    "offset": self.offsets.get(self.running, 0.0), "scene": self._scene_at(t)[0] if t >= 0 else "countdown"}

    def nudge(self, ds):
        with self.lock:
            self.nudge_s = round(self.nudge_s + ds, 2)

    def save_nudge(self):
        """Persist the current nudge into the show's audio offset for next time."""
        with self.lock:
            if self.running:
                self.offsets[self.running] = round(self.offsets.get(self.running, 0.0) + self.nudge_s, 2)
                json.dump(self.offsets, open(os.path.join(HERE, "data", "audio_offsets.json"), "w"), indent=2)
                self.nudge_s = 0.0  # now carried by the saved offset

    def _scene_at(self, t):
        key = self.running
        music_t = t - self.offsets.get(key, 0.0) - self.nudge_s
        cues = shows.resolved_cues(key)
        idx = max(i for i, (s, _) in enumerate(cues) if s <= max(0.0, music_t))
        start, code = cues[idx]
        name, frs, bpf = shows.ALL[code]
        fl = shows.BEAT[key] * bpf if not isinstance(bpf, list) else sum(bpf) / len(bpf)  # live stream only (unused)
        return code, frs[int(max(0.0, music_t - start) / fl) % len(frs)]

    def frame_at(self, t):
        if t < 0:
            d = str(min(COUNT_FROM, int(-t) + 1))
            return digit_frame(d)
        if t < PLAY_ICON_SECS:
            return play_frame()
        return self._scene_at(t)[1]

    def start(self, key, fps=20):
        self.stop()
        with self.lock:
            self.running = key; self.nudge_s = 0.0
            self.t0 = time.monotonic() + COUNT_FROM  # t=0 at the ▶ icon
        self.stop_ev.clear()
        cues = shows.resolved_cues(key)
        end_t = cues[-1][0] + 20
        threading.Thread(target=self._loop, args=(fps, end_t), daemon=True).start()

    def _loop(self, fps, end_t):
        self.sender.begin()
        period = 1.0 / fps
        nxt = time.monotonic()
        while not self.stop_ev.is_set():
            t = time.monotonic() - self.t0
            if t > end_t:
                break
            with self.lock:
                f = self.frame_at(t)
            self.sender.send(f)
            nxt += period
            time.sleep(max(0, nxt - time.monotonic()))
        self.sender.end()
        with self.lock:
            self.running = None

    def stop(self):
        self.stop_ev.set()
        time.sleep(0.15)
