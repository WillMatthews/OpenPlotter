"""Assemble one illustrated bench guide and real-scale templates for both shells."""

import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from hand import book as b
from hand.book import ACC, CAD, INK, TEAL, WHITE, image, note, page, rect, text

HERE = Path(__file__).resolve().parent


def figure(path, temp, box):
    pic = Path(temp) / (path.stem + ".png")
    subprocess.run(
        ["inkscape", str(path), "--export-width=2000", "--export-filename=" + str(pic)],
        check=True,
    )
    image(pic, *box)


def cover():
    page(1, "Rail 350   /   Load a sheet with the front in place")
    image(HERE / "rail.png", 12, 54, 176, 115)
    text(
        12,
        45,
        "260 × 195 usable on A4    /    10 mm pen    /    MKS DLC32 V2.1",
        4.1,
        INK,
        True,
    )
    text(12, 34, "Choose a shell before cutting", 3.6, TEAL, True)
    text(
        12,
        27,
        "Printed    /    Use all nine fitted beds. Keep the two-part face removable.",
    )
    text(
        12,
        21,
        "Flat stock    /    Use all five fitted-cut beds with five DXFs. Read H07 first.",
    )
    y = note(
        195,
        163,
        89,
        "01    Prove the wheels",
        "Try one wheel on the jig, then test the pair on a common shaft. Check seams, marking, slip and skew on the intended stock. Qualify on a restrained low bench with guards and an independent stop.",
    )
    y = note(
        195,
        y,
        89,
        "02    Prepare the release",
        "Check the nut coupon before printing the other parts. Read H03 and the rod detail on H09 together. Assemble the rod before closing the sides. Fit the lift and power return on H04 and H05.",
    )
    y = note(
        195,
        y,
        89,
        "03    Allow for service",
        "Body width 418. Allow 70 clear to the left, 262 body depth with the screen, room for the handle and paper ahead and access below the base. Verify pen height and lifting room for both keys.",
    )
    note(
        195,
        y,
        89,
        "04    Test the finished build",
        "Log both edges on all 200 returns of 180 mm. Require spread at most 0.20 mm per edge including uncertainty. Test skew and scale separately. Keep the machine attended and off the shelf until proven.",
    )
    b.c.showPage()


def screen():
    page(7, "Fit the lift-off screen and choose the cabinet panels")
    rect(12, 86, 173, 80, WHITE)
    text(17, 156, "FRONT VIEW    /    REUSE THE TWO FRONT SCREWS", 3.1, TEAL, True)
    x, y, s = 98.5, 116, 0.39
    rect(x - 200 * s, y, 400 * s, 60 * s, "#94b4bc")
    for side in (-1, 1):
        a = x + (192 if side > 0 else -204) * s
        rect(a, y - 2.5 * s, 12 * s, 66.5 * s, INK)
        rect(a if side < 0 else a - 7, y + 4, 12, 2, TEAL)
    text(57, 126, "400 × 60 × 5    /    smoked cast acrylic", 4, INK, True)
    text(
        18,
        105,
        "Each channel is 6 wide and 61.4 high. Inside end spacing is 403.",
        3.3,
        INK,
    )
    text(
        18,
        97,
        "Slide the sockets on from the ends. Lower the assembly as a unit.",
        3.3,
        ACC,
        True,
    )
    note(
        12,
        74,
        171,
        "Bench test the cover",
        "Clear all support from the blind sockets. Check the keys under the feet engage the vacant front recesses. Use the two front M3 × 8 screws. Check end capture at both extremes, expansion space, retention and moving clearance after warming. Cosmetic cover only. A loose panel is a falling hazard.",
    )
    y = note(
        193,
        163,
        91,
        "A    Printed shell",
        "Use the bored left wall. The right power mount prints into the wall. The centre seam in the front aligns with the V mark on the loading tool. Keep the slot level and smooth.",
    )
    y = note(
        193,
        y,
        91,
        "B    Five cut panels",
        "Use the lever version of sideL only. Fit the 4 mm front, rear and roof with 5 mm sides. Mark the slot centre. Omit the H06 centre seam. Retain the same pads, removable riser and printed ledges.",
    )
    y = note(
        193,
        y,
        91,
        "B    Right bracket",
        "Tap the two 2.5 pilots M3. Add the insulated converter and lacing first. Use two M3 × 10 screws from the outside, heads up to 5.5 × 3. Check 5 engagement and belt clearance.",
    )
    note(
        193,
        y,
        91,
        "Either version",
        "Support the machine and test removal of the front and controller before final fastening. Keep cables clear of the release rod and lever.",
    )
    b.c.showPage()


