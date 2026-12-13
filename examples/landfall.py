"""One-pen artwork for testing shallow gradients, close passes and reversals."""

from math import cos, exp, pi, sin, sqrt
from pathlib import Path


def paths():
    # Sky, cropped at the first ridgeline. Each visible arc stays continuous.
    for i in range(25):
        r = 9 + 0.94 * i
        yield [
            (176 + r * cos(t * pi / 92), 55 + r * sin(t * pi / 92)) for t in range(185)
        ]
    for a in range(4, 24):
        theta = -pi * a / 27
        u, v = cos(theta), sin(theta)
        yield [(176 + r * u, 55 + r * v) for r in (34, 38 + 3 * sin(theta * 7) ** 2)]

    # The three bands share an edge but never retrace it.
    def edges(x):
        hills = exp(-(((x - 54) / 37) ** 2))
        peak = exp(-(((x - 103) / 23) ** 2))
        return (
            100 - 42 * hills - 26 * peak + 4 * sin(x / 8) + 3 * cos(x / 12),
            116
            + 11 * sin(x / 25 - 0.6)
            + 9 * sin(x / 14)
            - 11 * exp(-(((x - 208) / 23) ** 2)),
            145 + 8 * sin(x / 27 + 2) + 2 * sin(x / 6),
            172 + 5 * sin(x / 17 - 0.6),
        )

    for band, n in enumerate([23, 17, 13]):
        for i in range(n):
            t = i / n

            def y(x, t=t, band=band):
                a, b = edges(x)[band : band + 2]
                t = t + 0.125 * sin(pi * t) * sin(x / 29 + pi * t + band)
                return a * (1 - t) + b * t

            yield [(x, y(x)) for x in range(12, 249, 2)]
    # Lower right registration motif.
    yield [(12, 184), (232, 184)]
    for x in (237, 241, 245):
        yield [(x, 186), (x + 2, 182)]


if __name__ == "__main__":
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="260mm" height="195mm" viewBox="0 0 260 195" fill="none" stroke="#156563" stroke-width=".38" stroke-linecap="round">'
    ]
    for path in paths():
        points = " ".join(f"{x:.3f},{y:.3f}" for x, y in path)
        lines.append(f'<polyline points="{points}"/>')
    Path(__file__).with_suffix(".svg").write_text("\n".join(lines + ["</svg>", ""]))
