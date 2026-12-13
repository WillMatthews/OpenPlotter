# Does the drawing change size between plotting and measurement?

**Keep the stock, test room and measurement conditions together.** In one published model for 80 g/m² office paper, a 180 mm line across the grain grows about **0.19 mm** between equilibrium at 50% and 55% relative humidity (RH). That almost spends the entire ±0.20 mm [frame tolerance](../calibration.md). A change of this size is worth investigating before altering steps/mm. These are examples for one stock, with no physical OpenPlotter results yet.

![Expansion curves from a 50 percent start and the two optional camera experiments](climate.svg)

[Single-row travel target](travel.pdf) · [Two-row diagnostic](rows.pdf) · [Blank travel log](blank.csv) · [Calculator](climate.py) · [Worked synthetic data](synthetic.csv)

## What the evidence supports

Van der Sman, Bosco and Peerlings measured [machine-made office paper, about 0.10 mm thick, at 23 °C](https://research.tue.nl/files/48173331/2016_31_04_pxxx_xxx_Bosco.pdf#page=4). The calculator combines their equations 3 and 8 and Table 1. For RH entered as a percent, use moisture fraction χ = 0.022776 exp(0.0159 RH). The reversible free strain is β × (χ₂ − χ₁), with β = 0.052 along the grain (MD) or 0.25 across it (CD). Multiply by initial mark separation to get the change in mm. This is a first-order free-sheet estimate. The underlying sorption cycle covered 25–85% RH. The script rejects extrapolation beyond that range.

In landscape, long grain runs across the 297 mm width, making the feed direction CD. Short grain trades lower feed-axis expansion for greater width change. Rotating an A4 sheet 180° leaves both grain axes unchanged. Obtain the grain designation from the supplier or compare coupons from the same lot in both directions. Record unknown stock as such.

| Equilibrium RH change | Long grain X, 250 | Long grain Y, 180 | Short grain X, 250 | Short grain Y, 180 |
|---|---:|---:|---:|---:|
| 48 → 52% | +0.04 | +0.14 | +0.20 | +0.03 |
| 50 → 55% | +0.05 | +0.19 | +0.26 | +0.04 |
| 50 → 60% | +0.11 | +0.39 | +0.54 | +0.08 |
| 40 → 60% | +0.21 | +0.72 | +1.01 | +0.15 |

These rounded changes in mm compare fully settled states. They cannot predict the response to a five-minute humidity change. The fit smooths out sorption history and the calculation omits first wetting, relaxation, roll restraint, a moisture gradient through the stack, ink uptake and curl. [The review of paper hygroexpansion](https://doi.org/10.1007/s10853-017-1358-1) describes the importance of fibre orientation and processing. A useful independent scale check is [van Spreuwel, Table 5.2](https://pure.tue.nl/ws/portalfiles/portal/217987191/1285173_Spreuwel_W.P.C._van_MSc_thesis_Thesis_MAP.pdf#page=37). The author reports earlier measurements on two papers of 0.08% and 0.09% strain between 50% and 60% RH. Those translate to **0.14 and 0.16 mm** over 180. Different materials and protocols can change even which side of the limit a result falls on.

Humidity can affect grip separately. [Kawashima, Sato and Yamauchi](https://www.jstage.jst.go.jp/article/fiber/64/11/64_11_336/_article/-char/en) saw increased friction between like cellulosic surfaces as humidity rose. That warrants repeating separation and double-feed tests at both ends of the intended room range. It supplies no traction coefficient for grit against the chosen stock.

## Three distances with different meanings

**1. A plotted frame measured after removal.** Assume a 150.000 mm middle-column grid span and a 180.000 mm pen line both exist at 50% RH. In the long-grain 60% example they become about 150.326 and 180.391 mm. Supplying the original grid size to the [camera reader](../../sim/registration_camera/) returns **180.00** because the common expansion cancels. Conversely, an accurate 180 mm line drawn *after* the old grid expanded appears to be **179.61** against that stale scale. Adjusting steps from this second result would add roughly 0.22% error.

Measure the actual 268 × 150 middle spans at capture against an independent reference and supply both through `frame --span X Y`. Keep the reader's corner and diagonal checks. For a separate estimate of length at drawing time, measure the same grid before plotting and again at capture. Under uniform axial strain only, multiply the later length by earlier span / later span. The example below gives 180.00 mm, with a conservative 179.91–180.09 interval for a ±0.04 later length and ±0.02 on each measured span. Keep the actual delivered size separately. Reject this correction when rows disagree, the page bows, the pen deposits wet bands, or the plot spans changing conditions.

**2. One-way motion.** The machine advances one physical dot by 180 mm. A pre-existing change in spacing between two different dots does not directly bias that measurement. Conversely, two preprinted marks passing a single detector may actually be 180.39 apart. An inferred feed gain from that spacing would be biased.

Use the optional [one-way sheet](travel.pdf) on the open [M1 bench](../bench.md) before the bridge and case. Print landscape, single-sided at actual size. Place the row 49.5 from the rear edge, centres 240 apart. With the rear edge at machine Y202.5, dots at X ±120 start at Y153. Commanded +180 towards the operator puts them at Y−27, 12 mm inside the front deck edge. Never feed a cut strip or fixture.

1. Lock the overhead camera centred near Y63 and cover both endpoints. With power isolated and paper absent, verify offsets and the **full 180 mm span at both X positions** using a calibrated rigid reference or independent stage at dot height. A 372 mm wide 4:3 field centred here covers both rows. Verify lens distortion, flatness and a few intermediate positions. Remove gauges clear of the mechanism. Check camera stability against independent fixed features and repeat the span verification after the series.
2. Follow the existing supervised stroke procedure. Capture settled start, outward and returned positions of **the same dot on each side**. Enter coordinates in one machine-fixed metric frame, increasing towards the operator. No resetting between pictures. Use the [blank CSV](blank.csv) once per triplet with a unique run identifier. The existing automatic `track` reader expects the standard witness geometry. This separate worksheet takes independently calibrated coordinates.
3. Run the travel command below. Each side reports outward distance minus 180, inward distance minus 180 and signed closure. For total error at each point bounded by b, compare each absolute error with a ±2b guard against 0.20. This is a proposed diagnostic, separate from the 200-return gate. In the synthetic first trial the left outward error is +0.29 and closure just +0.01. In the second, opposite errors average to zero. Preserve the side values.

If the sheet changes *during* motion, a simple model anchored at the nip gives incremental operator-positive dot displacement −Y dε. For the entire 50→60% equilibrium strain on long grain, an extreme timing comparison gives −0.33 mm at Y153 versus +0.06 at Y−27, or −0.14 if proportional to distance travelled. These illustrate dependence on timing. There is no evidence for that full change during a single stroke.

**3. Return to the fixed camera.** Keep the [two-dot witness](../witness.md) and [200-cycle decision](../measurements.md) intact. With no slip and a temporary anchor at the nip, free expansion behind the nip displaces a returning Y144 mark by −144 ε. In the same 50→60% example that is −0.31 mm at both edges. If the sheet is unconstrained the anchor is unknown. The two dots at one Y cannot separate common translation from that strain. A 270 mm lateral baseline changes by about 0.12 mm in this example. Even the 48 mm paper reference strip could grow by 0.10 if free and aligned CD. Check the reference spacing and stand positions against rigid standards. The span across 200 returns is a range of observed positions. Do not multiply this length change by 200 or by the 72 m travelled.

For diagnosis only, print the [two-row sheet](rows.pdf) separately. Put the row nearest the rear edge 58.5 from it. At the same loading datum measure both rows at Y44 and Y144, X ±120, on each stationary return. Use independent fixed references, not a grid that travels with the sheet. If the change at each mark is a common offset a minus Y ε, then ε = (near − far)/100 and a = near + 44 ε. Fit each side separately. With ±0.02 error on each absolute point, the worst error in the change of intercept between two captures is 2 × 0.02 × (144 + 44)/100 = **0.0752 mm**. The intercept also includes reference movement and other rigid motion. Neither this fit nor the humidity model may be subtracted to turn a failed return into a pass.

## Practical routine

- Record paper lot, face, grain, printing method, temperature and RH near the sheet. Keep the gauges, grid, stack and sacrificial loose sheets in that room. [ISO 187:2022, sections 4–6](https://cdn.standards.iteh.ai/samples/80311/0435ccecdf094d3b8e26748f0a23a5fc/ISO-187-2022.pdf#page=7) gives a laboratory reference of 23 ±1 °C and 50 ±2% RH. With airflow on both faces, four hours is a useful first check for ordinary loose paper. A wrapped stack can behave differently. This field protocol makes no standards compliance claim.
- Establish stability from repeated independent spans on companion sheets over at least the intended job duration. Check several rows, both edges and the intended pen. Start a trial only when observed drift plus measurement uncertainty fits the remaining budget. For example, assigning 0.05 mm of a 180 mm budget to stock motion allows about 0.042 mm change over the 150 mm reference. If that small a change cannot be resolved, report the result unverified.
- Compare at least three fresh sheets per condition within a lot. Repeat at the dry and humid ends actually encountered, with a separate stack trial for the feeder. Keep nip settings fixed. Compare against [shaft and paper motion](../paper-encoder/) and [tracking mechanics](../registration-physics.md). Change calibration only after the error repeats in the machine-fixed one-way test and an independently scaled plot. If only stored output moves, specify a measurement condition or change stock.

## Offline commands

Run in this directory with Python 3.10+. Inputs are in mm and percentage points. JSON digits are for calculation and do not imply measurement accuracy. Omitting a point bound leaves travel comparisons unverified. The two target PDFs and chart need ReportLab only for regeneration.

```sh
python3 climate.py screen 50 60 long
python3 climate.py travel synthetic.csv --point-bound 0.02
python3 climate.py restore 180.391 150 150.326 0.04 0.02
python3 climate.py split -0.095 -0.313
python3 -m unittest
python3 draw.py
```
