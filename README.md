# NEMA 17 rear magnetic encoder (AS5600)

A thin 42 × 42 mm PCB that screws onto the four rear M3 holes of a standard NEMA 17 stepper and reads shaft angle with an AS5600 magnetic sensor. A 4-pin JST-PH cable leaves the side of the board. An optional 3D-printed PLA shell covers the PCB and is held by the same four corner screws. The board is ordered assembled from JLCPCB.

![PCB layout](docs/pcb_layout.png)

## Specs

| Item | Value |
| --- | --- |
| Board | 42.0 × 42.0 mm, R3 corners, 2-layer 1.6 mm FR4, blue |
| Mounting | 4 × Ø3.2 mm holes on the 31.0 × 31.0 mm NEMA 17 rear pattern |
| Sensor | AS5600-ASOM, SOIC-8, centered over the shaft, 12-bit (4096 counts/rev), I2C address 0x36 |
| Parts side | All SMT parts on the outer face, so the 1.6 mm PCB sits between the magnet and the chip |
| Connector | Right-angle JST-PH 2.0 mm 4-pin (VCC, GND, SDA, SCL), exits the side |
| Solder option | 4 × 2.54 mm plated pads next to the connector, labeled on both sides |
| Supply | 3.3 V by default (SJ_3V3 bridged). Cut SJ_3V3 open for 5 V |
| Height above motor | 1.6 mm PCB + 5.5 mm JST housing ≈ 7.1 mm without spacer (≈ 9.1 mm with the 2.0 mm spacer) |
| Protective shell | 42.0 × 42.0 × 7.9 mm PLA, R3 corners, 1.8 mm walls and roof; top of shell 9.5 mm above the motor rear face |
| Air gap | AS5600 typical 0.5–3 mm, field 30–90 mT |

## Magnet and air gap

The AS5600 is on the outer face, so the magnet-to-chip distance is:

`gap = (distance from magnet face to the motor rear face, positive if recessed) + 1.6 mm PCB + spacer thickness`

