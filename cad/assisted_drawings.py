"""A3 supplement to the common assembly set."""

import argparse

import drawings as d
from drawings import balloon, caption, dim, notes, start, view


def base():
    start(
        11,
        "Base and controls",
        "Work from the front edge of the 400 x 250 base. Check purchased hole patterns before drilling.",
        "ASSISTED   /   BASE   +   SERVICE",
    )
    caption(16, 249, "01    TOP VIEW    /    FRONT EDGE BELOW    /    1 : 2")
    b = view("a_base", 128, 176, 0.5)
    dim(b(-200, 210), b(200, 210), 243, "400")
    dim(b(200, -40), b(200, 210), 240, "250", True)
    balloon(b(-156, -25), 17, 104, 1)
    balloon(b(-120, 88), 48, 214, 2)
    balloon(b(-180, 109), 18, 200, 3)
    balloon(b(111, -29), 203, 104, 4)
    caption(16, 95, "02    FRONT SUPPORT AND REMOVABLE BOARD")
    view("a_sled", 151, 67, 0.34)
    notes(
        [
            (
                "Anchor both springs",
                "Two Ø4.5 through at X 44 and 356 from the left, 15 from front. Recess underneath Ø8.4 to depth 4. Use a depth stop and check remaining stock.",
            ),
            (
                "Drill for the sled",
                "Use the separate electrical template at actual size. Four Ø3.5 holes at 80 and 184 from left, 62 and 128 from front. Mount with M3 x 18 from below.",
            ),
            (
                "Guide the power lead",
                "Pilot Ø2.5 to depth 9 from above at (20, 149) and (62, 87.5) from front left. Fit saddle screws before laying cable.",
            ),
            (
                "Leave the vent clear",
                "Three Ø4 through, 11 from front at 119, 224, 311. Fit the vented riser. Confirm the intake stays open.",
            ),
            (
                "Install the board",
                "Tap four M2.5 pilots. Confirm the USB, card and plug positions. Seat with M2.5 x 6 and trial removal with the lever installed.",
            ),
        ],
        "This view combines the optional control holes. Use the electrical guide for drilling. Confirm clearances to the shelf and all screw heads.",
    )


def grip():
    start(
        12,
        "Grit-wheel release",
        "Use the angled lever and the left wall with two control patterns. Both pinch springs remain independent.",
        "ASSISTED   /   GRIP",
    )
    caption(
        16, 248, "01    LEFT END    /    LOCAL EXPLODED VIEW    /    HOUSING OMITTED"
    )
    view("a_grip", 149, 185, 0.93)
    caption(16, 109, "02    CLAMPED    /    LEVER DOWN")
    caption(159, 109, "03    OPEN    /    30° FROM CLAMPED")
    view("a_down", 78, 72, 0.93)
    view("a_up", 221, 72, 0.93)
    notes(
        [
            (
                "Make the controls compatible",
                "Use sideL_both from relay_lift. Use the revised lever from release. Its long end starts 24° below horizontal.",
            ),
            (
                "Prepare one M6 rod",
                "Cut 410. Test all six plain nuts on the thread. Check the 10 AF key fit on a coupon. Fit the lever hardware and bored cheeks before closing the frame.",
            ),
            (
                "Fit both cams",
                "Fit each cam over its key nut, with washer and jam nut inboard. Keep both round toes in phase. Confirm the Ø8 sleeves turn freely around the stud.",
            ),
            (
                "Set the slotted stop",
                "Use the Ø6 x 9 sleeve, M4 x 25, two washers and locknut. Clamp against the sleeve. The handle must still turn.",
            ),
            (
                "Balance the two pinch arms",
                "Fit both clevises and springs. Check each wheel turns freely. Measure the loaded and released gaps while the carriage is centred and lifted.",
            ),
        ],
        "Rotate slowly by hand. Aim for at least 2 mm open on each track. Stop on binding, fastener motion, loss of clearance or unequal release.",
    )


