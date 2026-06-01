#!/usr/bin/env python3
"""Assemble Coco's spritesheet with a distinct pose per petdex state row."""
import math, os
from PIL import Image

WORK = os.path.expanduser("~/Desktop/coco形象/_work")
FRAME_W, FRAME_H = 192, 208
COLS, ROWS = 8, 9

def load(n): return Image.open(os.path.join(WORK, f"{n}_cut.png")).convert("RGBA")
def fit(img, mw, mh):
    s = min(mw / img.width, mh / img.height)
    return img.resize((max(1, round(img.width*s)), max(1, round(img.height*s))), Image.LANCZOS)

poses = {
    "sleep":  fit(load("sleep"),  184, 150),
    "walk":   fit(load("walk"),   186, 150),
    "hurray": fit(load("hurray"), 150, 196),
    "jump":   fit(load("jump"),   150, 192),
    "sad":    fit(load("sad"),    176, 192),
    "wait":   fit(load("wait"),   168, 198),
    "work":   fit(load("work"),   188, 176),
    "review": fit(load("review"), 162, 196),
}

def frame(img, *, squash=0.0, dx=0, dy=0, mirror=False):
    work = img.transpose(Image.FLIP_LEFT_RIGHT) if mirror else img
    sy = 1.0 - squash; sx = 1.0 + squash*0.45
    w = max(1, round(work.width*sx)); h = max(1, round(work.height*sy))
    body = work.resize((w, h), Image.LANCZOS)
    fr = Image.new("RGBA", (FRAME_W, FRAME_H), (0,0,0,0))
    fr.alpha_composite(body, ((FRAME_W-w)//2 + dx, (FRAME_H-9) - h + dy))
    return fr

def breathe(img, n, amp=0.05, mirror=False):
    return [frame(img, squash=amp*(1-math.cos(2*math.pi*i/n))/2, mirror=mirror) for i in range(n)]
def hop(img, n, height=14):
    out=[]
    for i in range(n):
        ph = math.sin(math.pi*i/(n-1)) if n>1 else 0
        out.append(frame(img, dy=-round(height*ph), squash=0.03*(1-ph)))
    return out
def walkcycle(img, n, mirror=False, sway=3, bob=4):
    out=[]
    for i in range(n):
        ph = 2*math.pi*i/n
        out.append(frame(img, mirror=mirror, dx=round(sway*math.sin(ph)), dy=-round(bob*abs(math.sin(ph)))))
    return out

rows = {
    0: breathe(poses["sleep"], 6, amp=0.05),         # idle -> sleep
    1: walkcycle(poses["walk"], 8),                  # running-right
    2: walkcycle(poses["walk"], 8, mirror=True),     # running-left
    3: [frame(poses["hurray"], dy=-round(7*(1-math.cos(2*math.pi*i/4))/2)) for i in range(4)],  # waving -> celebrate
    4: hop(poses["jump"], 5, height=16),             # jumping
    5: breathe(poses["sad"], 8, amp=0.03),           # failed -> sad
    6: breathe(poses["wait"], 6, amp=0.035),         # waiting -> curious
    7: breathe(poses["work"], 6, amp=0.04),          # running -> working
    8: breathe(poses["review"], 6, amp=0.035),       # review -> reading
}

sheet = Image.new("RGBA", (FRAME_W*COLS, FRAME_H*ROWS), (0,0,0,0))
for r in range(ROWS):
    frames = rows[r]
    for c in range(COLS):
        sheet.alpha_composite(frames[c] if c < len(frames) else frames[-1], (c*FRAME_W, r*FRAME_H))

for d in [os.path.expanduser("~/.codex/pets/coco"), os.path.expanduser("~/.petdex/pets/coco")]:
    sheet.save(os.path.join(d, "spritesheet.png"))
print("saved spritesheet ->", sheet.size, "to both pet dirs")

# full preview (scaled) to eyeball every row
prev = sheet.copy(); prev.thumbnail((768, 936))
prev.convert("RGB").save(os.path.join(WORK, "sheet_v2_preview.png"))
print("preview saved")
