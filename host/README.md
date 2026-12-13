# Plot an SVG

[Open Studio](studio/) to preview drawings, rehearse a batch and download a manual plot pack in your browser. The terminal workflow below also supports a commissioned single-sheet machine.

Use Python 3.12 on Linux or macOS. From the repository root run

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -e ./host
.venv/bin/plot examples/two-pens.svg --layer all --preview
.venv/bin/plot examples/two-pens.svg --actual-size
.venv/bin/python -m unittest discover -s host/tests
```

Inspect `plots/two-pens.png` and the numbered .nc files. Reusing a name replaces earlier outputs. Preview writes only a PNG. The console reports pen-down distance and a time estimate per colour, excluding acceleration, setup, pen changes and network latency. The sample has a 90 × 50 mm outline at actual size.

Use stroked paths. Convert text to outlines first. Fills, raster images, masks and paint order are outside this workflow. vpype flattens paths, groups by stroke, scales the whole drawing, merges within 0.02 mm and sorts within each colour. Fit mode centres the geometry in 260 × 195 mm. Actual size centres without scaling and rejects oversized geometry. Layer numbers start at 1. Selecting one retains the common scale and origin. Verify the preview against the source. Small drawings are resampled at their fitted scale before simplification with a 0.005 mm tolerance.

A small Python emitter replaces the separate vpype-gcode plugin so limits, preview and the interactive sender use the same coordinates. The controller profile uses absolute G53 machine coordinates in mm. X2 to X262 leaves 2 mm for switch pull-off. Y0 is at the front of the drawing and increasing Y feeds the sheet towards you. SVG top maps to machine Y195. Z4 lifts and Z0 lowers. The preview assumes 12 mm rear and 3 mm front margins (pen line 9 mm in front of the nip, rear edge initially 198 behind it). Confirm mechanical clearances on a dry run.

## Streaming after commissioning

Only try `plot examples/two-pens.svg --send HOST` after checking the controller profile, securing the machine, commissioning all axes, homing and registering a sheet. The sender checks for Idle and machine position 2,0,4 before starting, after each pen prompt and at the end of every layer. Select metric MPos reporting and leave automatic status streaming off on this connection. A WPos report cannot verify the park position. The unencrypted FluidNC TCP service on port 23 is for a trusted local network. Use one sender. The CLI waits for each acknowledgement and waits for Idle after the final dwell. A dropped connection or error ends the job. Check the machine directly, as buffered moves may still execute.

Confirm each pen at the terminal. Each layer raises the pen and returns to the same origin. Type `pause` and press Enter to request a hold at the next command boundary. The prompt waits for Hold:0, meaning motion has stopped. Press Enter at the prompt to resume. Ctrl-C requests an immediate hold and offers a soft reset to discard the queue. Re-home after reset. A hold can leave the pen down. Never rely on network control for an emergency stop. Standalone files end with M2. The CLI leaves the sheet registered for inspection or additional layers. Automatic load, ejection and panel input remain bench work.


### Why a move can take time to acknowledge

FluidNC [waits for buffered motion before a dwell](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/MotionControl.cpp#L320-L327). A 325 mm diagonal takes at least 16.25 seconds at the 20 mm/s drawing feed. During a slow acknowledgement the sender queries status after five seconds of silence. It stops if that query gets no reply within five more seconds or if the original command remains unacknowledged for five minutes. It never resends a move. This assumes the commissioning feed rates and default planner size. Slower feeds or a larger planner may need a longer timeout.
