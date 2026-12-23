#!/usr/bin/env python3
"""Generate PCB/nema17-encoder.kicad_pcb (placement + routing) with pcbnew, KiCad 9.
Board coordinates below are relative to the board centre (x right, y down)."""
import math
import pcbnew
from pcbnew import VECTOR2I, FromMM as MM

OUT = "/workspace/nema17-magnetic-encoder/PCB/nema17-encoder.kicad_pcb"
FP = "/usr/share/kicad/footprints/"
CX, CY = 100.0, 100.0

board = pcbnew.BOARD()
board.SetCopperLayerCount(2)
ds = board.GetDesignSettings()
ds.SetBoardThickness(MM(1.6))
nc = ds.m_NetSettings.GetDefaultNetclass()
nc.SetClearance(MM(0.2)); nc.SetTrackWidth(MM(0.25)); nc.SetViaDiameter(MM(0.6)); nc.SetViaDrill(MM(0.3))
ds.m_MinClearance = MM(0.2)
ds.m_TrackMinWidth = MM(0.15)
ds.m_ViasMinSize = MM(0.5)
ds.m_MinThroughDrill = MM(0.3)
ds.m_HoleToHoleMin = MM(0.25)
ds.m_CopperEdgeClearance = MM(0.3)

nets = {}
def net(name):
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        nets[name] = n
    return nets[name]

def P(x, y):
    return VECTOR2I(MM(CX + x), MM(CY + y))

F = {}
def place(lib, fp, ref, val, x, y, rot, padnets, refpos=None, hide_ref=False):
    f = pcbnew.FootprintLoad(FP + lib + ".pretty", fp)
    f.SetReference(ref); f.SetValue(val)
    f.SetPosition(P(x, y))
    f.SetOrientationDegrees(rot)
    f.Value().SetVisible(False)
    if hide_ref:
        f.Reference().SetVisible(False)
    board.Add(f)
    for p in f.Pads():
        nn = padnets.get(p.GetNumber())
        if nn:
            p.SetNet(net(nn))
    if refpos:
        f.Reference().SetPosition(P(*refpos))
        f.Reference().SetTextAngleDegrees(0)
    F[ref] = f
    return f

def padpos(ref, num):
    for p in F[ref].Pads():
        if p.GetNumber() == str(num):
            return (round(pcbnew.ToMM(p.GetPosition().x) - CX, 4), round(pcbnew.ToMM(p.GetPosition().y) - CY, 4))
    raise KeyError((ref, num))

# ---- outline 42 x 42, corner radius 3 ----
half = 21.0; r = 3.0
def line(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)
def arc(cx, cy, a0, a1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC)
    am = (a0 + a1) / 2
    p0 = (cx + r*math.cos(math.radians(a0)), cy - r*math.sin(math.radians(a0)))
    pm = (cx + r*math.cos(math.radians(am)), cy - r*math.sin(math.radians(am)))
    p1 = (cx + r*math.cos(math.radians(a1)), cy - r*math.sin(math.radians(a1)))
    s.SetArcGeometry(P(*p0), P(*pm), P(*p1))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)
line(-half+r, -half, half-r, -half)
line(half, -half+r, half, half-r)
line(half-r, half, -half+r, half)
line(-half, half-r, -half, -half+r)
arc(half-r, -half+r, 90, 0)
arc(half-r, half-r, 0, -90)
arc(-half+r, half-r, -90, -180)
arc(-half+r, -half+r, 180, 90)

# ---- footprints ----
place("Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", "U1", "AS5600-ASOM", 0, 0, 0,
      {"1": "VCC", "2": "VDD3V3", "3": "OUT", "4": "GND", "5": "PGO", "6": "SDA", "7": "SCL", "8": "DIR"}, refpos=(0, -3.6))
for i, (x, y) in enumerate([(-15.5, -15.5), (15.5, -15.5), (15.5, 15.5), (-15.5, 15.5)]):
    place("MountingHole", "MountingHole_3.2mm_M3", "H%d" % (i+1), "M3", x, y, 0, {}, hide_ref=True)

# J1 side-entry JST-PH: opening faces +y (bottom edge) at rot 0
place("Connector_JST", "JST_PH_S4B-PH-SM4-TB_1x04-1MP_P2.00mm_Horizontal", "J1", "S4B-PH-SM4-TB", 0, 15.6, 0,
      {"1": "VCC", "2": "GND", "3": "SDA", "4": "SCL", "MP": "GND"}, hide_ref=True)
