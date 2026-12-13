"""Generate the A3 field assembly set. All drawing and model distances in mm."""

import argparse
import json
from math import hypot
from pathlib import Path

import views
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

PAPER = Path(__file__).resolve().parents[1] / "docs" / "assembly.pdf"
INK = "#182D37"
TEAL = "#006E70"
ACCENT = "#B43A13"
PALE = "#EAF2F0"
MID = "#BDCCCB"
WHITE = "#FFFFFF"
SUB = "#4A6068"


def label(x, y, s, size=3, color=INK, bold=False, align="left"):
    font = "Helvetica-Bold" if bold else "Helvetica"
    pdf.setFillColor(HexColor(color))
    pdf.setFont(font, size)
    {
        "left": pdf.drawString,
        "right": pdf.drawRightString,
        "center": pdf.drawCentredString,
    }[align](x, y, s)


def rect(x, y, w, h, color):
    pdf.setFillColor(HexColor(color))
    pdf.rect(x, y, w, h, stroke=0, fill=1)


def pen(color, width=0.23):
    pdf.setStrokeColor(HexColor(color))
    pdf.setLineWidth(width)


def line(a, b, color=TEAL, width=0.22):
    pen(color, width)
    pdf.line(*a, *b)


def circle(x, y, r, color):
    pdf.setFillColor(HexColor(color))
    pdf.circle(x, y, r, stroke=0, fill=1)


def tag(x, y, s):
    circle(x, y, 3.4, TEAL)
    label(x, y - 1.06, s, 3, WHITE, True, "center")


def arrow(at, towards):
    x, y = at
    dx, dy = towards[0] - x, towards[1] - y
    d = hypot(dx, dy)
    u, v = 2.5 * dx / d, 2.5 * dy / d
    p = pdf.beginPath()
    p.moveTo(x, y)
    for k in (-0.235, 0.235):
        p.lineTo(x + u + k * v, y + v - k * u)
    p.close()
    pdf.setFillColor(HexColor(TEAL))
    pdf.drawPath(p, stroke=0, fill=1)


def dim(a, b, offset, s, vertical=False):
    if vertical:
        x = (offset, a[1])
        y = (offset, b[1])
    else:
        x = (a[0], offset)
        y = (b[0], offset)
    for pt, end in ((a, x), (b, y)):
        line(pt, end, TEAL, 0.16)
    line(x, y)
    arrow(x, y)
    arrow(y, x)
    pdf.saveState()
    pdf.translate((x[0] + y[0]) / 2, (x[1] + y[1]) / 2)
    if vertical:
        pdf.rotate(90)
    w = stringWidth(s, "Helvetica-Bold", 3) + 3
    if w + 5 > hypot(x[0] - y[0], x[1] - y[1]):
        pdf.translate(0, 3.8)
    rect(-w / 2, -1.9, w, 3.8, WHITE)
    label(0, -1, s, 3, TEAL, True, "center")
    pdf.restoreState()


def view(name, cx, cy, ratio):
    curves = json.loads((views.CACHE / f"{name}.json").read_text())
    xx, yy = zip(*(p for path in curves for p in path))
    dx = cx - ratio * (max(xx) + min(xx)) / 2
    dy = cy - ratio * (max(yy) + min(yy)) / 2

    def point(x, y):
        return dx + ratio * x, dy + ratio * y

    path = pdf.beginPath()
    for curve in curves:
        path.moveTo(*point(*curve[0]))
        for xy in curve[1:]:
            path.lineTo(*point(*xy))
    pen(INK, 0.205)
    pdf.drawPath(path, stroke=1, fill=0)
    assert 12 < dx + ratio * min(xx) < dx + ratio * max(xx) < 295, name
    assert 35 < dy + ratio * min(yy) < dy + ratio * max(yy) < 258, name
    return point


def balloon(point, x, y, n):
    line(point, (x, y), TEAL, 0.35)
    circle(*point, 0.9, TEAL)
    tag(x, y, str(n))