**Single-shaft motors with the rear shaft end recessed (Finn's arm motors, about 3–4 mm recessed): mount the PCB directly on the motor. Do not use the spacer.** Glue the diametric magnet centered on the recessed shaft end.

| Recess | Magnet thickness | Gap to chip side of PCB |
| --- | --- | --- |
| 3.0 mm | 2.0 mm | 2.6 mm |
| 3.5 mm | 2.5 mm | 2.6 mm |
| 4.0 mm | 3.17 mm | 2.4 mm |
| 4.0 mm | 2.0 mm | 3.6 mm (too far) |

Target: magnet face 0–1.2 mm below the rear face. Measure the recess with calipers and pick the magnet thickness to suit. Check with the test sketch: it should print `OK`, and AGC should sit roughly mid-range.

**Dual-shaft motors with a protruding rear shaft:** use the printed spacer so the magnet does not hit the PCB. Spacer thickness = shaft + magnet protrusion past the rear face + 0.3–0.8 mm. The default spacer is 2.0 mm.

Center the magnet within 0.25 mm of the chip center (datasheet limit for a 6 mm magnet). The magnet must be **diametric** (poles on the sides), not axial.

![Stack-up](docs/assembly_stackup.png)

## Protective shell

`CAD/Parts/P_NEMA17_Encoder_Shell.step` is a PLA cover that sits directly on the PCB and is clamped by the same 4 × M3 corner screws.

- 42.0 × 42.0 mm, R3 corners (same outline as the PCB), 7.9 mm tall above the PCB top face, so 9.5 mm above the motor rear face.
- 1.8 mm walls and roof. The inside pocket ceiling is 6.1 mm above the PCB, 0.6 mm over the 5.5 mm JST-PH header.
- 4 × Ø3.2 mm holes on the 31.0 mm pattern, each with a Ø6.2 × 3.2 mm counterbore so the M3 DIN 912 head (Ø5.5 × 3.0 mm) sits 0.2 mm below the top.
- 12.0 × 6.0 mm rectangular cutout in the connector-side wall, open at the bottom edge, so the JST-PH plug or soldered edge wires can be plugged and unplugged with the shell on.
- Print it upside down (roof on the bed) from `CAD/NEMA17_Shell_P2S_PLA_0.4.3mf`: 4 shells, PLA, 0.4 mm nozzle, supports off. The only downward faces are the counterbore shoulders, a 1.5 mm overhang, and the 12 mm bridge over the cutout.

Interference check (`scripts/check_shell.py`) between the shell, PCB, JST-PH header and plug, AS5600, the 4 M3 screws and the motor rear face: 0.000 mm³.

### Screw length

The rear M3 screws are the motor's case through-bolts, so keep the motor clamped: swap them **one at a time** for longer M3 DIN 912 screws.

| Build | Extra length over the stock rear screw |
| --- | --- |
| Bare PCB on the rear face | +1.6 mm, so about 2 mm longer |
| PCB + 2.0 mm spacer | +3.6 mm, so about 4 mm longer |
| PCB + protective shell | +6.3 mm = 1.6 mm PCB + 7.9 mm shell − 3.2 mm counterbore, so about 6.5 mm longer (next length up in the kit) |

Measure the stock screw under its head, add the extra length, and pick the next size up. Check that the new screw still clamps the motor and does not bottom out in the thread.

## Order from JLCPCB

1. Go to jlcpcb.com and click **Order now**. Upload `PCB/production/gerbers.zip`.
2. PCB: 2 layers, 5 pcs, 1.6 mm, any color (blue matches the renders).
3. Enable **PCB Assembly**, choose **Economic**, **Top side**, assembly qty 5.
4. Upload `PCB/production/BOM_JLCPCB.csv` and `PCB/production/CPL_JLCPCB.csv`.
5. Check placement in the preview, especially U1 pin 1 and the JST connector orientation, then pay.

Solder jumpers JP1–JP3 and the through-hole pads are not placed parts. They ship as copper and need no assembly.

### Estimated cost for 5 assembled boards

| Item | USD |
| --- | --- |
| PCB, 5 pcs (typical prototype price) | ~2.00 |
| Economic PCBA setup | 8.18 |
| Stencil | 1.53 |
| Extended-part feeder loading, 2 parts (AS5600, JST) × 3.07 | 6.14 |
| SMT joints, ~24 per board × 5 × 0.0016 | ~0.19 |
| Parts, 5 boards × ~4.20 | ~21.02 |
| **Subtotal before shipping** | **~39** |

Shipping and any tax are added at checkout. JLCPCB fees were checked on its PCBA pricing page on Dec 22, 2026.

## BOM

Full list with Have/Buy and links: [`CAD/BOM.csv`](CAD/BOM.csv).

| Item | Qty | Have / Buy |
| --- | --- | --- |
| Assembled encoder PCB | 1 (5 per order) | Buy, JLCPCB |
| Diametric magnet, [K&J D42DIA 6.35 × 3.17 mm](https://www.kjmagnetics.com/d42dia-neodymium-diametric-disc-magnet) | 1 | Buy, $0.46 + shipping from $6 |
| [JST-PH 4-pin cable kit](https://www.amazon.com/Alinan-Connector-Included-Female-Ph2-0mm/dp/B0CCS5XY2Z) | 1 | Buy, $8.49 (skip if soldering pads) |
| M3 DIN 912 screws, stock rear-screw length + ~2 mm (bare PCB) or + ~6.5 mm (with shell) | 4 | Have (kit) |
| PLA protective shell | 1 | Print |
| PLA spacer (protruding rear shaft only) | 0–1 | Print |
| ESP32 DevKit V1, Dupont wires, NEMA 17 | — | Have |

## Mounting

1. Glue the diametric magnet centered on the rear shaft end.
2. Put the PCB on the rear face, parts facing out, connector toward the side where the cable should leave. Add the spacer only for a protruding rear shaft.
3. Optional: put the PLA shell over the PCB, cutout on the connector side.
4. Replace the motor's rear screws one at a time with longer M3 screws (see Screw length). Do not overtighten.
5. Plug in the JST-PH cable through the shell cutout, or solder wires to the pads.

## Wiring

| Encoder | ESP32 DevKit V1 |
| --- | --- |
| VCC | 3V3 |
| GND | GND |
| SDA | GPIO21 |
| SCL | GPIO22 |

![Wiring](docs/wiring_to_mcu.png)

![Schematic](docs/schematic.png)

Jumpers:

- **SJ_3V3** (JP1): bridged = 3.3 V. Cut the bridge for 5 V.
- **SJ_PU** (JP2): bridged = 4.7 kΩ pull-ups on SDA/SCL. Cut it if the bus already has pull-ups.
- **SJ_DIR** (JP3): bridged to GND = angle increases clockwise. Move the bridge to VCC for counterclockwise.
- **OUT** and **PGO** pads are optional test pads.

## Firmware

Open `firmware/nema17_encoder_test/nema17_encoder_test.ino`, select ESP32 DevKit, and open Serial Monitor at 115200. It prints raw angle, degrees, AGC, magnitude, and magnet status. Compiled for ESP32 core 4.0.0 and Arduino Uno.

## Files

```
CAD/
  NEMA17_Encoder_Assembly.step              direct mount on recessed-shaft motor, with protective shell
  NEMA17_Encoder_Assembly_With_Spacer.step  with 2.0 mm spacer
  Assembly_Exploded.png
  BOM.csv
  NEMA17_Spacer_P2S_PLA_0.4.3mf             4 spacers, PLA, 0.4 mm nozzle, supports off
  NEMA17_Shell_P2S_PLA_0.4.3mf              4 protective shells, roof down, PLA, 0.4 mm nozzle, supports off
  Parts/                                    shell, spacer, PCB, magnet, motor reference, screw
PCB/
  nema17-encoder.kicad_pro / .kicad_sch / .kicad_pcb
  production/gerbers.zip, BOM_JLCPCB.csv, CPL_JLCPCB.csv
docs/                                       pcb_layout, schematic, assembly_stackup, wiring_to_mcu
firmware/nema17_encoder_test/
```

CAD is metric STEP. Print the shell and spacer in PLA, supports off.

Shell CAD: `scripts/generate_shell.py`. Interference check: `scripts/check_shell.py`. Shell 3MF: `scripts/export_shell_3mf.py`. Renders with the shell: `scripts/render_stackup_shell.py`.

KiCad 9 ERC: 0 violations. DRC: 0 violations, 0 unconnected.
