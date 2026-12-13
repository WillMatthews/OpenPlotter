# Buying for one hand-fed A4 plotter

The Rail estimate covers the basic bench build. For closed-front loading add [release hardware](../../cad/hand_lever/) at £6–10 plus print changes and delivery. [Cut panels](../../cad/panels/rail350/) and the [smoked screen](../../cad/visor/) need separate quotes. These extras and unresolved lines may take the build over £300.

**Start with the grip test.** For a first full build I would use **Rail**. The 350 mm guide, switch, pen lift, cable return and cover have one matching print set. Lean saves on parts but requires more fitting and electrical work. Neither has passed a physical endurance test.

[![Two-column hand-feed parts and compatibility checklist](card.svg)](card.pdf)

[Print the A4 card](card.pdf) · [Copy the order sheet](orders.csv) · [Quote the hardware](hardware.csv) · [Check pen power](power.md)

## What the money covers

UK planning figures in GBP. Filter a **copy** of the order sheet to one build. Enter actual delivered costs, replacing allowances with itemised quotes. Blank prices need resolving. The hardware list breaks down purchases already partly covered by allowances. Adding it wholesale would count parts twice.

| Build | Parts basket | Sample parcels | Filament and cover uplift | Partial spend | Still to resolve |
|---|---:|---:|---:|---:|---|
| Rail | 222.18 | 36.93 | 14.92 | **274.03** | FS90, switch, glazing, fixings and wiring against allowances |
| Lean | 153.71 | 23.43 | 23.85 | **200.99** | Bare perfboard only, design circuit and mount |
| Lean A1 | 152.33 | 23.43 | 24.61 | **200.37** | [24 extra lines](../lean/controller/parts/bom.csv), 35 units including PCB and conditional mates |
| Lean MKS | 184.36 | 32.33 | 23.85 | **240.54** | Confirm DLC32 version, home mount and wiring on 400 mm ends |

* [Rail](../budget/) includes £104.23 in allowances. Even the positional FS90 alone is about £5.62 with VAT against £5 for servo **and** sleeve. [Lean](../lean/) includes £35 in allowances plus £8.25 in uncertain servo and abrasive variants. A1 removes £1.38 of perfboard. Lean MKS replaces that board and £9.80 of modules with £41.83 of DLC32 and drivers. Its SG90 remains. The [older beam estimate](../lean.md) uses different hardware.
* Parcel examples use one separate order per listed seller. Recheck minimum orders, VAT, import charges, split orders and missing freight, especially Rail motors, guide and controller or Lean tubing. Excludes tools, shelf, pen, paper, jig printing, electricity and rework. **A delivered build below £200 remains unproven.**
* [Matched Rail beds](../../cad/printset/rail350.zip) total 44 prints, 746.14 g and about 75 h in the trial slice at an illustrative £20/kg. Lean uses whole [hand, glazing, Lean and optional socket beds](../../cad/printset/) as a proxy, with £9 added to bring the £8 guard provision to £17. Remove obsolete lips and the short sled for A1 before slicing. The proxy gives no credit for those shared-bed deletions.

## Release purchases in stages

1. **Feed first.** The [£47.94 Rail jig](../jig.md) is included, leaving £174.24 of the Rail basket. Buy the fourth collar alongside the three for the jig if combining parcels. Install one shaft from the pair. Fit two retaining collars and wrap the other two with flush seams. Check [crown height](../crown.md) and both edges for marking and drift. Lean substitutes one shaft, shielded bearings and two 10 mm lengths of silicone over paired bearings. Test those parts with 4 mm spacers separately before trusting the crown correction.
2. **Check drive geometry.** The Rail “400 mm beam” is cutting stock for a 350 mm extrusion. Keep the hardened guide intact. Fit one MGN12H. Check captive nuts fit in pairs at 11.5 mm pitch. [Lean](../../cad/lean/) needs four end holes at assumed 12.5 and 37.5 mm offsets and no extrusion. Compare [motor flats and pulley orientation](../drivetrain.md). Both baskets use 3:1 Y. Rail’s £6 X allowance must cover another 20T pulley, idler and 6 mm wide open belt. Before committing to the carriage, guard and test the powered Y drive with the [200-cycle tracking test](../bench.md) over 180 mm at 20 mm/s. Reject damage, skew or peak-to-peak spread above 0.2 mm at either edge. Repeat at operating speed on both stocks.
3. **Pick the controller before drilling.** The [MKS base](../../cad/manual/holes.csv) and [A1 base](../../cad/lean/holes.csv) share 17 holes. F1/F2 are different saddle pilots, Ø2.5 × 9 deep from above. Follow the integrated letters. Standalone [electronics](../electrics.md) groups A/B/C correspond to D/F/E here. Retain the right regulator tab, lip bore and relieved front support together on [Rail](../../cad/hand/).
4. **Check power and home by hand.** Quote a matching inlet, internal leads, DC protection and cutoff. Confirm barrel engagement. Check [servo voltage under load](power.md). Rail uses the [ESE-11SV1 carrier](../../cad/hand_home/) and [DLC32](../../firmware/) normally open input. The [A1 profile](../lean/controller/) expects a normally closed switch. Verify transitions before powered homing. Generate the [FS90 profile](../pen-drive.md) for Rail because its lift pulse direction reverses.
5. **Close the case after testing.** Check [raised pane dimensions](../../cad/glazing/) before cutting. Remove the narrow storage pane to fit the pen. Load against [both keys](../../cad/square/) at Y198, then remove both before motion. Repeat the tracking checks with guards in place.

Run `python3 docs/hand-order/audit.py` from the repository root. It checks the source baskets, substitutions, unpriced A1 lines, print manifests, drilling counts, home inputs, voltage examples and generated order sheet offline. Use `--write` only to refresh the template after reviewing changes.