def caption(x, y, s):
    label(x, y, s, 2.85, SUB, True)


def start(n, title, subtitle, reference):
    pdf.scale(mm, mm)
    pdf.setLineJoin(1)
    pdf.setLineCap(1)
    pdf.bookmarkPage(str(n))
    pdf.addOutlineEntry(title, str(n))
    rect(12, 265, 3, 18, ACCENT)
    label(20, 275, title, 8.4, INK, True)
    label(20, 265.8, subtitle, 3.6, SUB)
    label(406, 278, "OPENPLOTTER     /     A4", 4.2, INK, True, "right")
    label(
        406,
        267.5,
        f"ASSEMBLY     OP-{n:02d}     /     REV A",
        3.45,
        TEAL,
        True,
        "right",
    )
    line((12, 260), (408, 260), INK, 0.45)
    line((296, 34), (296, 260), MID)
    line((12, 34), (408, 34), INK, 0.45)
    label(13, 24, "PROTOTYPE    /    FIT STUDY", 3.3, ACCENT, True)
    label(
        13,
        15,
        "Dimensions in mm    /    A3 landscape    /    Use written dimensions. Verify actual hardware before drilling.",
        3.1,
        SUB,
    )
    label(406, 24, reference, 3.3, INK, True, "right")
    label(
        406,
        15,
        "Modelled geometry only    /    Unverified on hardware",
        3.1,
        SUB,
        False,
        "right",
    )
    caption(305, 249, "ASSEMBLY ORDER")


def notes(rows, check):
    y = 237
    for i, (title, body) in enumerate(rows, 1):
        tag(308.5, y + 1, str(i))
        label(316, y, title, 3.75, INK, True)
        y -= 6.1
        for s in simpleSplit(body, "Helvetica", 3.35, 89):
            label(316, y, s, 3.35, SUB)
            y -= 4.9
        y -= 6
    lines = simpleSplit(check, "Helvetica", 3.3, 89)
    h = 19 + len(lines) * 4.7
    assert y > 38 + h, (y, h)
    rect(304, 40, 103, h, PALE)
    label(311, 48 + h - 19, "CHECK BEFORE CONTINUING", 3, TEAL, True)
    for i, s in enumerate(lines):
        label(311, 42 + h - 19 - i * 4.7, s, 3.3, INK)
    pdf.showPage()


def installation():
    start(
        1,
        "Shelf layout",
        "Right elevation   /   Front and sheet exit on the left. Wall rails on the right.",
        "README.md    /    cad/out/batch.step",
    )
    v = view("fullside", 150, 146, 0.45)
    dim(v(-287, -26), v(-40, -12), 51, "247")
    dim(v(-40, -12), v(210, -12), 51, "250")
    # Overall vertical datum from tray shoe to loaded paper.
    dim(v(-287, -26), v(240, 330), 20, "356", True)
    line(v(-40, -26), v(270, -26), ACCENT, 0.65)
    line(v(-286, -26), v(-45, -26), ACCENT, 0.65)
    balloon(v(-22, -13), 122, 105, 1)
    balloon(v(-181, -18), 67, 105, 2)
    balloon(v(240, 290), 244, 237, 3)
    balloon(v(-9, 197), 121, 195, 4)
    caption(30, 244, "01   /   BATCH CONFIGURATION     9 : 20")
    caption(
        30,
        39,
        "Red line marks the required support planes. Allow extra height above the stack for loading.",
    )
    notes(
        [
            (
                "Set the cabinet datum",
                "Place the 400 × 250 base with its front edge flush to the shelf. Leave 320 clear depth behind that edge, including the magazine. Allow 418 width plus connector space.",
            ),
            (
                "Support the catcher",
                "Place a 9 mm spacer board under the cabinet feet. Support the 247 projection independently. Shim below the floor and leave the stepped shoes clear. Test on a bench first.",
            ),
            (
                "Leave room to load",
                "Reserve 450 clear height. The top of a loaded stack is 356 above the shoe underside. Check the brackets and wall rails with a cardboard mock-up.",
            ),
            (
                "Keep the pen removable",
                "Lift out the narrow insert before fitting the pen. Check clearance with the window open, including the cable loop and any room needed to withdraw the pen.",
            ),
        ],
        "No shelf load rating is implied. Confirm support and restraint before an elevated trial. Assemble the single-wheel jig first. Add batch modules only after proving single sheets.",
    )


