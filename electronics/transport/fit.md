# Installing the two transport boards

The [pocket shelf assembly](../../cad/shelf.py) has room for the transport PCB beside the slide-out controller and the [encoder multiplexer](../mux) behind the centre support. Both sit flat on four 8 mm spacers. The Pico USB socket faces the front. The mux input faces the centre support.

This is a **CAD fit trial**. Make a paper template and dry-fit the actual cables before cutting wood. The new boards use the spare loom space in the [earlier controller layout](../../docs/electrics.md). That layout's side barrel and slack routing are superseded in this variant.

[![Top view and drilling marks](mount/base.svg)](mount/base.svg)

## Base and supports

Use the [full-size guide](mount/base.svg) on A4 at 100%. Check the 50 mm scale bar. With the **top** face of the 400 × 250 × 12 mm base upwards, align the bottom rule with the front edge and the dashed line with the middle of the base. The page covers only the centre portion of the base. Transfer the eight crosshairs. Measurements are in mm.

| Board | X from left edge | Y from front edge | Wood drill | Hardware |
|---|---|---|---|---|
| Transport | 207, 313 | 50, 125 | Ø3.5 | 4 × M3 × 25, 4 nuts, 4 × [M3 spacer](mount/post_m3.stl) |
| Mux | 165.5, 208.5 | 173, 198 | Ø3.0 | 4 × M2.5 × 25, 4 nuts, 4 × [M2.5 spacer](mount/post_m2_5.stl) |

Each pair of X positions occurs at both Y positions. In machine coordinates the front-left corner is (−200, −40) and the base top is Z0. The installed transport occupies X2…118, Y5…90. The mux occupies X−38…12, Y129…171. Its holes are asymmetric. Check the J1 orientation before drilling.

Print the posts upright as supplied or substitute insulating spacers with the same height, bore and outer diameter. The M3 version measures Ø7.2 outside, Ø3.5 inside. The M2.5 version measures Ø6.2 outside, Ø3 inside. Use screws from underneath the wood, then posts, PCB and insulating nuts. Allow Ø6 × 3 maximum for the M3 heads, Ø5 × 2.5 for the M2.5 heads. The feet leave only 2 mm below the lowest head. Check the shelf and screw clearance under load. Limit nut envelopes to Ø6.4 × 2.5 and Ø5.8 × 2. Tighten evenly without bending either board. Check for rocking, solder tails, insulation and creep after warm running.

## Cross-drilling for cables

Drill **horizontally along Y** with supports removed. Use Ø12 through bores, square to the broad face of the two 296 mm wood supports. Measurements below start from the **machine left end of each support** and its bottom edge. Keep that reference when turning a part over.

| Feed | From support left | Height Z | Support centre Y |
|---|---:|---:|---|
| Motion motor pair | 49.5 | 18 | 112 and 198 |
| Motion logic pair | 87 | 18 | 112 and 198 |
| Transport actuator pair | 243.2 | 18 | 112 and 198 |
| J5 to mux J1 | 135 | 11.5 | 112 only |

Use [backL](mount/backL.stl) and [backR](mount/backR.stl) in place of the standard pocket rear panels. They preserve the existing cutouts and add the three power passages. At Z18 there is 3 mm material between each bore and the lower cutout. Keep each low-voltage supply pair labelled and together. Feed the unconnected ends in from the rear and provide abrasion sleeves and separate strain relief. The model reserves 8 × 5 for each pair inside the bores. Check the remaining space with actual sleeves. All three power paths start at Y89.5, behind the terminal bodies. Check the rise into the holes and wire ratings at the actual terminals. No mains wiring goes inside.

The model extends the wires 11 mm past the back panel. Allow additional room to turn the cables before the wall, using the actual minimum bend radius and strain relief. The extra rear space under the protruding magazine is useful here. Check this with the shelf rails installed.

