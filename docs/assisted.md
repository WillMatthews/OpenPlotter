# Assisted A4 prototype

[Optional bench stands for three servo trials](actuators.md)

![Locations of the three left controls and close-up of the grit release](hardware/controls.jpg)

[Assembly supplement · sheets 11–16](assisted.pdf) · [Common sheets 1–10](assembly.pdf)

[Whole machine STEP](../cad/out/assisted.step) · [Exit module STEP](../cad/out/exit_lift/exit.step) · [Exit parts](../cad/out/exit_lift/) · [Exit force calculation](../cad/out/exit_lift/load.json)

Use this version to investigate the transfers one at a time. It combines the original shelf case with hand-operated pinch release, transfer and exit lifts, four motor mounts and four shaft sensors. A 0.10 mm page runs across the machine long edge first. The finished stack below it represents nine previous pages. The [offline controller](transport-control.md) can rehearse automatic sequences. A person must still support and operate the mechanisms on this prototype. **Do not start a batch on this hardware.**

## Which parts change

Use the original [assembly drawings](assembly.pdf) for common parts. Start with the [tracking fixture](bench.md) and measure the [return error](measurements.md). Build the extra stages only once the grit drive repeats. Do not print both sets of alternative parts.

| Area | Use on this model |
|---|---|
| Under the deck | [Controller sled, vented front riser, ties and drilling guide](electrics.md). Add the [two spring anchor holes](release.md) to the same base. |
| Pinch wheels | [Release kit](../cad/out/release/) with revised cheeks and angled lever. For the common left wall use [sideL_both](../cad/out/relay_lift/sideL_both.stl) instead of either single-control version. |
| Pickup and separator | [Right wall and two fixed motor cradles](../cad/out/auxiliary/), [left wall with sensor pilots](../cad/out/feedback/magazineL.stl), indexed D and round [treads](auxiliary.md). Use the **15 × 2** pickup rings. |
| Transfer | [Lifting towers and bearings](relay-lift.md), slotted cradle and one pair of round input treads. Use the loaded pressure measurements to decide whether to omit the left trim shim. |
| Four driven tubes | Four identical [drive inserts](../cad/out/auxiliary/insert.stl), [four sensor heads](feedback.md). Only fixed shafts need a thrust spacer. |
| Catcher | Keep [shoes and wings](../cad/out/tray/). Substitute both floors and both guards from [exit_lift](../cad/out/exit_lift/). Use **two each** of the same slide and cam. Add the orange knob, third fixed cradle and two exit hubs. |

The model includes round clearance and fastener envelopes, simplified bought components, a shelf, paper and electrical keep-out volumes. It lacks final wiring, electronics for the batch accessories, switches, powered lift linkages, a wing lock, validated platen pressure and most enclosure attachments. The STEP is a design review file. Real hardware, adhesive and wall brackets still need checking.

## Assemble the exit by hand

![Raised and engaged positions of the motorised exit rollers](hardware/exit.jpg)

All dimensions are mm. Positive X is right. Work with power disconnected and the guard off. Support the wings independently. The plate under each slider is part of the floor. A 2 mm relief on its inboard edge clears the idler seat at the end of the wing swing.

1. Check the 244 mm pan fits your bed with brim allowance. Print a short rail section before the pans if possible. The T-shaped guides have 0.30 nominal side clearance. Remove all support material under the guide bridge. Check that both slides descend under their own weight. Orient the small Ø2.5 pilots outwards. Tap M3. The outside faces are X ±176.5.
2. Fit one plain Ø8 ID × 12 OD × 8 bush per slide, centred in the Ø12.1 bore. Verify fit on a scrap. Retain the outside without contaminating the bore. Check the moving centre is 10 above the slide bottom. Keep the guide and bushes free of binding.
3. Leave the tube ends bare. Feed a **358** long Ø8 × 1 tube through one bush and the vertical slot. Thread on a 4 wide Ø12 collar, both exit hubs and the other collar inside the tray. Continue through the opposite slot and bush. Set the hubs at X ±140 with three 12 × 2 rings each, collars at ±158.85. These nominal locations give 0.15 end float per side against the inner cheeks. Check actual endplay against the sensor flange before fixing anything.
4. Dry-fit the D insert and magnetic cap. Centre and secure the [fixed-style cradle](auxiliary.md) on the **moving** right slide with two M3 × 10 screws. Verify the motor is seated, then fit the left [sensor](feedback.md). Do not trap wires in the guides. Confirm both sides move 5 freely with leads connected.
5. Place each Ø11.4 cam in its slide window. Pass a Ø4 × 396 steel rod through both cams, the two cheek bores and two 4 wide Ø8 stop collars at ±158.75. The rod ends are at X −214 and +182. Align both lobes **down** with the rod axis at Y −61 and Z 80.1. Verify both travel limits before fixing the cams. Check the 0.85 minimum cam wall, rod straightness and the bond around the Ø4.1 hole on a spare.
6. Fit both guards, checking motor lead slack under the raised right cap. Fit the left knob with both Ø3.4 holes horizontal. Restrain the guard independently. A loose guard cannot take the locating pin. Use a removable Ø3 × 16 pin with a head through the rear hole. Remove it, support the load and turn 180° to raise. Reinsert it at the other stop. Do not rely on the raised eccentric to stay put without restraint. Confirm the grit lever clears the knob and keep fingers clear of the closing gap.