def hand():
    start(
        2,
        "Single-wheel jig",
        "Hand drive   /   Fit bearings and roller on a test strip before building the full shaft.",
        "docs/jig.md    /    cad/out/jig/jig.step",
    )
    view("jig", 84, 184, 0.96)
    a = view("jigside", 223, 184, 1)
    dim(a(-53, -8), a(53, -8), 130, "106")
    dim(a(-25, 62.4), a(27, 62.4), 242, "52")
    dim(a(-53, 0), a(0, 46), 161, "46", True)
    balloon(a(-34, 54), 177, 222, 1)
    balloon(a(-25, 17), 182, 159, 2)
    balloon(a(0, 62), 221, 230, 3)
    balloon(a(27, 62), 271, 230, 4)
    balloon(a(0, 46), 252, 165, 5)
    f = view("jigfront", 80, 82, 0.9)
    dim(f(-43, -8), f(43, -8), 39, "86")
    view("axle", 224, 78, 1.55)
    caption(24, 250, "01   /   ASSEMBLED")
    caption(163, 250, "02   /   RIGHT SIDE     1 : 1")
    caption(33, 124, "03   /   FRONT")
    caption(166, 119, "04   /   PINCH AXLE     EXPLODED")
    caption(
        163,
        38,
        "Locknut    /    washer    /    roller    /    bush    /    arm    /    axle",
    )
    notes(
        [
            (
                "Set the decks",
                "Tap the cheek and deck pilots M4. Fit the decks facing inwards with four M4 × 20 screws from below. Leave 18 between the lips.",
            ),
            (
                "Fit the adjuster",
                "Slide the M4 nut into the clevis. Insert the fifth screw from below. Leave 4 under the clevis. Fit the lower M3 × 10 pin before the right cheek if access is tight.",
            ),
            (
                "Assemble the pinch",
                "Insert the M4 × 30 axle from the right. Use a 3.5 bush and 1 washer on the inner race only. Fit the upper M3 × 14 spring pin.",
            ),
            (
                "Set the pivot",
                "Fit the M5 × 35 pivot through arm, 6 bush and right cheek. Face both 608 pockets out. Fit four M4 × 20 screws loosely.",
            ),
            (
                "Centre the grit",
                "Slide the Ø8 shaft through bearings and centre collar. Add 1.5 outer shims, collars and split wheel. Fit its M3 × 20 clamp. Attach the spring last.",
            ),
        ],
        "Allow 0.1 end play per side. Start with light preload. Index one turn on a 15 × 160 scrap strip. Nominal travel is 52.15 at Ø16.6. Reverse and compare marks.",
    )


