"""Plan B player: countdown with local solid colours, then switch uploaded DIY scenes via the cloud on cue.

Countdown on the net (LAN, instant, no rate limit): red, blue, yellow, green (1 s each), then BLANK = press play.
t = 0 is the blank. Length: data/countdown_s (seconds, min 4).
Test it alone: python3 -m netshow.scene_player test
Each cue's switch is sent LEAD seconds early to absorb cloud latency.
Cues are thinned so no 60 s window has more than MAX_PER_MIN switches (Govee allows 10/min/device).
"""
import threading, time
from netshow.config import resolve_ip
from netshow.govee_lan import Govee
from netshow import cloud
import shows

LEAD = 1.0   # s: switches are sent this early (cloud round trip ~1-2 s from the mini PC); data/cloud_lead overrides


def lead():
    import os
    from netshow.config import DATA
    try:
        return float(open(os.path.join(DATA, "cloud_lead")).read().strip())
    except Exception:
        return LEAD
MAX_PER_MIN = 8
MAX_PER_MIN_SHOW = {'wizards': 9, 'cancan': 9, 'deck': 9}  # Govee allows 10/min; these shows need 9 in one stretch
RED, BLUE, YELLOW, GO = (255, 0, 0), (0, 0, 255), (255, 200, 0), (0, 255, 0)
COUNTDOWN_S = 4
WHITE_S = 2.0      # between songs: white this long after a song ends, then blank = press play on the next


def countdown_colors():
    """Red, blue, yellow, green (1 s each), then BLANK = press play. Saturated colours only: white takes the net
    longer to change to. data/countdown_s (seconds) adds extra red/blue steps in front."""
    import os
    from netshow.config import DATA
    try:
        n = int(float(open(os.path.join(DATA, "countdown_s")).read().strip()))
    except Exception:
        n = COUNTDOWN_S
    n = max(4, n)
    return [RED if k % 2 == 0 else BLUE for k in range(n - 4)][::-1] + [RED, BLUE, YELLOW, GO]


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


