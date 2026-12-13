# OpenPlotter

[Build the 350 mm hand machine](cad/hand/) · [Buying checklist](docs/hand-order/) · [Try Studio](host/studio/) · [Visual build selector and editable costs](docs/choose/) · [Print packs](cad/printset/) · [Run the offline checks](checks/)

[Build readiness and open tests](docs/readiness.md) · [Interactive PCB viewer](electronics/viewer/) · [PCB drawing book](electronics/boards.pdf) · [KiCad projects and fabrication files](electronics/) · [Complete machine with 19 PCBs](electronics/installed/) · [Wire schedule](electronics/loom/) · [Assembly quote kit](electronics/order/)

A shelf-mounted A4 pen plotter. Two grit wheels on one shaft move the sheet while the pen travels across it. The removable top feeder and catch tray target batches of ten landscape sheets using one pen.

[![OpenPlotter with top feed and the preferred sewn receiver](docs/fabric.png)](docs/fabric.md)

[Fabric receiver](docs/fabric.md) · [A4 sewing pattern](docs/fabric-a4.pdf) · [Flat tray alternative](docs/tray.md)

**Prototype status** — This is a Blender render of the CAD assembly. The hardware has not been built or tested. The SVG workflow runs offline. The single-sheet sender requires a commissioned controller. Batch handling is simulated. Start with the [single-wheel hand jig](docs/jig.md) and [paper drive test](docs/bench.md) before buying the rest of the machine.

[Hand-feed assembly and base templates](cad/manual/) · [Full-width panel DXFs](cad/panels/) · [3MF print packs and bed maps](cad/printset/) · [Assembly drawings · 1–10](docs/assembly.pdf) · [Assisted assembly · 11–16](docs/assisted.pdf) · [Batch STEP](cad/out/batch.step) · [Manual cabinet](docs/openplotter.png) · [Build options](docs/options.md) · [Batch costs](docs/sourcing.md) · [Original brief](Grit-wheel%20A4%20pen%20plotter%20spec.md)

[Ink registration magnifier](sim/ink_view/) · [Interactive batch replay](docs/simulation.md) · [Sample plot](examples/landfall.svg) · [Native FluidNC tests](docs/firmware-sim.md) · [Compare receivers](https://github.com/WillMatthews/OpenPlotter/issues/6)

## Choose the hardware

The [lowest-cost hand-fed study](docs/lean/README.md) uses printed rail supports and sleeve rollers. Allow **£153.71 for parts**, or £147.71 with suitable offcuts, plus at least £23.43 delivery. The electronics and loaded rail need bench trials.

A [lean hand-fed build](docs/lean.md) keeps the glazed cover and rail at **£197.48 in parts** plus £24.53 known delivery. This uses a longer hand-feed rail. For the top loader check the [separate accessory power estimate](docs/aux-power.md).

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

The 418 mm cabinet needs 250 mm of clear shelf depth manually. For the batch version allow **320 mm clear depth and 450 mm clear height**, plus left cable access. The fabric receiver needs **400 mm clear below and 170 mm in front**, plus space for a moving sheet. The flat alternative needs **247 mm of supported projection**. Check a cardboard mock-up before installing the shelf.

The [updated parts comparison](docs/budget/) estimates **£48 for the hand jig, £222 for the glazed rail build and £432 for the assisted fabric pocket**. With the 19 custom boards, the pocket estimates reach £589–£677 with the revised power supply and indicative assembly charges. These partial totals exclude delivery, tools, filament, bare PCB fabrication, additional assembly fees and unresolved hardware. Full automation remains unpriced. The older [calculator](docs/costs.py) covers the wing tray. [Budget decision](https://github.com/WillMatthews/OpenPlotter/issues/4) · [Base worksheet](docs/builds.csv) · [Batch worksheet](docs/batch-bom.csv)

## Try it offline

From the repository root with Python 3.12 run

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -e ./host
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
