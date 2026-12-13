# Lift-off smoked screen

[Get the complete Rail 350 kit with lever and screen](../fitted/) · Includes the matching assembly guide, print beds and cost sheets for either cabinet.

[![Rail 350 with an upright smoked panel and open pen slot](covered.png)](covered.png)

[Hand machine](../hand/) · [Fitted STEP](visor.step) · [Socket print bed](../printset/visor.zip) · [Print map](../printset/visor.pdf) · [Left](socketL.stl) · [Right](socketR.stl)

The screen hides the cable loop while leaving the pen visible. It adds 12 mm to the front, taking cabinet depth to 262 mm. Its top is 162 mm above the base datum. Keep the pen slot open. The artwork and tint in the render are illustrative.

## Fit the two sockets

1. Start on a low, restrained bench with power disconnected. Use **400 × 60 × 5 mm smoked cast acrylic**, square and deburred. Measure it in several places. Check the full edge slides into a 6 mm channel with room for expansion.
2. Print both sockets together. Allow 23.1 g and about 2 h 7 min with the [comparison settings](../printset/usage-changes.csv). Clear all support, especially inside the blind ends. Check the retaining lips and layer bonds.
3. Keep the raised [357 × 99 rear window](../glazing/) and its four buttons. Remove the front storage strip and the front pair of buttons, labelled `turnL2` and `turnR2`. Retain their M3 × 8 screws.
4. Slide a socket over each end of the upright pane. Lower the three pieces together onto the sloping ledges. Seat both keys into the vacant front recess and reuse the two screws. Check engagement without bottoming. Leave the pane free to expand. No holes or glue are needed in the pane.
5. Check end capture by sliding the pane fully each way. Check that neither foot rocks and the cable, plug and upright stay clear through travel. Remove the assembly for access if needed. Repeat after warm operation. Reject distortion, cracked feet or loose fixings.

**Cosmetic cover only.** No impact, guard or overhead retention rating. A loose sheet above a desk is a falling hazard. Keep it on the bench until retention is proven.

## What the model predicts

[Fit audit](audit.py) checks 193 assembled solids, 445 translation intervals, the cable envelope and controller removal. Minimum nominal depth separation from the moving assembly is 7 mm even at the inner slot wall.

[Beam estimate](flex.py) uses the [Perspex product guide, p. 26](https://www.perspex.co.uk/Perspex/media/General/technical-library/PDFs/PERSPEX-PRODUCT-GUIDE_LR.pdf#page=26) for 3.21 GPa modulus, 1.19 g/cm³ density and 0.077 mm/m/K expansion. A 2 N load distributed up the centre line gives **1.33 mm** estimated bow at 5 mm thickness and **6.15 mm** at 3 mm. The heavier panel weighs about 143 g. Holding the sockets fixed, 25 °C cooling leaves 5.73 mm worst end engagement and 25 °C warming leaves 2.23 mm total width clearance. These estimates omit stock variation, point impacts, creep, frame movement and print error.

From the repository root in the CAD environment run

```sh
export PYTHONPATH=cad
python -m hand.export
python -m visor.model
python -m visor.audit
python -m visor.flex
blender -b --factory-startup --python-exit-code 1 --python cad/studio.py -- visor
```
