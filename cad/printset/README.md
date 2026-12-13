# Cabinet print packs

[Get the complete Rail 350 kit with lever and screen](../fitted/) · Includes the matching assembly guide, print beds and cost sheets for either cabinet.

For Rail 350, choose the [printed shell](rail350.zip) or [five cut panels](../panels/rail350/) with [reduced print pack](rail350-cut.zip). For the [manual release](../hand_lever/) replace the two cheeks and left side. Keep the two ledges sharing bed 01. Use [handle beds](handle.zip) with [these maps](handle.pdf), skipping handle bed 01 if cutting the left side. The [front screen](../visor/) replaces buttons turnL2 and turnR2 with [two sockets](visor.zip) on [one bed](visor.pdf).

[Matched 350 mm hand machine](../hand/) · [Eight beds with FS90, raised window, loading keys and home switch](rail350.pdf). Use its complete archive on its own.

Choose **one** row. Each zip includes one copy of every bed and a part list. Match numbers on the illustrated pages to the installed names before removing similar pieces from the plate.

| Prototype | 3MF files | Illustrated maps | Installed names and source meshes |
|---|---|---|---|
| Single sheet, 10 mm collar | [Hand pack](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/hand.zip) | [8 beds](hand.pdf) | [39 pieces](hand.csv) |
| Top feed, 12 mm collar and fabric receiver | [Pocket pack](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/pocket.zip) | [13 beds](pocket.pdf) | [129 pieces](pocket.csv) |

For a [full-width sheet cabinet](../panels/) choose the reduced pack below **instead**. It omits both side plates and the split cabinet panels. Use the maps for that exact pack. Bed numbers change.

| Prototype with sheet panels | 3MF files | Illustrated maps | Installed names and source meshes |
|---|---|---|---|
| [Hand feed](../manual/) | [Hand cut pack](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/hand-cut.zip) | [3 beds](hand-cut.pdf) | [21 pieces](hand-cut.csv) |
| [Top feed](../../docs/fabric.md) | [Pocket cut pack](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/pocket-cut.zip) | [8 beds](pocket-cut.pdf) | [111 pieces](pocket-cut.csv) |

![Example of a numbered plate with its parts list](map.png)

These are the [350 mm rail and 3:1 drive](../../docs/motion.md) studies with the original pen lift and MKS DLC32 sled. The pocket set includes the assisted release, revised side panel and [catch stops](../../docs/pocket-stops.md). It still needs the [sewn pocket](../../docs/fabric.md). Keep the [economy revision](../../docs/lean/), [FS90 study](../../docs/pen-drive.md) and [custom board installation](../../electronics/installed/) separate. They change printed geometry. Automatic loading remains experimental.

## Start small

1. Print the [one-wheel jig](../out/jig/jig.3mf) and check bearing fits, [finished tread diameter](../../docs/crown.md) and tracking. For assisted feed try the [release coupon](../out/release/) before printing all the drives. Trial-fit one key in the fascia.
2. Import each 3MF as individual objects at 100% in mm. Preserve positions on a 256 × 256 mm bed with the origin at the front left. Check the printable area, clips and purge lines. Some panels span 250 mm. If margins are tight, move pieces to separate plates. Scaling breaks bearing and paper clearances.
3. Use satin warm grey PETG for the shell, graphite for the mechanism and orange for the controls. Check layer previews for trapped supports, bridges, pin holes and thin walls. On the tall bed give the narrow parts a brim and check adhesion before committing to the whole run. No temperatures or executable printer files are supplied.
4. Keep handed pairs labelled. The maps show footprints and heights, so use the [assembly drawings](../../docs/assembly.pdf) and [assisted supplement](../../docs/assisted.pdf) for orientation. Printed panel halves leave a 0.4 mm centre gap for alignment. Follow the [enclosure instructions](../../docs/enclosure.md) for glazing and joint straps.

## What still comes from stock

Both versions need sheet stock, fasteners, springs, rubber, shafts, bearings, motion components and electronics. Use the cabinet's shortened deck and the [vented riser and sled layout](../../docs/electrics.md). The smoked acrylic sheets are 359 × 102 and 359 × 32 mm, each 3 mm thick. Remove the small insert before fitting a full-length pen.

For hand feed use stock 6 mm pivot bushes, 3.5 mm pinch spacers and inner-race washers. The two printed clevises use the [adjustable anchors](../../docs/release.md) without the cam or lever. Add two Ø4.5 mm through holes in the 400 × 250 mm base, 44 and 356 mm from the left, both 15 mm from the front. Counterbore Ø8.4 mm to 4 mm deep from below. Start with a 4 mm gap below each clevis and M4 × 25 adjusters. Check pressure independently on both sides.

## What the checks cover

`build.py` packs at nominal 6 mm gaps (5.999 mm minimum after transform rounding) with 3 mm minimum edge clearance for the meshes. The 150.35 mm guides and narrow tubes share a tall bed with 16 mm gaps and a 5 mm brim in the slicing trial. `check.py` reopens every object, checks the mesh is closed and oriented, compares the vertex coordinates and triangle indices with the STL and checks each placement. `compare.py` compares the printed geometry volume with the named hand and pocket CAD parts to within 0.2%. Volume alone cannot distinguish mirrored parts. The map shows geometry volume before infill, perimeters and supports.