def drive():
    start(
        3,
        "Paper drive",
        "Y axis   /   Standard 3:1 layout. Base top is Z zero. The shaft projects onto X0, Y0.",
        "docs/bench.md    /    docs/base.pdf",
    )
    v = view("m1top", 150, 169, 0.59)
    caption(20, 249, "01   /   PLAN     DECK REMOVED")
    dim(v(-200, -40), v(200, -40), 84, "400")
    dim(v(-200, -40), v(-200, 210), 21, "250", True)
    dim(v(-143, 0), v(143, 0), 143, "286   TRACK CENTRES")
    balloon(v(110, 112), 241, 202, 1)
    balloon(v(-171, 0), 42, 103, 2)
    balloon(v(186, 66), 282, 183, 3)
    balloon(v(143, 0), 250, 106, 4)
    f = view("m1front", 150, 56, 0.44)
    dim(f(-200, 0), f(-171, 46), 51, "46", True)
    caption(21, 69, "02   /   FRONT")
    notes(
        [
            (
                "Mark the base",
                "Use the separate full-size base template. From the front left corner locate cheek centres at X29 and 371, each 24 and 63 from the front. Fit four countersunk M4 × 25 screws loosely.",
            ),
            (
                "Align the bearings",
                "Seat two 608 bearings in the outward-facing pockets. Fit the Ø8 × 400 shaft and two grit wheels. Check parallel to the front edge before tightening the cheeks.",
            ),
            (
                "Align the belt",
                "Place both pulleys at X +186. Fit the 20T driver and 60T shaft pulley with a 220 mm GT2 belt. For economy use two 20T pulleys and a 180 mm belt.",
            ),
            (
                "Set both pinch arms",
                "Centre the Ø16 × 11 pinch rollers over the grit faces at X ±143. Fit pivots and equalise spring load at X ±156, Y -25. Rotate by hand with the arms down.",
            ),
        ],
        "Test both tracks with the same stock. A diameter mismatch causes skew. Fit shaft retainers clear of the pulley and confirm the retaining screws stay below the grit surface.",
    )


def deck():
    start(
        4,
        "Deck and transmission",
        "Right elevations   /   The motor centre changes with the reduction ratio.",
        "docs/bench.md    /    cad/out/rig.step    /    cad/out/economy.step",
    )
    v = view("m1side", 151, 200, 0.88)
    caption(24, 251, "01   /   STANDARD     20T TO 60T")
    dim(v(-40, -12), v(0, 46), 152, "40")
    dim(v(0, 46), v(65.85, 26), 152, "65.85")
    dim(v(-40, 0), v(-39, 54.1), 29, "54.1", True)
    balloon(v(112, 27), 196, 224, 1)
    balloon(v(151, 54), 223, 242, 2)
    balloon(v(0, 46), 58, 245, 3)
    balloon(v(66, 26), 146, 214, 4)
    u = view("econ", 151, 91, 0.88)
    caption(24, 135, "02   /   ECONOMY     20T TO 20T")
    dim(u(0, 46), u(67.082, 26), 44, "67.08")
    dim(u(67, 26), u(210, 0), 272, "26", True)
    notes(
        [
            (
                "Level the risers",
                "Use three 296 × 12 × 52.1 supports, centred at Y -30, +112 and +198 on the bare rig. Move the front one to -29 inside the cabinet.",
            ),
            (
                "Cut the sheet support",
                "For M1 use a 300 × 246 × 2 deck starting at Y -39. Shorten to 244 for the cabinet. Open a 16 × 24 notch in each side at the shaft. Smooth all paper-facing edges.",
            ),
            (
                "Set the crown",
                "Use the measured grit diameter. At Ø16.6 the crown is 54.3 above the base. Shim the deck 0.2 below it. Check the 11 × 6.4 sensor window at X0, Y +10.",
            ),
            (
                "Fit the motor",
                "Align the hub and belt. Use four M3 screws and washers matched to the motor. Adjust the slots for light tension. Fit guards before powered trials.",
            ),
        ],
        "At 200 steps per turn and 16 microsteps, start at 184.083 steps/mm with reduction or 61.361 direct. Calibrate under load. The nominal values describe command resolution.",
    )


