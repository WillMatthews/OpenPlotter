# Reconstruct the copper from the manufacturing files

[![Direct top-layer paths from the filter capacitors to the motor drivers](drivers.svg)](drivers.svg)

The two orange paths connect C12 and C22 to pin 8 on the [Motion A3](../motion/) drivers. Green is the return from capacitor pad 2 into exposed pad 29. [Analog Devices §21.3](https://www.analog.com/media/en/technical-documentation/data-sheets/TMC2209_datasheet_rev1.09.pdf#page=81) calls for a dedicated local connection. This drawing comes from the actual top copper and plated drill data in the [job ZIP](../motion/fab/gerbers.zip). The [path check](bypass.py) requires a direct top route without a zone, rejects other ground branches touching the return outside pad 29 and checks the return against drilled holes.

## Results for one of each design

[Per-board results and locations](results.csv) · [Mask, stencil and drill review](../stencil/) · [Offline viewer](../viewer/) · [Nine fabrication packages](../order/)

* Across 22 copper layers, **479 plated barrels** and **32 plain holes**, the reader identified 222 connected groups. Each included at least one marked pad. No group joined conflicting labels and no labelled pad net split between groups. Separately isolated mechanical pads count individually.
* The closest spacing between distinct groups is **0.200 mm** on Motion back copper. The CSV gives one closest pair midpoint per design in millimetres from the lower-left fabrication origin. Gaps within a connected group are outside this test.
* Repeating the connectivity calculation with **25 µm** and **50 µm** removed from each exposed outline in the plane of the board preserved the labelled connections. This erodes both sides of a track, so the larger case removes 0.10 mm of width from a straight trace. This is a geometric stress case. It says nothing about the vendor's process distribution or the remaining conductor's allowable current.

## Method and limits

[Readback](readback.py) handles the specific positive, metric KiCad 9 X2 jobs used here, round holes and linear draws. It combines flashes, strokes and regions geometrically on each layer, subtracts the bores, then connects copper touching the same plated barrel. It compares the resulting physical groups to the Gerber net attributes. It never uses matching net names to create connections. Round shapes are polygonal approximations. An area threshold of 10⁻⁸ mm² associates a feature to a piece and a shared boundary longer than 0.001 mm establishes barrel contact.

This reader is scoped to the supplied jobs. It assumes the generator's rounded-rectangle macros, point format, region construction, fixed drill centres, preserved plating and no mask defects. A consistent error in both the geometry and labels could pass. It does not calculate creepage, impedance, solder bridges, dielectric strength, registration tolerances, current capacity or contact resistance. Review the manufacturer's preview and test the first article before fitting drives.

Use the [simulation environment](../../checks/) from the root. Tests include an artificial drill break, missing plating, a short through a plated hole, an accidental connection to a mounting tab and a pour touching the filter return.

```sh
python -m electronics.copper.report
python -m electronics.copper.bypass
python -m electronics.copper.draw
python checks/run.py --strict electronics/copper
```
