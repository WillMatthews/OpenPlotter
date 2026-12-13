"""Approximate socket modules in the footprint frame. Pin 1 at x=y=0, PCB top at z=0."""

import cadquery as cq

from pins import HERE

SOCKET = 8.5
BASE = SOCKET + 2.54
TOP = BASE + 1.6
BODY = {"esp": (28.2, 51.8, 25.4, 15, 10.7), "drv": (15.24, 20.32, 12.7, 8, 1.27)}


def model(name):
    w, h, pitch, n, rear = BODY[name]
    x = pitch / 2
    a = cq.Assembly(name=name)
    black = (0.105, 0.13, 0.16)
    chrome = (0.68, 0.71, 0.74)
    gold = (0.85, 0.61, 0.14)
    white = (0.96, 0.95, 0.91)

    def box(cx, cy, z, dx, dy, dz, color, r=0, tag=None):
        p = cq.Workplane("XY", origin=(cx, cy, z)).box(
            dx, dy, dz, centered=(True, True, False)
        )
        if r:
            p = p.edges("|Z").fillet(r)
        a.add(p, name=tag, color=cq.Color(*color))

    def disc(cx, cy, z, r, dz, c):
        a.add(
            cq.Workplane("XY", origin=(cx, cy, z)).circle(r).extrude(dz),
            color=cq.Color(*c),
        )

    box(
        x,
        rear - h / 2,
        BASE,
        w,
        h,
        1.6,
        black if name == "esp" else (0.34, 0.14, 0.48),
        0.5,
        tag="laminate",
    )
    for xx in (0, pitch):
        box(xx, -(n - 1) * 1.27, SOCKET, 2.48, n * 2.54, 2.54, black)
        for j in range(n):
            yy = -2.54 * j
            disc(xx, yy, TOP, 0.82, 0.08, gold if xx == j == 0 else chrome)
            box(xx, yy, TOP + 0.08, 0.64, 0.64, 0.92, chrome)
    # Pin-one dot
    disc(1.9, 0.13, TOP, 0.52, 0.1, white)
    if name == "esp":
        box(x, 0.0, TOP, 18, 25.5, 0.8, (0.08, 0.24, 0.23), 0.3, tag="radio")
        box(x, -3, TOP + 0.8, 17.5, 18.8, 2.5, chrome, 0.7)
        for k in range(6):
            box(6.5 + k * 2.4, 9.6, TOP + 0.8, 0.43, 4, 0.045, gold)
            if k < 5:
                box(
                    7.7 + k * 2.4,
                    11.38 if k % 2 else 7.82,
                    TOP + 0.8,
                    1.98,
                    0.43,
                    0.045,
                    gold,
                )
        box(x, -24, TOP, 5, 5, 1, black, 0.3)
        box(6.2, -25, TOP, 4, 6, 1.8, black)
        for i in range(2):
            xx = (4.8, 20.6)[i]
            box(xx, -35.25, TOP, 4.5, 3.6, 1.5, chrome, 0.25)
            disc(xx, -35.25, TOP + 1.5, 1, 1, black)
        for xx in (10, 12, 14, 16):
            box(xx, -17, TOP, 1.1, 2.1, 0.65, white)
        box(x, -38.5, TOP, 8, 6.6, 3.2, chrome, 0.25, tag="usb")
        box(x, -41.81, TOP + 0.65, 6.7, 0.02, 1.95, black)
        box(x, -41.84, TOP + 1.2, 5.5, 0.04, 0.6, white)
    else:
        box(x, -6.3, TOP, 5, 9.6, 1.4, black)
        for xx in (2.8, 9.9):
            for j in range(10):
                box(xx, -2.25 - j * 0.9, TOP, 1.75, 0.46, 0.3, chrome)
        box(x, -6.3, TOP + 1.4, 9, 10, 0.4, white)
        box(x, -6.3, TOP + 1.8, 9, 10, 1, chrome, tag="sink")
        for j in range(6):
            box(x - 4 + j * 1.6, -6.3, TOP + 2.8, 0.72, 10, 6.5, chrome)
        box(8.55, -15.75, TOP, 4, 4, 1.5, white, 0.25)
        disc(8.55, -15.75, TOP + 1.5, 1.8, 1, chrome)
        box(8.55, -15.75, TOP + 2.5, 2.4, 0.42, 0.05, black)
        for yy in (-12.5, -15.3):
            box(3.7, yy, TOP, 3, 1.6, 1, (0.77, 0.58, 0.36))
    return a


if __name__ == "__main__":
    for variant in BODY:
        model(variant).export(str(HERE / "parts" / (variant + ".step")))
