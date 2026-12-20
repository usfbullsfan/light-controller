"""Local, per-machine settings (not tracked by git).
data/device.json remembers the net's IP; data/device.default.json ships a default."""
import json, os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")
LOCAL = os.path.join(DATA, "device.json")
DEFAULT = os.path.join(DATA, "device.default.json")


def _read(p):
    try:
        return json.load(open(p))
    except Exception:
        return {}


def resolve_ip(cli_ip=None):
    """Use --ip if given (and remember it); otherwise the last used IP, then the shipped default."""
    if cli_ip:
        cfg = _read(LOCAL); cfg["ip"] = cli_ip
        json.dump(cfg, open(LOCAL, "w"), indent=2)
        return cli_ip
    ip = _read(LOCAL).get("ip") or _read(DEFAULT).get("ip")
    if not ip:
        raise SystemExit("No net IP known yet. Run once with --ip <address>.")
    return ip
