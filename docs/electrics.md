# Removable controller under the paper deck

![Removable controller and power lead arrangement](hardware/sled.jpg)

**Fit the controller through the front.** The MKS DLC32 sits on a printed sled screwed to the base. The vented lower apron, dark throat strip and front wood support come off together. The pen beam, deck, side panels and grip-release shaft can stay in place. The catch tray comes off first. No hatch is needed in the base.

[Controller assembly STEP](../cad/out/electrics/electrics.step) · [Sled STL](../cad/out/electrics/sled.stl) · [Cable saddle STL](../cad/out/electrics/tie_saddle.stl) · [Replacement wood support STEP](../cad/out/electrics/vented_riser.step) · [A4 drilling guide](../cad/out/electrics/drilling.svg)

This optional module uses the [original enclosure](enclosure.md) and checks the [batch machine](../cad/out/batch.step) separately. Its STEP includes a drilling reference for the base, a replacement front support and simplified electronics. Substitute these two wood parts in your assembly. Preserve the other mechanism's holes. The base in this file only shows the added electrical and front support holes.

## Controller and clearance budget

Use the [Makerbase V2.1_003 size drawing](https://github.com/makerbase-mks/MKS-DLC32/blob/main/MKS-DLC32-main/hardware/MKS%20DLC32%20V2.1_003/MKS%20DLC32%20V2.1_003%20SIZE.pdf) and [port dimensions](https://boxyourcircuit.com/enclosures/makerbase-mks-dlc32-v2-1/). The 90 × 70 mm PCB mounts on an 82 × 62 pattern, with holes 4 mm in from each corner. Check the actual hole diameter. The model assumes Ø3.2 holes, 1.6 board thickness and Ø5 screw heads. The nominal DC, USB and card socket centres are 20.22, 35.8 and 62.01 from the board's left edge. Face this edge with the three sockets **towards the operator**.

A [UK marketplace listing](https://www.ebay.co.uk/itm/227380636928) showed a £25.20 starting price across board and screen options. Select the **MKS DLC32 V2.1 board**, confirm the exact revision from photos, included accessories and delivery price. Keep the £25–32 board allowance provisional. The [driver shortlist](drivetrain.md) is separate. The bracket uses printed plastic and small hardware. Reserve about £4 extra for screws, ties and pads if spares are unavailable. This excludes the supply, wiring and panel connectors. An alternative controller would need a matching mount and a new [firmware pin check](../firmware/README.md).

| Check | Result in mm | What the builder must confirm |
|---|---:|---|
| PCB underside above wooden base | 7 | Leaves 4 above the sled floor. Check solder tails and underside pins individually. |
| Maximum assembled height including driver, plugs and ties | 33.6 | The budget is 25 above the PCB top. Measure the assembled module including headers and heatsinks. |
| Deck to driver envelope | 18.5 | Keep air space open. The deck blocks driver access from above. |
| Rear connectors to middle wood support | 8 | Turn wires sideways above the PCB, within the total height limit. |
| X motor to DC lead envelope | 12 | Check the motor connector and actual loom under movement. |
| Service sweep below Ø8 grit shaft | 8.4 | Do not tip the sled as it leaves the base. |
| Service sweep below optional Ø6 release rod | 3.9 | This limits assembly height even though the deck is higher. |
| Parked DC plug beside service sweep | 4 | Confirm the wire flexes without pulling on its plug. |

Only the controller and its plug-in drivers are packaged here. The [batch accessories](sourcing.md), separate servo buck, fusing, switch, face controls and their harnesses still require rated parts, mounts and a wiring trial. Preserve a low routing space at X −10 to +118, Y6 to 98, Z3 to 33 for loom slack and labelled inline disconnects. Routing is a space reservation. Neither Wi-Fi range inside the case nor actual flexible cable motion has been verified.

## Print and drill

1. Print one sled flat and two identical saddles with their channels up. Use the supplied bed-oriented meshes. Trial the bridges over the small tie slots and tap a pilot coupon before committing to the sled. Deburr every cable contact. The [thermal review](thermal.md) also applies to these printed parts.
2. Print the [guide](../cad/out/electrics/drilling.svg) as **A4 portrait at actual size**, with no margins added by the print application. Confirm both 100 mm scales. Cut out the two templates separately. Lay each on the top face with the labelled edge at the front and the matching side flush. Mark the centres and remove the paper before drilling. Use the dimensions below as a cross-check.
3. Tap the four 2.1 mm board pilots M2.5 and four 2.5 mm base pilots M3 in the print. Seat the controller with four M2.5 × 6 pan heads. Check for component and track clearance before tightening. Secure the sled from below through the 12 mm base using four M3 × 18 pan heads, giving 6 mm engagement. Leave the underside of the plate flat. The recessed groove between the right-hand slots accepts a thin cable tie.
4. Fix the two saddles with one 3 × 12 wood screw each through the counterbore before laying the lead. Check heads sit below the channel. Pass a narrow tie through the transverse slot and retain the lead gently. Avoid crushing insulation. The assumed wood pilots depend on actual stock and screw root diameter.

| Mark | X from left edge | From front edge | Hole in base |
|---|---|---|---|
| A | 80 and 184 | 62 and 128 | Four Ø3.5 through |
| B | 62 | 87.5 | Ø2.5 pilot, 9 deep from above |
| B | 20 | 149 | Ø2.5 pilot, 9 deep from above |
| C | 119, 224, 311 | 11 | Three Ø4 through |

### Front support and intake

Reuse the cabinet's 296 × 12 × 52.1 wood strip. In the left end, remove a **52 × 26** notch, 10 above the bottom face, with R4 inside corners. Drill the two corner radii and saw to the tangent lines. Keep the 16.1 mm top strip continuous and level. Fit at Y −29. Centre the support across the base and transfer the C holes to its underside. The model uses 2.5 mm pilots 20 deep for three 3.5 × 30 pan-head wood screws from below. Check pilot and edge splitting on scrap first.

Bond the two apron halves to their matching throat strips, keeping the 312 × 7 paper passage clear. Mount both halves to the wood with pads about 1 mm thick, bridging the centre joint and avoiding the slots. The service check allows 30 × 34 pads centred at X −70, 0 and +100, Z23. Leave the assembly separable from the deck, side panels, end fillers and upper control fascia. The end fillers nominally touch the top of the strip and there is no side clearance at X ±204. Sand a small sliding fit before bonding and confirm the assembled throat is flush. Pull by the wood during service. The adhesive only retains the face trim.

The unmodified support begins 1 mm behind the apron. Its straight projection leaves six full slots and half of one open, **345.5 mm² of 850.4 mm²**. Air can also move sideways in the 1 mm gap. The notch clears all 16 projected slots through the support. Nearby hardware and wires still restrict airflow. The aperture area is a geometry result, with no claim of measured cooling.

For a local stiffness check, model the remaining 12 × 16.1 strip as a 52 mm cantilever under a 10 N end load. Assume effective wood stiffness E = 4,000 and G = 250 N/mm² for an exploratory calculation. [Metsä Wood's UK declaration](https://www.metsagroup.com/contentassets/e88d982a53d84ba08e72f4e76b324a3a/uk_doc_metsawood_spruce_mg_plywood_2022-11-07.pdf#page=3) illustrates the dependence on grade, plies and direction. The offcut's properties and actual load need checking. With I = b h³ / 12, bending contributes FL³ / (3 E I) = 0.028 mm and shear contributes FL / (5 G b h / 6) = 0.013 mm. The nominal root bending stress is 1.00 MPa. Joint movement, grain defects, corner concentration and long-term creep remain unmodelled. Compare the deck with a straightedge before and after the notch. Stop if the lip splits, sags more than 0.1 mm under the trial load or shifts the calibrated paper plane.

## Wiring and service

Keep the mains supply **outside** the cabinet. Only the isolated low-voltage DC output enters through the left wall. The model reserves the existing Ø12.5 hole at Y138, Z23 for a connector with up to Ø12 body and Ø16 outer flange. Inside it allows 10 mm of depth for the rear housing and terminals, a 6 mm cable envelope and 14 mm centreline bends. Fit dimensions and current rating are unconfirmed. Check barrel size, polarity, supply transient limits, connector insulation, cable bend radius, strain relief, fuse and switch ratings against the actual hardware before wiring. Leave the other openings covered until fitted. Follow the [commissioning sequence](../firmware/README.md).

Use a low right-angle plug at the board, pointing left, with a body within 24 × 18 × 12 mm and up to 10 mm inserted barrel. It routes down the left side of the sled, under the X motor and back to the side inlet. Check the socket overhang and barrel length. Leave the forward length flexible enough to disconnect. Arrange motor, limit and servo leads as a flat bundle with accessible disconnects to the right. Verify their phase and pin assignments before closing. Pull-test the restraints and sweep the moving pen harness over the entire rail.

1. Isolate all supplies, including USB. Remove the pen, paper and catch tray. Move the machine to a supported bench with underside access. Never reach under the installed shelf to release a loaded machine. Keep the grip handle stationary, with no fingers in the nip.
2. Remove the three C screws and slide the front wood support and attached trim straight forward by 40 mm. Support the deck and avoid loading its unsupported front edge. The sides and release lever stay in place. The handle clears the apron sweep by 6 mm and the fixed stop bolt by 43 mm. The check covers 61 angle intervals for the lever, cams and locknuts. For temporary access, the model checks a 16 × 16 corridor to USB and a 16 × 5 corridor to the card. These passages do not provide room for fingers or thick moulded plugs. Service the board outside the machine if access is tight.
3. Pull the DC plug straight forward 14 mm, move it left below the shaft and park beside the sled at X −143. Disconnect the remaining labelled harnesses. Hold the sled while releasing the four A screws from underneath. Draw it straight out by 160 mm using the front finger tab. Keep the cables and pull loop clear of both shafts.
4. Set or change drivers only with the board accessible and unpowered. Check heights again before reinstalling. Refit the front support before moving paper. Check the gap, screw retention, roller tracking and cable clearance after every service. Replace worn screw seats. Repeat the [supervised temperature test](thermal.md#bench-validation) with the shell shut before any batch trial.

## Rebuild and limits

Run `.cad-env/bin/python cad/electrics.py` from the repository root. The [generator](../cad/electrics.py) checks the controller and relieved support against the original cabinet and the batch assembly, tests straight extraction envelopes for both support and sled, checks the DC disconnect path and verifies the optional release hardware. It reads back the 27-solid STEP and checks both print meshes. Connector and component volumes are clearance allowances. The flexible wires, release of the real adhesive-backed trim and operator hand access need physical checks.
