# Position switches for the pocket shelf

**Start with the two independent grit arms.** A turning lever can hide a stuck arm. Read each arm directly and check grip pressure by hand. The upper switches can close before the cams pass their locking points. A supervised operator must still check the stops. These parts are bench proposals, with no physical qualification or unattended operation.

[Check both ends at full lift](../far_exit/) and [measure grip separately at each tyre](../../docs/exit-grip/). The optional second upper contact uses the tenth switch in the pack.

![Detector sections, arm targets, pickup cam and the calculated contact times](locations.svg)

[Overlay STEP](limits.step) · [Installed shelf](../installed/) · [Mechanical check](fit.py) · [Position and load model](check.py) · [Fault tests](test_limits.py)

## One contact type

Order nine **Panasonic ESE-11SV1** and one spare. [DigiKey UK P8062S-ND](https://www.digikey.co.uk/en/products/detail/panasonic-electronic-components/ESE-11SV1/137809) listed stock and £2.63 for ten before VAT, about **£3.16 including VAT** before delivery. Add one exit spring if using that option, fine wire, sleeving, film, adhesive and printed carriers. Reuse the [existing XH harness allowance](../loom/). Check availability and supplier drawings before committing.

The [Panasonic ESE11 data sheet, pp. 1, 2 and 5](https://industrial.panasonic.com/cdbs/www-data/pdf/ATB0000/ATB0000C14.pdf) gives normally open contacts, 50 µA at 3 V to 10 mA at 5 V resistive, 350 mN maximum at full stroke and at least 50,000 operations. Transport's 10 kΩ pull-up to 3.3 V supplies about 330 µA per closed switch. The [Omron D2F-01 family, p. 2](https://omronfs.omron.com/en_US/ecb/products/pdf/en-d2f.pdf) lists a 1 mA at 5 V minimum applicable load. Its similar function doesn't establish compatibility here.

The plunger stands 8.50 mm free above its mounting plane. The drawing indicates onset at 7.75 and full travel at 6.10. Target **7.52 mm at the stop**, giving 0.23 mm nominal travel after closure. Actual tolerances, release hysteresis, bounce and stiffness must be measured. The supported hole pattern uses two pairs of through tabs and the locating boss. The carriers replace the support normally supplied by the PCB. This direct-wired prototype needs retention, soldering and fatigue tests.

1. Print the relevant STL in a tough insulating material. Use fine layers, supports under ledges and solid mounting tongues. Check all 1.6 mm tongues and through holes on a coupon. In the switch plane, take the plunger as origin and positive U towards the far terminal pair. The four holes have U +0.15 and +3.40, V ±1.65, nominal Ø1.15. The Ø1.30 boss hole is at U +2.45, V0. Finish to the delivered part. Positive U faces increasing X except on the left grip where it faces left.
2. Seat the switch without bending the housing. Check the two near terminals are common and the two far ones form the other contact with a meter. Verify isolation then closure across the two groups. Support the tabs, protect the print from soldering heat, and insulate both joints and unused tabs individually. Keep flux and adhesive out of the plunger. Tack only the stationary body after confirming the fit. Use a rigid insulating drilling coupon instead if the tongue distorts.
3. Temporarily fixture the carrier on its mounting face. Bring the target to the stop. Adjust along Z until each individual switch gives a clean transition in the final 0.1–0.3 mm at its target. Check all intermediate angles for excess stroke. Aim for at least 0.5 mm reserve to the 6.10 mm limit everywhere. The setting is too fine to trust to an unadjusted print. Use measured shims or reprint to suit the actual part.
4. The CAD allows 0.20 mm for a thin rigid bond at each pad. Test it on offcuts first. Mark positions across the joint and recheck when cured. Avoid soft foam tape. Pull-test the wire restraint on the stationary wall and check bond creep with the case warm. Reject any shift. The switch must never serve as the hard stop.

## Pins and targets

Use [board B](../transport/README.md#cable-map) only. Each XHP-3 has pin 1 ground via the [two separate common tails](../loom/breakouts.csv), pin 2 up and pin 3 down. XHP-2 at J15 has pin 1 ground and pin 2 index. Close each individual signal to ground. No sensor supply is needed. Retain the 26 AWG contact branches and label both ends. Do not share signal wires.

| Loom and header | Read low on | Plunger X, Y | Upper / lower switch mounting plane Z |
|---|---|---|---|
| GRIT-L, J12 | P1.2 / P1.3 | −156, −17.50 up and +10.75 down | 80.319 / 47.880 |
| GRIT-R, J13 | P1.4 / P1.5 | +156, same Y | 80.319 / 47.880 |
| LIFT-R, J8 | P0.1 / P0.2 | +182, +145 | 79.920 / 47.780 |
| LIFT-E, J9 | P0.3 / P0.4 | +185.15 up, +194 down, Y −61 | 79.920 / 45.980 |
| INDEX, J15 | GP22 | +142, +230 | 151.970 above cam |

Pin names refer to the [Pico and TCA9535 map](../../firmware/transport_io.py). High on both lines is expected in transit and also possible with a broken common. Low on both is a fault. A short to ground can masquerade as a valid position. Check both endpoints, both-open travel and loss of each lead with [USB diagnostics](../../firmware/diagnostic/) and all drive power disconnected. Challenge each left and right switch separately. Do not infer position from servo PWM or the other arm.

Route leads along stationary structure. Keep grip tails outside the swept arms and clear of cams, springs, bearings and the Y belt. Leave a removable loop for the right side panel at the transfer. Route the exit pair down the rear upright of the printed frame. Take the pickup pair up the inside cheek clear of the stack, cam and cover. Protect edges and make disconnection possible before removing the magazine. Mock up lengths with cord to the actual terminal seats. The STEP includes short solder allowances only. Check cable bends, tension, moving clearance and noise separately.

## Grit arms

Print [left upper](grit_L_up_seat.stl), [left lower](grit_L_down_seat.stl), [right upper](grit_R_up_seat.stl) and [right lower](grit_R_down_seat.stl). Fix to the cheek faces at |X|166. The upper tongue projects over the flat arm ahead of the axle. The lower one sits between axle and pivot. Neither requires drilling the arm. Move through the full [grip cam travel](../../docs/release.md) with X parked centrally.

* The upper plunger reaches a calculated minimum height of 7.01 mm near 24.5° and rises slightly again at 30°. Confirm stable closure throughout that final arc. The down switch can already indicate at roughly **0.40 mm** wheel lift. A thin sheet may still slide. Measure normal force on both sides and reset spring preload. At 0.35 N the lower plunger can unload the tyre by about 0.21 N from the 16.25 / 27 lever ratio.
* **Original arm-switch-only counterexample.** At a uniform 1,600 ms stroke the arms reach both up switches at about 875 ms. In the original [transport model](../../firmware/transport_control.py), the 1,000 ms minimum expires at only 18.7° of cam travel. The synthetic trial can request picking and eventually count the page even though the cam had yet to pass its peak at pickup. See `test_slow_grip_false_permissive`. Require independent evidence of positive locking, especially if the linkage slips. Check both marks, both upper contacts and measured wheel clearance even with revised controller timing.

### Independent cam inputs for the pocket

[Two independent cam detectors, drill guides and calibration test](../cam/)

Use [B.J11](../loom/) pin 1 as common return. Pin 2 reads the left cam and pin 3 the right. The board labels RIGHT_OP and RIGHT_CL come from the wing version. Each contact must close independently to ground after the corresponding cam passes peak lift. **Never bridge these inputs to the arm switches.** The tests deliberately duplicate the signals once to reproduce the earlier failure.

The pocket model waits for both arm switches and both cam contacts stable for 4 ms before pickup or outfeed. It checks for both locks released on the return and rejects a lock with its arm down. The simulation assumes closure at 28.5° on a 30° stroke. With 1,600 ms travel the picker has to wait at least 1,524 ms. At 1,800 ms without confirmation the sequence times out on the next scan. [Pico diagnostics](../../firmware/diagnostic/) expose both raw contacts. Measure actual trip and release angles independently and check both cams stay over centre when drive power disappears. The wing logic lacks those extra inputs and remains an earlier study.

## Roller lifts

**Transfer.** Fit the [upper](relay_up_seat.stl) and [lower](relay_down_seat.stl) carriers to the right wall at X204, aligned between the two motor straps. The upper target is the flat motor can. The lower is the underside of the clamped cradle. Check the [transfer travel](../../docs/relay-lift.md) of 3.20 mm at the stop and 3.257 mm at the peak. With a 0.35 N switch at X182 the expected unload on the right tyre at X80 is 0.35 × 262 / 160 = **0.57 N**. The left gains 0.22 N. Rebalance the springs empirically before relying on traction.

**Exit.** Fit the [C frame](exit_frame.stl) to the outside of the right hanging link at X169. The 21 × 18 pad spans Y −71 to −50 and Z10–28. Keep access to the idler bolt. Install the lower switch before bonding the frame. The upper probe sits beside the first motor strap. The tongue clears the lift rod by only 0.70 mm nominally. Fit the cover and inspect the 5 mm stroke and wiring. Both lifts sense only the motor end. A loose can, loose cradle screws or a hung opposite slide can still mislead them. Mark and compare both sides manually.

The lower exit detector alone can hold the light roller off the paper. Try the unmodified [gravity rig](../../docs/pocket-lift.md) first with both switches absent. If fitting contacts, test a guided **Century 60816SCS** spring, already proposed for the transfer lift. The [manufacturer](https://www.centuryspring.com/shop/60816scs) gives OD 4.78, ID 4.06, free length 15.88, solid length 3.91, suggested maximum deflection 11.84 mm and nominal rate 0.18 N/mm. Confirm the actual parts before assembly.

* Fix the [pilot button](exit_button.stl) over the motor at X195 Y−61 with 0.20 mm bond allowance. Its flat seat is 2 mm above the can. With the motor supported and the cover removed, seat the spring between the Ø3.2 pilot and upper Ø5.5 bore. Restrain the spring during fitting and removal. Reject any bow, binding, loose button, lift-rod contact or unseated coil. Never operate with loose parts above a desk.
* Length 13.90 mm down and 8.90 up gives **0.356 N down and 1.256 N up** of added downward force. The maximum detector force is a bound. If the lower contact needs almost no force, the spring alone can add 0.426 N to the right wheel and unload the left by 0.070 N. Check embossing and uneven drag. Don't assume it balances automatically.

[Calculated reactions](check.py) apply moments about the tyres at ±140 to the original [shaft trial](../../cad/exit_trial/) results. Each figure assumes free slides, the lower switch at 0.35 N where fitted and the helper at nominal rate where fitted. A negative reaction signifies lost contact.

| Tube | Gravity only L / R, N | Lower detector alone L / R, N | With detector and helper L / R, N |
|---|---|---|---|
| Aluminium | 0.263 / 0.340 | 0.331 / **−0.078** | 0.261 / 0.349 |
| Weighted brass | 0.748 / 0.731 | 0.816 / 0.313 | 0.746 / 0.739 |

With helper and maximum switch force, the aluminium binding case still lacks 0.075 N of left pull reserve. Weighted brass retains 0.044 N minimum reserve under binding but fails with tight idlers by 0.014 N. A conservative lift estimate adds both peak spring and upper switch forces across the maximum cam moment arm. With the existing friction assumptions this bounds the quasi-static demand at about 11.0 / 16.7 N·mm for aluminium and 14.8 / 21.7 N·mm for weighted brass, free / binding. These estimates omit new moving hardware mass, cable loads, extra friction from asymmetric pressure and inertia. Repeat the [strip pulls, pressure and loaded timing checks](../../cad/exit_trial/README.md#fit-marking-and-test-record) after each change.

## Pickup index

Fit the [carrier](pick_seat.stl) to the X150.5 inner magazine wall. Fit the [eccentric](pick_cam.stl) over the bare pickup tube before installing the end fittings. Its 5 mm width is centred at X142. Check Ø8.15 bore and bonding on an offcut. The radial wall narrows to 0.775 mm. Check continuous extrusion and reject loose, cracked or rough parts. Smooth the running surface without changing the lift appreciably.

A **4 × 17.8 × 0.20 mm PET** wear strip separates the plunger from the rotating cam. Bond its first 3.8 mm to the underside of the short front foot, from Y216.2 to 220. Leave the rest free towards Y234. Ease the free corners. Check actual flex, friction and recovery by hand. The CAD approximates the bend and shows the parked tread. It supplies no durability or exact leaf deflection prediction.

1. With the flat tread facing the stack, set the eccentric centre 1.20 mm from the shaft centre, rotated **+29° about X from vertical**, towards the front. Normal feed rotation is negative about X. Peak lift follows 29° after the parked position. Temporarily secure and mark before bonding.
2. Rotate slowly through one full turn while logging GP22 against the [shaft angle](../../docs/feedback.md). Require one contiguous active interval across park, no chatter and a repeatable return. The ideal cosine model predicts make at −7.1° and release at +65.1°. At 20 mm/s on Ø20, release takes about 568 ms from park, within the 900 ms budget. A 0.10 mm increase in mounting distance can lose the parked indication altogether. Set with a gauge and verify the full tolerance range.
3. Check the return edge, stopping delay, backlash and actual tread clearance at every stop. A high index **cannot prove** the pickup flat is clear. The predicted closed interval extends into full-radius tread contact. Mark the cam relative to the tyres. Record true zero and compare the angle at rest every time. The model's ±12/256 turn counter window permits ±16.875° of travel error. Reject a slipped cam, uncontrolled coast or inadequate gap even when the counter accepts.

## Reproduce and challenge

Use the combined [CAD environment](../../cad/requirements.txt) and the board STEP exports, from the repository root.

```sh
python electronics/limits/fit.py
python -m electronics.limits.check
python -m unittest electronics.limits.test_limits
python -m electronics.limits.drawing
```

The overlay checks the installed electronics, connector allowances, encoder, panel and USB routing and [optional actuator stands](../../docs/actuators.md) against these 39 solids in four stationary poses. Draw, registered and handoff use 844 neighbours each, eject 843. The actuator fixtures remain separate trials. The full X sweep uses the existing pen envelopes. Additional interval checks cover the grip arms to 5° and selected moving motor and slide parts through their travel, excluding intentional plunger contacts. The cam radius is screened over a full revolution. STEP solids and all ten STL meshes are read back. These checks exclude moving slack, flexure, preload, fastener access and build tolerance.

The timing chart uses an ideal constant-speed cam and nominal contact threshold without hysteresis. Under a 600 ms exit lift, down clears near 151 ms. The original synthetic drop at 120 ms therefore holds the controller. With an invented 230–340 ms passage and 620–640 ms seating pulse the model completes one sheet at both 600 and 700 ms strokes. These signals establish ordering only. They are independent of the [actual seat trial](../seat/). The tests inject missing, contradictory, stuck and lost contacts and compare the loom with the controller design. Measure bounce, both switch edges and the time to stop with the real mechanism. Keep actuator power isolated during manual checks.
