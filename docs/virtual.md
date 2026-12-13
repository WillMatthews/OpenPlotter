# Rehearse a plot through the sender

The virtual machine runs the SVG loader, path planner, G-code generator and actual `Controller.send` loop. A Python model answers over an in-memory byte stream. It needs no board, opens no sockets and runs on a simulated clock.

After [installing the host package](../host/README.md), run from the project root

```sh
.venv/bin/python -m openplotter.virtual examples/two-pens.svg
.venv/bin/python -m openplotter.virtual examples/two-pens.svg --actual-size --capacity 1
.venv/bin/python -m openplotter.virtual examples/two-pens.svg --fault alarm --fault-at 8
```

The first command reports each colour separately, including elapsed virtual time, block count and final machine coordinates. The second changes both the scale and the planner capacity. Capacity 1 forces a stop at the end of every segment. The third deliberately fails before line 8 of the first colour. Also try `error`, `reset`, `disconnect` and `timeout`. Faults count G-code lines starting at 1. A status query does not advance that counter. A missing acknowledgement must never cause a line to be replayed.

## Inspect individual moves

```python
from openplotter.calibration import pattern
from openplotter.job import program
from openplotter.virtual import run

commands, _, _ = program(pattern(frame_only=True))
result = run(commands, capacity=15, chunk=1)
print(result.seconds, result.position, result.peak_depth, result.stalls)
for move in result.moves:
    print(move.start, move.at(move.seconds / 2), move.end, move.drawing)
```

Each move uses XYZ machine coordinates in mm. Times for `move.at(t)` are local seconds from that move's start. The model includes pen lifts and stationary dwells. A stationary drawing move is pen contact at a point. Speeds `entry`, `peak` and `exit` are in mm/s. The `status` list records the actual simulated replies to `?`. A planner wait counted in `stalls` means the sender waited for a slot, which is normal flow control.

## Model boundary

- The model accepts only OpenPlotter’s metric header, absolute machine-coordinate linear moves with explicit feed, dwell and optional M2. Every run begins at X2 Y0 Z4 and must return to that position. The [commissioning profile](../firmware/config.yaml) supplies the reference assumptions. X runs from 2 to 262, Y from 0 to 195 and Z from 0 to 4. The model hardcodes these offsets, 40 mm/s per-axis speed limits and 250, 200 and 500 mm/s² acceleration limits. Recheck them if changing the profile.
- The queue has 15 usable slots by default. The model estimates junction speeds with 0.01 mm deviation, caps them to allow braking to a stop at the queued tail, and uses trapezoidal or triangular speed along each straight segment. Compare FluidNC's [planner](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/Planner.cpp) and [dwell synchronisation](https://github.com/bdring/FluidNC/blob/166deb85f01554be0a7fe7994489117870aaa2e3/FluidNC/src/MotionControl.cpp#L320-L327).
- A full planner delays the next acknowledgement until a slot is available. Dwell drains the queue before its timer starts. The host may request intermediate status reports as normal. Replies arrive in chunks of at most nine bytes by default. The clock assumes zero transmission time and no operator delay.
- This model does not run the firmware binary, quantise to motor steps, model servo lag or calculate sheet traction and ink behaviour. A successful run verifies the software interaction under these assumptions. Use [physical calibration](calibration.md) for acceptance and [batch rehearsal](../host/BATCH.md) for the separate sheet-handling sequence.
