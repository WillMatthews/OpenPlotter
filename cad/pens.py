"""Pen setter, grip collars and physical envelope screening. CAD dimensions in mm."""

import argparse
import json
from dataclasses import asdict, dataclass
from math import hypot, isfinite

import cadquery as cq
from motion import PEN_Y, collar, vertical
from rig import OUT, block, check
from verify import check_stl

DEST = OUT / "pens"
SHOULDER = 32.6
BAND = (16.6, 41.6)
LENGTH = 143.6
NOSE = 8.0
SLOT = 14.6


@dataclass(frozen=True)
class Measurement:
    # Uncapped, unposted and extended for writing.
    length: float
    tip_max: float  # first 0.5 above contact
    nose_max: float  # 0.5 to 16
    lower: float  # 16 to step
    upper: float  # step to 41.6
    step: float  # distance from tip
    rear_max: float  # 41.6 to butt including any clip, diameter about centre
    round_grip: bool = True

    def problems(self):
        measures = list(asdict(self).values())[:-1]
        if not all(type(v) in (int, float) and isfinite(v) and v > 0 for v in measures):
            return ["enter positive, finite mm"]
        reasons = []
        if not BAND[1] <= self.length <= LENGTH:
            reasons.append("length outside swept range")
        if self.tip_max > 1:
            reasons.append("tip wider than 1")
        if self.nose_max > NOSE:
            reasons.append("nose exceeds 8")
        if not 7 <= self.lower <= self.upper <= 12:
            reasons.append("grip must widen monotonically within 7..12")
        if self.nose_max > self.lower:
            reasons.append("nose cannot pass grip bore")
        if self.rear_max > 12:
            reasons.append("rear outside 12 envelope")
        if not 18 <= self.step <= 35:
            reasons.append("step outside 18..35")
        if self.round_grip is not True:
            reasons.append("round, rigid grip required")
        return reasons

    def part(self):
        problems = self.problems()
        if problems:
            raise ValueError(", ".join(problems))
        item = collar(self.lower)
        if self.upper > self.lower:
            # Clearance for a shoulder starting at the measured height.
            item = item.cut(
                vertical(0, PEN_Y, 54.4 + self.step - 0.25, 32, self.upper + 0.25)
            )
        return item


def setter():
    # Rest directly on a sacrificial sheet. Open front, print on the back.
    tool = block(0, 12, SHOULDER / 2, 34, 4, SHOULDER)
    for d in (-1, 1):
        tool = tool.union(block(d * 12.15, 1, SHOULDER / 2, 4, 24, SHOULDER))
        tool = tool.union(block(d * (SLOT / 2 + 3), 1, SHOULDER - 1.75, 6, 24, 3.5))
    return tool


def coupon():
    # Four identical-height bores. Small notch at the tight end.
    tool = block(0, 0, 4.25, 88, 22, 8.5).edges("|Z").fillet(2)
    for x, d in zip((-33, -11, 11, 33), (14.1, 14.2, 14.3, 14.5)):
        tool = tool.cut(vertical(x, 0, -1, 11, d))
    return tool.cut(vertical(-44, 0, -1, 11, 4))


def nose_gap(d):
    # At the left home stop, distance from pen axis to the pinch's nearest
    # XY corner. Valid for a circular nose spanning the roller centre.
    return hypot(137.5 - 132, 9 - 8) - d / 2


def check_setter(m):
    item = m.part().translate((0, -PEN_Y, -54.4))
    # Positive stop on the shoulder with space for a Ø12 grip below.
    tool = setter()
    check({"setter": (tool, None, None), "collar": (item, None, None)})
    if tool.val().distance(item.val()) > 1e-6:
        raise ValueError("no shoulder contact")
    if tool.val().intersect(item.val().translate((0, 0, -0.2))).Volume() < 1:
        raise ValueError("insufficient support")
    pen = vertical(0, 0, 0, 0.5, m.tip_max).union(vertical(0, 0, 0.5, 15.5, m.nose_max))
    pen = pen.union(vertical(0, 0, 16, m.step - 16, m.lower))
    pen = pen.union(vertical(0, 0, m.step, BAND[1] - m.step, m.upper))
    pen = pen.union(vertical(0, 0, BAND[1], m.length - BAND[1], m.rear_max))
    check(
        {
            "setter": (tool, None, None),
            "collar": (item, None, None),
            "pen": (pen, None, None),
        }
    )
    return item


def write(folder, name, part):
    folder.mkdir(parents=True, exist_ok=True)
    bb = part.val().BoundingBox()
    bed = part.translate((-bb.xmin, -bb.ymin, -bb.zmin))
    path = folder / f"{name}.stl"
    cq.exporters.export(bed, str(path), tolerance=0.015)
    check_stl(path)
    print(path)


def export():
    write(DEST, "setter", setter().rotate((0, 0, 0), (1, 0, 0), -90))
    write(DEST, "slide_coupon", coupon())
    for d in (7, 8.3, 9, 9.6, 10.5, 11, 12):
        m = Measurement(LENGTH, 1, min(d, NOSE), d, d, 28, 12)
        part = check_setter(m)
        if d != 12:
            write(DEST, "grip_" + str(d).replace(".", "_"), part)
    sample = Measurement(130, 1, 7.8, 8.3, 10, 27, 10)
    check_setter(sample)
    (DEST / "measured-example.json").write_text(
        json.dumps(asdict(sample), indent=2) + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measurements", type=argparse.FileType("r"))
    parser.add_argument("--out", type=str)
    args = parser.parse_args()
    if args.measurements:
        if not args.out:
            parser.error("--out NEW_DIRECTORY required")
        from pathlib import Path

        folder = Path(args.out)
        try:
            m = Measurement(**json.load(args.measurements))
            part = check_setter(m)
            folder.mkdir(parents=True, exist_ok=False)
            write(folder, "measured_collar", part)
            (folder / "measurements.json").write_text(
                json.dumps(asdict(m), indent=2) + "\n"
            )
        except (TypeError, ValueError, FileExistsError) as exc:
            parser.error(str(exc))
    elif args.out:
        parser.error("pass --measurements with --out")
    else:
        export()