def loading(temp):
    page(8, "Register a sheet   /   Park centrally with the pen raised")
    figure(CAD / "hand_lever/loading.svg", temp, (12, 68, 175, 95))
    note(
        12,
        53,
        172,
        "Before restoring power",
        "Remove the pusher and both keys. Verify both wheels are gripping and the sheet has stayed square. Restore the machine reference as required. Do not run the plot if a tool is missing or a wheel is still raised.",
    )
    y = note(
        193,
        163,
        91,
        "1    Isolate power",
        "For the first trial remove the pen. Fit both roof keys. Lift the grip from 24° below horizontal to 6° above. Check both wheels lift and stay open. There is no interlock.",
    )
    y = note(
        193,
        y,
        91,
        "2    Feed one dry sheet",
        "Support a flat sheet in landscape. Start through the slot, then introduce the fork with ribs up. Centre on the seam or midpoint mark. Approach both keys gently. The grooves should reach the front.",
    )
    y = note(
        193,
        y,
        91,
        "3    Feel for both keys",
        "The last 28 mm sit behind the face. Stop at first contact. Never push the ribs to the face to align a page. Withdraw if the sheet bows, catches or meets only one key.",
    )
    note(
        193,
        y,
        91,
        "4    Lower the handle",
        "Release pressure on the tool. Lower the lever fully without moving the sheet. Keep hands clear. If a cam sticks, unload the spring on the bench.",
    )
    b.c.showPage()


def rod(temp):
    page(9, "Release rod   /   Fit during H03 with the springs off")
    figure(CAD / "out/release/positions.svg", temp, (12, 87, 173, 80))
    y = note(
        12,
        77,
        172,
        "First check the hex fit",
        "Use key_coupon from printed bed 06 or cut bed 02. Measure the six nuts, nominally 10 across flats and 5 thick. The four coupon openings run 9.95 to 10.25 in 0.10 steps. Check the actual 10.10 sockets slide freely with less than 1° play either way.",
    )
    note(
        12,
        y,
        172,
        "Set the release",
        "Start with a 4 mm clevis gap. Adjust unloaded between 0 and 4.5. Check spring travel and at least 2 mm cam overlap on the outward-facing cylindrical M3 heads. Mark the nuts and rod. Test both stops with no pen.",
    )
    y = note(
        193,
        163,
        91,
        "1    Start at the left",
        "M6 × 1 stud, 410 long, X -229 to +181. Fit nut, 14 OD × 1 washer and key nut with outer nut 4 from end. Lock metal to metal. Slide on the handle, left wall, sleeved cheek and first cam.",
    )
    y = note(
        193,
        y,
        91,
        "2    Assemble both stacks",
        "From the centre out on each side fit a jam nut at 154-159, 12 OD washer at 159-160 and key nut at 160-165. Align all three key nuts with a flat horizontal at the lower stop. Toes point up and forward.",
    )
    y = note(
        193,
        y,
        91,
        "3    Fit the second cam",
        "Engage both sockets over the outer nuts and fit the right sleeved cheek. Check free rotation. The printed journals are 8 OD × 10. Keep the threaded rod clear of wiring and the sled.",
    )
    note(
        193,
        y,
        91,
        "4    Limit travel",
        "M4 × 25 through the wall from inside. Add 12 OD washer, 6 OD × 9 sleeve in the lever slot, washer and locknut. Tighten on the sleeve. Confirm full 30° travel.",
    )
    b.c.showPage()


def build():
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "pages.pdf"
        b.c = b.Canvas(str(path), pagesize=b.landscape(b.A4), invariant=1)
        b.c.setTitle("Rail 350 / Lever and screen")
        cover()
        b.timber()
        b.frame()
        b.lift()
        b.cable()
        b.close(True)
        screen()
        loading(tmp)
        rod(tmp)
        b.c.save()
        subprocess.run(
            [
                "pdfunite",
                str(path),
                str(CAD / "manual/base.pdf"),
                str(HERE / "assembly.pdf"),
            ],
            check=True,
        )


if __name__ == "__main__":
    build()
