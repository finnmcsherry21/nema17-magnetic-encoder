import pcbnew
P = "/workspace/nema17-magnetic-encoder/PCB/nema17-encoder.kicad_pcb"
b = pcbnew.LoadBoard(P)
CX, CY = 100.0, 100.0
def txt(s, x, y, layer, size=1.0, angle=0, thick=0.15):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(CX + x), pcbnew.FromMM(CY + y)))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
    t.SetTextThickness(pcbnew.FromMM(thick))
    t.SetTextAngleDegrees(angle)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    b.Add(t)
F, B = pcbnew.F_SilkS, pcbnew.B_SilkS
# front labels
txt("NEMA 17 ENCODER", 0, -17.6, F, 1.3, 0, 0.2)
txt("AS5600  Rev 1.0", 0, -15.6, F, 0.9)
for x, s in zip((-3.81, -1.27, 1.27, 3.81), ("VCC", "GND", "SDA", "SCL")):
    txt(s, x, 5.3, F, 0.8, 90)
# pin 1 dot left of J2 pin 1
d = pcbnew.PCB_SHAPE(b); d.SetShape(pcbnew.SHAPE_T_CIRCLE)
d.SetCenter(pcbnew.VECTOR2I(pcbnew.FromMM(CX - 5.8), pcbnew.FromMM(CY + 8.0)))
d.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(CX - 5.5), pcbnew.FromMM(CY + 8.0)))
d.SetLayer(F); d.SetWidth(pcbnew.FromMM(0.15)); d.SetFilled(True)
b.Add(d)
txt("OUT", -9.4, 5.2, F, 0.8)
txt("PGO", 9.4, 5.2, F, 0.8)
txt("SJ_3V3", -8.6, 2.7, F, 0.8)
txt("SJ_PU", 16.3, -2.3, F, 0.8, 90)
txt("SJ_DIR", 6.6, -6.3, F, 0.8)
txt("GND", 11.5, -8.5, F, 0.8)
txt("VCC", 4.4, -8.5, F, 0.8)
# back labels (mirrored automatically when plotted)
for x, s in zip((3.81, 1.27, -1.27, -3.81), ("VCC", "GND", "SDA", "SCL")):
    txt(s, x, 10.0, B, 0.8, 90)
txt("NEMA 17 AS5600 ENCODER", 0, -8.0, B, 1.1, 0, 0.18)
txt("31 x 31 mm M3 pattern", 0, -6.2, B, 0.9)
txt("I2C addr 0x36", 0, 13.0, B, 0.9)
for fp in b.GetFootprints():
    if fp.GetReference() in ("TP1", "TP2", "JP3"):
        fp.Reference().SetVisible(False)
b.Save(P)
print("silk added")
