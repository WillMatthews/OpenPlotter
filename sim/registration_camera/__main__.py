"""Phone stills for OpenPlotter. Never transmits commands."""

import csv
import io
import json
import math
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

import numpy as np
from openplotter.measure import TRACK, create
from PIL import Image, ImageDraw, ImageOps

from sim import witness

from .diagnosis import draw as plot_frame
from .optics import CHECK, distort, field_scale, frame, grid, limits, undistort

FIT = "#057982"
TEST = "#883bd3"
MOVING = "#d95410"


def load(path):
    raw = path.read_bytes()
    with Image.open(io.BytesIO(raw)) as image:
        if image.format not in ("PNG", "JPEG") or getattr(image, "n_frames", 1) != 1:
            raise ValueError("export a single PNG or JPEG")
        image = ImageOps.exif_transpose(image).convert("L")
    if image.width <= image.height:
        raise ValueError("use landscape orientation")
    return image, {"file": path.name, "sha256": sha256(raw).hexdigest()}


def preview(im, pts, colours, scale, lines=()):
    result = im.convert("RGB")
    draw = ImageDraw.Draw(result)
    r = scale * 3.5
    for (x, y), colour in zip(pts, colours):
        draw.ellipse(
            (x - r, y - r, x + r, y + r), outline=colour, width=max(2, round(r / 9))
        )
        draw.line((x - 4, y, x + 4, y), fill=colour, width=2)
        draw.line((x, y - 4, x, y + 4), fill=colour, width=2)
    for path in lines:
        draw.line(
            [tuple(pt) for pt in path], fill=MOVING, width=max(2, round(scale * 0.22))
        )
    return result


def calibration(path, field, span, pen=False):
    im, source = load(path)
    optic, info = grid(im, field, span)
    result = source | info
    paths = []
    if pen:
        result["pen"] = frame(im, optic)
        paths = [
            optic.forward(np.array(v["profiles_mm"]))
            for v in result["pen"]["lines"].values()
        ]
    view = preview(
        im,
        info["centres_px"],
        np.where(CHECK, TEST, FIT).tolist(),
        im.width / field,
        paths,
    )
    return result, view


def machine(im, field, k):
    scale = field_scale(im, field)
    predicted = (
        np.asarray(im.size) / 2 + distort(witness.POINTS * 2 / field, k) * im.width / 2
    )
    raw = np.array(
        [
            witness.spot(im, u, v, scale, 2 if j < 6 else 1.5, name)
            for j, ((u, v), name) in enumerate(zip(predicted, witness.NAMES))
        ]
    )
    data = witness.rectify(undistort(raw, im.size, k))
    if np.max(np.linalg.norm(data[4:6] - witness.POINTS[4:6], axis=1)) > 0.35:
        raise ValueError("misplaced stationary controls")
    if np.max(abs(data[6:] - witness.POINTS[6:])) > 4:
        raise ValueError("paper displacement over 4 mm")
    return raw, data


def write(out, report):
    (out / "capture.json").write_text(
        json.dumps(report, allow_nan=False, indent=2) + "\n"
    )


def page(path, out, field=342, span=(268, 150), pen=True, bound=None):
    if out.exists():
        raise FileExistsError(out)
    info, image = calibration(path, field, span, pen)
    if pen:
        info["pen"].update(corner_bound_mm=bound, limits=limits(info["pen"], bound))
    out.mkdir(parents=True)
    write(out, dict(reference="paper", status="unverified", field_mm=field, **info))
    image.save(out / "alignment.png", compress_level=2)
    if pen:
        plot_frame(info, out / "profiles.svg")
    return info


