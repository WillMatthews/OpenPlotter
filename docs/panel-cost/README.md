# Rail 350 cabinet costs in the UK

**Print the first one unless a workshop can cut your offcuts cheaply.** A five-panel shell saves 494.69 g and 49.35 printer hours, but only **£9.36** remains for material, cutting and delivery after two bracket screws. If appearance matters more, try the lift-off screen on the printed shell first. The warm smoke version adds about **£2.53** in material at the supplier's area rate, before order charges.

[![Three rectangular blanks for the five cabinet panels and optional visor, showing spacing and residual web between laser cuts](nest.svg)](nest.svg)

[Five panel DXFs and assembly](../../cad/panels/rail350/) · [Visor and socket fit](../../cad/visor/) · [Printed Rail](../../cad/hand/) · [Check the figures](check.py)

## Compare like for like

GBP including VAT, prices checked 13 December 2026. These are **partial costs for the variant-dependent items**. Only the Kitronik row includes a sheet delivery charge. Other rows assume collection, shared carriage or already-owned stock. Cutting, finishing, setup, supplier minimums and screw postage are extra.

| Route | Filament | Stock | Screws | Partial | Change |
|---|---:|---:|---:|---:|---:|
| Printed | 14.92 | 0.00 | 0.00 | **14.92** | +0.00 |
| Printed + warm visor | 15.38 | 2.07 | 0.00 | **17.45** | +2.53 |
| Printed + neutral visor | 15.38 | 3.56 | 0.00 | **18.94** | +4.02 |
| Cut / shared orders | 5.03 | 7.97 | 0.53 | **13.53** | -1.39 |
| Cut / Brissco | 5.03 | 12.15 | 0.53 | **17.71** | +2.79 |
| Cut / Brissco + visor | 5.49 | 14.22 | 0.53 | **20.24** | +5.32 |
| Cut / offcuts | 5.03 | 0.00 | 0.53 | **5.56** | -9.36 |
| Cut / Kitronik | 5.03 | 21.54 | 0.53 | **27.10** | +12.18 |
| Cut / CPS | 5.03 | 15.45 | 0.53 | **21.01** | +6.09 |
| Cut / CPS + visor | 5.49 | 19.01 | 0.53 | **25.03** | +10.11 |

The [printed slice](../../cad/printset/usage-rail350.csv) uses 746.14 g across 44 pieces. The [cut version](../../cad/printset/usage-rail350-cut.csv) still needs 37 prints including the regulator bracket, 251.45 g. Both use £20/kg. The visor adds [23.10 g and 2 h 7 min](../../cad/printset/usage-changes.csv) for two sockets. Retain the original screw pair and omit the front buttons and storage strip. No credit taken for removed parts sharing a print bed or sheet. At an illustrative 100 W average and 25p/kWh the shorter print also saves £1.23 before cutter power.

Keep the 357 × 99 × 3 rear glazing, feet, ledges, base, spacers, other hardware and controller common to both. This comparison excludes those purchases, optional lever hardware, spoilage and labour. Apply the **change** to the [hand estimate](../hand-order/) only after checking the £17 guard allowance for overlap.

## Where to order rectangles

