"""Extract signed return offsets from fixed-camera M1 stills, never from the motors."""

from argparse import ArgumentParser
from hashlib import sha256
import io
import json
from pathlib import Path
import csv
import math

import numpy as np
from PIL import Image, ImageOps, ImageDraw
from scipy import ndimage
from openplotter.measure import create, TRACK

# 4 calibration corners, 2 held-out stationary controls, 2 paper marks.
POINTS = np.array(
    [
        (-166, -24),
        (166, -24),
        (166, 24),
        (-166, 24),
        (-166, 0),
        (166, 0),
        (-135, 0),
        (135, 0),
    ],
    dtype=float,
)
NAMES = "NW NE SE SW fixed_left fixed_right left right".split()


def spot(im, x, y, scale, radius, name):
    """Find one compact dark disc in a white-paper window, then use grey weights."""
    w, h = im.size
    a, b = round(x - 11 * scale), round(y - 11 * scale)
    side = round(22 * scale)
    if a < 0 or b < 0 or a + side > w or b + side > h:
        raise ValueError(f"clipped search window for {name}")
    data = np.asarray(im.crop((a, b, a + side, b + side)), dtype=float)
    rr = radius * scale
    candidates = []
    # Opaque background edges or a dark deck gap must not be treated as dots.
    white = float(np.percentile(data, 85))
    black = float(np.percentile(data, 0.5))
    if white - black < 70:
        raise ValueError(f"poor contrast at {name}")
    mask = data < (black + white) * 0.5
    labels, _ = ndimage.label(mask)
    for i, (sy, sx) in enumerate(ndimage.find_objects(labels), 1):
        dy, dx = sy.stop - sy.start, sx.stop - sx.start
        area = (labels[sy, sx] == i).sum()
        if (
            min(dx, dy) < 1.5 * rr
            or max(dx, dy) > 2.5 * rr
            or min(dx, dy) / max(dx, dy) < 0.78
        ):
            continue
        if not 0.60 < area / (dx * dy) < 0.93:
            continue
        # Include antialiasing on the edge. Disallow touching blobs.
        m = max(2, round(0.33 * rr))
        u, v = sx.start - m, sy.start - m
        if min(u, v) < 0 or sx.stop + m > side or sy.stop + m > side:
            continue
        region = np.s_[v : sy.stop + m, u : sx.stop + m]
        if np.any(mask[region] & (labels[region] != i)):
            continue
        patch = data[region]
        surround = np.r_[patch[0], patch[-1], patch[:, 0], patch[:, -1]]
        if np.percentile(surround, 10) < black + 0.65 * (white - black):
            continue
        bg = float(np.median(surround))
        if bg - np.percentile(patch, 15) < 65:
            continue
        weights = np.clip(bg - patch - 3, 0, 255)
        cy, cx = ndimage.center_of_mass(weights)
        candidates.append([a + u + cx + 0.5, b + v + cy + 0.5])
    if len(candidates) != 1:
        raise ValueError(f"expected one dot at {name}, got {len(candidates)}")
    return candidates[0]


def rectify(points):
    # Inverse planar homography from observed pixels to millimetres.
    if np.shape(points) != (8, 2) or not np.isfinite(points).all():
        raise ValueError("expected eight finite centres")
    p = np.asarray(points, dtype=float)
    origin = p[:4].mean(axis=0)
    length = np.linalg.norm(p[1] - p[0]) / 332
    if length < 3:
        raise ValueError("need at least 3 pixels/mm")
    unit = (p - origin) / length
    if np.max(abs(unit[:4] - POINTS[:4])) > 15:
        raise ValueError("camera perspective or rotation too large")
    a = []
    for (x, y), (u, v) in zip(unit[:4], POINTS[:4]):
        a.extend(
            [(x, y, 1, 0, 0, 0, -u * x, -u * y), (0, 0, 0, x, y, 1, -v * x, -v * y)]
        )
    try:
        matrix = np.append(np.linalg.solve(a, POINTS[:4].ravel()), 1).reshape(3, 3)
    except np.linalg.LinAlgError as e:
        raise ValueError("degenerate camera references") from e
    mapped = np.column_stack((unit, np.ones(len(p)))) @ matrix.T
    if np.min(mapped[:, 2]) < 0.85 or np.max(mapped[:, 2]) > 1.15:
        raise ValueError("camera is too oblique")
    return mapped[:, :2] / mapped[:, 2, None]


