# Grit-wheel A4 pen plotter spec

Dec 13, 2026 · @William Alexander Matthews

## Purpose and goals

Build a compact, fully enclosed, grit-wheel (moving-paper) pen plotter for A4 sheets that lives on a shelf above a desk. It should look and behave like a 1980s HP 7475A, built with modern parts. The implementer produces CAD, a bill of materials, firmware configuration and host software, all buildable by one person with a 3D printer and basic tools.

**Goals**

- Plot on A4 (210 × 297 mm) fed in landscape, with a usable area of at least 280 × 195 mm.
- Moving-paper Y axis using grit drive rollers and sprung pinch rollers; moving-pen X axis.
- Fully enclosed body. Only the paper slot, controls and connectors are exposed.
- Wireless control, so only a power cable leaves the shelf.
- Line quality comparable to an AxiDraw or NextDraw: repeatability ≤ 0.1 mm, no visible stepping on curves.
- Takes common pens (fineliners, gel pens, Sharpie Fine, fountain pens) through swappable printed adapters.

**Non-goals for version 1**

- No pen carousel or automatic pen change. Design so one can be added later.
- No cutting, laser or engraving.
- No paper larger than A4, and no roll feed.
- No automatic sheet feeder.

## Physical envelope and shelf constraints

The machine must fit on a wall shelf above a desk. Paper enters and leaves from the front, and it never needs room behind the machine.

| Parameter | Target | Notes |
| --- | --- | --- |
| Body width (mm) | ≤ 420 | 297 mm paper plus side frames and drive |
| Body depth (mm) | ≤ 180 | Excludes paper overhang |
| Body height (mm) | ≤ 130 | Including feet |
| Shelf depth assumed (mm) | 250 | Confirm against the real shelf (open question) |
| Rear clearance needed (mm) | 0 | The back can sit against the wall |
| Front paper overhang (mm) | ≤ 220 | At the extreme of Y travel, overhanging the shelf edge |
| Mass (kg) | 3–5 | Heavy enough to resist reversals |
| Power | 24 V DC external brick, UK plug | Single barrel or XT30 inlet |

**Paper path rule.** Origin (Y = 0) is at the rear limit of the paper. The sheet is inserted from the front, with its leading edge going in first and stopping at a paper-edge sensor. During plotting it only ever moves forward of that point, so any overhang is at the front, past the shelf edge. A rear exit slot is optional: if one is included, a printed curved guide must turn the paper downward behind the shelf.

**Height and loading.** The shelf is roughly at eye level. Loading is front-facing and one-handed: a lever (or a motorised cam) lifts the pinch rollers, the sheet goes in against a left-hand edge guide, and the lever drops.

## Mechanical design

The paper drive is the hard part and must be proven before anything else is built. Use off-the-shelf vinyl-cutter grit and pinch rollers rather than making custom grit surfaces.

### Paper drive (Y axis)

- **Drive shaft:** one solid steel shaft, 8–10 mm diameter, running the full width and supported in two flanged bearings. Use a single shaft so both edges move together.
- **Grit rollers:** two tungsten-carbide grit sleeves (spares sold for Roland or Graphtec-clone vinyl cutters), placed under the two paper edges for A4 landscape. Their positions must be adjustable ±10 mm so US Letter can be added later.
- **Pinch rollers:** two sprung rubber or PU pinch rollers above the grit sleeves (also vinyl-cutter spares). Spring force must be adjustable and equal on both sides; target 10–20 N each, to be tuned.
- **Pinch lift:** a cam lever lifts both pinch rollers together for loading.
- **Drive:** a NEMA17 stepper drives the shaft through a GT2 belt reduction of about 3:1 (e.g. 20T to 60T). Target ≤ 0.02 mm of paper motion per microstep at 16× microstepping.
- **Platen:** a flat, low-friction platen (smooth aluminium or polished acrylic) under the pen line. It is level with the tops of the grit rollers and has a shallow groove under the pen path so the pen tip never touches metal.
- **Edge sensor:** a reflective IR sensor (e.g. TCRT5000) or a microswitch flag sits 5–10 mm behind the pinch line, to detect the leading edge and a missing sheet.

### Pen carriage (X axis)

- **Rail:** an MGN9 or MGN12 linear rail, at least 320 mm long, mounted to a stiff aluminium beam above the platen and parallel to the drive shaft within 0.1 mm.
- **Drive:** a NEMA17 stepper with a GT2 belt and 20T pulley; target 0.0125 mm per microstep.
- **Homing:** a sensorless (StallGuard) or microswitch endstop at the left end.
- **Moving mass:** keep the carriage plus pen lift under 120 g.

### Pen lift (Z)

