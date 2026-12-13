# Choose a pen, speed and drying delay

[Print the three-page ink and stock trial and record transfer after stacking](../host/ink/)

Use one manually registered A4 sheet per speed. Keep the pen, ink, paper face, mounting height and downforce fixed across the set. Start with a fine black pen and fresh 80 gsm copy paper. Repeat on the stock you plan to use. The [community notes](community.md) explain why results can change with the drawing and paper.

![A4 trial at 20 mm/s](../examples/pen-20.svg)

## Generate a set offline

After [installing the host](../host/README.md), run from the repository root

```sh
.venv/bin/python -m openplotter.pen_trial --speeds 10 20 30 --out plots/pen-trial-01
```

Pick distinct whole speeds from 1 to 40 mm/s. Each sheet carries its requested speed. The generator uses the host's G-code planner and [virtual controller](virtual.md) without contacting hardware. It saves a matching SVG preview and standalone `.nc` file per speed plus a shared `pen-results.csv`. Choose a fresh directory for each repeat.

**Use the generated .nc file for the trial.** Loading the SVG through the regular plot command can change the scale, path order, stroke direction and feed. Pen-up moves and lift commands stay at 40 mm/s with 80 ms settling after each lift or lower. Short lines may never reach the requested drawing speed. Simulation checks the command sequence and estimates time. Only a real sheet can show ink flow and transfer.

## Set up a physical comparison

1. Finish [controller checkout](../firmware/README.md) and [calibration](calibration.md) first. Use the same registration and landscape orientation. Confirm Idle and machine position X2 Y0 Z4 before each file. The files use absolute G53 coordinates within X2–262 and Y0–195 mm, with Z4 up and Z0 down. Check clearance with the pen removed through FluidNC's local file interface first.
2. Record the pen model, nib size, ink, paper weight and side. Measure static tip force if possible. On a stationary bench fixture, place a tared scale with a paper scrap at the normal paper plane. Keep the holder at its installed height and lower the pen into its normal floating position. Check that it can still move upwards freely. Repeat three times and record the median reading in gram-force under `force_gf`. Leave it blank if unmeasured and record the mounting height in your notes. Roller pressure is a separate setting.
3. Verify ink flow on a scrap. Run one sheet at a time under supervision. Note the time of the final stroke in panel 06. Wait for park and Idle before handling the sheet. Stop the test if the nib digs in or paper buckles. Check the back of each sheet for indentations and bleed-through.

## Read the sheet

| Mark | What to inspect |
| --- | --- |
| Two 250 mm lines | Compare left-to-right with right-to-left. Look for fading along a long run and changes in width. |
| 01 Direction | The left rays run outwards and the right rays inwards. Record which directions skip, scratch or feather. |
| 02 Curves | Circles alternate direction at diameters 2, 4, 8, 16, 24, 32, 40 and 48 mm. Look for gaps at closure and flattening. |
| 03 Starts | Count missing or late starts and trailing marks separately out of 48 strokes of 3 mm. The first row runs to the right and subsequent rows alternate. |
| 04 Hatch | Compare 16 mm squares at 2, 1 and 0.5 mm spacing. Record the first pitch where lines merge or the surface breaks down. |
| 05 Reversal | The two continuous paths reverse X then Y over 24 mm runs. Look for rounded corners, extra ink and unequal ends. If defects recur across pens, recheck tracking. |
| 06 Wet test | The last stroke crosses a fresh dense patch, then exits to the right. Compare the exit with the isolated reference line on the left. Record dragged ink under `wet_drag`. |

## Test contact with the next sheet

Use a clean scrap of the same stock to represent the underside of the next sheet. After a measured delay from the final stroke, lay it over the wet patch under a consistent stack load for a fixed interval, for example 10 seconds. Lift straight up and inspect both faces. Record the **actual delay** in `dry_s` and any offset ink in `transfer`. For a separate smudge test, slide a fresh scrap once across a new patch at the same delay and add the result to `wet_drag`. Keep contact time, load and slide distance in the notes.

Try 5, 15, 30 and 60 seconds as practical starting points on fresh repeats. Skip any delay shorter than safe access allows. Continue longer if ink still transfers. Never reuse a blotted patch for a later test. Check the back and roller tracks too. A longer wait after plotting cannot cure a mark left during feed reversal.

## Keep the evidence

Fill in the CSV beside each proof. The generator supplies file stem, requested speed, pen-down distance in mm and simulated seconds. Add a photo or scan with the same stem and retain the directory with a date and paper identifier. Keep separate rows for repeats. Mark `verdict` as pass, fail or retest and record why. Reverse the order of speeds on a second set to check for a pen running dry.

Choose the fastest setting that repeatedly passes the details your artwork needs. Verify the proposed stack delay with your densest real drawing and a fresh sheet on top before batch trials. The CSV is a record only. No feeds or batch settings are changed automatically.
