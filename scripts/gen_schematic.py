#!/usr/bin/env python3
"""Generate PCB/nema17-encoder.kicad_sch for the NEMA 17 AS5600 magnetic encoder board."""
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "PCB" / "nema17-encoder.kicad_sch"
SYMDIR = Path("/usr/share/kicad/symbols")
NS = uuid.UUID("6f1d2c3e-4b5a-4c6d-8e7f-0123456789ab")
def U(s): return str(uuid.uuid5(NS, s))
def r3(v): return round(float(v), 3)

def extract(lib, name):
    s = (SYMDIR / lib).read_text()
    i = s.find('(symbol "%s"' % name)
    assert i >= 0, name
    d = 0
    for j in range(i, len(s)):
        if s[j] == '(': d += 1
        elif s[j] == ')':
            d -= 1
            if d == 0: break
    return s[i:j+1]

AS5600 = '''(symbol "nema17enc:AS5600"
  (pin_names (offset 0.508))
  (exclude_from_sim no) (in_bom yes) (on_board yes)
  (property "Reference" "U" (at 0 8.89 0) (effects (font (size 1.27 1.27))))
  (property "Value" "AS5600" (at 0 -8.89 0) (effects (font (size 1.27 1.27))))
  (property "Footprint" "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (property "Description" "ams AS5600 12-bit magnetic rotary position sensor, SOIC-8" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))
  (symbol "AS5600_0_1" (rectangle (start -7.62 6.35) (end 7.62 -6.35) (stroke (width 0.254) (type default)) (fill (type background))))
  (symbol "AS5600_1_1"
    (pin power_in line (at -10.16 3.81 0) (length 2.54) (name "VDD5V" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
    (pin passive line (at -10.16 1.27 0) (length 2.54) (name "VDD3V3" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27)))))
    (pin output line (at -10.16 -1.27 0) (length 2.54) (name "OUT" (effects (font (size 1.27 1.27)))) (number "3" (effects (font (size 1.27 1.27)))))
    (pin power_in line (at -10.16 -3.81 0) (length 2.54) (name "GND" (effects (font (size 1.27 1.27)))) (number "4" (effects (font (size 1.27 1.27)))))
    (pin passive line (at 10.16 -3.81 180) (length 2.54) (name "PGO" (effects (font (size 1.27 1.27)))) (number "5" (effects (font (size 1.27 1.27)))))
    (pin bidirectional line (at 10.16 -1.27 180) (length 2.54) (name "SDA" (effects (font (size 1.27 1.27)))) (number "6" (effects (font (size 1.27 1.27)))))
    (pin input line (at 10.16 1.27 180) (length 2.54) (name "SCL" (effects (font (size 1.27 1.27)))) (number "7" (effects (font (size 1.27 1.27)))))
    (pin input line (at 10.16 3.81 180) (length 2.54) (name "DIR" (effects (font (size 1.27 1.27)))) (number "8" (effects (font (size 1.27 1.27)))))
  )
)'''
libs = {
 "Device:R": ("Device.kicad_sym", "R"),
 "Device:C": ("Device.kicad_sym", "C"),
 "Jumper:SolderJumper_2_Bridged": ("Jumper.kicad_sym", "SolderJumper_2_Bridged"),
 "Jumper:SolderJumper_3_Bridged12": ("Jumper.kicad_sym", "SolderJumper_3_Bridged12"),
 "Connector_Generic:Conn_01x04": ("Connector_Generic.kicad_sym", "Conn_01x04"),
 "Connector:TestPoint": ("Connector.kicad_sym", "TestPoint"),
 "Mechanical:MountingHole": ("Mechanical.kicad_sym", "MountingHole"),
 "power:PWR_FLAG": ("power.kicad_sym", "PWR_FLAG"),
}
libsyms = [AS5600]
for k, (lib, n) in libs.items():
    t = extract(lib, n)
    libsyms.append(t.replace('(symbol "%s"' % n, '(symbol "%s"' % k, 1))

ROOT_UUID = U("root")
FP_R = "Resistor_SMD:R_0603_1608Metric"
FP_C = "Capacitor_SMD:C_0603_1608Metric"
parts = []
def part(lib_id, ref, value, fp, x, y, rot, pins, **props):
    parts.append((lib_id, ref, value, fp, x, y, rot, pins, props))

