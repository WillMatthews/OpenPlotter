# Choosing a build

![Economy 20-tooth paper drive and 60-tooth reduction compared at the same angle](hardware/ratios.jpg)

Both designs feed A4 landscape from the front on a common shaft, run over Wi-Fi and take one pen at a time. Use printed parts, stock shafts and cut-to-length profiles. No machined side plates. Keep the left cover removable and attach the pen holder with screws so a later changer can be investigated. No space is promised for a carousel within 420 mm.

**Recommendation** — start with the standard reduction and the economy frame. Use the same 1.8° motors for both axes. Spend the first extra money on a consistent paper grip. A better linear rail cannot fix slip.

| Feature | Economy | Standard |
|---|---|---|
| [Cost worksheet](builds.csv), whole machine | £180.34 | £273.43 |
| Mechanical Y rig alone, included above | £76.34 | £100.41 |
| [Shared parts](../cad/out/) | [Economy STEP](../cad/out/economy.step) | [Standard STEP](../cad/out/rig.step) |
| Y transmission | 20T to 20T, 180 mm loop | 20T to 60T, 220 mm loop |
| Motor centre behind shaft | 67.082 mm | 65.848 mm |
| Y grip | Replaceable grit on collars, trial only | Matched grit rollers if sourced |
| X guide concept | 350 mm 2020 V-slot with three wheels and one eccentric adjuster | 350 mm MGN12H on a 2020 beam |
| X drive | 6 mm GT2 belt and 20T | Same, replaceable belt clamp |
| Lift | Small servo and floating pen | Metal gear micro servo and floating pen |
| Electronics | ESP32 FluidNC and two A4988 modules | ESP32 FluidNC and two TMC2209 modules |
| Case | Printed screw-on cover | Hinged viewing window and removable ends |
| Trade-off | Wheel preload needs adjustment, more motor noise | Rail alignment and lubrication, higher Y motor rpm |

The worksheet prices are **line totals in GBP**, not quotes. Allowances make up most of both builds. The rail price is a tracker reference. Shipping, filament and tools are excluded. The board revision, driver interface, servo output, 24 V supply, roller availability and carriage clearances need verification before buying. Do not add the M1 worksheet again. Both drive ratios have CAD. The [integrated STEP](../cad/out/batch.step) uses the 3:1 drive, MGN12H carriage and hinged window. The V-slot carriage is an unmodelled cost-saving alternative.

### Match the estimate to the CAD

![Single-sheet cabinet and the flat-tray batch study](hardware/stages.jpg)

The newer [lean hand-fed build](lean.md) keeps the rail and glazing at £197.48 in parts plus known and unquoted delivery. The table below is the earlier like-for-like comparison. The winged tray is now the flat alternative to the preferred [hanging pocket](basket.md).

Run `python3 docs/costs.py` from the repository root to recompute the following totals from [base costs](builds.csv) and [batch costs](batch-bom.csv). Each figure includes the stages to its left. Delivery, filament and tools are extra.

| Configuration | Core | With catcher | With hand magazine | With controls | With sensors |
|---|---:|---:|---:|---:|---:|
| Economy | £180.34 | £209.94 | £268.24 | £344.49 | £383.39 |
| Target mix | £195.41 | £225.01 | £283.31 | £359.56 | £398.46 |
| Modelled geometry with budget electronics | £232.43 | £262.03 | £320.33 | £396.58 | £435.48 |
| Standard | £273.43 | £303.03 | £361.33 | £437.58 | £476.48 |

The £195.41 target mix assumes V-slot and a simpler cover. Using the rail, beam and glazing in the integrated CAD adds £28.02 for the guide and £9 for the case. The resulting £232.43 still assumes economy pricing for the controller, motor and driver choices. Reserve the larger standard allowance for quieter drivers and higher component costs. Both batch columns involving powered accessories are development estimates. Their drawings omit unselected mounting and actuation hardware.

