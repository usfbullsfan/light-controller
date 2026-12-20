"""Govee cloud API v2 (openapi.api.govee.com/router/api/v1): switch uploaded DIY scenes.

API key: put it in data/govee_api_key (one line; gitignored) or the GOVEE_API_KEY env var.
Limits: 10 control calls per minute per device, 10,000 calls per day. Latency ~0.2-0.4 s.

CLI (run on the mini PC):
  python3 -m netshow.cloud devices          # find the net's sku/device id (cached)
  python3 -m netshow.cloud scenes           # list DIY scenes on the net (cached to data/cloud_cache.json)
  python3 -m netshow.cloud set N06          # switch to the DIY scene titled N06
  python3 -m netshow.cloud latency N01 N02  # time a few switches (uses 4 of the 10/min budget)
  python3 -m netshow.cloud check            # which uploads each show still needs
"""
import http.client, json, os, sys, threading, time, uuid, urllib.request
from netshow.config import DATA

BASE = "https://openapi.api.govee.com/router/api/v1"
CACHE = os.path.join(DATA, "cloud_cache.json")


def api_key():
    k = os.environ.get("GOVEE_API_KEY")
    if not k:
        try:
            k = open(os.path.join(DATA, "govee_api_key")).read().strip()
        except FileNotFoundError:
            raise SystemExit("No API key. Save it to data/govee_api_key (one line) or set GOVEE_API_KEY.")
    return k


def _call(method, path, body=None, timeout=6):
    """One fresh HTTPS request per call (no shared connection, no lock): calls run in parallel and a slow one can't
    hold up the next. (A shared keep-alive connection queued every switch behind the last: 30-60 s delays.)"""
    data = json.dumps(body).encode() if body is not None else None
    for attempt in (1, 2):
        try:
            req = urllib.request.Request(BASE + path, method=method, data=data,
                                         headers={"Govee-API-Key": api_key(), "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except (OSError, ValueError):
            if attempt == 2:
                raise


def warm():
    """Open the connection ahead of time (cheap state query) so the first switch is fast."""
    sku, dev = find_net()
    try:
        _call("POST", "/device/state", {"requestId": str(uuid.uuid4()), "payload": {"sku": sku, "device": dev}})
    except Exception:
        pass


def _cache():
    try:
        return json.load(open(CACHE))
    except Exception:
        return {}


def _save(c):
    tmp = CACHE + ".tmp"                      # atomic: switches read this file while a refresh may be writing it
    json.dump(c, open(tmp, "w"), indent=2)
    os.replace(tmp, CACHE)


def find_net(refresh=False):
    c = _cache()
    if c.get("device") and not refresh:
        return c["sku"], c["device"]
    devs = _call("GET", "/user/devices").get("data", [])
    nets = [d for d in devs if str(d.get("sku", "")).upper().startswith("H681")]
    if not nets:
        raise SystemExit("No H681x found on this Govee account. Devices: " + ", ".join(f"{d.get('sku')} {d.get('deviceName')}" for d in devs))
    d = nets[0]; c.update(sku=d["sku"], device=d["device"], name=d.get("deviceName")); _save(c)
    return d["sku"], d["device"]


def diy_scenes(refresh=False):
    """Return {scene name: value} for the net's DIY scenes (cached)."""
    c = _cache()
    if c.get("diy") and not refresh:
        return c["diy"]
    sku, dev = find_net()
    # listing ~80 DIY scenes is slow on Govee's side (5-10 s, sometimes more): give it a long timeout
    r = _call("POST", "/device/diy-scenes", {"requestId": str(uuid.uuid4()), "payload": {"sku": sku, "device": dev}},
              timeout=60)
    opts = {}
    for cap in r.get("payload", {}).get("capabilities", []):
        for o in cap.get("parameters", {}).get("options", []):
            opts[o["name"]] = o["value"]
    caps = r.get("payload", {}).get("capabilities", [])
    c["diy"] = opts
    c["diy_instance"] = next((cap.get("instance") for cap in caps), "diyScene")
    c["diy_type"] = next((cap.get("type") for cap in caps), "devices.capabilities.dynamic_scene")
    _save(c)
    return opts


def scene_value(code):
    """Match a scene code (e.g. 'N06') to the DIY scene whose name starts with it."""
    scenes = diy_scenes()
    for name, v in scenes.items():
        if name.upper().split()[0].rstrip(":-_") == code.upper() or name.upper().startswith(code.upper() + " ") or name.upper() == code.upper():
            return v
    return None


def _norm(name):
    """'N01', 'n1 ', 'N1' -> 'N1' (letter prefix + number without leading zeros)."""
    import re
    s = name.strip().upper().replace(" ", "")
    m = re.fullmatch(r"([A-Z]*)0*(\d+)", s)
    return f"{m.group(1)}{int(m.group(2))}" if m else s


_last_refresh = [0.0]          # last time we asked Govee for the scene list (success or failure)


def value_by_name(name):
    """Match a DIY scene title, ignoring case, spaces and leading zeros (N1 == N01).
    Uses the cached list; re-reads it from Govee only if the title isn't there, and at most once every 30 s (so a
    slow or failing Govee can't make every scene lookup wait on it)."""
    key = _norm(name)
    def find(scenes):
        for n, v in scenes.items():
            if _norm(n) == key:
                return v
        return None
    cached = _cache().get("diy") or {}
    v = find(cached)
    if v is not None or time.time() - _last_refresh[0] < 30:
        return v
    _last_refresh[0] = time.time()
    try:
        return find(diy_scenes(refresh=True))
    except Exception as e:                     # Govee slow/unreachable: use what we have, don't crash the tap
        print("Govee scene list failed:", e, flush=True)
        return None


def set_diy(value):
    sku, dev = find_net(); c = _cache()
    # use exactly the capability type/instance the API advertised for DIY scenes
    # (the H6811 reports type dynamic_scene, instance diyScene)
    body = {"requestId": str(uuid.uuid4()), "payload": {"sku": sku, "device": dev,
            "capability": {"type": c.get("diy_type", "devices.capabilities.dynamic_scene"),
                           "instance": c.get("diy_instance", "diyScene"), "value": value}}}
    return _call("POST", "/device/control", body)


def main():
    a = sys.argv[1:]
    if not a or a[0] == "devices":
        print(find_net(refresh=True), _cache().get("name"))
    elif a[0] == "scenes":
        for n, v in sorted(diy_scenes(refresh=True).items()):
            print(f"{n:40s} {v}")
    elif a[0] == "set":
        v = value_by_name(a[1]) or scene_value(a[1]); print("value", v); print(set_diy(v) if v is not None else "no DIY scene named " + a[1])
    elif a[0] == "check":
        import json as _j
        names = {_norm(n) for n in diy_scenes(refresh=True)}
        m = _j.load(open(os.path.join(DATA, "upload_names.json")))
        for show, mp in m.items():
            need = sorted({_norm(v) for v in mp.values()} - names, key=lambda x: int(''.join(ch for ch in x if ch.isdigit())))
            print(f"{show:11s} {len(mp) - len(need)}/{len(mp)} uploaded" + (f"   missing: {' '.join(need)}" if need else "   OK"))
    elif a[0] == "latency":
        warm()
        for code in (a[1:] * 2)[:4]:
            v = value_by_name(code) or scene_value(code); t = time.time(); r = set_diy(v)
            print(f"{code}: {1000 * (time.time() - t):.0f} ms  -> {r.get('code', r)}"); time.sleep(3)


if __name__ == "__main__":
    main()
