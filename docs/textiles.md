# Fabric for the hanging A4 receiver

![Detail of the fabric pocket, stitch lines and rod sleeves](fabric-detail.png)

[Pattern and assembly](fabric.md)

**Try a muted blue outer, pale silver lining and a removable polypropylene strip under the floor.** Keep the visible face matte and the inside smooth enough for a paper corner to slide past. A matching grey stitch and a small contrast tab on the outside are enough detail. Check the swatches against the case in daylight before cutting. The exact shade and weave have yet to be seen in person.

## UK shopping list

| Part | Choose | Quantity to budget | Price |
|---|---|---:|---:|
| Outer | Empress Mills [Classic Polycotton Denim E100638-19](https://www.empressmills.co.uk/classic-polycotton-fabric-denim-e100638-19) or [Light Grey E100638-32](https://www.empressmills.co.uk/classic-polycotton-fabric-light-grey-e100638-32), 65% polyester and 35% cotton, 110 g/m², 112 cm wide | 1 m of one colour | £3.70 |
| Lining, rod loops and floor sleeve | [Anti Static Silver E100507-31](https://www.empressmills.co.uk/fabrics/dressmaking-tailoring-fabrics/a-z-dress-tailoring/anti-static-lining-fabric-silver), 100% polyester, 73 g/m², 144 cm wide | 1 m | £3.30 |
| Floor | [IKEA FINFÖRDELA 506.130.16](https://www.ikea.com/gb/en/p/finfoerdela-bendable-chopping-board-dark-green-grey-turquoise-50613016/), flexible polypropylene, 360 × 280 × 1 mm | 1 two-pack | £1.00 |

**£8 for materials, enough for two pockets.** The Empress Mills length selectors show a 1 m minimum and 0.5 m increments. If a shop cuts half a metre across the full roll, that suffices for one. Two loose fat quarters will leave a joint in the main panel. For a first order, allow £2.50 for the outer fabric's matching thread option and [£3.45 UK postage](https://www.empressmills.co.uk/shipping-and-returns), totalling **£13.95** with the mats picked up in store. Reuse fine polyester thread and a clean, flat offcut to trim costs. Prices checked 13 December 2026, excluding travel, IKEA delivery, sewing tools, any fittings and the [receiver hardware](basket.md).

“Denim” identifies the colour of this light cloth. Avoid heavy jeans fabric, canvas, brushed finishes, loose open weaves and stretch knits. Hold the cloth to a window, then rub it with white paper. Reject visible gaps, lint or dye transfer. Try both lining faces and keep the smoother one towards the paper. A garment anti-static finish still needs a paper test in dry air.

- **Economy trial.** Oh Sew Crafty's [110 g/m² polycotton](https://ohsewcrafty.co.uk/plain-polycotton/665-1758-plain-polycotton-fabric-112cm-wide-durable-65-polyester-35-cotton-great-quality-.html) and [54 g/m² anti-static lining](https://ohsewcrafty.co.uk/dress-fabrics/13649-199945-anti-static-dress-lining-fabric-premium-quality-150cm-wide.html) start at £1.25 each, plus [£3.95 postage](https://ohsewcrafty.co.uk/content/1-postage-costs). Confirm shade, length and price in the selector. The lighter lining saves about 6 g but may pucker or slip at the loop seam.
- **Crisper shell.** [Dalston Mill light grey poplin](https://www.dalstonmillfabrics.co.uk/grouped/premium-cooton-poplin-light-grey.html), 120 g/m² cotton, £6.25/m, adds about 3 g. Check shrinkage before matching the lining. A [£1.99/m silver polyester lining](https://www.dalstonmillfabrics.co.uk/plain-polyester-lining-silver-grey.html) is available there too, with no anti-static claim on the listing.
- **Floor stock.** A flat 0.8 mm polypropylene folder offcut works as a trial. [Kitronik 0.8 mm sheet](https://kitronik.co.uk/products/polypropylene-sheet-0-8mm-x-1050mm-x-750mm) costs £4.80 incl. VAT plus large-sheet delivery. A single strip uses less than 1% of that sheet. Choose stock without ridges, creases or residual curl. Check that its colour stays hidden through the lining.

## Cut one set

All dimensions are mm. Allow the fabrics to relax flat. If washing is planned, test and prewash each according to its own care instructions, dry and square up before measuring. These cuts include the 10 mm seam allowances. Use the sewn dimensions below in place of the original card folds.

| Cut | Outer | Lining | Size |
|---|---:|---:|---|
| Continuous back, floor and front | 1 | 1 | 338 × 636 blank, trim long dimension to 635.5 |
| Mirrored end gussets | 2 | 2 | Each fits a 180 × 304 blank. Stitch lines form a trapezoid 151 across the top, 29 below, 284 high, inset 20 at back and 102 at front. Offset each edge 10 perpendicular to the stitch line. |
| Suspension tapes | — | 2 | 310 × 36 |
| Removable insert sleeve | — | 1 | 336 × 76 |

Mark a **1,020 × 440 usable rectangle** on each cloth, excluding the selvedges. Lay the 636 dimension across the roll. To its right leave 8, place a 180-wide gusset blank, leave 8 and place the mirrored blank. The row takes 1,012 × 338. On the lining, leave 8 below this row and put the two tapes side by side with the sleeve in a second row. With 8 gaps this takes 972 × 76. Keep the shell and liner grain directions matched. Save the remainder for seam trials and a replacement liner.

The cuts consume approximately 0.282 m² outer and 0.330 m² lining including allowances, about 50% and 46% of the respective half-metre cuts. Cut the **310 × 23** insert along the long direction of a mat. Round the corners about R3, smooth every edge and slide it fully inside the sleeve. This leaves 4 per end and 3 per side within the nominal 318 × 29 floor. Check the sleeve closes without bowing. Remove the insert for washing.

The [load model](../cad/fabric.py) with `structure(10, 110, 73, 1)` estimates 57.7 g of cloth with seam allowance, 6.4 g of insert and 49.9 g of 80 g/m² A4. That gives about 1.12 N before rods and additional hardware. The strip spreads the page edge load across the narrow floor. The gussets control its angle. Check the actual floor under load, since a stiffer strip cannot correct slack sides.

## Bench checks before shelf use

1. **Sew a trial loop.** Use a spare strip and the actual Ø4 rod. Check the folded stack against the model's 0.30 mm tape assumption. Verify a smooth slip fit, the body seam about 4 below the rod centre and no fabric extending beyond the modelled 4 mm radius around the bar in the entry path. Reject fraying or stitch pull-through. Bury thread tails and keep all exposed seam ridges outside.
2. **Test both faces.** Hold a lining swatch at the front wall slope, about 70° above horizontal. Release a dry paper corner ten times, then try the other face. Repeat after rubbing with paper and in the driest expected room. Reject cling or catches. Check for dye and ink transfer with a sacrificial drawing after the intended drying interval.
3. **Hang low on independent supports.** Check the mouth, floor and free edges empty, with one sheet and with ten, then after an overnight loaded hang. Record floor height at both ends and centre, stack tilt, seam movement and inward bow. Keep the floor near Z −390 and the combined upward error including the stack within 8 mm. Repeat after emptying. Reject a projecting fold, migrating insert or persistent twist.
4. **Use the [receiver trial](basket.md#grip-reversal-and-release).** Start with flat long-grain A4. Require at least 10 mm of engagement below the sewn mouth before release. Check 20 reversals above a full stack, then ten supervised ten-page sets. Inspect seating, corner damage and smearing after each drop. Stop on any hang, missed capture, contact during plotting or failed drop indication. A clear beam alone cannot confirm both corners have settled.
