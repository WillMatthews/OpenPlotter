# Integrated motion study

[Combined STEP](../cad/out/motion/assembly.step) · [Print studies](../cad/out/motion/) · [Generator](../cad/motion.py)

The first physical prototype should still prove the bare Y drive. This second model checks how the rail, a 10 mm pen, lift, cabinet and pinch wheels fit together before ordering a carriage.

## Working envelope

The conservative area is **260 × 195 mm** on landscape A4. Centre the paper across the shaft. Pen centre is Y −9, raised and lowered through the removable strip. Register the rear edge at +198. The front starts at −12. Commanded Y195 leaves the rear edge at +3. The resulting front and rear margins are 3 and 12. Test edge lift on both stocks.

CAD X −130 to +130 corresponds to machine X2 to X262. X −132 is the nominal switch trip. This leaves 18.5 on each side, including room for the 11 mm wide pinch wheels and pen body. Do not widen the profile to the original 280 until the pen and guide clear the wheels throughout the stroke. The case study showed that the lift hardware needs more room than the pen tip.

## Interfaces

- Mount the 350 mm 2020 beam above the two identical printed stands, centre Y58 and Z84. Print two copies of left_stand. Position a 350 mm MGN12 rail on the front face. Allow adjustment for squareness. The [MGN12H block dimensions](https://www.hiwin.fr/medias/sys_master/hiwinDocumentMedia/hc6/ha0/14745346572318/HIWIN%20CATALOGUE%20LINEAR%20GUIDEWAYS.PDF?attachment=true#page=135) give a 20 × 20 M3 pattern. Measure thread engagement against the delivered block. The STEP simplifies the rail and saddle to their occupied envelopes.
- Place the X motor below the left shelf and the idler above the right one. Pulley centres X ±181, Y86. The nominal GT2 pitch length is 764 mm. Buy open belt with extra tail for the clamp. Straight spans in CAD omit the pulley wraps. Locate and attach the over-beam belt link in the carriage notch, then measure lid clearance. The thin printed link is a shape trial. Check bending under tension before choosing metal or revising it.
- Size the split adapter to the measured pen barrel, with the generator accepting 7–12 mm. Dry-fit a 14 mm sliding section into the 14.5 bore, relieve high spots, and set the tip against a scrap sheet with the lift at rest. Use a removable tie around the neck. Check gravity return at several positions. The virtual 4 mm stroke represents about 27° on an 8.5 mm horn. Set pulse endpoints on the bench.
- The floating pen requires removing the smoked insert. Centre the carriage before lifting the paper arms. Unload the spring tension before servicing.

Run `.cad-env/bin/python cad/motion.py` to validate both lift endpoints at the switch, centre and right limit, then export. This checks nominal solids, not a continuous sweep. The detailed switch bracket, stand fixings, belts at the clamp, servo tabs and spline, horn compliance, harness, spring hooks and fastener heads still need fitting. Measure belt-link clearance especially closely, as the nominal gap is under 1 mm. Do not start a full print or power motion on the strength of the model alone.
