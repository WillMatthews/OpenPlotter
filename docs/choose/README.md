# Choose a build

[**Download the offline price selector**](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/docs/choose/choose.html). Save the file as `choose.html` and open it locally in a browser. No installation or network access is needed for the calculations.

[![Selector with a £200 target and the hand-fed rail build selected](preview.png)](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/docs/choose/choose.html)

Choose a picture and set a target. Tick the lines you already have or overwrite a whole line price. Add unquoted costs separately. Use **Save CSV** to keep the results. Reloading resets the figures. The browser sends nothing. Following a supplier link opens the source online.

| Selection | Included at opening | Still to allow for |
|---|---|---|
| [Grip jig](../jig.md) | £47.94 with reusable parts | Delivery and consumables. This is a single roller test. |
| [Lean](../lean/) | £153.71 plus £23.43 known carriage | Remaining delivery and any changes for the [socketed PCB](../lean/controller/). The basket assumes a solder board. |
| [Rail](../../cad/manual/) | £222.18 for the 350 mm hand-feed cabinet | Carriage and filament. The assumed stock beam needs cutting to length. |
| [Pocket](../fabric.md) | £432.27 for assisted feed | Carriage, filament, operator and eventual lift automation. |
| [Custom](../../electronics/installed/) | £589.16 with revised power and indicative PCB parts and setup | Possible feeder charges bring this to £676.82. Fabrication, additional assembly, freight and automation remain unpriced. |

**These are alternative baskets.** The rail build already includes the jig rows. Avoid counting the same shaft twice. Prices are provisional and the assemblies are unbuilt. The optional printing estimate applies only to the MKS rail and pocket packs. If you enable cut panels, enter the complete panel quote including delivery. Keep the guard and fixings allowance until you can split out the cost of the glazing and other hardware.

The [UK worksheet](../budget/) provides the baseline and illustrative USD conversion. The custom option replaces the earlier £44.20 supply allowance with [£111.35 for DC distribution and the perfboard restart circuit](../../electronics/power/). The separate [pilot PCB](../pilot/) is outside this estimate. The optional feeder fee is the difference between two rounded currency scenarios. Replace the assembly line with a complete supplier quote and leave the fee toggle off when that quote already covers it.

Rebuild with `python3 docs/choose/build.py` and run `python3 -m unittest docs.choose.test_selector` from the repository root. The [slicing data](../../cad/printset/) are local. Recheck stock, taxes, variant selection, shipping and electrical suitability before buying anything.