For a complete set of shaft sensors, use the [left panel with two additional cable holes](../routes/) and the right panel above. The [USB extension](../installed/#optional-side-exit-for-pico-usb) below the motor replaces both base saddles.

## Harness order and service

1. With power disconnected and the deck off, check screw and spacer fit. Feed the mux cable through the centre support. J5 exits left and turns through 90° on an 8 mm centreline radius. The cable runs to the rear at X−13, Z11.5, above the right edge of the slide-out sled. The geometric length from board edge to board edge is about 119 mm. Trial a 150 mm lead, securing any slack in the rear bay. The 5 × 3.3 mm bundle reservation clears the top of the sled by only **0.85 mm**. Keep the bundle flat and retained, with no ties around the moving sled. Confirm the entire sled service stroke before proceeding.
2. Connect mux branches 0 to 3 from machine right to left. Their plugs face the rear. The reservation ends at Y189. Turn the wires up or sideways before the rear support. Confirm branch reach, clearance and bus timing with the actual routed harness.
3. Fit the socketed Pico WH. For a local USB connection use a preconnected **left-facing elbow**. The elbow must fit a 23 × 16.8 × 10 mm box at X46…69, Y−13…3.8, Z18…28, with the cable running left in a 6 × 6 channel. The front wood strip obstructs straight insertion. The USB reservation ends inside the machine at X−120. It gives service access with the cover removed. An external port still needs a retainer and a route out of the cabinet.
4. Keep the space over the Pico antenna clear to the underside of the deck, X50…74, Y44…67. The carrier also has a smaller copper exclusion underneath. A metal deck or nearby harness can reduce radio range. Use wired service on the bench until reception and reconnect behaviour have been tested inside the closed case.
5. Route the vertical plugs and leads under Z45.6, 36 mm above the carrier. J13 has **2.5 mm** clearance to the edge sensor holder. J28 has **2.1 mm** to the right paper sensor sled. The 7 mm wire reservations for J6 and J15 share a boundary. Check both latches with leads fitted. Use slim servo housings no wider than 3.4 mm. Keep motor pairs separate from the analogue and I²C runs. Trial the plugs together before clipping the loom. The model reserves a plug at every header to cover both receiver variants. Populate only the [configured receiver](README.md).
6. The [motion controller](../motion) uses the original sled and fixing screws. The panel connector J7 exits left into the space vacated by the barrel cable. Its plug reservation ends at X−126. The front edge of the ESP32 module projects ahead of the board to Y14.75. Keep wiring clear of its antenna. Before removing the motion sled, unplug all crossing harnesses, including the USB elbow and any rear power leads. The fitted endpoints alone cannot prove that a moving plug will clear a shaft or loose cable.

## Reproduce the fit check

With KiCad CLI 9, the KiCad STEP libraries and the project's CadQuery environment, run the following from the repository root. Set the model directory to your local installation.

```sh
export KICAD9_3DMODEL_DIR=/usr/share/kicad/3dmodels
python electronics/transport/fit.py
```

The check imports fresh KiCad STEP exports, verifies the outlines and holes against the fasteners, reads transport and mux connector centres from both placement files and screens 106 transport and 16 mux component bodies. It substitutes the 62 motion STEP solids for the previous controller and barrel input while retaining the original sled and fasteners. It includes space for all nine motion connectors. Surroundings include the control panel envelopes and paper sensor boards, brackets and sight lines. It checks positive intersection volumes at draw, registered, handoff and eject endpoints. The released page is omitted at eject. The [mount STEP](mount/mount.step) contains the five modified cabinet parts, two simplified auxiliary boards, hardware and orange space reservations including the motion connector allowances. The motion board and sled are only in the checks. Supplier component geometry is loaded locally for the checks and omitted from that file. The script reads back the STEP and checks the four printable meshes.

On A2 the two extra 0603 resistors sit at X23, Y37 and X23, Y35 mm from the top left of the PCB. The STEP check finds a 1.2 mm body gap to the nearest neighbour for each and at least 23.2 mm lateral clearance to a 26 mm wide reservation centred on the Pico WH and socket pair. The separate [board audit](verify.py) checks their front paste apertures and drill exclusion along with the four 1206 shunts. Inspect the assembler’s stencil and fitted parts before applying power.

These results cover stationary fit and initial connector escape. Full cable paths to the remote devices, retaining hardware, connector insertion and extraction sweeps, tool access with covers fitted, component tolerances, warping, RF, strain relief and loaded temperatures still require a physical trial.
