# Try a pen and paper together before stacking pages

[Print the three A4 cards](card.pdf) · [Download the fictional example report](example.html) · [Optional plot pattern](../../examples/pen-20.svg)

![Press and slide tests on separate wet patches, with nine spaces for paired trials](card.png)

**Use the full proof once, then repeat just its last wet patch.** Record the response of the actual pen, the earliest contact tested, and the time taken to handle the pages. A pen that writes well can still stain the next sheet. A dry sheet can still carry a roller mark from the middle of the plot.

The logbook runs locally using standard Python 3.11 or later. It accepts incomplete observations, writes an offline HTML report and saves the inputs and calculations in JSON. It cannot approve a pen, control the machine or change the [batch manifest](../BATCH.md). The [example](example.html) is entirely generated and deliberately stops on faults. No pen or stock has been physically qualified.

## Begin one comparison

Run from the checkout root. Use a new directory for one combination of **pen, ink, stock lot and face, mounting, speed, environment and artwork**.

```sh
python3 host/ink/trial.py new plots/ink-01 --speed 20
# Fill in the CSV files at the bench. A blank observation stays unknown.
python3 host/ink/trial.py report plots/ink-01
```

Open `plots/ink-01/report/report.html` in a browser. Expand **Inspect the inputs** to check transcription. Use `report.json` for detailed times, decisions and SHA-256 digests of the input files. Keep the original CSVs and photos with each report. A later reading needs a new destination, for example `--out plots/ink-01/review-02`. The tool refuses to overwrite a directory. A successful command means the files were written. The decision is inside the report.

To prepare offline proof files in the same step, use the [installed host environment](../README.md) instead. This example is a separate run.

```sh
.venv/bin/python host/ink/trial.py new plots/ink-02 --speed 20 --ages 15 30 60 --proof
```

- `proof/pen-20.nc` is the existing [six-panel proof](../../docs/pen-trial.md). Use the full sheet for starts, curves, hatching, reversals and in-plot wet drag. Its separate `pen-results.csv` is optional. The logbook reads only the files directly under the trial directory.
- `proof/wet-20.nc` uses exactly the last two panel 06 paths, in their original direction and location. Both files use the existing [planner](../openplotter/job.py) and [virtual controller](../openplotter/virtual.py). At 20 mm/s their simulated times were **643.4 s and 25.5 s**, respectively. The short version draws 206 mm of ink. It does not reproduce nib wear or evaporation during a long drawing.
- Use the matching SVGs for inspection only. Keep worksheet PDFs away from the feed path. Follow the [commissioning](../../firmware/README.md), [holder](../../docs/pens.md) and [single-sheet proof](../../docs/pen-trial.md) procedures before any physical run. Verify each path without a pen first. The short job parks about 250 mm from its final stroke, so even 40 mm/s travel alone takes over six seconds. Skip any delay shorter than safe access allows.

Enter observations with a spreadsheet or text editor. Keep comma separators, decimal points, UTF-8, original headers, row order and fixed keys. Enter **yes for a fault**, **no for an inspected absence**, or leave an unknown cell empty. Use a different physical label for every proof, coupon and output page. Store photos or scans under these labels, including backs and witnesses. Labels alone cannot verify a physical sample. Leave `plan.json` as generated.

## 1. Measure the pen at the three stations

Fill the value column of `setup.csv` from card 1. Record the pen SKU, nib size, ink age, paper and face, weight in gsm, holder and height, artwork ID, date and conditions including humidity if known. Add measured tip force to `holder` if available. The [tared scale method](../../docs/pen-trial.md) separates pen pressure from wheel preload. `full_proof` identifies the retained six-panel sheet.

Measure before changing delay settings. The planner includes an 80 ms dwell **after** each Z move. That dwell is only one part of the time available for the nib to move. Observe the physical motion and first XY movement together.

