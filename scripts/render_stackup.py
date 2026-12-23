#!/usr/bin/env python3
"""docs/assembly_stackup.png and CAD/Assembly_Exploded.png"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_cad as g
from build123d import *

ROOT = Path(__file__).resolve().parents[1]
COL = {
    "NEMA17_motor_rear": (0.16, 0.17, 0.19),
    "Magnet_6x2.5_diametric": (0.80, 0.18, 0.18),
    "P_NEMA17_Spacer": (0.95, 0.62, 0.18),
    "PCB_NEMA17_Encoder": (0.10, 0.30, 0.62),
    "U1_AS5600": (0.12, 0.12, 0.13),
    "J1_JST_PH_4P": (0.93, 0.92, 0.86),
    "JST_PH_plug_and_4_wires": (0.85, 0.85, 0.80),
    "M3_socket_screw": (0.70, 0.72, 0.76),
}

def mesh_of(shape):
    verts, tris = shape.tessellate(0.05, 0.2)
    v = np.array([(p.X, p.Y, p.Z) for p in verts])
    return v, np.array(tris)

def parts(with_spacer, explode=0.0):
    out = []
    out.append(("NEMA17_motor_rear", g.motor()))
    z = 0.0
    if with_spacer:
        out.append(("P_NEMA17_Spacer", Pos(0, 0, z + explode) * g.spacer()))
        z += g.SPACER_T
    zb = z + (2 * explode if with_spacer else explode)
    out.append(("PCB_NEMA17_Encoder", Pos(0, 0, zb) * g.pcb()))
    out.append(("U1_AS5600", Pos(0, 0, zb + g.PCB_T) * g.ic()))
    out.append(("J1_JST_PH_4P", Pos(0, 0, zb + g.PCB_T) * g.jst()))
    out.append(("Magnet_6x2.5_diametric", Pos(0, 0, -explode * 0.5) * g.magnet(-1.0)))
    L = 4.0 + (g.SPACER_T if with_spacer else 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(("M3_socket_screw", Pos(sx * 15.5, sy * 15.5, zb + g.PCB_T + 2.2 * explode) * g.screw(0, L)))
    return out, zb

def draw(ax, items, elev, azim, clip=None):
    e, a = np.radians(elev), np.radians(azim)
    view = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    right = np.array([-np.sin(a), np.cos(a), 0])
    up = np.cross(view, right)
    polys, cols, depth = [], [], []
    light = np.array([0.4, -0.6, 0.7]); light /= np.linalg.norm(light)
    if clip is not None:
        light = np.array([0.15, -0.9, 0.4]); light /= np.linalg.norm(light)
    for name, shape in items:
        s = shape
        if clip is not None:
            s = clip(shape)
            if s is None:
                continue
        v, t = mesh_of(s)
        if len(t) == 0:
            continue
        tri = v[t]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        ln = np.linalg.norm(n, axis=1); ln[ln == 0] = 1
        n = n / ln[:, None]
        vis = n @ view > -0.05
        tri, n = tri[vis], n[vis]
        shade = 0.45 + 0.55 * np.clip(n @ light, 0, 1)
        base = np.array(COL[name])
        c = np.clip(base[None, :] * shade[:, None], 0, 1)
        p2 = np.stack([tri @ right, tri @ up], axis=-1)
        polys.append(p2); cols.append(c); depth.append(tri.mean(axis=1) @ view)
    P = np.concatenate(polys); C = np.concatenate(cols); D = np.concatenate(depth)
    order = np.argsort(D)
    pc = PolyCollection(P[order], facecolors=C[order], edgecolors="none", linewidths=0)
    ax.add_collection(pc)
    ax.autoscale_view()
    ax.set_aspect("equal"); ax.axis("off")
    return right, up

def half(shape):
    bb = shape.bounding_box()
    box = Pos(0, 0, bb.min.Z - 1) * Box(120, 120, bb.max.Z - bb.min.Z + 2, align=(Align.CENTER, Align.MIN, Align.MIN))
    r = shape & box
    return r if r.solids() or r.faces() else None

# ---------- stackup figure ----------
fig = plt.figure(figsize=(16, 9.5), dpi=150, facecolor="white")
fig.suptitle("NEMA 17 rear magnetic encoder — mounting stack-up", fontsize=20, fontweight="bold", y=0.97)

ax1 = fig.add_axes([0.0, 0.04, 0.42, 0.84])
items, zb = parts(False)
items.append(("JST_PH_plug_and_4_wires", g.plug_and_cable(zb + g.PCB_T)))
draw(ax1, items, 28, -60)
ax1.set_title("Assembled on a single-shaft NEMA 17\nPCB screwed straight to the rear M3 holes (no spacer),\n4-pin JST-PH cable exits the side", fontsize=12)

ax2 = fig.add_axes([0.43, 0.04, 0.56, 0.84])
items, zb = parts(False)
right, up = draw(ax2, items, 0, -90, clip=half)
ax2.set_xlim(-30, 34)
ax2.set_ylim(-24, 16)
def ann(text, xy, xytext, color="black"):
    ax2.annotate(text, xy=xy, xytext=xytext, fontsize=10.5, color=color, ha="left" if xytext[0] > 0 else "right",
                 arrowprops=dict(arrowstyle="->", color=color, lw=1.4),
                 bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=color, lw=0.8))
ann("AS5600 SOIC-8, outer face\n(all SMT parts on this side)", (1.2, 2.5), (12, 12))
ann("1.6 mm FR4 PCB", (-12, 0.8), (-23, 9))
ann("M3 × 4 socket screw", (15.5, 4.0), (20, 8))
ann("Ø6 × 2.5 diametric magnet glued\non the recessed rear shaft end", (3.0, -2.2), (13, -7), "#a01010")
ann("Rear shaft end recessed ~3–4 mm\ninside the back face", (-1.5, -3.8), (-8, -12))
# air-gap dimension: magnet face z=-1.0 to PCB top z=1.6
ax2.annotate("", xy=(5.2, -1.0), xytext=(5.2, 1.6), arrowprops=dict(arrowstyle="<->", color="#0a5a2a", lw=2))
ax2.plot([3.0, 5.6], [-1.0, -1.0], color="#0a5a2a", lw=0.8, ls="--")
ax2.plot([0, 5.6], [1.6, 1.6], color="#0a5a2a", lw=0.8, ls="--")
ann("Air gap ≈ 2.6 mm = 1.0 mm recess-to-magnet\n+ 1.6 mm PCB (AS5600 spec 0.5–3 mm typ.)", (5.2, 0.3), (9, -14), "#0a5a2a")
ax2.set_title("Section through the motor axis — single-shaft motor, rear shaft recessed", fontsize=12)
fig.savefig(ROOT / "docs" / "assembly_stackup.png", facecolor="white")

# ---------- exploded ----------
fig = plt.figure(figsize=(12, 12), dpi=150, facecolor="white")
ax = fig.add_axes([0.02, 0.02, 0.96, 0.90])
items, zb = parts(True, explode=9.0)
draw(ax, items, 24, -60)
fig.suptitle("Exploded view — dual-shaft NEMA 17 with 2.0 mm PLA spacer", fontsize=18, fontweight="bold")
fig.text(0.5, 0.035, "Top to bottom: M3 screws  →  encoder PCB (AS5600 on outer face)  →  2.0 mm PLA spacer  →  motor rear face",
         ha="center", fontsize=12)
fig.text(0.5, 0.012, "Use the spacer only on motors whose rear shaft sticks out past the back face. Single-shaft motors with a recessed rear shaft: mount the PCB directly.",
         ha="center", fontsize=11)
fig.savefig(ROOT / "CAD" / "Assembly_Exploded.png", facecolor="white")
print("ok")
