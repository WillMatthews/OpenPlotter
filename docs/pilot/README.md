# External DC pilot · A1

An optional 12 V board for a **supervised bench trial** of the [power interruption and restart circuit](../../electronics/power/pilot.md). It fits in a separate insulated low-voltage box within reach. The aim is to disconnect both controllers, limit initial charging current and require a new press after an interruption. This is single-channel hardware with no safety rating. A welded relay, stuck transistor or damaged cable can defeat the cutoff. Disconnect the adapter and any USB supplies before accessing the machine.

![KiCad rendering of the assembled external pilot](preview.png)

[Project](pilot.kicad_pro) · [Schematic](schematic.pdf) · [Assembly drawing](drawing.pdf) · [Layer SVGs](layers/) · [STEP](pilot.step) · [Gerbers and drills](fab/gerbers.zip) · [LCSC BOM](fab/bom.csv) · [Placement](fab/placements.csv) · [Six additional parts](hand.csv)

**Do not order from this study yet.** The board has passed the digital checks below. No power-up, contact life, pulse, cable or thermal results have been measured. The 19 boards in the pocket machine are unchanged. This board adds a twentieth only if the external pilot is chosen.

## Harness

![Top view of all six connectors, positive terminals, switches and load taps](wiring.svg)

View the component face with the three green terminals along the top. Left to right they are **J1, J3, J2**. Each terminal's pin 1 is on the right. Wires enter from the top edge. The white headers across the bottom are J4, J5 and J6 with pin 1 on the left. Mark both ends of every wire. Verify each conductor and fuse with power disconnected.

| Board | Left to right in this view | Off-board connection |
|---|---|---|
| J1 input | 2 GND · 1 P0 | Sleeve and fused centre of the external 12 V socket. Fit F0 4 A at the inlet. No reverse-polarity protection. |
| J3 precharge | 2 RAMP · 1 BUS | Only the two leads of the insulated, heat-sunk ARCOL HS50 3R3 J. **Neither is ground.** Keep both short. |
| J2 output | 2 GND · 1 BUS | Common return and switched bus to F1 and the two buck inputs. No separate supply here. |
| J4 STOP | 1 STOP_F · 2 SENSE · 3 empty | Two sides of the normally closed red APEM 1212C6. F4 feeds pin 1. Opening STOP breaks the coil feed independently of logic. |
| J5 ARM | 1 ARM_RET · 2 RAW_ARM | Two sides of the momentary normally open 1213C2. Each wire has 1 kΩ in series on the board. Use a dry contact. |
| J6 monitor | 1 MON_X · 2 MON_A · 3 MON_B · 4 empty | Scaled taps below. No ground, supply, USB or direct voltage input on this connector. |

Follow the [external adapter, fuses, load wiring and capacitor instructions](../../electronics/power/). Use only a factory-made isolated 12 V adapter and lead. Keep raw distribution and RP runs paired in rated 18 AWG stranded copper. Check actual termination capacity, pull retention, polarity and temperature. As a planning example, a 0.30 m pair each way at 21 mΩ/m per wire adds about 13 mΩ cold. Include the terminals, fuses and contacts in measured loop resistance. Keep mains outside the assembly.

Use one each [JST XHP-3, XHP-2 and XHP-4 with seven SXH-001T-P0.6 contacts](../../electronics/loom/). Trial 22 AWG for STOP and 26 AWG for ARM and the three monitor wires. Check insulation diameter against the [XH drawing](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf). Use short, restrained button pairs inside the box. Route monitor wires beside their corresponding returns, away from phases and switch nodes. Avoid any shared plugs with the machine harness. Measure final routes including strain relief before cutting.

| J6 | Positive tap at the load | Upper resistor at that tap, 1%, ¼ W | Trip estimate |
|---|---|---:|---:|
| 1 | Motion A.J1.1 after F1 2 A and DX | R20 24 kΩ | 8.48 V |
| 2 | Motion A.J2.1 after buck A and F2 3 A | R21 8.66 kΩ | 4.66 V |
| 3 | Transport B.J3.1 after buck B and F3 3 A | R22 8.66 kΩ | 4.66 V |

The three resistors must precede the thin wires. Insulate each joint. R11–13 provide the lower 10 kΩ arms locally. For **Motion alone**, omit buck B, F3 and the K2 circuit. Feed R22 from the same A.J2.1 tap as R21 through its own resistor. Joining the two monitor pins directly changes their ratios. For assisted Transport retain the external K2 reed coil on B5 with DK across it, band to B5. Only the isolated K2 normally open contact goes to B.J14. It reports voltage presence. It cannot establish mechanical state.

## Circuit review

The [reference connection schedule](../../electronics/power/pilot.csv) uses functional names. The following details govern this PCB.