### Ways to save

- **£195.41 target mix** — start with economy, substitute the standard belt and driven pulley (+£3.07) and allow £12 extra for grit wheels. Budget £10 more for quieter drivers if needed. The two motor positions are within the same printed slots. Keep the economy motor if its torque curve and shaft projection suit the reduction.
- **£120.34 salvage scenario** — from the economy estimate, reuse two matching motors (£24), a shaft (£17), V-slot and wheels (£15) and compatible belt hardware (£4) from an already owned printer. Measure first. Deduct the shaft cost only if a straight 400 × 8 mm shaft is available. Buying a donor adds its cost back. Keep a proper enclosure and external power supply.
- The full standard build leaves £26.57 before £300. Check a delivered basket before ordering. A single supplier can be cheaper overall than several low unit prices.

## Performance envelope

These calculations use a nominal 16.6 mm effective diameter, 200 full steps/rev and 16 microsteps per full step. The two pulleys set the ratio R. For Y, travel per motor revolution is πD/R. Divide by 3200 for command spacing. Motor rpm is 60 × feed divided by travel per revolution.

| Calculated quantity | Economy Y | Standard Y | Both X |
|---|---:|---:|---:|
| mm per motor revolution | 52.150 | 17.383 | 40 |
| steps/mm | 61.361 | 184.083 | 80 |
| command spacing, mm | 0.01630 | 0.00543 | 0.01250 |
| full step, mm | 0.2608 | 0.0869 | 0.2000 |
| motor rpm at 150 mm/s | 173 | 518 | 225 |
| motor rpm at 250 mm/s | 288 | 863 | 375 |
| step rate at 250 mm/s | 15.34 kHz | 46.02 kHz | 20 kHz |

Both meet the requested nominal increment. The 3:1 option trades three times the motor speed for roughly three times the shaft torque at equal motor torque, ignoring losses. Available torque falls with speed. Check the chosen motor curve, controller pulse capacity and actual feed under load. A 3:1 reduction can lose a speed test to 1:1. The best repeatability and speed remain unknown.

### What would justify more spending?

Use the same test pattern on each paper type. Change one part at a time. The amounts below are **proposed extra spending limits**, not supplier quotes. No upgrades are authorised or ordered.

| Observation | Next experiment | Extra cap |
|---|---|---:|
| Edge readings diverge or repeat every 52 mm | Equalise spring loads, check runout and then obtain a matched commercial grit shaft or pair | £45 over the roller allowance |
| X lines move sideways with carriage load after preload adjustment | Replace the wheel guide with the rail and beam in standard | £28.02 |
| Y loses steps at high speed only | Try the economy ratio on the standard machine with its alternative loop | £3.22 for the two parts |
| Repeatability passes but noise is intrusive | Test the quieter driver pair at matched current | £10 over economy |
| Residual errors remain after tuning | Borrow an indicator or measuring microscope, isolate paper slip from shaft error before considering feedback | £0 pending evidence |

Keep the initial acceptance limits of 0.10 mm repeat spread, 0.20 mm scale error over 250 X and 180 Y, and 0.20 mm return spread over 200 shuttles. A useful stretch experiment would halve those errors while drawing at 150 mm/s and travelling at 250 mm/s. To hold scale within 0.10 mm over 180 mm requires effective diameter stability around 0.0092 mm after calibration, assuming no slip. To keep differential travel below 0.05 mm over that run requires less than 0.0047 mm mismatch. This is why grip and measurement come first. A shaft encoder alone cannot measure sheet slip.

Start the tracking trial at 20 mm/s. Test 50, 100, 150, 200 and 250 mm/s in stages if tracking remains sound. Record acceleration as well as feed. At 3000 mm/s², a symmetric move needs at least 20.83 mm to reach 250 mm/s and stop again. Short segments and corners will be slower. Report the highest speed passing both stocks, and keep a margin below it for normal use.
