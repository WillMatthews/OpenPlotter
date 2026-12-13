"""A4 illustrated bench book for the integrated 350 mm hand feed model."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfgen.canvas import Canvas

HERE = Path(__file__).resolve().parent
CAD = HERE.parent
DOCS = CAD.parent / "docs"
INK = "#15343a"
GREY = "#446064"
ACC = "#ba451c"
TEAL = "#126862"
SOFT = "#e5efea"
WHITE = "#ffffff"
WARM = "#f7f5ef"
RULE = "#b5c7c6"


def rect(x, y, w, h, colour):
    c.setFillColor(HexColor(colour))
    c.rect(x, y, w, h, fill=1, stroke=0)


def line(x, y, x1, y1, col=INK, width=0.3):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(width)
    c.line(x, y, x1, y1)


def text(x, y, s, size=3.2, colour=INK, bold=False, right=False):
    c.setFillColor(HexColor(colour))
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    (c.drawRightString if right else c.drawString)(x, y, s)


def note(x, y, width, head, body):
    text(x, y, head, 3.9, TEAL, True)
    y -= 6.3
    for row in simpleSplit(body, "Helvetica", 3.35, width):
        text(x, y, row, 3.35, GREY)
        y -= 4.75
    if y < 13:
        raise ValueError(head, y)
    return y - 6


def page(n, title):
    c.scale(mm, mm)
    if n != 2:
        rect(0, 0, 297, 210, WARM)
    text(12, 197, "OPENPLOTTER     /     350    +    DLC32", 3.3, TEAL, True)
    text(285, 197, f"LANDSCAPE A4     /     H{n:02d}", 3.3, ACC, True, True)
    text(12, 182, title, 8, INK, True)
    line(12, 176, 285, 176, INK, 0.45)
    line(12, 15, 285, 15, GREY)
    text(12, 8, "DEVELOPMENT HARDWARE    /    DIMENSIONS IN mm", 2.8, GREY, True)
    text(
        285,
        8,
        "PRINT AT 100%   /   VERIFY SCALE"
        if n == 2
        else "UNBUILT   /   USE WRITTEN DIMENSIONS",
        2.8,
        GREY,
        True,
        True,
    )


def image(path, x, y, width, height):
    pic = ImageReader(path.as_posix())
    c.drawImage(pic, x, y, width, height, preserveAspectRatio=True, mask="auto")


def cover():
    page(1, "One sheet, two grit wheels and a 350 mm guide")
    image(HERE / "rail350.png", 12, 54, 176, 115)
    text(
        12,
        45,
        "418 × 250 cabinet   /   260 × 195 travel   /   10 mm pen sleeve",
        4.1,
        INK,
        True,
    )
    text(12, 36, "Versions in this book", 3.6, TEAL, True)
    text(
        12,
        29,
        "Use the Rail 350 print pack, both MKS base templates and the relieved riser on H02.",
    )
    text(
        12,
        23,
        "The front, right wall, sill, lead route and window seats replace earlier cabinet parts.",
    )
    x = 196
    y = note(
        x,
        163,
        89,
        "01    Prove the grip first",
        "Check one wheel on the jig, then test both on the same shaft. Reject marking, a raised seam or inconsistent advance. Run the drive on a secured low bench with guarding and a separate means of stopping motion.",
    )
    y = note(
        x,
        y,
        89,
        "02    Fit the mechanism",
        "Work from H02 to H06 before closing the shell. Use the two full-size base sheets in the appendix. The eight print maps identify the parts on each bed. Use one set only.",
    )
    y = note(
        x,
        y,
        89,
        "03    Qualify a real sheet",
        "Over 200 returns of 180 mm, log both edges at every cycle. Require no more than 0.20 mm spread at either edge including measurement uncertainty. Check skew and one-way scale separately. Repeat with the finished cover.",
    )
    note(
        x,
        y,
        89,
        "04    Stop before batch work",
        "This machine needs manual sheet handling. Record any slip, jam or missed home. Keep the machine off the shelf until the supports, restraint and cable movement have been checked.",
    )
    c.showPage()


def timber():
    page(2, "Front riser   /   full-size end patterns")
    text(
        12,
        165,
        "296 × 52.1 × 12 stock. View from the front. Align each end independently. Both cuts pass through the 12 mm thickness.",
        3.7,
    )
    # Rounded right-hand corners on the open vent. Radius on the original
    # left side falls beyond the stock, matching electrics.riser().
    for x, y, right in ((13, 102, False), (157, 102, True)):
        line(x, y, x + 126, y)
        line(x, y + 52.1, x + 126, y + 52.1)
        a = x + 126 if right else x
        line(a, y, a, y + 52.1)
        if not right:
            c.saveState()
            path = c.beginPath()
            path.rect(x, y, 126, 52.1)
            c.clipPath(path, stroke=0)
            c.setFillColor(HexColor(SOFT))
            c.setLineWidth(0.32)
            c.roundRect(x - 8, y + 10, 60, 26, 4, stroke=1, fill=1)
            c.restoreState()
            text(x + 6, y + 22, "52 × 26    R4", 4, TEAL, True)
            text(x + 3, y + 43, "LEFT    /   VENT", 3.2, INK, True)
            text(x + 71, y + 21, "10 above bottom", 3.4)
            for v in (14, 32):
                line(x + 46, y + v, x + 50, y + v, ACC)
                line(x + 48, y + v - 2, x + 48, y + v + 2, ACC)
        else:
            rect(a - 20, y, 20, 18, SOFT)
            line(a - 20, y, a - 20, y + 18)
            line(a - 20, y + 18, a, y + 18)
            text(a - 3, y + 43, "RIGHT    /   BRANCH", 3.2, INK, True, True)
            text(a - 25, y + 26, "20 × 18   open at bottom", 3.5, TEAL, True, True)
        for hole in [67] if not right else [2, 89]:
            # Right-hand visible length starts at X22. X24 is 2 mm in.
            hx = x + hole
            line(hx, y, hx, y + 20, ACC, 0.42)
            text(hx + 2, y + 3, str((22 if right else -148) + hole), 2.9, ACC, True)
    note(
        13,
        89,
        122,
        "Transfer from the front face",
        "Register the paper against each outside end and the bottom. The centre is omitted. Check the marks against a steel rule. Clear the left vent and right cable branch before drilling. Confirm the right-hand notch stays 17 mm from the nearest pilot centre.",
    )
    note(
        157,
        89,
        126,
        "Drill from the underside",
        "Orange numbers are machine X, measured from the centre. From the LEFT end use 67, 172 and 259 along the length. Centre 6 across the thickness. Drill Ø2.5 to 20 depth, then trial the three 3.5 × 30 screws on scrap. Use the base E marks.",
    )
    for x in (13, 157):
        line(x, 39, x + 100, 39, INK, 0.4)
        for i in range(11):
            line(x + 10 * i, 37, x + 10 * i, 42 if i % 5 == 0 else 40)
        text(x, 30, "100 mm   /   Check before marking", 3.2, INK, True)
    c.showPage()


def frame():
    page(3, "Set the two axes before dressing the leads")
    rect(12, 54, 169, 114, WHITE)
    # Right-up plan, origin at the grit shaft.
    x0, y0, s = 96.5, 76, 0.378

    def panel(x, y, w, d, col):
        rect(x0 + x * s, y0 + y * s, w * s, d * s, col)

    panel(-200, -40, 400, 250, "#ebdfcb")
    panel(-148, -35, 296, 12, INK)
    panel(-148, 106, 296, 12, GREY)
    panel(-148, 192, 296, 12, GREY)
    panel(-175, 48, 350, 20, TEAL)
    panel(-175, 40, 350, 8, INK)
    panel(-200, -4, 400, 8, GREY)
    for sign in (-1, 1):
        panel(sign * 143 - 5, -9, 10, 18, ACC)
        panel(sign * 181 - 8, 80, 16, 16, INK)
        panel(sign * 157.5 - 6, 35.5, 12, 30, ACC)
    panel(-181, 85, 362, 6, GREY)
    panel(-174, 27, 26, 40, ACC)
    text(96, 145, "WALL", 3.2, GREY, True)
    text(30, 131, "Rear supports   Y112 and 198", 3.4, INK, True)
    text(44, 113, "X belt   /   Y88", 3.1)
    text(60, 97, "350    /    Beam at Y58", 3.1, WHITE, True)
    text(42, 82, "Grit shaft   /   Y0", 3.2)
    text(55, 57, "FRONT     /     Deck omitted", 3.1, GREY, True)
    text(12, 44, "Coordinate system", 4, TEAL, True)
    note(
        12,
        36,
        168,
        "X right, Y towards the wall, Z up",
        "Base top is Z0. Its front left is X-200 Y-40. Check a straight shaft and parallel rail before fitting any glazing. Use the MKS templates at the back of this book.",
    )
    y = note(
        190,
        164,
        94,
        "A    Paper drive",
        "Install the cheeks at X±171. Set grit tracks at ±143 and nominal Ø16.6. The upper pressure wheels must run freely. Keep both tread joins flush. Check the 20T driving pulley and 60T shaft pulley line up before applying tension.",
    )
    y = note(
        190,
        y,
        94,
        "B    Beam and carriage",
        "Mount the two stands with ledges rearward. Beam and MGN12 guide centres are Z82. Fit the lower slot nuts for stands X±157.5 and shelves X±169 before closing the ends. Verify the 11.5 pitch on real hardware.",
    )
    y = note(
        190,
        y,
        94,
        "C    X belt",
        "Left motor and right idler centres are X±181 Y88. Align the 6 mm belt at Z87. Allow extra open belt beyond the nominal 764 path. Pull-test the joint under the clamp. Check for rubbing along the entire length.",
    )
    note(
        190,
        y,
        94,
        "D    Home contact",
        "Use the upper slot for the left carrier. Centre nuts at X-168 and -154. Verify the normally open switch trips at pen X-132 and releases after the 2 mm pull-off. Check voltage and approach before any powered trial.",
    )
    c.showPage()


def lift():
    page(4, "Mount the pen and form the moving loop")
    rect(12, 66, 170, 102, WHITE)
    text(18, 158, "FRONT    /    X0    /    PEN RAISED", 3.1, TEAL, True)
    # Orthographic schematic in XZ. Wires are separated for clarity.
    x0, y0, s = 105, 27, 0.72

    def part(x, z, w, h, col):
        rect(x0 + x * s, y0 + z * s, w * s, h * s, col)

    part(-100, 90, 191, 4, INK)
    part(-14, 71, 28, 14, GREY)
    part(-5, 62, 10, 125, INK)
    part(10, 81, 23, 12, TEAL)
    part(38, 79.5, 4.5, 67, GREY)
    part(-31, 104, 73, 7, GREY)
    part(18, 120, 10, 27, INK)
    part(20, 97, 11, 10, TEAL)
    part(27, 136, 11, 10, TEAL)
    c.setStrokeColor(HexColor(ACC))
    c.setLineWidth(1.7)
    p = c.beginPath()

    def pt(x, z):
        return x0 + x * s, y0 + z * s

    p.moveTo(*pt(20, 102))
    p.lineTo(*pt(-63.5, 102))
    p.curveTo(*pt(-88.83, 102), *pt(-88.83, 140), *pt(-63.5, 140))
    p.lineTo(*pt(27, 140))
    c.drawPath(p, stroke=1, fill=0)
    text(18, 140, "Moving land    X27   Z140", 3.1, ACC, True)
    text(18, 88, "Fixed land    X20   Z102", 3.1, ACC, True)
    text(58, 112, "R19", 4, ACC, True)
    text(139, 148, "Stock plug", 3.2, INK, True)
    line(137, 147, 126, 130)
    text(139, 76, "FS90", 3.2, TEAL, True)
    line(139, 78, 124, 88)
    text(
        18,
        71,
        "Y-29 rolling plane. The stock loop behind the pen is omitted.",
        2.9,
        GREY,
    )
    note(
        12,
        56,
        170,
        "Check the stroke with the power off",
        "Use a slim 10 mm pen. The first 16 mm above the point must fit an 8 mm nose gauge. Set the shoulder underside 32.6 above the point. Check the tie misses the servo and the sleeve drops freely. Sweep with both pressure arms closed.",
    )
    y = note(
        190,
        164,
        94,
        "1    Seat and horn",
        "Bolt the ear mount with two M2 × 8 on 27 centres. Confirm pulse direction without a horn. A left-pointing arm turns clockwise to lift. Aim for 8.05 radius and a rounded 2.4 tip. Never force an endpoint.",
    )
    y = note(
        190,
        y,
        94,
        "2    Plug on the carriage",
        "Fit the mast at X40.5 Y2 relative to the pen. Fit the rack behind and the tab in front. Lace the factory plug upright, Z120 to 147. Return the pigtail at Z111 to X53. A lower route can strike the fixed clamp.",
    )
    y = note(
        190,
        y,
        94,
        "3    Moving strip",
        "Form the U towards the left. Allow 233.69 free length and 11 each end on 0.4 PET. Keep the three conductors parallel and free to slide. Deburr all edges. Use two caps with two M2 × 8 each. Keep splices and ties out of the bend.",
    )
    note(
        190,
        y,
        94,
        "4    Check travel",
        "Check left approach, centre and right with the real wire. Look for pulling, chafing and plug movement. Do not trap the cable under the smoked panel. Test continuity during repeated cycles.",
    )
    c.showPage()


def cable():
    page(5, "Route power down the right side")
    image(HERE / "return.png", 12, 60, 172, 111.8)
    text(12, 53, "Cutaway   /   Front and right trim removed", 3.7, TEAL, True)
    note(
        12,
        44,
        172,
        "Measure at the servo during a lift",
        "A 650 mm extension at 0.060 ohm/m, 200 mm stock lead at 0.15 ohm/m and 0.08 ohm contacts leave just 4.826 V at 0.8 A from 5.00 V. A 50 mV source dip fails this screen. Check startup, reversals and warm operation. Stop below 4.8 V.",
    )
    y = note(
        191,
        164,
        94,
        "1    Gather on the sill",
        "Dress the round return to the right. Use the deeper channel. Lace at X70 and 145, then turn down at X193 Y-29 through the sleeved 8 mm opening in the right trim.",
    )
    y = note(
        191,
        y,
        94,
        "2    Fit the supply",
        "Use the four slots on the inside of the right wall and an insulating backer. Allow 33 × 16 × 5.7 for the bare buck module. Output up. Verify the real terminals, insulation, mechanical restraint and heat. Keep lacing out of the belt.",
    )
    y = note(
        191,
        y,
        94,
        "3    Pass the clevis",
        "Hold the branch just behind the face, centre Y-33.75 at Z9.5. The 3.8 bundle has 0.35 nominal clearance each side. At X136 turn towards the wall and pass through the open right notch in the riser.",
    )
    note(
        191,
        y,
        94,
        "4    Finish the loom",
        "The route ends inside the reserved loom space. Fit appropriate protection, disconnect and restraints. Verify common ground, signal pin and a separate regulated supply before connecting the servo. Keep the mains adapter outside.",
    )
    c.showPage()


def close(fitted=False):
    page(6, "Close, service and load by hand")
    rect(12, 85, 173, 82, WHITE)
    text(
        18,
        157,
        "FRONT ELEVATION    /    PRINTED VERSION"
        if fitted
        else "FRONT ELEVATION    /    TWO REMOVABLE HALVES",
        3.1,
        TEAL,
        True,
    )
    s = 0.38
    for side in (-1, 1):
        x = 98.5 if side == 1 else 98.5 - 204 * s
        rect(x, 108, 204 * s, 94 * s, INK)
        rect(98.5 if side == 1 else 98.5 - 156 * s, 108 + 52 * s, 156 * s, 7 * s, WHITE)
    line(98.5, 108, 98.5, 108 + 94 * s, WHITE, 0.5)
    for k in range(16):
        x = 98.5 + (-178 + 5 * k) * s
        line(x, 108 + 12.5 * s, x, 108 + 33.5 * s, WHITE, 0.76)
    for x in (-70, 0, 100):
        rect(98.5 + (x - 15) * s, 108 + 6 * s, 30 * s, 34 * s, "#ec9062")
    text(25, 134, "OpenPlotter", 4, WHITE, True)
    text(132, 134, "350    /    HAND", 2.8, WHITE, True)
    text(
        20,
        97,
        "Pad centres   X-70, 0, +100     /     Z23     /     Bond to timber only",
        3.3,
        ACC,
        True,
    )
    note(
        12,
        74,
        170,
        "The entire face slides forward together",
        "Dry fit the 0.4 centre seam. Keep the 312 × 7 paper slot level and check that neither half bows or snags. Fit three 30 × 34 × 1 pads behind the lower face. Keep the panels clear of the top sill. With power disconnected and all leads free, remove the three E screws from below. Hold the timber and pull 40 forward. Unplug the controller and park the cables before releasing D and pulling the sled 160 forward.",
    )
    y = note(
        193,
        163,
        91,
        "Window",
        "Use four buttons for the 357 × 99 × 3 sloping window. Use the front two M3 × 8 screws for the upright sockets. Leave the 357 × 28 recess empty for their keys. See H07."
        if fitted
        else "Fit the raised left and bored right trims. Mount the six swing tabs with M3 × 8 screws. Check that all turn and stay put. Seat a 357 × 99 × 3 pane with four tabs. Keep the narrow storage insert out while the upright is fitted.",
    )
    y = note(
        193,
        y,
        91,
        "Two orange keys",
        "Isolate power at centre with the pen raised. Fit the two roof keys. Open the lever. Feed landscape A4 to both keys with the pusher. See H08."
        if fitted
        else "With the carriage centred and pen raised, isolate power and slide both keys down the roof notches. Raise both pressure arms. Seat a dry sheet against both stops at Y198, centre it across the tracks and lower both arms gently.",
    )
    y = note(
        193,
        y,
        91,
        "Clear the tools" if fitted else "Remove and count both keys",
        "Close the lever, pull out the pusher and lift both keys. Count three tools. Verify the physical stop, switch and home on an unloaded trial before running paper through."
        if fitted
        else "Remove both before any motion. Check that paper did not move. Verify the controller and physical stop on a separate unloaded trial before homing. At park the machine should report X2 Y0 Z4.",
    )
    note(
        193,
        y,
        91,
        "Proof sheet",
        "Begin with a small chart. Check scale, drift, tip pressure and smearing. Never leave the rig unattended. This version does not eject paper.",
    )
    c.showPage()


def write():
    global c
    with TemporaryDirectory() as temp:
        path = Path(temp) / "guide.pdf"
        c = Canvas(str(path), pagesize=landscape(A4), invariant=1)
        c.setTitle("OpenPlotter   /   Rail 350 bench book")
        for f in (cover, timber, frame, lift, cable, close):
            f()
        c.save()
        subprocess.run(
            [
                "pdfunite",
                str(path),
                str(CAD / "manual/base.pdf"),
                str(CAD / "printset/rail350.pdf"),
                str(DOCS / "hand-order/card.pdf"),
                str(HERE / "assembly.pdf"),
            ],
            check=True,
        )


if __name__ == "__main__":
    write()
