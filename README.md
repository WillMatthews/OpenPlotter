# OpenPlotter

A shelf-mounted plotter for landscape A4. Two grit wheels on one shaft move the sheet while the pen travels across it. The usable area is **260 × 195 mm**. The long-term goal is a top loader that plots ten sheets with one pen and collects them in a sewn pocket.

[![Top-loading OpenPlotter with the hanging fabric receiver](docs/fabric.png)](cad/explorer/)

**Engineering prototype.** This is a CAD render. No hardware has been built or ordered. You can rehearse a queue offline. Loading, transfer and recovery still need supervision. Unattended operation is disabled.

[Explore both machines in 3D](cad/explorer/) · [Try Studio](host/studio/) · [Build readiness](docs/readiness.md) · [Verification record](checks/2026-12-13.md) · [Run the checks](checks/)

## Where to start

**Test the wheel pair first.** Start with the [hand jig and calculator](docs/first-test/). Allow £47.94 for one test core or £49.24 to compare two before printing and delivery. The parts carry into the Rail build. Check the [bearing and roller fit](docs/grit-sourcing/), compare individual travel, then run [200 full-width returns](docs/measurements.md). Look at each edge separately. The [printable reversal test](host/registration/) can expose a skew that disappears in the average.

[![Rail 350 hand-fed prototype with release lever and lift-off screen](cad/fitted/rail.png)](cad/fitted/)

For a first enclosed build I would use **Rail 350 with the lever and printed shell**. The lever raises both pinch wheels and the fork seats the sheet without opening the case. Choose one [complete download](cad/fitted/) with STEP, print beds, assembly drawings and worksheets. Read [the 11-page guide](cad/fitted/assembly.pdf) before printing. The [optional guides](cad/centre/) cost about 44p per pair. [Check your paper widths](sim/sheet_fit/) before choosing a guide.

| Route | Partial UK estimate | What to allow for |
|---|---:|---|
| [Lowest-cost study](docs/lean/) | £153.71 parts · £200.99 with sample parcels, cover and plastic | Prototype controller circuit, printed rail supports and sleeve rollers |
| [Rail 350 bench build](cad/hand/) | £222.18 parts · £274.03 including sample parcels and prints | Access to pinch arms with the cover off |
| [Rail with lever and screen](cad/fitted/) | £285.16 printed or £275.27 before cut panels | Add the front pane, any [cutting and stock](docs/panel-cost/) and shortfalls against allowances |
| [Assisted top feed and fabric pocket](docs/assisted.md) | £432.27 in parts | Extra power, delivery and manual intervention |
| [Assisted with 19 custom PCBs](electronics/installed/) | £589.16–£676.82 including revised power and indicative assembly charges | Bare PCBs, other fees, freight, harness and physical qualification |

