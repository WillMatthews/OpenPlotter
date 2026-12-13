# Electronics in the shelf plotter

[Inspect the 19 boards and 277 placements in the offline 3D viewer](../../cad/explorer/)

[Download the complete STEP assembly](installed.step.zip) · [Open the service drawing](layout.svg) · [Mounting hardware and drilling guide](../transport/fit.md)

[Connector and wire schedule](../loom/) · [Encoder loom overlay and alternate rear panel](../routes/) · [USB service lead](#optional-side-exit-for-pico-usb)

![Cutaway with the motion board, encoder mux and transport controller on the base](cutaway.png)

The drawing uses [Motion A3](../motion/) and [Transport A2](../transport/) with the A1 encoder multiplexer. The cutaway hides the deck, upper assemblies and front support to show the three base boards at their installed coordinates. It uses the actual KiCad body models, copper and silkscreen artwork. Colours, metal finishes, wood grain and small rendering bevels are illustrative. Cables are omitted. The physical arrangement is still untested.

![Plan, elevation, control positions and sensor station key](layout.svg)

## Explore the assembly

Extract the ZIP and open `installed.step` in an assembly-aware CAD viewer. The file expands to approximately 86 MB. The machine is in its drawing position with the top feeder and hanging pocket. X points right, Y toward the wall and Z up. Hide `Shelf/deck`, `Shelf/window`, the roof halves and paper to inspect the controller bay. Isolate any `board_*` group to see the PCB and individual component references. The drawing is a location guide. Use the [base template](../transport/mount/base.svg) for drilling.

| Drawing | Installed group or station | PCB count | Factory placements |
|---|---|---:|---:|
| A | [Motion](../motion) on the slide-out sled | 1 | 61 |
| B | [Transport](../transport) on M3 posts | 1 | 104 |
| C | [Mux](../mux) on M2.5 posts | 1 | 16 |
| D | [Controls](../panel) behind the right fascia | 1 | 9 |
| 1–4 | [Angle](../angle) facing pickup, separator, transfer and exit magnets | 4 | 12 |
| 5, 7, 11 | [Transmitter](../paper/paper-tx) on stack bridge, density arm and rear pocket wall | 3 | 6 |
| 5, 11 | [Receiver](../paper/paper-rx) on stack bridge and front pocket wall | 2 | 16 |
| 7 | [Analogue receiver](../paper/paper-analog) beneath the deck | 1 | 3 |
| 6, 8, 9, 10 | [Reflective pairs](../paper/paper-reflect) at the pad, transfer, both edges and exit | 5 | 50 |
| **Total** | **9 designs** | **19** | **277** |

These are placement counts for one assembled machine. Add the socketed Pico WH separately. Its module and pin models contribute two extra solids. The 19 substrates, 277 placements and two module solids give **298 KiCad solids**. The `Shelf` group contributes 440 solids including the stock, active sheet and copies. In all, **738 solids** were read back and passed validity checks.

The harness, end switches, external supplies, independent seat sensor and commissioning hardware are additional items. The 11 optical boards use the [paper station mounts](../paper/README.md). The stock and pocket beams have separate transmitters and receivers. The original central edge detector in `Shelf/edge_sensor` remains a mechanical placeholder. It is separate from the two custom edge boards. The STEP replaces the old controller and side barrel input, angle-board substitutes and front control mock-ups. It includes revised rear panels, support bores, the drilled base, control buttons and clips, printed optical carriers, four additional deck windows, both sizes of spacer and fixing hardware.

## Clearances to check in person

* **Left side.** The Pico USB port faces a wood strip. Its local reservation requires a preconnected elbow exiting left. It stops inside the cabinet at X−120. The motion panel plug points left and its reservation ends at X−126. The fascia loom reaches X−193. The [panel return](../fascia/) connects those points through a replacement left apron with three retainers. A separate optional USB route is outlined below. Before fixing a side opening, check the loaded sled stroke, service loop, shaft and cam clearance, the adjacent stepper and a retainer for the actual plug. Disconnect crossing leads before removing the sled. The previous barrel opening has no connector or qualified strain relief.
* **Rear.** The power bores carry three separate low-voltage cable pairs. Match each feed to the [board wiring plan](../README.md) before applying power. The pair reservations extend 11 mm beyond the rear face. Allow extra bending and strain-relief space at the wall. The stock bridge reaches Y258.375, leaving only 1.625 mm to the nominal 300 mm shelf's rear edge. Leave space behind or above that bridge for loading, wiring and shelf rails.
* **Inside.** The encoder trunk passes only **0.85 mm** above the motion sled. Turn its four branch cables before the rear support. The shaft chips have a nominal **1.505 mm** package-to-magnet gap. Test encoder alignment and full lift travel. Keep the Pico antenna clear of wiring and metal. The [mounting study](../transport/fit.md) gives further plug clearances.
* **Paper.** Optical axes are checked against nominal positions. The pocket boards follow the sloping walls. Their package centres are within 0.12 mm of Z−166 in the rigid model. Real alignment depends on wire thickness, adhesive, opaque masks, smooth protective film, cloth flexure and the loaded shape of the receiver. Test paper curl and reverse travel with a sacrificial sheet. Optical performance and retention still need measurement.

## Optional side exit for Pico USB

[Routing drawing](service.svg) · [Cable space and alternate saddles](service.step) · [Print two replacement saddles](usb-saddle.stl)

Use this route when a low-profile plug exiting to the left is available. The original assembly retains both 14 mm cable saddles. To overlay the optional STEP at the same origin, hide `tie_saddle_0`, `tie_saddle_1`, `saddle_screw_0` and `saddle_screw_1`. The five solids in the overlay are two taller supports, two fixing screws and an orange Ø6 cable allowance. The overlay begins where the USB allowance in the [connector study](../transport/fit.md) ends.

The five overlay solids passed the interference screen against the other 734 installed solids and the controller keepouts. The Ø6 allowance has **3.0 mm clearance below the X motor**, 10.5 mm at the left stand and 3.25 mm radial clearance inside the bare side opening. A sleeve reduces the radial clearance. The replacement saddles leave only 0.5 mm radial clearance in the printed groove.

1. Use a flexible lead that can follow a 16 mm centreline bend radius. The trial path runs at Z23 from X−120, Y−7 to X−230, Y138. This section uses 228 mm of cable. Leave about 185 mm more between the elbow and the start of the trial section, plus slack and the external run to the host. Check the supplier's minimum bend radius before installation.
2. Check threading **before** fastening the side panel. Pass the free end through the vacant Ø12.5 mm barrel hole. A moulded USB-A plug typically needs a wider opening. Measure the complete plug including the boot and reject any lead that cannot pass. Fit suitable split abrasion protection and external strain relief. Leave room for the cable at the left of the machine.
3. Replace both low saddles. Print the 23 mm parts flat in the supplied orientation. The grooves run front to rear at X−138 and X−180. Fit M3 × 20 pan heads from above, with heads up to Ø6 × 2.5 mm. Use the two existing pilot centres at (−138, 47.5) and (−180, 109). Check the nominal 7 mm engagement in a wood coupon. Thread a narrow cable tie through each cross slot. Secure without crushing the lead.
4. Check the actual cable below the X motor, beside the transfer bracket and over the moving sled. Use the [encoder harness study](../routes/) for the nearby roller leads. The optional model does not include ties, side-wall fittings or exterior cable sweep. Trial service access with power disconnected.

## Verification and rebuild

[build.py](build.py) reads the nine populated STEP files and matching placement tables from the [board projects](../README.md). It identifies every part by its position relative to the drill origin. It retains the exported library geometry, including approximate connector and optical packages. KiCad exports a 1.51 or 0.71 mm substrate solid for these nominal 1.6 or 0.8 mm boards. Use nominal production thickness for hardware selection. Small gaps between solids in this assembly can represent omitted copper or adhesive.

The draw check compares all installed mechanical and media solids, each board against the machine and other boards, plus **53 check-only reservations** and **8 optical corridors**. Reservations comprise 47 controller, power, antenna and mux allowances, four encoder plugs and two panel harness allowances. These volumes stay out of the STEP. Optical corridors exclude their intended paper targets. Geometry internal to a single KiCad board is covered by the board's own checks and is excluded from the inter-board collision screen.

The registered, handoff and eject poses repeat the board and reservation checks, including the moving encoders. Eject omits the released page. The broad phase uses bounding boxes and the detailed screen rejects common volumes over 0.00001 mm³. These stationary checks leave intermediate motion, access with tools, solder fillets, flexible harnesses, RF, temperatures, physical diagnostics and powered testing open.

From the repository root with the [CadQuery environment](../../cad/) active, run

```sh
python electronics/installed/build.py
python electronics/installed/layout.py
python electronics/installed/usb.py
```

The second script opens the ZIP independently, checks the four magnet axes and 11 optical positions and directions, then draws the service view using projected component bounds. The side profile simplifies the sheet, receiver, rollers and enclosure. For the optional local cutaway use Blender 5, Inkscape and a temporary mesh directory.

```sh
work=$(mktemp -d)
python electronics/installed/meshes.py "$work/mesh.jsonl"
blender -b -t 4 --factory-startup --python-exit-code 1 \
  --python electronics/installed/render.py -- "$work/mesh.jsonl"
```

The [source library licence and KiCad design exception](https://www.kicad.org/libraries/license/) apply to the KiCad models. See individual project notes for supplier proxies and tolerances.
