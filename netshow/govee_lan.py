"""Govee LAN control: documented JSON commands + the undocumented DreamView/"razer" stream.

Documented LAN API (UDP): scan via multicast 239.255.255.250:4001, devices reply to port 4002,
commands go to <device-ip>:4003 as JSON {"msg": {"cmd": ..., "data": {...}}}.

Razer stream (reverse engineered by OpenRGB / SignalRGB; NOT documented by Govee):
  JSON {"msg":{"cmd":"razer","data":{"pt":"<base64 of binary packet>"}}} to port 4003.
  Binary packet: BB 00 <size> <command> <data...> <xor-checksum of all previous bytes>
    enable : command B1, data [01]  -> BB 00 01 B1 01 0A  == base64 "uwABsQEK"
    disable: command B1, data [00]
    colors : command B0, data [gradient(0/1), count, R,G,B, R,G,B, ...]
  The device falls back to its normal effect if no colour packet arrives for about a minute.
  UNKNOWN for the H6811 (480 LEDs): count is one byte (max 255) and the second header byte
  may be a high size byte. probe.py tests these variants on the real device.
"""
import base64, json, socket, subprocess, threading, time

PORT_SCAN, PORT_REPLY, PORT_CMD = 4001, 4002, 4003
MCAST = "239.255.255.250"


def discover(timeout=3.0):
    """Return a list of {'ip','device','sku',...} dicts from the documented scan."""
    rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    rx.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    rx.bind(("", PORT_REPLY)); rx.settimeout(0.5)
    tx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    tx.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
    msg = json.dumps({"msg": {"cmd": "scan", "data": {"account_topic": "reserve"}}}).encode()
    tx.sendto(msg, (MCAST, PORT_SCAN))
    found, end = {}, time.time() + timeout
    while time.time() < end:
        try:
            data, addr = rx.recvfrom(4096)
        except socket.timeout:
            continue
        try:
            d = json.loads(data)["msg"]["data"]
            found[d.get("device", addr[0])] = d
        except Exception:
            pass
    rx.close(); tx.close()
    return list(found.values())


class Govee:
    def __init__(self, ip):
        self.ip = ip
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._ka_stop = None

    # The net sits on another VLAN behind the UniFi gateway. Its LAN path goes quiet (ARP aging /
    # Wi-Fi power-save) and UDP is silently dropped until something like a ping wakes it.
    # wake() primes the path; keepalive() keeps it warm while streaming.
    def _ping(self, count=1):
        try:
            subprocess.run(["ping", "-c", str(count), "-W", "1", self.ip], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileNotFoundError:  # no ping binary: a status query also exercises the path
            self.cmd("devStatus", {})

    def wake(self, count=2):
        self._ping(count)

    def keepalive(self, every=2.0):
        self.stop_keepalive()
        stop = threading.Event(); self._ka_stop = stop

        def run():
            while not stop.wait(every):
                self._ping(1)
        threading.Thread(target=run, daemon=True).start()

    def stop_keepalive(self):
        if self._ka_stop:
            self._ka_stop.set(); self._ka_stop = None

    def cmd(self, cmd, data):
        self.sock.sendto(json.dumps({"msg": {"cmd": cmd, "data": data}}).encode(), (self.ip, PORT_CMD))

    # documented commands
    def on(self, value=True): self.cmd("turn", {"value": 1 if value else 0})
    def brightness(self, pct): self.cmd("brightness", {"value": int(pct)})
    def color(self, r, g, b): self.cmd("colorwc", {"color": {"r": r, "g": g, "b": b}, "colorTemInKelvin": 0})

    def status(self, timeout=2.0):
        rx = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        rx.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        rx.bind(("", PORT_REPLY)); rx.settimeout(timeout)
        self.cmd("devStatus", {})
        try:
            return json.loads(rx.recvfrom(4096)[0])
        except socket.timeout:
            return None
        finally:
            rx.close()

    # razer stream
    @staticmethod
    def packet(command, data, size16=False, hdr=None):
        n = len(data)
        head = [0xBB, (n >> 8) & 0xFF, n & 0xFF] if size16 else [0xBB, 0x00, n & 0xFF]
        if hdr is not None:  # experimental: force the 2nd header byte (zone/half selector?)
            head[1] = hdr & 0xFF
        body = head + [command] + list(data)
        x = 0
        for b in body:
            x ^= b
        return bytes(body + [x])

    def _razer(self, pkt):
        self.cmd("razer", {"pt": base64.b64encode(pkt).decode()})

    def stream(self, enable=True):
        self._razer(self.packet(0xB1, [1 if enable else 0]))

    def frame(self, colors, gradient=False, size16=False, hdr=None):
        """colors: list of (r,g,b). Sends one razer colour packet."""
        data = [1 if gradient else 0, len(colors) & 0xFF]  # count is one byte; >255 wraps (size16 tests only)
        for r, g, b in colors:
            data += [r & 0xFF, g & 0xFF, b & 0xFF]
        self._razer(self.packet(0xB0, data, size16=size16, hdr=hdr))


assert base64.b64encode(Govee.packet(0xB1, [1])).decode() == "uwABsQEK"
