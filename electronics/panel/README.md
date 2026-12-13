# Front panel A1

[Fascia cable route, retainers and apron](../fascia/)

![3D view of the key panel](preview.png)

[3D STEP](panel.step) · [KiCad project](panel.kicad_pro) · [Schematic](schematic.pdf) · [Layers](layers.png) · [Assembly drawing](drawing.pdf) · [Fabrication files](fab/) · [Installed CAD](mount/mount.step) · [Replacement prints](mount/)

A single 116 × 20 × 1.6 mm two-layer board sits behind the [hanging machine](../../docs/pocket-lift.md) fascia. All nine fitted components face the operator. The switch axes remain at X 112, 141 and 170 mm. The green indicator is at X 88. All four centres are at Z 79. The original key legends and panel face positions are unchanged.

## Electrical interface

Use a pin-for-pin **3.3 V** harness. With the component side facing you and LOAD to the left of PAUSE, J1 accepts its plug from the left. Pin 1 is the top signal pad. Check continuity by pin number before plugging either end in.

| J1 | Net | Function |
|---:|---|---|
| 1 | GND | Common return |
| 2 | 3V3 | Supply from the motion board |
| 3 | LOAD_N | SW1 requests a sheet |
| 4 | PAUSE_N | SW2 requests a controlled pause |
| 5 | PEN_N | SW3 requests a change of pen height |
| 6 | STATUS | High sources D1 through R4 |

