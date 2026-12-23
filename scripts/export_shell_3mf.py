#!/usr/bin/env python3
"""4 x P_NEMA17_Encoder_Shell on one Bambu Lab P2S plate, PLA, 0.4 mm nozzle, supports off."""
import sys, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_cad as g
import generate_shell as sh
from build123d import Rot
from build123d import export_stl
import trimesh

out = g.CAD / "NEMA17_Shell_P2S_PLA_0.4.3mf"
stl = g.ROOT / "tmp" / "shell_print.stl"
export_stl(Rot(180, 0, 0) * sh.shell_part(), str(stl))
base = trimesh.load(stl)
ns = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
ET.register_namespace("", ns)
model = ET.Element(f"{{{ns}}}model", unit="millimeter", attrib={"xml:lang": "en-US"})
ET.SubElement(model, f"{{{ns}}}metadata", name="Title").text = "NEMA 17 encoder protective shell x4 - Bambu Lab P2S, PLA, 0.4 mm nozzle, supports OFF"
ET.SubElement(model, f"{{{ns}}}metadata", name="Application").text = "BambuStudio"
res = ET.SubElement(model, f"{{{ns}}}resources")
build = ET.SubElement(model, f"{{{ns}}}build")
spots = [(78, 78), (136, 78), (78, 136), (136, 136)]
for i, (x, y) in enumerate(spots, 1):
    m = base.copy()
    m.apply_translation([x - m.bounds[:, 0].mean(), y - m.bounds[:, 1].mean(), -m.bounds[0][2]])
    obj = ET.SubElement(res, f"{{{ns}}}object", id=str(i), name=f"P_NEMA17_Encoder_Shell_{i}", type="model")
    me = ET.SubElement(obj, f"{{{ns}}}mesh")
    vs = ET.SubElement(me, f"{{{ns}}}vertices")
    for v in m.vertices:
        ET.SubElement(vs, f"{{{ns}}}vertex", x=f"{v[0]:.4f}", y=f"{v[1]:.4f}", z=f"{v[2]:.4f}")
    ts = ET.SubElement(me, f"{{{ns}}}triangles")
    for f in m.faces:
        ET.SubElement(ts, f"{{{ns}}}triangle", v1=str(f[0]), v2=str(f[1]), v3=str(f[2]))
    ET.SubElement(build, f"{{{ns}}}item", objectid=str(i))
    print(i, m.is_watertight, [round(float(a), 2) for a in m.bounds.flatten()])
ct = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
cfg = '''<?xml version="1.0" encoding="UTF-8"?>
<config>
  <plate>
    <metadata key="plater_id" value="1"/>
    <metadata key="plater_name" value="NEMA17 spacers x4"/>
    <metadata key="locked" value="false"/>
  </plate>
</config>
'''
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", ct)
    z.writestr("_rels/.rels", rels)
    z.writestr("3D/3dmodel.model", ET.tostring(model, encoding="utf-8", xml_declaration=True))
print(out, out.stat().st_size)