def wheels():
    start(
        13,
        "Tube drives and treads",
        "Four driven tubes share one D insert. Build the pickup first and confirm real grip on a single scrap sheet.",
        "ASSISTED   /   ROLLERS",
    )
    caption(16, 248, "01    INDEXED PICKUP    /    FRONT ELEVATION    /    SENSOR LEFT")
    v = view("a_axle", 154, 216, 0.74)
    dim(v(-158, 141), v(158, 141), 236, "316   TUBE")
    dim(v(-80, 127), v(80, 127), 193, "160   TRACKS")
    caption(16, 176, "02    RIGHT END    /    INSERT, CRADLE AND MOTOR")
    view("a_drive", 143, 134, 2)
    caption(16, 88, "03    PICKUP FLAT    /    RIGHT VIEW")
    f = view("a_pick", 71, 62, 2.3)
    dim(f(230, 137), f(237.6, 137), 74, "7.6")
    for i, (stage, length, tyres) in enumerate(
        [
            ("STATION", "CUT", "RINGS PER TRACK"),
            ("Pickup", "316", "5 x 15 x 2"),
            ("Separator", "316", "5 x 16 x 2"),
            ("Transfer", "334", "5 x 16 x 2"),
            ("Exit", "358", "3 x 12 x 2"),
        ]
    ):
        for x, val in zip((130, 184, 213), (stage, length, tyres)):
            d.label(x, 81 - 9 * i, val, 3.3, d.TEAL if not i else d.INK, i == 0)
    notes(
        [
            (
                "Prepare the shafts",
                "Cut and deburr Ø8 x 1 tube. Check straightness and bush fit before bonding. Keep solid steel for the precision grit drive.",
            ),
            (
                "Seat the rings",
                "Use five grooves per input hub. Place both pickup flats toward the stack. Reject any twisted ring, flat spot or exposed core.",
            ),
            (
                "Centre each pair",
                "Use X ±80 at all three input stations and ±140 at exit. Dry-fit collars, spacers and bearings before adding end fittings.",
            ),
            (
                "Align the D insert",
                "Fit the 11 long spigot into the right end. Leave the 0.8 flange against the tube. Check runout with the adhesive cured and the socket clean.",
            ),
            (
                "Mount the motor",
                "Fixed cradles for pickup, separator and exit. Slotted cradle for transfer. Fit both ties. Keep motor loads off the shaft and allow moving leads to flex.",
            ),
        ],
        "Confirm that one indexed pickup reaches the separator 14 mm away. Measure the actual stop under pressure. An unloaded turn cannot verify paper advance.",
    )


def sensors():
    start(
        14,
        "Roller angle feedback",
        "Left end of each tube. The pickup and separator use an extra thrust spacer. Keep both lift assemblies free.",
        "ASSISTED   /   SENSOR",
    )
    caption(
        16, 248, "01    FIXED SHAFT    /    EXPLODED FROM LEFT    /    SUPPORT OMITTED"
    )
    view("a_sensor", 151, 189, 2.12)
    caption(16, 122, "02    BOARD    /    LEFT VIEW")
    v = view("a_pcb", 79, 81, 3.25)
    dim(v(-240.16, 130.65), v(-219.84, 130.65), 41, "20.32")
    dim(v(-240.16, 130.65), v(-240.16, 143.35), 25, "12.70", True)
    caption(149, 122, "03    FIXED END    /    FRONT VIEW")
    view("a_gap", 216, 81, 3.2)
    notes(
        [
            (
                "Prepare the shaft end",
                "Use a 2.3 thrust spacer on each fixed shaft only. Set tube projection at 2.5. Fit the Ø5.85 stem and check concentricity.",
            ),
            (
                "Capture the magnet",
                "Fit a diametric Ø6 x 2.5 button in the cap. Verify retention on a trial piece. Secure small magnets and keep them away from children.",
            ),
            (
                "Centre the carrier",
                "Tap both M3 pilots on 18.5 centres. Seat the carrier with two M3 x 6 screws. Centre on the cap with the printed tool. Remove the tool before rotation.",
            ),
            (
                "Seat the sensor board",
                "Chip toward magnet. Tap the four Ø1.6 pilots M2. Fit M2 x 6 screws and confirm 1.5 nominal face gap. Check actual connector orientation.",
            ),
            (
                "Test through the stroke",
                "Route leads away from cams. Check a full turn and both lift positions. Repeat with covers installed. Log field status along with raw angle.",
            ),
        ],
        "Aim for less than 0.15 lateral offset. Check the actual sensor limits. The AS5600 measures tube rotation. Retain the independent paper detectors.",
    )