- **Actuator:** a small push-pull solenoid, like HP's. The pen floats vertically in a low-friction sleeve, so line pressure comes from the pen's own weight plus an optional small added weight. The solenoid only lifts it.
- **Travel:** 3–5 mm, with soft landing (PWM hold current and a rubber stop) to avoid dots and bounce.
- **Fallback:** an SG90-class servo lifting a cam, if the solenoid is too noisy or bouncy.
- **Pen adapters:** a printed collar for each pen type that sets tip height so all pens reach the same plane. Provide parametric CAD for the collar.

### Frame

- Two side plates (aluminium, 3–4 mm, or thick PETG/ASA prints) tied by the drive shaft, the X beam and a bottom tie bar.
- The paper path must be square: the X rail is parallel to the drive shaft and perpendicular to the paper direction within 0.1 mm over 300 mm. Provide adjustment shims or slotted holes.
- Design so a future pen carousel can sit at the left or right end of X travel.

## Electronics and firmware

Use an ESP32 running FluidNC, so that motion control, Wi-Fi and a web UI all come from mature open-source firmware. Do not write a custom motion controller.

| Function | Part | Requirement |
| --- | --- | --- |
| Controller | ESP32 board for FluidNC (e.g. a 6-pack style or a compact 2–3 axis board) | Wi-Fi, SD card, ≥ 2 stepper sockets, one PWM/MOSFET output |
| Stepper drivers | TMC2209 × 2 (UART mode) | Quiet StealthChop; StallGuard available for X homing |
| Pen lift | Logic-level MOSFET + flyback diode, or a servo header | PWM so hold current can be lower than pull-in current |
| Paper sensor | TCRT5000 or a microswitch to a digital input | Readable as a FluidNC input or probe |
| Front panel | 2–3 buttons (Load, Pause/Resume, Pen up/down) + status LED | Mapped to FluidNC macros |
| Power | 24 V, ≥ 3 A brick; buck converter to 5 V | Fused inlet, power switch on the panel |

**Firmware behaviour**

- Pen up/down is driven by `M3`/`M5` (spindle on/off) or a custom M-code, with a configurable dwell (default 80 ms) after each change.
- **Load sequence:** with pinch rollers raised, the user inserts the sheet and presses Load. The rollers drop, and the Y axis creeps in until the edge sensor triggers. It then steps a fixed offset and sets Y = 0.
- **Eject:** drive the paper out forward when the plot ends.
- **Soft limits** match the usable plot area. A plot that exceeds the area is refused, not clipped.
- Run acceleration and speed tuning (starting points: 3000 mm/s², 150 mm/s drawing and 250 mm/s travel) and record the final values in the config.
- Deliver a complete `config.yaml` for FluidNC with comments.

## Software toolchain

The host side is a small Python package that takes an SVG to a finished plot in one command.

1. **Prepare:** vpype reads the SVG, scales and centres it to the plot area, merges and sorts lines to minimise travel, and splits colour layers.
2. **Generate:** use vpype-gcode with a profile for this machine (pen-up/down codes, dwell, origin and Y direction) to produce G-code.
3. **Send:** a Python sender streams the G-code to FluidNC over Wi-Fi (WebSocket or Telnet) with flow control, and supports pause, resume and abort.
4. **Layers:** between colour layers, raise the pen, park X at the side, and wait for a front-panel button press (manual pen change).

**Required deliverables**

- A Python package (`plotter` or similar) with a CLI: `plot file.svg --layer all --preview`.
- A preview mode that renders the toolpath to PNG with estimated time and pen-down distance.
- A vpype config file with this machine's profile.
- Optional: an HPGL shim that accepts HPGL over a TCP socket, translates it to G-code and runs it. This gives the old-school workflow (e.g. Chiplotle3) on the new machine.
- Tests for the G-code generator (units, origin, pen codes) that run without hardware.

## Enclosure and industrial design

The enclosure should read as a finished appliance in the spirit of an HP 7475A: a low, wedge-shaped body, with a hinged smoked-acrylic lid over the pen carriage and a front paper slot.

- **Construction:** 3D-printed panels (ASA or PETG, printable on a 256 × 256 mm bed) screwed to the internal frame. No load passes through the cosmetic panels.
- **Lid:** a hinged clear or smoked acrylic window over the X axis, so the plot can be watched. A magnetic catch holds it shut. Optionally, a reed switch pauses the plot when the lid opens.
- **Front:** the paper slot with a printed tray and left edge guide; the pinch-lift lever; three buttons and a status LED.
- **Rear and side:** power inlet, power switch and USB (for firmware flashing only).
- **Feet:** four rubber feet with a high-friction base so the machine does not walk on the shelf. Optionally, a bracket that screws the machine to the shelf.
- **Noise:** target under 45 dBA at 1 m while drawing. Use TMC StealthChop, a damped solenoid and foam on the platen underside.
- **Visual style:** off-white or warm grey body with a dark trim band. All CAD is parametric (FreeCAD or Onshape) so the colour, the badge and the lid can be changed.

