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
    ap.add_argument("--pattern", default="rainbow", choices=["rainbow", "solid", "walk", "split", "thirds"])
    ap.add_argument("--color", default="255,0,0"); ap.add_argument("--secs", type=float, default=8)
    ap.add_argument("--size16", action="store_true"); ap.add_argument("--hdr", type=int, help="experimental 2nd header byte, e.g. 1"); ap.add_argument("--gradient", action="store_true")
    a = ap.parse_args()
    ip = resolve_ip(a.ip); print("net:", ip)
    g = Govee(ip); g.on(True); g.brightness(100); g.stream(True); time.sleep(0.2)
    n = a.n; kw = dict(size16=a.size16, gradient=a.gradient, hdr=a.hdr)
    if n > 240:
        raise SystemExit("Keep --n at 240 or less: 255 hung the net's LAN control last time.")
    end = time.time() + a.secs; k = 0
    while time.time() < end:
        if a.pattern == "solid":
            cols = [tuple(int(v) for v in a.color.split(","))] * n
        elif a.pattern == "rainbow":
            cols = [RAINBOW[i % len(RAINBOW)] for i in range(n)]
        elif a.pattern == "split":
            cols = [(255, 0, 0) if i < n // 2 else (0, 200, 0) for i in range(n)]
        elif a.pattern == "thirds":
            cols = [[(255, 0, 0), (0, 200, 0), (0, 60, 255)][min(2, i * 3 // n)] for i in range(n)]
        else:  # walk
            i = k % n; cols = [(0, 0, 0)] * n; cols[i] = (255, 255, 255)
            print(f"\rslot {i:3d}", end="", flush=True)
        g.frame(cols, **kw); k += 1
        time.sleep(0.25 if a.pattern == "walk" else 0.1)
    g.stream(False); print("\ndone")


if __name__ == "__main__":
    main()
