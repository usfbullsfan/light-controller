"""Phone remote: .venv/bin/python -m netshow.server [--port 8765] [--dry-run] [--stream]
Open http://<mini-pc-ip>:8765 on the phone (over UniFi Teleport). LAN-only; no auth, so do
not port-forward it to the internet without adding auth.
"""
import argparse, json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from netshow.player import Player, HERE
from netshow.sender import Sender, NullSender
import shows

PAGE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "page.html")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8765); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--scenes", action="store_true", help="(default now; kept so old commands still work)")
    ap.add_argument("--stream", action="store_true", help="old live LAN stream mode (only drives half the H6811)")
    a = ap.parse_args()
    try:
        layout = json.load(open(os.path.join(HERE, "data", "layout.json")))
    except FileNotFoundError:
        layout = {}
        print("No data/layout.json yet (run the probe); using defaults.")
    if not (a.stream or a.dry_run):
        from netshow.scene_player import ScenePlayer
        player = ScenePlayer(); print("Mode: DIY scenes via Govee cloud (plan B)")
    else:
        player = Player(NullSender() if a.dry_run else Sender(layout), layout); print("Mode: live LAN stream")
    titles = json.dumps({k: v["title"] for k, v in shows.SHOWS.items()})
    page = open(PAGE_FILE, encoding="utf-8").read().replace("TITLEMAP", titles).encode()
    import subprocess, threading, time
    try:
        version = subprocess.run(["git", "log", "-1", "--format=%h %cd", "--date=format:%b %d %H:%M"], cwd=HERE,
                                 capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception:
        version = "?"
    print(f"Version {version}", flush=True)
    if hasattr(player, "start_full"):                # fetch the Govee scene list now, so the first tap is quick
        def prewarm():
            try:
                from netshow import cloud
                have = cloud._cache().get("diy")
                if have:                          # already saved: don't hit Govee's slow list endpoint at every start
                    print(f"Govee: {len(have)} DIY scenes (saved list)", flush=True); return
                n = len(cloud.diy_scenes(refresh=True)); print(f"Govee: {n} DIY scenes listed", flush=True)
            except Exception as e:
                print("Govee scene list failed:", e, flush=True)
        threading.Thread(target=prewarm, daemon=True).start()
    intro_path = os.path.join(HERE, "data", "intro.m4a")

    class H(BaseHTTPRequestHandler):
        def log_message(self, *x): pass

        def _json(self, obj):
            b = json.dumps(obj).encode()
            try:
                self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
            except (BrokenPipeError, ConnectionResetError):
                pass      # the phone went to sleep or the page reloaded mid-reply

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
                st = dict(player.status()); st["version"] = version
                return self._json(st)
            if self.path.startswith("/api/order"):
                from netshow.scene_player import fullshow_cfg
                return self._json(fullshow_cfg()["order"])
            if self.path.startswith("/intro.m4a"):
                return self._intro()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(page)

        def do_POST(self):
            from urllib.parse import urlparse, parse_qs
            u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
            print(time.strftime("%H:%M:%S"), "phone:", u.path.replace("/api/", ""), u.query, flush=True)
            try:
                return self._post(u, q)
            except Exception as e:                  # never drop the phone's request: tell it what went wrong
                import traceback; traceback.print_exc()
                return self._json({"running": None, "error": f"{type(e).__name__}: {e}"})

        def _post(self, u, q):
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