def relay():
    start(
        15,
        "Transfer lift",
        "Form the first handoff on the deck. Check bare slider motion before fitting the springs and motor.",
        "ASSISTED   /   TRANSFER",
    )
    caption(16, 248, "01    RIGHT TOWER    /    EXPLODED")
    view("a_relay", 95, 143, 1.25)
    caption(187, 248, "02    FRONT")
    t = view("a_relay_face", 222, 179, 1.05)
    dim(t(158.5, 0), t(158.5, 67.4), 260, "67.4   RAISED", True)
    caption(187, 106, "03    LEFT DIAL    /    AT STOP")
    view("a_dial", 222, 72, 1.28)
    notes(
        [
            (
                "Locate both towers",
                "Bolt the matched supports at X ±158.5, Y 137 and 153. Fit journal plates inboard. Leave the caps loose until the slide moves freely.",
            ),
            (
                "Build the slider pair",
                "Seat two 688ZZ bearings, 8 x 16 x 5. Bearing seats face in. Check the shims contact the inner race only. Centre the 334 long tube between stops.",
            ),
            (
                "Phase both cams",
                "Use M4 threaded rod, 400 long, six 7 AF nuts and three washers. Install the left dial. Match both high points before tightening.",
            ),
            (
                "Add the return springs",
                "Use 15.88 free length and 0.18 N/mm as a starting point. Measure both pressures with actual wiring and the sensor fitted before choosing the left shim.",
            ),
            (
                "Clamp the drive",
                "Fit the slotted motor cradle with two M3 x 10 and 0.5 washers. Confirm the moving shaft reaches Z 64.2 under load and 67.4 at park.",
            ),
        ],
        "Allow for the 3.257 peak lift before the 127° stop. Confirm both sides pass the peak and each clears the page by at least 2.8.",
    )


def exit_page():
    start(
        16,
        "Exit lift and catcher",
        "Leave the wings supported in the closed position. Test the two slides before adding their driving tube.",
        "ASSISTED   /   EXIT",
    )
    caption(16, 248, "01    GUIDE CUTAWAY    /    RIGHT END")
    view("a_exit", 80, 175, 1.24)
    caption(163, 248, "02    RIGHT SLIDE    /    RAISED")
    v = view("a_exit_face", 222, 175, 3.35)
    dim(v(-74, 57.4), v(-74, 90.4), 157, "33", True)
    dim(v(-74, 57.4), v(-48, 57.4), 108, "26")
    caption(
        16,
        93,
        "03    GUARDS ABOVE INSTALLED POSITION    /    LEFT LOCK AND RIGHT MOTOR CAP",
    )
    p = view("a_exit_front", 151, 68, 0.58)
    dim(p(-140, 46.3), p(140, 46.3), 40, "280   WHEEL CENTRES")
    notes(
        [
            (
                "Check the integrated guides",
                "Use the exit floors. Fit the identical slides with tapped M3 pilots facing out. Centre an 8 x 12 x 8 plain bush in each.",
            ),
            (
                "Thread the bare tube",
                "Insert the 358 tube through one end. Add a collar, both ring hubs and the second collar before entering the other slide. Centre hubs at X ±140.",
            ),
            (
                "Insert the camshaft",
                "Place both lobes down through the rectangular ports. Pass Ø4 x 396 through cams, cheeks and collars. Verify both ends rise 5 together. Check bonds on scrap.",
            ),
            (
                "Fit motor and sensor",
                "Attach the right motor to the slide with M3 x 10. Lift and lower with the sensor plugged in. Watch the left carrier as it passes the rail.",
            ),
            (
                "Index the knob",
                "Secure the guards. Align the two knob holes horizontally. Use the Ø3 x 16 pin at both stops. Remove it and hold the load while turning 180°.",
            ),
        ],
        "Check idler contact, wire slack and clearance under the lid. Gravity closure can slip if a slider binds. Measure both sides over one sheet.",
    )


def build():
    d.pdf = d.Canvas(
        str(d.PAPER.with_name("assisted.pdf")),
        pagesize=(420 * d.mm, 297 * d.mm),
        invariant=1,
        pageCompression=1,
    )
    d.pdf.setTitle("OpenPlotter | Assisted mechanism | Assembly supplement")
    d.pdf.setAuthor("OpenPlotter")
    for fn in (base, grip, wheels, sensors, relay, exit_page):
        fn()
    d.pdf.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project", action="store_true", help="recalculate the line views from CAD"
    )
    if parser.parse_args().project:
        import assisted_views

        assisted_views.build()
    build()
