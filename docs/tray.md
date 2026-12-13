# Removable catch tray

For a shallower receiver see the [hanging pocket](basket.md). To try the optional [one-bar wing linkage](wing-link.md), allow 267 mm of front projection.

![Catch tray with wings horizontal for plotting and vertical for release](hardware/wings.jpg)

[Tray assembly](../cad/out/tray/catcher.step) · [Printable parts](../cad/out/tray/) · [Source](../cad/tray.py) · [Full machine](../cad/out/batch.step)

Two pivoting shelves support the edges of the moving sheet. After the ink dries, an auxiliary drive rolls the sheet completely out. The shelves then swing down and let the sheet drop face up onto the stack. The leading edge of the stack is accessible through a finger opening. Remove the tray for occasional single sheets.

## Fit

| Dimension | mm |
|---|---:|
| Outside width of tray floor | 359.6 |
| Projection beyond cabinet front | 247 |
| Length of floor | 244 |
| Grit shaft to auxiliary drive centre | 61 |
| Pivot spacing | 312 |
| Floor to underside of moving paper | 72.3 |
| Clear span between wings | 192 |
| Shoe underside below the normal foot plane | 9 |

The [gravity screen](sag.md) led to wider wings and a lower floor. For a level bench, raise the four cabinet feet on a 9 mm board ending flush with the cabinet front. Support the tray floor independently on a 4 mm pad forward of Y −95. Allow relief for fasteners. The bottom of the two stepped shoes is now at Z −26. Check the 2.8 mm web on each shoe before fitting. Use the shoes for alignment only.

The original permission for 180–210 mm overhang was for a sheet. This rigid tray extends further and needs support. Trial it on a workbench. Do not suspend the assembly over a desk by the printed shoes. Give the floor independent support and check the base is restrained before an elevated trial. Leave room for loading and removal. The tray is a nominal layout. No mounting strength or stability test has been performed.

## Hand-operated trial

1. Print one of each tray STL. Check the bed margins on the 244 mm floor halves. Sand and deburr the two paper-facing supports. Use supports for the bores and long hinge barrels if required. Test a short section of the pivot first. Bond and reinforce the two floor halves from underneath, keeping the top flush. Place on a level support.
2. Use the four countersunk Ø4.5 holes on each floor half to align its shoe. Transfer-mark the board through the remaining holes and check the front riser. Seat M4 heads below the ribs, verify the nuts clear the support and check the integrated journal slots at X ±172.5 and Y −61 are square. The shaft runs in the vertical slots. Fit a removable retainer and equal pressure at both ends.
3. Run two 4 × 240 pins through the wing hinges. Fit the two free Ø16 × 11 wheels at X ±140 on short Ø4 axles. Fit matching Ø16 × 10 traction tyres to the common 390 × 8 exit shaft. Confirm actual tyre runout and shim the journals. Bore clearances are starting points. Trial the drive by hand before designing couplers.
4. With the shaft raised and both wings horizontal, hand-shuttle a sacrificial sheet over an empty tray, then over ten dry sheets. Look for centre sag, rubbing, catching at the idlers or contact with the stack. Refine the entry bevel and shielding before applying power. Check the output shaft clears curled sheets. The nominal gap under the raised tyres is 5 mm.
5. Start with the finished drawing parked, pen up. Allow the drying time validated for that ink and paper. Advance Y towards 195 with the exit drive raised. At Y195 the rear edge is still 3 beyond the grit nip. Lower the auxiliary tyres onto the 18.5 mm side margins, release the grit arms manually and turn the exit shaft forward. **Do not command the main axis past its soft limit.**
6. The exit station must see paper and then clear. The sheet travels about 64 mm from the final plot position before the trailing edge leaves the rollers. Verify that the tail clears the nip rather than relying on a timed turn. Raise the shaft. Rotate both wings outwards to 90° so the sheet settles. Check it is flat and within the rim before returning the wings to horizontal. Record each failure separately.
7. Refit the wings and empty the tray after ten. Try ten full stacks before considering automation. Require exactly ten sheets in order on each run with no corner damage, drag, ink transfer, double drops or manual clearing. Test a blocked wing and a missing sheet separately. Stop and inspect on any fault.

## Scope

Run `.cad-env/bin/python cad/drop_sweep.py` for the continuous rotation check. It bounds all intermediate positions against the stepped shoe, raised drive, shaft, floor and a flat ten-sheet stack. There are 371 interval checks on one symmetric half. The shaft must be lifted before the wings move.

The generator samples the wings at 0, 20, 45, 70 and 90° and checks a horizontal sheet halfway through the drop. It checks the parked shaft with the cabinet and a paper envelope at both feed limits and at release. It cannot assess paper curl, dynamics or ink. A rigid sheet can pass in CAD while real stock buckles. The wing servos, shaft lift and preload, mount fasteners, sensors, couplers, cable paths and an automatic handoff from the grit nip are unresolved. The [cost study](sourcing.md) assumes a compliant handoff without an additional pinch actuator. Prototype that separately or add the cost of an actuator.

For the batch version, remove the standalone upper fascia, keys and LED together. Move them 46 mm forward onto the two exit cover halves. Check lead slack and switch depth before bonding. The [covers](../cad/out/covers/) conceal exposed shafts in the full layout. Fit removable clips after deciding where the motor and sensors go. They are cosmetic shells. Keep mechanisms disconnected during fitting.
