# X home for the hand-feed plotter

![Plan of the 350 mm beam switch and carriage at trip, approach positions and MKS X-limit wiring](home.svg)

[Print the carrier](carrier.stl) · [STEP at trip](home.step) · [350 mm hand-feed assembly](../manual/) · [DLC32 firmware](../../firmware/) · [Mount model](model.py)

One printed clamp hangs from the upper slot of the 350 mm beam. A fixed normally open switch touches the **left edge of the 36 mm carriage plate**. No carriage flag or moving wire is needed. The generic and [FS90](../../docs/pen-drive.md) plates share this edge. Use the standard active-low MKS profile. The [optical fork](../../electronics/home/) and its active-high profile are for a different controller.

## Hardware

* One **Panasonic ESE-11SV1**. [DigiKey UK P8062S-ND](https://www.digikey.co.uk/en/products/detail/panasonic-electronic-components/ESE-11SV1/137809) is the same contact used for the [pocket sensors](../../electronics/limits/). Check the **SV1** suffix. The [manufacturer drawing, pp. 1, 2 and 5](https://industrial.panasonic.com/cdbs/www-data/pdf/ATB0000/ATB0000C14.pdf) gives 8.50 free projection, 7.75 at nominal make and 6.10 at full stroke. Maximum force at full travel is 0.35 N.
* Two M3 × 8 socket screws with heads up to Ø5.5 × 3 and two short M3 nuts for the upper 2020 slot. Measure the actual extrusion. The model assumes nuts at most 11 long. Check that the 4 mm protruding thread engages securely without bottoming.
* Fine insulated wire pair up to Ø1.6 each, a mating plug with two contacts, a **470 Ω 1%** series resistor, sleeving and thin flat lacing. Measure the complete route with cord first.

Dimensions are in mm. Positive X goes right. Positive Y goes towards the wall. Pen X is the physical pen axis relative to machine centre.

## Assembly

1. Disconnect all power including USB. Print the carrier flat face down as supplied. Clear the two Ø3.5 screw holes and lacing slots. Hand-finish four Ø1.15 tab holes and the Ø1.30 locating hole against the actual part. Reject a twisted or cracked switch face.
2. Put the switch on the vertical **right** face, tip pointing right and the longer part of the case above the tip. The terminal ends face left. This mount replaces the support normally supplied by a PCB. Verify the two isolated poles by continuity before soldering. Retain the switch flush by its tabs and a small compatible adhesive fillet clear of the plunger. Sleeve the joints separately. Lace the two wires under the saddle, with the knot below. Leave the plunger free and keep all wire ends off the guide block.
3. Install the short nuts before closing the beam ends. Centre their screws at **X−168 and −154, Y58**. The plate bears on beam Z92. Set the vertical switch face to X−157.75. The nominal tip line is **Y32.25, Z83.5**. Square the bracket before tightening. The closer edge of the plate has 0.615 margin around the Ø1.27 tip. At Y33 the switch body would foul the MGN12H block. The chosen offset leaves **0.60 nominal clearance**. Measure both gaps at contact, aim for at least 0.30 each and reject any edge contact or rubbing.
4. Take the tails out to the left, away from belts and motor leads. Secure on stationary structure with enough slack to remove the controller sled. Keep the top clear for the glazing. The STEP includes the first 25.25 of each lead and a solder allowance. The T-nuts and shanks inside the solid beam envelope, resistor, restraint, connector and onward wiring are excluded. Verify those on the machine.

## Connect to the Makerbase board

Use the **X− endstop** on MKS DLC32 V2.1. [Makerbase schematic pp. 2 and 6](https://raw.githubusercontent.com/makerbase-mks/MKS-DLC32/main/MKS-DLC32-main/hardware/MKS%20DLC32%20V2.1_003/MKS%20DLC32%20V2.1_003%20SCH.pdf#page=6) shows J9, the X-0 filter node and SENSOR_VP. Check the exact board against the [pin drawing](https://raw.githubusercontent.com/makerbase-mks/MKS-DLC32/main/MKS-DLC32-main/hardware/MKS%20DLC32%20V2.1_003/MKS%20DLC32%20V2.1_003%20PIN.pdf) and [revision notes](https://github.com/makerbase-mks/MKS-DLC32/blob/main/MKS-DLC32-main/hardware/README.md). The drawing in the V2.1_003 folder still bears a V2.1_002 title. Use schematic pin numbers, verify ground by continuity and check board markings before connecting. J9 on other OpenPlotter boards has different functions.

| MKS J9 | Connection |
|---|---|
| 1, +5 V | Leave empty |
| 2, GND | One pole of the normally open switch |
| 3, X-0 | Through 470 Ω to the other pole. GPIO36, active low |

R18 pulls the signal to 3.3 V. C17 is across the connector signal and ground, with R21 between the signal and CPU. The drawing omits component values. The trial resistor limits initial C17 discharge through the contact to about 7 mA at 3.3 V. The [switch](https://industrial.panasonic.com/cdbs/www-data/pdf/ATB0000/ATB0000C14.pdf) specifies a **resistive** range of 50 µA at 3 V to 10 mA at 5 V. Capacitive switching and life need testing. With an assumed 4.7 kΩ pull-up the steady closed reading is 0.30 V. With 1 kΩ it would be 1.06 V and fail the trial. Measure the actual pull-up and closed voltage. Require an unambiguous high and low and adequate contact current before homing. Never put +5 V on the input.

[Espressif documents a brief low pulse on GPIO36](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32/schematic-checklist.html) when certain RTC peripherals power up. Check for false trips at startup, during radio and ADC activity if used, and when the drivers switch. Avoid a driver DIAG output sharing X−. With the motors isolated, check at the connector for about 3.3 V open and ≤0.4 V pressed, then verify that only a press asserts X in the FluidNC `?` report. An open circuit hides a trip. A short can simulate one. A home switch alone cannot stop a runaway axis.

## Set the datum before driving

1. With power disconnected, no pen, the storage strip off and arms down, slide slowly **from the right**. Nominal first touch is X−131.25. Aim for first repeatable electrical closure at **X−132.00 ±0.10**. The plate edge is then X−150. Move the clamp right if closure occurs too far left. Adjustment is limited to ±0.50. Retighten and mark its position. Check release by −130 and repeat by hand before fitting the belt. Keep the arms down during X travel. Park at X0 to lift them for loading.
2. Follow the [MKS commissioning procedure](../../firmware/README.md) including decoupled direction and input checks. Use the [FS90 pulse trial](../../docs/pen-drive.md) only for that servo. Start near home with X clear and a power cut-off accessible. Verify the actual stop with a scale and fast recording or a displacement gauge. Require ≤0.50 mm beyond the static trip on **each** approach, including bounce and lag. Stop for unexpected travel, false indication or missed release.
3. Repeat at least 20 times cold and warm. Check return to physical −130 ±0.10 after the 2 mm pull-off, and X2 in machine coordinates after full `$H`. The configured soft span is X2…262. Check both ends by incremental moves before drawing. Y homing assigns a manual datum without moving the paper.

### Approach budget

The [shared speed screen](../../electronics/home/test_home.py) uses 20 ms assumed latency, 250 mm/s² assumed physical braking and one increment at 80 steps/mm. It estimates `v × 0.020 + v² / 500 + 0.0125` mm for speed v in mm/s.

| [MKS profile](../../firmware/config.yaml) | Speed | Estimated travel after trip |
|---|---:|---:|
| Seek | 10 mm/s | 0.4125 mm |
| Slow approach | 1.5 mm/s | 0.0470 mm |
| Normal traverse | 40 mm/s | 4.0125 mm, outside allowance |

The 1 mm to the X−133 CAD check boundary leaves 0.40 after setup error and the 0.50 measured travel allowance. Even with maximum rightward adjustment the model retains 0.55 before plunger bottom at X−132.60. **X−133 is a geometry check only.** At that boundary only 0.15 remains in the worst slot position. Neither switch tolerances nor actual braking are guaranteed. Doubling latency or reducing braking to 100 mm/s² exceeds the seek allowance. The 300 ms settling delay follows stopping. Never use full traverse to find the switch.

## Rebuild

Run from the repository root with the [CAD and simulation environment](../../README.md).

```sh
PYTHONPATH=cad:. python -m hand_home.model
PYTHONPATH=cad:. python -m hand_home.audit
python -m unittest cad.hand_home.test_contact
```

[Audit](audit.py) checks the original hand-feed frame plus the seated lift-off pane against the added hardware, then the generic carriage across −133…+130.3. Relative switch travel includes the ±0.50 adjustment. Both plate versions are checked at six positions and three settings. The FS90 check includes the rigid seat, mast and moving [wire kit](../pen_wire/) against the switch. Its rolling loop is in a separate Y band. This does not qualify the wire kit's fixed return on an MKS controller. The loading check covers 16 arm parts through 0–8° against the mount and the two centre-parked carriage variants. The exporter verifies the print mesh and reloads eight STEP solids. These are geometric and electrical screens. Physical repeatability, the actual connector, onward cable dressing and wear remain bench checks.
