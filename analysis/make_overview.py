# Combine the individual chart PNGs into a single overview image.
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = os.path.join(ROOT, "charts")

# Order of charts in the grid (2 columns)
order = ["donut.png", "dept.png", "role.png", "age.png",
         "overtime.png", "tenure.png", "income.png"]

imgs = [Image.open(os.path.join(CH, f)).convert("RGB") for f in order]

# Normalize every panel to the same width, keep aspect ratio
PANEL_W = 700
def fit(im):
    w, h = im.size
    nh = int(h * PANEL_W / w)
    return im.resize((PANEL_W, nh), Image.LANCZOS)
imgs = [fit(im) for im in imgs]

cols = 2
rows = (len(imgs) + cols - 1) // cols
GAP = 24
TITLE_H = 90
PAD = 30

col_w = PANEL_W
# row heights = max panel height per row
row_h = []
for r in range(rows):
    panels = imgs[r*cols:(r+1)*cols]
    row_h.append(max(p.size[1] for p in panels))

canvas_w = PAD*2 + cols*col_w + (cols-1)*GAP
canvas_h = PAD*2 + TITLE_H + sum(row_h) + (rows-1)*GAP

canvas = Image.new("RGB", (canvas_w, canvas_h), "white")
draw = ImageDraw.Draw(canvas)

# Title
try:
    font = ImageFont.truetype("arialbd.ttf", 40)
    sub  = ImageFont.truetype("arial.ttf", 22)
except Exception:
    font = ImageFont.load_default(); sub = ImageFont.load_default()
title = "HR Attrition Dashboard — Key Charts"
draw.text((PAD, PAD), title, fill="#1F3B57", font=font)
draw.text((PAD, PAD+52), "Overall 16.1% attrition  |  Top drivers: overtime, early tenure, low income  |  Cost ~$12.05M",
          fill="#555555", font=sub)

# Place panels
y = PAD + TITLE_H
i = 0
for r in range(rows):
    x = PAD
    for c in range(cols):
        if i >= len(imgs): break
        canvas.paste(imgs[i], (x, y))
        x += col_w + GAP
        i += 1
    y += row_h[r] + GAP

out = os.path.join(CH, "dashboard overview.png")
canvas.save(out, "PNG")
print("Saved:", out, canvas.size)
