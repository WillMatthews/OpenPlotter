# Integrated motion study

[Integrated hand-feed assembly and two-corner drilling templates](../cad/manual/)

![Belt-driven pen axis and enlarged view of the rail carriage](hardware/rail.jpg)

[Combined STEP](../cad/out/motion/assembly.step) · [Print studies](../cad/out/motion/) · [Generator](../cad/motion.py) · [Travel and mounting checks](sweep.md)

Prove the bare Y drive first. This model checks how the X rail, pen lift, cabinet and pinch wheels fit. It shows a 10 mm pen. The [sweep](sweep.md) also checks a 12 mm barrel with a slim nose.

For the positional FEETECH FS90, use the [ear-mounted seat, moving cable guide and reversed pulse trial](pen-drive.md) in place of the generic strap in step 6.

For the hand-fed DLC32 use the [contact switch and beam mount](../cad/hand_home/). The [optical X home option](../electronics/home/) fits the MGN carriage and FS90 seat on the custom Motion board. Follow its separate wiring and homing instructions.

## Working envelope

Use **260 × 195 mm** on landscape A4. Centre the paper across the shaft. The pen centre is at Y −9. Remove the front acrylic strip before fitting the pen. Register the rear edge at +198. The front starts at −12. Commanded Y195 leaves the rear edge at +3. The resulting front and rear margins are 3 and 12. Test edge lift on both paper stocks.

CAD X −130 to +130 corresponds to machine X2 to X262. X −132 is the nominal switch trip. This leaves 18.5 on each side for the pinch wheels and pen body during plotting. Centre the pen carriage, raise the pen and bring the carriage to rest before lifting the loading arms. Close both arms before homing or crossing the page.

## Assembly

1. Mount the 350 mm 2020 beam on two identical printed stands, centre Y58 and **Z82**. Print two of `left_stand` with the ledge pointing towards the rear. The stand pilots are at X ±154.5 and ±160.5, Y39.5, or 79.5 behind the front edge of the base. Tap the 2.5 pilots M3. Fit from below with flush heads and check the frame sits flat. The original paper-drive drilling template covers only the M1 parts.
2. Secure the stands to the lower T-slot at X ±157.5, Y58 with M5 fasteners through the 5.4 holes. Fit the two different motor and idler shelves to the same slot at X ±169. Confirm the nuts fit side by side and do not project past the beam ends. Use short sliding nuts or a shared tapped strip. Verify the shelf resists twist under belt load before powering the machine.
3. Align a 350 mm MGN12 rail on the front face at Z82. The [MGN12H profile](https://www.hiwin.fr/medias/sys_master/hiwinDocumentMedia/hc6/ha0/14745346572318/HIWIN%20CATALOGUE%20LINEAR%20GUIDEWAYS.PDF?attachment=true#page=135) has a 20 × 20 M3 mounting pattern. Mount through the carriage plate with 3 mm thread engagement after allowing for the measured plate thickness. The rail and block are simplified, including clearance for the upper and lower lips.
4. Mount the X stepper under the left shelf and the idler above the right. Pulley centres are X ±181, Y88. Both pitch radii are 20/π, with the 6 mm belt centred at Z87. Fit the driven hub downwards. The right idler needs a bearing, a spacer bringing its underside to Z82 and hardware clamping only the inner race. A 10 mm spacer is shown. Match its diameter to the real bearing.
5. Tap the carriage's central 2 mm pilots M2.5. Bolt the front of the belt link to the carriage with two M2.5 × 6 fasteners. The bridge passes over the saddle. Tap the link's rear pilots M2.5. Use the separate clamp plate and two M2.5 × 8 fasteners, one above and one below the belt. The nominal GT2 pitch path is 764 mm. Buy open belt with extra length and butt the two ends under the clamp before trimming. Check the tail retention against the actual belt thickness and tooth profile. The smooth trial jaw needs a pull test. Check bridge stiffness and the lid gap with the belt tensioned.
6. The servo seat has slots for a retaining strap. Trial-fit the servo and match the supplied horn to the contact envelope. The required effective arm is 8.05 mm from pivot to the centre of a rounded 2.4 mm tip. Its 4 mm rise needs approximately 28.8° rotation. Measure the servo's actual pulse endpoints. Adjust the low position so the pen floats under gravity and can settle onto the page. Keep the high stop clear of the collar slot and the tie.
7. Generate a collar for the actual pen diameter, from 7 to 12 mm. The nose must fit within Ø8 for the first 16 mm above the tip. Dry-fit the 14 mm sliding section in the 14.5 bore. Set the shoulder underside 32.6 above the tip and secure the neck with a removable tie. Position the tie head away from the servo, carriage and sight window. Test gravity return. Leave the smoked insert off during operation.

Run `.cad-env/bin/python cad/motion.py` followed by `.cad-env/bin/python cad/sweep.py` from the repository root. Check actual bracket, spline, switch and cable dimensions against the [sweep limits](sweep.md). These parts remain fit studies pending physical verification.
