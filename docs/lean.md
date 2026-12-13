# Keeping the rail and window for about £200

![Manual cabinet with the hinged window](openplotter.png)

![Belt-driven pen axis and enlarged view of the rail carriage](hardware/rail.jpg)

**Budget £222 plus unresolved costs for a first UK hand-fed build.** The £197.48 parts scenario keeps a single MGN12H block, 3:1 grit drive, 260 × 195 mm working area on A4, manual loading and the [glazed enclosure](enclosure.md). It uses a longer stock rail that fits the hand-fed CAD. It still needs offcuts, trial grit wheels and £59 of provisional allowances. A firm £200 delivered ceiling calls for qualified parts already on hand.

These are planning figures from listings checked 13 December 2026. No order has been placed. Tools, filament, pen, shelf, batch equipment and the optional controller sled hardware are excluded. Prices, availability and postcodes matter.

| Scenario | Parts and packs | Known delivery and handling | Subtotal | Room to £200 |
|---|---:|---:|---:|---:|
| Separate orders | £197.48 | £24.53 | £222.01 | −£22.01 |
| Adding to existing orders with no incremental delivery | £197.48 | £0 | £197.48 | £2.52 |
| Already own suitable shaft, motors and drivers | £158.28 | £15.63 | £173.91 | £26.09 |

**All three exclude unquoted freight and overruns.** £197.48 is £34.95 below the comparable [modelled core](options.md) at £232.43. The worksheet's £195.41 option changes the guide and cover. The saving here comes mainly from buying one shaft, one block, consolidating both belt drives and making replaceable grip surfaces. Stick with the full glazing and guards.

Run `python3 docs/lean.py` from the repo root. The [calculator](lean.py) removes £173.43 of specific rows from [builds.csv](builds.csv) and recomputes replacements in pence. For example, `python3 docs/lean.py --grit 8.25 --board 29.23 --extra 20` uses a full roll and adds a hypothetical £20 for unquoted charges or shortfalls. This gives £246.76 on separate orders and £198.66 with the donor. Enter the appropriate extras for the scenario you intend to use. A paid donor, an extra delivery for a trial part or new stock replacing scrap all count.

## One UK mechanical order

