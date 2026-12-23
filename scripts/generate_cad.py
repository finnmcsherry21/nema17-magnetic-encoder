#!/usr/bin/env python3
"""NEMA 17 rear magnetic encoder: PLA spacer + stack-up assembly (metric STEP).

Coordinate system: motor axis = Z. z = 0 is the motor's rear face.
Spacer thicknesses are parametric; default 2.0 mm is for dual-shaft motors whose
rear shaft + magnet end within ~1.2 mm of the motor rear face.
"""
import sys
from pathlib import Path
from build123d import *

ROOT = Path(__file__).resolve().parents[1]
CAD = ROOT / "CAD"
PARTS = CAD / "Parts"

BOARD = 42.0
CORNER_R = 3.0
HOLE_D = 3.2
PITCH = 31.0
PCB_T = 1.6
SPACER_T = 2.0
CENTER_OPEN_D = 14.0
MAG_D, MAG_T = 6.0, 2.5

def rounded_square(size, r, z0, h):
    sk = RectangleRounded(size, size, r)
    return extrude(Pos(0, 0, z0) * sk, h)

def holes(part, d, z0, h, pitch=PITCH):
    for sx in (-1, 1):
        for sy in (-1, 1):
            part -= Pos(sx * pitch / 2, sy * pitch / 2, z0 - 0.1) * Cylinder(d / 2, h + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return part

def spacer(t=SPACER_T):
    s = rounded_square(BOARD, CORNER_R, 0, t)
    s = holes(s, HOLE_D, 0, t)
    s -= Pos(0, 0, -0.1) * Cylinder(CENTER_OPEN_D / 2, t + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # side cable relief is unnecessary: connector sits on the outer face
    s.label = "P_NEMA17_Spacer"
    return s

def pcb():
    p = rounded_square(BOARD, CORNER_R, 0, PCB_T)
    p = holes(p, HOLE_D, 0, PCB_T)
    # J2 solder pads (4 plated holes)
    for i, x in enumerate((-3.81, -1.27, 1.27, 3.81)):
        p -= Pos(x, -8.0, -0.1) * Cylinder(0.5, PCB_T + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    p.label = "PCB_NEMA17_Encoder"
    return p

def ic():
    body = Pos(0, 0, 0.1) * Box(3.9, 4.9, 1.55, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body.label = "U1_AS5600"
    return body

def jst():
    # S4B-PH-SM4-TB: 9.8 wide, ~7.6 deep, 5.5 max tall, opening toward -Y (board edge)
    h = Pos(0, -15.6 + 1.0, 0) * Box(9.8, 7.6, 5.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    h -= Pos(0, -15.6 - 1.6, 1.2) * Box(8.2, 4.5, 3.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
    h.label = "J1_JST_PH_4P"
    return h

def plug_and_cable(z_pcb_top):
    plug = Pos(0, -19.5, z_pcb_top + 0.9) * Box(8.0, 9.0, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    wires = []
    for i, x in enumerate((-3, -1, 1, 3)):
        w = Pos(x, -24.0, z_pcb_top + 2.4) * Rot(90, 0, 0) * Cylinder(0.7, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
        wires.append(w)
    c = Compound(children=[plug] + wires)
    c.label = "JST_PH_plug_and_4_wires"
    return c

def motor():
    body = Pos(0, 0, -30) * Box(42.3, 42.3, 30, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body = fillet(body.edges().filter_by(Axis.Z), 4.0) if True else body
    # rear boss
    body += Pos(0, 0, 0) * Cylinder(11.0, 1.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # recessed rear shaft end: 3.5 mm below rear face (Finn's single-shaft motors)
    body -= Pos(0, 0, -3.5) * Cylinder(2.5, 3.5 + 1.6 + 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for sx in (-1, 1):
        for sy in (-1, 1):
            body -= Pos(sx * PITCH / 2, sy * PITCH / 2, -5) * Cylinder(1.25, 5.1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body.label = "NEMA17_motor_rear"
    return body

def magnet(z_top):
    m = Pos(0, 0, z_top - MAG_T) * Cylinder(MAG_D / 2, MAG_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    m.label = "Magnet_6x2.5_diametric"
    return m

def screw(z_under_head, length=4.0):
    s = Pos(0, 0, z_under_head - length) * Cylinder(1.5, length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    s += Pos(0, 0, z_under_head) * Cylinder(2.75, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    s -= Pos(0, 0, z_under_head + 1.4) * extrude(RegularPolygon(1.45, 6), 1.7)
    s.label = "M3_socket_screw"
    return s

def assembly(with_spacer: bool):
    parts = [motor()]
    z = 0.0
    if with_spacer:
        parts.append(Pos(0, 0, z) * spacer())
        z += SPACER_T
    parts.append(Pos(0, 0, z) * pcb())
    parts.append(Pos(0, 0, z + PCB_T) * ic())
    parts.append(Pos(0, 0, z + PCB_T) * jst())
    parts.append(plug_and_cable(z + PCB_T))
    # magnet glued on recessed rear shaft end; top face 1.0 mm below motor rear face
    parts.append(magnet(-1.0))
    L = 4.0 + (SPACER_T if with_spacer else 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(Pos(sx * PITCH / 2, sy * PITCH / 2, 0) * screw(z + PCB_T, L))
    return Compound(children=parts)

if __name__ == "__main__":
    PARTS.mkdir(parents=True, exist_ok=True)
    export_step(spacer(), str(PARTS / "P_NEMA17_Spacer.step"))
    export_step(pcb(), str(PARTS / "PCB_NEMA17_Encoder.step"))
    export_step(magnet(0), str(PARTS / "Magnet_6x2.5_diametric.step"))
    export_step(motor(), str(PARTS / "NEMA17_Motor_Rear_Reference.step"))
    export_step(screw(0, 4.0), str(PARTS / "M3x4_Socket_Screw.step"))
    export_step(assembly(False), str(CAD / "NEMA17_Encoder_Assembly.step"))
    export_step(assembly(True), str(CAD / "NEMA17_Encoder_Assembly_With_Spacer.step"))
    sp = spacer()
    print("spacer volume mm3", sp.volume, "bbox", sp.bounding_box().size)
    print("done")
