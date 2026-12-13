# Shaft feedback for four batch rollers

![Magnetic shaft sensor and its matching magnet carrier](hardware/feedback.jpg)

**Try one sensor on the separator first.** Read the angle at the end of the roller tube, so a stalled tube or slipping motor coupling can be detected. Keep the pickup index and paper sensors. An encoder can report a perfect turn while the tyre slips on the page.

[Custom encoder board, drawings and fit](../electronics/angle/) · [Four shaft interfaces, STEP](../cad/out/feedback/feedback.step) · [Printed parts](../cad/out/feedback/) · [Dimensions and checks](../cad/out/feedback/checks.json) · [Controller trial](transport-control.md)

## Cost and choice

The [drive study](auxiliary.md) leaves the left end of each Ø8 × 1 aluminium tube free. One diametrically magnetised button turns with the tube, opposite a stationary AS5600. On the two lifts, the sensor mounts on the same slider as the bearing. All four stations use the same carrier.

| Part | Quantity | Allowance |
|---|---:|---:|
| [Adafruit 6357 AS5600](https://thepihut.com/products/adafruit-as5600-magnetic-angle-sensor) at £5.40 | 4 | £21.60 |
| [Adafruit 5664 PCA9546 four-way I²C switch](https://thepihut.com/products/adafruit-pca9546-4-channel-stemma-qt-qwiic-i2c-multiplexer-tca9546a-compatible) | 1 | £3.90 |
| [Magnet Store MS0524 Ø6 × 2.5 N42 diametric, pack of five](https://magnetstore.co.uk/product/6mm-x-25mm-disc-diametrically-magnetised-neodymium-n42-023kg-pull/) | 1 | £6.83 |
| [200 mm QT cables](https://thepihut.com/products/stemma-qt-qwiic-jst-sh-4-pin-cable-200mm-long) at £1 as bench references | 4 | £4.00 |
| Longer leads, Pico connection, ties, nonmagnetic fasteners and adhesive | provisional | £6.00 |
| Additional parts estimate | | **£42.33** |

These are UK listing and planning figures before shipping, filament and scrap. Check stock, cable reach and connectors in the final basket. The working machine may need longer cables and different pull-ups. A single-board trial can connect directly to a suitable 3.3 V I²C controller. One board, the pack of magnets and a cable cost £13.23 before hardware and connection to the controller. Do not add a second set of pulse encoders to this estimate.

A single optical channel counting both edges of 128 openings could give 256 counts per turn. At 9 mm read radius that requires about 0.22 mm each for the clear and opaque bands. The exit shaft leaves little room for a larger disc, an optical fork and its guard. A well-made film disc may still suit a salvage build. It needs a clean, aligned optical path and gives no direction from a single channel. The magnetic board gives 4,096 codes per turn and avoids a slotted disc in the paper path.

## Build one station

The [board layout](https://github.com/adafruit/Adafruit-AS5600-Magnetic-Angle-Sensor-PCB/blob/main/Adafruit%20AS5600%20Magnetic%20Angle%20Sensor.brd) specifies a 25.4 × 17.78 board, central sensor and four Ø2.5 holes on a 20.32 × 12.7 pattern. Its geometry matters. Check for the same revision before ordering. The model assumes 1.6 board thickness, 1.75 sensor projection, simplified connector bodies and screw cores. Confirm the actual rear jumper pads, moulded plug, wire bend and cover clearance.

| Station | Left tube end X | Support face X | Axis Y | Axis Z |
|---|---:|---:|---:|---:|
| Pickup | −158 | −155.5 | 230 | 137 |
| Separator | −158 | −155.5 | 230 | 106 |
| Transfer | −167 | −164.5 | 145 | 64.2 down, 67.4 up |
| Exit | −179 | −176.5 | −61 | 62.4 down, 67.4 up |

1. Use the [revised left magazine wall](../cad/out/feedback/magazineL.stl) for the fixed shafts. It replaces the plain left wall in the drive study. The two sliding stations require their respective bearing sliders. Each outer face takes two M3 pilots 18.5 apart along Y, centred at shaft height. Tap carefully without breaking through the fixed wall. Install shafts, bearings, collars and tyres before bonding both ends of a tube.
2. Print four [sensor carriers](../cad/out/feedback/carrier.stl) and four [magnet caps](../cad/out/feedback/magnet_cap.stl). Print one [centring tool](../cad/out/feedback/centring_tool.stl) and two [thrust spacers](../cad/out/feedback/thrust_spacer.stl). Check the thin tool wall, 6.1 mm pocket bridge, flange overhang and tiny pilot holes on a test print. Remove burrs and reject any off-centre bore.
3. For the **two fixed shafts only**, slide the 2.3 mm spacer over the left tube before fitting the cap. Keep the spacer free to turn. The tube should project 2.5 beyond the support. The Ø5.85 × 8 stem fits inside the tube. Dry-fit first, then bond concentrically. The Ø10.4 flange sits in the carrier recess. The spacer stops inward travel against the wall and the flange stops outward travel against the carrier. Together they allow a nominal 0.4 total endplay. Check that the driven end can float without loading the gearbox. The lifting shafts use separate collars. Set them to avoid continuous rubbing at the flange.
4. Bond the Ø6 × 2.5 magnet in the 2.6 deep pocket with its flat face perpendicular to the shaft. Both poles must lie **across the diameter**. Ordinary face-polarised discs will fail. Test the magnet and adhesive on a spare before committing. Follow the [UK product safety alert](https://www.gov.uk/product-safety-alerts-reports-recalls/product-safety-alert-small-high-powered-magnetic-products-psa1). Keep the small magnets secured, out of reach of children and contained by the fitted covers. Check for loosening before every powered trial.
5. Seat the carrier with two M3 × 6 socket heads, one each side of the shaft. Use nonmagnetic hardware and check actual head size against the Ø6.4 recess. The 2.25 web leaves 3.75 thread engagement. Insert the centring tool from outside over the cap nose, lightly tighten the carrier and remove the tool. Never run with the tool installed. Verify free rotation and slide travel by hand.
6. Tap the four Ø1.6 carrier pilots M2. Fit the board **chip toward the magnet**, long edge along Y, using four M2 × 6 screws per board. Leave the extra header unpopulated. The rear-facing QT plug points toward increasing Y. Attach the leads before fitting covers and give each lift a separate flexible loop. Keep the connector and wires off the moving cams and the paper. Do not use the leads to preload the bearings.

The [AS5600 data sheet, application information](https://cdn-learn.adafruit.com/assets/assets/000/138/130/original/Magnetic_Rotary_Position_Sensor_AS5600_Datasheet.pdf?1751470027=#page=33) allows at most **0.25 mm lateral axis displacement** for the 6 mm reference magnet. Aim below 0.15 mm assembled, including runout. The printed tool assists centring but cannot guarantee it. Measure concentricity while rotating. Centre the actual chip using mounting clearance before final tightening. Recheck through a full turn at each lift height.

## What the CAD checks cover

Run `.cad-env/bin/python cad/feedback.py` from the repository root. The [generator](../cad/feedback.py) reimports the 67-solid interface STEP, checks five printable meshes, verifies nominal axial stops and tests the lift positions below against the assembly. The STEP isolates the tubes and their left supports. It excludes the rest of the printer and the multiplexer. Results are nominal and sampled.

- The sensor face to magnet gap is 1.5 mm. The nominal fixed-shaft endplay changes it to 1.3–1.7 mm. The tool and flange are checked for fit. Axial shifts of ±0.21 mm deliberately hit the stops. A loose adhesive joint or worn thrust face defeats that model.
- At transfer lift 0, 3.257 mm over-centre peak and 3.2 mm raised, the closest carrier-to-camshaft gap is **6.24 mm**.
- At exit lift 0, 2.5 and 5 mm, the smallest sampled gaps are **0.41 mm to the slider guide**, 1.70 to the crossrod, 2.01 to the cam and 11.15 to the left guard. The guide is the critical fit. Check it again after centring and tensioning the wires. Reject any binding or contact throughout the stroke.
- The mounting and cap meshes enclose about 2.33 cm³ combined before the PCB, screws and magnet. Recheck lift preload and return with this extra moving weight. The plugs are simplified. Wiring, clearances for tools, electrical noise, press fits and retained screw torque still require a prototype.

### Magnetic screening calculation

The [sensor specification](https://cdn-learn.adafruit.com/assets/assets/000/138/130/original/Magnetic_Rotary_Position_Sensor_AS5600_Datasheet.pdf?1751470027=#page=9) calls for a 30–90 mT orthogonal field at the Hall circle, radius 1 mm. Distinguish the face-to-package air gap from the larger magnet-to-die distance. Use 1.31 T as a working remanence within the [N42 material range](https://www.yunsheng.de/wp-content/uploads/Magnetic-Properties-Data-Sheets-2020.pdf#page=5). The purchased discs need verification.

The script models an ideal uniformly magnetised Ø6 × 2.5 cylinder in free space. Surface poles on the curved wall vary with cos φ. Integrate their axial field over thickness and sample 256 angles around the wall. For radius R, Hall radius r, thickness t and magnet-face to die spacing h, use

```text
d² = R² + r² − 2 R r cos φ
Bz = Br R / (4π) ∫ cos φ [1/√(d² + h²) − 1/√(d² + (h + t)²)] dφ
```

Doubling the angular samples changes these estimates by less than 0.001 mT. At 2.0 mm die spacing the model gives 43.7 mT, at 2.5 it gives 33.7 and at 2.75 it falls to 29.5. Steel hardware, nearby magnets, magnetisation errors and alignment are omitted. Verify the actual field using magnet status and automatic gain control across a full turn. Look for gain near midrange. A detected magnet alone cannot establish angle accuracy.

## Read the four shafts

The [firmware trial](../firmware/transport_io.py) accepts sampled angles. A real bus adapter is still needed. Follow the [controller contract](transport-control.md#controller-contract) and use a single `AngleCounter(sign)` per shaft with `Transport(4096)`.

- Use the 3.3 V Pico W bus on GP20/21. Put the four sensor boards on separate channels of the PCA9546, suggested order pickup, separator, transfer and exit. Its default 7-bit address is 0x70. Write exactly one mask from 1, 2, 4 or 8 and complete a [STOP before using the branch](https://www.ti.com/lit/ds/symlink/pca9546a.pdf#page=14). Each AS5600 uses 0x36. Leave the input expander on the common bus at a different address.
- For each branch, set the register pointer to 0x0B, use a repeated start and read status plus the two [raw angle bytes](https://www.mouser.com/pdfdocs/AMS_AS5600_Datasheet_EN.PDF#page=18). Require `status & 0x38 == 0x20`. Decode `((high & 15) << 8) | low`. Check coherent reads at rollover. Do not program permanent angle limits. Hand-turn each shaft to establish forward orientation. Reject stale data, failed transactions, out-of-range fields, reversals and implausible jumps.
- At 400 kHz the channel write costs 18 clock pulses. The three-byte sensor read costs 54 including the pointer write, addressing and acknowledgements. Four branches take at least **0.72 ms** on the wire before start/stop timing, stretching, expander access and software. A 100 kHz bus takes at least 2.88 ms and misses a 2 ms scan. Measure actual rise time, pull-up loading, motor noise and worst-case scan latency. Include disconnection and a stuck branch in fault tests.
- Default slow filter response is about 2.2 ms. The [filter table](https://cdn-learn.adafruit.com/assets/assets/000/138/130/original/Magnetic_Rotary_Position_Sensor_AS5600_Datasheet.pdf?1751470027=#page=29) gives 0.55 ms for SF = 10 with higher noise. Measure response before changing settings. Sensor delay, scan skew, coasting and the registration beam debounce all consume distance.

| Roller | mm per raw unit | mm per 1/256 turn | Equivalent 256-count units in 200 ms at 20 mm/s |
|---|---:|---:|---:|
| Ø20 feed | 0.01534 | 0.2454 | 16.30 |
| Ø16 exit | 0.01227 | 0.1963 | 20.37 |

Use signed modulo-4,096 differences before accumulating. Preserve raw units through the stopping decision, including 1,424 units for registration and 448 for exit. The ±1° system nonlinearity figure under ideal alignment can give up to 0.35 mm differential error between two endpoints on a 20 mm tyre. A 2 ms scan adds up to 0.04 mm of travel at 20 mm/s. Even perfect shaft measurements cannot reveal paper slip or establish the 0.5 mm paper target.

Before automating, compare one marked turn with 4,096 accumulated units, repeat at several phases and both lift heights, and verify no apparent rotation during a lift with the shaft restrained. Check speed under load and measure actual sheet travel over repeated starts and stops. Retain independent index and sheet checks. A missed sample, jam or unverified registration must prevent the next feed.