# J2 solder pads, horizontal row above J1 (rotate 90: pin1 at left)
place("Connector_PinHeader_2.54mm", "PinHeader_1x04_P2.54mm_Vertical", "J2", "Solder pads", -3.81, 8.0, 90,
      {"1": "VCC", "2": "GND", "3": "SDA", "4": "SCL"}, hide_ref=True)

# passives / jumpers / test pads (orientation chosen so the named pad ends up where routed)
R = ("Resistor_SMD", "R_0603_1608Metric")
C = ("Capacitor_SMD", "C_0603_1608Metric")
place(*C, "C1", "100nF", -9.5, -6.0, 270, {"1": "VCC", "2": "GND"})     # pin1 (VCC) at top
place(*C, "C3", "1uF", -12.3, -6.0, 270, {"1": "VCC", "2": "GND"})
place("Jumper", "SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm", "JP1", "SJ_3V3", -9.0, 1.0, 0, {"1": "VDD3V3", "2": "VCC"})
place(*C, "C2", "1uF", -12.3, 1.6, 180, {"1": "VDD3V3", "2": "GND"})
place("TestPoint", "TestPoint_Pad_D1.5mm", "TP1", "OUT", -7.0, 5.2, 0, {"1": "OUT"})
place("TestPoint", "TestPoint_Pad_D1.5mm", "TP2", "PGO", 7.0, 5.2, 0, {"1": "PGO"})
place(*R, "R1", "4.7k", 9.5, -1.0, 0, {"1": "VPU", "2": "SDA"})
place(*R, "R2", "4.7k", 9.5, -3.6, 0, {"1": "VPU", "2": "SCL"})
place("Jumper", "SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm", "JP2", "SJ_PU", 13.2, -2.3, 90, {"1": "VCC", "2": "VPU"})
place("Jumper", "SolderJumper-3_P1.3mm_Bridged12_Pad1.0x1.5mm", "JP3", "SJ_DIR", 8.0, -8.5, 180, {"1": "GND", "2": "DIR", "3": "VCC"})

for ref in ["C1","C3","C2","JP1","R1","R2","JP2","JP3"]:
    print(ref, [(p.GetNumber(), p.GetNetname(), round(pcbnew.ToMM(p.GetPosition().x)-CX,2), round(pcbnew.ToMM(p.GetPosition().y)-CY,2)) for p in F[ref].Pads()])

# ---------------- routing ----------------
def track(netname, pts, layer=pcbnew.F_Cu, w=0.25):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(x1, y1)); t.SetEnd(P(x2, y2))
        t.SetWidth(MM(w)); t.SetLayer(layer); t.SetNet(net(netname))
        board.Add(t)
def via(netname, x, y):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(P(x, y)); v.SetWidth(pcbnew.F_Cu, MM(0.6)); v.SetDrill(MM(0.3))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net(netname))
    board.Add(v)
