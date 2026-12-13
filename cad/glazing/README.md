# Raised lift-off window

[![Smoked glazing seated between bone side trims, retained by six graphite turn buttons](overall.png)](assembly.pdf)

[Two A4 assembly sheets and gauge](assembly.pdf) · [STEP](glazing.step) · [Print beds](../printset/glazing.zip) · [Bed map](../printset/glazing.pdf) · [Left](lipL.stl) · [Right](lipR.stl) · [Turn button × 6](turn.stl)

**For the hand-fed cabinet, I would try this cover first.** One flat print per side carries both panes, sets the pen slot and stops the glazing sliding downhill. The acrylic sits 2.5 mm higher than the original design. The large pane lifts out for service, so it needs no flexible hinge, stay or separate bonded ledges. Only the narrow front strip needs removing to fit the generic pen.

## Cut and fit

![Exploded right edge, with the buttons highlighted in orange](detail.png)

1. Use **357 × 99 × 3 mm** smoked cast acrylic for the rear window and **357 × 28 × 3 mm** for storage. Both are plain rectangles. Use the [original roof and sill](../../docs/enclosure.md). Replace both original lips on hand bed 01. Keep sideL. For the sheet version omit both cut lips. The two new print beds estimate **35.37 g and 3 h 23 min** in total before subtracting the old parts. Allow six M3 × 8 socket screws. The [slicer check](../printset/usage-changes.csv) used no support on either bed.
2. With power isolated and the pen and sleeve out, align both trims on the existing 7° incline. Fit the 24 mm wide outer rim to the side wall. The sill meets the small 0.5 mm extension at its front end. Dry fit. Check 360 between the inside faces and the support plane at all four corners before bonding. Test the material joint and thread on scrap. Check sag after fitting, warming and storing the panel.
3. Check the 2.5 pilots, 6.2 deep, then cut M3 threads without breaking through. Use a suitable bottoming tap. Check actual engagement and leave room at the bottom for the screw. Each 3 mm button pivots on a screw with 5 nominal engagement. Leave enough friction to keep position. Reject play, lifted threads, creep, binding or self-loosening.
4. Point the long ends along the incline towards the front. Lower the large pane straight towards its seat, perpendicular to the incline. Turn the four corresponding tabs across the edges. With 3 mm stock they clear the top by 1.3 and overlap 4.5 horizontally at the centreline of each tab when the pane is centred. Do not clamp the acrylic. Check the narrow insert the same way for storage. Aim for 1.5 lateral and 0.5 longitudinal clearance per edge. At full lateral displacement the narrowest nominal bearing is 2.5. Measure the actual stock and both diagonals. Check warm expansion and unintended disengagement.
5. Remove the front strip **before installing a pen**. Leave its two tabs parallel to the trim. Keep it off with the FS90 upright fitted. Before removing a pane, release all corresponding tabs. Allow space to grip the material. Use a clean suction handle if needed. The sweep assumes 40 mm straight extraction. Keep hands, tools and loads off the pane during plotting.

## Why the raised seat matters

The centre of the belt link passes very close to the window. A rigid fit check alone misses bowing. The results below use the contact corner at Y28.5, Z98 with the carriage centred. A negative gap predicts interference. All distances are normal to the glazing in mm.

| 3 mm acrylic, self-weight | Rigid gap | Sag at link | Gap after sag |
|---|---:|---:|---:|
| Original with both ends supported | 0.963 | 1.031 | −0.068 |
| Original with continuous rear hinge support as well | 0.963 | 0.187 | 0.776 |
| Raised, with just the two ends supported | 3.463 | 1.009 | **2.454** |

[Perspex cast sheet properties](https://www.perspex.co.uk/Perspex/media/General/technical-library/Typical%20Physical%20Properties/Perspex-Acrylic-Typical-Physical-Properties.pdf#page=1) give typical density 1.19 g/cm³ and flexural modulus 3210 MPa. The [plate calculation](plate.py) uses an assumed Poisson ratio of 0.35 and a linear isotropic thin plate under the normal component of gravity. It follows the [Lévy solution for rectangular plates](https://elearning-2023.it.auth.gr/pluginfile.php/20504/course/overviewfiles/Timoshenko%281959%29.%20Theory%20of%20Plates%20and%20Shells..pdf?forcedownload=1#page=220). The X ends are simply supported along their full length, conservatively spaced at the outer edges. The front is free. The rear is either free or simply supported. Sixteen odd sine modes agree with 64 within 0.000001 mm at the sampled points. This is numerical agreement only.

The independent [beam screen](sag.py) puts the raised pane at 1.018 mm sag. With assumed 2.7 stock, 2200 MPa modulus and a seat 0.5 low, its remaining gap is 1.13. An extra **2 N** line load across the depth at midspan can cause contact even at nominal stiffness. Check gap through the whole stroke with the machine unpowered. Include the real fasteners and cables. Aim for at least 1 mm remaining after warm soak, as a proposed bench criterion. The models exclude thermal warping, user loads in the plate analysis, impact, joint failure and long-term creep. This is a dust cover, not a rated guard.

## Verification

The [audit](audit.py) reads back 20 STEP solids and the three print meshes. It checks retained and released states, bounds the quarter turns against the panes, checks normal extraction prisms on both MKS rail variants at X −132 and +130 and runs the original continuous carriage envelopes plus the rigid FS90 additions against the replacement parts. The tabs are symmetric, their pivot bores are concentric and their 14 mm bounding radii cannot reach another pivot's sweep. The button underside intentionally bears on the trim. The screw dimensions model thread cores without helical detail. Separate the generic pen from the insert for storage. The checks exclude the new lead terminations, tool access, adhesive, hand clearance and batch attachment.

```sh
python -m cad.glazing.plate
python -m cad.glazing.sag
python checks/run.py cad/glazing
PYTHONPATH=cad python cad/glazing/audit.py
PYTHONPATH=cad python cad/glazing/scene.py
PYTHONPATH=cad python cad/glazing/book.py
```
