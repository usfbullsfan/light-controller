"""Measured Govee H6811 GIF playback (Dec 22 stopwatch with tools/calibration_gif.py; each should read 122.0 s):
  T2: 2 s + 120 x 1.0 s frames            -> 124.65 s
  T3: 1.97 s + 600 x 0.18/0.19 s frames   -> 124.98 s   (a linear per-frame-delay correction did NOT help)
  (T1: 2 s + 600 x 0.2 s, "like 2:09": doesn't fit; probably a rough read, tick model says ~124.7)
Model that fits T2 + T3: the net steps frames on a fixed tick of ~34.1 ms (about 30 fps with a slightly slow clock)
and every frame lasts its delay ROUNDED UP to whole ticks (0.18, 0.19 and 0.2 s all -> 6 ticks = 0.205 s;
1.0 s -> 30 ticks = 1.023 s). compensate() therefore counts in ticks: each frame gets the whole number of ticks that
keeps its START on time, with a GIF delay just under that many ticks. Frames shorter than MIN_TICKS are dropped
(the previous frame holds). Override with data/govee_timing.json {"tick_s": ..} if re-measured."""
import json, math, os

TICK_S, MIN_TICKS = 0.034116, 2          # tick fitted to T2 (3659 ticks) and T3 (3658 ticks) together
_p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'govee_timing.json')
if os.path.exists(_p):
    TICK_S = json.load(open(_p)).get('tick_s', TICK_S)


def ticks_shown(delay_ms):
    """How long the net shows a frame with this GIF delay, by the model (seconds)."""
    return math.ceil(delay_ms / 1000 / TICK_S - 1e-9) * TICK_S


def compensate(seq, drop=True):
    """seq = [(item, intended_seconds)] -> [(item, gif_delay_ms)] in 10 ms steps, frame starts kept on time."""
    out, target, done = [], 0.0, 0
    for item, d in seq:
        target += d
        k = round(target / TICK_S) - done
        if k < MIN_TICKS:
            if drop:
                continue
            k = MIN_TICKS
        cs = math.floor(k * TICK_S * 100 - 1e-6)          # largest 10 ms step below k ticks -> rounds up to k
        out.append((item, cs * 10)); done += k
    return out
