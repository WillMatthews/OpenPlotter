# Lean hand-feed assembly · 400 mm guide

[Additional print beds for the rail and socketed board](../printset/#optional-hand-feed-changes)

[Download both STEP assemblies and the changed stock](lean.zip) · [Four A4 build sheets](assembly.pdf) · [Print changes](print-changes.csv) · [Long sled STL](sled.stl) · [Socketed base coordinates](holes.csv)

[![Assembly with the cover and paper deck removed to expose the 400 mm rail supports, drive and socketed board](overview.png)](assembly.pdf)

The [printed-end study](../../docs/lean/) now fits the complete [manual cabinet](../manual/). Both assemblies use A4 landscape, the original driven grit shaft, two sleeved pressure wheels and hand loading. The motion envelope is a 10 mm pen in the generic lift. This is a **fit study**. Make and test one wheel pair before committing to the rail, carriage or electronics.

| In the archive | Contents | Use |
|---|---|---|
| `lean-mks.step` | 183 solids, short sled and MKS clearance model | Existing manual electronics and wiring. Keep the [manual base pattern](../manual/base.pdf) and both rear supports. |
| `lean-socket.step` | 454 solids, including the [socketed prototype](../../docs/lean/controller/) imported as 263 solids, supply, plug and buck reservations | The Lean controller option below. Check the full equipment and protection costs against the [price study](../../docs/lean/). |
| `base.step`, `riser_112.step`, `riser_198.step`, `sled.step` | Individual modified stock | Socketed build only. Use the full-size timber patterns on sheet 4. |

Units are mm. From the front, +X points right, +Y goes towards the wall, and Z0 is the top of the base. The front left of the base is X−200, Y−40. The archive contains alternative assemblies. Open one at a time. Their controller and [power arrangements](../../docs/lean/controller/#assemble-and-inspect) are different. Keep the 24 V Lean supply away from the 12 V custom Motion board.

## Printed parts and hardware

Start with the [manual print set](../printset/hand.csv). Add one [left end](../../docs/lean/endL.stl), one [right end](../../docs/lean/endR.stl) and four [equal motor shims](../../docs/lean/shim.stl). For the socket option replace the short sled with [this one](sled.stl). It prints underside down, 116 × 145 × 11 mm, 43.81 cm³ solid. The thin case parts called `endL` and `endR` stay in the pack. The guide supports have distinct keys `rail_endL` and `rail_endR`. The [CSV](print-changes.csv) gives the six added keys and one conditional replacement. The two cable saddles use the original STL.

| Location | Fit and verify |
|---|---|
| Rail | Replace the 350 mm guide, 2020 beam and T-nuts with the 400 mm MGN12R/H set on two printed supports. Confirm the actual centred hole pitch before tapping. This model assumes holes 12.5 and 37.5 from either end. Use four M3 × 12 socket screws, Ø5.5 × 3 heads in Ø6 × 3.5 recesses, 7.5 nominal thread engagement. Remaining rail holes are omitted. Check block passage, clamp load and end retention. |
| Support screws | One M5 × 25 from beneath each stand and M5 × 14 from beneath each motor/idler shelf. Both reach 11 into 15 deep pilots. The nearest M3 and M5 core envelopes clear by 2.55. Fit before the outer covers. Test threads on scrap and reject creep or splitting. |
| Motors | The model uses the minimum 21.5 shaft lengths from the [motor study](../../docs/lean/). Four M3 × 8 on X give 5 engagement through the 3 shelf. Four M3 × 12 on Y give 4 through the 5 slotted web plus 3 shim. These are trial lengths. Measure safe blind depth and allow for washer thickness. The Y hub starts at X174 and sits 2 into the web opening. Set the hub screw on the flat and test for slip with power removed. |
| Upper wheels | Four 624ZZ bearings, two 10 long silicone bands from 12 ID × 15 OD stock and two 4 long spacers, 6 OD × 4 bore. Keep the M4 × 30 axles, 1 thick inner-race washers and locknuts. Move each washer and nut 0.5 towards the arm. Centre each band at absolute X143. Check installed width, rotation, sleeve retention and free play. |
| Case | Keep six Ø4 clearance spacers 4 thick, OD8. The model shows 4 × 20 pan-head wood screws with 3.1 core and Ø8 × 3 head. The two 5 thick sides give a shell width of 418. Allow **424** across screw heads. Drill each base edge at 20, 124 and 230 from the front, 6 above the underside. Nominal Ø3.2 blind pilots extend 13, with 11 screw penetration. Test on the selected stock before drilling six holes in the edges. |

The sleeved diameter is estimated from conserved rubber volume at constant length, √(13² + 15² − 12²) = 15.811. The arm closes 0.200° beyond the stock position to make unloaded contact with the 0.10 sheet. The axle, locknut and spring pin rotate with it. Real spring load compresses the silicone. Measure the loaded nip and compare tracking in both directions. Do not change feed steps based on this free-wheel diameter.

## Socketed option

The rear terminals end at Y88.5, only 17.5 ahead of solid timber in the manual build. The new sled carries both the controller and regulator. The power tails stay attached to the terminal screws during extraction.

1. Use the [manual base instructions](../manual/) for A–E. **Omit both old F holes.** New F1 and F2 from the front left are (92.5, 220) and (23.5, 178). Drill Ø2.5 only 9 deep from above. Both saddles turn 90° about Z so that the cable runs along X. Keep the screw to the right of centre. The full [hole table](holes.csv) includes the new F positions. Drill the six side pilot holes separately.
2. Check the 100 mm bar on sheet 4 at actual size. Hold the 296 × 52.1 × 12 supports as viewed from the front. All offsets start at their own **left edge**, heights from their bottom. On the Y112 support remove 104 × 23 starting 21 in. Cut the USB port 15 × 14 starting 3 in and 15.84 up. Back the thin 3 mm webs during cutting. On the Y198 support remove 94 × 36 starting 52 in. Keep the top edges continuous. Dry-fit the cables and test deck deflection before fixing. Fit the left back with removable fastenings, for example thin pads in the 2 gap behind the solid timber. Retention and clearance need proving.
3. Dry-fit the [90 × 70 carrier](../../docs/lean/controller/) on the original four studs. Check every plug and trim solder tails. J3 and J4 reserve 6 × 12.4 × 20 each. J5–7 allow for female sockets over the matching pins. The PCB STEP proxies stop at the installed module and cooler envelopes. J8 remains the bench link described in the controller instructions.
4. Mount the bare [WAV-29035](https://thepihut.com/collections/voltage-regulators-buck-converters/products/dc-dc-buck-mini-module-3-3v-5v) in the 33 × 16 × 5.7 reservation on the rear pedestal. The underside needs insulation. A 0.15 dielectric pad is shown. Confirm underside solder height, orient the wired end towards J2 and secure through the slots with a narrow tie. Recess the tie below the sliding face and keep it off components. Check thermal limits with the deck fitted. Leave the module external if the delivered layout cannot be supported safely.
5. Connect the **four** short J2 wires according to the [pin table](../../docs/lean/controller/). Misconnecting the 24 V input and 5 V return can destroy the servo. J1 uses an inline keyed disconnect at Y146 so the sled can be removed independently of the inlet. The two 12 × 13 × 12 halves are clearance reserves for an [XT30U pair](https://www.rotorama.com/assets/docs/b44c1efac18d74bc06d6cbcc02bbcd47/45426-1/manual-xt30u-en.pdf#page=4) with measured boots. The cited pair is 20.1 ± 0.5 long and 10.2 ± 0.3 high. Verify the missing transverse dimension, polarity and mating stroke. Keep recessed contacts at the source. Check barrel dimensions, thread reach through the 5 wall and strain relief on the selected inlet. Include a suitable upstream DC fuse and independent cutoff. No mains wiring enters the cabinet.
6. J1 has a 44.5 straight reach to its connector reserve. J2 has roughly 63 of routed centreline to the buck with an R18 turn. Route the fixed supply pair in the Ø5 allowance with R16 bends from the left inlet at Y138, past both saddles, to the disconnect. USB uses the separate Y160 opening with a short 11 × 18 × 6 plug, Ø4 lead and R16 bends. Feed the small plug through before mounting the PCB. Protect edges, restrain cables and measure actual lengths including termination allowances. The bundle models omit individual wire fan-out, boots, ties, wall grommets, full motor and moving pen wiring.

### Removal

Disconnect external DC and USB and wait for discharge. Move the unit off the shelf to a supported work surface for rear and underside access. Remove the pen and sheet. Remove the left rear cover and separate the two-pole plug through the rear opening, pulling only on its housings. Loosen the fixed ties if needed. Undo the front riser screws and take off the lower front and vented support. Unplug USB from the controller and park the lead fully to the left of X−126. Release the motor, sensor and pen leads. Remove the four underside sled screws and support the sled on a level extension for a straight **190 mm** pull. Do not lever the PCB or pull on wires.

The 190 mm extraction sweep leaves 6.00 below the shaft and 3.00 at the middle support. The installed USB and supply paths are 4.34 apart at their nearest. Vertical room above the J3 and J4 lead reserves is 16.20. J5–7 have 20.80. Check these distances against the actual cables and release tabs.

The sleeve and bracket trials still need measured alignment and fastener checks. Verify finger and tool access through a cardboard mock-up before bonding the rear supports. The solid checks allow unplugged travel only. They do not simulate bend forces, connector release, cable twist, heat, end-stop wiring or switch operation. The printed fascia buttons have no controller function assigned here.

## Rebuild and check

Run at the repository root in the [CAD environment](../../README.md) with drawing dependencies, Blender and Poppler. The STEP route uses the saved controller model. Local regeneration needs no network access.

```sh
PYTHONPATH=cad python cad/lean/export.py
PYTHONPATH=cad python cad/lean/audit.py
PYTHONPATH=cad python cad/lean/book.py
```

The exporter checks every non-electronic solid for validity and interference, then checks the surrounding geometry against all 263 populated PCB solids. Electrical package internals and mating interfaces within the PCB import are taken as supplied. Both assemblies and all four changed stock files are read back and counted. The audit checks the exported base bores, 566 carriage intervals over X−132 to +130, pen and sheet endpoints, four opening angles to 8° with the carriage parked, and the moving service envelopes. Nominal case gaps are 4 at the rail ends and only **1.25 at the motor shelves**. Check side bow and actual screw seating.