def rail():
    start(
        5,
        "Cross rail and belt",
        "X axis   /   Align the rail parallel to the paper shaft before fitting the saddle.",
        "docs/motion.md    /    cad/out/motion/assembly.step",
    )
    v = view("xtop", 152, 197, 0.57)
    caption(25, 250, "01   /   PLAN     DRIVE ON LEFT")
    dim(v(-181, 88), v(181, 88), 234, "362   PULLEY CENTRES")
    dim(v(-175, 44), v(175, 44), 156, "350   GUIDE")
    balloon(v(-157.5, 40), 82, 167, 1)
    balloon(v(0, 44), 130, 167, 2)
    balloon(v(169, 58), 277, 176, 3)
    balloon(v(-181, 88), 27, 227, 4)
    balloon(v(50, 94), 197, 225, 5)
    caption(25, 135, "02   /   FRONT     STANDS MOUNT FROM BELOW")
    f = view("xfront", 152, 87, 0.57)
    dim(f(-157.5, 0), f(157.5, 0), 45, "315   STAND CENTRES")
    dim(f(157.5, 0), f(175, 82), 281, "82", True)
    notes(
        [
            (
                "Fit the pair of stands",
                "Mount through the base with flush M3 screws at X ±154.5 and ±160.5, Y39.5. Tap the 2.5 pilots. Both ledges face the wall.",
            ),
            (
                "Set beam and rail",
                "Fit the 350 long 2020 beam at Y58, Z82. Fix through the stands with M5 hardware. Align the 350 MGN12 rail on the front face.",
            ),
            (
                "Fix the shelves",
                "Place the shelf bolts at X ±169 in the same lower T-slot. Verify the T-nuts clear the stand bolts. Check both shelves for twist.",
            ),
            (
                "Install pulleys",
                "Place the motor beneath the left shelf. Hub down. Add the right idler on its spacer. Align at X ±181, Y88 with the belt midplane at Z87.",
            ),
            (
                "Route the open belt",
                "Allow extra over the 764 pitch path. Feed the ends to the front clamp. Fit the carriage before trimming. Check retention under load.",
            ),
        ],
        "Move gently to both ends with power off. Include the actual switch, cable and screw heads. The nominal nearest stand gap is 1.5. Stop on binding or any lid contact.",
    )


def lift():
    start(
        6,
        "Carriage and floating pen",
        "Manual pen change   /   Front, right and separated views. Remove the glazing insert first.",
        "docs/motion.md    /    docs/sweep.md",
    )
    f = view("pinfront", 56, 152, 1)
    v = view("pinside", 139, 152, 1)
    view("lift", 242, 152, 1.06)
    caption(21, 248, "01   /   FRONT     1 : 1")
    caption(91, 248, "02   /   RIGHT     1 : 1")
    caption(201, 248, "03   /   EXPLODED")
    dim(f(0, 54.4), f(0, 198), 23, "143.6   REFERENCE", True)
    dim(v(-9, 54.4), v(-9, 87), 82, "32.6", True)
    balloon(v(39, 82), 156, 83, 1)
    balloon(v(81, 87), 186, 146, 2)
    balloon(f(24, 85), 68, 157, 3)
    balloon(f(0, 94), 42, 165, 4)
    balloon(f(0, 60), 41, 66, 5)
    caption(
        27,
        47,
        "Tip at Z54.4     /     4 lift     /     Shoulder underside at Z87     /     Pen axis at Y -9",
    )
    notes(
        [
            (
                "Attach the saddle",
                "Fit four M3 screws on the 20 × 20 block pattern. Check 3 thread engagement and free rail travel.",
            ),
            (
                "Clamp the belt",
                "Tap the 2 mm link and plate pilots M2.5. Fit two M2.5 × 6 at the front and two M2.5 × 8 at the back jaw. Retain both belt ends.",
            ),
            (
                "Fit the lift servo",
                "Strap the servo into its seat. Set the horn contact radius to 8.05. A nominal 28.8 degree rotation raises the pen by 4. Calibrate both endpoints.",
            ),
            (
                "Size the collar",
                "Select a 7 to 12 straight grip. Slide the Ø14 adapter through the Ø14.5 guide. Set the shoulder 32.6 above the tip. Secure the neck clear of the horn.",
            ),
            (
                "Check the nose",
                "Keep the first 0.5 within Ø1 and the next 15.5 within Ø8. With the arms closed, check the left pinch clearance through homing travel.",
            ),
        ],
        "Verify the nib drops freely at every X position. The belt link has only 0.96 nominal clearance under the window. Check again after tensioning and fitting the harness.",
    )


