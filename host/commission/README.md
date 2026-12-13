# Hand-feed a dry batch into the pocket

**Can one sheet travel both ways, clear the exit and settle on the previous sheets without a crease or a helping hand?** Try this on a restrained bench fixture with all supplies disconnected. Use marked dry A4 blanks. The first trial needs only one sheet.

[Print the seven-page A4 booklet](form.pdf) · [Fictional jam report](examples/faults.html) · [Fictional clean report](examples/clean.html) · [Example CSVs](examples/)

[![Ten positions on the first full-batch worksheet, IDs 5 through 14](form.png)](form.pdf)

The software reads local CSV files and writes HTML and JSON. It has no device interface. A **PASS** applies only to this dry hand-operated sequence. It cannot establish motor traction, electronic detection, print quality, ink drying, automated reliability or safety. The checked-in examples are synthetic. There have been no physical results.

## Start one record

Run from the checkout root with Python 3.11 or later. No package installation is required.

```sh
python3 host/commission/dry.py new plots/dry/run-01
# Fill in setup.csv before the first attempt, then sheets.csv as you go.
python3 host/commission/dry.py report plots/dry/run-01
```

Open `plots/dry/run-01/report/report.html` in a browser. Keep the two CSVs, the paper form, original video, setup photos and `report.json` together. Reports include the input SHA-256 digests. The tool refuses to overwrite a folder. For a second reading of the same evidence use `--out plots/dry/run-01/review-02`.

