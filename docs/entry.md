# Getting curled paper into the hanging pocket

**Try a deck that projects 15 mm farther forward.** Keep its top level and cut it in one piece from the same 2 mm sheet. At the right-hand idler this roughly halves the first contact angle for a downward curl of 250 mm radius. The extra support ends before the exit roller, leaving the [pocket](basket.md) free to hang. This is a test option. The production drawings and exported solids retain the short deck.

![Two sections at X 140 show the tip striking the idler at 32.3 degrees with the original deck and 15.5 degrees with a 15 mm extension](entry.svg)

## Where the sheet can snag

The [cabinet deck](../cad/case.py) ends at Y −39, Z 54.1. The [pocket rollers](../cad/basket.py) are at Y −61. While plotting, the drive tyres stay lifted. A narrow free guide above the unprinted margin sits at Y −46. The guide wheel underside is Z 54.9. The sheet can pass **under** this wheel and must climb **over** the lower idler. The outer corners have no lower roller directly beneath them.

The table tests the forward edge with the same 80 g/m² long-grain A4 in each lane. Angles are measured against the local roller tangent at first touch. The curled case assumes a horizontal launch and downward curvature 0.004/mm, equivalent to about 1 mm drop over a 22 mm span before gravity. Both sides are symmetric.

| Receiver and absolute X | Lower surface | Flat sheet | Downward curl | Loose return margin with curl |
|---|---|---:|---:|---:|
| Pocket, 100 mm | Sleeve Z 54.2 | 13.2° | 31.2° | −1.008 mm |
| Pocket, 140 mm | Idler Z 54.3 | 15.8° | 32.3° | −0.908 mm |
| Pocket, 148.5 mm | Bare rod Z 48.3 | Unsupported | Tip Z 52.99 | No launch support |
| Longer deck, 100 mm | Sleeve Z 54.2 | 9.1° | 12.7° | +0.001 mm |
| Longer deck, 140 mm | Idler Z 54.3 | 12.8° | 15.5° | +0.101 mm |
| Longer deck, 148.5 mm | Bare rod Z 48.3 | Unsupported | Tip Z 54.00 | No launch support |
| Folding tray, 100 and 148.5 mm | Wing Z 53.9 | Clears by 0.177 mm | **Strikes by 0.215 mm** | −0.615 mm |
| Folding tray, 140 mm | Idler Z 54.3 | 15.8° | 32.3° | −0.908 mm |

- **Downward curl.** Treat 30° as a provisional inspection trigger. No jam probability is known. At X 140 the short deck reaches this angle at roughly 0.0033/mm curl, or 303 mm radius. The X 100 sleeve reaches it around 0.00365/mm. With the extension both remain below 30° through the 0.020/mm sweep. The assumed soft and short-grain stocks in the [sag study](sag.md) give 31.6–32.8° on the original idler and about 15.5° with the extension at 0.004/mm.
- **Upturned corner.** A curl of 0.004/mm upwards and an initial upward slope of about 0.082, or 4.7°, consume the guide clearance at X 140. At slope 0.20 the unrestrained tip path overlaps the guide by 0.90 mm. The longer deck cannot hold this edge down. Reject creased corners and inspect for marks and skew at both guides.
- **Outer edges.** Each unsupported outer strip is 3 mm wide. Gaps also occur at the centre and between sleeves and idlers. In the curled case the isolated outer tip passes about 4.69 mm above the bare rod with the original deck. Cross-sheet stiffness usually couples it to the nearby idler. This model cannot establish capture of a folded edge.
- **Folding tray comparison.** At X 100 and 148.5 the square [wing lip](../cad/tray.py) is at Y −53, a 14 mm flight. A downward curl of just 0.00181/mm, around 554 mm radius, uses up the step clearance. The high-risk feature here is a blunt ledge. The 15 mm extension would overlap the wings. Keep it exclusive to the pocket.

## What happens on the return stroke

