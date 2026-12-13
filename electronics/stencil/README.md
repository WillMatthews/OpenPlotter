# Paste and drill review

![Actual solder apertures and drilled holes under the three bulk capacitors and regulator before and after rerouting](clearance.svg)

**Use Motion A3 for review. Discard earlier Motion fabrication downloads.** Revision A1 left 13 via holes overlapping the paste at C8, C16 and C26. One more touched U4. Exposed holes can draw solder away from the joint. A2 moved the vias into the masked gaps. A3 retains those corrections and moves two other capacitors for [shorter, dedicated returns](../copper/). Use matching A3 placement data. Transport is now A2. Seven designs remain A1.

[Motion fabrication files](../motion/fab/) · [Per-board clearances](clearances.csv) · [Current drawing book](../boards.pdf) · [Independent copper and drill readback](../tools/check_fab.py)

## What the plot files show

For one of each design, the [reader](audit.py) checks all **625 top paste openings**, **806 top mask openings** and **511 drilled holes** directly in the nine ZIP archives. It rebuilds the flash shapes, checks paste against the mask apertures of the same component, measures the closest gaps and flags overlapping holes. The test also screens small drills up to 0.30 mm against mask openings. The diagram uses the current paste artwork and earlier A1 drill coordinates for comparison.

| Check | Closest feature | Result |
|---|---|---:|
| Mask web between openings | Motion U2 | 0.20 mm |
| Stencil web | Transport U3 | 0.24 mm |
| Hole edge to paste | Motion U1 ground pad array | 0.10 mm |
| Paste area divided by aperture wall area at an assumed 120 µm foil thickness | Motion U3 terminal | 0.822 |

These are nominal file dimensions. Green mask and 1 oz outer copper are the baseline for the [JLCPCB solder mask capability](https://jlcpcb.com/capabilities/pcb-capabilities). The script uses 0.10 mm as a project review threshold for webs and hole gaps. The [TI QFN application report](https://www.ti.com/lit/an/slua271c/slua271c.pdf#page=11) discusses stencil area ratios and aperture release. We screen at 0.66 using each aperture's area divided by its perimeter times the assumed thickness. The assembly house determines foil, aperture reductions and the actual support process.

**Confirm with the assembler before ordering.** Inspect the ESP32 module array in particular. The 0.30 mm drills rely on tenting between the windows. Ask for review of mask registration and drill tolerances, solder loss, driver exposed-pad coverage and inspection of hidden joints. If the process cannot maintain those lands, revise the pattern or quote a qualified filled and capped process. No stencil, assembly or solder joint has been physically tested.

## Repeat the review

Use the [simulation environment](../../sim/requirements-full.txt) with Shapely 2 and NumPy. From the repository root run

```sh
python -m unittest electronics.stencil.test_audit
python electronics/stencil/audit.py
python electronics/stencil/drawing.py
```

The reader supports the flash-only KiCad 9 output used here with millimetre units, circular, oval, rectangular and rounded rectangular apertures and round decimal Excellon drills. Curves are polygonised with 48 segments per quadrant. It rejects other drawing operations. For an intentional layout change, inspect the results before using `--write` to replace the reference CSV. Continue to check the separate [component and rotation review](../assembly/) and the assembler's actual paste and placement preview.
