# Load A4 with the window in place

[Get the complete Rail 350 kit with lever and screen](../fitted/) · Includes the matching assembly guide, print beds and cost sheets for either cabinet.

![Left lever travel and sheet loading from above](loading.svg)

The [350 mm hand-fed cabinet](../hand/) can use one short lever on the left to release both grit wheels. Two keyed cams turn together under the deck. Past their peak, the springs tend to hold the lever at its upper stop, leaving both hands available to guide a sheet. A separate printed pusher reaches the last **28 mm** under the fascia. The FS90 still requires the open mast slot. The window and front can stay fitted throughout loading.

[Complete loading STEP in ZIP](loading.zip) · [Pusher STL](pusher.stl) · [Handle print pack](../printset/handle.zip) · [M6 hardware and assembly](../../docs/release.md) · [Registration keys](../square/)

This is a manual prototype checked in CAD. The lever has no sensor, positive latch or motor interlock. Verify both sides on the bench before relying on the open position.

## One sheet at a time

1. Park centrally with the pen up, stop motion and isolate power. For initial trials leave the pen out. Drop **both** rear keys into their roof slots. Leave at least 211.5 mm above the shelf plus hand clearance for their removal and check the actual pen height.
2. From the front, lift the rounded end of the left lever until it meets its stop. The handle moves from 24° below horizontal to 6° above. Check that both cams have gone over centre, both wheels have lifted and the lever stays there when released. Keep fingers outside the slot and clear of the wall gap.
3. Feed one flat, centred landscape sheet through the front slot. Support it until the trailing edge reaches the face. Put the two flat tool tips against that edge with the ribs **up**. Align the centre notch with the fascia seam or mark the midpoint of the single-piece front before assembly. Slide horizontally until the rear corners just meet both keys. The transverse grooves should be near the face. Stop at the first resistance. If the paper bows, rides under a finger or catches a grit wheel, withdraw it and check flatness, burrs and lift.
4. Ease off any forward pressure. Lower the lever fully while keeping the tool still. Pull the tool straight out, lift both keys clear, then check the sheet still touches both wheels and is square. [Measure the two rear positions](../square/#check-both-edges) to qualify the setup. **Count one pusher and two keys on the bench before moving any axis.** Restore the machine reference as required by the [commissioning procedure](../../firmware/).
5. To unload, first present enough dry paper out front to hold, using normal commissioned paper travel with the wheels down and pen raised. Stop centrally and isolate power before lifting the lever. Support the sheet as it comes out. If one side stays gripped, take the machine to the bench and relieve the spring load before clearing it.

### Why the grooves are short of the stops

With the rear at Y198, a 210 mm page ends at Y−12. The face is at Y−40. Each 20 mm wide finger at X ±105 reaches 28 mm beyond its groove. The ribs meet the face only at 32 mm insertion, limiting travel on an empty deck. **Never press to the ribs to register a sheet.** A longer sheet will seat earlier. If the ribs reach the face first, check page length, tip wear and key positions. The pusher controls depth by feel. Side centring still depends on the operator.

## Fit the option

- Reserve **70 mm clear beside the left wall** for hand and tool access. The stud projects 20 mm beyond the wall to X−229. The lever projects up to 37.5 mm ahead of the face. Leave the whole paper path clear at the front. Avoid placing a shelf rail next to the lever.
- Replace only `sideL`, `left_cheek` and `right_cheek` with the [release prints](../out/release/). Keep the hand kit base, slotted roof, right panel, regulator bracket, both original clevises, the front and the 350 mm beam. The base already has the spring anchors. Add both cams, both journals, lever and stop sleeve. Print the hex coupon first. All ten existing meshes match the integrated geometry.
- Budget about £6–10 before postage and filament for the [additional hardware and fits](../../docs/release.md#what-to-build). Use 410 mm of straight M6 steel studding, six matching 10 AF × 5 nuts, two Ø12 and one Ø14 washers (1 thick, 6.4 bore). The M4 × 25 stop takes two Ø12 × 1 washers, Ø6 × 9 sleeve with 4.25 bore and 5 high locking nut. The two Ø8 × 10 journals have 6.3 bores. Check fit on the actual thread.
- Print [the pusher](pusher.stl) flat as supplied, 230 × 54 × 11 mm, 24.14 cm³ solid volume. Reject any curling or flash at the two 1.6 mm blades. On a flat surface check both tips touch the same straightedge together. Colour the depth grooves and notch to aid alignment.
- Follow [assembly from the left](../../docs/release.md#assemble-from-the-left) with this indexing clarification for the bent handle. Set all three keyed nuts parallel with a flat horizontal **at the lower stop**, when the grip points down 24°. The cam toes point up and forward. Leave the cylindrical M3 screw heads facing outwards with at least 2 mm overlap under each toe. Start at 4 mm clevis gap, adjust unloaded within 0–4.5 mm. Mark each keyed joint across the rod, nut and print. Verify the slot runs freely against its sleeve through 30°. A missing or loose stop is a failed assembly.
- For controller service, remove the pusher, keys and sheet. Follow the hand kit disconnection sequence. Pull the face and riser forward 40 mm, secure loose leads clear of the stud and withdraw the sled 160 mm. Keep the rod and handle fitted.

## Bench acceptance

With covers off and no drive power, watch **each** wheel rise to its peak then settle slightly before the upper stop. Recheck witness marks. Test with two separate long, smooth 1.5 mm gauges at the wheels. Both should clear freely with hands off the handle. Remove them before closing. Repeat with scrap stock, check both sides grip on return and inspect registration after tool removal. Reject any side that drifts, binds, slips or fails to pass its peak, even if the gauge fits. Recheck after bedding in. A spring or nut fault can close a wheel unexpectedly.

The [force calculation](../out/release/screen.json) predicts 2.31 mm rise at 24.55°, then 2.04 mm at 30°. The 5.45° over-centre margin falls to about 2.09° nominal or 1.08° with high preload and friction after allowing for two hex fits, slot clearance and stud twist. Peak hand force estimates are 6.37 and 12.07 N respectively. In the high-drag case final opening torque is still positive, so gently guide it right to the stop. A cam lagging 6° lifts the wheel over 2 mm while still on the wrong side of the peak. A lost stop allowing 35° can leave only 0.94 mm lift.

## Reproduce the fit checks

From the repo root with the CAD environment active, run

```sh
PYTHONPATH=cad:. python -m unittest hand_lever.test_lever
PYTHONPATH=cad:. python -m hand_lever.audit
PYTHONPATH=cad:. python -m hand_lever.export
```

The [audit](audit.py) checks closed, peak and open poses with the centred FS90, keys and pusher, then bounds rotations against stationary parts and tests closed-arm carriage travel. It checks the sleeve in its slot, including attempted overtravel by 0.35° each way, and the hand assembly's key and controller extraction volumes. The [export](export.py) reads back 213 STEP solids. The rod clears the riser by 4.5 mm, right wall by 5 mm, insulator by 7.62 mm and regulator by 9.49 mm. The sled has 3.9 mm headroom before stud deflection. The grip clears a flat shelf at Z−17 by at least 27.54 mm in its nominal sweep.

These are rigid fit checks. Mating faces, spring hooks and moving contacts depend on the linkage model and sampled poses. Paper passage assumes a flat 0.10 mm sheet at Z54.3, already above the 54.1 deck. Test the 0.20 mm climb onto the grit, static, curl, sheet skew and pusher friction with actual paper. The audit cannot establish repeatability, wire routing, printed tolerances, wear or retention under shock.
