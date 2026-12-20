"""Plan B player: countdown with local solid colours, then switch uploaded DIY scenes via the cloud on cue.

Countdown (LAN, instant, no rate limit): 5 red, 4 white, 3 red, 2 white, 1 red, then solid GREEN = press play.
t = 0 is the green. Each cue's switch is sent LEAD seconds early to absorb cloud latency.
Cues are thinned so no 60 s window has more than MAX_PER_MIN switches (Govee allows 10/min/device).
"""
import threading, time
from netshow.config import resolve_ip
from netshow.govee_lan import Govee
from netshow import cloud
import shows

LEAD = 0.35  # default; override with data/cloud_lead (seconds), set from measured latency


def lead():
    import os
    from netshow.config import DATA
    try:
        return float(open(os.path.join(DATA, "cloud_lead")).read().strip())
    except Exception:
        return LEAD
MAX_PER_MIN = 8
COUNT = [(255, 0, 0), (255, 255, 255), (255, 0, 0), (255, 255, 255), (255, 0, 0)]  # 5..1
GO = (0, 255, 0)


def protected(key):
    import json, os
    from netshow.config import DATA
    try:
        return set(json.load(open(os.path.join(DATA, "protected_cues.json"))).get(key, []))
    except Exception:
        return set()


def thin(cues, max_per_min=MAX_PER_MIN, keep=()):
    """Drop the cue that starts the shortest segment until every 60 s window is within budget.
    The first and last cues, and any time listed in keep (data/protected_cues.json), are kept."""
    cues = list(cues); keep = {round(k, 1) for k in keep}
    def worst_window():
        for i in range(len(cues)):
            j = i
            while j < len(cues) and cues[j][0] - cues[i][0] < 60:
                j += 1
            if j - i > max_per_min:
                return i, j
        return None
    while (w := worst_window()):
        i, j = w
        cand = [k for k in range(max(1, i), min(j, len(cues) - 1)) if round(cues[k][0], 1) not in keep]
        seglen = lambda k: (cues[k + 1][0] if k + 1 < len(cues) else 1e9) - cues[k][0]
        cues.pop(min(cand, key=seglen))
    return cues


class ScenePlayer:
    def __init__(self):
        self.g = Govee(resolve_ip())
        self.running = None; self.t0 = None; self.nudge_s = 0.0; self.offsets = {}
        self.stop_ev = threading.Event(); self.lock = threading.Lock(); self.current = None; self.missing = []

    def status(self):
        if not self.running:
            return {"running": None, "missing": self.missing}
        t = time.monotonic() - self.t0
        return {"running": self.running, "t": round(t, 1), "nudge": self.nudge_s, "offset": 0.0,
                "scene": self.current or "countdown", "missing": self.missing}

    def nudge(self, ds):
        self.nudge_s = round(self.nudge_s + ds, 2)

    def save_nudge(self):
        pass  # offsets are handled by the stream player; for scenes, nudge applies live only

    def start(self, key):
        self.stop()
        import json, os
        from netshow.config import DATA
        names = json.load(open(os.path.join(DATA, "upload_names.json")))[key]
        cues = thin(shows.resolved_cues(key), keep=protected(key))
        vals = [(t, names[c], cloud.value_by_name(names[c])) for t, c in cues]  # shown/uploaded name, e.g. N06
        self.missing = sorted({c for _, c, v in vals if v is None})
        self.running = key; self.nudge_s = 0.0; self.current = None
        self.t0 = time.monotonic() + len(COUNT)
        self.stop_ev.clear()
        threading.Thread(target=self._run, args=(vals,), daemon=True).start()

    def _at(self, t):
        while not self.stop_ev.is_set():
            d = self.t0 + t - time.monotonic()
            if d <= 0:
                return True
            time.sleep(min(d, 0.05))
        return False

    def _send(self, code, v):
        """Fire a switch in the background so a slow cloud reply never delays the next cue."""
        def go():
            t = time.monotonic()
            try:
                r = cloud.set_diy(v)
                print(f"{code}: {1000 * (time.monotonic() - t):.0f} ms {r.get('code')}", flush=True)
            except Exception as e:
                print("switch failed", code, e, flush=True)
        threading.Thread(target=go, daemon=True).start()

    def _run(self, vals):
        g = self.g; g.wake(); g.keepalive(); g.on(True); g.brightness(100)
        threading.Thread(target=cloud.warm, daemon=True).start()  # open the HTTPS connection during the countdown
        LEAD_S = lead()
        for k, col in enumerate(COUNT):
            if not self._at(-len(COUNT) + k):
                break
            g.color(*col)
        if self._at(0):
            g.color(*GO)
        for t, code, v in vals:
            if not self._at(t + self.nudge_s - LEAD_S):
                break
            self.current = code
            if v is not None:
                self._send(code, v)
        self._at(vals[-1][0] + 20)
        g.stop_keepalive(); self.running = None

    def stop(self):
        self.stop_ev.set(); time.sleep(0.1)