def track(before, after, src, out, field=372, span=(268, 150), interval=1):
    if out.exists():
        raise FileExistsError(out)
    if interval not in (1, 20) or not 352 <= field <= 450:
        raise ValueError("invalid interval or field")
    files = sorted(
        p for p in src.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")
    )
    if [p.stem for p in files] != [f"{i:03}" for i in range(0, 201, interval)]:
        raise ValueError(
            "need ordered stills 000 to 200 inclusive at the requested interval"
        )
    first, start = calibration(before, field, span)
    last, end = calibration(after, field, span)
    hashes = {first["sha256"], last["sha256"]}
    if len(hashes) != 2 or first["size_px"] != last["size_px"]:
        raise ValueError("need two distinct, matching grid exposures")
    size = first["size_px"]
    k = np.mean([first["k"], last["k"]], axis=0)
    # Compare distortion on a radius extending to the outer reference marks.
    r = np.linspace(0, min(0.99, 350 / field), 100)
    change = np.subtract(first["k"], last["k"])
    lens = float(np.max(abs(r**3 * (change[0] + r**2 * change[1]))) * field / 2)
    if lens > 0.15:
        raise ValueError(f"lens model differs by {lens:.3f} mm between grid exposures")
    frames = []
    rows = []
    worst = 0
    for i, file in enumerate(files):
        im, source = load(file)
        if im.size != size:
            raise ValueError("changed image size at " + file.name)
        if source["sha256"] in hashes:
            raise ValueError("duplicate image " + file.name)
        hashes.add(source["sha256"])
        try:
            raw, data = machine(im, field, k)
        except ValueError as e:
            raise ValueError(f"{file.name} {e}") from e
        if not i:
            origin = data.copy()
            overlay = preview(
                im, raw, [FIT] * 4 + [TEST] * 2 + [MOVING] * 2, im.width / field
            )
        delta = data - origin
        residual = float(np.linalg.norm(delta[4:6], axis=1).max())
        if residual > 0.04:
            raise ValueError(
                f"stationary control changed by {residual:.4f} mm at {file.name}"
            )
        peak = float(abs(delta[6:, 1]).max())
        if not i or peak > worst:
            worst = peak
            worst_name = file.name
            worst_view = preview(
                im, raw, [FIT] * 4 + [TEST] * 2 + [MOVING] * 2, im.width / field
            )
        yaw = math.degrees(
            math.atan2(*(data[7] - data[6])[::-1])
            - math.atan2(*(origin[7] - origin[6])[::-1])
        )
        frames.append(
            source
            | {
                "centres_px": raw.tolist(),
                "plane_mm": data.tolist(),
                "movement_mm": delta.tolist(),
                "control_mm": residual,
                "yaw_change_deg": yaw,
            }
        )
        rows.append(
            [
                int(file.stem),
                *[f"{v:.6f}" for v in delta[6:, 1]],
                *[""] * (len(TRACK.split(",")) - 3),
            ]
        )
    report = {
        "reference": "machine",
        "status": "unverified",
        "field_mm": field,
        "k": k.tolist(),
        "calibrations": [first, last],
        "lens_change_mm": lens,
        "order": witness.NAMES,
        "frames": frames,
        "extreme": worst_name,
        "max_control_change_mm": max(f["control_mm"] for f in frames),
    }
    create(out, "tracking", every_return=interval == 1)
    with (out / "tracking.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(TRACK.split(","))
        writer.writerows(rows)
    write(out, report)
    for name, im in [
        ("alignment", overlay),
        ("extreme", worst_view),
        ("before", start),
        ("after", end),
    ]:
        im.save(out / (name + ".png"), compress_level=2)
    return report


def main():
    p = ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="mode", required=True)
    for name in ("grid", "frame", "track"):
        s = commands.add_parser(name)
        if name == "track":
            for key in ("before", "after", "frames"):
                s.add_argument(key, type=Path)
            s.add_argument("--interval", type=int, choices=(1, 20), default=1)
        else:
            s.add_argument("photo", type=Path)
        if name == "frame":
            s.add_argument("--corner-bound-mm", type=float)
        s.add_argument("output", type=Path)
        s.add_argument(
            "--field-mm", type=float, default=372 if name == "track" else 342
        )
        s.add_argument(
            "--span", nargs=2, type=float, default=(268, 150), metavar=("X", "Y")
        )
    args = p.parse_args()
    try:
        if args.mode == "track":
            info = track(
                args.before,
                args.after,
                args.frames,
                args.output,
                args.field_mm,
                args.span,
                args.interval,
            )
            print(f"Maximum stationary movement {info['max_control_change_mm']:.4f} mm")
        else:
            info = page(
                args.photo,
                args.output,
                args.field_mm,
                args.span,
                args.mode == "frame",
                getattr(args, "corner_bound_mm", None),
            )
            print(f"Held-out grid RMS {info['check_rms_mm']:.4f} mm")
            if "pen" in info:
                for key, mm in info["pen"]["length_mm"].items():
                    print(f"{key}  {mm:.3f} mm")
                print(
                    f"Diagonal difference {info['pen']['diagonal_difference_mm']:.3f} mm"
                )
                if args.mode == "frame" and args.corner_bound_mm:
                    for name, row in info["pen"]["limits"].items():
                        print(name, row["conditional"])
        print(
            "Unverified. Inspect the annotations and establish an independent error bound."
        )
    except (ValueError, OSError, np.linalg.LinAlgError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