part("nema17enc:AS5600", "U1", "AS5600-ASOM", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", 139.7, 101.6, 0, "12345678", LCSC="C79815")
part("Device:C", "C1", "100nF", FP_C, 101.6, 88.9, 0, "12", LCSC="C14663")
part("Device:C", "C3", "1uF", FP_C, 111.76, 88.9, 0, "12", LCSC="C15849")
part("Jumper:SolderJumper_2_Bridged", "JP1", "SJ_3V3", "Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm", 124.46, 99.06, 90, "12")
part("Device:C", "C2", "1uF", FP_C, 111.76, 109.22, 0, "12", LCSC="C15849")
part("Connector:TestPoint", "TP1", "OUT", "TestPoint:TestPoint_Pad_D1.5mm", 121.92, 111.76, 0, "1")
part("Connector:TestPoint", "TP2", "PGO", "TestPoint:TestPoint_Pad_D1.5mm", 165.1, 105.41, 0, "1")
part("Jumper:SolderJumper_3_Bridged12", "JP3", "SJ_DIR", "Jumper:SolderJumper-3_P1.3mm_Bridged12_Pad1.0x1.5mm", 165.1, 93.98, 0, "123")
part("Device:R", "R1", "4.7k", FP_R, 172.72, 88.9, 0, "12", LCSC="C23162")
part("Device:R", "R2", "4.7k", FP_R, 182.88, 88.9, 0, "12", LCSC="C23162")
part("Jumper:SolderJumper_2_Bridged", "JP2", "SJ_PU", "Jumper:SolderJumper-2_P1.3mm_Bridged_Pad1.0x1.5mm", 190.5, 85.09, 90, "12")
part("Connector_Generic:Conn_01x04", "J1", "JST-PH 4P side", "Connector_JST:JST_PH_S4B-PH-SM4-TB_1x04-1MP_P2.00mm_Horizontal", 215.9, 96.52, 0, "1234", LCSC="C265102")
part("Connector_Generic:Conn_01x04", "J2", "Solder pads 2.54", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", 215.9, 114.3, 0, "1234")
for i, (x, y) in enumerate([(60.96, 132.08), (71.12, 132.08), (81.28, 132.08), (91.44, 132.08)]):
    part("Mechanical:MountingHole", "H%d" % (i+1), "M3", "MountingHole:MountingHole_3.2mm_M3", x, y, 0, "")
part("power:PWR_FLAG", "#FLG01", "PWR_FLAG", "", 205.74, 93.98, 0, "1")
part("power:PWR_FLAG", "#FLG02", "PWR_FLAG", "", 205.74, 96.52, 0, "1")

out = []
out.append('(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid "%s")' % ROOT_UUID)
out.append('(paper "A4")')
out.append('(title_block (title "NEMA 17 rear magnetic encoder (AS5600)") (rev "1.0") (company "Finn McSherry") (comment 1 "42 x 42 mm, bolts to NEMA 17 rear M3 holes on 31 mm centers"))')
out.append("(lib_symbols\n" + "\n".join(libsyms) + "\n)")

for (lib_id, ref, value, fp, x, y, rot, pins, props) in parts:
    s = ['(symbol (lib_id "%s") (at %s %s %s) (unit 1) (exclude_from_sim no) (in_bom %s) (on_board yes) (dnp no) (uuid "%s")'
         % (lib_id, x, y, rot, "no" if ref.startswith("#") else "yes", U("sym" + ref))]
    if lib_id == "nema17enc:AS5600":
        rp, vp, jl = (x, y - 8.89), (x, y + 8.89), ""
    elif lib_id in ("Device:R", "Device:C"):
        rp, vp, jl = (x + 2.54, y - 1.27), (x + 2.54, y + 1.27), " (justify left)"
        if ref == "C1":
            rp, vp, jl = (x - 2.0, y - 1.27), (x - 2.0, y + 1.27), " (justify right)"
        if ref in ("R1", "R2"):
            rp, vp = (x - 1.6, y - 1.27), (x - 1.6, y + 1.27); jl = " (justify right)"
    elif "SolderJumper_2" in lib_id:
        rp, vp, jl = (x + 2.6, y - 1.27), (x + 2.6, y + 1.27), " (justify left)"
        if ref == "JP1":
            rp, vp, jl = (x, y - 7.2), (x, y), ""
            hide_val_extra = True
        if ref == "JP2":
            rp, vp, jl = (x, y - 5.6), (x, y), ""
    elif "SolderJumper_3" in lib_id:
        rp, vp, jl = (x + 3.6, y - 2.6), (x - 3.6, y - 2.6), ""
    elif lib_id == "Connector:TestPoint":
        rp, vp, jl = (x + 2.0, y - 1.6), (x + 2.0, y + 0.6), " (justify left)"
        if ref == "TP1":
            rp, vp = (x, y - 2.2), (x, y + 3.0); jl = ""
    elif lib_id.startswith("power:"):
        rp, vp, jl = (x, y), (x, y), ""
    elif ref.startswith("H"):
        rp, vp, jl = (x, y), (x, y + 3.5), ""
    else:
        rp, vp, jl = (x - 1.27, y - 5.08), (x - 1.27, y + 7.0), ""
    hide_ref = ref.startswith("H") or ref.startswith("#") or ref == "JP1"
    hide_val = lib_id.startswith("power:") or ref in ("JP1", "JP2")
    ta = 0
    s.append('(property "Reference" "%s" (at %s %s %s) (effects (font (size 1.27 1.27))%s%s))' % (ref, r3(rp[0]), r3(rp[1]), ta, jl, " (hide yes)" if hide_ref else ""))
    s.append('(property "Value" "%s" (at %s %s %s) (effects (font (size 1.27 1.27))%s%s))' % (value, r3(vp[0]), r3(vp[1]), ta, jl, " (hide yes)" if hide_val else ""))
    s.append('(property "Footprint" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes)))' % (fp, x, y))
    s.append('(property "Datasheet" "" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes)))' % (x, y))
    for k, v in props.items():
        s.append('(property "%s" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes)))' % (k, v, x, y))
    for pn in pins:
        s.append('(pin "%s" (uuid "%s"))' % (pn, U(ref + "pin" + pn)))
    s.append('(instances (project "nema17-encoder" (path "/%s" (reference "%s") (unit 1)))))' % (ROOT_UUID, ref))
    out.append("\n".join(s))

wires, labels = [], []
def W(x1, y1, x2, y2):
    if (r3(x1), r3(y1)) != (r3(x2), r3(y2)):
        wires.append((r3(x1), r3(y1), r3(x2), r3(y2)))
def L(name, x, y, ang=0): labels.append((name, r3(x), r3(y), ang))

ux, uy = 139.7, 101.6
P1 = (ux-10.16, uy-3.81); P2 = (ux-10.16, uy-1.27); P3 = (ux-10.16, uy+1.27); P4 = (ux-10.16, uy+3.81)
P8 = (ux+10.16, uy-3.81); P7 = (ux+10.16, uy-1.27); P6 = (ux+10.16, uy+1.27); P5 = (ux+10.16, uy+3.81)
YVCC = P1[1]    # 97.79
Y3V3 = P2[1]    # 100.33
# VCC rail to pin 1, caps above
W(*P1, 96.52, YVCC); L("VCC", 96.52, YVCC, 180)
W(101.6, 82.55, 124.46, 82.55)
W(124.46, 82.55, 124.46, YVCC)
for cx in (101.6, 111.76):
    W(cx, 85.09, cx, 82.55)
    W(cx, 92.71, cx, 95.25); L("GND", cx, 95.25, 90)
# JP1 vertical rot 90: pins at y-3.81 and y+3.81 -> 95.25 and 102.87 ; tap from VCC rail down? pin top is at 95.25 which is above VCC rail 97.79
# place JP1 so its pins land on the two rails: center y = (YVCC+Y3V3)/2 = 99.06, pins at 95.25 and 102.87. So connect pin top to VCC rail and pin bottom to 3V3 rail.
W(124.46, 95.25, 124.46, YVCC)
W(124.46, 102.87, 124.46, Y3V3)
# VDD3V3 rail
W(*P2, 106.68, Y3V3); L("VDD3V3", 106.68, Y3V3, 180)
W(111.76, 105.41, 111.76, Y3V3)
W(111.76, 113.03, 111.76, 115.57); L("GND", 111.76, 115.57, 90)
# OUT -> TP1 (rot 180, pin at right side of the symbol: x + 2.54)
W(*P3, 127.0, P3[1]); W(127.0, P3[1], 127.0, 111.76); W(127.0, 111.76, 121.92, 111.76)
# GND
W(*P4, 116.84, P4[1]); L("GND", 116.84, P4[1], 180)
# right side I2C
W(*P6, 172.72, P6[1]); L("SDA", 154.94, P6[1])
W(*P7, 182.88, P7[1]); L("SCL", 154.94, P7[1])
for cx, py in ((172.72, P6[1]), (182.88, P7[1])):
    W(cx, 92.71, cx, py)
    W(cx, 85.09, cx, 81.28)
W(172.72, 81.28, 190.5, 81.28); L("VPU", 175.26, 81.28)
W(190.5, 88.9, 190.5, 91.44); L("VCC", 190.5, 91.44, 270)
# DIR -> JP3 pin 2 (center, at (165.1, 97.79))
W(*P8, 165.1, P8[1]); W(165.1, P8[1], 165.1, 97.79)
W(160.02, 93.98, 156.21, 93.98); L("GND", 156.21, 93.98, 180)
W(170.18, 93.98, 173.99, 93.98); L("VCC", 173.99, 93.98)
# PGO -> TP2 (pin at x-2.54)
W(*P5, 165.1, P5[1])
# connectors
for jy in (96.52, 114.3):
    for k, net in enumerate(["VCC", "GND", "SDA", "SCL"]):
        py = jy - 2.54 + 2.54*k
        W(210.82, py, 205.74, py); L(net, 205.74, py, 180)

# split wires so T-connections and pins lying on a wire coincide with wire endpoints
def split_wires(ws):
    ws = list(ws)
    changed = True
    while changed:
        changed = False
        pts = set()
        for (a, b, c, d) in ws:
            pts.add((a, b)); pts.add((c, d))
        for i, (x1, y1, x2, y2) in enumerate(ws):
            for (px, py) in pts:
                if (px, py) in ((x1, y1), (x2, y2)):
                    continue
                on = (abs(y1-y2) < 1e-6 and abs(py-y1) < 1e-6 and min(x1, x2)+1e-6 < px < max(x1, x2)-1e-6) or \
                     (abs(x1-x2) < 1e-6 and abs(px-x1) < 1e-6 and min(y1, y2)+1e-6 < py < max(y1, y2)-1e-6)
                if on:
                    ws[i:i+1] = [(x1, y1, px, py), (px, py, x2, y2)]
                    changed = True
                    break
            if changed:
                break
    return ws
wires = split_wires(wires)

notes = [
 (25.4, 25.4, "NEMA 17 rear magnetic encoder - AS5600-ASOM (SOIC-8)", 3.0),
 (25.4, 140.0, "POWER: JP1 (SJ_3V3) is BRIDGED by default = 3.3 V mode (VDD5V tied to VDD3V3). Supply 3.3 V on VCC.", 1.6),
 (25.4, 143.0, "For 5 V: cut the JP1 bridge, supply 5 V on VCC. I2C pull-ups then go to 5 V - only for 5 V-tolerant MCUs, NOT an ESP32.", 1.6),
 (25.4, 146.0, "JP2 (SJ_PU) bridged = 4.7k pull-ups on SDA/SCL enabled. Cut JP2 if the bus already has pull-ups.", 1.6),
 (25.4, 149.0, "JP3 (SJ_DIR): pads 1-2 bridged = DIR to GND (angle increases clockwise). Cut and bridge 2-3 for DIR = VCC (counter-clockwise).", 1.6),
 (25.4, 152.0, "J1 = right-angle JST-PH 4-pin side connector; J2 = same nets on 2.54 mm solder pads. H1-H4 = M3 clearance holes on the 31 x 31 mm NEMA 17 rear pattern.", 1.6),
]
notes.append((118.2, 94.3, "SJ_3V3", 1.27))
notes.append((122.6, 91.2, "JP1", 1.27))
notes.append((192.6, 85.9, "SJ_PU", 1.27))
for x, y, t, sz in notes:
    out.append('(text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size %s %s)%s) (justify left bottom)) (uuid "%s"))' % (t, x, y, sz, sz, " (bold yes)" if sz > 2 else "", U("t" + t)))

for i, (x1, y1, x2, y2) in enumerate(wires):
    out.append('(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))' % (x1, y1, x2, y2, U("w%d-%s" % (i, (x1, y1, x2, y2)))))
for i, (n, x, y, a) in enumerate(labels):
    just = "right bottom" if a == 180 else "left bottom"
    out.append('(label "%s" (at %s %s %s) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s"))' % (n, x, y, a, just, U("l%d" % i)))
ends = {}
for (x1, y1, x2, y2) in wires:
    for p in ((x1, y1), (x2, y2)):
        ends[p] = ends.get(p, 0) + 1
ji = 0
for p, c in ends.items():
    if c >= 3:
        out.append('(junction (at %s %s) (diameter 0) (color 0 0 0 0) (uuid "%s"))' % (p[0], p[1], U("j%s" % (p,))))
out.append('(sheet_instances (path "/" (page "1")))')
out.append(")")
OUT.write_text("\n".join(out) + "\n")
print("wrote", OUT, len(wires), "wires")
