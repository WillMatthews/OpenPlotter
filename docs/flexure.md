# A second pen lift to test against the sleeve

![Sliding pen sleeve beside the parallel leaf spring alternative](hardware/lifts.jpg)

[Pen down STEP](../cad/out/flexure/lift_0.step) · [Raised STEP](../cad/out/flexure/lift_4.step) · [Print pair](../cad/out/flexure/) · [Spring calculations](../cad/out/flexure/spring.json)

The [plain sleeve](pens.md) is still the first build. If the tip moves sideways under light alternating pressure, substituting two parallel spring strips removes the sliding gap. Both strips bend together when the existing servo lifts the shoulder. The pair guides the clamp while leaving the pen vertical in the ideal model. The new risks are bond reliability, spring fatigue, vibration and a small rearward movement with lift. Keep both versions for comparison.

## Parts and trial sequence

1. Print the alternative bracket and one 10 mm grip. Use the same rail block, link, jaw, horn and servo. The new bracket replaces the sleeve carriage. This prototype bonds the grip to the moving ends of the leaves. Slide the pen out for a same-diameter change. Changing grip size requires a spare assembled bracket.
2. Use two matched **32 × 12.7 × 0.05 mm** spring strips with smooth edges. [HPC's feeler strip table](https://shop.hpceurope.com/pdf/gbPDFauto/CLQassortiment.pdf#page=1) lists the width and thickness. Obtain samples or offcuts before buying an entire roll. Match the temper, modulus, cyclic stress rating and joint method to the supplier's actual stock.
3. At zero lift place the front tongue and rear bracket pads in the same planes, Z71 and Z83.5 above the base. Leave 22 between their facing ends. The pen centre is at Y -9, the tongue ends at +4 and the fixed pad starts at +26. Locate the two strips on the **outside** faces with 5 overlap on each pad. Bond in a square jig with equal, thin bond lines. Keep adhesive clear of the free span, split and pen bore. CAD represents dry contact. Test coupons for peel, creep and loss of adhesion before fitting above the deck.
4. The pen tip should just touch paper at zero deflection. Lower the horn slightly past contact so the holder can settle under gravity. The STEP shows the onset of contact. Verify this additional horn travel by hand. Limit lift to 4. Leave room for 0.45 movement toward the wall, a tie head and the flexing cable.
5. Run 100 slow manual lifts off the plotter. Inspect edges, both bond ends and the neutral position. Compare left/right tip movement under the same reversing drag with the original sleeve. Record settling time, warm drift and residual set. Only progress to repeated bench cycling after the parts remain aligned. A detached or kinked strip, peeling, binding, or a repeat spread above 0.10 mm stops the trial.

## Nonlinear spring screen

Each leaf is treated as an inextensible plane elastica with zero end angles, specified rise and a free horizontal endpoint. The vertical reaction is the unknown. Both leaves share the load equally. The 193 GPa modulus is nominal. The CAD uses a faceted version of the calculated centreline. [Research on parallel leaf-spring flexures](https://doi.org/10.1016/j.precisioneng.2012.11.008) discusses the change in support stiffness with displacement. This reduced calculation omits twist, off-centre lift loads, residual stress and compliance of the plastic or bond.

| Lift | Rearward motion | Pair reaction | Peak bending stress |
|---:|---:|---:|---:|
| 0.1 mm | 0.00027 mm | 0.0058 N | 6 MPa |
| 1 mm | 0.027 mm | 0.058 N | 60 MPa |
| 2 mm | 0.109 mm | 0.116 N | 120 MPa |
| 3 mm | 0.247 mm | 0.176 N | 181 MPa |
| 4 mm | 0.441 mm | 0.238 N | 243 MPa |

At full lift each end sees about 1.28 N mm bending moment. For an assumed 20 g moving mass, the horn must overcome about 0.435 N before acceleration or friction. With an 8.05 mm arm this is about 3.5 mN m. Thickness matters more than width. Changing 0.05 to 0.06 raises the reaction by 73%. A rough small-motion vertical frequency for that mass is 8.5 Hz. Measure settling before reducing dwell.

At the flat position, a 0.14 N paper drag along Y acting 22.85 below the strip pair's midplane gives roughly 0.33 N maximum axial load on one leaf, allowing for direct shear and moment. The isolated straight Euler loads span 0.52 N pinned to 2.08 N fixed. This difference makes joint restraint important. These static comparisons cannot establish fatigue life or allowable stress.

Rebuild with `.cad-env/bin/python cad/flexure.py` then `PYTHONPATH=cad .cad-env/bin/python -m unittest cad.test_flexure`. The generator checks the closed cabinet without the removable insert, the rail, arms down and a Ø12 reference grip with narrow nose. It samples five heights at left overtravel and both endpoints at centre and right. The verified [continuous sweep](sweep.md) applies only to the original carriage.
