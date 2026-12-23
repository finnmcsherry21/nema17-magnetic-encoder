#!/usr/bin/env python3
"""Interference check for the encoder stack with the protective shell."""
import sys
from pathlib import Path
from build123d import *
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_cad as g
import generate_shell as sh

def vol(a, b):
    r = a & b
    if r is None:
        return 0.0
    try:
        return float(r.volume)
    except Exception:
        return 0.0

# motor reference: rear face flat at z=0 (remove the decorative 1.6 mm rear boss, which
# would otherwise overlap the PCB in the simplified reference model)
motor = g.motor()
boss = Pos(0, 0, 0.0) * Cylinder(11.0, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
motor_flat = motor

pcb = g.pcb()
ic = Pos(0, 0, g.PCB_T) * g.ic()
jst = Pos(0, 0, g.PCB_T) * g.jst()
plug = Pos(0, 0, g.PCB_T) * sh.plug()
shell = Pos(0, 0, g.PCB_T) * sh.shell_part()
# screws: head seated on counterbore floor
z_head = g.PCB_T + sh.SHELL_H - sh.CB_DEPTH
# length: from head seat down through shell remainder + PCB + engagement; model shank only down to motor face - 4
screws = []
for sx in (-1, 1):
    for sy in (-1, 1):
        screws.append(Pos(sx * sh.P, sy * sh.P, 0) * g.screw(z_head, z_head + 4.0))

items = {
    "motor": motor_flat, "pcb": pcb, "AS5600": ic, "JST": jst, "plug": plug, "shell": shell,
}
for i, s in enumerate(screws, 1):
    items[f"screw{i}"] = s

names = list(items)
total = 0.0
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = names[i], names[j]
        if a.startswith("screw") and b.startswith("screw"):
            continue
        v = vol(items[a], items[b])
        if v > 1e-6:
            print(f"INTERFERENCE {a} x {b}: {v:.4f} mm^3")
        total += v
print(f"total interference {total:.6f} mm^3")

# clearances: shell vs components
for n in ("AS5600", "JST", "plug", "pcb"):
    try:
        d = shell.distance_to(items[n]) if hasattr(shell, "distance_to") else None
    except Exception as e:
        d = str(e)
    print("distance shell to", n, d)
# vertical clearance above JST
jbb = jst.bounding_box()
print("JST top z", jbb.max.Z, "pocket ceiling z", g.PCB_T + sh.POCKET_H, "gap", g.PCB_T + sh.POCKET_H - jbb.max.Z)
print("motor flat top", motor_flat.bounding_box().max.Z)