A switch grounds its line directly. Configure the three motion-board pins as inputs. Each 10 kΩ pull-up draws 0.33 mA while held, above the [Omron reference minimum](https://components.omron.com/system/files/2023-01/datasheet_pdf/A162-E1.pdf) of 10 µA at 1 V and below its 1 mA rated-load range. Validate low-current switching over life. The datasheet gives up to 5 ms bounce. Start with 10 ms stable samples on both edges and require release before a second action. Avoid automatic restart on reconnection. A pause request cannot serve as an emergency stop.

For the [specified LED](https://jlcpcb.com/partdetail/Hubei_KentoElec-C2297/C2297), 2.6–3.1 V at the catalog test current gives an illustrative 0.2–0.7 mA through 1 kΩ from 3.3 V. Actual forward voltage at low current and the GPIO high level will differ. Test visibility through the diffuser. Check for false button events with all motors running. There is no dedicated ESD suppression or cable fault detection on this board.

## Assembly check

LCSC part identities, JLCPCB listings and public EasyEDA land drawings checked on 13 December 2026. Verify stock and rotation in the assembler preview before approving production. All placements are top side. The angles are counterclockwise from the catalogue orientation. The symbols' pad numbers alone can be misleading.

| Reference | Exact order reference and assembly listing | Orientation audit |
|---|---|---|
| J1 | [JST SM06B-SRSS-TB(LF)(SN), C160405](https://www.lcsc.com/product-detail/C160405.html) · [JLC](https://jlcpcb.com/partdetail/JST-SM06B_SRSS_TB_LF_SN/C160405) | [Pin 1 upper left at zero](https://image.easyeda.com/component_svgs/prod/6e03744f145b4c1c90317a72d8353db9.svg?t=1719192603). Rotate 270° to face left. Both mechanical pads are unsignalled. |
| SW1–3 | [Omron B3U-1000P, C231329](https://www.lcsc.com/product-detail/C231329.html) · [JLC](https://jlcpcb.com/partdetail/B3U-1000P/C231329) | [Horizontal terminals](https://image.easyeda.com/component_svgs/prod/ae8401fad3d345eb87e9bb360bc4f571.svg?t=1743097596), 0°. Buy the version without locating pegs. |
| D1 | [Kento KT-0805G, C2297](https://www.lcsc.com/product-detail/C2297.html) · [JLC](https://jlcpcb.com/partdetail/Hubei_KentoElec-C2297/C2297) | [Minus on the left at zero](https://image.easyeda.com/component_svgs/prod/82605a93a0be4c79a27d82f67f2aca29.svg?t=1729150223). Rotate 180° so **cathode faces right**. EasyEDA calls that electrode 2, KiCad calls it 1. |
| R1–3 | [UNI-ROYAL 0603WAF1002T5E, C25804](https://www.lcsc.com/product-detail/C25804.html) · [JLC](https://jlcpcb.com/partdetail/0603WAF1002T5E/C25804) | [10 kΩ](https://image.easyeda.com/component_svgs/prod/398691f1f785460098bbe5ee6590333c.svg?t=1704977706), 270°, vertical. |
| R4 | [UNI-ROYAL 0603WAF1001T5E, C21190](https://www.lcsc.com/product-detail/C21190.html) · [JLC](https://jlcpcb.com/partdetail/21904-0603WAF1001T5E/C21190) | [1 kΩ](https://image.easyeda.com/component_svgs/prod/398691f1f785460098bbe5ee6590333c.svg?t=1730984720), 0°, horizontal. |

No rotation offsets from KiCad are indicated by these diagrams. The library drawings use slightly different land sizes. For example, the J1 retention pads are 1.2 × 1.8 in the KiCad footprint following the [JST pattern](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf), versus 1.5 × 2.0 in the catalogue. The pin row and mounting centres agree. The drawings cannot prove pick-and-place feeder orientation.

## Mechanical fit

1. Print both replacement fascia halves, all three keys, one translucent diffuser and four copies of `panel_clip0.stl`. Keep the 0.4 mm centre joint. Check the 1.2 mm wall under the plug recess and clear any supports under the key flanges. Tap the Ø1.6 blind pilots M2, checking pilot depth on scrap first.
2. Insert each key from behind. Add a compliant Ø2 × 0.9 mm pad including adhesive at the centre of its back. The rear shoulders capture the cap. Nominal free clearance is 0.05, followed by 0.15 switch travel. The two outer feet stop at 0.38 total movement against the PCB. This assumes the pad can take about 0.18 compression. The [Omron switch](https://components.omron.com/system/files/2023-01/datasheet_pdf/A162-E1.pdf) specifies 0.05–0.35 pretravel and a nominal 1.5 N operating force. Match each pad to its actual switch. Verify a clean click, no preload and reliable release. Adjust thickness in small increments before committing to adhesive. Reject any cap that bottoms on the switch body or rocks into a neighbouring key.
3. Fit the light guide from behind. The flange and two feet hold it clear of the LED. The component plane is at Y −81.4, supported by eight printed bosses. Fit eight M2 × 5 screws from the back through the board's Ø2.2 holes. Use heads up to Ø3.8 × 2 and tighten evenly without bowing the board. Check free movement again with the guards fitted.
4. Use [JST SH](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf) SHR-06V-S housings and SSH-003T-P0.2-H terminals with AWG 28–32 wire, 0.4–0.8 mm insulated OD. Prefer a preterminated **600 mm** straight-through six-way loom for the trial. Allow approximately 264 mm across the fascia to the left, 55 mm down, 100 mm rearward and 95 mm inwards, leaving about 86 mm for turns and service. Measure against the actual board before cutting.
5. Keep the six wires in one layer along the recessed exit, through the four printed clips on the left fascia. Fit two M2 × 6 screws per clip. The CAD reserves 6.4 × 1.2 for the wires, ending at X −193. Turn down beyond the paper width, secure the remaining loom to fixed supports and leave a service loop clear of the lever, sensor and pinch points. Unplug by the housing before removing the fascia. Check clearance through full travel. The final drop to the motion board, bend radii, protection at the cable pass-through and any extra restraints remain installation details.

## Verification

KiCad 9.0.8 reported no ERC, DRC, unconnected or parity errors. All nine standard library STEP models loaded. The [fit check](fit.py) validates board hole locations, overlays the models on a 1.6 mm board envelope and checks 457 solids in draw and eject states plus 201 exit lift intervals. Three nominal travel positions per key check actuator geometry using a moving plunger envelope and constant-volume pad. The result does not predict switch force, printed tolerances or silicone stiffness. The printed parts and wiring have had no physical trial.

Run `/usr/bin/python3 electronics/tools/publish.py --check panel` with KiCad's Python bindings for an electrical check. Run `.cad-env/bin/python electronics/panel/fit.py` with CAD and simulation dependencies, `kicad-cli` and the KiCad 9 STEP libraries on the search path. For a fresh design only, `/usr/bin/python3 electronics/panel/design.py` regenerates the project and overwrites hand edits.
