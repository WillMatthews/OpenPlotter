# Square the sheet before the first stroke

For a closed Rail 350 cabinet, see the [paired release and forked pusher](../hand_lever/) for reaching both stops through the slot.

![Two orange keys above the back edge of the hand-feed cabinet](ready.png)

These removable keys set the **rear edge of a landscape sheet at Y198 mm** in the [350 mm rail cabinet](../manual/). Each key drops through a small notch in the roof and rests on the deck. The two reference faces are 240 mm apart. Bright handles make it easy to count both keys before homing. This is for hand loading only. The batch machine needs the rear opening clear for incoming paper.

[Registration STEP](square.step) · [Key STL, print twice](stop.stl) · [Left roof](roofL.stl) · [Right roof](roofR.stl) · [Full-width roof DXF](roof.dxf) · [Numbered print beds](../printset/square.pdf)

![Right key against the sheet edge with the roof, glazing and side removed for visibility](section.png)

## Build and set up

1. Use both replacement roof halves **in place of** the ordinary roof, or substitute the single DXF for the [4 mm sheet version](../panels/). Keep the apron on the original print bed. Each rear notch is 16 mm wide, centred at X ±120, starting at Y196.8. Leave the material between the vent ends and the notch intact.
2. Print two keys flat on their supplied sides. Deburr the edges without rounding the lower 8 mm reference thickness. Check that the flat foot touches the deck and that the handle clears the roof. The rear face should sit against the back wall at Y206, without rocking. Verify the stop faces against the shaft centre, independently of the shell.
3. With the machine stationary and disconnected, remove the pen for the first trials. Lower both keys. Ease the arms up and slide a clean sheet in from the front. Support it flat. Keep its side edges centred about the two wheels. Bring the rear edge gently to both keys. Do not force a bent sheet against a stop. Lower both arms without disturbing the sheet.
4. Lift **both keys** straight up about 60 mm. The top of the handles reaches Z194.5, or 211.5 above the shelf. Allow extra room for your hand. Recheck the edge after removal. If a key drags, find the cause before proceeding.
5. Put both keys in view off the machine. They have no presence sensor. Follow the [controller commissioning sequence](../../firmware/README.md). Repeat after a lost reference. The separate [M1 shuttle worksheet](../../docs/bench.md) uses Y202.5.

The STEP shows the eight pieces around the datum. The Blender images show the cabinet at rest with the pen removed. The blue sheet in the detail view is for contrast. The [fit script](stop.py) checks 155 solids and the two complete extraction envelopes, then reads the assembly and sheet profile back. The check assumes square, rigid parts, no opening pressure on the rear wall, flush edges and a flat sheet. A tilted wall, uneven roof, rounded key or disturbed page can defeat the datum.

## Check both edges

Measure the actual rear edge **after lifting the stops**, at X −120 and +120, using the shaft centre as Y0. Record left, right, the absolute error bound of each reading including the reference, and a conservative minimum sheet length. This example uses synthetic measurements in millimetres.

```sh
python3 cad/square/measure.py 197.96 198.04 0.03 --length 210
```

The centre reads exactly 198 but the inferred yaw is 0.019°. Extrapolating the two measured points to a 297 mm width gives up to 0.173 mm difference between corners. Each corner can be 0.087 mm away from its intended Y. Repeat after swapping the keys. A difference that changes sign implicates key thickness. A difference that stays put points to the housing, grip, measuring setup or stock. Compare multiple sheets in both orientations.

The 0.20 mm comparison here is a proposed **initial loading** screen. Check both positive margins separately. A shorter sheet loses space ahead of the pen. The model assumes a rectangular sheet, straight reference edge and small yaw. It excludes curl, lateral offset, drift and backlash. Check [actual returns](../../docs/measurements.md) throughout plotting.

## Rebuild

```sh
PYTHONPATH=cad python cad/square/stop.py
PYTHONPATH=cad python cad/square/scene.py
blender -b --factory-startup --python-exit-code 1 -P cad/studio.py -- square
python3 -m unittest cad.square.test_measure
```
