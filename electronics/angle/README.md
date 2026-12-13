# Roller angle · A1

[![Populated roller encoder with side-entry JST socket](preview.png)](drawing.pdf)

Four identical boards monitor pickup, separator, transfer and exit. Each reads its own shaft. A turning shaft can still slip against paper. Use [independent marks on the sheet](../../docs/measurements.md) to evaluate registration.

[Dimensioned views and layers](drawing.pdf) · [Schematic](schematic.pdf) · [KiCad project](angle.kicad_pro) · [PCB](angle.kicad_pcb) · [3D STEP](angle.step)

![Front, back and the two copper layers](layers.png)

## Fit

Install the chip towards the magnet and J1 towards the rear. The back cross marks the nominal shaft centre. Use four M2 × 6 screws and the [existing centred carrier](../../docs/feedback.md). The pattern matches the bought board. This PCB has **2.2 mm holes** and a single connector. Its smaller holes leave room for the socket and reduce lateral play.

The [fit script](fit.py) rotates the exported KiCad STEP into the carrier assembly and checks for solid intersections. The nominal package-to-magnet gap is **1.505 mm**, the socket clears the carrier by 1.045 mm and C1 by 3.205 mm. This uses KiCad's generic SOIC body. Verify the delivered package height, magnet seating, rotating runout and cable bend on one shaft. The Hall die lies inside the plastic.

The four M2 bores leave only **0.10 mm radial clearance** around a centred 2 mm major diameter. Dry-fit one tapped print with all screws started loosely. Reject a fit requiring bending or forcing. Verify the plastic bosses clear the socket tabs. Check clearance through the full stroke and magnet field across a full turn before duplicating it.

## Electrical check

The [AS5600](https://cdn-learn.adafruit.com/assets/assets/000/138/130/original/Magnetic_Rotary_Position_Sensor_AS5600_Datasheet.pdf) uses its 3.3 V connection with pins 1 and 2 joined. DIR is low. OUT and PGO are open. Use volatile register reads only. J1 pins 1 through 4 are ground, 3.3 V, SDA and SCL. Use pull-ups on the switch board and select one channel at a time. Check address 0x36, magnet detect and direction during hand rotation before powering any motor.

## Assembly

[Gerber and drills](fab/gerbers.zip) · [Parts](fab/bom.csv) · [Placement](fab/placements.csv) · [Vector plots](layers/)

Use the [prototype assembly checks](../README.md). Verify the dot at U1 upper left, socket mouth at right, and capacitor beside U1 pin 1. The stock [sensor breakout](../../docs/feedback.md) is still a useful first trial if minimum quantities or assembly fees dominate.