ROUTES = []
pp = padpos
# ---- VCC ----
track("VCC", [pp("C3","1"), pp("C1","1")])
track("VCC", [pp("C1","1"), (-9.5, -12.0), (13.2, -12.0)])
track("VCC", [(13.2, -12.0), (15.3, -12.0), (15.3, -1.65), pp("JP2","1")])
track("VCC", [(6.7, -12.0), pp("JP3","3")])
track("VCC", [(-12.3, -6.78), (-14.5, -6.78), (-14.5, -0.8), (-8.35, -0.8), pp("JP1","2")])
track("VCC", [pp("U1","1"), (-4.3, -1.905), (-4.3, -12.0)])
track("VCC", [(-8.35, -0.8), (-8.35, 6.3), (-3.81, 6.3), pp("J2","1")])
track("VCC", [pp("J2","1"), (-3.81, 10.6), (-3.0, 10.6), pp("J1","1")])
# ---- VDD3V3 ----
track("VDD3V3", [pp("JP1","1"), (-11.53, 1.0), pp("C2","1")])
track("VDD3V3", [pp("U1","2"), (-4.6, -0.635)]); via("VDD3V3", -4.6, -0.635)
track("VDD3V3", [(-4.6, -0.635), (-6.0, -0.635), (-6.0, 3.6), (-9.65, 3.6), (-9.65, 1.0)], layer=pcbnew.B_Cu); via("VDD3V3", -9.65, 1.0)
# ---- OUT ----
track("OUT", [pp("U1","3"), (-7.0, 0.635), pp("TP1","1")])
# ---- PGO ----
track("PGO", [pp("U1","5"), (4.2, 1.905), (4.2, 2.6)]); via("PGO", 4.2, 2.6)
track("PGO", [(4.2, 2.6), (4.2, -1.8), (12.6, -1.8), (12.6, 5.2), (7.0, 5.2)], layer=pcbnew.B_Cu); via("PGO", 7.0, 5.2)
# ---- DIR ----
track("DIR", [pp("U1","8"), (4.3, -1.905), (4.3, -10.3)]); via("DIR", 4.3, -10.3)
track("DIR", [(4.3, -10.3), (8.0, -10.3), pp("JP3","2")], layer=pcbnew.B_Cu); via("DIR", 8.0, -8.5)
# ---- SCL ----
track("SCL", [pp("U1","7"), (5.4, -0.635), (5.4, -5.2), (10.33, -5.2), pp("R2","2")])
track("SCL", [(10.33, -5.2), (11.7, -5.2), (11.7, 3.9), (3.81, 3.9), pp("J2","4")])
track("SCL", [pp("J2","4"), (3.81, 10.6), (3.0, 10.6), pp("J1","4")])
# ---- SDA ----
track("SDA", [pp("U1","6"), (5.6, 0.635), (5.6, 1.3)]); via("SDA", 5.6, 1.3)
track("SDA", [(5.6, 1.3), (11.6, 1.3), (11.6, -1.0), pp("R1","2")], layer=pcbnew.B_Cu); via("SDA", 10.33, -1.0)
track("SDA", [(5.6, 1.3), (6.3, 1.3), (6.3, 6.5), (1.27, 6.5), pp("J2","3")], layer=pcbnew.B_Cu); 
track("SDA", [pp("J2","3"), (1.27, 10.6), (1.0, 10.6), pp("J1","3")])
# ---- VPU ----
track("VPU", [pp("R1","1"), (7.6, -1.0), (7.6, -3.6), pp("R2","1")])
via("VPU", 8.67, -3.6)
via("VPU", 14.3, -4.3)
track("VPU", [(8.67, -3.6), (8.67, -4.3), (14.3, -4.3)], layer=pcbnew.B_Cu)
track("VPU", [(14.3, -4.3), (13.2, -4.3), pp("JP2","2")])
# ---- GND stubs + vias to B.Cu plane ----
for ref, num, vx, vy in [("U1","4",-4.8,1.905), ("C1","2",-9.5,-3.9), ("C3","2",-12.3,-3.9), ("C2","2",-13.08,-0.1),
                         ("JP3","1",9.3,-10.2), ("J2","2",-1.27,6.0), ("J1","2",-1.0,14.6)]:
    a = pp(ref, num)
    track("GND", [a, (vx, vy)], w=0.3)
    via("GND", vx, vy)
for x in (-5.35, 5.35):
    via("GND", x, 18.5)



# ground plane on B.Cu
z = pcbnew.ZONE(board)
z.SetLayer(pcbnew.B_Cu); z.SetNet(net("GND"))
ol = z.Outline(); ol.NewOutline()
for (x, y) in [(-20.6, -20.6), (20.6, -20.6), (20.6, 20.6), (-20.6, 20.6)]:
    ol.Append(MM(CX+x), MM(CY+y))
z.SetLocalClearance(MM(0.25)); z.SetMinThickness(MM(0.2))
z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
board.Add(z)

# keepouts: 6.0 mm dia around each M3 hole, both copper layers
for i, (x, y) in enumerate([(-15.5, -15.5), (15.5, -15.5), (15.5, 15.5), (-15.5, 15.5)]):
    k = pcbnew.ZONE(board)
    k.SetIsRuleArea(True)
    k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowCopperPour(True)
    k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu)
    k.SetLayerSet(ls)
    o = k.Outline(); o.NewOutline()
    for j in range(48):
        a = 2*math.pi*j/48
        o.Append(MM(CX + x + 3.0*math.cos(a)), MM(CY + y + 3.0*math.sin(a)))
    k.SetZoneName("M3_head_keepout_%d" % (i+1))
    board.Add(k)

board.Save(OUT)
board = pcbnew.LoadBoard(OUT)
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
board.Save(OUT)
print("saved", OUT)
