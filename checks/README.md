# Run the offline checks

[13 December verification record and download checksums](2026-12-13.md)

Use Python 3.12 from the repository root. The runner launches a separate interpreter for each area, so CAD, controller and host modules can have different dependencies. Use the same environment as the [batch simulator](../docs/simulation.md).

```sh
python3.12 -m venv .sim-env
.sim-env/bin/python -m pip install -r sim/requirements-full.txt
.sim-env/bin/python checks/run.py --list
.sim-env/bin/python checks/run.py host/tests sim/ink_view cad/square
.sim-env/bin/python checks/run.py
```

For the most complete run, install Node.js, a C compiler, Poppler's pdftoppm and KiCad 9 with Python bindings. Choose a Python interpreter able to import pcbnew and yaml for the top-level tests. Allow the sender tests to bind a local loopback socket. No controller or physical connection is needed.

```sh
.sim-env/bin/python checks/run.py --strict --kicad-python /usr/bin/python3
python3 checks/links.py
```

Strict mode enables the full CAD crown check and treats every skipped test as a failure. A crash or empty suite also fails. Expect several minutes on a laptop. The runner continues after a failed area and lists failures at the end. Use the exact area name from `--list` to re-run a subset. New test folders outside the scanned trees need adding in [run.py](run.py). The link checker tests local inline Markdown destinations against tracked file names, so stage new files before running it. It ignores external links, anchors and fenced examples.

These checks run Python unit and integration tests. They do not regenerate the released geometry, compile all firmware, exercise a live controller or qualify any hardware. Follow the separate instructions for [native FluidNC](../docs/firmware-sim.md), [fabrication checks](../electronics/), [slicer estimates](../cad/printset/) and [bench trials](../docs/readiness.md).