1. Secure a phone or camera with a side view of the tip and a scale at the same depth. Keep clear of the carriage. Use a fixed original capture rate with enough temporal resolution to see both events. At 120 frames/s one frame spans 8.33 ms. Reject dropped frames, variable-rate clips without reliable timestamps, perspective errors and obscured events. Log `fps` and the conservative positive measurement errors `gap_error_mm` and `clock_error_s`. The latter includes stopwatch reaction and uncertainty in identifying first contact.
2. At left, centre and right, observe several strokes from the full proof. For each site record the slowest settling and clearing, the earliest subsequent movements, and the smallest raised gap. Keep clip IDs and timecodes in `head.csv`. Subtract frame numbers using each event's own start. A conservative envelope may use several cycles.
3. Count `settled_f` and `draw_f` from first visible descent to stable contact and first drawing movement respectively. Count `clear_f` and `travel_f` from first visible rise to durable clearance and first travel movement. If XY starts before the visible pen motion, enter zero for that XY interval and inspect the failure. Record the minimum raised gap over the actual moving stock. Leave a measurement blank if unobservable.
4. The report computes each lag in milliseconds as 1000 × frames / fps. The margins subtract the corresponding lag and **two frame intervals** from time to XY. Zero or negative margin requires investigation. Verify the actual stationary 4 mm clearance target in [pens.md](../../docs/pens.md), subtracting the gap error. The provisional [FS90 geometry](../../docs/pen-drive.md) gives 3.92 mm nominal, so this screen can identify a shortfall even with a mechanically functioning lift. Check travel and binding separately before any adjustment. Avoid driving the linkage against a stop.
5. Count missed or late starts and travel tails out of the 48 short lines. Fill `wet_drag` for in-plot ink pickup at panel 06, `bleed` for penetration, `roller_ink` for contamination of either wheel track or a following blank, `poor_detail` for unacceptable rays, circles, hatches or reversals and `binding` for a sticking holder. Keep a [calibration proof](../../docs/calibration.md) for geometric diagnosis. A drying interval cannot repair these faults.

## 2. Test first contact twice

Use `contacts.csv` and card 2. Each nominal age has three independent pairs. Start with one pair per promising interval if paper is scarce. Complete all three at a candidate interval. Longer trials already started need to be accounted for too. An untouched row needs only its existing target and repeat numbers.

- Prepare **two new plots per pair** on the intended stock, including the final crossing. Label each patch and witness separately. Time each age in seconds from the end of the last stroke to first physical touch. Wait for a raised, parked pen and Idle before handling anything. Move the trial to a low flat bench. Never blot the same ink twice.
- **Press.** Lay the clean underside of the next sheet onto the patch, with eight additional blanks above it. Use matching, full-size stock, aligned without hand pressure. Hold for 60 s and lift straight up. Record the actual age, any mirrored ink in `offset` and adhesion or fibre pickup in `stuck`. This load represents nine pages on one in a horizontal pile. At 80 gsm their total mass is about 44.9 g. It cannot reproduce local contact pressure in a hanging pocket.
- **Slide.** Use another fresh patch and witness under the same load. At first contact slide the upper stack once by 20 mm in the expected direction of seating, over about one second. Lift vertically. Record any copied ink, sticking or smear on either surface in `smear`. Use the printed 20 mm check on the card for a stroke guide. Repeat after any load, direction, lining or stock change.
- Any observed fault, unresolved age, or actual age outside the nominal interval by more than the larger of 2 s and 10% excludes that group. For a group of three fully observed pairs without faults, round **up** the largest actual age plus clock error to whole seconds, never below the nominal target. A later attempted group with failures or missing data blocks a shorter candidate. Earlier unresolved groups must have observed timings distinctly below it. There is no interpolation or automatic reversal of a failed test.

For a clean 30 s group with latest contact at 30.2 s and 0.5 s error, the next **supervised** comparison is at least 31 s from parked Idle. Do not subtract the return-to-park time. Check that actual waits minus clock error meet the proposed time. A longer wait may cause a dry restart at the nib. Test that explicitly. Retain any longer delay already in use until new evidence justifies a change.

## 3. Observe actual pages

