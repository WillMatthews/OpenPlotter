# Five flat panels for Rail 350

[![Full-width front, back and roof and two side panels](profiles.png)](../rail350.pdf)

[Cut profiles and stock list](../rail350.zip) · [Five print beds](../../printset/rail350-cut.zip) · [Bed maps](../../printset/rail350-cut.pdf) · [Manifest](../../printset/rail350-cut.csv) · [Assembly](../../hand/)

Use this cabinet if you have access to a cutter. It removes the centre seam from the front, roof and back. The pen slot, loading keys, belt and hand-feed controller stay in place. Use **one** left side.

| Stock | Cut | Notes |
|---|---|---|
| 4 mm | Front 408 × 94, back 408 × 108, roof 408 × 95.4 | Leave the 312 × 7 paper slot clear. Mark its centre lightly for the pusher. |
| 5 mm | Two 124 × 250 sides | For [lever loading](../../hand_lever/) use [this left profile](../rail350-handle/sideL.dxf) from the lever-option folder in place of the standard left. Keep the standard right. |

DXFs use millimetres and finished edges. Confirm sheet thickness, corner radii and tool compensation on scrap before cutting. The [stock list](stock.csv) reports the path before kerf compensation. Check slot width, tab fit and actual screw locations. Keep the front removable for service.

1. Use the **37-piece** print set linked above. It replaces the eight split cabinet prints with five panels and a [printed regulator bracket](../buck_tab.stl). Keep both printed window ledges. With the lever omit the two standard cheeks on bed 02 and add only [handle beds](../../printset/handle.pdf) 02 and 03. Test the nut coupon first.
2. Clear the two 2.5 mm pilots on the bracket and tap M3. Fit the insulating pad and lace the converter before mounting. Keep the lacing clear of both screws. The two Ø3.4 holes in the right side are 25 mm behind the front edge and 30 and 65 mm up from the bottom edge.
3. Use two M3 × 10 screws from outside with heads up to Ø5.5 × 3. Allow 5 mm engagement in the printed flange and check actual thread depth. The heads take body width to 421 mm before the optional left handle. Verify the nominal 3 mm belt clearance through travel.
4. Follow the [hand build](../../hand/) for timber, wiring, raised glazing and key checks. Dry fit the front, pull the face and riser forward 40 mm and check 160 mm of controller extraction travel before final fastening.

## Time and money

The [slice comparison](../../printset/usage-rail350-cut.csv) gives **251.45 g and 25 h 45 min** versus 746.14 g and 75 h 6 min for the all-printed cabinet. At £20/kg that frees **£9.89** for flat stock, cutting and two screws before the change costs more. Both figures omit the optional lever and screen.

Run `PYTHONPATH=cad python -m panels.rail` in the CAD environment. Each DXF is reimported, extruded and compared to the solid with a 0.01 mm³ difference limit. The assembled model checks 192 solids and the combined lever, screen, sheet and pusher check covers 214 solids at each stop. These checks omit tolerance accumulation and continuous motion between the combined poses.
