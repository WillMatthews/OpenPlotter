# First bench test · compare two grit wheels

[Get the hand jig and test kit](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/docs/first-test/first-test.zip) · [Four-page A4 guide](bench.pdf) · [Parts and assembly](../jig.md) · [Offline calculator](https://raw.githubusercontent.com/WillMatthews/OpenPlotter/main/docs/first-test/wheels.html)

[![Two sample wheels differ by 0.092 mm over a simulated 180 mm stroke, with a reading interval that crosses 0.10 mm](demo.png)](wheels.html)

**Print just the bearing coupon first.** The ZIP contains the coupon STL, 13-piece jig plate, two STEP files, parts worksheet, illustrated guide, paper log and calculator. The plate uses a 22.1 mm seat. Test a real bearing before using it. A comparison slice with the [trial settings](../../cad/printset/trial.ini) estimated 115.56 g with support and 10 h 37 min for the jig alone. Allow £2.31 at £20/kg plus the coupon, failures and electricity. Set up the slicer for your printer.

The £47.94 worksheet uses **one** test core and two end collars. For a pair keep both end collars plain and add one more £1.30 core, taking the trial parts to **£49.24** before delivery. The fourth collar is already in the full Rail budget. Trial both cores under the same upper roller. Check available stock, fasteners, spring travel and actual dimensions against the [shopping notes](../grit-sourcing.md).

## Read the result

1. Follow the [assembly steps](../jig.md). Use fresh 15 mm wide strips. Start with ten indexed single turns per wheel. Record forward distances and signed return errors on page 4. Stop for a shifted witness line, dents, debris or seam lift.
2. Make a second record with a 297 mm long strip and three turns per reading. Save wheels.html and open locally. Enter the full forward distances. Include reference, index and marking errors in the measurement bound. If each of two marks has ±0.02 mm uncertainty, allow at least ±0.04 mm on the distance. Blank means unknown.
3. Save the CSV before closing. The browser has no autosave. Keep the paper sheet for the individual signed returns. Copy the summary into [issue 5](https://github.com/WillMatthews/OpenPlotter/issues/5) with the pocket size, force, runout and marks. The calculator never posts anything.
4. Moving either core requires exposing the locking screw. **Replace that wrap and repeat the comparison.** Fit the final pair at X ±143, wrap in place, then measure both tracks together. Verify [crown height](../crown.md) and do the [full-width return trial](../measurements.md). No result from this fixture qualifies a finished assembly.

For mean travels L and R, estimate the absolute free differential as `180 × |L − R| / ((L + R) / 2)`. With the same absolute bound u on each mean, opposite signed errors change the numerator's distance by up to 2u while keeping the denominator fixed. These opposite extremes bound the ratio for positive distances. The lower bound stops at zero. The interval ignores future slip, wear and variability beyond the observed means.

**Example.** 156.45 and 156.53 mm give 0.092 mm over 180 mm. At ±0.01 mm on each reading, the interval is 0.069–0.115 mm. It crosses the illustrative [0.10 mm wheel allocation](../registration-practice.md). Improve the measurement before deciding. Repeat warm and look at scatter as well as means.

Build the guide in the CAD environment with `PYTHONPATH=cad python docs/first-test/book.py`. Run `python docs/first-test/pack.py` and `python checks/run.py --strict docs/first-test`. The browser arithmetic test uses Node.js.
