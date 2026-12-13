# Wiring the four roller encoders

[![Cable plan and side view with rise time estimates](routes.svg)](routes.svg)

[Five-solid STEP overlay](feedback.step) · [Left rear panel with encoder ports](backL.stl) · [Installed machine](../installed/) · [Connector map](../mux/) · [Pico diagnostics](../../firmware/diagnostic/)

Use the **left end** of each drive shaft. The new rear panel keeps the power holes and adds two more for the pickup and separator. Use this version in place of the [transport backL](../transport/fit.md). Retain the right panel. Overlay the STEP at machine zero with the earlier left rear panel hidden. The STEP shows cable envelopes, excluding slack and plugs. It is a routing study for a bench prototype.

## Fit order

1. Disconnect all supplies. Remove the deck and covers. Fit the [USB service lead](../installed/#optional-side-exit-for-pico-usb) first if used. Plug the **150 mm trunk** from transport J5 to mux J1 through the front support as in the [mounting guide](../transport/fit.md). It has just 0.85 mm nominal clearance over the sled. The four branch connectors open towards the wall.
2. Thread the two rear leads through the new Ø10 holes before fitting the feeder. The pickup centre is X−190 Z45, the separator X−179 Z39. Measured from the leftmost X edge of the installed left panel these are 14 and 25 mm inwards. Fit edge protection and separate strain relief. Verify plug passage before threading. The leads rise behind the panel and turn towards the sockets at Y254. The cable envelopes extend to Y256.25. The stock sensor clip reaches Y258.375. A shelf ending at Y260 offers very little wall clearance. Allow extra space for the rails and wiring.
3. Connect transfer at the moving middle roller. Turn its lead upwards beside the left support at Y170. Keep the reserve off the moving parts and allow for the full lift. Check that the plug does not lever on the board.
4. Route exit through the **6 mm gap** between the support ending at Y118 and the tower beginning at Y124. Keep the bundle flat. At X−198 descend below the X motor to Z21. Rise again at Y41, clear of the pulley and pivot. Pass over the front wall at the left end of the grip shaft. Keep any extra length away from the carriage, levers and belts.
5. Secure the straight sections with removable retainers. Provide separate service loops at the two moving heads. Confirm by hand through full travel and guard refitting with power isolated. No clamp, moving loop, crimp flex life or retention force is qualified by this drawing. Check that the rear hood can be removed without pulling the wires.

The [geometry check](route.py) measures minimum distances from straight and circular sections to the installed parts, adjacent cables, plug reservations and the optional USB lead with its taller saddles. It reserves a circular **4.5 mm diameter** around each branch with **6 mm centreline bend radius**. The tightest draw clearance is 0.75 mm at the exit crossing. Check actual wire packing, permitted bend radius, tolerances and slack. A wide ribbon may need the individual wires rearranged. Never force a preassembled cable. The plug regions use the existing rectangular allowances, with the round model beginning 6.5 mm past the mux board edge and ending 5 mm beyond each angle board.

The registered, handoff and eject poses also pass the stationary clearance check. At handoff the transfer route shortens 3.2 mm to 219.3 mm. At eject the exit route shortens 5 mm to 475.5 mm. Those changes have to go into the moving loops. The model does not predict where a loose wire will bow.

## Electrical limit

The [original 250 mm branch](../angle/sampling.py) is too short for three of these routes. Use one branch at a time. Each socket has the same pin order, ground, 3.3 V, SDA and SCL. Verify pin 1 to pin 1 and absence of shorts with both ends disconnected. The drawing's longer trial lengths allow for termination and movement. Confirm the supplier's length datum. Do not add uncounted extensions or pull-ups.

| Mux | Lead | Maximum pF/m¹ | With 5 pF extra on head |
|---|---:|---:|---:|
| J2 pickup | 450 mm | 73.5 | 65.2 |
| J3 separator | 400 mm | 80.2 | 71.1 |
| J4 transfer | 250 mm | 110.3 | 97.8 |
| J5 exit | 550 mm | 63.0 | 55.9 |

¹ Assumes the same capacitance per metre for trunk and branch. **Trial 50 pF/m or lower** on each line if available. This is a calculated target. No cable has been measured. The 100 pF/m exit example gives 145 ns in the original joined-line estimate and up to 151 ns in the split-line sensitivity check. Both clear the general 300 ns Fast-mode limit but exceed our conservative 120 ns screen from the [AS5600 data sheet](https://cdn-learn.adafruit.com/assets/assets/000/138/130/original/Magnetic_Rotary_Position_Sensor_AS5600_Datasheet.pdf). A slower clock gives more bit time without changing RC rise time.

The [sensitivity check](edges.py) uses 55 pF fixed on the controller side, 25 pF on the sensor side and both 2.2 kΩ pulls at +1%. The joined estimate adds 30 Ω to the parallel pulls. The separate calculation assumes an ideal closed switch up to a chosen fraction of supply, then independent charging on each side. The [TI switch](https://www.ti.com/lit/ds/symlink/tca9548a.pdf) has a voltage-dependent pass gate. We vary separation from 30% to 70% of supply as a sensitivity study. The charging time across these thresholds uses the [TI RC relation](https://www.ti.com/lit/an/slva689/slva689.pdf). This omits nonlinear resistance, inductance, device spread and crosstalk. It does not bound the real gate.

Use the disconnected-drive 100 kHz diagnostic first. Scope both ends of each selected line, accounting for probe loading. Check 30–70% rise, falling edges, low levels, ACKs and readbacks. Repeat with the actual harness retained and under supervised electrical noise testing. Before moving any rollers establish the worst scan time at 400 kHz. A failed branch, stale result or missed deadline must stop the trial. Avoid lowering the pulls to compensate without checking the sink budget.

## Reproduce

Run from the repository root. Use the [CAD environment](../../cad/) for geometry. The electrical calculations use standard Python.

```sh
python electronics/routes/route.py
python3 -m electronics.routes.edges
python3 -m unittest electronics.routes.test_edges electronics.angle.test_sampling
```
