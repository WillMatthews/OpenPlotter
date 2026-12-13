"""Make matched offline A4 pen trials, one sheet per candidate speed."""

import argparse
import csv
from math import cos, pi, sin
from pathlib import Path

from .calibration import circle
from .job import HEIGHT, MOVE, WIDTH, Layer, program
from .virtual import run

DEFAULT_SPEEDS = (10, 20, 30)

# Minimal single-stroke lettering. Each pair is an x,y vertex in a 3 by 5 grid.
GLYPHS = {
    "0": "102031342515040110",
    "1": "012025 0535",
    "2": "01102031320535",
    "3": "003012223334251504",
    "4": "20110333 3035",
    "5": "300002223334251504",
    "6": "30100104152534332202",
    "7": "003005",
    "8": "102031322212010110 122233342515040312",
    "9": "05253431201001021232",
    "A": "050110203135 0333",
    "C": "3120100104152534",
    "D": "00052534312000",
    "E": "30000535 0222",
    "H": "0005 0232 3035",
    "I": "0030 1015 0535",
    "L": "000535",
    "M": "0500123035",
    "N": "05003530",
    "O": "102031342515040110",
    "P": "05002031322303",
    "R": "05002031322303 1335",
    "S": "312010010212233334251504",
    "T": "0030 1015",
    "U": "000415253430",
    "V": "0003153330",
    "W": "0005123530",
    "/": "0530",
}


def label(x, y, text, size=0.8):
    for char in text:
        for stroke in (GLYPHS[char] if char != " " else "").split():
            yield [
                (x + int(a) * size, y + int(b) * size)
                for a, b in zip(stroke[::2], stroke[1::2], strict=True)
            ]
        x += 5 * size


def hatch(x, y, step):
    count = round(16 / step)
    for i in range(count + 1):
        d = i * step
        yield [(x, y + d), (x + 16, y + d)]
        yield [(x + d, y + 16), (x + d, y)]


def pattern(speed: int) -> Layer:
    if type(speed) is not int or not 1 <= speed <= MOVE:
        raise ValueError(f"choose whole mm/s between 1 and {MOVE}")
    # Design in mm from the rear left of the working rectangle. The legend is
    # drawn by the same pen, so a loose proof always carries its trial speed.
    paths = list(label(5, 4, "OPENPLOTTER", 1.5))
    paths.extend(label(94, 4, "PEN TRIAL", 1.5))
    paths.extend(label(198, 4, f"{speed} MM/S", 1.5))
    paths.extend([[(5, 20), (255, 20)], [(255, 24), (5, 24)]])
    for i, title in enumerate(
        ["DIRECTION", "CURVES", "STARTS", "HATCH", "REVERSAL", "WET TEST"]
    ):
        x, y = 5 + 87 * (i % 3), 35 + 79 * (i // 3)
        paths.extend(label(x, y, f"0{i + 1}  {title}"))
        paths.append([(x, y + 8), (x + 72, y + 8)])

    # Two radial sets with opposite drawing direction.
    for i in range(8):
        a = i * pi / 4
        for x, radii in [(21, (3, 16)), (61, (16, 3))]:
            paths.append([(x + r * cos(a), 75 + r * sin(a)) for r in radii])
    for i, d in enumerate((2, 4, 8, 16, 24, 32, 40, 48)):
        paths.append(circle(128, 75, d)[:: 1 if i % 2 == 0 else -1])
    for row in range(6):
        for col in range(8):
            x, y = 182 + col * 9, 55 + row * 8
            paths.append([(x, y), (x + 3, y)][:: 1 if row % 2 == 0 else -1])
    for i, pitch in enumerate((2, 1, 0.5)):
        paths.extend(hatch(7 + 25 * i, 144, pitch))
    # Continuous combs. One changes X direction, the other changes Y.
    for vertical in (False, True):
        comb = []
        for i in range(7):
            for d in (0, 24) if i % 2 == 0 else (24, 0):
                u, v = (i * 4, d) if vertical else (d, i * 4)
                comb.append((97 + 38 * vertical + u, 140 + v))
        paths.append(comb)

    # Finish on the dense patch. A continuous zigzag followed by a return
    # stroke across the fresh ink makes wet drag visible on the blank side.
    paths.append([(185, 151), (207, 151)])
    patch = []
    for i in range(17):
        patch.extend(
            [(217 + i * 0.5, y) for y in ((141, 149) if i % 2 == 0 else (149, 141))]
        )
    patch.extend([(225, 151), (217, 145), (245, 145)])
    paths.append(patch)
    return Layer(
        1,
        "#182631",
        [[(round(x, 3), round(HEIGHT - y, 3)) for x, y in path] for path in paths],
    )


def svg(sheet: Layer, speed: int):
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">',
        f"<title>OpenPlotter pen trial at {speed} mm/s</title>",
        f'<g fill="none" stroke="{sheet.color}" stroke-width="0.35" stroke-linecap="round" stroke-linejoin="round">',
    ]
    for path in sheet.paths:
        coords = " ".join(
            f"{x + (297 - WIDTH) / 2:.3f},{12 + HEIGHT - y:.3f}" for x, y in path
        )
        lines.append(f'  <polyline points="{coords}"/>')
    return "\n".join([*lines, "</g>", "</svg>", ""])


def generate(out: Path, speeds=DEFAULT_SPEEDS):
    if not speeds or len(set(speeds)) != len(speeds):
        raise ValueError("choose at least one speed with no duplicates")
    sheets = [pattern(speed) for speed in speeds]
    out.mkdir(parents=True, exist_ok=True)
    log = out / "pen-results.csv"
    if log.exists():
        raise ValueError("results already exist, choose a fresh --out directory")
    if any(
        (out / f"pen-{speed}.{ext}").exists()
        for speed in speeds
        for ext in ("svg", "nc")
    ):
        raise ValueError("trial files already exist, choose a fresh --out directory")
    rows = []
    for speed, sheet in zip(speeds, sheets, strict=True):
        commands, ink, _ = program(sheet, draw_speed=speed)
        commands.append("M2")
        result = run(commands)
        name = f"pen-{speed}"
        (out / f"{name}.svg").write_text(svg(sheet, speed), encoding="utf8")
        (out / f"{name}.nc").write_text("\n".join([*commands, ""]), encoding="ascii")
        rows.append([name, speed, round(ink, 1), round(result.seconds, 1)])
        print(f"{name}   {ink:.1f} mm ink   {result.seconds:.1f} simulated seconds")
    fields = "file speed_mm_s ink_mm simulated_s pen ink paper_gsm paper_face force_gf starts_missed tails dry_s transfer direction_notes curve_notes hatch_notes reversal_notes wet_drag verdict"
    with log.open("x", newline="", encoding="utf8") as handle:
        writer = csv.writer(handle)
        writer.writerow(fields.split())
        for row in rows:
            writer.writerow(row + [""] * (len(fields.split()) - len(row)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--speeds", type=int, nargs="+", default=DEFAULT_SPEEDS, metavar="MM_S"
    )
    parser.add_argument("--out", type=Path, default=Path("plots/pen-trial"))
    args = parser.parse_args()
    try:
        generate(args.out, args.speeds)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
