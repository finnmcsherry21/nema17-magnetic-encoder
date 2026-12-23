#!/usr/bin/env python3
"""docs/pcb_layout.png: top + bottom renders with dimension callouts."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PCB = ROOT / "PCB" / "nema17-encoder.kicad_pcb"
TMP = ROOT / "tmp"
DPI = 400

def render(layers, name, mirror=False):
    pdf = TMP / f"{name}.pdf"
    subprocess.run(["kicad-cli", "pcb", "export", "pdf", "--layers", layers, "--mode-single", "-o", str(pdf), str(PCB)],
                   check=True, capture_output=True)
    subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-singlefile", str(pdf), str(TMP / name)], check=True)
    im = Image.open(TMP / f"{name}.png").convert("RGB")
    s = DPI / 25.4
    # board outline spans 78.95..121.05 on the A4 page (drawing sheet present)
    c = im.crop((int(78.0 * s), int(78.0 * s), int(122.0 * s), int(122.0 * s)))
    if mirror:
        c = c.transpose(Image.FLIP_LEFT_RIGHT)
    return c, s

top, s = render("F.Cu,F.SilkS,F.Fab,F.Mask,Edge.Cuts", "lay_top")
bot, _ = render("B.Cu,B.SilkS,B.Mask,Edge.Cuts", "lay_bot", mirror=True)
W, H = top.size
pad_l, pad_b, gap, head = 150, 230, 120, 170
canvas = Image.new("RGB", (pad_l + W + gap + W + 60, head + H + pad_b), "white")
canvas.paste(top, (pad_l, head))
canvas.paste(bot, (pad_l + W + gap, head))
d = ImageDraw.Draw(canvas)
def font(sz, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, sz)
F1, F2, F3 = font(40, True), font(28), font(26)
d.text((pad_l, 25), "NEMA 17 rear magnetic encoder PCB — 42 × 42 mm, 1.6 mm FR4", fill="black", font=F1)
d.text((pad_l + W // 2, head - 40), "TOP (outer face)", fill="black", font=F1, anchor="mm")
d.text((pad_l + W + gap + W // 2, head - 40), "BOTTOM (motor side)", fill="black", font=F1, anchor="mm")

# board edges in top crop: crop starts at 78.0, board at 78.95 => offset
off = (78.95 - 78.0) * s
def bx(x_rel, origin_x):
    return origin_x + off + (x_rel + 21.0) * s
def by(y_rel):
    return head + off + (y_rel + 21.0) * s

def dim_h(x0, x1, y, text, color=(0, 0, 160)):
    d.line([(x0, y), (x1, y)], fill=color, width=3)
    for x in (x0, x1):
        d.line([(x, y - 14), (x, y + 14)], fill=color, width=3)
    d.text(((x0 + x1) / 2, y + 8), text, fill=color, font=F2, anchor="mt")

def dim_v(y0, y1, x, text, color=(0, 0, 160)):
    d.line([(x, y0), (x, y1)], fill=color, width=3)
    for y in (y0, y1):
        d.line([(x - 14, y), (x + 14, y)], fill=color, width=3)
    t = Image.new("RGBA", (400, 50), (255, 255, 255, 0))
    ImageDraw.Draw(t).text((200, 25), text, fill=color, font=F2, anchor="mm")
    t = t.rotate(90, expand=True)
    canvas.paste(t, (int(x - t.size[0] - 6), int((y0 + y1) / 2 - t.size[1] / 2)), t)

for ox in (pad_l, pad_l + W + gap):
    yb = head + H + 40
    dim_h(bx(-21, ox), bx(21, ox), yb, "42.0 mm")
    yb2 = head + H + 105
    dim_h(bx(-15.5, ox), bx(15.5, ox), yb2, "31.0 mm M3 hole spacing")
    for x in (-15.5, 15.5):
        d.line([(bx(x, ox), by(15.5) + 0), (bx(x, ox), yb2 + 6)], fill=(0, 0, 160), width=1)
dim_v(by(-21), by(21), pad_l - 70, "42.0 mm")
dim_v(by(-15.5), by(15.5), pad_l - 15, "31.0 mm")
# hole note
ox = pad_l
d.text((pad_l, head + H + 165), "4 × Ø3.2 mm mounting holes on the 31 × 31 mm NEMA 17 rear pattern, 6.0 mm copper keep-out around each hole", fill="black", font=F3)
canvas.save(ROOT / "docs" / "pcb_layout.png")
print(canvas.size)