def _after_blank(cues, blank_at):
    """A song's first scene is never sent before its blank (so the blank is always seen as 'press play')."""
    if cues:
        at, *rest = cues[0]
        cues[0] = (max(at, blank_at + lead()), *rest)
    return cues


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
        self.full = False; self.show_now = None; self.show_start = 0.0; self.t_intro = None
        self.stop_ev = threading.Event(); self.lock = threading.RLock(); self.current = None; self.missing = []

    # Offset = seconds from pressing play (on the blank) to the song's first note. Default: the audible pre-roll
    # before the first note (lead_in_s - silence_s in data/analysis/beats.json). "Keep this timing" saves
    # offset + nudge to data/timing.json (local; replaces the older audio_offsets.json, whose values meant
    # something else).
    def offset(self, key):
        import json, os
        from netshow.config import DATA
        try:
            saved = json.load(open(os.path.join(DATA, "timing.json")))
            if key in saved:
                return float(saved[key])
        except Exception:
            pass
        try:
            a = json.load(open(os.path.join(DATA, "analysis", "beats.json")))[shows.SHOWS[key]["song"]]
            # Michael's downloaded tracks start with sound right away (our analysis copies had digital silence in
            # front), so the offset is only the audible pre-roll before the first note (e.g. Deck's faint swell)
            return max(0.0, float(a["lead_in_s"]) - float(a.get("silence_s", 0.0)))
        except Exception:
            return 0.0

    def status(self):
        if not self.running:
            return {"running": None, "missing": self.missing}
        if self.running == "intro":
            t = round(time.monotonic() - self.t_intro, 1) if self.t_intro else None
            return {"running": "intro", "t": t, "nudge": 0.0,
                    "scene": "opening" if t is not None else "opening: waiting for Start announcer",
                    "missing": self.missing}
        if self.t0 is None:
            return {"running": self.running, "t": None, "nudge": self.nudge_s, "scene": "starting",
                    "missing": self.missing}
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
        p = os.path.join(DATA, "timing.json")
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
        """One song: countdown, then press play (song paused at 0:00) when the net goes blank."""
        with self.lock:
            self.stop()
            vals = self._vals(key)
            self.missing = sorted({c for _, c, v in vals if v is None})
            self.full = False; self.show_now = key; self.show_start = 0.0
            self.running = key; self.nudge_s = 0.0; self.current = None; self.off = self.offset(key)
            sched = _after_blank([(t + self.off, key, 0.0, self.off, c, v) for t, c, v in vals], 0.0)
            self._go(sched)

    def start_full(self, order=None):
        """Every song in order. One countdown, then for each song: press play on the BLANK; when the song ends the net
        goes WHITE for WHITE_S, then BLANK again = press play on the next song (so each song is started by hand and
        nothing drifts). Song length = the track's duration minus the silence our analysis copy had in front."""
        with self.lock:
            self.stop()
            cfg = fullshow_cfg()
            order = order or cfg["order"]
            import json, os
            from netshow.config import DATA
            beats = json.load(open(os.path.join(DATA, "analysis", "beats.json")))
            cloud_cues, lan, ts = [], [], 0.0
            for i, key in enumerate(order):
                off = self.offset(key)
                if i:
                    lan.append((ts - WHITE_S, key, ts, off, "WHITE", (255, 255, 255)))
                    lan.append((ts, key, ts, off, "BLANK", (0, 0, 0)))
                cloud_cues += _after_blank([(ts + off + t, key, ts, off, c, v) for t, c, v in self._vals(key)], ts)
                a = beats[shows.SHOWS[key]["song"]]
                ts += float(a["duration_s"]) - float(a.get("silence_s", 0.0)) + WHITE_S
            # across song boundaries too: stay within Govee's per-minute limit (never drop a song's first cue)
            firsts = {round(min(x[0] for x in cloud_cues if x[1] == k), 1) for k in order}
            kept = thin([(x[0], i) for i, x in enumerate(cloud_cues)], 9, keep=firsts)
            dropped = set(range(len(cloud_cues))) - {i for _, i in kept}
            for i in sorted(dropped):
                x = cloud_cues[i]
                print(f"full show: dropped {x[4]} at {x[0] - x[2] - x[3]:.1f}s in {x[1]} (too many switches in a minute)",
                      flush=True)
            sched = sorted([cloud_cues[i] for _, i in kept] + lan, key=lambda x: x[0])
            self.missing = sorted({x[4] for x in cloud_cues if x[5] is None})
            self.full = True; self.show_now = order[0]; self.show_start = 0.0; self.off = self.offset(order[0])
            self.running = "full"; self.nudge_s = 0.0; self.current = None
            self._go(sched)

    def start_intro(self):
        """Opening, step 1 (tap "Play full show"): switch the net to the opening pageant (DIY scene I1) and wait.
        Michael watches the net and taps "Start announcer" when he sees it (step 2, intro_audio_started)."""
        with self.lock:
            self.stop()
            self.full = False; self.running = "intro"; self.current = None; self.t_intro = None
            self.stop_ev = threading.Event()
            v = cloud.value_by_name("I1")
            self.missing = [] if v is not None else ["I1"]
            def prep():                                   # LAN prep for the countdown, in the background
                self.g.wake(); self.g.keepalive(); self._lan(self.g.on, True); self._lan(self.g.brightness, 100)
            threading.Thread(target=prep, daemon=True).start()
            if v is not None:
                print("opening: sending I1 to the net", flush=True)
                self._send("I1", v)
            else:
                print("opening: I1 is not uploaded to Govee", flush=True)

    def intro_audio_started(self):
        """Opening, step 2: the announcer just started on the phone; run the countdown when it ends."""
        if self.running != "intro":
            return
        cfg = fullshow_cfg()
        print(f"opening: announcer started; countdown in {float(cfg.get('intro_s', 25.25)):.0f} s", flush=True)
        self.t_intro = time.monotonic(); ev = self.stop_ev
        def go():
            end = self.t_intro + float(cfg.get("intro_s", 25.25))
            while time.monotonic() < end:
                if ev.is_set() or self.running != "intro":
                    return
                time.sleep(0.05)
            self.start_full()
        threading.Thread(target=go, daemon=True).start()

    def _go(self, sched):
        self.count = countdown_colors()
        self.t0 = time.monotonic() + len(self.count)
        self.stop_ev.set()                         # whatever was running stops (even if it started a moment ago)
        self.stop_ev = threading.Event()          # a fresh event per run: stopping one run never leaves another going
        threading.Thread(target=self._run, args=(sched, self.stop_ev), daemon=True).start()

    def _at(self, t, ev=None):
        ev = ev or self.stop_ev
        while not ev.is_set():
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

    def _run(self, vals, ev=None):
        ev = ev or self.stop_ev
        g = self.g
        g.wake(); g.keepalive()
        self._lan(g.on, True); self._lan(g.brightness, 100)
        LEAD_S = lead(); n = len(self.count)
        print(f"countdown {n} s on {g.ip}", flush=True)
        for k, col in enumerate(self.count):
            if not self._at(-n + k, ev):
                break
            self._lan(g.color, *col)
        if self._at(0, ev):
            self._lan(g.color, 0, 0, 0)      # BLANK = press play now (t = 0); scenes start with the music
        for at, key, start, off, code, v in vals:
            lan = isinstance(v, tuple)
            if not self._at(at + self.nudge_s - (0 if lan else LEAD_S), ev):
                break
            if lan:                          # between songs: white = song over, blank = press play on the next
                self._lan(g.color, *v)
                if code == "BLANK":
                    self.show_now = key; self.show_start = start; self.off = off; self.current = None
                continue
            self.current = code; self.show_now = key; self.show_start = start; self.off = off
            if v is not None:
                self._send(code, v)
        if vals:
            self._at(vals[-1][0] + 20, ev)
        if ev is self.stop_ev:            # a run that was replaced must not stop the new run's keep-alive pings
            g.stop_keepalive()
            self.running = None

    def stop(self):
        self.stop_ev.set(); self.running = None; self.g.stop_keepalive(); time.sleep(0.1)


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
        print("done: you should have seen red, blue, yellow, green, then blank")
    else:
        print("usage: python3 -m netshow.scene_player test")
