"""Phone remote: python3 -m netshow.server [--port 8765] [--dry-run]
Open http://<mini-pc-ip>:8765 on the phone (over UniFi Teleport). LAN-only; no auth, so do
not port-forward it to the internet without adding auth.
"""
import argparse, json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from netshow.player import Player, HERE
from netshow.sender import Sender, NullSender
import shows

PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name=viewport content="width=device-width,initial-scale=1">
<title>Light show</title><style>
body{margin:0;font:17px system-ui;background:#0c1a14;color:#f3f1ea;padding:16px}
h1{font-size:26px;margin:0 0 12px}h2{font-size:20px;margin:18px 0 6px}button{font:inherit;width:100%;min-height:64px;margin:6px 0;border:0;border-radius:14px;background:#13261d;color:inherit}
.go{background:#e5262f;font-weight:700}.row{display:flex;gap:8px}.row button{min-height:52px}#st{color:#ffb21a;margin:10px 0;min-height:44px}
</style></head><body><h1>Light show</h1>
<h2>Full show</h2>
<p>Order (matches your Apple Music playlist): <span id=ord></span></p>
<div id=ordedit></div>
<audio id=intro src="/intro.m4a" preload="auto"></audio>
<button class=go onclick="full()">Play full show (intro, then countdown)</button>
<button id=annc class=go style="display:none;background:#1e8a3a" onclick="announcer()">&#9654; Start announcer: tap when you SEE the opening on the net</button>
<button onclick="api('full')">Full show without the intro</button>
<p>Tap Play full show, watch the net, and when the opening appears tap the green Start announcer button.
Stay on this page while the announcer plays. Then switch to Apple Music with the first song paused at 0:00.
Countdown red, blue, yellow, green, then <b>blank: press play</b>. After each song the net goes <b>white</b>, then
<b>blank: press play on the next song</b>.</p>
<h2>One song</h2>
<p>In Apple Music, have the song paused at 0:00 (the very start). Tap a show, then switch to Apple Music. The net goes <b>red, blue, yellow, green</b>, then <b>blank</b>: press play when it goes blank. It then goes dark until the first note, when the show starts.</p>
SHOWBUTTONS
<button onclick="stopAll()">Stop</button>
<div id=st></div>
<p>Lights ahead of the music? tap +. Behind? tap &minus;.</p>
<div class=row><button onclick="api('nudge?d=-0.25')">&minus;0.25 s</button><button onclick="api('nudge?d=-0.1')">&minus;0.1</button>
<button onclick="api('nudge?d=0.1')">+0.1</button><button onclick="api('nudge?d=0.25')">+0.25 s</button></div>
<button onclick="api('save')">Keep this timing for next time</button>
<h2>Maintenance</h2>
<button onclick="upd()">Update from GitHub and restart</button>
<pre id=updout style="white-space:pre-wrap;font-size:13px;color:#cfd8d2"></pre>
<script>
async function full(){ // step 1: put the opening scene on the net, then wait for Michael to see it
 await api('full_intro'); annc.style.display='block'; annc.scrollIntoView({block:'center'});
}
async function announcer(){ // step 2 (a tap, so the iPhone allows audio): start the announcer and tell the mini PC
 annc.style.display='none';
 try{intro.currentTime=0;await intro.play();}catch(e){st.textContent='Intro audio did not play ('+e.name+')';}
 api('intro_started');
}
async function upd(){
 if(!confirm('Stop any show, pull the latest version and restart the light show server?'))return;
 updout.textContent='Updating…';
 try{const r=await (await fetch('/api/update',{method:'POST'})).json();updout.textContent=r.output+'\n\nRestarting… the page reloads in 8 s.';}
 catch(e){updout.textContent='Update request failed: '+e;return;}
 setTimeout(()=>location.reload(),8000);
}
function stopAll(){intro.pause();intro.currentTime=0;annc.style.display='none';api('stop');}
const TITLES=TITLEMAP;
async function loadOrder(){const o=await (await fetch('/api/order')).json();ord.textContent=o.map((k,i)=>`${i+1}. ${TITLES[k]}`).join('  ');
 ordedit.innerHTML=o.map((k,i)=>i?`<button style="min-height:40px" onclick="up(${i})">Move up: ${TITLES[k]}</button>`:'').join('');window._o=o;}
async function up(i){const o=window._o.slice();[o[i-1],o[i]]=[o[i],o[i-1]];await fetch('/api/order?keys='+o.join(','),{method:'POST'});loadOrder();}
loadOrder();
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
    titles = json.dumps({k: v["title"] for k, v in shows.SHOWS.items()})
    page = PAGE.replace("SHOWBUTTONS", buttons).replace("TITLEMAP", titles).encode()
    intro_path = os.path.join(HERE, "data", "intro.m4a")

    class H(BaseHTTPRequestHandler):
        def log_message(self, *x): pass

        def _json(self, obj):
            b = json.dumps(obj).encode(); self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

        def _intro(self):
            """Serve data/intro.m4a with Range support (iPhone Safari needs it to play audio)."""
            if not os.path.exists(intro_path):
                self.send_response(404); self.end_headers(); return
            data = open(intro_path, "rb").read(); n = len(data)
            rng = self.headers.get("Range")
            if rng and rng.startswith("bytes="):
                a, _, b = rng[6:].partition("-")
                a = int(a or 0); b = int(b) if b else n - 1; b = min(b, n - 1)
                self.send_response(206); self.send_header("Content-Range", f"bytes {a}-{b}/{n}"); chunk = data[a:b + 1]
            else:
                self.send_response(200); chunk = data
            self.send_header("Content-Type", "audio/mp4"); self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(len(chunk))); self.end_headers()
            try:
                self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass      # normal: the phone's browser hangs up once it has buffered enough of the audio

        def _update(self):
            """Run ./update (git pull + pip install), send its output back, then restart this server in place."""
            import subprocess, sys, threading, time
            player.stop()
            try:
                r = subprocess.run(["./update"], cwd=HERE, capture_output=True, text=True, timeout=180)
                out = (r.stdout + r.stderr).strip()[-4000:] or "(no output)"
            except Exception as e:
                out = f"update failed: {e}"
            self._json({"output": out})
            def restart():
                time.sleep(1.0)
                os.chdir(HERE)
                os.execv(sys.executable, [sys.executable, "-m", "netshow.server"] + sys.argv[1:])
            threading.Thread(target=restart, daemon=True).start()

        def do_GET(self):
            if self.path.startswith("/api/status"):
                return self._json(player.status())
            if self.path.startswith("/api/order"):
                from netshow.scene_player import fullshow_cfg
                return self._json(fullshow_cfg()["order"])
            if self.path.startswith("/intro.m4a"):
                return self._intro()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(page)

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
            elif u.path == "/api/full" and hasattr(player, "start_full"):
                player.start_full()
            elif u.path == "/api/full_intro" and hasattr(player, "start_intro"):
                player.start_intro()
            elif u.path == "/api/intro_started" and hasattr(player, "intro_audio_started"):
                player.intro_audio_started()
            elif u.path == "/api/update":
                return self._update()
            elif u.path == "/api/order":
                from netshow.scene_player import save_order
                return self._json(save_order(q.get("keys", "").split(","))["order"])
            self._json(player.status())

    print(f"Light show remote on http://0.0.0.0:{a.port}  (dry-run={a.dry_run})")
    ThreadingHTTPServer(("0.0.0.0", a.port), H).serve_forever()


if __name__ == "__main__":
    main()