[Technobots](https://www.technobotsonline.com/shipping-clone.html) lists standard UK shipping to 25 kg at £5.95 plus VAT with postcode exceptions. Check the metre length qualifies. Use the **net** prices below and [20% VAT](https://www.technobotsonline.com/terms-clone.html) on the basket. This avoids multiplying rounded penny prices for nuts. Check any changes at checkout.

| SKU and direct listing | Buy | Net each | Net line |
|---|---:|---:|---:|
| [4427-084 hardened chromed Ø8 × 400 C1045](https://www.technobotsonline.com/hardened-and-chromed-steel-rod-8mm-x-400mm.html) | 1 | £7.75 | £7.75 |
| [4255-080 608ZZ, 8 × 22 × 7](https://www.technobotsonline.com/miniature-model-bearing-608zz-8x22x7.html) | 2 | £0.63 | £1.26 |
| [4609-065 zinc plated steel collars, 8 × 16 × 8, M4 screw](https://www.technobotsonline.com/zinc-collar-8x16x8mm.html) | 4 | £0.86 | £3.44 |
| [6001-002 20T, 5 mm bore for both motors](https://www.technobotsonline.com/20-tooth-5mm-bore-2mm-pitch-gt2-pulley-with-for-6mm-belts.html) | 2 | £1.48 | £2.96 |
| [6001-046 60T, 8 mm bore for Y](https://www.technobotsonline.com/60-tooth-8mm-bore-2mm-pitch-gt2-pulley-with-for-6mm-belts.html) | 1 | £3.90 | £3.90 |
| [6001-390 Y loop, 220 × 6](https://www.technobotsonline.com/6mm-wide-gt2-2gt-2mm-pitch-rounded-tooth-profile-220mm-closed-belt.html) | 1 | £1.34 | £1.34 |
| [6001-596 X open belt, 1 m × 6](https://www.technobotsonline.com/6mm-wide-gt2-2gt-2mm-pitch-rounded-tooth-profile-1m-long-open-belt.html) | 1 | £1.61 | £1.61 |
| [6001-090 20T idler with bearings, 5 mm bore](https://www.technobotsonline.com/20-tooth-5mm-bore-2mm-pitch-gt2-toothed-idler-pulley-for-6mm-belts.html) | 1 | £1.68 | £1.68 |
| [6000-341 400 MGN12R plus one H carriage](https://www.technobotsonline.com/400mm-mgn12r-mgn12h-linear-slide-rail-and-carriage.html) | 1 | £19.85 | £19.85 |
| [4452-001 20 × 20 plain TechnoBeam, 1 m](https://www.technobotsonline.com/technobeam-1000mm-long-clear-anodised-beam.html) | 1 | £6.42 | £6.42 |
| [4452-083 M3 slide nuts](https://www.technobotsonline.com/technobeam-m3-slide-t-nut.html) | 20 min | £0.06 | £1.20 |
| [4452-085 M5 slide nuts](https://www.technobotsonline.com/technobeam-m5-slide-t-nut.html) | 20 min | £0.06 | £1.20 |

**£52.61 net → £63.13 including VAT → £70.27 with standard delivery.** Only £56.61 of the £63.13 goes into the nominal machine by length and count. That allocation assumes 400 mm of extrusion, 764 mm of belt, 16 M3 nuts and four M5 nuts. Confirm rail hole count and pitch before buying screws. The remaining £6.52 buys offcuts, trim and spare nuts. Retain the remaining extrusion for jigs. A [cut-to-length PG20](https://matara.com/product/aluminium-extrusion-profiles/aluminium-profile/pg20-aluminium-profile/pg20-20x20-4-slots/) may suit local collection, though [Matara delivery](https://matara.com/shipping-policy/) starts at £15. Recheck slot and nut compatibility if changing profiles.

### Fit gates before committing

1. **Keep the hardened rail intact.** Cut and deburr the aluminium to 400 mm, or arrange one square cut locally. Centre rail and beam at X0, with the existing centres Y44 and Y58 respectively, Z82. Keep the stand, pulley and switch positions, the [stroke limits](motion.md) and belt unchanged. Fit the slide nuts before closing the cheeks. The two lower M5 centres per end are 11.5 mm apart. Confirm two nuts fit at that pitch, or budget a shared tapped strip. Check that the rail sits flat across the slot and screw heads clear the carriage. The vendor gives Ø3.6 rail holes, 45 × 27 block, 13 installed height and M3 threads. Verify the 20 × 20 pattern, 3 mm thread depth, rail section and return lips on receipt. Reject binding or loose blocks.
2. **Check the longer ends.** Run `.cad-env/bin/python docs/lean.py --fit` in the [CAD environment](motion.md). It substitutes the longer solids in memory and reruns the [sweep](sweep.md). Both clear the case sides by 4 mm. Beam to motor is 3 mm. The motion audit passed 618 carriage intervals, 41 lift samples, 82 arm and 590 lid intervals. The exported 350 mm STEP remains unchanged. The check retains the conservative 45.4 mm block length and original stroke. Actual screw access, wiring, squareness, deflection and the batch additions still need checking. Keep wires out of the small end gaps.
3. **Inspect Y before ordering the rest.** Check shaft runout, bearing fits and collar slip on the hard surface. The listing gives no h6 guarantee. The 608ZZ shields fit the 2RS pockets but provide less protection against debris. Keep grit dust away, check free rotation and retain seals if dust reaches the bearings. Reverting to the worksheet bearings adds approximately £4.63 before separate postage. Use two collars for retention and two with flush screws for grit. Avoid the cheaper 14 mm OD cores. Confirm hub location on both motor flats, flange sizes, idler width and inner-race spacer against [drivetrain](drivetrain.md) before tensioning. Pulley tooth counts alone cannot establish fit.
4. **Prove traction.** Allow £3.50 for a [150 mm self-adhesive abrasive sample](https://www.ebay.co.uk/itm/283809836624). Select ONE SAMPLE and 320. The listing starts at £0.99 across variants. Confirm the selected price and UK postage. A [64 mm × 2.6 m roll](https://allparts.uk.com/products/self-adhesive-sand-paper-320-grit) costs £8.25 incl. tax. Cut two 8 mm strips, trim to butt seams on the measured circumference (nominally 50.27 mm) and measure final loaded diameter. Count the whole pack, even for one pair. Reject shedding, slip, marking or failed [200-cycle tracking](bench.md#tracking-gate). A failed trial requires a new wheel quote. For a first prototype, ordering the rail after this test may justify another £7.14 parcel.

## Control and remaining costs

| Basket | Parts incl. estimated tax | Delivery counted | Conditions |
|---|---:|---:|---|
| [Two 17HS15-1504S-X1 motors](https://www.stepperonline.co.uk/nema-17-bipolar-45ncm-63-74oz-in-1-5a-42x42x39mm-4-wires-w-1m-pin-connector-17hs15-1504s-x1.html) | £17.30 | Unknown | £7.21 each plus 20% planning uplift on goods. [Warehouse terms](https://www.stepperonline.co.uk/terms-conditions.html) vary. Check actual [China freight](https://www.stepperonline.co.uk/shipping-policy.html), tax on shipping, duties and clearance. |
| [Two BIGTREETECH TMC2209 V1.3](https://www.3djake.uk/bigtreetech/stepper-motor-driver) | £12.60 | £8.90 | £6.30 each. GB standard shipping free from £69.90. Check socket orientation and standalone 16× mode. |
| [MKS DLC32 V2.1](https://www.ebay.co.uk/itm/227380636928) | £29.23 | Unknown | Budget at top of [observed range](https://www.ebay.co.uk/shop/mks-dlc32?_nkw=mks+dlc32). Confirm revision and board option. The screen is sold separately. |
| [CPC TP2448](https://cpc.farnell.com/tiger-power-supplies/tp2448/power-supply-24v-2a-48w-uk-2-5mm/dp/PW05878) | £9.92 | £4.50 | [Small online order handling](https://cpc.farnell.com/terms-of-purchase) £3.75 ex VAT under £24.99 ex VAT. Check [delivery](https://cpc.farnell.com/help/delivery-information). |
| [Waveshare WAV-29035](https://thepihut.com/collections/voltage-regulators-buck-converters/products/dc-dc-buck-mini-module-3-3v-5v) | £2.80 | £3.99 | Board only, 33 × 16 × 5.7 mm. [UK tracked delivery](https://thepihut.com/pages/delivery). Allow for soldering, insulation, mounting and strain relief. |

The [TP2448 datasheet](https://www.farnell.com/datasheets/4249218.pdf) gives 24 V DC, 2 A, centre-positive 5.5 × 2.5 × 12 mm right-angle plug. Keep the UK adapter external. Confirm isolation, actual connector pairing, side inlet, short internal lead, switch and fuse ratings. Do not assume this plug mates directly with the board. Check simultaneous motor, servo and board demand, startup sag and braking peaks against [driver limits](drivetrain.md). The servo uses a separate 5 V rail from the buck, default 6–36 V input. Verify voltage, peak load and temperature in the enclosure before relying on it. Follow [commissioning](../firmware/README.md). This estimate covers hand feed only.

**The remaining £59 needs real quotes.** It keeps £17 for guards, window, feet and fixings, £6 for flat board and deck offcuts, £8 for pivots, screws, shims and hooks, £4 for springs, £5 for the servo and sleeve, £9 for switches, sensor, fusing and wiring and £10 for both pinch wheels. Check acrylic cutting, connectors and minimum screw pack sizes. Add about £4 if the [controller sled](electrics.md) lacks spare fixings. Confirm servo ears, spline and horn fit the 23 × 24 × 12 body envelope.

The pinch pair allowance is especially tight. [Grandado](https://gbr.grandado.com/products/2pcs-4x11x16mm-rubber-plotter-rollers-roland-vinyl-cutter-copper-core-pinch-roller-cutting-plotter-wheels-press-paper-wheel?variant=UHJvZHVjdFZhcmlhbnQ6NzgwMzIzNjc0) showed £10.99 per pair with the wrong size preselected. Select 4.11.16 and verify bearing and price. [Digital Zakka](https://digitalzakka.com/product/4x11x16mm-pinch-roller-wheel-for-vinyl-cutting-plotter/) specifies the right bore, width and OD but packs one per US$8.99 with advertised US$4.99 shipping. Check UK delivery and add the excess over £10 in sterling.

Only use the donor scenario after checking a straight Ø8 × 400 shaft, two matching four-wire steppers with suitable projections and flats, and two removable compatible carriers. Confirm all [mounting and electrical checks](drivetrain.md), repeat the [thermal tests](thermal.md) and qualify traction again. Soldered drivers, short motor shafts and worn rods invalidate the corresponding saving. Keep the regulated external adapter and full case in every scenario.
