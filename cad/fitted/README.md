# Rail 350 with lever and screen

[Turn the machine in 3D, look up printed parts and rehearse controller removal](../explorer/)

[![Assembled CAD with printed panels, left release handle and smoked screen](rail.png)](assembly.pdf)

[Read the 11-page A4 assembly guide](assembly.pdf) · [Watch the loading sequence in diagrams](../hand_lever/) · [Prove the wheels first](../../docs/jig.md)

Choose one prototype pack. Each contains the complete loading STEP, base, deck, front timber, illustrated instructions, full-size drilling templates, numbered 3MF beds, maps, quantities, cost and hardware worksheets, and file hashes. The cut pack also contains five DXFs with the correct lever holes. **Do not combine packs.** Both use a 350 mm rail, MKS DLC32 V2.1, FS90, released pinch arms and the same two glazing panels. This hand-fed model has no automatic pickup or tray.

| Get one complete kit | Print load | Partial cost | Individual files |
|---|---:|---:|---|
| [Printed cabinet · ZIP](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/fitted/printed.zip) | 52 objects · 9 beds · 80 h 29 min · 802.64 g | £285.16 | [CAD](fitted.zip) · [Maps](../printset/fitted.pdf) · [3MF](../printset/fitted.zip) |
| [Flat panels · ZIP](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/fitted/panels.zip) | 45 objects · 5 beds · 31 h 3 min · 307.99 g | £275.27 | [CAD](fitted-cut.zip) · [Maps](../printset/fitted-cut.pdf) · [3MF](../printset/fitted-cut.zip) |

I would print the shell for a first build with a 256 mm bed and no cutter. The [flat panels](../panels/rail350/) save about 49 hours and eliminate the front seam. Both [slice estimates](../printset/usage-fitted.csv) use the same [comparison settings](../printset/README.md#what-the-checks-cover). Choose settings for the actual machine. Check coupon fit and supports before printing the rest.

Both estimates include the [Rail basket](../../docs/hand-order/), sample deliveries, a £10 release allowance and plastic at £20/kg. **Add the upright screen to both** and panels, cutting and bracket screws to the second. Replace allowances with quotes for the real switches, glazing, connectors, protection and fixing hardware. Both builds could exceed £300. No supplier quote or physical build has been completed.

## Bench sequence

Optional [clip-on side guides](../centre/) help centre the sheet during insertion. Remove **five** tools when using them, including both guides, both keys and the pusher. See [panel and visor costs](../../docs/panel-cost/) before buying sheet stock.

1. Begin with the [grip trial](../../docs/grit-sourcing/). Budget for matched rollers, test the film seam, then check both edges over [200 returns](../../docs/measurements.md) before making the enclosure.
2. Read H09 alongside H03. Fit the common rod before closing the sides. The two printed journals and six steel nuts let a single lever lift the pressure wheels together. Check both wheels stay open without assistance. The lever lacks a positive interlock.
3. Follow the [power and service procedure](../hand/) and [switch checks](../hand_home/). Load a flat sheet against both rear keys with the [pusher](../hand_lever/). Check for curl and snagging. Remove both keys and the tool before motion. Verify the [screen](../visor/) stays captured after warm operation.
4. Keep the machine on a restrained low bench for [commissioning](../../firmware/). The CAD passes nominal fit checks. Registration, tolerances, retention, electrical behaviour, heating, shelf mounting and endurance still need measurements.

## Rebuild and check

Build the [underlying parts](../hand/) and [lever](../hand_lever/), [visor](../visor/) and [panel profiles](../panels/rail350/) first. The following commands use the CAD environment, Blender, PrusaSlicer, Inkscape and Poppler. The last two only need Python and the files already in this repository. Use new output names.

```sh
export PYTHONPATH=cad
python -m fitted.export
blender -b --factory-startup --python-exit-code 1 --python cad/studio.py -- fitted
python -m fitted.guide
python cad/printset/changes.py fitted
python cad/printset/changes.py fitted-cut
python cad/printset/slice.py --fitted
python cad/fitted/pack.py bench.zip
python cad/fitted/pack.py --cut sheets.zip
```

Each STEP reimport contained 214 valid solids in the loading pose, including the pusher and sheet. All print sources including the loose nut coupon matched model volumes within 0.042%. The bed check compares triangles and placement. Volume alone cannot identify a mirrored part. The drawing is a Blender render with illustrative lettering and ink.
