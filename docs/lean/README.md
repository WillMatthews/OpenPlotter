# Can the hand-fed machine come in under £150?

[Assembled machines and timber templates](../../cad/lean/) · [Additional print beds](../../cad/printset/#optional-hand-feed-changes)

**£147.71 in parts if suitable offcuts are already on hand.** Without those materials the same estimate is £153.71. Known handling and delivery add £23.43. I found no credible all-new, delivered £150 build. The biggest unknowns are the unbuilt control carrier, precision of the end-supported guide and repeatability of the two pressure wheels.

[![Four parts baskets and a plan of the alternative X rail supports](rail.svg)](rail.svg)

[UK parts with links and pack sizes](parts.csv) · [Price calculator](cart.py) · [STEP overlay](overlay.step) · [Left support](endL.stl) · [Right support](endR.stl) · [Motor spacer × 4](shim.stl)

**Recommendation for reliability.** If two suitable motors are already available, keep the continuous 2020 beam for £140.29 in parts. Otherwise try the [grit jig](../jig.md) before committing to either guide. The two printed ends save just £10.58 against the beam. Even a single failed rail experiment could wipe out that saving.

## Compare the baskets

This uses manual loading, one pen and a single sheet of landscape A4 on the [418 × 250 mm shelf machine](../enclosure.md). Keep the 260 × 195 working area, positive paper registration, both loading arms, 286 mm grit track spacing and **3:1 paper drive**. Keep room for the paper to project over the front edge. There is no stacker, pocket, assisted lift or automatic feed in this price.

| Selection | UK listings | Variant prices | Allowances | Parts | With known charges |
|---|---:|---:|---:|---:|---:|
| 400 rail and 2020 beam | £121.04 | £8.25 | £35 | £164.29 | £187.72 |
| Rail on printed ends | £110.46 | £8.25 | £35 | £153.71 | £177.14 |
| Ends and suitable offcuts | £110.46 | £8.25 | £29 | **£147.71** | £171.14 |
| Beam and two motors on hand | £97.04 | £8.25 | £35 | **£140.29** | £163.72 |
| Ends, offcuts and motors on hand | £86.46 | £8.25 | £29 | £123.71 | £147.14 |

The last row leaves only £2.86 for all unquoted items. Count a paid donor in full. Offcuts must cover a flat 400 × 250 × 12 base, three risers and a smooth thin deck cut to the [case geometry](../../cad/case.py). Keep the existing deck height and check flatness. The motor credit requires two tested compatible 1.8° bipolar motors with leads, mounting pattern, shafts and loaded torque that pass the checks below. No reuse is assumed by default.

### Reconcile to the original estimate

The [£222.18 rail core](../budget/) includes jig, core and module once each. [The script](cart.py) removes £195.18 of identified lines and retains £27. That comprises £8 for fasteners, shims and hooks, £4 for matched springs, £6 for the timber and deck and £9 for switches, sensing, wiring and protection. It then adds these replacements once.

| Printed-end basket | GBP | Evidence and limits |
|---|---:|---|
| Technobots order | 57.24 | £47.70 net × 1.20. The [CSV](parts.csv) lists 11 applicable lines. Omit all three 4452 items unless fitting the beam. One shaft, two 608ZZs, four Ø16 collars, both belt drives, 400 rail with H block, four 624ZZs and one solder board. |
| Silicone sleeve stock | 6.70 | [Malt Miller EQU-20-008](https://www.themaltmiller.co.uk/product/platinum-cured-silicone-tubing-12mm-id-15mm-od/), one metre, 12 ID × 15 OD. The [cheaper tube](https://brewkegtap.co.uk/collections/camlock-fittings/products/platinum-cured-silicone-tubing-12mm-id-x-15mm-od-per-metre) showed sold out. The previous [eBay wheel listing](https://www.ebay.co.uk/itm/277792592226) had ended. |
| Two motors with short leads | 24.00 | [Pi Hut 105288](https://thepihut.com/collections/new-products-maker/products/nema-17-stepper-motor-42mm-x-40mm), £12 each, UK listing showed four. |
| Controller and drivers | 9.80 | [Kunkune ESP32 DOIT](https://kunkune.co.uk/shop/esp32-esp8266/esp32-wroom-30-pins-nodemcu-development-board-wifi-bluetooth/) £4.90 and two [DRV8825 carriers](https://kunkune.co.uk/shop/servo-motors-and-shields/drv8825-stepper-motor-driver-with-heatsink/) £2.45 each. Both showed add-to-basket. |
| External power and regulator | 12.72 | [CPC TP2448](https://cpc.farnell.com/tiger-power-supplies/tp2448/power-supply-24v-2a-48w-uk-2-5mm/dp/PW05878?fi=wp) £8.27 net, £9.92 with estimated VAT, and [WAV-29035](https://thepihut.com/collections/voltage-regulators-buck-converters/products/dc-dc-buck-mini-module-3-3v-5v) £2.80. |
| Two variant prices | 8.25 | [3M PSA film](https://workshopheaven.com/3m-aluminium-oxide-micro-finishing-film/) £5.90 for one sheet and [micro servo](https://kunkune.co.uk/shop/on-sale/micro-servo-motor-sg90/) £2.35. Check the **50 μm** and **1pc** options and their stock before ordering. |
| Printed guards, feet and fixings | 8.00 | [Economy allowance](../builds.csv). Retain the guards and hinged opening. A printed panel or glazing offcut needs support, secure retention and a bow check. The glazed budget adds £9. |
| Total replacements | **126.71** | £27 + £126.71 = £153.71. The full beam uses the [existing consolidated order](../lean.md), including minimum nut quantities, plus the 624ZZs and prototyping board. |

Prices are UK storefront snapshots checked 13 December 2026. The Technobots items showed in stock. Other listings showed stock or active ordering as detailed in the CSV. These observations do not reserve units or guarantee UK dispatch. Suppliers may change stock or checkout prices.

The separate-order scenario adds [Technobots](https://www.technobotsonline.com/shipping-clone.html) £7.14, [Pi Hut](https://thepihut.com/pages/delivery) £3.99, [Kunkune](https://kunkune.co.uk/shop/servo-motors-and-shields/drv8825-stepper-motor-driver-with-heatsink/) £2.90, [Workshop Heaven](https://workshopheaven.com/terms-and-conditions/) £4.90 and [CPC handling](https://cpc.farnell.com/terms-of-purchase) £4.50. Verify long-stock, postcode and small-order rules. The Pi Hut still supplies the buck if motors are reused. Add silicone delivery and any missing hardware, protection, mounts, plugs, cable, power conditioning, guarding, alternate wheels and overruns separately. Shelf, filament, tools, computer, pen, paper, assembly and rework are excluded.

## What the fit check establishes

This is a **new bench variant**. The manual [motion model](../motion.md) provides the pen, belt path, load arms and enclosure. The full beam has a prior [400 mm fit check](../lean.md#fit-gates-before-committing). Neither model has demonstrated registration on paper.

1. **Guide.** Centre the [400 mm MGN12R + H block](https://www.technobotsonline.com/400mm-mgn12r-mgn12h-linear-slide-rail-and-carriage.html) at Y44, Z82. Replace the beam with the two supplied 46 × 20 × 20 printed ends. They span |X|151…197. The lower pilots at |X|157.5 and 169, Y58 match the stands and motor shelves. Tap M5 from below. The forward pilots take M3 from the rail face. The study assumes rail centres |X|162.5 and 187.5, 25 pitch and Ø6 × 3.5 head recesses. Verify actual rail pitch, offset, head depth, block lips and screw length before printing. Use the original stands and shelves. Keep both rail faces coplanar and square to paper travel. Reject stripped threads or movement under belt tension.
2. **Rollers.** The [624ZZ bearings](https://www.technobotsonline.com/miniature-model-bearing-624zz-4x13x5.html) are 4 × 13 × 5. Put two side by side on each free Ø4 axle with a 4 mm inner-race spacer towards the arm. Centre a clean square 10 mm silicone band over both at |X|143. Never clamp the rotating outer races. Assuming constant volume and length gives OD √(13² + 15² − 12²) = 15.811 mm and 0.200° extra closing rotation. The model checks that envelope. Verify the actual loaded diameter, both ring speeds, band retention, seams, grip and side play. A sleeve that walks or pinches the sheet disqualifies this option.
3. **Motor fit.** The [SL42STH40-1684A drawing](https://cdn.shopify.com/s/files/1/0176/3274/files/SL42STH40-1684A.pdf) gives Ø5 × 22 ±0.5 shafts and 40 mm bodies. Keep X on its shelf. At Y, fit four equal 3 mm spacers between motor face and mounting web, moving the face to X168. Turn the 20T hub towards the web. The model assumes a Ø12 × 7 hub, two Ø16 × 1 flanges and the original belt plane X186. Mount the hub before sliding the motor into place if tool access is tight. Check screw reach, thread engagement, clearance through the tension slots and pilot fit. A screw 8.5 mm from the belt would land 9.5 mm from either motor face. The actual flat length and screw location remain unknown. Apply the [contact check](../drivetrain.md) on both axes. Reject slip or interference. Keep the 60T shaft pulley and 220 loop.
4. **Overlay.** Place [overlay.step](overlay.step) on the [manual assembly](../../cad/out/motion/assembly.step). Hide beam, guide, Y motor, motor shaft, 20T and both sets of arm, spacer, axle, head and pinch. Replace the original X drive shaft with the shorter supplier envelope when comparing. The overlay contains the moving upper wheels as simplified solids. [fit.py](fit.py) runs the existing sweep in memory with the changes. It checked 555 X intervals, 41 lift samples, 76 arm and 590 lid intervals, a 25-solid STEP readback and three print meshes. The nearest nominal block-to-stand gap is 1.5 mm, barrel-to-pinch 2.10 mm, link-to-window **0.963 mm**. Check actual wiring, connector positions, springs, screw access, end retention, lid deflection and shielded bearing contamination.

### Why the beam remains worth considering

The printed ends ask a guide rail to span 325 mm between screws. The [sensitivity check](cart.py) uses a simply supported 8 × 12 steel rectangle, E 200 GPa, G 77 GPa, full self-weight and half the solid section stiffness as a trial assumption. A 2 N central moving load gives 0.022 mm vertical deflection including self-weight. Horizontal compliance is 0.014 mm/N. A 106 N mm twist with both ends rotationally fixed gives about 0.011 mm at 60 mm pen offset. At quarter stiffness these estimates double. The rail manufacturer has supplied no unsupported-span rating here. Printed end compliance, carriage play, bolted joint rotation, rail grooves, manufacturing bow and creep can dominate.

A V-slot conversion also needs a new carriage and clearance checks. Three [Ooznest mini wheels](https://ooznest.co.uk/product/mini-v-slot-wheel/) at £2.40 plus three MS-010 bearing sets at £2.34 and the [V-groove beam](https://www.technobotsonline.com/technobeam-1000mm-long-clear-anodised-v-groove-beam.html) at £7.92 total £22.14 before the adjuster, mounting hardware or extra postage. That saves £1.68 against the £23.82 rail on printed ends. Wheel preload and lid clearance still need development.

Measure tip movement under reversing pen loads at both ends and midspan, cold and warm. Repeat the [calibration plot](../calibration.md) and compare diagonals, scale and repeated lines. Return to the beam on any loss of precision. Never trade paper registration for a cheaper rail support.

## Control redesign and release gates

The [Lean A1 carrier](controller/) now includes a through-hole KiCad design, printable socket gauge, pin map and a tested offline FluidNC profile. The basket above still uses a solder board. To price the custom PCB credit £1.38 and add the [extra rows](controller/parts/bom.csv) including fabrication. The [100 mm prototyping board](https://www.technobotsonline.com/makertronics-single-sided-prototype-pcb-10-x-10cm.html) is cut stock. The carrier shares the original mounting holes. Installed fit and powered behaviour remain unverified. The existing [DLC32 configuration](../../firmware/) cannot be loaded unchanged. The [DRV8825 specification](https://www.ti.com/lit/ds/symlink/drv8825.pdf) covers 16× STEP/DIR. Check the actual carrier's mode pins, sense resistors, current setting, default inhibit, bulk capacitors and heat removal. Retain a protected external DC supply, hardware cutoff, proper return conductors, pen regulator, home switch and sheet reference. Budget actual wiring, logic conditioning, fusing and protection before committing. Never use a solderless breadboard as the motor power path. The prior thermal study used different drivers and windings.

Keep the [grit wheel matching procedure](../grit-sourcing.md). Check crown on the actual stock. The [bearing-height kit](../crown.md) is qualified in CAD only for its standard 11 mm upper wheels. This 10 mm band and shifted motor need a fresh fit check for any bearing adjustment. Verify pressure balance and deck clearance before testing. Start with the manual jig, then run **200 full 180 mm out-and-back cycles** on both 80 and 160 gsm paper, recording both edges every return. Keep the [original limit](../bench.md#tracking-gate) of 0.20 mm peak-to-peak per edge, with no skew, collar motion, marks or damage. Reject any failure and repeat after changing the motor, pressure wheels, support, loaded path or deck. No automatic use.

## Reproduce

From the repository root, use standard Python for prices and the CAD environment for the final command. The extra example adds £12.50 to each separate-order subtotal.

```sh
python3 docs/lean/cart.py
python3 docs/lean/cart.py --extra 12.50
python3 -m unittest discover -s docs/lean
python3 docs/lean/draw.py
python docs/lean/fit.py
```
