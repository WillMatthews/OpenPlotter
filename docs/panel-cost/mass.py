"""Optional cross-check for Rail's through-cut DXFs, not a general DXF reader."""

from csv import DictReader
from math import cos, dist, pi, radians, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "cad/panels"
# Nominal sheet weights in kg per square metre from Brissco's product pages.
WEIGHT = {4: 4.76, 5: 5.95}


def entities(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    pairs = iter(zip(map(int, lines[::2]), lines[1::2]))
    for pair in pairs:
        if pair == (2, "ENTITIES"):
            break
    kind = None
    data = {}
    for code, value in pairs:
        if code == 0:
            if kind:
                yield kind, data
            if value == "ENDSEC":
                return
            kind = value
            data = {}
        elif code in {10, 11, 20, 21, 40, 50, 51}:
            data[code] = float(value)
    raise ValueError(path)


def profile(path):
    loops = []
    length = 0.0
    edges = []
    for kind, p in entities(path):
        x, y = p[10], p[20]
        if kind == "CIRCLE":
            loops.append(pi * p[40] ** 2)
            length += 2 * pi * p[40]
            continue
        if kind == "LINE":
            a, b = (x, y), (p[11], p[21])
            length += dist(a, b)
            area = (a[0] * b[1] - b[0] * a[1]) / 2
        elif kind == "ARC":
            r = p[40]
            t, u = radians(p[50]), radians(p[51])
            delta = (u - t) % (2 * pi)
            a, b = ((x + r * cos(v), y + r * sin(v)) for v in (t, u))
            length += r * delta
            # Signed Green's theorem contribution, stored CCW in these exports.
            area = (x * (b[1] - a[1]) - y * (b[0] - a[0]) + r * r * delta) / 2
        else:
            raise ValueError(kind)
        edges.append((a, b, area))
    while edges:
        start, current, total = edges.pop()
        while dist(start, current) > 1e-5:
            for i, (a, b, area) in enumerate(edges):
                if dist(current, a) < 1e-5:
                    current = b
                    total += area
                elif dist(current, b) < 1e-5:
                    current = a
                    total -= area
                else:
                    continue
                edges.pop(i)
                break
            else:
                raise ValueError(f"Open contour in {path} at {current}")
        loops.append(abs(total))
    # These parts each have one outer boundary and no islands in the through cuts.
    return len(loops), length, 2 * max(loops) - sum(loops)


def panels(folder):
    masses = {}
    with (ROOT / folder / "stock.csv").open() as stream:
        for row in DictReader(stream):
            part = row["part"]
            count, length, area = profile(ROOT / folder / (part + ".dxf"))
            assert count == 1 + int(row["internal_cuts"]), part
            assert abs(length - float(row["length_mm"])) < 0.051, (part, length)
            assert (
                0 < area <= float(row["width_mm"]) * float(row["height_mm"]) + 0.01
            ), part
            masses[part] = area * WEIGHT[int(row["stock_mm"])] / 1000
    return masses


if __name__ == "__main__":
    stock = panels("rail350")
    print("Nominal grams", {k: round(v, 1) for k, v in stock.items()})
    print(
        "Shell",
        round(sum(stock.values()), 1),
        "visor",
        round(400 * 60 * WEIGHT[5] / 1000, 1),
    )
    print("Lever shell", round(sum((stock | panels("rail350-handle")).values()), 1))
