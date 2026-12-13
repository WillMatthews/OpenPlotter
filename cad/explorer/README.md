# Explore the machines in 3D

Save either HTML file and open it locally in a modern browser with WebGL 2 and gzip decompression. There is no server, controller or library download. If a link displays source, save the linked file as HTML.

## [Rail 350 with lever and screen · 2 MB](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/explorer/rail.html)

[![Rail 350 loading pose with the fork against the sheet](rail.png)](rail.html)

**Pick a part** to find its bed and object number in the [printed kit](../fitted/). Dimensions are the installed axis-aligned bounds along X, Y and Z. A tilted part can have different stock dimensions. Use the [nine bed maps](../printset/fitted.pdf) to identify it. The loose hex coupon does not appear in the assembly. The cut-panel kit uses different bed numbers.

* **Load** shows the grip open with the alignment fork in place. **Grip** shows the fork removed and both wheels lowered. Remove the keys before motion. Optional clip-on guides are omitted.
* **Plot** shows the pen down. Hide Shell and Glazing to follow the cable. Move the section slider to see the paper plane beside a grit wheel.
* **Service** shows the pen parked. Use the service slider to follow the front and timber out 40 mm, remove them, then withdraw the controller 160 mm. Follow the isolation and disconnection steps in the [assembly book](../fitted/assembly.pdf).

## [Assisted pocket with 19 installed PCBs · 10 MB](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/cad/explorer/pocket.html)

[![Installed Motion board and the selected ESP32 module](motion.png)](pocket.html)

Use **Whole** for the feeder and receiver, **Paper** to hide the shell, **Base** for the controller layout and **PCBs** to see sensor positions. Board finder frames one of 19 boards at its installed orientation. Choose a component to read its reference, part number and LCSC code. Try Motion U1 or Transport D1. The [copper viewer](../../electronics/viewer/) follows connections and the [drawing book](../../electronics/boards.pdf) shows layers. The Pico module and its pins are separate from the 277 assembly placements.

## Controls and limits

Drag to turn, Shift-drag to pan and scroll to zoom. Use the buttons on a touch screen or focus the canvas and use the arrow and plus/minus keys. **Isolate** frames the selected part. **Show all** returns to the assembly. Separation moves entire groups schematically. The section plane clips faces and leaves openings uncapped. Cut faces, hidden wiring, fixture clearances and screw access need checking against the original solids.

The Rail file contains four distinct CAD states. The assisted file reads the [installed STEP](../../electronics/installed/) in one drawing pose. The off-white walls, tinted covers and fabric are illustrative. Meshes use 0.01 mm coordinate increments on Rail and 0.02 mm on the larger machine. Both omit engineering detail. Use the STEP files and written dimensions for fabrication.

## Build from source

From the root with the CAD environment and the current installed STEP archive, run

```sh
export PYTHONPATH=cad
python -m explorer.build
python electronics/installed/meshes.py /tmp/plotter-mesh.jsonl
python -m explorer.pocket /tmp/plotter-mesh.jsonl
python checks/run.py --strict cad/explorer
```

The [KiCad library licence and design exception](https://www.kicad.org/libraries/license/) apply to library geometry. See the [electronics source notes](../../electronics/) for approximated components.
