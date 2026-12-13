# Full-width cabinet panels

For the **350 mm hand machine** use the [five Rail profiles and matching print set](rail350/). The earlier versions below use different moving parts and panel joints.

[![Pocket version with the removable apron, control openings, vents and shaft holes](profiles.png)](profiles.pdf)

Order one of each DXF from **one row**. Each archive includes a stock list with thickness, number of internal cuts and cut length. The profile book shows both sets. Use the DXF for quoting and the PDF as a visual check.

| Cabinet | Profiles in mm | Cut list | Printed pieces still needed |
|---|---|---|---|
| Hand feed | [10 DXFs](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/panels/hand.zip) | [Hand stock](hand/stock.csv) | [21 pieces](../printset/hand-cut.pdf) |
| Assisted with fabric pocket | [12 DXFs](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/panels/pocket.zip) | [Pocket stock](pocket/stock.csv) | [111 pieces](../printset/pocket-cut.pdf) |

Both options replace 18 printed pieces. Use the matching **cut** pack from the [print page](../printset/). Keep the 3 mm smoked glazing, feet, spacers and [serviceable front support](../../docs/electrics.md). These variants fit the original MKS geometry. Check connector cutouts against the actual hardware first.

## Why two sets

The continuous panels remove six centre seams. Keep the pale apron below the slot and the dark 6 mm throat strip together as a removable piece. The keys are still separate prints. The two side profiles use 5 mm stock. Everything else in the archives uses 4 mm stock. Preserve the [satin finish and dark trim](../../docs/enclosure.md).

- **Hand feed** uses a single control panel with a 7 mm return at both ends of the 312 mm slot. Fit above the removable apron. The rear panel is solid.
- **Pocket** moves the controls 46 mm forward over the exit. The rear panel carries the paper slot and relief, and the left side clears both shafts. Keep both 48 × 7 ends fixed to the shell at the original throat. Joining them to the moving throat strip would hit the guide bar during the 40 mm forward removal stroke. The fabric receiver and exit components still need removing before service.

## Ask for a quote

Ask for nominal outlines in millimetres, through cuts only, one copy per file, with kerf compensation applied once by the shop. Check the 408 mm overall widths, the 2.6 mm intake slots with 2.4 mm webs and the long 6 mm strip. Confirm what can be held flat, allowable thickness variation, inside radii, edge finish, colour and the price including setup, VAT and delivery. Try a vent and key sample first. Keep paint and adhesive clear of the intake, slots, key gaps and paper path. Support the lid independently during fitting.

Cutting saves printer time. A cash saving depends on offcuts or access to a workshop. For context [Laser Cut 4U](https://lasercut4u.com/) lists a £15 minimum and £1 per minute for laser cutting. [Prop Options](https://propoptions.co.uk/pages/laser-cutting) lists a £39 minimum before VAT and delivery. These are supplier minimums, not quotes for this cabinet. No files have been submitted. The panel price is additional to the remaining printed parts. Retain the printed option if minimising the cost of a single build.

## Verification

The generator fills each 0.4 mm joint by continuing its centre section. It checks the resulting cabinet for solid interference, takes a mid-plane cut and reads each DXF back. A fresh extrusion must reproduce the CAD part within 0.01 cubic mm of symmetric difference. This verifies shapes in the tested position. It cannot establish stiffness, finish, warping, adhesive life or physical service clearance.

```sh
PYTHONPATH=cad python cad/panels/build.py
PYTHONPATH=cad python cad/panels/book.py
pdftoppm -scale-to 960 -singlefile -png -f 2 cad/panels/profiles.pdf cad/panels/profiles
```