* **Low incremental cost.** Add [Kitronik 32221](https://kitronik.co.uk/products/32221-4mm-b-bb-poplar-laser-plywood-sheet-600mm-x-400mm) at £4.38 to a planned materials order. One 600 × 400 × 4 B/BB poplar laser sheet covers front, back and roof. Pair it with a local £3.59 Brissco side blank. The £1.39 saving disappears if either order adds a small fee.
* **One stocked basket without a visor.** Add [43338 black cast acrylic](https://kitronik.co.uk/products/43338-black-value-acrylic-sheets-cast-5mm-x-600mm-x-300mm) at £7.80 to that poplar. Its 600 × 300 × 5 sheet fits four sides. Count the whole purchase. Use the [£9.36 materials charge](https://kitronik.co.uk/pages/delivery-information) to most UK addresses. The attractive [£4.80 birch listing](https://kitronik.co.uk/products/32138-5mm-birch-laser-plywood-600mm-x-300mm-sheet) is discontinued.
* **Warm smoke in one order.** Brissco lists [clear cast 4 mm](https://www.brissco-online.com/products/4mm-clear-cast-acrylic-sheet-cut-to-size) at £61.24/m² and [Plexiglas GS Umbra 7C22 cast 5 mm](https://www.brissco-online.com/products/plexiglas-gs-umbra-tint-7c22-5mm-cut-to-size) at £49.20/m². The latter is brown with listed 56% transmission. The three illustrated blanks work out to £8.56, £3.59 and £2.07 by area. Request a finished square-edged 400 × 60 visor instead if available, £1.18 by area. Confirm chargeable dimensions, tolerances and minimum billing. [Bristol collection](https://www.brissco-online.com/delivery-information) is offered, local small-order delivery adds £18 including VAT. Confirm acrylic shipping elsewhere.
* **Neutral smoke.** Cut Plastic Sheeting lists [4 mm clear cast](https://www.cutplasticsheeting.co.uk/product/clear-cast-perspex-acrylic-sheet/?attribute_pa_colour=clear&attribute_pa_thickness=4-0-mm) at £197.69 for 2440 × 1220 and [5 mm neutral Acrycast](https://www.cutplasticsheeting.co.uk/product/neutral-acrycast-cast-acrylic/?attribute_pa_colour=neutral&attribute_pa_thickness=5-0-mm) at £84.70 for A0. CPS rows prorate those sheets to the illustrated rectangles. Check thickness selection and cart prices. The 100 mm online minimum rules out entering a 60 mm height. A [small-order charge](https://www.cutplasticsheeting.co.uk/our-services/understanding-our-minimum-order-charge/) applies below £50 ex VAT. Sharing with a second builder, one £21.13 A2 neutral sheet fits four sides and two visor blanks cut to finished profiles.
* **Fasteners.** Two [Danetre M3 × 10 DIN 912](https://danetreworkshop.co.uk/p/3x10csc/) with Ø5.5 × 3 heads cost £0.264 each inc VAT. Consolidate with other fasteners or collect at Daventry. A separate £9 shipment defeats the saving. Tap the printed bracket and check thread depth.

## Before paying for a cut

For a profile quote, specify the [five outlines](../../cad/panels/rail350.zip) and [cut list](../../cad/panels/rail350/stock.csv). They total 71 contours over 9.7562 m. With the [lever left side](../../cad/panels/rail350-handle/sideL.dxf) substituted the total becomes 73 over 9.7979 m. A separately cut visor adds one contour and 0.92 m. [Laser Cut 4U](https://www.lasercut4u.com/) advertises £1/min with a £15 minimum. Ask whether customer material is accepted and get an inclusive quote. Path length alone cannot predict charged time.

The illustration uses a **trial** 0.25 mm kerf, nominal 4 mm separation and 7 mm edge reserve after allowing a 1 mm undersize in each overall dimension. Two outward-compensated passes remove 0.50 mm from the gap. Confirm clamp space, contour offsets applied once, narrow vents and actual thickness on a coupon. A saw can trim blanks but cannot produce all internal profiles.

Plain clear, black, wood and tinted stock change the rendered colours. Budget separately for a matching opaque finish and test the different material joints. Check the 312 × 7 paper slot, roof key clearance and controller removal. Cast stock can vary in thickness, for example CPS states ±10%. Check the visor's 6 mm channels, expansion and end retention with the actual sheet. Keep it on the bench until proven secure.

## Allow for the weight

At Brissco’s nominal sheet weights of 4.76 and 5.95 kg/m², the cut profiles come to **886.2 g** for all five acrylic pieces or **885.8 g** with the alternative left side. The separate 5 mm visor is **142.8 g**, plus sockets. Check the shelf load with base, hardware and all remaining parts. Check retention independently. Printer consumption includes supports and purge, so subtracting the saved filament mass from the panel mass would misstate the installed difference.

Run `python3 docs/panel-cost/mass.py` for the nominal acrylic calculation. It traces the supplied line, arc and circle contours, subtracts through holes and checks path lengths against each cut list to the reported precision. These figures exclude coatings and thickness variation. The poplar option needs its own weight check.

Run `python3 docs/panel-cost/check.py` from the repository root. It reads both cut lists, checks rectangular spacing and print usage, then compares the table and drawing with the committed files. Use `--write` to regenerate the illustration. No files have been sent to a supplier.