In ordinary plotting the sheet still spans the deck and the lower roller until the front edge retraces the gap. The rear edge remains at Y +3 or farther back. The reverse-moving sheet therefore has **no loose tip aimed into the front face of the deck**. A simply supported strip at X 140 with the same downward natural curl predicts 0.44 mm clearance under the guide and a 2.9° tangent at the lip. The longer deck gives 0.70 mm and 2.4° if the sheet lies flat on it. Gravity alone sags the pinned span 0.015 mm and 0.00015 mm respectively. The hanging load can lift the sheet into the guide. See the [coupled drape model](basket.md) for that separate case.

The last table column deliberately tests a different event, a **loose tail pushed back from the receiver** after lost grip. Negative margin predicts a strike on the deck. Even flat paper leaving the 54.2 mm sleeve horizontally misses the short deck by 0.040 mm under gravity. The extended sleeve lane's 0.001 mm positive result is effectively zero. Lift and reload a loose page from the normal input instead of reversing into the lip.

## Low-cost trial

1. Mock up a 300 mm wide level board ending at Y −54. For a cabinet build keep the rear edge at +205, for 259 mm finished depth. Retain the original nip openings and sensor cutout at their machine coordinates. The extra material is 300 × 15 mm. Avoid tape seams or a raised joint. Deburr both faces, leave the top flat and ease the exposed edge without shortening it appreciably.
2. Check the deck underside at Z 52.1. The apron stays in place, with just 0.10 mm to the top of the throat. Ensure the throat does not raise or bow the deck. The closest nominal diagonal clearance from the lower front corner to the idler is 1.09 mm. Turn every roller by hand and verify clearance through a full rotation and lift. Check the field of view of any future exit detector at Y −55, only 1 mm beyond this edge.
3. With power disconnected and tyres raised, compare both deck lengths at identical wheel positions. Mark the edge lanes on sacrificial sheets. Check both grain orientations and both faces. Photograph the free tip and any contact from the side against a millimetre scale. Record paper, humidity, deck and wheel heights, runout, curl direction, corner condition and the location of any strike.
4. Hand-shuttle ten flat sheets through twenty reversals each with the grit grip maintained. Repeat with the most curled undamaged stock intended for use. Reject any underside capture, hesitation, skew, crease, rub mark or lift at the pen line. Repeat the pocket drop and tracking tests before adopting the change. The extension changes support during draping and final release. This study does not requalify those motions.

## Reproduce and inspect

With the [simulation requirements](../sim/requirements.txt) installed, run from the repository root. The final command additionally needs the CAD environment and includes the powered lift. Use `--cad` alone for the basic pocket and folding leaf.

```sh
python -m sim.entry --svg docs/entry.svg > /tmp/entry.json
python -m unittest sim.test_entry
PYTHONPATH=cad .cad-env/bin/python -m sim.entry --powered > /tmp/entry-fit.json
```

The [model](../sim/entry.py) checks plate and roller coordinates against CAD on request. It tests the extra deck volume against the cabinet, basic pocket extremes, and optionally the manual shell and powered lift at 0, 2.5 and 5 mm. These are static poses. It samples the folding leaf near its upper surface to distinguish the roller notch from the two flat lanes.

For each independent strip the advancing tip drops by `mL + κL²/2 + qL⁴/(8B)`. The tangent slope is `m + κL + qL³/(6B)`. Here m is launch slope, κ is natural curvature positive down, q is weight per length and B is bending stiffness. Use the [existing stock assumptions](sag.md) for bending and 0.10 mm for CAD contact thickness. The advancing tip locus differs from a single deformed sheet. The model samples this locus at intervals up to 0.005 mm, using roller radii enlarged by half the sheet thickness against its midline. Upturned sheets can leave the extended surface at the original lip. The return span assumes simple supports with free end rotations and no axial force. [Tests](../sim/test_entry.py) check analytic limits, the earlier pocket result, tenfold refinement, mirror symmetry and the generated illustration. Friction, speed, end moments, wet ink, twisting and folded corners require physical trials.