- P0 supplies the logic continuously. [F4 JFC1206-0500TS](https://jlcpcb.com/partdetail/Shenzhen_JDTFuse-JFC12060500TS/C54934512) adds a 500 mA fuse before the STOP cable. F0 alone is 4 A and the XH rating is 3 A with 22 AWG. Test coordination with the actual supply. F4 cannot protect against a short across the button itself. R25 adds 1 kΩ between J5.1 and ground. With R15, R1 and a closed ARM the key settles at about 4.1% of P0. Both resistors are ¼ W, with 0.153 W at 12.36 V across one.
- [TL7712ACP](https://www.ti.com/lit/ds/symlink/tl7702a.pdf#page=3) pin 6 sources reset, pin 5 is unused. It watches SENSE after the STOP contact. Check the 10.6–11.0 V falling threshold **there**. At low line a predicted P0 around 11.35 V leaves only 0.35 V to the high trip corner. Measure F4 and switch drop including coil current. Keep reset asserted at startup long enough to ignore a held ARM. CT at 10 µF gives about 130 ms typical before allowing for bias. [CD40106BE](https://www.ti.com/lit/ds/symlink/cd40106b.pdf) makes the ARM edge for [CD4013BE](https://www.ti.com/lit/ds/symlink/cd4013b.pdf). Neither switch has digital event qualification.
- [G5LE-14 DC12](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g5le.pdf#page=3) uses 1 common, 3 normally open, 4 normally closed left unconnected, 2 coil positive and 5 coil negative. Check its **bottom view** with an ohmmeter. D1 and D2 are SS14, bands to coil positive. D2 recirculates current on opening, slowing release. Measure contact release and contact bounce. Q1 and Q3 are [2N7002](https://jlcpcb.com/partdetail/2N7002/C8545), 1 gate, 2 source, 3 drain. The nominal 33 mA coil current sits below the 115 mA listing. D3–8 use [1N4148WS](https://jlcpcb.com/partdetail/2485-1N4148WS/C2128), band at pad 1.
- [TL431BCLPG](https://www.onsemi.com/pdf/datasheet/tl431-d.pdf) pin 2 is anode, 1 reference joins 3 cathode. Form the outer leads to 2.54 mm pitch with support. R4 supplies about 2.9 mA at 12 V. [LM339N/NOPB](https://www.ti.com/lit/ds/symlink/lm339-n.pdf#page=3) outputs 1, 2, 13 and 14 pull GOOD low on any undervoltage. R23 is 30 kΩ here to use a stocked value, raising BUS trip from 9.66 to 9.98 V. The same ±0.5% reference, ±10 mV input and opposing 1% resistor screen gives 9.74–10.22 V. Include temperature and return shifts separately. A 100 mV rise of the remote ground could conceal a 100 mV shortfall.
- Q2 [AO4407A](https://www.aosmd.com/sites/default/files/res/data_sheets/AO4407A.pdf) places sources 1–3 on RAMP, gate 4 on PASS_GATE and drains 5–8 on BUS. This body diode orientation blocks premature forward bypass and allows reverse current from BUS toward RAMP. R5 and R24 command about −10.9 V gate to source at 12 V. C9 connects to source. At 4 A, 13 mΩ at −10 V gives 0.21 W conduction at the datasheet test conditions. Check hot resistance, switching dissipation and safe operating area on measured waveforms. A shorted Q2 removes precharge. An open Q2 can leave RP carrying the load.
- R5, R15, R16, R18, R19 and R25 use 1206. The other on-board resistors use 0603. Even the full 12.36 V across 3.3 kΩ is 46 mW. Verify temperature derating. [C8](https://jlcpcb.com/partdetail/C50254) is 2.2 µF 50 V X7R, local to the timing circuit. Transport also has a C8 with a different function. Check effective capacitance of C5, C8 and C9 under bias.

### Why the first run needs a scope

At 11.64 V, 3.465 Ω ballast and 0.18 Ω path, up to 0.389 A steady precharge load can pass the high BUS threshold. Yet closing a bypass abruptly into a 120 mΩ loop with the same ballast exceeds 5 A above **0.167 A** initial load. A good voltage indication cannot guarantee acceptable inrush. Keep drives idle. Measure initial current, current immediately before handover, differential across RP, Q2 gate and source, rail dips and pulse duration. Reject supply cycling or excessive current. A direct short could dissipate nearly 49 W in RP until release. Mount it on a separate guarded heat spreader using the [HS instructions](https://www.mouser.com/datasheet/2/303/HS_Datasheet3-779273.pdf#page=2).

The 100 kΩ / C8 nominal 50% crossing is 152 ms. An exploratory 0.88–2.64 µF effective range, 1% resistor and 30–80% crossing gives **31–429 ms**. During this interval branch faults are masked. Test fast re-presses before C8 fully discharges. K1 alone allows up to 100 mΩ initial contact resistance, exceeding the original 80 mΩ switched-path assumption. Under the [power model](../../electronics/power/power.py), changing this path from 80 to 160 to 240 mΩ reduces low-line buck input from 11.13 to 10.90 to 10.66 V. Measure drop at load and after endurance testing.

| Trial with current-limited source and dummy loads | Required result |
|---|---|
| Apply, interrupt, restore with ARM released and held | No re-energisation until a fresh press. Sweep dip depth and width including converter dropout. |
| Open STOP or either of its wires during ramp and run | Coil releases independently. No restart on closure, even with ARM held. |
| Disconnect each scaled tap during startup and after handover | No bypass with a bad branch. Latch drops at delay expiry or promptly after a running fault. |
| Drop BUS alone, then restore | Bypass and K1 release. No cycling. Verify at all source and load extremes. |
| Test external USB paths, one at a time with drives disconnected | No retained actuator power or backfeed. Verify discharge, J14 opening, controller reset and headroom at the pen cable. |

Repeat the [full qualification sequence](../../electronics/power/pilot.md) before coupling. Never deliberately short a rail. A short of RAW_ARM to ground can simulate a press. A bridged STOP, failed supervisor, shorted sense line to a healthy rail or welded K1 can mask a fault. Short dips can escape detection. A detected reset must invalidate the job and require intervention. Verify regenerated voltage at Motion and disconnect USB during powered trials.

## Placement and price

![Front, back and both copper layers](layers.png)

Two layers, 1.6 mm nominal board, 92 × 72 mm, four Ø3.2 mm mounting holes 5 mm from each edge. Use insulating standoffs and washers. Reserve at least 6 mm below and trial 35 mm above for header plugs and wire bends. Leave screwdriver access above the terminal edge. Cable exit and RP space are additional. STEP uses the lower-left fabrication origin. Its 56 solids span Z −1.905 to 20.695 mm including the board. No enclosure fit is claimed.

The [KiCad XH models](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf#page=2) have a jog in their tails. The rigid STEP reports small intersections at the three header holes, 0.051–0.0664 mm³ per header, within the first 0.64 mm of board depth. The 1.00 mm footprint holes are at the upper end of the indicated 0.9 +0.1 mm range. **Verify actual plated diameters and insertion on a sample.** Check any interference before soldering. Other STEP pairs show no overlap over 0.001 mm³. J1–3 reuse the [Motion terminal pattern](../../electronics/motion/Motion.pretty/) with 1.4 mm holes, 5.00 mm pitch and a Phoenix proxy body. Confirm [C474881](https://jlcpcb.com/partdetail/C474881) envelope, wire range, terminal rating and pin section separately. A 5.08 mm substitution needs review.

The board uses 3 mm power trunks, multiple 0.60 mm Q2 connections and 0.20 mm signals with a 0.18 mm clearance rule. A rear strip along the terminals is reserved for return current. Check the assembled 35 µm copper trial under sustained load including the transitions into relay pads, FET and terminals. The STEP export is a mechanical approximation.

| Increment above ordinary distribution | Single fitted unit estimate |
|---|---:|
| 43 SMT placements including F4 | US$0.7704 |
| 6 through-hole connectors in the same placement list | US$0.4394 |
| Hand-fit K1 and U1–5, including £0.50 U5 allowance | £5.205 ex VAT |
| **Whole pilot option, Motion alone**, including the above | **£26.97 + US$1.21** |
| **Whole pilot option, assisted**, including K2 | **£32.03 + US$1.21** |

Choose one whole option **in place of** the perfboard supervisor. These estimates retain its external controls, heat spreader allowance and RP, replace the transistor purchases and £6 loose-parts allowance, add £1 for three tap resistors and DK, and count £0.404 ex VAT for the mating plugs and contacts at [loom](../../electronics/loom/) unit prices. UK totals include assumed 20% VAT on ex-VAT lines. Use loom spares when available. Prices are snapshots from [UK parts](../../electronics/power/parts.csv), [hand fit](hand.csv), [JLC catalogue](../../electronics/assembly/catalogue.csv) and [additional records](extra.csv). They exclude bare boards, setup, placement, extended feeds, manual insertion service, attrition, order minima, shipping and taxes on USD items. A one-off service fee can dominate the installed silicon cost. Compare a bare board and local assembly before choosing.

Use both BOMs. The machine-placement file contains 49 references. The six hand-fit components remain in the schematic and model but are deliberately excluded from that export. Verify the top-side preview including Q2 pin 1, Q1/Q3 gate, cathode bands and terminal mouths. No design has been submitted to a vendor.

## Reproduction

Use KiCad 9 with its matching standard libraries and STEP models, Python with pcbnew, Pillow and ReportLab, the [shared tools](../../electronics/tools/), and a C++17 compiler for regeneration. Run in this folder. The first command replaces editable files, so skip it for a manual KiCad edit.

```sh
/usr/bin/python3 layout.py
/usr/bin/python3 release.py --check
/usr/bin/python3 release.py
/usr/bin/python3 audit.py
python3 fit.py  # separate CadQuery environment
```

The released project passed ERC, DRC and schematic parity with no warnings. The independent schedule check covers 167 numbered pads, 49 placements and six hand components. It also checks the archive, directional part rotations, the return strip and 24 vias with minimum 0.215 mm annulus-to-SMD-rectangle separation. The 64 reset, STOP and monitor combinations exercise a logical model. They cannot establish analogue timing or demonstrate fault tolerance.
