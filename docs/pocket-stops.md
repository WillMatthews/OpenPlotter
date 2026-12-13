# Retaining the four pocket rods

![Receiver rods and end links, shown before fitting the retainers](fabric-detail.png)

[Assembly STEP](../cad/out/pocket_stops/pocket_stops.step) · [Printable kit](../cad/out/pocket_stops/) · [Axial and bending check](../cad/out/pocket_stops/stack.json) · [Source](../cad/pocket_stops.py)

Use this option with the [powered pocket](pocket-lift.md). Eight screw-on caps retain four straight, deburred 348 × 4 mm rods. No grooves, adhesives or interference fits are required. The wheels and spacers slide over the rods. Their axial position comes from the inside faces of the two links, so a rod can float without carrying the wheels sideways.

## Cut and print

| Part in the kit | Count | Fitting detail |
|---|---:|---|
| linkL and linkR | 1 each | Replace the initial links. Keep the original slides with rounded relief. Tap four Ø2.5 side pilots per link M3. |
| stop_rearR | 6 | Same cap at both ends of the lower wheel axle and both sling rods. Six M3 × 10 screws. |
| stop_guideL and stop_guideR | 1 each | Handed covers for the recess at each end of the upper guide. Two M3 × 16 screws. |
| stop_centre | 1 | Lower centre ring, 1.8 long |
| stop_inR | 2 | Lower wheel inner spacers, 3.4 each |
| stop_outR | 2 | Lower outer spacers, 15.4 each |
| stop_bridge0 | 5 | Upper guide central spacers, 53.9 each |
| stop_guide_outR | 2 | Upper guide outer spacers, 15.9 each |

Use socket heads up to Ø5.5 × 3. Confirm thread depth and pull-out in scrap printed the same way. All rings and spacers are Ø6.3 with a Ø4.3 bore. Print on end with concentric walls and a brim for the tall pieces, or cut polished rigid tubing to fit. Check actual bore, square ends, remove elephant foot and flatten the thrust faces. A tube that contacts a wheel seal, binds on a shaft, has exposed abrasive fibres or sheds swarf fails inspection. On ball-bearing rollers, check the thrust faces reach only the inner race. Adapt the OD to the purchased part.

## Fit at the bench

1. Clamp the receiver and support the fabric separately. Measure the clear distance between the link faces at both stations. Check parallelism and confirm the bare rods slide through. The nominal opening is 322 mm. Fit one cap per rod, then feed rods from the other side. Keep power off and the lift pinned up.
2. On the **lower rod** at Y −61, thread on 15.4 spacer, 11 wide idler, 3.4 spacer, 130 sleeve, 1.8 ring, 130 sleeve, 3.4 spacer, 11 wide idler and 15.4 spacer. The nominal total is 321.4. Check free rotation of all four rollers while alternately pushing the stack to each end.
3. On the **upper rod** at Y −46, thread on 15.9 spacer, 10 wide wheel, five 53.9 tubes, 10 wide wheel and 15.9 spacer. The total is 321.3. Check that guide wheels rotate with finger pressure and that a curled leading edge clears the centre tubes.
4. Adjust the actual stack to give 0.4–0.8 mm total endplay. Measure the assembled pieces on the shaft. Subtract that sum from the measured opening. Correct equal outer spacers in pairs. For fine changes trim the central ring or one central tube, or reprint to length. A systematic +0.1 mm on each of five tubes already consumes 0.5 mm. Reject any binding when warm.
5. Face the open ends of the round caps towards the rod ends. Their screws sit 12 mm from the rods, downwards on the lower roller, upwards along the arms on the suspension bars. Fit the handed guide covers with the little pin in the Ø4.25 recess and the foot seated against the link. The tips of all eight stops are at X ±174.5, giving 1 mm total rod float. Measure this separately. Both supports must remain fully engaged. Confirm no screw bottoms, neither cover can swivel clear and each cap withstands an axial tug without movement. Mark screw heads and recheck after cycling.
6. The [300 mm fabric loops](fabric.md) and end panels up to |X| 160 remain inside the links. Caps sit outside |X| 169. Support the fabric before removing one front cap and sliding out the rod. Allow side access for the full 348 mm. Keep independent restraint on any suspended load until the fixture and fasteners have been tested.

## Checks and limits

The right roller's outermost centre is half the link opening less the outer spacer and half a roller width. Subtract the entire endplay for its innermost centre. The lower wheel therefore spans X 139.5–140.1 and the upper wheel 139.4–140.1, mirrored on the left. Check all the exit treads still bear on each actual idler across that range. The caps limit axial movement only. They do not guarantee roller concentricity, pressure or bearing drag.

A Ø4 steel guide with 330 mm span, 200 GPa modulus and the weight of the rod, two wheels and full-density spacers lumped at midspan gives 0.119 mm downward deflection. Allowing the spacer bore to settle by 0.15 still leaves 1.58 mm between the centre tubes and the nominal upper guide tangent. This static estimate omits bent stock, bearing tilt, page flutter and sidewall movement. Inspect for witness marks after slow full-stroke reversals. Measure centre sag and stop if a sleeve rubs. The [lower spindle calculation](pocket-lift.md) omits the new spacers' small added weight.

Run `.cad-env/bin/python cad/pocket_stops.py` with the CAD and simulation dependencies. It checks 413 installed solids at draw and eject, bounds the lift through 201 intervals, reads back the 84-solid receiver and checks each printable mesh. Use `pocket_stops.install(pocket_lift.install(integration.build()))` for the separate assisted assembly. The STEP shows screw cores without helical threads. Clearance calculations use nominal dimensions and cannot establish pull-out life or survival of a snag.