def enclosure():
    start(
        7,
        "Cabinet and glazing",
        "Manual housing   /   Retain the removable insert for storage and move the fascia forward for batch operation.",
        "docs/enclosure.md    /    cad/out/case/cabinet.step",
    )
    view("shell", 153, 187, 0.355)
    caption(23, 251, "01   /   EXPLODED     SIDE PANELS AND WINDOW LIFT CLEAR")
    f = view("casefront", 153, 76, 0.49)
    dim(f(-209, -12), f(209, -12), 38, "418")
    dim(f(-209, -17), f(-209, 112), 38, "129", True)
    balloon(f(-206, 50), 35, 103, 1)
    balloon(f(-100, 48), 89, 117, 2)
    balloon(f(111, 79), 210, 118, 3)
    balloon(f(8, 109), 160, 117, 4)
    balloon(f(192, 103), 264, 118, 5)
    notes(
        [
            (
                "Space the cheeks",
                "Use three 4 mm spacers on each side. Locate fixings 20, 124 and 230 from the front and 6 above the underside of the base. Check the left sockets.",
            ),
            (
                "Keep the throat open",
                "Join matched halves on a flat board. Bridge the 0.4 centre gaps on the inside with offcuts. Preserve the 312 × 7 clear feed opening.",
            ),
            (
                "Test the controls",
                "Fit the Load, Pause and Pen keys loose. Check switch depth and lead clearance. The batch fascia sits 46 farther forward on the exit cover.",
            ),
            (
                "Seat the glazing",
                "Use a 359 × 102 × 3 smoked window and a removable 359 × 32 × 3 front strip. Polish edges. Leave the strip out while plotting.",
            ),
            (
                "Check the hinge",
                "Trial tape at the rear edge. Support the glazing on ledges under the lips. Fit a stay and test the 85 degree opening by hand.",
            ),
        ],
        "Check the 250 long sides against the slicer exclusion zones. Confirm the enclosure lifts off without pulling wires or disturbing the rail. Keep vents open.",
    )


def feed():
    start(
        8,
        "Top-loading magazine",
        "Optional module   /   Sheet stock enters vertically. Guide and drive packages require bench fitting.",
        "docs/feeder.md    /    docs/transport.md",
    )
    v = view("feedside", 79, 146, 0.55)
    f = view("feedfront", 211, 151, 0.36)
    caption(16, 250, "01   /   RIGHT CUTAWAY")
    caption(133, 250, "02   /   FRONT")
    dim(v(240, 120), v(240, 330), 122, "210", True)
    dim(f(-148.5, 330), f(148.5, 330), 229, "297")
    dim(v(145, 65), v(230, 106), 44, "85")
    balloon(v(240, 240), 82, 200, 1)
    balloon(v(230, 137), 79, 158, 2)
    balloon(v(230, 106), 135, 116, 3)
    balloon(v(226, 58), 90, 69, 4)
    balloon(v(145, 68), 32, 116, 5)
    caption(143, 71, "Station centres    /    CAD Y, Z in mm")
    for i, t in enumerate(
        [
            "Pick      230, 137",
            "Separate      230, 106",
            "Transfer      145, 64.2 down    /    67.4 parked",
        ]
    ):
        label(144, 62 - i * 6, t, 3.3, SUB)
    notes(
        [
            (
                "Replace the rear panels",
                "Fit the slotted backs and magazine cheeks. Check the 301 clear width. Place the pressure plate behind ten sheets of one 80 gsm stock.",
            ),
            (
                "Index the picker",
                "Align both pick tyres with the openings in the front datum. Park the flats clear. Set the stack bottom at Z120 with the faces square.",
            ),
            (
                "Fit separator pads",
                "Match pad force left and right. Hand-feed one marked sheet. Repeat with a pair and check the second remains behind.",
            ),
            (
                "Set the guide",
                "Join the two inner and two outer guide halves with smooth seams. Check the 1.25 channel through the quarter turn. Measure the pull force.",
            ),
            (
                "Match the relay",
                "Lower the transfer wheel onto paper supported by the deck. Release it before reversing the grit drive. Verify the rear edge reaches Y +198.",
            ),
        ],
        "Drives, preload and release mechanisms remain provisional. Stop for any double feed, buckle or missed edge. Diagrams omit sensors, linkage and harness.",
    )


