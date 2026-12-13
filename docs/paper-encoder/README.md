# Can two optical mice catch a slipping sheet?

![Two stationary mice, stand references, underside bars and synthetic false motion from gain mismatch and count loss](study.svg)

**Keep the fixed camera as the return reference.** Try borrowed wired mice if you need to find *where within a stroke* the movement diverges. Test each one over a measured slide first. The [200-return simulation](experiment.py) finds two ways to mistake an optical counting error for a slipping page, even with perfect traction. A higher count setting alone fixes neither. This is an optional experiment for the open [M1 bench](../bench.md). It supplies no sensor driver, motion command or automatic correction.

[Print a sacrificial underside index](index.pdf) · [Camera and fixed marks](../witness.md) · [Edge optics](../edge-light.md) · [Physical log](../measurements.md)

## Choose the reference for the question

| Observation | What moves relative to what? | Blind spot |
|---|---|---|
| Motor position or counted steps | Motor against command | Rotation can be lost downstream. |
| Marked grit shaft against a fixed pointer | Main shaft against the base | Shaft rotation cannot establish grip. Existing [magnetic feedback](../feedback.md) observes four auxiliary drives. |
| Two [loading edges](../../electronics/paper/) at X ±120, Y10 | Arrival across 240 mm, useful for registration before plotting | Once covered by a blank page both detectors stay covered through this 180 mm trial. Their state carries no continuous distance. |
| Stationary optical mice at X ±90 | Moving paper texture against the bench, in two dimensions | Relative increments need a starting point. An unreported lost count persists. Curl, local strain or a moving bracket can look like a slip. |
| Under-sheet bars crossing the two reflective spots | Selected printed features relative to fixed spots | Only at crossings. Inadequate infrared contrast or unequal switching delay can defeat the test. |
| Two moving dots at X ±135 against six fixed dots | Paper at every photographed return, including absolute changes after a lost report | A return misses a slip that recovers before the camera samples. The [photo workflow](../../sim/registration_camera/) requires independent uncertainty checks. |

**Published results point in different directions.** Hendriks' [TU Eindhoven study, conclusion](https://pure.tue.nl/ws/portalfiles/portal/4375892/615405.pdf#page=37) reported end errors below 200 µm on particular paths with an IntelliMouse and independently actuated pinches. Bulging of the sheet and electrical charging affected faster trials. In a later registration experiment, [Kamphuis, pp. 31–34](https://pure.tue.nl/ws/portalfiles/portal/4355377/653027.pdf#page=37) found that the tested MX518 failed the target requirements and identified calibration and axis alignment as necessary. The [two-dimensional displacement study by Tuck Wah Ng](https://www.sciencedirect.com/science/article/abs/pii/S0924424703002565) also highlights working distance and surface constraints. None gives a reversible, 72 m accuracy specification for a modern budget mouse. See [registration practice](../registration-practice.md) for the commercial platen sensor comparison.

## What to spend in the UK

Prices are individual web listings, including VAT where indicated. Check stock, revision and delivery at purchase. No parts have been ordered or tested.

