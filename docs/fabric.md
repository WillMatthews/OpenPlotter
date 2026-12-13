# A sewn pocket for A4 drawings

[Cabinet print packs and illustrated bed maps](../cad/printset/)

![Shelf-mounted OpenPlotter with its blue-grey fabric pocket](fabric.png)

**Preferred receiver for the next bench trial.** Two slim rods support a lined pocket. A thin removable insert keeps the bottom open. The front face has no hardware, and there are no moving tray wings under the drawing. The shelf image is a Blender design study. The folds are illustrative. Measurements and tests below use the rod and stitch locations.

[Full-size pattern](fabric-pattern.pdf) · [Nine A4 tiles](fabric-a4.pdf) · [Suspension hardware](basket.md) · [Load and capture results](../cad/out/basket/fabric/load.json)

## Fabric and cost

[UK fabrics and cutting layout](textiles.md) · [Paper entry simulation](entry.md)

Start with a smooth, matte blue-grey polycotton outside and a light, slippery lining inside. The continuous inner panel wraps under each drawing so a falling corner meets no exposed seam across the floor. The rod sleeves are made from the thin lining to limit bulk. Keep all seam allowances between the two layers. Avoid fleece, coarse canvas, exposed hook-and-loop and internal labels. Test rubbing with an actual dry drawing before choosing fabric.

The trial budget is **£8 for materials** before thread and delivery with a metre each of 110 gsm outer fabric and 73 gsm lining, plus a thin polypropylene chopping mat. Cut one pocket first. Reserve the rest for trial seams and a replacement. A 310 × 23 strip from a 0.8–1 mm flexible PP sheet is enough for the floor. Smooth and round the corners. Keep it removable.

![Close-up showing topstitching, two suspended edges and the tapered end](fabric-detail.png)

## Before cutting

Allow 400 mm clear below the shelf top, 170 mm in front of the case for the receiver and extra front space for the travelling sheet, your hands and removal. The rods at Y −51 and −202 sit 151 apart at Z −102. Measure **between the rod centres**. The opening is 318 wide between stitch lines. A centred A4 page has 10.5 margin per side before seam bulk. Keep the effective width at least 313 throughout the drop. Make a paper mock-up on an independently restrained, low bench first. Do not suspend a prototype over the desk.

Print the master on a 560 × 710 mm sheet or use the A4 file at actual size, single-sided. Check each 100 mm bar. Start at A1 in the upper left and work across to A3, then B1–B3 and C1–C3. The coloured mini-grid locates the tile. Match the crosses. The printed overlap is 10 mm. Confirm the large 100 mm square in both directions after joining.

| Pattern piece | Cut | Detail |
|---|---|---|
| A • Body | 1 outer and 1 lining, each 338 × 635.5 | The short back wall is 284.7, the flat floor 29 and the longer front wall 301.8 along the stitch line. |
| B • Ends | 2 mirrored outer and 2 mirrored lining | Finished top 151, height 284, floor 29. Bottom inset 20 from back, 102 from front. Use the pattern for the angled allowances. |
| C • Rod sleeve | 2 lining, 310 × 36 | Turn 5 at each short end to finish at 300. The 18 folded width includes the 10 rim seam. |
| D • Floor sleeve | 1 lining, 336 × 76 | Finish at 316 × 28. The insert can come out from one end. |

## Sew and check

1. Test a short sample of C on a deburred Ø4 rod. Fold it lengthwise, wrong sides together, and stitch 10 from the paired raw edges. Confirm the rod slides and the seam settles about 4 below its centre. Measure the actual fabric before cutting both sleeves. Reject any buildup outside a 4 mm radius around the rod in the sheet path.
2. Mark front, back and floor folds on both A pieces. For D, turn the two short ends in by 10 and hem. Fold lengthwise right sides together, join the raw edges with a 10 seam and turn out. Centre the tube on the **outside** of the shell floor. Stitch down the long edges close to the folds, leaving at least 24 clear inside. Close one end and retain the insert with a removable hand tack at the other after final assembly.
3. Make the shell and lining separately. Match each B back to the shorter A wall, right sides together. Use 10 seams. Pivot exactly at the two floor corners. Clip only the allowance as needed to turn. Leave a 120 turning gap in one straight lining seam. Optionally catch a small folded orange tab in the shell side seam below the rim, facing out.
4. Hem the short ends of C. Fold as in the trial. Baste each sleeve between the marks at the top of A, raw edges flush and folds pointing down the outside of the shell. Put shell and lining right sides together with sleeves trapped between them. Sew around the mouth at 10. Turn through the gap, close it flush and tuck the lining inside. Topstitch below the rim without narrowing the rod passages. Check the lining cannot billow into a page.
5. Insert the floor strip. Slide the bars through both sleeves, centre the fabric and retain both ends of each bar. Verify all fastenings independently of the fabric. Empty with the machine stopped and the pocket supported. Lift pages through the mouth. For removal, support the pocket and withdraw the front rod before the rear. Allow side access for 348 mm rods or remove the receiver from the bench first.

## Acceptance checks

Hang ten dry 80 gsm sheets for an hour. Measure from rod centres down to the **inside** floor at both ends and in the centre. Target **288 ± 4 mm**. Correct the stitching if a raised end steals stack space. Measure again empty and after repeated use. Reject bunching, pockets that twist closed, dye transfer, static cling, retained corners and any shift of the supports. A tipped page can block the next one even if a beam is clear.

The [model](../cad/fabric.py) uses 57.7 g for the sewn parts including trim allowance, 6.4 g for a 1 mm insert and 49.9 g for ten pages. For two simply supported steel rods spanning 330, predicted centre drop is about 0.16 mm with distributed equal loading and **0.34 mm** if 85% of the pocket load acts at the centre of one rod. The heavier 220 + 90 gsm sensitivity case gives 0.44 mm. This excludes bracket, shelf and fabric deformation. The narrow floor strip calculation assumes both long sides are continuously supported.

The side pieces matter. The model treats the bottom as a hinged link between two inextensible fabric walls and limits shear by the diagonals of the end panels. A 1 mm increase in allowed diagonal length can let the floor tilt 1.6°. Without useful end restraint the predicted angle is about 28°. This is a geometric sensitivity calculation. Real folds, bias stretch, stitches and friction can change it.

| A4 at powered release | Captured in simulation | Least tip reach below seam |
|---|---:|---:|
| 0.090 mm, flexible direction | 9 / 9 | 29.8 mm |
| 0.103 mm, long grain | 9 / 9 | 24.3 mm |
| 0.103 mm, short grain | 8 / 9 | −3.2 mm |

Each set combines three curl values and three release angles, using the [sheet bending model](basket.md), heavy rod case, 4 mm rim allowance and 3 mm additional inward intrusion. A pass means the calculated tip is inside the mouth at release. It says nothing about impact, stack order, wet ink or reliable settling. Start with long-grain stock. Keep powered ejection, both release confirmations and an independent check that the page has seated before loading another. No automatic operation is approved by this study.

Regenerate using the combined simulation and drawing environment from the repository root.

```sh
python cad/fabric.py
python cad/pattern.py
python cad/pocket_scene.py
blender -b --python-exit-code 1 -P cad/studio.py -- fabric
```