def catcher():
    start(
        9,
        "Output catcher",
        "Optional module   /   Check support, handoff and dry time with sacrificial sheets.",
        "docs/tray.md    /    docs/sag.md",
    )
    t = view("traytop", 151, 185, 0.41)
    caption(24, 250, "01   /   PLAN")
    dim(t(-179.8, -287), t(179.8, -287), 116, "359.6")
    dim(t(179.8, -287), t(179.8, -43), 244, "244", True)
    balloon(t(139, -20), 231, 249, 1)
    balloon(t(-156, -120), 63, 212, 2)
    balloon(t(-140, -61), 76, 242, 3)
    balloon(t(0, -170), 151, 156, 4)
    balloon(t(133, -246), 222, 135, 5)
    caption(29, 103, "02   /   SUPPORTING")
    caption(167, 103, "03   /   DROPPING")
    f = view("trayfront", 84, 73, 0.30)
    view("trayopen", 222, 73, 0.30)
    dim(f(-96, 53.9), f(96, 53.9), 96, "192")
    dim(f(-156, 50), f(156, 50), 46, "312")
    notes(
        [
            (
                "Join the floor halves",
                "Align the top ribs. Fit the stepped shoes with four M4 countersunk screws per side. Mark the base through the rear holes. Support the floor independently.",
            ),
            (
                "Fit the wings",
                "Run the two Ø4 × 240 hinge pins through the barrels. Check the flat surfaces sit 0.4 below the grit crown. Remove burrs at both entries.",
            ),
            (
                "Fit the exit nip",
                "Install Ø16 × 11 idlers at X ±140 on Ø4 pins. Align the Ø16 × 10 tyres directly above on the Ø8 × 390 shaft. Leave the shaft raised while plotting.",
            ),
            (
                "Hand over the sheet",
                "Wait for ink to dry. Park at Y195. Lower exit tyres, release grit pressure and advance the last 64 by hand. Check tail release before lifting the drive.",
            ),
            (
                "Drop and confirm",
                "Open both wings to 90 degrees. Confirm one sheet settles flat, then close. Stop at ten. Check the stack before each return.",
            ),
        ],
        "Test long-grain paper over a 192 gap before printing. A soft sheet may collapse through it. Open wings leave 7 above a flat 1 mm stack. Test curl and contact in person.",
    )


