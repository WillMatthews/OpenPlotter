"""Contact limits of a rigid guide. Pitch and outward yaw considered separately."""

from math import cos, degrees, sin, tan

from centre import model as m


def angles(thickness=m.PANEL, jaw=m.JAW):
    if not 0 <= jaw - thickness <= 0.6:
        raise ValueError("Measure a new jaw, oversize or interference")

    # Pitch positive about heel line X at Y−40, Z9. Translation in Z holds
    # the shoulder flush at the front top edge of the sill. The inner lip
    # then touches the rear top corner.
    def root(f):
        lo, hi = 0.0, 0.03
        for _ in range(45):
            a = (lo + hi) / 2
            if f(a) < 0:
                lo = a
            else:
                hi = a
        return (lo + hi) / 2

    p = root(lambda a: thickness * cos(a) + 43 * tan(a) - jaw)
    # Yaw right guide about Z through its outer flange corner. Reach the
    # back of the face with the inboard edge of the hook at X150.8.
    y = root(lambda a: thickness + (m.OUT - m.EDGE) * sin(a) - jaw * cos(a))
    return p, y


def contacts(guide, thickness=m.PANEL, jaw=m.JAW):
    p, y = angles(thickness, jaw)
    return (
        guide.rotate((0, -40, 9), (1, -40, 9), degrees(p)).translate(
            (0, 0, 43 * (1 - 1 / cos(p)))
        ),
        guide.rotate((m.OUT, -40, 0), (m.OUT, -40, 1), degrees(y)),
    )


def study(thickness=m.PANEL, jaw=m.JAW, width=297):
    p, y = angles(thickness, jaw)
    remaining = 9 + (m.TOP - 9) * cos(p) - 123 * sin(p) + 43 * (1 - 1 / cos(p)) - 54.4
    wall = (width + m.PLAY) / 2
    # Compare distances at the two ends of the same material straight.
    x0 = (m.OUT - wall) * (1 - cos(y))
    x1 = x0 + m.STRAIGHT * sin(y)
    return {
        "ideal_deg": m.limit(width, 2 * wall),
        "pitch_deg": degrees(p),
        "lip_above_page_mm": remaining,
        "yaw_deg": degrees(y),
        "splay_per_side_mm": x1,
    }


if __name__ == "__main__":
    for jaw in (4.1, m.JAW, 4.5):
        print(jaw, study(jaw=jaw))
