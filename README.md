# OpenPlotter

An A4 landscape pen plotter for a shelf. Two grit wheels on one driven shaft move the paper through a front slot. A future carriage moves the pen across the sheet.

![OpenPlotter enclosure design study](docs/openplotter.png)

[Cabinet design, glazing and assembly](docs/enclosure.md) · [Paper drive render](docs/rig.png)

**M1 · Paper drive prototype.** This is a digital fit study. No physical tracking results yet. Start with the [bench notes](docs/bench.md) and [cost worksheet](docs/m1-bom.csv) before ordering parts. The [original brief](Grit-wheel%20A4%20pen%20plotter%20spec.md) describes the full machine.

- [Compare economy and standard builds, upgrade costs and performance](docs/options.md)
- [Assembly STEP](cad/out/rig.step) and [individual STEP and STL parts](cad/out/)
- [Parametric CAD](cad/rig.py) and [Blender scene generator](cad/render.py)
- [Y shuttle generator](firmware/shuttle.py) and [tests](tests/test_shuttle.py)

## Reproduce

From the repository root, using Python 3.12 and Blender 5.0 for the optional images, run

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r cad/requirements.txt
.venv/bin/python cad/rig.py --render
.venv/bin/python cad/verify.py
blender -b --python-exit-code 1 -P cad/render.py
python3 -m unittest discover -s tests
```

Omit `--render` and the Blender command for just STEP and STL. The CAD script checks solid validity and pairwise intersection before export, including samples with the arms raised and an A4 sheet at either limit and halfway through travel. Those checks cover only the geometry shown. The shuttle generator uses just the Python standard library.

## Offline SVG workflow

[Install the plot command](host/README.md) and try `plot examples/two-pens.svg --preview`. The sender is opt-in. Physical commissioning is still required before streaming.

[Controller profile and commissioning](firmware/README.md) covers the proposed MKS DLC32 V2.1 with RC servo and manually registered paper.

## Motion and batch work

The [integrated carriage study](docs/motion.md) uses a conservative **260 × 195 mm** area on A4 to clear the pinch wheels. The original brief's 280 mm width remains a stretch goal. The [batch simulator](host/BATCH.md) rehearses single-ink queues and fault handling without moving hardware.
