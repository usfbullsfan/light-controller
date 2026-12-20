"""Plan B player: countdown with local solid colours, then switch uploaded DIY scenes via the cloud on cue.

Countdown on the net (LAN, instant, no rate limit), default 10 s so there is time to switch to Apple Music:
  red/white alternating (1 s each) = get ready; YELLOW, white, YELLOW = 3-2-1; solid GREEN = press play.
Length: data/countdown_s (seconds, min 3). t = 0 is the green.
Test it alone: python3 -m netshow.scene_player test Each cue's switch is sent LEAD seconds early to absorb cloud latency.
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
MAX_PER_MIN_SHOW = {'wizards': 9, 'cancan': 9, 'deck': 9}  # Govee allows 10/min; these shows need 9 in one stretch
RED, WHITE, YELLOW, GO = (255, 0, 0), (255, 255, 255), (255, 200, 0), (0, 255, 0)
COUNTDOWN_S = 10


def countdown_colors():
    import os
    from netshow.config import DATA
    try:
        n = int(float(open(os.path.join(DATA, "countdown_s")).read().strip()))
    except Exception:
        n = COUNTDOWN_S
    n = max(3, n)
    ready = [RED if k % 2 == 0 else WHITE for k in range(n - 3)]
    return ready + [YELLOW, WHITE, YELLOW]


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
        if not cand:
            print(f"warning: {j - i} protected cues within 60 s from {cues[i][0]} (over the per-minute budget)")
            break
        seglen = lambda k: (cues[k + 1][0] if k + 1 < len(cues) else 1e9) - cues[k][0]
        cues.pop(min(cand, key=seglen))
    return cues


GREEN_S = 1.0   # green shows this long (= press play now), then the net goes dark until the song's first scene


def fullshow_cfg():
    """Song order etc. for the full show: data/fullshow.json (saved from the phone page) or the shipped default."""
    import json, os
    from netshow.config import DATA
    for name in ("fullshow.json", "fullshow.default.json"):
        try:
            cfg = json.load(open(os.path.join(DATA, name)))
            cfg["order"] = [k for k in cfg.get("order", []) if k in shows.SHOWS]
            return cfg
        except Exception:
            pass
    return {"order": list(shows.SHOWS), "gap_s": 0.0, "intro_s": 25.25}


def save_order(order):
    import json, os
    from netshow.config import DATA
    cfg = fullshow_cfg()
    cfg["order"] = [k for k in order if k in shows.SHOWS]
    json.dump(cfg, open(os.path.join(DATA, "fullshow.json"), "w"), indent=1)
    return cfg


class ScenePlayer:
    def __init__(self):
        self.g = Govee(resolve_ip())
        self.running = None; self.t0 = None; self.nudge_s = 0.0; self.off = 0.0
        self.full = False; self.show_now = None; self.show_start = 0.0; self.t_intro = 0.0
        self.stop_ev = threading.Event(); self.lock = threading.Lock(); self.current = None; self.missing = []

    # Offset = seconds from pressing play (green) to the song's first note. Cue times are measured from the first
    # note, and the tracks start with some silence, so by default it is the track's measured lead-in
    # (data/analysis/beats.json). "Keep this timing" saves offset + nudge to data/audio_offsets.json.
    def offset(self, key):
        import json, os
        from netshow.config import DATA
        try:
            saved = json.load(open(os.path.join(DATA, "audio_offsets.json")))
            if key in saved:
                return float(saved[key])
        except Exception:
            pass
        try:
            return float(json.load(open(os.path.join(DATA, "analysis", "beats.json")))[shows.SHOWS[key]["song"]]["lead_in_s"])
        except Exception:
            return 0.0

    def status(self):
        if not self.running:
            return {"running": None, "missing": self.missing}
        if self.running == "intro":
            return {"running": "intro", "t": round(time.monotonic() - self.t_intro, 1), "nudge": 0.0,
                    "scene": "opening", "missing": self.missing}
        t = time.monotonic() - self.t0 - self.show_start - self.off - self.nudge_s   # music time in the current song
        name = self.show_now if self.full else self.running
        return {"running": (f"full show: {name}" if self.full else name), "t": round(t, 1), "nudge": self.nudge_s,
                "offset": self.off, "scene": self.current or "countdown", "missing": self.missing}

    def nudge(self, ds):
        self.nudge_s = round(self.nudge_s + ds, 2)

    def save_nudge(self):
        import json, os
        from netshow.config import DATA
        if not self.running or self.full or self.running == "intro":
            return                                   # full show: nudge is live only (it applies to every song)
        p = os.path.join(DATA, "audio_offsets.json")
        try:
            saved = json.load(open(p))
        except Exception:
            saved = {}
        saved[self.running] = round(self.off + self.nudge_s, 2)
        json.dump(saved, open(p, "w"), indent=2)
        print("saved offset", self.running, saved[self.running], flush=True)

    def _vals(self, key):
        import json, os
        from netshow.config import DATA
        names = json.load(open(os.path.join(DATA, "upload_names.json")))[key]
        cues = thin(shows.resolved_cues(key), MAX_PER_MIN_SHOW.get(key, MAX_PER_MIN), keep=protected(key))
        return [(t, names[c], cloud.value_by_name(names[c])) for t, c in cues]  # uploaded title, e.g. N6

    def start(self, key):
        """One song: countdown, press play at 0:00 on green."""
        self.stop()
        vals = self._vals(key)
        self.missing = sorted({c for _, c, v in vals if v is None})
        self.full = False; self.show_now = key; self.show_start = 0.0
        self.running = key; self.nudge_s = 0.0; self.current = None; self.off = self.offset(key)
        sched = [(t + self.off, key, 0.0, self.off, c, v) for t, c, v in vals]
        self._go(sched)

    def start_full(self, order=None):
        """Every song in order (the Apple Music playlist): one countdown, press play on the playlist's first song at
        0:00 on green; each next song is assumed to start when the previous track ends (+ gap_s)."""
        self.stop()
        cfg = fullshow_cfg()
        order = order or cfg["order"]
        import json, os
        from netshow.config import DATA
        beats = json.load(open(os.path.join(DATA, "analysis", "beats.json")))
        sched, ts = [], 0.0
        for key in order:
            off = self.offset(key)
            sched += [(ts + off + t, key, ts, off, c, v) for t, c, v in self._vals(key)]
            ts += beats[shows.SHOWS[key]["song"]]["duration_s"] + float(cfg.get("gap_s", 0.0))
        # across song boundaries too: stay within Govee's per-minute limit (never drop a song's first cue)
        firsts = {round(min(x[0] for x in sched if x[1] == k), 1) for k in order}
        kept = thin([(x[0], i) for i, x in enumerate(sched)], 9, keep=firsts)
        dropped = set(range(len(sched))) - {i for _, i in kept}
        for i in sorted(dropped):
            print(f"full show: dropped {sched[i][4]} at {sched[i][0] - sched[i][2] - sched[i][3]:.1f}s in {sched[i][1]} "
                  "(too many switches in one minute across songs)", flush=True)
        sched = [sched[i] for _, i in kept]
        self.missing = sorted({x[4] for x in sched if x[5] is None})
        self.full = True; self.show_now = order[0]; self.show_start = 0.0; self.off = self.offset(order[0])
        self.running = "full"; self.nudge_s = 0.0; self.current = None
        self._go(sched)

    def start_intro(self):
        """Opening. Called by the phone page BEFORE it starts the announcer audio: switch the net to the opening
        pageant (DIY scene I1) and return only once Govee has confirmed it, so the page can start the audio right as
        the scene appears. The full show's countdown follows when the intro ends."""
        self.stop()
        cfg = fullshow_cfg()
        self.full = False; self.running = "intro"; self.current = None
        self.stop_ev.clear()
        v = cloud.value_by_name("I1")
        self.missing = [] if v is not None else ["I1"]
        def prep():                                   # LAN prep for the countdown, in the background
            self.g.wake(); self.g.keepalive(); self._lan(self.g.on, True); self._lan(self.g.brightness, 100)
        threading.Thread(target=prep, daemon=True).start()
        if v is not None:
            t = time.monotonic()
            try:
                r = cloud.set_diy(v)
                print(f"I1: {1000 * (time.monotonic() - t):.0f} ms {r.get('code')}", flush=True)
            except Exception as e:
                print("switch failed I1", e, flush=True)
        self.t_intro = time.monotonic()               # the page starts the audio now
        def go():
            end = self.t_intro + float(cfg.get("intro_s", 25.25))
            while time.monotonic() < end:
                if self.stop_ev.is_set():
                    return
                time.sleep(0.05)
            self.start_full()
        threading.Thread(target=go, daemon=True).start()

    def _go(self, sched):
        self.count = countdown_colors()
        self.t0 = time.monotonic() + len(self.count)
        self.stop_ev.clear()
        threading.Thread(target=self._run, args=(sched,), daemon=True).start()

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

    def _lan(self, fn, *a):
        """UDP can drop (esp. cross-VLAN): send every countdown command twice."""
        fn(*a); time.sleep(0.05); fn(*a)

    def _run(self, vals):
        g = self.g
        threading.Thread(target=cloud.warm, daemon=True).start()  # open the HTTPS connection during the countdown
        g.wake(); g.keepalive()
        self._lan(g.on, True); self._lan(g.brightness, 100)
        LEAD_S = lead(); n = len(self.count)
        print(f"countdown {n} s on {g.ip}", flush=True)
        for k, col in enumerate(self.count):
            if not self._at(-n + k):
                break
            self._lan(g.color, *col)
        if self._at(0):
            self._lan(g.color, *GO)
        if self._at(GREEN_S):
            self._lan(g.color, 0, 0, 0)      # dark: playing; scenes start with the music (LAN, instant)
        for at, key, start, off, code, v in vals:
            if not self._at(at + self.nudge_s - LEAD_S):
                break
            self.current = code; self.show_now = key; self.show_start = start; self.off = off
            if v is not None:
                self._send(code, v)
        if vals:
            self._at(vals[-1][0] + 20)
        g.stop_keepalive(); self.running = None

    def stop(self):
        self.stop_ev.set(); time.sleep(0.1)


if __name__ == "__main__":
    # python3 -m netshow.scene_player test  -> puts a DIY scene on first (like a previous show would), then
    # runs only the countdown, so you can watch the net and confirm LAN colours override a DIY scene.
    import sys
    if sys.argv[1:2] == ["test"]:
        p = ScenePlayer()
        v = cloud.value_by_name("N1")
        if v is not None:
            print("cloud: switching to N1 first"); cloud.set_diy(v); time.sleep(4)
        p.count = countdown_colors(); p.t0 = time.monotonic() + len(p.count); p.running = "test"; p.off = 0.0
        p._run([])
        print("done: you should have seen red/white, yellow-white-yellow, then green")
    else:
        print("usage: python3 -m netshow.scene_player test")