These estimates cover different stages. Full automation remains unpriced. [Compare the costs](docs/budget/), [check the order sheet](docs/hand-order/) or [enter your own quotes](docs/choose/). The open decisions cover [batch spending](https://github.com/WillMatthews/OpenPlotter/issues/4) and the [physical wheel trial](https://github.com/WillMatthews/OpenPlotter/issues/5).

## Space and paper handling

The bare hand cabinet is 418 mm wide and 250 mm deep. The upright screen increases depth to 262 mm. Leave 70 mm at the left for the lever, room ahead for paper and access above for the pen and loading keys. For the assisted version allow **320 mm clear depth and 450 mm clear height** plus cable access. The [fabric pocket](docs/fabric.md) needs **400 mm below and 170 mm in front**. Check the actual shelf, wall rails, reach and retention on a low bench first.

[A4 sewing pattern](docs/fabric-a4.pdf) · [Flat tray](docs/tray.md) · [Pen guide](docs/pens.md) · [Plotter community research](docs/community.md) · [Feed physics](docs/feed-physics.md) · [Thermal model](docs/thermal.md)

## Electronics

The hand kits use a bought DLC32. The custom route has [nine KiCad projects](electronics/), a [77-page drawing book](electronics/boards.pdf), [interactive copper viewer](electronics/viewer/), [installed 3D model](cad/explorer/) and [wiring schedule](electronics/loom/). The [assembly quote kit](electronics/order/) contains a Gerber archive, BOM and placements for each job. Use one job at a time. Check the assembler's preview, polarity, stock and cost before ordering.

<details>
<summary>Engineering references, earlier prototypes and build sequence</summary>

[Hand-feed assembly and base templates](cad/manual/) · [Full-width panel DXFs](cad/panels/) · [3MF print packs and bed maps](cad/printset/) · [Assembly drawings · 1–10](docs/assembly.pdf) · [Assisted assembly · 11–16](docs/assisted.pdf) · [Batch STEP](cad/out/batch.step) · [Manual cabinet](docs/openplotter.png) · [Build options](docs/options.md) · [Batch costs](docs/sourcing.md) · [Original brief](Grit-wheel%20A4%20pen%20plotter%20spec.md)

[Ink registration magnifier](sim/ink_view/) · [Interactive batch replay](docs/simulation.md) · [Sample plot](examples/landfall.svg) · [Native FluidNC tests](docs/firmware-sim.md) · [Compare receivers](https://github.com/WillMatthews/OpenPlotter/issues/6)

![Paper drive ratio choices](docs/hardware/ratios.jpg)

| Stage | Design | What to verify |
|---|---|---|
| 1 | [Economy](cad/out/economy.step) or [3:1 drive](cad/out/rig.step) | Return error and skew over 200 shuttles |
| 2 | [Carriage](docs/motion.md) and [FS90 pen lift](docs/pen-drive.md) | [Scale](docs/calibration.md), squareness, pen contact and repeatability |
| 3 | [Original enclosure](docs/enclosure.md) | Print fit, access and shelf clearance |
| 4 | [Catch tray](docs/tray.md) or [hanging pocket](docs/basket.md) and [top feeder](docs/feeder.md) | Single-sheet pickup, release and stacking by hand |
| 5 | [Batch sequence](host/BATCH.md) | Qualify sensors, drives and jam recovery before automation |

The current print area is **260 × 195 mm** on 297 × 210 mm A4. This keeps the pen clear of the pinch wheels. The original 280 mm width remains a stretch goal. Start with 80 gsm stock and a slim 10 mm pen. The plotted artwork is simulated.

See the [plotter community research](docs/community.md), [pen selection and fit](docs/pens.md), [flexure alternative](docs/flexure.md), [pen trial](docs/pen-trial.md), [paper sag study](docs/sag.md), [moving clearances](docs/sweep.md) and [virtual plotter](docs/virtual.md) before choosing stock and pens.

[Motor and roller selection](docs/drivetrain.md) · [Tracking and tolerances](docs/mechanics.md) · [Removable controller](docs/electrics.md) · [Common pinch release](docs/release.md) · [Actuator fixture](docs/actuators.md) · [Paper transport](docs/transport.md) · [Feeder physics](docs/feed-physics.md) · [Feed drives and tyres](docs/auxiliary.md) · [Roller lift](docs/relay-lift.md) · [Shaft feedback](docs/feedback.md) · [Assisted mechanism](docs/assisted.md) · [Record a bench trial](docs/measurements.md) · [Transport control](docs/transport-control.md) · [Motor and enclosure temperatures](docs/thermal.md) · [Offline path optimisation](docs/optimise.md)


</details>

## Try it offline

[![OpenPlotter Studio with a drawing and sheet queue](host/studio/preview.png)](host/studio/)

Open [Studio](host/studio/) to preview SVGs, change pens, rehearse jams and download a manual run. The [batch replay](docs/simulation.md) and [ink magnifier](sim/ink_view/) also run as standalone downloads.

From the repository root with Python 3.12 run

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -e ./host
.venv/bin/plot-studio
```

For command-line examples and tests run

```sh
.venv/bin/plot examples/two-pens.svg --preview
.venv/bin/python -m openplotter.calibration
.venv/bin/python -m openplotter.batch examples/batch.json
.venv/bin/python -m openplotter.batch examples/batch.json --export plots/run-01
.venv/bin/python -m unittest discover -s host/tests
.venv/bin/python -m unittest discover -s tests
```

Inspect `plots/two-pens.png` and the numbered sheets in `plots/run-01`. Choose a fresh run folder each time. These commands send no motion. Read the [host guide](host/README.md) and [controller commissioning guide](firmware/README.md) before using hardware.

## Rebuild CAD and images

Use a separate environment for CadQuery. The STEP and STL files are in [cad/out](cad/out/). Only print the parts needed for the current experiment. The magazine replaces the manual back panels and the catch tray relocates the fascia.

```sh
python3.12 -m venv .cad-env
.cad-env/bin/python -m pip install -r cad/requirements.txt -r sim/requirements.txt
.cad-env/bin/python cad/rig.py --render
.cad-env/bin/python cad/jig.py
.cad-env/bin/python cad/plate.py
.cad-env/bin/python cad/case.py
.cad-env/bin/python cad/motion.py
.cad-env/bin/python cad/pens.py
.cad-env/bin/python cad/flexure.py
.cad-env/bin/python cad/sweep.py
.cad-env/bin/python cad/feeder.py
.cad-env/bin/python cad/auxiliary.py
.cad-env/bin/python cad/treads.py
.cad-env/bin/python cad/relay_lift.py
.cad-env/bin/python cad/tray.py
.cad-env/bin/python cad/drop_sweep.py
.cad-env/bin/python cad/batch.py
.cad-env/bin/python cad/basket.py
.cad-env/bin/python cad/release.py
.cad-env/bin/python cad/electrics.py
.cad-env/bin/python cad/exit_lift.py
.cad-env/bin/python cad/exit_load.py
.cad-env/bin/python cad/feedback.py
.cad-env/bin/python cad/integration.py
.cad-env/bin/python cad/wing_link.py
.cad-env/bin/python cad/pocket_lift.py
.cad-env/bin/python cad/fabric.py
.cad-env/bin/python cad/pocket_stops.py
.cad-env/bin/python cad/shelf.py
.cad-env/bin/python cad/verify.py
```

For optional images with Blender 5.0 run

```sh
blender -b --python-exit-code 1 -P cad/render.py
blender -b --python-exit-code 1 -P cad/studio.py
blender -b --python-exit-code 1 -P cad/studio.py -- batch
```

The generators sample clearances and check exported geometry. Flexible media, cable routing, fasteners, actual donor parts, motor torque and durability require physical trials.

## Rebuild the drawings

The [A3 assembly set](docs/assembly.pdf) includes shelf clearances, assembly order, an exploded pinch wheel, pen lift and cabinet, both belt reductions, the optional feed and catch modules and a fitting schedule. Use the separate [actual-size base template](docs/base.pdf) for the M1 cheek holes.

```sh
.cad-env/bin/python -m pip install -r cad/requirements-drawings.txt
.cad-env/bin/python cad/drawings.py
.cad-env/bin/python cad/assisted_drawings.py --project
```

The generator projects the solids with hidden lines removed. Check all dimension labels after changing the design. The printed dimensions and assembly notes are maintained separately from the projected lines.