For trial slicing use **snug** supports. Default grid supports crossed paths on neighbouring parts and drove one magazine support off the bed. Reducing the first-layer support expansion from 3 to 1.5 mm moves the outermost support path on pocket bed 10 from 0.3 to 1.8 mm inside the edge. G-code is temporary. The parser rejects toolpath conflicts, unnamed missing objects, missing perimeters and extrusion centre lines closer than 0.5 mm to a bed edge. The check excludes travel, actual extrusion width, skirts, custom start sequences and printer-specific keepouts.

Rebuild in the full [simulation environment](../../docs/simulation.md) from the repository root. Install PrusaSlicer independently for the last two commands.

```sh
export PYTHONPATH=cad
python cad/printset/build.py
python cad/printset/book.py
python cad/printset/check.py
python cad/printset/compare.py
python cad/printset/slice.py
python cad/printset/slice.py --cut
```

## Printing time and cost

PrusaSlicer 2.9.4 with the [comparison profile](trial.ini), 0.4 mm nozzle, 0.2 mm layers, three walls, 15% rectilinear infill, four top and bottom layers, automatic supports and 1.27 g/cm³ filament. Time is a generic estimate. Compare with your actual machine profile before scheduling. The [full](usage.csv) and [reduced](usage-cut.csv) logs include support flags and minimum extrusion path margins.

| Pack | Filament including supports | Machine hours | Filament at £20/kg |
|---|---:|---:|---:|
| Hand | 687 g | 68.75 | £13.74 |
| Hand with cut panels | 151 g | 15.51 | £3.03 |
| Pocket | 1,309 g | 129.55 | £26.18 |
| Pocket with cut panels | 788 g | 77.95 | £15.76 |

The cut-panel option saves over 50 hours for either machine. It saves cash only below £10.71 for hand feed or £10.42 for the pocket at this filament price, before electricity, finishing and failures. Add all stock and cutting charges including delivery. Compare your quote in the [visual selector](../../docs/choose/) or with this example at 100 W average and 25p per kWh.

```sh
python cad/printset/cost.py --kg 20 --watt 100 --rate 0.25 --quote 15
```

## Optional pocket changes

[140° exit cams](../exit_cam/) · [Download four beds](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/cam.zip) · [Bed map](cam.pdf)

Replace both links on pocket beds 04 and 05, both cams and slides on bed 10 and the exit knob on bed 13. Keep the other parts on those beds. If using cut panels, match the same seven names in the [pocket cut manifest](pocket-cut.csv). Check the first cam before printing the large panels.

[Left exit switch](../../electronics/far_exit/) · [Single bed](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/passive.zip) · [Bed map](passive.pdf). The optional 0.67 g shoe fits the revised left link. The comparison slice takes 6 min 30 s with supports. Check the locating holes after removing support.

## Optional hand-feed changes

These are small addition or replacement packs. Start with the matching hand pack. The archive contains the named beds and an inventory. [Slicing results](usage-changes.csv) use the same settings as above.

| Module | Use | Download | Map |
|---|---|---|---|
| [FS90 and J8 harness](../pen_wire/) | For custom Motion. Replace the generic carriage and the raised left lip. Includes the FS90 seat and left guide. Use the supplied mast and short guide in place of the earlier FS90 ones. Keep the raised right lip and six buttons. | [Wire](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/wire.zip) | [Three beds](wire.pdf) |
| [Raised lift-off window](../glazing/) | Replace both lips on hand bed 01. Keep sideL. Use the revised acrylic sizes, six M3 × 8 screws and the original sill. | [Glazing](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/glazing.zip) | [Two beds](glazing.pdf) |
| [Two removable registration keys](../square/) | Replace roofL and roofR only. Keep apronL on hand bed 04. For sheet panels order the [notched DXF](../square/roof.dxf) in place of the usual roof and print only the orange pair. | [Square](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/square.zip) | [Two beds](square.pdf) |
| [400 mm guide on printed ends](../../docs/lean/) | Add both rail ends and four motor shims. Use the corresponding rail, pulley orientation, spacers and roller sleeves. Omit the original 350 mm guide and beam. | [Lean](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/lean.zip) | [One bed](lean.pdf) |
| [Lean A1 controller](../../docs/lean/controller/) | Use the Lean changes above. Replace the DLC32 sled with this longer part. Preserve the two cable saddles. Use the alternate riser and base details. | [Socket](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/printset/socket.zip) | [One bed](socket.pdf) |

Rebuild these packs with `PYTHONPATH=cad python cad/printset/changes.py` then run `python cad/printset/slice.py --changes`. In each manifest the source STL paths start at `cad/out`. The changed sled on hand bed 06 shares space with other parts. Delete just the original sled and slice the rest again.
