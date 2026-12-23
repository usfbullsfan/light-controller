"""Rough 'how it looks on the real net' preview: each LED is a soft glow that bleeds into its neighbours (the net
renders much chunkier than crisp dots). Use it to judge legibility before shipping scenes."""
import numpy as np, cv2
from PIL import Image

def sim(frame, scale=16, bleed=1.1, gain=2.2):
    a = np.array(frame, dtype=np.float32) / 255.0            # 12 x 40 x 3
    h, w, _ = a.shape
    big = np.zeros((h * scale, w * scale, 3), np.float32)
    r = max(2, int(scale * 0.45))
    for y in range(h):
        for x in range(w):
            c = a[y, x]
            if c.max() > 0:
                cv2.circle(big, (x * scale + scale // 2, y * scale + scale // 2), r, c.tolist(), -1, cv2.LINE_AA)
    glow = cv2.GaussianBlur(big, (0, 0), bleed * scale)
    out = np.clip(big * 0.6 + glow * gain, 0, 1)
    return Image.fromarray((out * 255).astype(np.uint8))
