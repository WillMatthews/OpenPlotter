# Cabinet · A4 / 01

[Raised lift-off glazing](../cad/glazing/) integrates the ledges and stops into the two trims. Use its smaller acrylic sizes for the hand-feed trial. The original flush dimensions below depend on the hinge supporting the rear edge continuously.

[Cabinet print packs and illustrated bed maps](../cad/printset/) · [Full-width panels and cut lists](../cad/panels/)

![Left end of the control panel](panel.png)

The warm shell frames a graphite control strip. The orange Load key and three diagonal stripes pick out the paper entry side. The rear vents echo the intake slots below the badge. Keep the satin surface on the broad panels and reserve gloss for the smoked acrylic. The label, LED and spirograph print are Blender artwork. The image is a design study, not a photograph of a working plotter.

## Fit and service

The cabinet is 418 wide and 129 high including 5 mm feet. The base is 250 deep with keys projecting a further 2.5 at the front. Reserve extra room on the left for connectors. On an adjustable shelf allow at least 260 clear height for the lid and **more than the longest pen plus 72 mm**. To withdraw a long pen, allow another sleeve length or remove the lid. Use the front of the shelf as the datum.

The window slopes 7° up towards the back. Order two polished rectangular 3 mm smoked acrylic pieces, **359 × 102** for the window and **359 × 32** for the removable front insert. A full-length pen does not fit below the closed insert. Lift the insert off before installing it. The uncovered band extends from about Y −23 to +9. A slim vertical pen at Y −9 can travel along this opening. Keep the insert fitted for storage. All dimensions in mm.

1. For this cabinet shorten the M1 deck at the rear to Y +205 (244 deep) and move the front riser centre to Y −29. Keep its leading edge flush below the slot. Test the paper with the housing off.
2. Print the [panel set](../cad/out/case/) flat in PETG. Print one of each file. The longest sides span 250 so a 256 bed leaves just 3 per side for margins. Check the slicer's exclusion zones and disable a wide brim. Try a single key in the fascia first.
3. Dry-fit against [the cabinet STEP](../cad/out/case/cabinet.step). Bond like-coloured panel halves on a flat surface using internal offcut straps spanning the 0.4 centre gaps. Maintain a 312 × 7 clear throat. Keep glue, joints and screw heads away from the paper path. Fit the dark end fillers between the upper and lower strips.
4. Fit the shell as a lift-off unit. Use six 4 mm thick spacers between the sides and base. Side holes are at 20, 124 and 230 from the front, 6 up from the bottom of the board. Trial-fit the side inlet openings against the chosen sockets before drilling the base. Keep the mechanism mounted to the base.
5. Prototype a flexible tape hinge across the rear window edge and clear adhesive ledges under the side lips to support the glazing. Add finger tabs at the ends of the insert. Lift it before swinging the main window open. With no motion enabled, check for contact at the hinge and through the full pen stroke. Add a positive lid stay before servicing.

## Rebuild and limits

Run from the repo root with the environment from the README.

```sh
.cad-env/bin/python cad/case.py
blender -b --python-exit-code 1 -P cad/studio.py
```

The script checks the closed shell against the standard drive, paper at three locations and the main window at 1°, 30°, 60° and 85°. It checks exported mesh edges, orientation and bed bounds. The assembly omits hinges, ledges, fasteners, switch backs, seals, cable routing and joint straps. Verify those on the prototype. The keycaps are cosmetic geometry until switch mounts are selected. The cabinet still needs an integrated carriage clearance check. Leave room for print tolerances before bonding. The shell is not a rated guard.
