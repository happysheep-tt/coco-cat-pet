#!/usr/bin/env python3
"""v3 mapping — default/idle = awake BASE (so thinking/resting looks awake);
tool execution (running) = TYPING; reads = reviewing.

row0 idle    -> base sitting   (default: thinking / between actions / resting)
row1 run-rt  -> work/typing    (tool executing; sidecar routes "running" here)
row2 run-lf  -> work/typing    (mirrored)
row3 waving  -> celebrate
row4 jumping -> jump           (you sent a message)
row5 failed  -> sad            (error)
row6 waiting -> curious wait   (needs your input)
row7 running -> base (filler; unreachable via sidecar)
row8 review  -> reading        (Read/Grep/Glob)
"""
import math, os
from PIL import Image

WORK = os.path.expanduser("~/Desktop/coco形象/_work")
FRAME_W, FRAME_H = 192, 208
COLS, ROWS = 8, 9

def load(n): return Image.open(os.path.join(WORK, f"{n}_cut.png")).convert("RGBA")
def fit(img, mw, mh):
    s = min(mw/img.width, mh/img.height)
    return img.resize((max(1, round(img.width*s)), max(1, round(img.height*s))), Image.LANCZOS)

P = {
    "base":   fit(load("base"),   176, 190),
    "work":   fit(load("work"),   188, 176),
    "hurray": fit(load("hurray"), 150, 196),
    "jump":   fit(load("jump"),   150, 192),
    "sad":    fit(load("sad"),    176, 192),
    "wait":   fit(load("wait"),   168, 198),
    "review": fit(load("review"), 162, 196),
}

def frame(img, *, squash=0.0, dx=0, dy=0, mirror=False):
    w0 = img.transpose(Image.FLIP_LEFT_RIGHT) if mirror else img
    sy = 1.0-squash; sx = 1.0+squash*0.45
    w = max(1, round(w0.width*sx)); h = max(1, round(w0.height*sy))
    body = w0.resize((w, h), Image.LANCZOS)
    fr = Image.new("RGBA", (FRAME_W, FRAME_H), (0,0,0,0))
    fr.alpha_composite(body, ((FRAME_W-w)//2 + dx, (FRAME_H-9) - h + dy))
    return fr

def breathe(img, n, amp=0.05, mirror=False):
    return [frame(img, squash=amp*(1-math.cos(2*math.pi*i/n))/2, mirror=mirror) for i in range(n)]
def hop(img, n, height=16):
    out=[]
    for i in range(n):
        ph = math.sin(math.pi*i/(n-1)) if n>1 else 0
        out.append(frame(img, dy=-round(height*ph), squash=0.03*(1-ph)))
    return out
def type_anim(img, n, mirror=False):
    # subtle "typing": tiny vertical jitter so the paws look busy
    out=[]
    for i in range(n):
        dy = -1 if i % 2 == 0 else 0
        out.append(frame(img, squash=0.02*(i % 2), dy=dy, mirror=mirror))
    return out

rows = {
    0: breathe(P["base"], 6, amp=0.045),             # idle -> base (default/thinking)
    1: type_anim(P["work"], 8),                      # running -> typing
    2: type_anim(P["work"], 8, mirror=True),         # running (alt) -> typing
    3: [frame(P["hurray"], dy=-round(7*(1-math.cos(2*math.pi*i/4))/2)) for i in range(4)],  # celebrate
    4: hop(P["jump"], 5, height=16),                 # jumping
    5: breathe(P["sad"], 8, amp=0.03),               # failed -> sad
    6: breathe(P["wait"], 6, amp=0.035),             # waiting -> curious
    7: breathe(P["base"], 6, amp=0.045),             # running(dead) -> base filler
    8: breathe(P["review"], 6, amp=0.035),           # review -> reading
}

sheet = Image.new("RGBA", (FRAME_W*COLS, FRAME_H*ROWS), (0,0,0,0))
for r in range(ROWS):
    fr = rows[r]
    for c in range(COLS):
        sheet.alpha_composite(fr[c] if c < len(fr) else fr[-1], (c*FRAME_W, r*FRAME_H))

for d in ["~/.codex/pets/coco", "~/.petdex/pets/coco"]:
    sheet.save(os.path.join(os.path.expanduser(d), "spritesheet.png"))
print("v3 sheet saved ->", sheet.size)
