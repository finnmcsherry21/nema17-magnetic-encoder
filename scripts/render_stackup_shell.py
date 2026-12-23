#!/usr/bin/env python3
"""docs/assembly_stackup.png and CAD/Assembly_Exploded.png, with the PLA protective shell."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_stackup as rs
import generate_cad as g
import generate_shell as sh
from build123d import *
import matplotlib.pyplot as plt

ROOT = g.ROOT
rs.COL["P_NEMA17_Encoder_Shell"] = (0.95, 0.55, 0.12)
rs.COL["JST_PHR-4_plug"] = (0.93, 0.93, 0.90)

T = g.PCB_T
ZH = T + sh.SHELL_H - sh.CB_DEPTH          # screw head seat (counterbore floor)
L_BARE = None

def screws(z_head, length, explode=0.0):
    return [("M3_socket_screw", Pos(sx * 15.5, sy * 15.5, explode) * g.screw(z_head, length))
            for sx in (-1, 1) for sy in (-1, 1)]

def assembled():
    out = [("NEMA17_motor_rear", g.motor()), ("PCB_NEMA17_Encoder", g.pcb()),
           ("U1_AS5600", Pos(0, 0, T) * g.ic()), ("J1_JST_PH_4P", Pos(0, 0, T) * g.jst()),
           ("JST_PHR-4_plug", Pos(0, 0, T) * sh.plug()),
           ("Magnet_6x2.5_diametric", g.magnet(-1.0)),
           ("P_NEMA17_Encoder_Shell", Pos(0, 0, T) * sh.shell_part())]
    return out + screws(ZH, ZH + 5.7)

# ---------- stackup ----------
fig = plt.figure(figsize=(16, 9.5), dpi=150, facecolor="white")
fig.suptitle("NEMA 17 rear magnetic encoder — mounting stack-up with PLA protective shell", fontsize=20, fontweight="bold", y=0.97)

ax1 = fig.add_axes([0.0, 0.04, 0.42, 0.84])
rs.draw(ax1, assembled(), 28, -60)
ax1.set_title("Assembled on a recessed-shaft NEMA 17\nPCB on the rear face, PLA shell over it, both held by\nthe same 4 × M3 bolts; plug enters the side cutout", fontsize=12)

ax2 = fig.add_axes([0.43, 0.04, 0.56, 0.84])
def keep_connector_side(shape):
    bb = shape.bounding_box()
    box = Pos(0, 0, bb.min.Z - 1) * Box(120, 120, bb.max.Z - bb.min.Z + 2, align=(Align.CENTER, Align.MAX, Align.MIN))
    r = shape & box
    return r if r.solids() or r.faces() else None
rs.draw(ax2, assembled(), 0, -90, clip=keep_connector_side)
ax2.set_xlim(-34, 36)
ax2.set_ylim(-26, 20)
ann = lambda *a, **k: None
def ann(text, xy, xytext, color="black"):
    ax2.annotate(text, xy=xy, xytext=xytext, fontsize=10.5, color=color, ha="left" if xytext[0] > 0 else "right",
                 arrowprops=dict(arrowstyle="->", color=color, lw=1.4),
                 bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=color, lw=0.8))
ann("PLA shell roof 1.8 mm\n(pocket ceiling 0.6 mm above JST)", (6, 8.6), (3, 17.5), "#b35c00")
ann("M3 heads sit in Ø6.2 × 3.2 mm\ncounterbores at the 4 corners", (18, 9.5), (13, 13.5))
ann("AS5600 on outer face", (1.2, 2.5), (15, 6.5))
ann("JST-PH header + plug\nthrough the side cutout", (-22, 4.0), (-14, 15))
ann("1.6 mm PCB on flat rear face", (-19, 0.8), (-27, -6))
ann("Ø6 × 2.5 diametric magnet on the\nrecessed rear shaft end", (3.0, -2.2), (14, -8), "#a01010")
ann("Rear shaft end recessed ~3–4 mm", (-1.5, -3.8), (-10, -14))
ax2.annotate("", xy=(6.0, -1.0), xytext=(6.0, 1.6), arrowprops=dict(arrowstyle="<->", color="#0a5a2a", lw=2))
ax2.plot([3.0, 6.4], [-1.0, -1.0], color="#0a5a2a", lw=0.8, ls="--")
ax2.plot([0, 6.4], [1.6, 1.6], color="#0a5a2a", lw=0.8, ls="--")
ann("Air gap ≈ 2.6 mm (AS5600 spec 0.5–3 mm)", (6.0, 0.3), (10, -19), "#0a5a2a")
# heights
for x, z0, z1, txt, tx in ((-23.5, 0, 9.5, "9.5 mm", None), ):
    ax2.annotate("", xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle="<->", color="#333", lw=1.6))
    ax2.text(x, z1 + 0.8, "9.5 mm above\nmotor rear face", ha="center", va="bottom", fontsize=10)
ax2.set_title("Section through the motor axis — shell 7.9 mm over the PCB, 1.8 mm walls and roof", fontsize=12)
fig.savefig(ROOT / "docs" / "assembly_stackup.png", facecolor="white")

# ---------- exploded ----------
E1, E2, E3 = 10.0, 24.0, 40.0
items = [("NEMA17_motor_rear", g.motor()),
         ("Magnet_6x2.5_diametric", g.magnet(-1.0)),
         ("PCB_NEMA17_Encoder", Pos(0, 0, E1) * g.pcb()),
         ("U1_AS5600", Pos(0, 0, E1 + T) * g.ic()),
         ("J1_JST_PH_4P", Pos(0, 0, E1 + T) * g.jst()),
         ("JST_PHR-4_plug", Pos(0, 0, E1 + T) * sh.plug()),
         ("P_NEMA17_Encoder_Shell", Pos(0, 0, E1 + T + E2) * sh.shell_part())]
items += screws(ZH, ZH + 5.7, explode=E1 + E3)
fig = plt.figure(figsize=(12, 12), dpi=150, facecolor="white")
ax = fig.add_axes([0.02, 0.02, 0.96, 0.90])
rs.draw(ax, items, 24, -60)
fig.suptitle("Exploded view — recessed-shaft NEMA 17 with PLA protective shell", fontsize=18, fontweight="bold")
fig.text(0.5, 0.035, "Top to bottom: 4 × longer M3 DIN 912 screws  →  PLA protective shell  →  encoder PCB  →  motor rear face",
         ha="center", fontsize=12)
fig.text(0.5, 0.012, "Shell: 42 × 42 × 7.9 mm, same 4 × M3 holes on 31 mm, Ø6.2 × 3.2 mm counterbores, side cutout for the JST-PH plug. Print roof down, PLA, supports off.",
         ha="center", fontsize=11)
fig.savefig(ROOT / "CAD" / "Assembly_Exploded.png", facecolor="white")
print("ok")
