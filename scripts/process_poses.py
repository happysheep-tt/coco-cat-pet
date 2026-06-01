#!/usr/bin/env python3
"""Cut out each new Coco pose. Crops the 3-in-1 sheet into walk/jump/work,
removes white bg, and keeps the N largest opaque components (drops label
text + jump confetti, but keeps the wait '?' and the work laptop)."""
import os
from collections import deque
import numpy as np
from PIL import Image, ImageDraw

SRC = os.path.expanduser("~/Desktop/coco形象")
WORK = os.path.join(SRC, "_work")

def cutout(img, keep_top=1, thresh=60):
    im = img.convert("RGB")
    w, h = im.size
    SENT = (255, 0, 255)
    seeds = []
    sx = max(1, w // 24); sy = max(1, h // 24)
    for x in range(0, w, sx):
        seeds += [(x, 0), (x, h - 1)]
    for y in range(0, h, sy):
        seeds += [(0, y), (w - 1, y)]
    for s in seeds:
        px = im.getpixel(s)
        if px[0] > 230 and px[1] > 230 and px[2] > 230:
            ImageDraw.floodfill(im, s, SENT, thresh=thresh)
    arr = np.asarray(im)
    opaque = ~np.all(arr == np.array(SENT), axis=-1)

    sw = 220
    sh = max(1, round(sw * h / w))
    small = np.asarray(Image.fromarray(opaque).resize((sw, sh), Image.NEAREST))
    lbl = np.zeros(small.shape, dtype=np.int32)
    cur = 0; sizes = {}
    H, W = small.shape
    for yy in range(H):
        for xx in range(W):
            if small[yy, xx] and lbl[yy, xx] == 0:
                cur += 1; cnt = 0
                q = deque([(yy, xx)]); lbl[yy, xx] = cur
                while q:
                    cy, cx = q.popleft(); cnt += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < H and 0 <= nx < W and small[ny, nx] and lbl[ny, nx] == 0:
                                lbl[ny, nx] = cur; q.append((ny, nx))
                sizes[cur] = cnt
    keep_ids = [k for k, _ in sorted(sizes.items(), key=lambda kv: kv[1], reverse=True)[:keep_top]]
    keep_small = np.isin(lbl, keep_ids).astype(np.uint8) * 255
    keep_full = np.asarray(Image.fromarray(keep_small).resize((w, h), Image.NEAREST)) > 127
    opaque = opaque & keep_full

    rgba = np.dstack([arr, np.where(opaque, 255, 0).astype(np.uint8)]).astype(np.uint8)
    out = Image.fromarray(rgba)
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out

combo = Image.open(os.path.join(SRC, "coco-walk-jump-work.jpeg"))
# crop boxes (left, upper, right, lower) — exclude labels & neighbouring poses
crops = {
    "walk": (40, 90, 560, 485),
    "jump": (560, 55, 1010, 492),
    "work": (250, 545, 775, 950),
}
jobs = [
    ("walk",   combo.crop(crops["walk"]), 1),
    ("jump",   combo.crop(crops["jump"]), 1),   # drop confetti
    ("work",   combo.crop(crops["work"]), 2),   # keep cat + laptop
    ("review", Image.open(os.path.join(SRC, "coco-review.jpeg")), 1),
    ("sad",    Image.open(os.path.join(SRC, "coco-sad.jpeg")), 1),
    ("wait",   Image.open(os.path.join(SRC, "coco-wait.jpeg")).crop((0, 0, 1024, 950)), 2),  # crop label, keep cat + "?"
]
for name, img, kt in jobs:
    c = cutout(img, keep_top=kt)
    c.save(os.path.join(WORK, f"{name}_cut.png"))
    print(f"{name}: {c.size}  (keep_top={kt})")
