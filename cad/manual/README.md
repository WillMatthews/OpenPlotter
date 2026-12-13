# Hand-feed assembly · 350 mm rail

[Integrated 350 mm build with FS90, contact switch and removable face](../hand/) · [Matched 3MF beds](../printset/rail350.zip)

[Raised window with clearance study](../glazing/) · [Six-button cover assembly drawing](../glazing/assembly.pdf)

[Download cabinet, base and deck STEP files](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/manual/manual.zip) · [Full-size A4 base templates](base.pdf) · [Hole coordinates](holes.csv) · [Assembly sequence](../../docs/assembly.pdf) · [Two-key loading stop](../square/)

![Left-hand template with labelled fasteners, cable pilots and scale checks](drilling.png)

Use this drawing with the original 400 × 250 × 12 mm base, MKS DLC32 sled, 3:1 grit drive, 350 mm guide and 10 mm pen sleeve. The assembled model has 153 parts, including simplified electronics, cables and fasteners. It combines the [cabinet](../../docs/enclosure.md), [removable controller](../../docs/electrics.md) and [spring anchors](../../docs/release.md) without the batch release rod. The small acrylic insert is removed. The pen lift is the generic geometry. The FS90 alternative has its own bracket. The Lean revision, assisted feeder and custom motion PCB change mounting details.

## Mark the base

Print both pages at actual size, one per sheet. Check **both** scale bars on each. Trim the two large rectangles and register each to its marked front corner, top face up. Mark one side at a time. The paper overlaps by 18 mm, with no holes in the overlap. Cross-check against the coordinates from the front left. The base edges are the datum. Use the shaft line to check that the cheeks agree.

| Mark | Operation |
|---|---|
| A | Four Ø4.5 through holes. Seat 90° countersunk M4 × 25 screws from below into tapped cheek pilots. |
| B | Four Ø3.4 through holes. Fit M3 × 20 screws from below into the tapped stands. The Ø6 countersinks touch. Dry-fit both screws in scrap at 6 mm pitch. Select heads no wider than 5.8 mm. |
| C | Two Ø4.5 through holes and Ø8.4 flat-bottom recesses 4 deep from below for the M4 × 25 spring adjusters. Start with 4 mm below each clevis. |
| D | Four Ø3.5 through holes for the sled. Allow access underneath to remove the M3 × 18 screws. |
| E | Three Ø4 through holes for the removable vented front riser. Match its pilots before assembly. |
| F | Two Ø2.5 blind pilots, 9 deep **from above**, for the power lead saddles. Use a depth stop. |

Countersinks show nominal seats for the modelled heads. Check real hardware before cutting. Clamp both stands to the rail first. Mark from the parts if the gauge and printed pilots differ. Keep the two cable pilots blind. Fit the side panels separately with 4 mm spacers and transfer their edge holes at assembly. No edge pilots are included in this top-face schedule. For a wood base and wood risers, dry-fit the two fixed supports at Y112 and Y198 with a square and then glue them to the base. Leave the vented front support removable. The model assumes negligible glue thickness. Recheck the deck height after curing.

## Rebuild and check

Run from the repository root in the [CAD environment](../../README.md) with the drawing dependencies installed.

```sh
PYTHONPATH=cad python cad/manual/model.py
PYTHONPATH=cad python cad/manual/drill.py
PYTHONPATH=cad python cad/manual/audit.py
```

The model checks the centre and both travel ends with the pen raised and lowered at the ends. It reads the three STEP exports back and checks solid counts. The audit compares circular boundaries on the exported base with the printed schedule. Screw shanks use thread core envelopes inside tapped parts. The model omits thread engagement, cable motion, spring hooks and compliance. Test tracking with the [single-wheel jig](../../docs/jig.md) before relying on this assembly.
