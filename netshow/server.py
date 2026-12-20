"""Phone remote: python3 -m netshow.server [--port 8765] [--dry-run]
Open http://<mini-pc-ip>:8765 on the phone (over UniFi Teleport). LAN-only; no auth, so do
not port-forward it to the internet without adding auth.
"""
import argparse, json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from netshow.player import Player, HERE
from netshow.sender import Sender, NullSender
import shows

PAGE = """<!doctype html><html><head><meta name=viewport content="width=device-width,initial-scale=1">
<title>Light show</title><style>
body{margin:0;font:17px system-ui;background:#0c1a14;color:#f3f1ea;padding:16px}
h1{font-size:26px;margin:0 0 12px}button{font:inherit;width:100%;min-height:64px;margin:6px 0;border:0;border-radius:14px;background:#13261d;color:inherit}
.go{background:#e5262f;font-weight:700}.row{display:flex;gap:8px}.row button{min-height:52px}#st{color:#ffb21a;margin:10px 0;min-height:44px}
</style></head><body><h1>Light show</h1>
<p>In Apple Music, have the song paused at 0:00 (the very start). Tap a show, then switch to Apple Music. The net blinks red/white (get ready), then <b>yellow-white-yellow</b> (3-2-1), then turns <b>solid green</b>: press play on the green. The net stays green through the silent lead-in until the first note.</p>
SHOWBUTTONS
<button onclick="api('stop')">Stop</button>
<div id=st></div>
<p>Lights ahead of the music? tap +. Behind? tap &minus;.</p>
<div class=row><button onclick="api('nudge?d=-0.25')">&minus;0.25 s</button><button onclick="api('nudge?d=-0.1')">&minus;0.1</button>
<button onclick="api('nudge?d=0.1')">+0.1</button><button onclick="api('nudge?d=0.25')">+0.25 s</button></div>
<button onclick="api('save')">Keep this timing for next time</button>
<script>
async function api(p){try{const r=await fetch('/api/'+p,{method:'POST'});show(await r.json())}catch(e){st.textContent='No connection to the mini PC'}}
function show(s){st.textContent=(s.running?`${s.running} · ${s.t}s · ${s.scene} · nudge ${s.nudge}`:'Idle')+(s.missing&&s.missing.length?` · not uploaded: ${s.missing.join(', ')}`:'')}
setInterval(async()=>{try{show(await (await fetch('/api/status')).json())}catch(e){}},1000)
</script></body></html>"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8765); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--scenes", action="store_true", help="force plan B (DIY scenes via cloud)")
    a = ap.parse_args()
    try:
        layout = json.load(open(os.path.join(HERE, "data", "layout.json")))
    except FileNotFoundError:
        layout = {}
        print("No data/layout.json yet (run the probe); using defaults.")
    if not a.dry_run and layout.get("stream") is False or a.scenes:
        from netshow.scene_player import ScenePlayer
        player = ScenePlayer(); print("Mode: DIY scenes via Govee cloud (plan B)")
    else:
        player = Player(NullSender() if a.dry_run else Sender(layout), layout); print("Mode: live LAN stream")
    buttons = "".join(f'<button class=go onclick="api(\'start?show={k}\')">{v["title"]}</button>' for k, v in shows.SHOWS.items())
    page = PAGE.replace("SHOWBUTTONS", buttons).encode()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *x): pass

        def _json(self, obj):
            b = json.dumps(obj).encode(); self.send_response(200)
            self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            if self.path.startswith("/api/status"):
                return self._json(player.status())
            self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers(); self.wfile.write(page)

        def do_POST(self):
            from urllib.parse import urlparse, parse_qs
            u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
            if u.path == "/api/start" and q.get("show") in shows.SHOWS:
                player.start(q["show"])
            elif u.path == "/api/stop":
                player.stop()
            elif u.path == "/api/nudge":
                player.nudge(float(q.get("d", 0)))
            elif u.path == "/api/save":
                player.save_nudge()
            self._json(player.status())

    print(f"Light show remote on http://0.0.0.0:{a.port}  (dry-run={a.dry_run})")
    ThreadingHTTPServer(("0.0.0.0", a.port), H).serve_forever()


if __name__ == "__main__":
    main()
