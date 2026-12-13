# What one OpenPlotter costs

[Compare builds, enter quotes and export CSV](../choose/)

**Start with the £47.94 hand jig.** Its bought parts carry into the £222.18 glazed rail build. That leaves £77.82 of a £300 budget for delivery, tools and shortfalls. The assisted pocket already exceeds £300 before those extras. Wait for the [two-edge tracking test](../bench.md#tracking-gate) and a board quote before committing to that version.

[![Stacked GBP estimates separate listed prices from allowances and PCB charges. The custom pocket reaches £522.01 before the possible feeder charges.](baskets.svg)](baskets.svg)

[All GBP line items](ledger.csv) · [Additional price inputs](inputs.csv) · [Calculator](compare.py) · [Board quantities and sources](../../electronics/assembly/parts.md)

The separate [£153.71 printed-end study](../lean/README.md) changes the support, controller and pinches. Keep that experimental basket separate from these totals.

## Compare complete selections

Each row prices one separate selection from scratch. **Do not add rows together.** The first two preserve earlier worksheet assumptions. Both pocket builds retain manual release, transfer and exit controls. Neither includes a working automatic queue.

| Selection | GBP listing basis | GBP allowances | GBP subtotal | Additional USD |
|---|---:|---:|---:|---:|
| Original economy, direct drive and wheel guide | 33.34 | 147.00 | 180.34 | — |
| Original modelled rail and glazed cover | 69.43 | 163.00 | 232.43 | — |
| [Single hand jig](../jig.md), buying reusable stock | 32.94 | 15.00 | **47.94** | — |
| Updated 350 mm rail core, hand feed | 117.95 | 104.23 | **222.18** | — |
| [Assisted feed](../assisted.md), fabric pocket and breakout boards | 249.04 | 183.23 | **432.27** | — |
| [Pocket with 19 custom boards](../../electronics/installed/) | 241.50 | 147.00 | **388.50** | $172.99 before possible feeder charges |

These are **partial planning estimates** as of 13 December 2026, without orders or machine-specific quotations. A listing is a published price used for arithmetic, sometimes with estimated VAT. It can change, be unavailable, or fail fit testing. Allowances include estimated amounts, uncertain variants and prices used as proxies. Unpriced items are outside both columns. Exclude delivery, remaining taxes and duties, shelf, tools, filament, labour, pen, paper, scrap and rework throughout this table. See the specific gaps below.

The custom trial uses a starter power allowance of £44.20. The [external DC supply and restart study](../../electronics/power/) raises that to £111.35 with assisted Transport. Replacing the allowance adds £67.15 to the custom basket. Keep that separate from the DLC32 and Lean controller supplies.

## What carries forward

Filter the `group` column of [ledger.csv](ledger.csv) using the combinations below. The column `qty` counts quoted units, including packs. Product links, quantities and original notes also appear in the [M1](../m1-bom.csv), [base](../builds.csv) and [batch](../batch-bom.csv) sheets.

| Group | GBP | Included once |
|---|---:|---|
| jig | 47.94 | Ø8 × 400 shaft pair, two 608 bearings, three collars, one free wheel, one spring, £8 shared fastener allowance and a whole £5.90 [film sheet](../grit-sourcing.md). The jig guide's £17.04 omits that shaft pack, film and hardware. |
| core | 110.69 | Fourth collar, second free wheel and spring, belt reduction, base and deck, 350 rail and beam, two stepper motors, X drive, pen lift and case. |
| module | 63.55 | DLC32 allowance, two plug-in TMC2209s, 24 V supply, pen regulator and £9 for basic switches, wiring and protection. |
| pocket | 145.29 | Common feeder and receiver mechanics, four gearmotors, magnets and sewing materials. |
| assisted | 64.80 | Pico W, two DRV8833 modules, four AS5600 breakouts, I²C switch, a separate 5.1 V accessory supply trial and £15 wiring allowance. |
| custom | 84.58 | Pico WH, a price proxy for ten switches, cable-side mating parts with estimated VAT and a different external power basket. Add the USD order separately. |

- **Rail core** uses jig + core + module. The net addition to the jig is £174.24. Reuse the shaft, wheels and bearings after removing the handwheel. The jig and rail core share one fastener allowance, so price any missing sizes separately.
- **Assisted pocket** uses rail core + pocket + assisted. That is £210.09 extra with the rail core on hand. Operate the controls by hand and observe the paper. The angle boards still need tested leads. This option omits the old prototype's packaged optical modules and automatic sensing.
- **Custom pocket** uses jig + core + pocket + custom + the board order. The electronics replace *both* module groups. Remove the DLC32, driver modules, separate encoder boards, separate bus switch, earlier wiring allowances and 24 V supply. No credit is assumed for selling old electronics. If the entire assisted basket was already bought, budget another £84.58 plus the board order and outstanding parts, before any reuse of cables or power supplies. The lower difference between the two complete selections applies only when choosing before purchase.

### Where the older totals went

The [original calculator](../costs.py) correctly adds £29.60 catcher, £58.30 magazine, £76.25 controls and £38.90 sensors to the £232.43 modelled core. **£435.48 describes the earlier wing tray.** Its solid axle, donor feed parts, SG90 wing drives, packaged beams and controller modules cannot be carried wholesale into the fabric-pocket build. The old £195.41 target mix and £398.46 with wings also assume cheaper guides and guarding. The £273.43 standard hand-fed total uses higher allowances.

The updated core retains the original 350 rail, glazing and 3:1 drive. Remove £15 for grit, £24 for both motors, £25 for a controller, £5 for drivers and £19 for power. Substitute £5.90 for film, £17.30 for the motor pair including estimated VAT, £29.23 for the selected board allowance, £12.60 for both drivers and £12.72 for the two supply items. This gives £222.18.

For a tighter budget the [lean option](../lean.md) uses a **different** 400 rail, one shaft and consolidated mechanical order. Its £197.48 plus £24.53 known shipping uses a provisional £3.50 abrasive sample. With the retail film and its £4.90 shipping that becomes £199.88 parts and £229.31 including known charges. The longer rail has been checked for hand feed only. These figures are separate from the 350 rail BOM.

### Pocket stock and replacement rules

- **Hollow drive shafts.** Buy two metres as two 1 m tubes at £7.70 each. Cut 316 + 316 + 334 from the first and 358 from the second. The spare solid shaft from the base pack stays spare. Omit the old EN3B bar and both HP kits. Fit ten 15 × 2 rings to the pickup, twenty 16 × 2 to the separator and transfer and six 12 × 2 from one bag of ten to the exit. Allow £6 for two pads. See [auxiliary rollers](../auxiliary.md).
- **Receiver and lifts.** Cut the [four 348 mm rods and 396 mm cam shaft](../pocket-lift.md) as 348 + 348, 348 + 348 and 396. Three 1 m stock lengths cost £12.30. Three of the short rods cannot fit in one metre. The [transfer lift](../relay-lift.md) uses a separate **threaded** M4 rod in the £11.50 midpoint allowance and two £3.18 bearings. The [grip release](../release.md) has its own £8 midpoint allowance. Reserve the old £8 feed hardware allowance for the fixed shafts. Drop wing fasteners, servos and limit switches. Keep one pair of free exit wheels.
- **Fabric and feedback.** One [£8 materials basket](../textiles.md) plus £2.50 thread covers the first pocket with material left. Do not add the card prototype. Buy one five-pack of [magnets](../feedback.md) for four shafts. The breakout option uses the board-only portion of that study. Its £15 transport wiring allowance replaces the two earlier short-lead and accessory lines. The 200 mm cables cannot reach all stations. Verify the [actual lengths and signal rise times](../../electronics/routes/).

## Custom PCBs and currency

The [BOM audit](../../electronics/assembly/) counts 19 installed boards across nine designs. The [published assembly fees](https://jlcpcb.com/help/article/pcb-assembly-price) and order minima give the scenarios below. Each row **replaces** the previous USD amount. Setup includes a stencil allowance. Rates use the [ECB reference for Friday 11 December 2026](https://www.ecb.europa.eu/stats/exchange/eurofxref/shared/pdf/2026/12/20261211.pdf#page=1), 1 EUR = 1.0820 USD = 0.83505 GBP. Multiply USD by 0.83505 / 1.0820. Card charges and future rates will differ.

| Basis | USD calculation | USD subtotal | With £388.50 basket |
|---|---|---:|---:|
| Fitted components only, for comparison | 19 boards | 56.40 | £432.03 |
| Minimum two of each design plus setup | $85.60 parts for 24 boards + 9 × ($8.18 + $1.53) | 172.99 | **£522.01** |
| Illustrative charge for every extended SMT feeder | $172.99 + 37 design-specific entries × $3.07 | 286.58 | **£609.67** |

The final cost can exceed both fee scenarios. Obtain a supplier quote for the bare PCBs, panelisation, assembly eligibility, joints, hand insertion, inspection, attrition, stock, taxes and freight. Check allocation of the AS5600 and optical receivers before paying. The extra analogue board alone takes the phototransistor requirement from eight to nine. The two motion drivers, panel, optical parts, encoder electronics and header pins are already counted. The [loom](../../electronics/loom/) adds the mating housings and contacts at approximately £13.90 ex VAT or £16.68 with a 20% allowance. Remove equivalent contacts and shells if buying finished cables.

## Power and missing parts

**Use the power entries for costing only.** All candidates are external DC sources or low-voltage converters. A listing does not establish transient response, thermal capacity, connector fit or safe operation. Require switched protection, a hardware cutoff, load testing and a suitable enclosure.

- The module option uses the [DLC32 supply basket](../lean.md#control-and-remaining-costs). The assisted accessory trial adds a [5.1 V 3 A USB-C supply](https://thepihut.com/collections/raspberry-pi-power-supplies/products/raspberry-pi-psu-uk) at £7.70. A rated USB-C power interface, wiring and stop arrangement need sizing. Test regulator and servo voltage against the [transient analysis](../aux-power.md).
- The custom basket instead uses a [Mean Well 12 V 5 A adapter](https://thepihut.com/collections/maker-store/products/meanwell-12v-5a-60w-power-supply-gst60a12-p1j) at £23, [UK C13 lead](https://thepihut.com/collections/power-cables) at £3 and two [DFR1025 converters](https://thepihut.com/collections/voltage-regulators-buck-converters/products/60w-adjustable-dc-dc-buck-converter-module) at £9.10 each, one per 5.1 V branch. [DFRobot](https://wiki.dfrobot.com/dfr1025) gives 9–15 V input and 5.1 V maximum adjustment. There is little room for loss. Check combined demand, protection, cable drop and output on real loads. Keep the custom motion rail at 12 V. Use the [socketed Pico WH](https://thepihut.com/products/raspberry-pi-pico-w?variant=41952994787523) at £6.70 on the transport board.
- **Unpriced mechanics** include transfer compression springs, exit bushes and collars, lock, guard anchors, pocket stops and fittings, extra fasteners, adhesives, any precision-coated matched wheels, print spoilage and shaft or linkage substitutions. Carry forward the [crown check](../crown.md).
- **Unpriced electrical items** include qualified loom wire and crimps beyond the connector basket, USB and UART adapters, switch mounts, supply interfaces, fusing and independent cutoff. The custom switch line budgets home, pickup index and eight upper/lower limit contacts at the old roller-switch unit price. Verify switching force and clearance. Pocket fitted, stack clear, stop-chain monitoring and independent seating evidence need separate solutions.
- **Automation remains open.** A [DSS-M15S trial](../actuators.md) is £15.30 for one servo moved between three stands, or £45.90 for three before horns, independent 6 V power and mount changes. They do not fit the existing machine as a finished installation. The [seat trial](../../electronics/seat/) needs a quoted load cell, isolated support, electronics and its own Pico. The earlier £12.80 scale experiment cannot price that design.

## Reproduce or replace the board quote

Run from the repository root with Python 3. The calculator reads the original worksheets, [lean selections](../lean.py), supplementary inputs and the nine fabrication BOMs. It runs the catalogue and placement audit without KiCad or network access. Tests catch changed totals, stock duplication and stale generated files.

```sh
python3 docs/budget/compare.py
python3 -m unittest docs.budget.test_compare
python3 docs/budget/compare.py --write
```

The last command refreshes only [ledger.csv](ledger.csv) and [baskets.svg](baskets.svg). For a supplier quote replace the full PCB estimate once. Example values below are arithmetic checks. With a $100 all-in board quote, £20 of other missing items and a hypothetical £0.80 per USD, the custom subtotal would be £488.50.

```sh
python3 docs/budget/compare.py --assembly-usd 100 --extra-gbp 20 --gbp-per-usd 0.80
```
