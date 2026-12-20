"""Turn a 40x12 frame into what the device accepts, based on data/layout.json from probe.py.

layout.json keys used:
  max_colors : how many colour slots the net renders faithfully (from probe step 2)
  size16     : whether the 16-bit size header was needed
  order      : how slots map onto the 40x12 grid; one of
                 "columns_lr_bt"  columns left->right, each bottom->top
                 "columns_lr_tb"  columns left->right, each top->bottom
                 "rows_tb_lr"     rows top->bottom, each left->right
                 "serpentine_cols" / "serpentine_rows"  zigzag variants
               (set this by hand from probe step 3's note; default columns_lr_bt)
If max_colors < 480 the grid is downsampled: each slot shows the average of its block of pixels.
"""
from netshow.govee_lan import Govee
from netshow.config import resolve_ip

W, H = 40, 12


def slot_cells(order, n):
    """Return, for each slot, the list of (x,y) grid cells it covers."""
    cells = []
    if order.startswith("rows") or order == "serpentine_rows":
        for y in range(H):
            xs = range(W) if (order != "serpentine_rows" or y % 2 == 0) else range(W - 1, -1, -1)
            cells += [(x, y) for x in xs]
    else:
        for x in range(W):
            bt = order in ("columns_lr_bt",) or (order == "serpentine_cols" and x % 2 == 0)
            ys = range(H - 1, -1, -1) if bt else range(H)
            cells += [(x, y) for y in ys]
    per = len(cells) / n
    return [cells[int(i * per):int((i + 1) * per)] or [cells[int(i * per)]] for i in range(n)]


class Sender:
    def __init__(self, layout):
        self.g = Govee(layout.get("ip") or resolve_ip())
        self.n = int(layout.get("max_colors") or 40)
        self.size16 = bool(layout.get("size16"))
        self.map = slot_cells(layout.get("order", "columns_lr_bt"), self.n)

    def begin(self):
        self.g.wake(); self.g.keepalive()
        self.g.on(True); self.g.brightness(100); self.g.stream(True)

    def send(self, frame):
        cols = []
        for cells in self.map:
            r = sum(frame[y][x][0] for x, y in cells) // len(cells)
            g = sum(frame[y][x][1] for x, y in cells) // len(cells)
            b = sum(frame[y][x][2] for x, y in cells) // len(cells)
            cols.append((r, g, b))
        self.g.frame(cols, size16=self.size16)

    def end(self):
        self.g.stream(False); self.g.stop_keepalive()


class NullSender:
    """For testing without hardware: renders nothing."""
    def begin(self): pass
    def send(self, frame): pass
    def end(self): pass