Cut the 396 rod, two 240 hinges and two 23 idler pins from one metre of Ø4 stock with 78 left for kerfs and trials. The three input tubes use 966 of a metre. This hollow exit needs another metre of [Ø8 tube at £7.70](https://www.diy.com/departments/aluminium-round-tube-l-1m-dia-8mm-t-1mm/254238_BQ.prd) unless an offcut is available. Allow separately for bushes, collars, lock, screws and bonding. The original free solid exit rod does not accommodate the nested drive.

## Check contact before driving

Measure each wheel over a single sheet with a small force gauge. Lower the drive slowly, with no hand pressure on the slide. At the nominal 62.4 axle height the tyres touch the paper over idlers at Z 46.3. The cam gives 0.6 free movement before it starts lifting. Raised height is 67.4. The upper slider clears the cover by only 0.6. Check loaded height, tread runout, wire drag and clearance over a full revolution. Check the sheet for marks and sideways drift.

The [gravity model](../cad/exit_load.py) estimates 70 g moving mass from solid volumes, assumed densities, a 10 g motor and a 10 g sensor kit. It resolves the weight and moment onto contacts 280 apart. Available pull per side is friction times remaining normal load, less 0.02 N idler drag and half the sheet load. It assumes 80 gsm paper and acceleration of 200 mm/s².

| Trial | Slider loss per end | Grip coefficient | Sheet drag | Contact L / R | Pull reserve L / R |
|---|---:|---:|---:|---:|---:|
| Free | 0.04 N | 0.40 | 0.06 N | 0.265 / 0.341 N | +0.056 / +0.086 N |
| Binding | 0.22 N | 0.25 | 0.15 N | 0.085 / 0.161 N | −0.074 / −0.055 N |
| Light sensor, heavy motor | 0.10 N | 0.25 | 0.12 N | 0.128 / 0.349 N | −0.049 / +0.007 N |

The two adverse cases fail. Do not compensate with more motor torque. Check guide friction, cable bias, idler drag and tyre condition first. Measure the drag of a real page across the full tray and compare **each side** with the resistance. A jammed idler, distorted floor or inked page falls outside this simple model. Nominal quasi-static cam torque is 3.29 N mm, rising to 6.30 with binding. The no-load time for 180° at [0.1 s per 60°](https://towerpro.com.tw/product/sg90-7/) is already 0.3 s. The 0.6 s simulation allows margin but requires position confirmation. Actual servo travel may be inadequate.

## Verify fit

Run the [CAD commands](../README.md) from the project root. The [exit generator](../cad/exit_lift.py) samples five angles. It bounds the vertical travel against fixed tray parts and the rotating wing, pin and idler against the revised floor in 609 intervals, with intentional contacts handled separately. It checks the cam window analytically. The [integration script](../cad/integration.py) bounds the common lever against the dial and pin and checks these five rigid assemblies for solid interference.

| State | Sheet rear Y | Transfer lift | Exit lift | Pinch | Wings |
|---|---:|---:|---:|---|---|
| Registered | +198 | 3.2 | 5 | Held | Shut |
| Initial handoff | +198 | 0 | 5 | Held | Shut |
| End of drawing stroke | +3 | 3.2 | 5 | Held | Shut |
| Tail release | −60.5 | 3.2 | 0 | Open | Shut |
| Drop passage | Sheet omitted | 3.2 | 5 | Open | Open |

At transfer the sheet follows the deck, which is 0.2 below the grit line. A perfectly flat page at grit height would intersect the lowered transfer tyres. The final drawing and ejection poses use a flat sheet. See the separate [sag tests](sag.md) for deformation and [tail release](transport.md) for the remaining 0.5 mm of grip. These are reference poses. Buckling, tolerance accumulation, finger access, service loads and wet ink need separate tests.
