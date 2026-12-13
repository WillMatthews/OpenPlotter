# M1 bench notes

[Which grit wheels fit and how to match a pair](grit-sourcing.md) · [Adjust bearing height](crown.md)

## Shelf and paper travel

Use a 300 mm deep adjustable shelf as a planning size. Reserve **250 mm of unobstructed depth** in front of the wall rails, 420 mm of width and space above to load a pen. Leave the front of the base flush with the shelf. The sheet may hang over the desk. No rear slot or gap behind the shelf is needed.

The rig base is 400 × 250 × 12 mm. The compact mechanism sits at the front, with a flat deck extending back. The original 180 mm body depth would force a bend in the sheet if the whole path were enclosed. The eventual cover can stop short of the rear support.

All dimensions below are in mm. Stand in front facing the wall. The origin is the projection of the shaft centre onto the top of the base. X runs right, CAD Y toward the wall, Z up. **Positive commanded Y feeds towards you**, opposite CAD Y.

| Sheet position | Rear edge from nip | Front edge from nip | Beyond shelf front |
|---|---:|---:|---:|
| Fully in | 202.5 | −7.5 | 0 |
| Mid stroke | 105 | −105 | 65 |
| Fully out | 7.5 | −202.5 | 162.5 |

The base runs from Y −40 to +210. A 195 mm stroke gives 7.5 mm grip at the ends if the pen and nip share a line. The future pen needs clearance from the pinch wheels. The current wheel faces extend inward to |X| 137.5, overlapping the last 2.5 mm of the proposed 280 mm drawing width on each side. Resolve this before committing to X travel. The CAD also checks a narrow alternative. A 5 mm wide wheel centred at |X| 144 leaves 1.5 mm to the ink boundary and 2 mm to the edge. Change the inner-race spacer to 5.5 mm and move the grit collars 1 mm outward. Verify axle hardware and pen barrel clearance separately. The [PU62416-5 dimensional reference](https://www.made-in-china.com/price/prodetail_Deep-Groove-Ball-Bearing_JQxYrMVbjGUH.html) requires 100 sets, so keep the wider wheels for the first rig unless single units turn up. The exported assembly shows the wider version.

## Drive experiment

![Right arm and pinch wheel, viewed from inside the machine](nip.png)

The [worksheet](m1-bom.csv) totals £100.41 for the mechanical trial including allowances, before shipping, electronics, filament and tools. Listings are leads. Check dimensions, stock and delivery costs before purchase. Reuse the drive and motor if the test passes.

**First resolve the grit wheels.** Compare [ready-made and wrapped options](grit-sourcing/) before buying. A commercial pair with matching effective diameters and an 8 mm bore is preferred. A compatible pair has yet to be identified. The CAD assumes 8 mm face width and 16.6 mm OD at X ±143. This leaves 1.5 mm of paper outside each grit track. The 11 mm pinch faces end exactly at the nominal sheet edges. Use a removable squaring fence for loading and check both tracks engage fully.

For a cheap trial only, fit two 16 mm OD steel collars with flush screws and one butt-jointed layer of fine self-adhesive abrasive each. Set collars first, align seams and avoid overlap. Measure the resulting diameter and update `GRIT_OD` before printing. A seam, adhesive creep, grit shedding or unequal thickness can cause periodic errors. Reject these if they mark the sheet or drift. A 0.02 mm effective diameter mismatch on 16.6 mm gives about 0.22 mm differential feed in 180 mm, even before slip. A common steps/mm adjustment cannot remove that skew.

## Trial assembly

1. Print the [bearing coupon](../cad/out/bearing_coupon.stl) in the supplied orientation. From the small index hole end the bores are 22.0, 22.1 and 22.2. Try the largest first, then choose the snug sliding fit and update `BEARING_POCKET` before regenerating the cheeks. The cheek recess is Ø22.1 × 7 and the shaft is nominally Ø8. Tune for the actual printer and bearing. Print both cheeks and arms in PETG with four walls. STLs lie flat, with the bearing recess opening down. Inspect the small overhang and clean the bores.
2. Use the [A4 drilling template](base.pdf) on the top of the board. Print at actual size, verify both scale bars and cut the templates out separately. Align each to its marked front corner and check that the two shaft lines are collinear. The base front left corner is the dimensional datum. Cheek fixing centres are 29 and 371 from the left, each at 24 and 63 from the front. Drill through the base for four countersunk M4 × 25 fasteners. The 3.2 mm pilots in the cheeks accept an M4 tap. Start loose. The shaft centre is 46 above the base.
3. Fit the two 608 bearings, shaft and grit wheels. Locate the shaft axially with collars and thin inner-race spacers, leaving slight end play. Position the right retainer inboard if the pulley occupies the outer end. Check free rotation before tightening the feet. Check the shaft is parallel to the front edge.
4. Mount the motor behind the shaft on the right, shaft facing out. Use four M3 screws with washers sized for the motor's available thread depth. Its centre is 65.85 behind the nip and 26 high. The slots allow ±2.5 of tension adjustment. Align pulley tracks at X 186, hubs outward, then tension the 6 mm belt just enough to avoid tooth skips. Confirm hub, flange, bolt head and motor shaft projection on actual parts.
5. Fit each arm with an M5 pivot, 6 mm spacer between arm and cheek and locking nut. Leave it free to move. Use a smooth Ø4 axle through the pinch bearing with a 3.5 mm inner-race spacer to the arm. Allow for washers and locking hardware. Verify free rotation and clearance when the arm lifts. At 8° the axle lifts about 3.76.
6. Hook each extension spring over an M3 cross pin in the slotted arm end. Anchor below at X ±156, Y −25 with adjustable hooks. The pivot-to-axle and pivot-to-spring distances are 27 and 52. Start at 5.2 N spring pull for about 10 N at the wheel. Measure and equalise both sides. Lift arms individually for this bench test.
7. Support the 300 × 246 × 2 smooth deck on three 296 × 12 × 52.1 risers centred at Y −30, 112 and 198. The deck extends from −39 to 207. Cut two open edge notches extending 16 inward, centred on the shaft, 24 along Y. Round edges, check sag and shim the deck to 0.2 below the grit crowns. Turn by hand first and check for rubbing across the full stroke.

8. For the optional edge detector, cut an 11 × 6.4 aperture at X 0, Y +10. Bond the printed holder under the deck and retain a bare [TCRT5000](https://www.vishay.com/docs/83760/tcrt5000.pdf) with its face 2.5 below the sheet. The body envelope omits clips. Check fit and route leads rearward clear of the shaft. Smooth the lip and check both directions for snags. Test the signal with both stocks and ambient light before relying on it. Its transition is 10 behind the nip. A further 192.5 inward feed from detection would place the leading edge at 202.5. Confirm actual switching position before automating. The detector will uncover near full outstroke, so it cannot serve as a continuous paper-present interlock.

The model uses pitch cylinders for pulleys. Springs, retainers, most fasteners, motor boss, loading fence, edge sensor leads, guard and electronics are omitted. Check actual hardware clearance before powering the rig. A shared lift lever and automatic sheet detection can follow basic traction testing.

## Tracking gate

No controller is assumed connected. The diagnostics generate a file only. Use a configured metric controller with a known Y reference, verify the entire relative stroke fits its limits, and test pause/resume handling before a long run. Keep the transmission guarded. Put the driver in 16× mode with a 200-step motor. The standard nominal calibration is 200 × 16 × 3 / (π × 16.6) = 184.083 steps/mm. For economy use 61.361 steps/mm, a 20T driven pulley and 180 mm belt, with the motor 67.082 behind the shaft. This is command resolution, not measured accuracy.

```sh
python3 -m firmware.shuttle --cycles 1 --stroke 10 --speed 5 > first.nc
python3 -m firmware.shuttle --cycles 200 --stroke 180 --speed 20 > tracking.nc
```

1. Mark a fixed datum at each paper edge. Start with the rear edge 202.5 behind the nip and the sheet square. Check the first move feeds out and returns. Abort for slip, binding or unexpected direction. After abort restore G90 absolute mode and re-reference before continuing.
2. Measure a one-way 180 mm feed independently on both sides. Inspect for skew first. Once both sides agree, multiply current steps/mm by 180 divided by the measured distance. Repeat on both stocks.
3. Mark both edges at cycle zero. The long file pauses with M0 every 20 returns. Use a fixed pointer or camera and a scale to record signed offsets without disturbing the sheet. Resume after each reading. Record the final reading after M2. One cycle is 180 out and 180 back. A centred ±180 stroke would lose the sheet.
4. Increase speed in stages. Repeat at the selected full speed and acceleration on fresh 80 gsm and 160 gsm A4. Keep the logs and photos for each run. A slow checkout alone cannot pass the gate.

For photos of both edges, use the [camera targets and reader](witness.md). Use [the blank measurement log](tracking.csv) once per run. Require a peak-to-peak spread of at most 0.2 mm at **each** edge and no visible skew or damage. Inspect left minus right for drift that a centre reading would hide. Record actual speed, acceleration, stock, spring force, roller diameter and calibration. Tracking and scale must be evaluated separately.

**Status** — Both paper stocks remain untested. Hold the carriage build until tracking passes.

Run `python3 -m firmware.tracking my-run.csv` on a completed copy. Exit codes are 0 for both edge spreads within tolerance, 1 for excess spread and 2 for invalid data. The difference column in the output measures variation in left minus right. Inspect it even if each edge passes.
