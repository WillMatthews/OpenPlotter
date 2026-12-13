# Did both grit cams pass the peak?

**J11 adds one normally open detector per keyed cam on the pocket machine.** Keep the [arm contacts](../limits/) as well. The arm can be high at 18° of cam travel, while the cam can spring back until it passes roughly 24.55°. Each additional switch reads the straight flank of its own cam. Target electrical closure at **28.5°**, with the mechanism stopped at 30°.

![Three cam positions, pilot location and target closing and release bands](contacts.svg)

[STEP overlay](cam.step) · [Left shoe](shoe_L.stl) · [Right shoe](shoe_R.stl) · [Left drill guide](guide_L.stl) · [Right drill guide](guide_R.stl)

The signal labelled “locked” is local angle evidence. A loose key, fractured cam, slipping nut, jammed switch or broken linkage can still compromise holding. Verify actual wheel clearance, spring condition and both stops manually. **Bench only. No physical qualification or unattended operation.**

## Parts and wiring

* Two [Panasonic ESE-11SV1 switches](https://www.digikey.co.uk/en/products/detail/panasonic-electronic-components/ESE-11SV1/137809), the same type used for the nine position contacts. At the DigiKey UK listing of £0.32 each before VAT, two cost about £0.77 including VAT. If buying all eleven together, the quoted ten-piece rate of £0.263 gives about £3.47 including VAT before delivery. Verify the quote first.
* Two [Accu SSB-M2-8-A2 button screws](https://www.accu.co.uk/socket-button-screws/8084-SSB-M2-8-A2) with 3.5 mm diameter × 1.3 mm head envelope. Use two [M2 Form A washers](https://www.westfieldfasteners.co.uk/A2-Washer-M2.html), 2.2 bore × 5 OD × 0.30 mm. Measure actual thickness and thread length. Avoid substituting tall socket caps.
* Fit the [CAMS lead](../loom/wires.csv) with one XHP-3 on [transport board B](../transport/README.md#cable-map). Use 26 AWG flexible leads. J11.1 ground branches to two common terminals through the insulated splice. J11.2 `RIGHT_OP` is **left** cam, P1.0. J11.3 `RIGHT_CL` is **right** cam, P1.1. The board names come from the wing variant. Never attach wing contacts in parallel. Both signals have 10 kΩ pull-ups to 3.3 V. Each pressed contact sinks about 0.33 mA.
* Use the [Panasonic mounting diagram on p. 2 and terminal diagram on p. 5](https://industrial.panasonic.com/cdbs/www-data/pdf/ATB0000/ATB0000C14.pdf). The tab pair closest to the plunger is common. Confirm by continuity. Use one tab from each group, insulate unused metal and strain-relieve the leads on the fixed cheek. Dress along the sloping tongue toward its upper end, then outward over the cheek before routing down a stationary wall clear of the belt, pinch axle, grip cam, panel and carriage. Check all leads through both extremes. The CAD reserves local solder space only.

## Fit on a loose cheek

Disconnect power, including USB. Unload and support the [release assembly](../../docs/release.md) before removing arms, springs or shaft hardware. Lay both cheeks out with the front edge marked. All dimensions below are in mm. X increases to the right, Y towards the wall and Z upwards.

1. Print the two handed shoes flat as supplied. Use a fine nozzle, solid tongues and dimensional test coupons. Preserve the narrow webs around the tabs. Check the 1.6 tongue, four Ø1.15 holes and the Ø1.30 boss hole against the delivered switch. Keep the switch supported, with the plunger end nearer the bottom of the cheek. The long body axis runs almost vertically.
2. Fit the corresponding removable guide against the **inner face** of each bare cheek, with the lips over its top and front. Clamp to avoid movement. Mark the pilot through the guide. Check directly against both edges before drilling. Centre is 11.337 behind the front edge and 9.917 below the top, Y −11.663 Z64.083. These are CAD coordinates. Actual adjustment is by slot and measurement.
3. Remove the guide. Drill one Ø1.6 blind pilot per cheek, **6.2 deep from the inner face**, towards the outside. Use a depth stop, clear chips, test an M2 × 0.4 bottom tap and screw in a spare print first. Confirm usable thread depth exceeds the nominal 4.9 engagement. Prevent breakthrough and bottoming. The [STEP](cam.step) contains the switches and their hardware only. Apply the two pilots to the existing cheeks when overlaying.
4. Test the terminals and fit the switch before final assembly. Support the switch independently while soldering and protect the plastic from heat. Keep the mechanism free of flux and adhesive. The cheek-side pad at the slot bears directly on |X|166. The small lower pad leaves 0.20 for a final rigid adhesive joint. Fit the M2 washer and screw from the arm side while the arm is off. Start the slot centred. Mark the position. Adjustment may require removing the arm again.
5. With the actual cam on the shaft, slide the shoe along its slot and remeasure. Moving it towards the rear and up delays closure. Stay within **±0.50** measured along the slot from centre. A 0.1 mm shift changes the trigger by about 0.42°. Keep the shoe aligned so the plunger is square to the flank at 28.5°. Check that neither the body nor plunger catches any corner. Once calibrated, secure the lower pad against rotation with a tested thin rigid bond. Keep the screw and retest after cure.
6. Reinstall the arms, then repeat under spring load. The gap to the side of the arm at |X|160 is only 0.45 nominal. Inspect for rub marks, switch side loads, loose tabs and lead movement. Confirm both cams return freely, both wheels clear by at least 1.5 mm when open, and both wheels actually grip in the down state. Inspect mark alignment before and after each session.

## Why the setting matters

The [geometry](fit.py) starts at Y −15.5 Z40.5, on the release rod. At 28.5°, the cam axis is inclined 15.5° from vertical towards the front. The switch tip is 13.5 along that axis. The mounting face is 11.75 from the cam centreline, made up of 4.00 of half-width and 7.75 switch height at closure. The plunger is normal to the straight face at that angle. For angle difference d from 28.5°, the contact envelope reaches 4 sec(d) + 13.5 tan(d) + 0.5 |tan(d)| along the normal. Subtract this from 11.75 and limit extension to 8.50.

| Cam | Nominal plunger height | Reading |
|---|---:|---|
| 24.55° | 8.500 | Free at peak arm lift |
| 25.17° | 8.500 | First touch, still electrically open |
| 26° | 8.314 | Must be electrically open on return |
| 28.5° | 7.750 | Nominal make |
| 30° | 7.382 | Stop, 1.282 reserve before full stroke |

The [switch data](https://industrial.panasonic.com/cdbs/www-data/pdf/ATB0000/ATB0000C14.pdf) gives 350 mN maximum at full travel. With the largest local slope at the stop this adds under 5 N·mm per side in a frictionless model. The [release calculation](../../cad/out/release/screen.json) gives about 59 N·mm nominal tendency towards the open stop for both cams together. The heavy case already lacks this tendency. Recheck actual holding torque including plunger friction and the separate arm switches. Do not rely on the sign of an ideal torque calculation to retain the mechanism.

**A correct switch can legitimately refuse to close.** The nominal stacked allowances for key clearance, torsion at peak torque and stop play leave only 2.09° beyond peak, about 26.64° locally. The heavy allowance is smaller. Confirm angular travel independently at each toe. Measure the nuts and use the [key coupon](../../cad/out/release/key_coupon.stl), reduce backlash, correct phase and find the source of binding if either toe falls short. Do not advance the switch threshold to hide missing travel. Recheck the over-centre geometry with real hardware after any adjustment.

## Acceptance and failure checks

1. Start unpowered with separate continuity readings. Then observe active-low bits in [transport diagnostics](../../firmware/diagnostic/) with actuator supplies disconnected. Test each contact alone. Disconnect each signal and then the common, and check for shorts, stuck signals and reversed sides. An open signal is indistinguishable from an unplugged switch while at rest.
2. Record a slow closed → open → closed sweep. Measure each cam angle independently of the lever, for example on a test fixture with a camera normal to each cam face. Correct lens distortion and scale in the cam plane. Fit the shaft centre and the centre of the round toe. In rectified machine Y,Z coordinates the toe-centre displacement should have length 21.2. The [angle helper](calibrate.py) computes 44° minus atan2(−ΔY, ΔZ). A 0.1° angle error corresponds to only 0.037 mm transverse error. Establish actual uncertainty, including timing skew, before trusting the readings. If a face is hidden, use a clear bench fixture or independent reference. A motor encoder cannot substitute.
3. Use one CSV per sweep with this exact header. Record synchronised elapsed milliseconds, angles in degrees and the two **closed flags** (1 means contact closed). Keep successive samples within 50 ms and 0.5°. Aim for 0.05° steps near transitions. Separately inspect fast bounce with a logic analyser. A slow capture can miss short glitches.

```text
elapsed_ms,left_deg,left_closed,right_deg,right_closed
```

4. Run `python3 electronics/cam/calibrate.py sweep.csv --uncertainty 0.12` using the measured angular uncertainty in place of the example. Require one make between **28.1 and 28.9°** and one release between **26.5 and 28.9°** on descent, including sample spacing and uncertainty. The checker rejects missing times, reversed motion beyond the uncertainty interval, extra transitions and short strokes. These are proposed acceptance bands. Return hysteresis is unverified. An example 0.35 mm differential and ±0.08 mm setting error fit the nominal limits. An excessive differential can leave an unsafe late release.
5. Repeat at least 50 times, then warm and with the loom and case installed. Require both signals open at rest and both closed at the physical stops. During loading and outfeed, check both J11 indications **and** the independent J12/J13 arm positions. Recheck retained state and disagreement on return. In the [controller test](test_cam.py), stopping either cam at 27° holds before pickup even though its arm could be raised. A shorted switch can still mimic position. Retain independent shutdown and supervised verification.

## Reproduce

Run from the repository root in the same CAD environment as the [position switches](../limits/).

```sh
python electronics/cam/fit.py
python -m electronics.cam.drawing
python -m unittest electronics.cam.test_cam
```

The CAD checks 12 overlay parts against 883 installed entries in draw and 882 in eject. These include the four arm switches, actuator stands, controller boards and existing lead reservations. It verifies pilot depth and the guides, screens the carriage envelope and checks 227 motion intervals on the mirrored arm, axle, follower and cam geometry at three slot settings. Twenty-four plunger checks cover intentional contact. Four STL meshes and 12 STEP solids are read back. This excludes cable flex, printed variation, switch wear, actual drill accuracy and adhesive strength. The synthetic timing tests include two distinct contact offsets and an assumed 0.20 mm release differential.
