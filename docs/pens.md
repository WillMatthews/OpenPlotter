# Which pens can I use?

![Three split pen collars and a pen seated on the forked height setter](hardware/pens.jpg)

**First trial: a rigid, round, fine pigment liner.** Start with a Sakura Pigma Micron or uni PIN you can measure locally. Buy a single pen. A measured fit, free gravity return and a clean test plot are three separate requirements. No branded pen has passed a physical OpenPlotter test yet.

[Setter and sample collars](../cad/out/pens/) · [Ø8, 10 and 12 collars](../cad/out/motion/) · [Pen trial generator](pen-trial.md) · [Plotter community observations](community.md)

## Shortlist

Dimensions in mm. A product's widest diameter may include a cap, clip or rubber grip. It seldom specifies the profile where the clamp actually sits. Check the exact model and tip size. All suggested speeds are initial experiments.

| Candidate | Evidence | Decision for this holder |
|---|---|---|
| Sakura Pigma Micron | [Independent measurements](https://unsharpen.com/pen/sakura-pigma-micron/) give an 8.3 grip, 10 body and 129 uncapped. [Sakura's guidance](https://www.craypas.co.jp/products/pickup-pigma/) warns against leaving the tip exposed. | Measure the grip transition. Try a stepped collar if the grip widens in the band. Start at 10 and 20 mm/s. Cap between jobs. |
| uni PIN Fine Line | The [0.03 supplier sheet](https://www.initpc.it/wp-content/uploads/pdfFile/156418_1_DocumentoFornitore.pdf) and [0.4 supplier sheet](https://www.initpc.it/wp-content/uploads/pdfFile/265757_1_DocumentoFornitore.pdf) list 10.5 maximum barrel diameter. | Try 0.4 first. A constant 10.5 all the way to the nose falls outside the conservative sweep. Check with calipers. |
| Staedtler pigment liner 308 | [Manufacturer](https://www.staedtler.com/intl/en/products/products-for-colouring/fineliners/pigment-liner-308-fineliner-m308/) lists multiple line widths. | Plausible fine-line alternative. Require full measurement before selecting a collar. |
| Pilot Hi-Tecpoint V5 Grip | [Independent measurements](https://unsharpen.com/pen/pilot-hi-tecpoint-v5-grip-rollerball/) list 9.6 grip, 12 body and 128 uncapped. | Check the soft grip for creep and the nose for interference. Try 10 mm/s with a dry witness sheet. |
| Sharpie Fine Point | [Secondary measurements](https://stationerytimes.com/guides/sharpie-fine-point/) report 10.6 grip and 13.1 maximum. | Hold until the uncapped part has been measured. Reject any section above the grip exceeding the swept diameter. Check bleed-through, tip wear and deck transfer. |
| Sakura Gelly Roll | [One measured version](https://unsharpen.com/pen/sakura-gelly-roll/) lists 8.7 grip, 13.4 body and 150 uncapped. | Outside the present swept length. Test a shorter gel only after it clears. Examine skips and crossing smears under magnification. |
| STABILO point 88 | The [promotional catalogue](https://www.misapromo.it/wp-content/uploads/2025/02/2025_STABILO-MISAPROMO.pdf#page=28) shows the hexagonal barrel. | Requires a matching hex bore and corner clearance. Keep off the round-collar list. |
| Fountain pen, brush or ballpoint | The [AxiDraw pen guide](https://wiki.evilmadscientist.com/Pens_for_AxiDraw) discusses weight, paper contact and pressure. | Individual trials only. A fixed vertical holder cannot set a fountain nib's writing angle. Traditional ballpoints may need more pressure. Brush tips need controlled compression. |

## Measure before printing

1. Remove the cap completely, extend the point if applicable and set any clip in its intended position. Use the writing contact as axial zero. Measure the outside envelope at several angles. A clip needs **twice** its furthest distance from the pen axis. Use the widest reading in each band.
2. Check the first 0.5 lies inside Ø1, then Ø8 through 16 above the point. At the left switch the distance to the nearest corner of the pinch footprint is √(5.5² + 1²) = 5.59. A straight Ø8 nose has 1.59 nominal clearance, Ø10.5 only 0.34 and Ø12 intersects. [Solid checks](../cad/test_pens.py) cover these cases. Real part tolerances and tip rocking consume this allowance.
3. The collar grips **16.6 to 41.6 above the point**. Use a 7 to 12 round, straight grip, or one increase in diameter at 18 to 35. Check the whole 16 to 16.6 transition too. Reject flares, tapers, soft sleeves or other steps unless separately modelled. The lower bore must pass over the nose during assembly. Above the collar use Ø12 maximum, up to 143.6 overall. Longer pens require a new check including the lid and shelf.
4. Print one grip coupon or collar. The nominal bore is measured diameter plus 0.25. Test fit, remove burrs and examine the split under a light. If the slit closes before the pen is secure, stop. Check barrel movement and crushing with the tie fitted.

The generated names refer to measured grip diameter, e.g. `grip_9_6.stl` takes a nominal 9.6 grip. For a measured step, copy [measured-example.json](../cad/out/pens/measured-example.json), replace every value and use a fresh output folder. The supplied file is a fictional test shape. For a constant grip, enter the same lower and upper diameters and leave the step at 27.

```sh
.cad-env/bin/python cad/pens.py
.cad-env/bin/python cad/pens.py --measurements my-pen.json --out plots/my-pen
PYTHONPATH=cad .cad-env/bin/python -m unittest cad.test_pens
```

## Set the height

Place the [setter](../cad/out/pens/setter.stl) upright on a sacrificial sheet on glass. The large flat printed back stands vertically. Slide the split sleeve between the forks. Seat the broad Ø19 shoulder on both top ledges. Lower the pen until it just touches the sheet. Fasten the neck while keeping the shoulder seated. Remove sideways, recheck the 32.6 shoulder height and mark a witness line on the barrel. Keep any tie head away from the servo, window and carriage. Check its sweep by hand, since it is absent from the CAD.

The [slide coupon](../cad/out/pens/slide_coupon.stl) reproduces the 8.5 guide length. From the notched end its bores are 14.1, 14.2, 14.3 and 14.5. Try the largest first. Use the same orientation and material as the carriage. A tighter test fit must still fall reliably under the actual pen weight. The cartridge must clear the paper by 4 when raised and settle without a shove.

**The sliding guide is an accuracy risk.** A Ø14 guide in a Ø14.5 bore has 0.25 radial clearance. With the first bearing surface 21.1 above the tip, opposite-edge contact can amplify lateral freedom to roughly 0.25 × (1 + 2 × 21.1 / 8.5) = 1.49 each way. This is an extreme geometric bound, not a prediction of actual error. The [tracking simulation](mechanics.md) assumes a rigid tip. Check tip displacement under reversing drag with a dial indicator or fixed microscope before committing to a carriage. Reducing clearance alone risks binding.

Run the [direction and drying sheet](pen-trial.md) with one pen. Repeat the ten-ring test and inspect a blank witness sheet after the intended drying interval. Save the stock, pen SKU, collar file, humidity, speeds, measured descent time, transfer result and tip spread. Approve a batch only for that combination.

If the sliding version rocks under drag, compare the [parallel spring holder](flexure.md) with the same pen and stock.