def detect(image, field=372):
    if not math.isfinite(field) or not 352 <= field <= 500:
        raise ValueError("field width must be 352 to 500 mm")
    im = ImageOps.exif_transpose(image).convert("L")
    scale = im.width / field
    if scale < 3:
        raise ValueError("resolution below 3 pixels/mm")
    points = []
    for i, (dx, dy) in enumerate(POINTS):
        points.append(
            spot(
                im,
                im.width / 2 + dx * scale,
                im.height / 2 + dy * scale,
                scale,
                2 if i < 6 else 1.5,
                NAMES[i],
            )
        )
    values = rectify(points)
    if np.max(np.linalg.norm(values[4:6] - POINTS[4:6], axis=1)) > 0.35:
        raise ValueError("fixed targets misplaced, tilted or distorted")
    if np.max(abs(values[6:] - POINTS[6:])) > 4:
        raise ValueError("paper marks displaced more than 4 mm")
    return points, values


def record(src, out, interval=1, field=372):
    if interval not in (1, 20):
        raise ValueError("choose every return or every twentieth")
    files = sorted(
        p for p in src.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")
    )
    if [p.stem for p in files] != [f"{i:03}" for i in range(0, 201, interval)]:
        raise ValueError(
            "need exactly the numbered frames from 000 to 200, one per scheduled return"
        )
    if out.exists():
        raise FileExistsError(out)
    hashes = set()
    audit = []
    data = []
    for i, file in enumerate(files):
        raw = file.read_bytes()
        digest = sha256(raw).hexdigest()
        if digest in hashes:
            raise ValueError("duplicate image " + file.name)
        hashes.add(digest)
        with Image.open(io.BytesIO(raw)) as im:
            try:
                pts, mm = detect(im, field)
            except ValueError as e:
                raise ValueError(f"{file.name}: {e}") from e
            if not i:
                origin = mm.copy()
                size = im.size
                preview = ImageOps.exif_transpose(im).convert("RGB")
                draw = ImageDraw.Draw(preview)
                for j, (x, y) in enumerate(pts):
                    r = preview.width / field * 3.8
                    draw.ellipse(
                        (x - r, y - r, x + r, y + r),
                        outline="#d44923" if j >= 6 else "#057387",
                        width=max(2, round(r / 9)),
                    )
            if im.size != size:
                raise ValueError("changed image size at " + file.name)
        change = mm - origin
        residual = np.linalg.norm(change[4:6], axis=1).max()
        audit.append(
            {
                "file": file.name,
                "sha256": digest,
                "centres_px": pts,
                "plane_mm": mm.tolist(),
                "movement_mm": change.tolist(),
                "control_mm": float(residual),
            }
        )
        data.append(
            [
                int(file.stem),
                *[f"{v:.6f}" for v in change[6:, 1]],
                *([""] * (len(TRACK.split(",")) - 3)),
            ]
        )
    worst = max(item["control_mm"] for item in audit)
    if worst > 0.04:
        raise ValueError(
            f"stationary control moved {worst:.4f} mm, investigate before use"
        )
    create(out, "tracking", every_return=interval == 1)
    with (out / "tracking.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(TRACK.split(","))
        writer.writerows(data)
    meta = {
        "field_mm": field,
        "order": NAMES,
        "max_control_change_mm": worst,
        "frames": audit,
    }
    (out / "capture.json").write_text(
        json.dumps(meta, allow_nan=False, indent=2) + "\n"
    )
    preview.save(out / "alignment.png")
    return worst


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--interval", type=int, choices=(1, 20), default=1)
    parser.add_argument("--field-mm", type=float, default=372)
    args = parser.parse_args()
    try:
        peak = record(args.frames, args.output, args.interval, args.field_mm)
        print(
            f"Maximum stationary control change {peak:.4f} mm. Inspect alignment and establish independent uncertainty before analysis."
        )
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
