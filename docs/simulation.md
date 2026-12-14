# Rehearse a batch without hardware

[Check wheel coverage over the full plot](../sim/sheet_fit/) · The replay now reports signed side, rear and ink margins. Check the minimum even if the simulated queue completed.

[Download the self-contained replay](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/docs/replay.html) and open the saved HTML file locally. If the browser shows source, save the link as `replay.html`. It needs no server or controller. [JSON summary](gallery.json) · [Drawing](../examples/landfall.svg) · [Queue](../examples/gallery.json)

[![Replay showing the landscape, moving paper and thermal estimates](replay.png)](replay.html)

Press **Play** to follow the nib and the two rollers on the sheet. Scrub backwards to inspect a move or jump between copies. The left pane shows a sheet-fixed view. The black squares mark the roller line. Coordinates below the drawing are commanded machine X and Y with simulated pen height. The orange dot follows estimated ink position. The chart follows both mounts, the hotter driver and upper air. Use the fault selector below it to see when a separate injected failure held the queue and how many sheets were confirmed.

## What ran

Two copies of **Landfall**, a one-pen test drawing with 16.79 m of inked line, 11,013 motion and dwell blocks and 100,091 mechanical samples per page. The linked run estimates 1,958.78 s including 15 s drying per page. That drying interval is an assumption. A separate [native FluidNC run](firmware-sim.md) accepted all 11,016 command lines at original size and returned to park. No physical page was fed.

The example deliberately shows a potential problem. Its assumed 5 ppm one-way creep fails a separate 72 m tracking exercise even though both pages complete in the model. A successful software run cannot prove paper grip or pen accuracy.

## Reproduce locally

[Run the regression suites](../checks/) to check the host, firmware models, electronics, mechanics and simulations together.

Use Python 3.12 from the project root. The combined environment is for simulation and verification. The ordinary SVG tools still need only the [host dependencies](../host/README.md).

```sh
python3.12 -m venv .sim-env
.sim-env/bin/python -m pip install -r sim/requirements-full.txt
export PYTHONPATH=cad
.sim-env/bin/python -m sim.run examples/gallery.json --receiver pocket --out plots/gallery
.sim-env/bin/python -m sim.run --full
.sim-env/bin/python -m sim.run --case slow_lift --ambient 30 --current 0.5 --out plots/delay
```

The short default queue is [three simple drawings](../examples/batch.json). Supply your own [single-colour queue](../host/BATCH.md) for one to ten sheets. Output files are `results.json` and `replay.html` in the named directory, default `plots/simulation`. Reusing the directory replaces those files. The first generation of a complex job can take a minute because it exercises 27 failure paths with the pocket or 22 with the tray in addition to the clean run.

- [Runner](../sim/run.py) checks sheet counts, replay and thermal time agreement. It consumes the [CAD transport plan](transport.md) through [host replay](../host/BATCH.md#replay-cad-transport-with-the-actual-drawings), including every registration and release confirmation. It separately requires a hold for each of 22 pocket or 17 tray failures and 5 interrupted streams, on page two if possible.
- [Mechanics](mechanics.md) uses the same drawing and planner to calculate sheet-relative motion, losses, slew and grip. Definitions of `reference`, `trial`, `direct`, `mismatch`, `loose`, `slow_lift` and `weak_grip` are in [the model](../sim/mechanics.py). The replay uses a reduced trace. The metrics use the full samples. The sheet model does not feed slip back into the controller. An overdrawn grip budget invalidates the predicted path.
- [Thermal model](thermal.md) integrates each confirmed phase from room temperature. Motion fractions come from the duration of actual virtual blocks on each axis per drawing. Other heat sources use assumed duties. The trace uses the clear-inlet enclosure case. Current changes the heat calculation only. Neither torque availability nor loss of motor steps is inferred from current.
- `--full` adds **independent reference studies** for the [guide](feed-physics.md), [wing span](sag.md), [hanging option](basket.md), shaft, calibration and two-hour thermal cases. They retain their own parameters. Only the linked queue uses the selected case, current and room temperature. The published replay follows the fabric receiver with ring pickup. Use `--receiver wings` for the original rigid tray.

## Regression checks

Run these in the combined environment with `PYTHONPATH=cad`.

```sh
.sim-env/bin/python -m unittest discover -s tests
.sim-env/bin/python -m unittest discover -s host/tests
.sim-env/bin/python -m unittest discover -s cad
.sim-env/bin/python -m unittest discover -s sim
.sim-env/bin/python cad/verify.py
.sim-env/bin/python cad/sweep.py
.sim-env/bin/python cad/drop_sweep.py
```

For the paired 20,480-case experiment see [tolerance analysis](mechanics.md). For a test against upstream C++ code use the separate [native build](firmware-sim.md). Hardware commissioning, sensors, timing and ink behaviour still require the bench tests in each guide.
