#!/usr/bin/env python3
"""Protective PLA shell for the NEMA 17 rear encoder PCB.

Shell local coords: z = 0 is the shell rim that rests on the PCB top face.
Assembly coords: motor rear face z = 0, PCB 0..1.6, shell 1.6..1.6+SHELL_H.
Connector side is -Y (same as generate_cad.jst()).
"""
import sys
from pathlib import Path
from build123d import *
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_cad as g

SHELL_H = 7.9        # total shell height above PCB top
ROOF_T = 1.8
WALL_T = 1.8
POCKET_H = SHELL_H - ROOF_T   # 6.1 -> 0.6 mm over the 5.5 mm JST-PH
CB_D = 6.2           # counterbore for M3 DIN 912 head (5.5 mm dia, 3.0 mm high)
CB_DEPTH = 3.2
POST = 9.6           # square corner post, 9.6 x 9.6
CUT_W = 12.0         # side cutout width (PHR-4 plug is 9.8 mm wide)
CUT_H = 6.0          # side cutout height above PCB top (plug 4.5 mm, housing 5.5 mm)
CUT_R = 1.0
P = g.PITCH / 2

def shell_part():
    s = g.rounded_square(g.BOARD, g.CORNER_R, 0, SHELL_H)
    # internal pocket
    inner = g.BOARD - 2 * WALL_T
    s -= g.rounded_square(inner, g.CORNER_R - WALL_T, -0.01, POCKET_H + 0.01)
    # corner posts down to the PCB
    for sx in (-1, 1):
        for sy in (-1, 1):
            s += Pos(sx * P, sy * P, 0) * Box(POST, POST, POCKET_H + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # trim posts to outer profile
    s = s & g.rounded_square(g.BOARD, g.CORNER_R, -0.1, SHELL_H + 0.2)
    # side cutout on connector edge (-Y), open at the rim
    cut = Pos(0, -g.BOARD / 2 - 1.0, -0.01) * Box(CUT_W, WALL_T + 4.0, CUT_H + 0.01, align=(Align.CENTER, Align.MIN, Align.MIN))
    s -= cut
    # screw holes + counterbores from the top
    for sx in (-1, 1):
        for sy in (-1, 1):
            s -= Pos(sx * P, sy * P, -0.1) * Cylinder(g.HOLE_D / 2, SHELL_H + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
            s -= Pos(sx * P, sy * P, SHELL_H - CB_DEPTH) * Cylinder(CB_D / 2, CB_DEPTH + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    s.label = "P_NEMA17_Encoder_Shell"
    return s

def plug():
    """PHR-4 plug envelope: 9.8 wide, 4.5 high, inserted into the side-entry header."""
    p = Pos(0, -24.0, 0.6) * Box(9.8, 7.0, 4.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    p.label = "JST_PHR-4_plug"
    return p

def assembly_with_shell(screw_len):
    parts = [g.motor()]
    parts.append(g.pcb())
    parts.append(Pos(0, 0, g.PCB_T) * g.ic())
    parts.append(Pos(0, 0, g.PCB_T) * g.jst())
    parts.append(Pos(0, 0, g.PCB_T) * plug())
    parts.append(Pos(0, 0, g.PCB_T) * shell_part())
    parts.append(g.magnet(-1.0))
    z_head = g.PCB_T + SHELL_H - CB_DEPTH
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(Pos(sx * P, sy * P, 0) * g.screw(z_head, screw_len))
    return Compound(children=parts)

if __name__ == "__main__":
    s = shell_part()
    export_step(s, str(g.PARTS / "P_NEMA17_Encoder_Shell.step"))
    bb = s.bounding_box()
    print("shell bbox", bb.size, "volume", round(s.volume, 2), "solids", len(s.solids()))

def export_all():
    s = shell_part()
    export_step(s, str(g.PARTS / "P_NEMA17_Encoder_Shell.step"))
    # stock through-bolt length unknown; model a representative M3 x 12 replacement
    export_step(assembly_with_shell(12.0), str(g.CAD / "NEMA17_Encoder_Assembly.step"))
    export_step(g.motor(), str(g.PARTS / "NEMA17_Motor_Rear_Reference.step"))
    print("exported shell + assembly")
