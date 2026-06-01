#!/usr/bin/env python3
"""Build the full Coco spritesheet keyed to petdex-desktop's state->row map:
  row0 idle    -> SLEEP   (resting when not working)
  row1 run-rt  -> awake base (bob)
  row2 run-lf  -> awake base mirrored (bob)
  row3 waving  -> CELEBRATE (hurray)  <- fires on task completion (Stop hook)
  row4 jumping -> awake base hop
  row5 failed  -> awake base
  row6 waiting -> awake base breathe
  row7 running -> awake base bob
  row8 review  -> awake base breathe
8 cols x 9 rows of 192x208 -> 1536x1872.
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw

SRC = os.path.expanduser("~/Desktop/coco形象")
FRAME_W, FRAME_H = 192, 208
COLS, ROWS = 8, 9

def cutout(path, thresh=60):
    """Flood-fill white bg -> transparent, then keep only the largest opaque
    connected component (drops confetti / stray specks)."""
    im = Image.open(path).convert("RGB")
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
    bg = np.all(arr == np.array(SENT), axis=-1)
    opaque = ~bg

    # largest connected component on a downscaled mask (fast, robust)
    small = np.asarray(Image.fromarray(opaque).resize((200, max(1, round(200 * h / w))), Image.NEAREST))
    lbl = np.zeros(small.shape, dtype=np.int32)
    cur = 0; sizes = {}
    from collections import deque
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
    if sizes:
        keep = max(sizes, key=sizes.get)
        keep_small = (lbl == keep).astype(np.uint8) * 255
        keep_full = np.asarray(Image.fromarray(keep_small).resize((w, h), Image.NEAREST)) > 127
        opaque = opaque & keep_full

    rgba = np.dstack([arr, np.where(opaque, 255, 0).astype(np.uint8)])
    out = Image.fromarray(rgba, "RGBA")
    bbox = out.getbbox()
    return out.crop(bbox) if bbox else out

print("cutting out...")
base = cutout(os.path.join(SRC, "coco_base.jpeg"))
sleep = cutout(os.path.join(SRC, "coco_sleep.jpeg"))
hurray = cutout(os.path.join(SRC, "coco——hurray.jpeg"))
for nm, im in [("base", base), ("sleep", sleep), ("hurray", hurray)]:
    im.save(os.path.join(SRC, "_work", f"{nm}_cut.png"))
    print(" ", nm, im.size)

def fit(img, max_w, max_h):
    s = min(max_w / img.width, max_h / img.height)
    return img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)

def frame_from(img, *, squash=0.0, dx=0, dy=0, mirror=False, baseline=None):
    """Place img into a 192x208 frame, bottom-anchored, with optional squash
    (vertical), pixel offset, and horizontal mirror."""
    work = img.transpose(Image.FLIP_LEFT_RIGHT) if mirror else img
    sy = 1.0 - squash
    sx = 1.0 + squash * 0.45
    w = max(1, round(work.width * sx)); h = max(1, round(work.height * sy))
    body = work.resize((w, h), Image.LANCZOS)
    fr = Image.new("RGBA", (FRAME_W, FRAME_H), (0, 0, 0, 0))
    base_y = (FRAME_H - 9) if baseline is None else baseline
    x = (FRAME_W - w) // 2 + dx
    y = base_y - h + dy
    fr.alpha_composite(body, (x, y))
    return fr

# Pre-fit each pose to sensible inner boxes.
base_f = fit(base, 176, 190)      # sitting, near-square
sleep_f = fit(sleep, 184, 150)    # lying, wide & short
hurray_f = fit(hurray, 150, 196)  # standing arms up, tall

def breathe(img, n, amp=0.06, mirror=False):
    out = []
    for i in range(n):
        ph = (1 - math.cos(2 * math.pi * i / n)) / 2
        out.append(frame_from(img, squash=amp * ph, mirror=mirror))
    return out

def hop(img, n, height=12):
    out = []
    for i in range(n):
        ph = math.sin(math.pi * i / (n - 1)) if n > 1 else 0  # up then down
        out.append(frame_from(img, dy=-round(height * ph), squash=0.03 * (1 - ph)))
    return out

def shake(img, n, amp=4):
    out = []
    for i in range(n):
        out.append(frame_from(img, dx=round(amp * math.sin(2 * math.pi * i / n))))
    return out

# Build each row's frame list (full 8 cols; loop/pad as needed).
rows = {
    0: breathe(sleep_f, 6, amp=0.05),                 # idle -> sleep
    1: breathe(base_f, 8, amp=0.05),                  # running-right
    2: breathe(base_f, 8, amp=0.05, mirror=True),     # running-left
    3: [frame_from(hurray_f, dy=-round(6*((1-math.cos(2*math.pi*i/4))/2))) for i in range(4)],  # waving -> celebrate
    4: hop(base_f, 5, height=14),                     # jumping
    5: shake(base_f, 8, amp=3),                       # failed
    6: breathe(base_f, 6, amp=0.06),                  # waiting
    7: breathe(base_f, 6, amp=0.05),                  # running
    8: breathe(base_f, 6, amp=0.05),                  # review
}

sheet = Image.new("RGBA", (FRAME_W * COLS, FRAME_H * ROWS), (0, 0, 0, 0))
for r in range(ROWS):
    frames = rows.get(r, [])
    if not frames:
        continue
    for c in range(COLS):
        f = frames[c] if c < len(frames) else frames[-1]
        sheet.alpha_composite(f, (c * FRAME_W, r * FRAME_H))

PET = os.path.expanduser("~/.codex/pets/coco/spritesheet.png")
sheet.save(PET)
print("sheet ->", sheet.size, "saved", PET)

# previews
for r, name in [(0, "row0_sleep"), (3, "row3_celebrate"), (4, "row4_jump")]:
    frames = rows[r]
    strip = Image.new("RGBA", (FRAME_W * len(frames), FRAME_H), (235, 235, 235, 255))
    for i, f in enumerate(frames):
        strip.alpha_composite(f, (i * FRAME_W, 0))
    strip.convert("RGB").save(os.path.join(SRC, "_work", f"preview_{name}.png"))
print("done")
