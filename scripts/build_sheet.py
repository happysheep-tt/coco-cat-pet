#!/usr/bin/env python3
"""Build a petdex spritesheet from a single cut-out cat image.
Row 0 = 6-frame idle "breathing" loop (the only row the petdex desktop
floater plays). Sheet is 8 cols x 9 rows of 192x208 frames = 1536x1872."""
import math, os
from PIL import Image

PET_DIR = os.path.expanduser("~/.codex/pets/coco")

FRAME_W, FRAME_H = 192, 208
COLS, ROWS = 8, 9
SHEET_W, SHEET_H = FRAME_W * COLS, FRAME_H * ROWS  # 1536 x 1872

cut = Image.open("base_cut.png").convert("RGBA")

# Fit the character inside the frame with margins.
INNER_W, INNER_H = 176, 190
scale = min(INNER_W / cut.width, INNER_H / cut.height)
base_w = round(cut.width * scale)
base_h = round(cut.height * scale)
base = cut.resize((base_w, base_h), Image.LANCZOS)

BASELINE = FRAME_H - 9   # feet sit here, fixed across frames
AMP = 0.06               # breathing squash amplitude (~6%)

def make_frame(phase):
    """phase in [0,1]: 0 = tallest/relaxed, 1 = most squashed."""
    sy = 1.0 - AMP * phase
    sx = 1.0 + AMP * 0.45 * phase
    w = max(1, round(base_w * sx))
    h = max(1, round(base_h * sy))
    body = base.resize((w, h), Image.LANCZOS)
    frame = Image.new("RGBA", (FRAME_W, FRAME_H), (0, 0, 0, 0))
    x = (FRAME_W - w) // 2
    y = BASELINE - h
    frame.alpha_composite(body, (x, y))
    return frame

# Smooth loop over 6 frames: phase = (1-cos(2*pi*i/6))/2
frames = []
for i in range(6):
    phase = (1 - math.cos(2 * math.pi * i / 6)) / 2
    frames.append(make_frame(phase))

sheet = Image.new("RGBA", (SHEET_W, SHEET_H), (0, 0, 0, 0))
for col in range(COLS):
    f = frames[col] if col < 6 else frames[0]  # pad cols 6,7 with neutral
    sheet.alpha_composite(f, (col * FRAME_W, 0))

sheet.save(os.path.join(PET_DIR, "spritesheet.png"))
print("frames", base_w, "x", base_h, "-> sheet", sheet.size)

# also dump a preview strip of the 6 idle frames
strip = Image.new("RGBA", (FRAME_W * 6, FRAME_H), (240, 240, 240, 255))
for i, f in enumerate(frames):
    strip.alpha_composite(f, (i * FRAME_W, 0))
strip.convert("RGB").save("idle_strip.png")
sheet.save("sheet_preview.png")