def schedule():
    start(
        10,
        "Parts and fitting schedule",
        "Assembly references   /   Select one transmission. Dimensions refer to nominal stock before fitting.",
        "docs/builds.csv    /    docs/batch-bom.csv    /    docs/jig.md",
    )
    rows = [
        (
            "02",
            "1",
            "Hand fixture",
            "13 printed items, single plate",
            "Keep the preload clevis adjustable",
        ),
        (
            "02",
            "9",
            "Base screws",
            "M4 × 20 socket head",
            "Four deck, four cheek, one adjuster",
        ),
        (
            "02",
            "1 set",
            "Pivot and axle",
            "M5 × 35 and M4 × 30",
            "Locknuts. Retain running clearance",
        ),
        (
            "02",
            "1 set",
            "Pins and clamp",
            "M3 × 14, × 10 and × 20",
            "Tap the lower clevis. Lock upper and clamp",
        ),
        (
            "03",
            "1",
            "Base",
            "400 × 250 × 12",
            "Flat board. Use the M1 drilling template",
        ),
        (
            "03",
            "4",
            "Cheek fixings",
            "M4 × 25 countersunk",
            "Each side at Y -16 and +23",
        ),
        (
            "03",
            "1 + 2",
            "Shaft and bearings",
            "Ø8 × 400 and 608 bearings",
            "8 × 22 × 7. Test the pocket coupon",
        ),
        (
            "03",
            "2 pairs",
            "Grip sets",
            "Ø16.6 × 8 grit, Ø16 × 11 pinch",
            "Check actual loaded travel per turn",
        ),
        (
            "04",
            "1 set",
            "Y transmission",
            "20T driver, 60T driven, 220 loop",
            "Or 20T driven and 180 loop for economy",
        ),
        (
            "04",
            "3 + 1",
            "Risers and deck",
            "296 × 12 × 52.1 and 300 × 244 × 2",
            "Cabinet dimensions. Bare rig depth 246",
        ),
        (
            "05",
            "4 + 4",
            "Stand and slot fixings",
            "M3 base and M5 T-slot hardware",
            "Check nut length against slot access",
        ),
        (
            "05",
            "1 set",
            "Rail and support",
            "350 MGN12, MGN12H, 350 beam",
            "20 × 20 section. Use one block",
        ),
        (
            "06",
            "4",
            "Saddle screws",
            "M3 on 20 square centres",
            "Confirm thread depth on actual block",
        ),
        (
            "06",
            "2 + 2",
            "Belt link and jaw",
            "M2.5 × 6 and M2.5 × 8",
            "Tap 2 mm pilots",
        ),
        (
            "07",
            "2",
            "Glazing",
            "359 × 102 and 359 × 32",
            "3 thick. Remove the short piece to plot",
        ),
        (
            "08",
            "3",
            "Magazine shafts",
            "Ø8 × 316, 316 and 334",
            "Leave cutting allowance from 1 m stock",
        ),
        (
            "09",
            "1 + 2",
            "Exit drive and hinges",
            "Ø8 × 390 and two Ø4 × 240",
            "Check axle retainers and end float",
        ),
        (
            "09",
            "8",
            "Shoe to floor",
            "M4 countersunk, Ø4.5 clear",
            "Recess underside hardware in support",
        ),
    ]
    for i, row in enumerate(
        [("OP", "QTY", "ITEM", "SIZE OR TYPE", "FITTING NOTE"), *rows]
    ):
        y = 244 - 10.55 * i
        if i % 2 == 0:
            rect(14, y - 3.2, 273, 10.55, INK if i == 0 else PALE)
        for x, end, s in zip((18, 34, 54, 111, 192), (32, 52, 109, 190, 286), row):
            assert stringWidth(s, "Helvetica-Bold", 3.1) < end - x, s
            label(x, y, s, 3.1, WHITE if not i else INK, i == 0 or x == 54)
    notes(
        [
            (
                "Start with the jig",
                "Its bearings, experimental collars, pinch, spring and shaft can be reused. Quantities describe each stage. Avoid buying the same parts twice.",
            ),
            (
                "Pick a configuration",
                "The reduced and direct Y drives use the same base holes. Rail drawings apply to the modelled MGN12 version. A V-slot substitute needs new mounts.",
            ),
            (
                "Confirm unknowns",
                "Match screws to actual thread depth, nut clearance and support thickness. Verify springs, motor bosses and real hubs before ordering a batch.",
            ),
            (
                "Use the worksheets",
                "This table is an assembly aid. The pricing worksheets cover controls and additional hardware. Mark any substitutions against the drawing revision.",
            ),
        ],
        "The drawings do not release the machine for manufacture. Hubs, linkage, wiring, position sensing, supports and restraint still require prototypes.",
    )


def build():
    global pdf
    pdf = Canvas(
        str(PAPER), pagesize=(420 * mm, 297 * mm), invariant=1, pageCompression=1
    )
    pdf.setTitle("OpenPlotter | A4 assembly studies | Revision A")
    pdf.setAuthor("OpenPlotter")
    for page in (
        installation,
        hand,
        drive,
        deck,
        rail,
        lift,
        enclosure,
        feed,
        catcher,
        schedule,
    ):
        page()
    pdf.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reuse-views",
        action="store_true",
        help="Layout edits only. Requires unchanged CAD.",
    )
    if not parser.parse_args().reuse_views:
        views.build()
    build()
