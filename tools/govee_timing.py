"""Measured Govee H6811 GIF playback (Dec 22, stopwatch red -> green, tools/calibration_gif.py, all made for 122.0 s):
  T2: 2 s + 120 x 1.0 s                         GIF 122.00 s, 121 frames -> 124.65 s
  T3: 600 x 0.18/0.19 s (first correction)      GIF 115.09 s, 601 frames -> 124.98 s
  T4: 800 x 0.13/0.17 s (tick-model correction) GIF 118.69 s, 801 frames -> 132.61 s
  T5: song-like mix 0.11-0.98 s (T2-T4 fit)      GIF 117.25 s, 361 frames -> 121.87 s  (froze ~5 s once, video)
  (T1: 600 x 0.2 s, "like 2:09" was a rough read)
Least-squares fit over T2-T5:  shown = CLOCK * gif_delay + OVERHEAD_S  per frame, i.e. ~17 ms extra on every frame,
clock about right. Residuals up to ~1.3 s per 2 min: the net itself is not that consistent (it sometimes stalls for
seconds and partly catches up), so don't chase more precision with stopwatch tests. compensate() picks GIF delays so every
frame STARTS on the net at its intended time; frames that would get under 20 ms are dropped (the previous one holds).
Override with data/govee_timing.json {"overhead_s": .., "clock": ..} after re-measuring."""
import json, os

OVERHEAD_S, CLOCK = 0.016987, 0.998164
_p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'govee_timing.json')
if os.path.exists(_p):
    _c = json.load(open(_p)); OVERHEAD_S = _c.get('overhead_s', OVERHEAD_S); CLOCK = _c.get('clock', CLOCK)


def shown(delay_ms):
    """Seconds the net shows a frame with this GIF delay, by the model."""
    return CLOCK * delay_ms / 1000 + OVERHEAD_S


def compensate(seq, drop=True):
    """seq = [(item, intended_seconds)] -> [(item, gif_delay_ms)] with 10 ms steps and no drift."""
    out, target, gif_cs, n = [], 0.0, 0, 0
    for item, d in seq:
        target += d
        need = (target - OVERHEAD_S * (n + 1)) / CLOCK      # GIF seconds by the end of this frame
        dd = round(need * 100) - gif_cs
        if dd < 2:
            if drop:
                continue
            dd = 2
        out.append((item, dd * 10)); gif_cs += dd; n += 1
    return out
