"""Manual stream test (uses the remembered net IP; add --ip X to change it). Examples:
  python3 -m netshow.paint --n 40 --pattern rainbow
  python3 -m netshow.paint --n 255 --pattern solid --color 255,0,0
  python3 -m netshow.paint --n 80 --pattern walk      # one white slot walks through all slots
  python3 -m netshow.paint --n 80 --pattern split     # first half red, second half green
Add --size16 or --gradient to try those variants. --secs sets how long to hold (default 8).
"""
import argparse, time
from netshow.govee_lan import Govee
from netshow.config import resolve_ip

RAINBOW = [(255, 0, 0), (255, 120, 0), (255, 220, 0), (0, 200, 0), (0, 200, 255), (0, 60, 255), (160, 0, 255), (255, 0, 160)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ip"); ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--pattern", default="rainbow", choices=["rainbow", "solid", "walk", "split", "thirds", "two"])
    ap.add_argument("--color", default="255,0,0"); ap.add_argument("--secs", type=float, default=8)
    ap.add_argument("--fps", type=float, default=4, help="frames per second (default 4)")
    ap.add_argument("--force", action="store_true", help="allow --n above 240 (may wedge LAN control; power-cycle to recover)")
    ap.add_argument("--init", action="store_true", help="also send power-on + 100%% brightness first")
    ap.add_argument("--keep", action="store_true", help="do not send stream-off at the end")
    ap.add_argument("--size16", action="store_true"); ap.add_argument("--hdr", type=int, help="experimental 2nd header byte, e.g. 1"); ap.add_argument("--gradient", action="store_true")
    a = ap.parse_args()
    ip = resolve_ip(a.ip); print("net:", ip)
    g = Govee(ip)
    g.wake(); g.keepalive()
    if a.init:
        g.on(True); time.sleep(0.3); g.brightness(100); time.sleep(0.3)
    g.stream(True); time.sleep(0.3)
    sent = 0
    n = a.n; kw = dict(size16=a.size16, gradient=a.gradient, hdr=a.hdr)
    if n > 240 and not a.force:
        raise SystemExit("Keep --n at 240 or less (255 hung LAN control), or add --force.")
    if n > 255 and not a.size16:
        raise SystemExit("More than 255 colours needs --size16.")
    end = time.time() + a.secs; k = 0
    while time.time() < end:
        if a.pattern == "solid":
            cols = [tuple(int(v) for v in a.color.split(","))] * n
        elif a.pattern == "rainbow":
            cols = [RAINBOW[i % len(RAINBOW)] for i in range(n)]
        elif a.pattern == "split":
            cols = [(255, 0, 0) if i < n // 2 else (0, 200, 0) for i in range(n)]
        elif a.pattern == "two":
            cols = [(255, 0, 0)] * (n // 2) + [(0, 60, 255)] * (n - n // 2)
        elif a.pattern == "thirds":
            cols = [[(255, 0, 0), (0, 200, 0), (0, 60, 255)][min(2, i * 3 // n)] for i in range(n)]
        else:  # walk
            i = k % n; cols = [(0, 0, 0)] * n; cols[i] = (255, 255, 255)
            print(f"\rslot {i:3d}", end="", flush=True)
        g.frame(cols, **kw); k += 1; sent += 1
        time.sleep(1.0 / a.fps)
    if not a.keep:
        g.stream(False); time.sleep(1.0)
    g.stop_keepalive()
    print(f"\ndone: {sent} frames at {a.fps} fps, {len(cols) * 3 + 7} bytes each")


if __name__ == "__main__":
    main()
