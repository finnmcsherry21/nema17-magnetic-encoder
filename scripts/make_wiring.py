#!/usr/bin/env python3
"""docs/wiring_to_mcu.png: photo-based wiring, encoder PCB (3D render) to ESP32 DevKit V1 photo."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = "/workspace/nema17-magnetic-encoder"
pcb = Image.open(f"{ROOT}/tmp/pcb_render_top.png").convert("RGBA")
a = np.array(pcb).astype(int)
# make near-transparent background fully transparent
al = a[:, :, 3]
a[:, :, 3] = np.where(al < 60, 0, al)
pcb = Image.fromarray(a.astype(np.uint8))
g = (a[:, :, 1] > a[:, :, 0] + 15) & (a[:, :, 1] > a[:, :, 2] + 5) & (al > 200)
ys, xs = np.where(g)
cx = (xs.min() + xs.max()) / 2; cy = (ys.min() + ys.max()) / 2; s = (xs.max() - xs.min()) / 42.0
# crop board
pcb = pcb.crop((int(xs.min()) - 4, int(ys.min()) - 4, int(xs.max()) + 5, int(ys.max()) + 5))
# rotate 90 deg CCW? we want connector (bottom, +y) to face DOWN: no rotation needed
scale = 0.62
pcb_s = pcb.resize((int(pcb.width * scale), int(pcb.height * scale)), Image.LANCZOS)

esp = Image.open("/workspace/desktop-3d-scanner/scripts/board_photos/esp32_level.png").convert("RGB")
esp_scale = 0.72
esp_s = esp.resize((int(esp.width * esp_scale), int(esp.height * esp_scale)), Image.LANCZOS)

W, H = 2000, 2700
canvas = Image.new("RGB", (W, H), "#f4f6f8")
# encoder at top, centered
ex = W // 2 - pcb_s.width // 2
ey = 210
canvas.paste(pcb_s, (ex, ey), pcb_s)
# esp below
sx = W // 2 - esp_s.width // 2
sy = ey + pcb_s.height + 500
canvas.paste(esp_s, (sx, sy))

def pcb_pt(x, y):
    # board coords relative center -> canvas
    px = (cx + x * s) - (xs.min() - 4)
    py = (cy + y * s) - (ys.min() - 4)
    return (ex + px * scale, ey + py * scale)

def esp_pt(x, y):
    return (sx + x * esp_scale, sy + y * esp_scale)

d = ImageDraw.Draw(canvas)
def font(sz, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, sz)

# pads: use J2 solder pads (same nets as JST pins, in line with the side cable)
src = {
    "VCC": pcb_pt(-3.81, 8.0),
    "GND": pcb_pt(-1.27, 8.0),
    "SDA": pcb_pt(1.27, 8.0),
    "SCL": pcb_pt(3.81, 8.0),
}
dst = {
    "VCC": esp_pt(1152, 90),   # 3V3 pin (far right on top row)
    "GND": esp_pt(1082, 90),   # GND pin (2nd from right on top row)
    "SDA": esp_pt(455, 90),    # D21 / GPIO21 (5th from left on top row)
    "SCL": esp_pt(240, 90),    # D22 / GPIO22 (2nd from left on top row)
}
col = {"VCC": "#e02020", "GND": "#111111", "SDA": "#1f6fe0", "SCL": "#f0b400"}
label = {"VCC": "VCC → 3V3", "GND": "GND → GND", "SDA": "SDA → GPIO21", "SCL": "SCL → GPIO22"}

board_bottom = ey + pcb_s.height
# lanes between boards, nested: outer wires use lower lanes? 
# VCC is leftmost source and leftmost dest. Use separate horizontal lanes.
lane = {"VCC": board_bottom + 120, "GND": board_bottom + 210, "SDA": board_bottom + 300, "SCL": board_bottom + 390}
# Check order: sources left->right VCC GND SDA SCL. If VCC lane is lowest, its vertical drop crosses nothing?
# Horizontal segments at different y never overlap. Vertical segments are at different x. OK.

for net in ("VCC", "GND", "SDA", "SCL"):
    x0, y0 = src[net]
    x1, y1 = dst[net]
    yl = lane[net]
    pts = [(x0, y0), (x0, yl), (x1, yl), (x1, y1)]
    d.line(pts, fill=col[net], width=10, joint="curve")
    for (px, py) in ((x0, y0), (x1, y1)):
        d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=col[net], outline="white", width=3)
    # label on horizontal lane
    tx = (x0 + x1) / 2
    d.text((tx, yl - 12), label[net], fill=col[net], font=font(30, True), anchor="mb",
           stroke_width=4, stroke_fill="#f4f6f8")

d.text((W // 2, 55), "NEMA 17 encoder PCB → ESP32 DevKit V1 wiring", fill="#111", font=font(52, True), anchor="mm")
d.text((W // 2, 118), "Real ESP32 DevKit V1 photo + 3D render of the encoder PCB. 3.3 V supply, SJ_3V3 left bridged.", fill="#333", font=font(28), anchor="mm")
d.text((ex + pcb_s.width // 2, ey - 14), "Encoder PCB (outer face) — wires leave the side connector / solder pads", fill="#111", font=font(28, True), anchor="mb")
d.text((sx + esp_s.width // 2, sy + esp_s.height + 20), "ESP32 DevKit V1", fill="#111", font=font(28, True), anchor="mt")

notes = [
    "Use the JST-PH 4-pin side cable, or solder 4 wires to the labeled pads (VCC, GND, SDA, SCL). Pin 1 is marked with a dot.",
    "Power from ESP32 3V3 only. Do not feed 5 V while SJ_3V3 is bridged. ESP32 pins are not 5 V tolerant.",
    "I2C address 0x36. Pull-ups are on the PCB (SJ_PU bridged). Default I2C pins: SDA = GPIO21, SCL = GPIO22.",
]
yy = sy + esp_s.height + 80
d.rounded_rectangle([80, yy, W - 80, yy + 150], radius=14, fill="white", outline="#ccd3da", width=2)
for i, n in enumerate(notes):
    d.text((110, yy + 20 + i * 42), n, fill="#222", font=font(26))
canvas = canvas.crop((0, 0, W, min(H, yy + 180)))
canvas.save(f"{ROOT}/docs/wiring_to_mcu.png")
print(canvas.size, src, dst)
