#!/usr/bin/env python3
"""Remove the white background from a Gemini-generated cat image via
edge-seeded flood fill, then autocrop to the subject. The bold dark
outline keeps interior whites (chest, paws) intact."""
import sys
from PIL import Image, ImageDraw

src = sys.argv[1]
dst = sys.argv[2]
thresh = int(sys.argv[3]) if len(sys.argv) > 3 else 60

im = Image.open(src).convert("RGB")
w, h = im.size
SENT = (255, 0, 255)  # magenta sentinel, absent from artwork

# Seed flood fill from many border points so the whole background region
# (which is contiguous around the character) is converted to the sentinel.
seeds = []
step = max(1, w // 20)
for x in range(0, w, step):
    seeds.append((x, 0)); seeds.append((x, h - 1))
step = max(1, h // 20)
for y in range(0, h, step):
    seeds.append((0, y)); seeds.append((w - 1, y))

for s in seeds:
    px = im.getpixel(s)
    # only seed if this border pixel is near-white background
    if px[0] > 230 and px[1] > 230 and px[2] > 230:
        ImageDraw.floodfill(im, s, SENT, thresh=thresh)

# Build alpha: sentinel -> transparent, everything else opaque.
rgba = im.convert("RGBA")
datas = rgba.getdata()
out = []
for r, g, b, a in datas:
    if (r, g, b) == SENT:
        out.append((0, 0, 0, 0))
    else:
        out.append((r, g, b, 255))
rgba.putdata(out)

# Autocrop to non-transparent bounding box.
bbox = rgba.getbbox()
if bbox:
    rgba = rgba.crop(bbox)

rgba.save(dst)
print(f"{dst}  size={rgba.size}")
