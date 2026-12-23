"""Measured Govee H6811 GIF playback (Dec 22 stopwatch, tools/calibration_gif.py, expected 122.0 s both):
  T1 (601 frames of mostly 0.2 s) -> ~129 s,  T2 (121 frames of mostly 1.0 s) -> 124.65 s.
Fits  shown = CLOCK * gif_delay + OVERHEAD  per frame: ~9 ms added to every frame and a ~1.3 % slow clock.
compensate() picks the GIF delays so each frame STARTS on the net at its intended time; frames that would get
under 20 ms are dropped (the previous frame simply holds). Override with data/govee_timing.json
{"overhead_s": .., "clock": ..} if re-measured."""
import json, os

OVERHEAD_S, CLOCK = 0.00906, 1.0127
_p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'govee_timing.json')
if os.path.exists(_p):
    _c = json.load(open(_p)); OVERHEAD_S = _c.get('overhead_s', OVERHEAD_S); CLOCK = _c.get('clock', CLOCK)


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