Use `pages.csv` and card 3 only after resolving the head and contact checks. Begin with single-sheet manual loading, then two sheets and finally ten identical pages of the densest intended artwork under supervision. Use a separate run for changed conditions. Verify the [fabric pocket](../../docs/fabric.md) and [dry seating tests](../../docs/pocket-sensors.md) separately. Keep the test under observation and stop on a fault. Do not resume in the same sequence after a jam or unrecorded intervention.

| Field | Record seconds for |
|---|---|
| `feed_s` | Start of loading through successful registration, including normal manual handling |
| `plot_s` | Plot start through raised, parked Idle |
| `dry_s` | From that Idle to start of removal or ejection |
| `eject_s` | Start of removal to confirmed seating |
| `service_s` | Extra hands-on time outside those phases, such as uncapping, cleaning, retrieval or restarting. Enter 0 if none. |
| `idle_tip_s` | Longest continuous exposed interval without ink flow preceding this page's restart. This overlaps other times and is excluded from the sum. |

Include extra elapsed time once, even when servicing a pen during a wait. Inspect the first restart for a skip, both surfaces for transfer, smearing, wheel or fabric marks, sticking and any feed fault. Check each previous sheet against the next underside, and test the last with a fresh clean witness. Assign each fault to the affected page, keep its pair ID in the evidence and leave unknown checks blank. A verified seat alone says nothing about ink.

The report sums complete five-phase timings, including rejects. The serial attempt rate is 3600 divided by mean total seconds. For each dry-time scenario it replaces only the wait in that mean. Increasing a 15 s wait to 60 s adds **7.5 minutes over ten pages** if other phases remain constant. More frequent service or restarting can reduce throughput further. Compare the longest exposed interval with actual first marks. Neither a ten-page record nor the projected attempts per hour demonstrates pen life, successful throughput or unattended operation.

## Why these checks matter

- **Start light.** [Sakura's FAQ](https://www.sakuraofamerica.com/faqs/) describes the low pressure required by Microns and the importance of sealing gel tips between uses. Check free movement before increasing load. [AxiDraw users' pen notes](https://wiki.evilmadscientist.com/Pens_for_AxiDraw) describe texture-dependent gel skips. Compare one pass on two surfaces before adding another wet pass. Recheck the complete uncapped barrel and nose against [OpenPlotter's envelope](../../docs/pens.md). An AxiDraw recommendation does not establish fit here.
- **Test lift lag with the real pen.** In [Felipe OG's plotter trials](https://blog.felipeog.com.br/en/blog/pen-plotter/primeiros-testes/), a 100 ms pause around lift movements reduced stray lines and some returned at 75 ms. His setup and paper changed. These observations motivate filming the tip rather than copying either number.
- **Observe the back and wheel tracks.** A [vinyl-cutter plotter owner](https://www.reddit.com/r/PlotterArt/comments/1j2e1o2/why_dont_more_people_use_vinyl_cutters_as_pen/) reported upper rollers carrying ink back onto the work. Repeating marks at regular spacing call for inspection of rotating parts. A mirrored wet patch points to page contact. These patterns suggest where to look first.
- **Separate paper quality from dry time.** [Mountain of Ink's handwritten comparison](https://mountainofink.com/blog/copy-paper-conundrum) found both 5 s and 40 s dry times on different papers, with different bleed behaviour. Those results do not predict a plotted hatch. Begin with flat 80 gsm stock. Test heavier paper with manual loading and separately recheck [turn and separator limits](../../docs/feed-physics.md). See [more community examples](../../docs/community.md).

## Reproduce the checks

```sh
python3 -m unittest discover -s host/ink
.venv/bin/python -m unittest discover -s host/ink
python3 host/ink/example.py
.sim-env/bin/python host/ink/card.py
pdftoppm -png -scale-to 1250 -f 2 -singlefile host/ink/card.pdf host/ink/card
```

The first suite skips plot export when the host is absent. The second exercises virtual return to park. The last three commands rebuild the blocked example, printable cards and preview. ReportLab is part of the full simulation environment, and Poppler is needed only to regenerate the PNG.
