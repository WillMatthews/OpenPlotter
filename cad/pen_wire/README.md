# FS90 travelling lead kit

[Print beds and replacement list](../printset/#optional-hand-feed-changes) · [Bed map](../printset/wire.pdf)

![Front elevation of the moving plug cradle and plan showing the return underneath the deck](route.svg)

[Colour STEP](wire.step) · [FS90 seat and setup](../../docs/pen-drive.md) · [Lift-off glazing](../glazing/) · [Motion J8](../../electronics/motion/) · [Fascia lead](../../electronics/fascia/)

**Dry-fit trial for the custom Motion board.** Leave the storage strip out whenever the carriage is installed. This replaces the original mast and right-hand cable guide. The pen, FS90 seat, free bend length, left guide and X stroke stay unchanged. All moving hardware is shown at carriage X zero. Add carriage X to moving dimensions only. Coordinates are in mm.

The [FS90](https://www.pololu.com/product/2818) has a 200 mm lead with a JR-style plug. The free bend alone takes 233.69 mm. Keep the factory lead intact, lace its mated connector to the carriage and run one continuous extension through the bend and back to J8. This puts both crimps outside the working flex. The long return under the paper needs **lower resistance than the original 26 AWG trial** under the same assumed transient load.

## Check before printing

* Compare your servo to the [FEETECH drawing](https://www.pololu.com/file/0J1435/FS90-specs.pdf#page=2). The lead exit is not dimensioned. The trial assumes it leaves leftwards at local (10.25, 19.5, 87.8) and can gather into Ø4.4. Check at the body with the ear screws fitted. Reject a route that pulls on the moulding or touches the belt link.
* Trial a [JR plug and crimp set](https://www.flyingtech.co.uk/product/servo-plug-male-female-connector-set/). Verify that the supplied contacts fit your wire and insulation, with a sample pull test. Leave room for a **9.5 × 5.6 × 27** mated pair at the carriage. J8 needs three receptacle contacts on 2.54 centres in an unkeyed housing. CAD allows 8.2 × 3.3 × 14.1 and rectangular pin openings. Measure seating depth and clearance to the header shoulder. The model leaves only 0.065 there. Connector shells, wire exits, tapers and cable diameters are fitting envelopes, not vendor CAD.
* Trial one metre each of red and black [Logic RC 24 AWG, 40 strands, nominal Ø1.6](https://wheelspinmodels.co.uk/i/silicone-wire-24awg-1m-black1m-red-40-strands-279132/) and a contrasting pulse wire of the same size or one strand of the [26 AWG ribbon](https://thepihut.com/products/silicone-cover-stranded-core-ribbon-cable-4-wires-1-meter-long-1). Check the conductor resistance, jacket, crimp limits and flexibility. No flex-life rating is assumed. Three Ø1.6 wires side by side on 5 × 0.40 PET fill the entire 2 mm thickness budget. Make a cap coupon first. If thicker, rework the channel and repeat the clearance test before assembly.
* Also allow four M2 × 8 screws with heads ≤ Ø3.8 × 1.6, soft flat lacing, a protective sleeve, thin removable tape, adhesive compatible with your materials and scraps of film for fitting. The trial requires tapping M2. The left lip file includes the Ø8 bore. The 1 m wire length gives only about 60 mm beyond the geometric path, shared between terminals, dressing, strand separation and service allowance. Fit a string first. Buy longer continuous wire if needed and recalculate resistance.

## Print and assemble

Use the STEP for orientation. The meshes are laid on the print bed. Use supports beneath the travelling clamp if needed. Deburr contact faces and round the exit edges lightly without moving the two tangent marks. Dry-assemble with removable tape, establish cable length, then validate each bond on a coupon before permanent assembly.

| Print | Count | Placement |
|---|---:|---|
| [Bored left lip](lipL_bored.stl) | 1 | Replaces the plain left lip from [glazing](../glazing/). Print with existing 7° ledge geometry. Keep original right lip |
| [Mast](mast.stl) | 1 | Foot on seat at Z79.5, upright centred X40.5 Y2, gusset pointing rearwards |
| [Rack](rack.stl) | 1 | Bond front face to rear of upright at Y5, Z104–146, right edges flush, wider post on plug side |
| [Tab](tab.stl) | 1 | Bond short end against upright at Y−1, Z104–109.1, right edges flush, slot opens forward |
| [Cap](cap.stl) | 2 | Same part flipped over for the fixed clamp |
| [Plinth](plinth.stl) | 1 | Bond to inclined sill at X20–31, centred on Y−29, 0.15 bond line |
| [Short guide](short.stl) | 1 | X−1.9 to +20 on same sill, level with the [original left guide](../out/pen_drive/) |
| [Holder](holder.stl) | 3 | Bond to exit covers, centred X−163, −81 and +14, Y−46. Leave 0.2 for adhesive |
| [Pad](pad.stl) | 1 | Bond inside apron at X−171 to −150, Y−35.8, Z12–22 |
| [Bridge](bridge.stl) | 1 | Bond under deck at (−80.73, 13), top Z51.9, channel down, cable runs 27.77° from +X towards +Y |

1. **Isolate power.** Remove the glazing and covers. Fit the bored lip or drill a plain left lip at X−193 Y−28, Ø8 **parallel to machine Z** with the lip at its installed 7° inclination. Deburr both sides. Fit a soft sleeve through Z90–95.9, ≤ Ø6.8 outside and ≥ Ø4.2 inside. Retain it and check both edges. Feed the extension through before fitting the controller housing.
2. **Stow the stock lead.** Route left along Y19.5, turn forward at X−25 and rise at Y2. Lace it to the rack at Z107 and 142. Make the crown at Z165.5, return down at X23 and place the plug at Z120–147. The path to its top uses about 185 mm. If 200 mm of wire is available before the plug, raise the crown to Z173. Keep the loop behind the pen. Lace one half of the connector at Z126 and the other at Z141 through the paired slots. Shim behind if needed. Keep knots in front and the rear of all ties at or below Y8.1. Use thin flat cord, avoiding hard tie heads by the glazing.
3. **Form the travelling tail.** From the bottom of the plug turn forward and then right to X53 via Y−14, Z111. Feed a soft lace from the tab front and out through its top opening behind the horizontal run. Tie over the cable. Rise at Y−29 and turn left into the upper clamp. Try R7 turns and a loosely gathered Ø3.8 bundle. Hold this Z111 datum. An earlier turn at Z104 hits the lower clamp during the stroke despite clearing at centre.
4. **Clamp the strip.** Mark a free 233.69 between lower X20 Z102 and moving local X27 Z140, both Y−29. Add 11 each end for the lands, about 255.7 total PET. Both legs leave to the left. Keep the backing on one continuous outer face of the U. Separate the conductors along the flex, letting them slide relative to the strip. Use light adjustable retention outside the rolling length. Tap the Ø1.65 pilots. The caps seat over a 5.6 × 2 recess with no built-in squeeze. Start with the bare stack, then shim under the lands only until a gentle pull leaves witness marks stationary. Tighten evenly from above the lower cap and below the upper one. Reject pinched insulation or any need to force the screws.
5. **Dress the return.** Leave the plinth towards +X, gather by X38 and turn at X45 towards Y−46. Lace across the three cover holders. Turn rearwards at X−193, then down through the lip. Keep it against the prescribed route by the encoder cable. By Z38 aim for Y−33.05. At Z17 run right, flattening onto the apron pad to a single layer 1.8 deep × 5.2 high at Y−33.75. Tape it in place, keeping clear of the clevis. Regather to Ø3.8 by X−140. Rise at X−132 to Z32.5, turn rearwards through the riser notch and run diagonally via the bridge to J8. Follow [the centreline vertices](wire.py) with R6 turns. Tie through the bridge slot before installing the deck. Spread onto 2.54 pitch before the final downward bend. Leave enough play to unplug J8 with the deck off. Undo the cover laces before lifting a cover. Unplug before sliding out the controller.
6. **Check polarity and motion.** J8 pin 1 is ground, 2 is +5.1 V and 3 is pulse. Confirm continuity end to end against the board and servo markings before power. Check isolation between all three conductors with the extension disconnected. Move the carriage slowly by hand from −132 to +130 with both pen heights. Try every grit-release setting and check that no conductor touches the sheet, belt, horn, window, clevis or another lead. Watch the left lip and both clamps through reversal. Follow the [unloaded pen procedure](../../docs/pen-drive.md) before adding pen load.

## Electrical and mechanical limits

| Centreline section | Nominal mm |
|---|---:|
| Stock exit to top of mated pair | 184.93 |
| Moving plug to upper free tangent | 109.98 |
| Rolling span | 233.69 |
| Lower tangent to J8 housing | 596.25 |
| Extension subtotal | 939.92 |
| Geometric one-way total | 1,124.85 |

The geometry excludes contact internals. With the earlier [voltage model](../../sim/pen_lead.py), 0.15 Ω/m per conductor over the nominal total, 0.08 Ω loop contacts, 5.1 V and 0.8 A yield **4.766 V**, short of the 4.8 V target. A separate trial budget allows a full 0.20 m stock at 0.15 Ω/m and 1.00 m extension at 0.095 Ω/m per power conductor. At the same contact allowance that gives **4.836 V**. These are test inputs. The wire listing does not guarantee that resistance. A 5.0 V source gives 4.736 V and a 1 A transient from 5.1 V gives 4.770 V. Check voltage under load at the servo end with concurrent motion and reset. Stop if it sags, resets or chatters. Include any excess lead and adapter resistance. Do not raise the supply to compensate.

The larger wires can change bend shape and mass. The 27-position [elastic check](elastic.py) reuses the 0.40 PET, 10 g/m, 2 GPa planar sensitivity case. It screens projected hardware within 0.5 mm either side of the 5.2-wide path and keeps the guide contact and clamp faces intentional. The sampled minimum outside the clamp assemblies was 7 mm. The model excludes dynamic whip, twisting, tie knots, creep and actual conductor stiffness. Weigh the finished moving assembly, check X tuning, and observe repeated slow then normal reversals for whitening, creeping marks, hot contacts or intermittent power. No service life or unattended operation is established.

## Reproduce

Run from the repository root in the CAD and simulation environment with SciPy and Shapely. The installed check also needs the exported KiCad assemblies used by the [fascia study](../../electronics/fascia/).

```sh
python cad/pen_wire/wire.py
python cad/pen_wire/tests.py
OPENBLAS_NUM_THREADS=1 python cad/pen_wire/check.py
python cad/pen_wire/export.py
```

Five small tests include a lacing passage, an uncut lip, a lowered moving tail that snags only away from centre, length and supply cases and an impossible fillet. The full screen used 795 stationary entries from the draw pose, including the fascia harness at nominal bow, glazing without storage strip, left clevis envelope and bored lip. The J8 reserve is replaced by a mating envelope against the installed header. It compares 36 additions against their neighbours and 19 carriage references, including the pen and horn lift envelopes. Swept boxes in either frame bound relative X motion. The new fixed tail has only 0.895 mm nominal clearance to the exit encoder lead and 1.05 to the apron along the gathered portion. The flat face beside the clevis provides 1.35 before tape. No allowance is made for manufacturing error or wire sag into those gaps. Other actuators are in the draw pose. Verify routing through the actual release cycle.

Export reloads 41 STEP solids at X zero and checks ten STL files for paired edges and bed placement. The STEP contains the wire kit, FS90 and seat references. The cut lip, optional sleeve, surrounding machine and consumables are excluded. No existing machine CAD or controller settings are changed.

