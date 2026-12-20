"""Find out whether (and how) the H6811 accepts live streaming. Run on the mini PC:

    python3 -m netshow.probe                 # discover + run all steps
    python3 -m netshow.probe --ip 10.5.x.y   # skip discovery

Watch the net and answer the prompts. Results go to data/layout.json for the player.
Prereq: LAN Control switched ON for the net in the Govee Home app.
"""
import argparse, json, os, time
from netshow.govee_lan import Govee, discover

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAINBOW = [(255, 0, 0), (255, 120, 0), (255, 220, 0), (0, 200, 0), (0, 200, 255), (0, 60, 255), (160, 0, 255), (255, 0, 160)]


def ask(q):
    return input(f"\n>>> {q} ").strip().lower()


def hold(g, colors, secs=4, **kw):
    end = time.time() + secs
    while time.time() < end:
        g.frame(colors, **kw); time.sleep(0.1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ip"); a = ap.parse_args()
    ip = a.ip
    if not ip:
        devs = discover()
        for d in devs:
            print(d)
        nets = [d for d in devs if str(d.get("sku", "")).upper().startswith("H681")]
        if not nets:
            print("No H681x found. Is LAN Control on, and is this machine on the same network/VLAN as the net?")
            return
        ip = nets[0]["ip"]
    g = Govee(ip)
    print("status:", g.status())
    g.on(True); g.brightness(100); time.sleep(0.5)
    result = {"ip": ip}

    print("\nStep 1: enable streaming and paint everything RED for 4 s")
    g.stream(True); time.sleep(0.2)
    hold(g, [(255, 0, 0)] * 20)
    if ask("Did the whole net turn solid red? (y/n)") != "y":
        print("Trying the 16-bit size header variant...")
        hold(g, [(255, 0, 0)] * 20, size16=True)
        if ask("Red now? (y/n)") != "y":
            print("Streaming not accepted. Fall back to DIY scene switching (see CLAUDE.md, plan B).")
            g.stream(False); json.dump({**result, "stream": False}, open(os.path.join(HERE, "data", "layout.json"), "w"), indent=2)
            return
        result["size16"] = True
    result["stream"] = True
    kw = {"size16": result.get("size16", False)}

    print("\nStep 2: colour count. For each N we send N colours cycling through a rainbow.")
    best = None
    for n in (8, 12, 20, 40, 60, 120, 240, 255):
        cols = [RAINBOW[i % len(RAINBOW)] for i in range(n)]
        hold(g, cols, 3, **kw)
        ans = ask(f"N={n}: how many separate colour bands/blocks do you see? (number, or 'same' if it looks like N={best})")
        print("  noted:", ans)
        result[f"n{n}"] = ans
        if ans.isdigit() and int(ans) >= n * 0.8:
            best = n
    result["max_colors"] = best
    print("Largest N shown faithfully:", best)

    print("\nStep 3: ordering. One white block walks through the colour slots.")
    n = best or 20
    for i in range(min(n, 24)):
        cols = [(0, 0, 0)] * n; cols[i] = (255, 255, 255)
        hold(g, cols, 0.6, **kw)
    result["order_note"] = ask("Describe the path the white block took (e.g. 'columns left to right, each bottom to top', 'rows zigzag from top-left'):")

    print("\nStep 4: frame rate. Alternating red/green at 10, 20, 30 fps for 3 s each.")
    for fps in (10, 20, 30):
        end = time.time() + 3; k = 0
        while time.time() < end:
            g.frame([(255, 0, 0) if k % 2 == 0 else (0, 255, 0)] * n, **kw); k += 1; time.sleep(1 / fps)
        result[f"fps{fps}"] = ask(f"{fps} fps: smooth flicker, stutter, or stuck? (smooth/stutter/stuck)")

    g.stream(False)
    json.dump(result, open(os.path.join(HERE, "data", "layout.json"), "w"), indent=2)
    print("\nSaved data/layout.json:", json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