The [feeder trial](../../docs/feeder.md#checks-and-acceptance) calls for one, then three, then three complete batches of ten. The normal form covers all **34 attempts**. Use page 1 for setup, pages 2–3 for A and B, then pages 4–6 for T01 through T03. For a larger dry comparison add `--tens 10` when creating the folder. Print seven copies of page 7 and transfer the remaining IDs from the CSV. This makes 104 planned sheets. Choose the plan in advance. The [pocket's ten sets of ten actual drawings](../../docs/basket.md#grip-reversal-and-release) remain a separate trial.

## Before moving a sheet

1. Clamp the fixture to a low bench. Keep the output path clear of the floor. Disconnect USB, logic and motor power. Remove the pen. Support the lifts. Use only a fixture with decoupled drives and accessible external hand controls. Do not turn a geared motor backwards by force. If a stage cannot be operated without reaching into a nip, leave it untested. Verify the [exit lift and pinned positions](../../docs/pocket-lift.md) and measure the [loaded pocket](../../docs/fabric.md#acceptance-checks) separately.
2. Use one lot and orientation of flat, dry, preferably long-grain 80 gsm A4, with 297 mm across the machine. Pencil each scheduled ID lightly on the margin. Keep support rods, pressure, paper face, measurement marks and room conditions unchanged. Start each batch with an empty pocket. Keep delivered pages in place until the end of that batch.
3. Put fixed scales in the plane of the sheet at the [left and right registration stations](../../docs/transport.md), X −120 and +120 mm. Mark the nominal registered position with the rear edge at Y +198 mm. Use the same stations each time. Place an external witness scale beside the pocket seam and identify the Z −166 mm drop plane. Use a fixed camera with a known timebase. A temporary transparent side on an independent mock-up can reveal both corners and the pocket floor. Record that change. It cannot validate opaque fabric behaviour. If the bottom is hidden, leave seating unknown.
4. In `setup.csv` keep the field names and order. Enter `bench` as the source, ISO date, operator, revision, stock details, conditions and evidence references. Include control method, alignment, frame rate and how you estimated uncertainty. Enter a **positive error bound** for each edge reading, for the smaller of the two insertion readings, and for each elapsed time. Include the reference, viewing angle, parallax, timing of both endpoints and reading variability. Recheck against known dimensions. A display resolution alone is insufficient. Leave unknown bounds blank.
5. Before any live paper trial, rehearse three **manual decisions** with the mechanism stationary. Present an empty magazine, a visible cue for a blocked path, then a cue for a tail still held. Never deliberately jam the mechanism. Record `held` only if the operator refuses to advance at that stage. Record `continued` and stop the series on an incorrect decision. Retain the observations separately from the sheet statistics.

## One row per planned attempt

An attempt starts at the pickup action, including a pickup that moves no sheet. A second try never replaces the first. The `batch`, `slot` and `id` cells are already filled. Enter seven values for a clean trial and a note only when needed.

| Stage | Record |
|---|---|
| Pick and register | Check the path, receiver space, single pickup and transfer release. Use the same hand-operated sequence each time. Measure the signed advance errors `left_mm` and `right_mm` after the grit arms grip. Positive means advanced too far. A visible skew fails independently. |
| Reverse | With the exit pinned up, make one slow full 195 mm out-and-back stroke. For T01 make two per sheet, giving 20 reversals over ten dry pages. Inspect both leading corners and previous sheets during the return. Finish by advancing to the exit position, rear edge at Y +3 mm. |
| Handoff | Confirm the exit has the page before releasing the grit arms. Advance with the isolated exit roller by hand, using the [tail geometry](../../docs/basket.md#grip-reversal-and-release). Never push the sheet itself through the last part. At release, record `insertion_mm` as the **smaller** leading-corner depth below the mouth seam. |
| Fall | Lift to release using the external control. From the recording take zero at loss of grip. Enter `drop_ms` to first leading-tip passage at the witness plane. Confirm the tail clears and the exit is raised. Enter `seat_ms` from the same zero to the start of final rest on the floor or stack. Check the whole page stays seated for at least another half second. A passing tip cannot prove a seated page. |
| Inspect | Check ID, both faces, creases, torn edges, marks and stack order. Record `found` as the actual delivered ID in that position. Keep the original order when emptying the receiver. Account for the newest sheet being at the accessible face. Verify the sequence again before starting a new batch. |
| Decide | Write `ok` only if every manual check above was completed without a fault or intervention. Check measurements before advancing. Stop at the first defect or uncertain observation. Record the sheet, stage, reason, evidence and any intervention in `note`. |

For frame-counted times use 1,000 × (event frame − release frame) / frames per second, or use the actual presentation timestamps for variable-rate video. These times describe a human-run mechanism. There is no borrowed servo deadline. If the drop and seating order cannot be resolved, the result stays incomplete. Keep the receiver clear and the mechanism supported before inspecting a failure.

### Record every stop

Combine fault words with `+`. For example, `jam+exit+crease` means a jam in the exit with a crease. Preserve any measurements already made.

| Result | Meaning |
|---|---|
| `jam`, `pickup`, `transfer`, `exit` | Jam or failure at the named stage |
| `double`, `skip`, `skew`, `order` | Wrong count, missed pickup, visible skew or wrong delivery order |
| `rub`, `crease`, `tear`, `hang`, `miss`, `early` | Mark, damage, suspended page, missed pocket or premature release |
| `assist`, `other` | Extra push, correction, shifted support or any unlisted fault |
| `excluded` | A started observation proposed for exclusion. Give a reason. Keep all known faults, e.g. `jam+excluded`. |
| `not_run` | No attempt after a stop. Leave readings empty. A blank row remains missing. |

After a problem preserve the original files and start a fresh trial after inspection. Keep all runs under one parent and review them together.

```sh
python3 host/commission/dry.py history plots/dry --out plots/dry-history-01
```

The history command re-reads every record folder beneath the supplied root, including abandoned trials. It fails on half-missing CSV pairs and lists each series separately in `history.html` and `history.json`. It cannot discover deleted directories, unrecorded attempts or files kept elsewhere.

## Read the decision

- The [feeder criterion](../../docs/feeder.md#checks-and-acceptance) gives 0.5 mm for origin. Screen **both** absolute edge errors plus their reading error against 0.5 mm. The [transport model](../../cad/transport.py) uses 0.20 mm differential travel. Apply that as a conservative screen to the edge difference plus twice the edge error at the same observation stations.
- The [pocket study](../../docs/basket.md#how-the-screen-works) requires at least 10 mm insertion. Subtract insertion uncertainty before comparison. The earliest possible drop must follow release. The latest possible drop must precede the earliest possible seat.
- An observed fault, duplicate output, wrong order or measured breach fails the sequence. Crossing a limit only after uncertainty is included leaves it incomplete. Missing checks, unrun positions and exclusions also block a pass. A failed check takes precedence over missing information. Exits are 0 for a completed clean review, 1 for a recorded failure or incomplete review and 2 for invalid input or output. Creating a blank record exits 0.
- The report names every scheduled slot. It counts all attempts, including excluded ones, and labels attempts made after a hold. Individually clean observations after a hold stay in the descriptive counts. They cannot repair the interrupted sequence. Fault counts overlap when a page has several defects. Seat times summarize individually clean pages only.

The [fictional failure case](examples/faults.html) records **16 clean of 18 attempted**, including a proposed exclusion with a jam and crease, one later suspended page and 16 unrun slots. The [fictional clean case](examples/clean.html) has **34 of 34** clean sheets but only **three** clean ten-sheet batches. The one-sided 95% upper bound on a non-clean outcome is 8.4% per sheet and 63.2% per full batch under an independent, constant-rate binomial model. With zero faults the expression is `1 − (0.05)^(1/n)`. For observed faults the calculator inverts the binomial lower tail. Shared paper, repeated handling and early stopping can violate the assumptions. Use the bounds to judge sample size. They cannot guarantee reliability.

Use the [tracking records](../../docs/measurements.md), [pen and ink trial](../ink/), and [unpowered sensor replay](../../firmware/transport_replay/) for their separate measurements. The dry form cannot substitute for any of them.

## Reproduce

```sh
python3 -m unittest discover -s host/commission
# Optional. Use an environment with ReportLab and Poppler for the artwork.
python3 host/commission/form.py
pdftoppm -f 4 -l 4 -singlefile -scale-to 930 -png host/commission/form.pdf host/commission/form
```

[examples.py](examples.py) creates the fictional input folders only when absent. The tests compare both published HTML reports with fresh calculations. Use a new report destination for any new records.