## Indicative bill of materials

The budget is about £200–300 in parts, excluding filament and tools. Prices are approximate estimates, not quotes; the implementer must produce a sourced BOM with UK suppliers and links.

| Item | Qty | Approx. cost (£) |
| --- | --- | --- |
| Vinyl-cutter grit roller sleeves (spares) | 2 | 15–30 |
| Vinyl-cutter pinch roller assemblies with springs | 2 | 10–20 |
| Steel drive shaft 8–10 mm, ≈ 400 mm + 2 flanged bearings | 1 set | 10–15 |
| NEMA17 steppers | 2 | 20–30 |
| GT2 belt, pulleys (20T × 2, 60T × 1), idlers | 1 set | 10–15 |
| MGN9/MGN12 rail, 350 mm, with carriage | 1 | 15–25 |
| Aluminium beam / side plates | 1 set | 20–40 |
| ESP32 FluidNC controller board | 1 | 25–60 |
| TMC2209 driver modules | 2 | 10–15 |
| Push-pull solenoid (5–12 V) + MOSFET | 1 | 5–10 |
| IR edge sensor, buttons, LED, wiring | 1 set | 5–10 |
| 24 V 3 A PSU (UK) + buck converter | 1 | 15–20 |
| Acrylic lid, fasteners, feet, magnets | 1 set | 15–25 |

## Acceptance tests

The build is accepted when every test below passes on 80 gsm A4 copy paper and on 160 gsm cartridge paper.

| Test | Method | Pass criterion |
| --- | --- | --- |
| Paper tracking | Shuttle a sheet ±180 mm in Y 200 times at full speed, plotting a short tick at Y = 0 every 20 cycles | All ticks within 0.2 mm; no visible skew |
| Squareness | Plot a 250 × 180 mm rectangle and measure the diagonals | Diagonals differ by ≤ 0.3 mm |
| Repeatability | Plot the same 10 mm circle 10 times | Visually a single line; spread ≤ 0.1 mm |
| Scale accuracy | Plot a 250 mm line in X and a 180 mm line in Y | Within ±0.2 mm of nominal |
| Pen-down quality | Plot a dense hatch and a field of dots | No missed starts, no blobs or bounce marks |
| Curves | Plot circles from 2 mm to 150 mm | No visible faceting or stepping |
| Load/eject | Load and eject 20 sheets using only the front panel | 20 of 20 succeed, origin within 0.5 mm |
| Long plot | A 2-hour generative plot over Wi-Fi | Finishes without stalls, drops or drift |
| Noise | Measure at 1 m while drawing | ≤ 45 dBA |
| Shelf fit | Install on the target shelf | Fits the envelope; no walking or shelf vibration visible in lines |

## Deliverables, milestones and open questions

Work proceeds in milestones, and each one must pass its gate before the next starts. The paper drive comes first because it carries the most risk.

**Milestones**

1. **M1 – Paper drive rig.** Drive shaft, grit and pinch rollers, Y stepper and edge sensor on a bare test frame. Gate: passes the paper-tracking test.
2. **M2 – Bare motion system.** Add the X rail and pen lift to the rig, with FluidNC configured. Gate: passes the squareness, repeatability, scale and pen-down tests.
3. **M3 – Host software.** vpype profile, sender, preview, load/eject macros. Gate: plots a multi-layer SVG from one command.
4. **M4 – Enclosure.** Panels, lid, front panel and feet. Gate: passes the load/eject, noise and shelf-fit tests.
5. **M5 – Documentation.** Build guide and calibration guide. Gate: someone else could build it from the docs alone.

**Deliverables**

- Parametric CAD source and exported STEP/STL files for all custom parts.
- A sourced BOM (CSV) with UK supplier links and prices.
- A wiring diagram and pin map.
- FluidNC `config.yaml`.
- The host Python package, with tests and a README.
- A build guide, a calibration guide and the acceptance test results with photos of the test plots.
- Everything in one git repository with a clear layout (`cad/`, `firmware/`, `host/`, `docs/`).

**Open questions**

- [ ] Exact shelf depth, width and height above the desk, and whether the back is against a wall.
- [ ] Solenoid or servo for the pen lift: decide after M2 testing.
- [ ] Is a future pen carousel a real goal? This decides whether to reserve space at one end of X now.
- [ ] Is US Letter support needed, or A4 only?
- [ ] Preferred CAD tool: FreeCAD (open) or Onshape.
- [ ] Is the HPGL shim wanted in version 1?
