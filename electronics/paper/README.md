# Paper optics · A1 bench prototypes

[Receiver tolerance study](../validation/#paper-detection) finds the long beam can miss the clearing threshold. Confirm empty and blocked collector currents before enabling batch feed.

[Square-edge calibration and optical sensitivity trial](../../docs/edge-light.md)

Start with **two reflective boards under the registration line** and a manual feed. Compare readings from the same side of the page while stopping the sheet by hand. Confirm repeatability before building the rest. These boards have passed KiCad checks. No physical detection range, timing, jam prevention, double-feed detection or unattended operation has been demonstrated.

![Location of paper sensing stations on the shelf machine](locations.svg)

[Installed envelope STEP](mount/optics.step) · [Position and visibility checks](fit.py) · [Transport sequence](../../docs/transport-control.md) · [Independent seating trial](../../docs/pocket-sensors.md)

## Four small boards

| Board | Quantity for the hanging machine | Inspect | Assembly files |
|---|---:|---|---|
| [Reflect](paper-reflect/paper-reflect.kicad_pro) | 5 | [Model](paper-reflect/preview.png) · [Layers](paper-reflect/layers.png) · [Drawing](paper-reflect/drawing.pdf) · [Circuit](paper-reflect/schematic.pdf) | [Fabrication](paper-reflect/fab/) |
| [TX](paper-tx/paper-tx.kicad_pro) | 3 | [Model](paper-tx/preview.png) · [Layers](paper-tx/layers.png) · [Drawing](paper-tx/drawing.pdf) · [Circuit](paper-tx/schematic.pdf) | [Fabrication](paper-tx/fab/) |
| [RX](paper-rx/paper-rx.kicad_pro) | 2 | [Model](paper-rx/preview.png) · [Layers](paper-rx/layers.png) · [Drawing](paper-rx/drawing.pdf) · [Circuit](paper-rx/schematic.pdf) | [Fabrication](paper-rx/fab/) |
| [Analog](paper-analog/paper-analog.kicad_pro) | 1 | [Model](paper-analog/preview.png) · [Layers](paper-analog/layers.png) · [Drawing](paper-analog/drawing.pdf) · [Circuit](paper-analog/schematic.pdf) | [Fabrication](paper-analog/fab/) |

Fabrication folders contain one board per design. Small boards can require assembly rails or panelisation by the fabricator. Check the 0.8 mm option, parts availability, rotations and quote before proceeding. For a first inexpensive test, hand-populate the two registration boards and defer the other designs. The previous packaged sensor allowance in the batch estimate is a placeholder. Reprice these as substitutes, including panel, assembly fees, wire, terminals, masks and carriers.

### Connections

The **3.3 V** feed comes from the [transport controller](../transport/). Fit fine insulated pigtails with strain relief at the carrier, then a keyed 2.50 mm JST XH housing at the controller. Square J1 pad 1 is ground, 2 is 3V3 and 3 is signal where present. TX has only 1 and 2. Check the harness with a meter before connecting. J1 is a pattern of solder pads with 0.70 mm holes at 3.7 mm pitch. No plug, loose wire or wire model is fitted by the board assembler. Keep solder tails short and insulate every exposed joint.

| Detect | Transport | Detector | Optical target in machine mm |
|---|---|---|---|
| Stock | J16 + J23 | RX + TX | X −136, Z 306 across magazine |
| Left, right edge | J17, J18 | Reflect | X −120 and +120, Y 10 |
| Exit | J19 | Reflect | X 35, Y −55 |
| Drop | J20 + J24 | RX + TX | X 0, Z −166 inside cloth |
| Separator | J21 | Reflect | X 31, Z 106 looking toward Y 240 |
| Transfer entry | J22 | Reflect | X 0, Y 162 |
| Optical transmission | J6 + J25 | Analog + TX | X 40, Y 181 |

The three TX supplies are interchangeable. Receiver and reflective outputs **go low for paper** and need the transport's 10 kΩ pull-ups. J6 connects only to the ADC. It has no digital threshold on the sensor. Eight emitters with a 150 Ω series resistor and assumed 1.2 V forward drop draw about **112 mA** total at 3.3 V, plus receivers, pull-ups and control circuitry. Check loaded rail voltage and regulator headroom with all motors and servos running. Keep signal returns near their signals and away from motors.

## Assembly and polarity

| Mark | Manufacturer part | LCSC | Check before assembly |
|---|---|---|---|
| D1 | [Vishay VSMB1940X01](https://www.vishay.com/docs/81933/vsmb1940.pdf) | [C3151600](https://www.lcsc.com/product-detail/C3151600.html) | Clear IR emitter. KiCad pad 1 at left is cathode, grounded. |
| Q1 | [Vishay TEMT7100X01](https://www.vishay.com/docs/81770/temt7100x01.pdf) | [C144928](https://www.lcsc.com/product-detail/C144928.html) | Black phototransistor. KiCad pad 1 at left is emitter, grounded. |
| U1 | [TI LMV331IDBVR](https://www.ti.com/lit/ds/symlink/lmv331.pdf) | [C34731](https://www.lcsc.com/product-detail/C34731.html) | Pin 1 top left, pin 2 ground, pin 5 supply. |
| C1 | Samsung CL10B104KB8NNNC | [C1591](https://www.lcsc.com/product-detail/C1591.html) | 100 nF bypass, 0603 |
| R1, R2 | UNI-ROYAL 0603WAF1002T5E or 0603WAF1004T5E | [C25804](https://www.lcsc.com/product-detail/C25804.html) or [C22935](https://www.lcsc.com/product-detail/C22935.html) | 10 kΩ pair for Reflect and Analog, 1 MΩ pair for RX |
| R3, R4 | 0603WAF2002T5E, 0603WAF1002T5E | [C4184](https://www.lcsc.com/product-detail/C4184.html), [C25804](https://www.lcsc.com/product-detail/C25804.html) | 20 kΩ above and 10 kΩ below reference |
| R5, R6 | 0603WAF4703T5E, 0603WAF1500T5E | [C23178](https://www.lcsc.com/product-detail/C23178.html), [C22808](https://www.lcsc.com/product-detail/C22808.html) | 470 kΩ feedback, 150 Ω emitter feed |

Both optical bodies are nominally 2 × 1.25 × 0.85 mm. The generic KiCad LED 0805 models represent their footprint and approximate size. Use the polarity marks in the Vishay drawings, particularly for Q1. The publisher adds 180° for D1, Q1 and U1 compared with the KiCad footprint angles. This aligns the manufacturer pins with the EasyEDA catalogue footprints checked for these codes. Check the assembly preview again for each part before manufacture.

## Test the optical margin

- **Reflect.** Install a thin matte IR-opaque separator between the two packages and mask shiny background surfaces. Start with blank white stock. The 3.6 mm centre spacing across the registration line lets both parts see the same edge together. At the separator they lie along the feed direction, so confirm both spots are covered before using that indication.
- **RX.** Light pulls the collector down. The comparator inputs exchange places relative to Reflect so interruption asserts the output. Clean flux residue from the high-impedance input. Screen room light and reflections from the fabric. For the short stock gap, test a single translucent page. If even one page transmits enough light to keep RX clear, reduce sensitivity at that station by fitting a smaller matched R1/R2 pair and retest both extremes.
- **Analog.** Sample J6 via the controller's 1 kΩ and 10 nF filter. Ideal dark voltage is 1.65 V and illumination decreases voltage by approximately 5 mV per µA until Q1 saturates. Start about 22 mm between optical faces. Record empty, one and two sheets over several positions, ten loadings, warm and cold, multiple paper lots and both motor states. Use disjoint measured bands with guard intervals. Hold if signal is stale, clipped, in a guard interval or outside the qualified grade. Optical density also changes with ink and paper composition. Use independent double-feed evidence if bands overlap.
- **Estimate.** The [calculation](fit.py) uses ideal voltages, a 10 kΩ pull-up and 470 kΩ hysteresis. Reflect asserts around 114.6 µA and clears around 107.7 µA. RX asserts below about 1.04 µA and clears above 1.13 µA. Scaling the Vishay 6 mW/sr typical at 100 mA and 20 ms to 14 mA, then applying 450 µA per mW/cm² at 950 nm and 5 V, predicts only **2.42 µA at 125 mm**. At the receiver's 225 µA lower test point that falls to 1.21 µA before alignment, window losses and a different collector voltage. This does not guarantee pocket detection. Measure on/off current, comparator bias, dark current, thresholds and delay in the actual installation.
- **Machine test.** Disconnect each lead and block each emitter in turn. An unplugged open collector can look clear, while a dark beam can mimic paper. Require a known-clear, blocked and cleared challenge at startup and monitor expected transitions. Reject stuck or ambiguous inputs. Test full sun, artificial light, dark plots, wet and dry ink, curling corners and all neighbouring emitters. A steady transition must survive 4 ms debounce plus up to 2 ms polling delay. Match both registration channels against a square edge across the 240 mm span. At 20 mm/s an 8 ms difference is 0.16 mm. The 89/256 turn advance leaves only about 0.16 mm total for detection and stopping. Measure actual overrun and recalibrate. The exit has only 0.5 mm nominal reserve after 5.5 mm runout.

The drop beam alone cannot tell whether a drawing has settled, the pocket is attached or a corner is sticking up. Keep unattended feed disabled.

## Mounting on the shelf version

The [optional installation](mount/optics.step) includes the revised deck for the [shelf assembly](../../cad/out/shelf/), carrier positions and eleven PCB envelopes. Preserve the shelf deck extension and all existing wheel and centre-detector openings. Replace the deck in the model when checking these pieces together. The original STEP files remain unchanged. Use millimetres and the shaft centreline as Y 0.

Use black material, print in the supplied orientations and check flatness. Allow **0.20 mm installed** nonconducting transfer adhesive between carrier and board back and between carrier and machine. Include adhesive thickness in the actual tolerance stack. Trial removable strips first, check shear with a warm enclosure and tether the harness to the adjacent fixed structure so no loose part can drop into moving paper. Mask solder pads during bonding. The two Ø2.2 holes at 8 mm pitch are available for a bench jig. No screw heads are allowed inside the low-clearance installation.

1. **Below deck.** Print four [sleds](mount/sled.stl). Open 8 × 4 mm windows, long side across X, centred at (−120, 10), (+120, 10) and (0, 162). Open a 4 mm square at (+40, 181). These are additional to the centre aperture in the original design. Round and polish the edges to avoid snagging. Centre the optical pair or single receiver beneath each window. Set the optical end flush to the short end of the sled, leaving the 6 mm wiring tail free. Point all three reflective tails rearward and the Analog tail to the right. The two sled rails attach to the underside of the deck. The board back sits at Z 49.5, optical faces near Z 51.15. The component allowance ends 0.25 mm below the underside. Use a dark surround, verify no IR bleed through the printed material and confirm that a page reverses without marks.
2. **Above deck.** Bond the [density TX arm](mount/caliper_arm.stl) to the front face of the right back wall at Y 206, X 38…50 and Z 69…84. The board faces down along +X, with the emitter above the little square window. Keep the lead against this arm. At 20 mm/s a leading edge reaches the Y 162 relay detector about 950 ms after crossing Y 181 and takes another 850 ms to reach the transfer nip. Measure classification and actuator travel before accepting this spacing.
3. **Separator.** Fit the [pad arm](mount/pad_arm.stl) on the front face of the fixed stack datum at Y 238, X 30…44 and Z 123…133. Use the 0.8 mm tongue behind the board. Point the optics rearward with the cable end to the right. Verify the tongue clears the separator tube, including runout. Nominal clearance is only **0.325 mm**. Reject any bow toward the shaft.
4. **Stack.** Fit the [stock bridge](mount/stock_clip.stl) around the left edge above the stack back, bonding its long return to the rear face at Y 251 and Z 280…293. Support the short ledge if your printer needs it. TX lies forward of the stack and RX behind. Point both tails right. Check that a fresh pack loads without dragging a wire. The rear carrier reaches Y 258.375. Allow space for the cable and the wall rails.
5. **Exit.** Bond the [exit arm](mount/exit_arm.stl) under the right exit cover near its centre seam, X 30…40, Y −76…−66. The lower foot bonds to the back of Reflect. The board looks down at the paper, wiring tail towards the operator. Route wires immediately up beside the foot, clear of the rotating guide, pen travel and sheet. The 2.35 mm envelope leaves 0.95 mm to the lowered shaft, 0.90 mm to the lower sleeve and **0.70 mm** to the draped sheet in the drawing pose. Test worst-case curl and roller runout with power isolated before attempting motion.
6. **Drop.** Use the [inside sleeve trial](../../docs/pocket-sensors.md#where-a-beam-fits) with TX against the rear and RX against the front, both facing inward. No cut to the sewn pattern. Place both optical centres at X 0, Z −166, and route the thin insulated leads horizontally to the right. Allow 0.20 mm behind the board and 0.25 mm smooth protective film over the measured assembly. The 2.35 mm envelope then takes 2.80 mm of the 3 mm protrusion limit. Only 0.20 mm remains for extra solder, leads, adhesive variation and billow. Reject any protruding joint, weak retention or catch. Recheck beam alignment and cable slack every time the pocket is removed.

### Reproduce the checks

From the repository root, run the first two lines with the KiCad 9 Python environment and the final line with the project CAD and simulation environment.

```sh
/usr/bin/python3 electronics/paper/design.py
/usr/bin/python3 electronics/tools/publish.py --check paper-tx paper-rx paper-analog paper-reflect
python3 electronics/paper/fit.py
```

[Design source](design.py) rebuilds the projects and overwrites manual changes. The publisher checks electrical and layout rules, schematic parity and assembly references. Omit `--check` for the drawings and fabrication export. [Fit source](fit.py) screens the nine rigid boards and two inclined pocket boards, printed supports and sight corridors against shelf configurations. It also reads back the installed STEP solids and checks paired edges and print extents of the five STL files.

The boxes reserve 0.8 mm laminate and 1.55 mm for components and solder. Rectangular sight corridors screen obstructions between the assembly envelopes and the nominal sheet, with intentional paper targets excluded. They do not trace broad light cones or simulate paper reflection. The exit pose omits the released sheet, as in the shelf study. Wires, adhesive strength, shrouds, film, cloth flexure, transient paper curl and intermediate motion are outside these static checks. Measure the actual assembly before powering it.