- **Existing camera and paper first.** Borrow a rigid phone mount and use the [existing stand targets](../witness.pdf). The index sheet costs one monochrome print if suitable detectors and a recorder are already available. No added load on the motion board.
- **Two matched wired USB mice.** [CCL](https://www.cclonline.com/910-003357-logitech-b100-optical-usb-mouse-black-/) lists the Logitech B100 910-003357 at £8.99 including VAT, **£17.98 a pair**. [RS UK](https://uk.rs-online.com/web/p/mice/1254264) showed stock at £18.54 including VAT each. A provisional £10 for scrap timber, clamps and shims would put the cheaper new-pair experiment near £28 before freight, assuming a laptop, instruments and cables are already available. Don't choose a model from its advertised resolution alone. UK listings specify 800 dpi, while [another B100 regional listing](https://www.logitech.com/en-ca/products/mice/b100-usb-business-mouse.html) gives 1,000 and a 113 × 62 × 38 mm body. Measure both actual samples.
- **More clearance, more integration.** [The Pi Hut's PAA5100JE module](https://thepihut.com/products/paa5100je-near-optical-flow-spi-breakout) lists £20.70 including VAT, **£41.40 for two**, before an independent SPI recorder and fixture. It showed a notification option, as did [Pimoroni PIM573](https://shop.pimoroni.com/products/paa5100je-optical-tracking-spi-breakout). Confirm availability. Its 15–35 mm range, 42° field of view and stated 242 imaging frames/s make it an alternative for an open rig. At 20 mm, a 42° cone spans about 15.4 mm if that angle applies along Y. Verify the actual active area, lighting and integration windows. Imaging rate does not establish output latency, accuracy, axis scale or error flags. Defer purchase pending a sample test.

## Geometry for a non-contact trial

Use the bare, guarded M1 rig on a low bench with independent clamps. Leave the pen bridge, cabinet, magazine and receiver off. The positive plotting direction feeds toward the operator, opposite CAD Y. Start with the front and rear edges at Y −7.5 and +202.5. After 180 mm they reach −187.5 and +22.5. Only **Y −7.5 through +22.5** remains covered, so centre both apertures at Y7.5. The 15 mm nominal reserve each way has to accommodate the entire optical footprint, placement error and drift. At a 195 mm M1 stroke the rear edge itself reaches Y7.5. Do not use this fixture there or with the integrated Y198 starting datum.

1. Reserve two stationary 70 × 132 × 40 mm envelopes around the **optical apertures** at X ±90. Point both cable ends rearward. A 500 × 20 × 20 crossbar centred on Y7.5 with its underside at Z124 spans two 20 mm square supports at X ±232 outside the 400 mm base. The [clearance study](clearance.py) allows a block descending from the bar to the top of each mouse. Use a stiff adjustable cradle capturing the sides above the sole without pressing buttons. Secure each cable to the crossbar with slack at the mouse. Check the stand independently for motion, and tether the fixtures before reaching beneath them.
2. The model sets the **lowest** mouse surface at Z54.9, 0.8 mm above the bare deck and 0.5 mm above the nominal 0.10 mm sheet at the grit crown. This is a *clearance experiment*. The true focal height is unknown. Confirm the aperture position relative to every protrusion. Measure fore and aft extent separately. A leading edge passes under part of the body on every traverse even though the aperture stays covered. With drives disconnected, move a real curled-edge sample through the complete stroke. Reject contact, deck gaps, cable snags, any visible bow at the spot or a tracking height requiring the feet to touch. Do not allow the mice to add pressure or drag.
3. The optional CAD check found 0.80 mm minimum clearance to the deck in 12 nominal combinations of drive ratio, pinch width and 0°, 4°, 8° lift. It checks the proposed clearance boxes against M1 solids. It omits the moving paper, fixture stiffness, fasteners, wiring and actual mouse shape. Keep the camera's sightlines to the targets at Y120–168 free. If using the larger removable camera calibration grid, plan access before installing the bridge and verify that neither the camera nor the witness stands move during setup.
4. Connect the mice only to a separate logging computer with no control session. Keep their data streams separate. Use timestamped, unaccelerated relative X and Y increments from the two identified test devices, never desktop cursor coordinates. Check sign by moving a sheet a known distance. The surface moves under a stationary sensor, the reverse of ordinary use. On Linux, [relative events and SYN_DROPPED](https://docs.kernel.org/input/event-codes.html) distinguish movement from queue overrun. Mark data invalid across an overrun or reset and start a fresh experiment after checking the origin. An interval with no relative events could also mean zero reported movement. Absence of an overrun flag cannot rule out missed motion inside a sensor.

### Calibration before any comparison

- On a rigid, independently measured slide, move representative paper in both X and Y through known positive and negative distances. Fit a separate two-by-two counts-to-mm map for each mouse and check it on held-out moves. Measure forward and backward scale separately at 5, 10 and 20 mm/s and during acceleration. Test grain direction, stock face, lighting, cable restraint, print-through, 80 and 160 gsm, and actual gap across the stroke. Include repeated stops, sleep and wake. Measure any static counts and motion while the sheet is known stationary.
- Synchronise the independent shaft observation, camera and both count streams with a common visible or recorded event. Measure transport lag against the slide at constant speed, then through a real reversal. An extra 8 ms at 20 mm/s is 0.16 mm in cruise. Near a stop the local trajectory matters. A lag shared by both sensors can look like scale or backlash. Unequal lag can look like skew.
- Log time, device, per-axis count increments, overflow or quality status where exposed, shaft reading, paper reference and direction. Compare the two sides at the [same intermediate distances in both directions](../registration-practice.md). Check the full 180 mm traverse independently. Record initial position and **all 200 returns**. Keep raw data before any anchoring. Compare each cycle's count change with the difference of consecutive camera readings, once projected to the same X positions. A disagreement identifies a suspect segment. A camera reset cannot reconstruct the missing path inside it.
- If the shaft and camera agree on an offset, investigate the drive before grip. If the shaft returns correctly but the camera moves, inspect grit contact, sheet strain and reference movement. If only one mouse counter jumps, suspect the optical chain first. Rerun with the mice exchanged. These are diagnostic leads. A single shaft cannot independently steer two edges.

## A printed intermediate reference

[Print index.pdf](index.pdf) actual size, landscape, one side of a sacrificial A4 sheet. Put the marks **downward** and the larger blank end margin toward the operator. The first ink starts 23.5 mm from the front and the last ends 18.5 mm from the rear. Mark the front by hand away from the tracks. For simultaneous camera comparison the two paper dots must be on the other face, correctly oriented and measured. Verify that neither pattern shows through at the other detector.

The original [M1 deck](../../cad/rig.py) has only one central hole. The optional two-channel test needs the [paired apertures and detector positions](../../electronics/paper/) or a separate slide with equivalent geometry. Test on the unpowered, isolated slide first. **Never send this patterned sheet through normal transport logic.** Each dark bar can look like the end of a page. The [edge capture firmware](../../firmware/edge_capture/) is designed for one edge, so use a separate synchronised multichannel instrument for the bar train.

Each bar is 16 mm across and 8 mm along feed. Centres lie at X ±120, starting 27.5 mm from the front. The sensor begins 17.5 mm from that edge, so nominal crossings occur at advances **10, 26, 50, 70, 97, 115, 145 and 170 mm**. Seven different spacings help identify a missed or extra pulse. Verify all positions with an independent scale. Require eight complete pulses in each direction on both sides in the expected order. Compare both edge times and their midpoint with the shaft position. At constant speed, a symmetric, direction-independent threshold bias cancels in the midpoint. Hysteresis, changing lift, skew, nonuniform ink and electronic delay can defeat that cancellation. None of these interior marks observes the exact reversal.

Visible black may still reflect infrared. With the [existing ideal aperture model](../../sim/edge_light.py), assumed 70% white produces 373 µA. The nominal comparator crosses at about 21.5% reflectance. Hypothetical 15% dark gives 80 µA while 25% gives 133 µA and no dark transition. Test the actual stock, ink and detector with the stationary 8 × 4 window fully covered before attempting a crossing. Check both polarities and measure direction-specific delay. At 20 mm/s the 8 mm bar spans about 400 ms, but a **1 ms** timing error still costs 0.020 mm. Use the same physical marks on outward and inward legs. A bar train is a sparse independent check once its own error is known.

## What the simulation actually tests

[experiment.py](experiment.py) needs only standard Python. Run from the project root. The optional CSV directory must be new. Outputs are synthetic diagnostics, deliberately separate from the physical measurement files.

```sh
python3 docs/paper-encoder/experiment.py --case left_slip
python3 docs/paper-encoder/experiment.py --out plots/encoder-model
python3 -m unittest discover -s docs/paper-encoder
```

The model uses a trapezoid at 20 mm/s and 200 mm/s², a 9.1 s leg, instantaneous direction change at zero speed and a 160 ms pause at each completed return. The 200 cycles cover 72 m. Stresses below are controlled counterexamples. **No polling, sensor accuracy, loss rate or slip probability is inferred from a product listing.**

- The sheet is an ideal rigid plane. A change in offset at X ±143 ramps in proportion to displacement along the return leg. The true shaft and independent camera are idealised observations. In the slip cases only, the imposed error lasts through returns 43–46. Sampling every twentieth return misses it.
- The two counters retain fractional phase across every reversal, using initial phases +0.21 and −0.37 count. One nominal count is 25.4 / 800 = 0.03175 mm. Independent example report clocks have period 8 ms and phases 0.8 and 0.2 period. Cruise and turn readings use the last report available at that instant. The outbound error metric samples the ideal counter at the mathematical endpoint before report latency. The paused return allows both reports to arrive. A lost report removes its signed increment permanently. Real implementations may accumulate or filter deltas differently.
- For left and right positions L and R at ±b, estimated displacement at x is (L + R)/2 + x(R − L)/(2b). Mapping a pair at ±90 to the camera at ±135 amplifies worst-case point error by **1.5×**. Local shear and bending violate that rigid extrapolation. Use the camera observations themselves when scoring the 0.20 mm gate.

| Synthetic case | Larger true dot range, mm | Larger mouse range, mm | What it reveals |
|---|---:|---:|---|
| Nominal | 0 | 0 | Identical endpoints can quantise identically. |
| +1,000 ppm both ways | 0 | 0 | Outbound error peaks at 0.181 mm despite a perfect return. |
| +10 ppm outward only | 0 | 0.381 | A tiny directional scale mismatch integrates. At 3,200 counts/in the apparent range is still 0.365 mm. |
| 8 ms extra latency | 0 | 0 | Peak cruise discrepancy is 0.306 mm including sampling phase. Peak turn discrepancy is 0.032 mm. |
| Lose two left reports in cycle 43 | 0 | 0.318 | Ten lost counts resemble a permanent slip. The reported-loss case invalidates readings from 43 onward. |
| Shaft and sheet shift −0.32 mm | 0.320 | 0.318 | The shaft observation moves with the sheet. |
| Left sheet track alone shifts +0.32 mm | 0.311 | 0.254 | Shaft returns to zero. Extrapolating the pair gives 0.310 mm at the dots. |
| Opposed ±0.23 mm | 0.217 | 0.159 | Testing the narrower raw baseline against 0.20 mm can hide skew. |
| Left slip plus two lost reports | 0.311 | 0.318 | At cycle 43 the left mouse reads −0.0635 mm while the left dot moved +0.311 mm. The apparent larger jump occurs on recovery. |

**Budget check.** A constant difference in forward and reverse gain acts over 36,000 mm in each direction. Even spending the entire 0.20 mm allowance on it would permit just 5.56 ppm directional mismatch. Count quantisation, mounting, camera error and paper motion need their own allowance. A sensor that cannot sustain this gain agreement may still localise a disturbance over a short segment between independent references.

For maintainers, regenerate the diagram, index PDF, photometry and optional CAD check separately.

```sh
python3 docs/paper-encoder/draw.py
.sim-env/bin/python docs/paper-encoder/marks.py
.cad-env/bin/python docs/paper-encoder/clearance.py
```
