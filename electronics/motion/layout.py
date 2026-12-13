"""Critical paths are laid out explicitly, including the two mirrored phase pairs."""

import pcbnew as pcb
from board import F, B, pt

G, V, M, L = "GND", "V3V3", "VM", "V5"


def stage(b, index, x):
    u = f"U{2 + index}."
    j = f"J{3 + index}."
    axis = "XY"[index] + "_"

    def c(k, pin=1):
        return f"C{10 + 10 * index + k}.{pin}"

    def r(k, pin=1):
        return f"R{10 + 10 * index + k}.{pin}"

    def xy(p):
        return p if isinstance(p, str) else (x + p[0], 20 + p[1])

    def route(net, *points, w=0.25):
        b.route(net, *map(xy, points), width=w)

    def via(net, pt):
        b.via(net, xy(pt), 0.6, 0.3)

    # Reserve the lower-left corner for 5VOUT. Return via four bonds to the plane.
    for sx in (-1, 1):
        for sy in (-1, 1):
            if (sx,sy)==(-1,1):
                route(G, u+"13", (1,3.4), w=.25)
                via(G, (1,3.4))
                continue
            p = (sx * 2.38, sy * 2.38)
            route(G, u + "29", p, w=0.22)
            via(G, p)
    for pin in (3, 18, 20, 13, 14):
        a, bp = b.nodes[u + str(pin)]
        dx = a - x
        dy = bp - 20
        route(
            G, u + str(pin), (max(-1.5, min(dx, 1.5)), max(-1.5, min(dy, 1.5))), w=0.25
        )
    for sign in (-1, 1):
        pos = sign == 1
        phase = "A" if pos else "B"
        shunt = 0 if pos else 1
        cap = 4 if pos else 3

        def at(a, d):
            return (sign * a, d)

        vm = u + ("22" if pos else "28")
        sense = u + ("23" if pos else "27")
        inner = u + ("24" if pos else "26")
        outer = u + ("21" if pos else "1")
        route(axis + phase + "1", inner, at(0.5, -4.2), w=0.28)
        route(
            axis + phase + "1",
            at(0.5, -4.2),
            at(0.5, -9.75),
            at(1.25, -10.5),
            j + ("3" if pos else "2"),
            w=0.47,
        )
        route(axis + phase + "2", outer, at(3.3, -1.5), w=0.28)
        route(
            axis + phase + "2",
            at(3.3, -1.5),
            at(5.9, -1.5),
            at(6.9, -2.5),
            at(6.9, -8),
            at(3.75, -11.15),
            j + ("4" if pos else "1"),
            w=0.55,
        )
        route(axis + "BR" + phase, sense, at(1, -3.55), at(1.35, -3.9), w=0.27)
        route(axis + "BR" + phase, at(1.35, -3.9), at(1.9, -4.45), r(shunt, 2), w=0.4)
        for vx in (1.75, 2.75):
            p = at(vx, -9)
            via(G, p)
            route(G, r(shunt), p, w=0.5)
        route(M, vm, at(1.5, -3.05), at(2.1, -3.65), w=0.28)
        route(M, at(2.1, -3.65), at(3.025, -3.65), c(cap), w=0.44)
        for net, pin, vx in [(M, 1, 3.825), (G, 2, 5.375)]:
            p = at(vx, -5.75)
            route(net, c(cap, pin), p, w=0.44)
            via(net, p)

    route(axis + "CPO", u + "4", (-3.8, 0), (-4.305, -0.505), c(0), w=0.2)
    route(axis + "CPI", u + "5", (-4, 0.5), (-4.545, 1.045), c(0, 2), w=0.2)
    route(axis + "VCP", u + "6", (-3.3, 1), (-5.225, 2.925), c(1), w=0.2)
    via(V, (-3.3, 2.15))
    route(V, u + "7", (-3.125, 1.5), (-3.125, 1.975), (-3.3, 2.15), w=0.20)
    # Charge pump reservoir returns to VM, not ground.
    b.via(M, xy((-6.65, 4.475)), 0.6, 0.3)
    route(M, c(1, 2), (-6.65, 4.475), w=0.38)
    route(axis + "REG", u + "8", (-1.5, 3.55), c(2), w=0.25)
    route(axis + "REG", c(2), (-0.75,5.15), (4.5, 5.15), (5.675, 6.325), r(2, 2), w=0.28)
    # Dedicated top-side return from 5VOUT bypass straight into the die pad.
    route(G, c(2, 2), (-2.12, 3.02), (-2.12, 2.12), w=0.30)
    route(G, (-2.12,2.12), (-1.5,1.5), w=.22)
    route(V, u + "9", u + "10", (-0.5, 4.16), (3.515,4.16), c(5), w=0.27)
    route(V, u + "15", (3.925, 1.5), c(5), w=0.27)
    route(V, c(5), (3.925, 2.5), w=0.3)
    via(V, (3.925, 2.5))
    via(G, (5.475, 2.5))
    route(G, c(5, 2), (5.475, 2.5), w=0.38)
    route(axis + "REF", u + "17", (8.425, 0.5), c(7), w=0.2)
    route(axis + "REF", c(7), (9.675, 1.85), r(3), (9.3, 4.675), r(2), w=0.25)
    route(G, c(7, 2), (11.325, 1.85), r(3, 2), w=0.4)
    via(G, (11.325, 3.05))
    # Take both via pairs into the masked gap between the can terminals.
    for k, net in enumerate([M, G], 1):
        a, d = b.nodes[c(6, k)]
        for dv in (-0.75, 0.75):
            end = (a + dv, d + (-2.8 if k == 1 else 2.8))
            b.route(net, c(6, k), end, width=0.7)
            b.via(net, end, 0.6, 0.3)


def power(b):
    # Separate input switches. A reverse-connected input sees the PMOS body
    # diode reverse biased. Route both current paths to multiple source vias.
    for i, x, raw, rail in ((1, 14, "RAW12", M), (2, 52, "RAW5", L)):
        q = f"Q{i}."
        b.route(
            raw,
            f"J{i}.1",
            (x + (3 if i == 1 else 2.5), 7.525 if i == 1 else 8.025),
            (x, 10.525),
            (x, 11.525),
            width=1.6,
        )
        for pin in range(5, 9):
            b.route(raw, q + str(pin), (x, 11.525), width=0.85)
        for pin in range(1, 4):
            a, d = b.nodes[q + str(pin)]
            b.route(rail, q + str(pin), (a, 18.35), width=0.85)
            b.via(rail, (a, 18.35))
        b.route(rail, (x - 1.905, 18.35), (x + 0.635, 18.35), width=1.4, layer=B)
        b.route(rail, q + "1", q + "3", width=0.8)
        b.route(G, q + "4", (x + 1.905, 18.35), width=0.3)
        b.via(G, (x + 1.905, 18.35))
    # Surge clamp at the protected 12 V rail.
    b.route(
        M,
        "D1.1",
        (20.7, 18.55),
        (19.65, 19.6),
        (14.635, 19.6),
        (14.635, 18.35),
        width=1.1,
    )
    for net, y in [(M, 17.25), (G, 12.95)]:
        for d in (-0.6, 0.6):
            pt = (18.35, y + d)
            b.via(net, pt)
            b.route(net, pt, (20.7, y), width=0.72)
    # Rear logic inlet to local regulator and pen supply. Keep the high
    # current segment on B.Cu with a continuous ground reference on In1.
    b.route(
        L,
        (51.365, 18.35),
        (51.365, 33),
        (54.365, 36),
        (83.5, 36),
        (83.5, 55.4),
        (82.9, 56),
        (82.9, 58),
        width=1.6,
        layer=B,
    )
    b.route(L, "J8.2", (83.54, 36), width=1.25, layer=B)
    b.route(L, (55.5, 36), (55.5, 49), width=1.2, layer=B)
    for p in [(55.5, 48), (55.5, 49), (82.9, 56), (82.9, 57), (82.9, 58)]:
        b.via(L, p)
    b.route(L, "C6.1", (55.5, 49), (57.55, 49), "U4.1", width=0.9)
    b.route(L, (55.5, 48), (55.5, 49), width=0.75)
    b.route(L, (82.9, 56), (82.9, 58), "C8.1", width=1.2)
    b.route(V, "U4.3", (62.475, 48.975), "C7.1", width=1)
    for xx in (63.55, 64.3):
        b.via(V, (xx, 48.975))
    for y in (41, 45):
        for x in (58, 60, 62):
            b.via(G, (x, y))
    for pin, px, py in (
        ("C7.2", 64.25, 46.025),
        ("C6.2", 52.3, 46.025),
        ("C8.2", 81.1, 58),
        ("C8.2", 81.1, 57),
        ("C8.2", 81.1, 59),
    ):
        b.via(G, (px, py))
        b.route(G, pin, (px, py), width=0.8)
    # Servo level shifter.
    b.route(L, "U5.5", (74.775, 32.4125), "C9.1", (76.5, 30.7), width=0.38)
    b.via(L, (76.5, 30.7))
    b.route(L, (76.5, 30.7), (76.5, 36), width=0.56, layer=B)
    b.route(G, "U5.1", (70.6, 33.05), width=0.3)
    b.via(G, (70.6, 33.05))
    b.route(G, "U5.3", (70.6, 34.5), width=0.3)
    b.via(G, (70.6, 34.5))
    b.route(G, "C9.2", (71.8, 30.7), width=0.4)
    b.via(G, (71.8, 30.7))
    # Place the feed junction on the module side of the local bypasses.
    b.route(V, "U1.2", "C1.1", (50.725, 67.85), (54.375, 67.85), "C2.1", width=0.62)
    for xx in (51.9, 53.3):
        b.via(V, (xx, 67.85))
    for pin, q in (
        ("C1.2", (53.55, 66.49)),
        ("C2.2", (57.45, 63.525)),
        ("C3.2", (53.55, 64.9)),
    ):
        b.route(G, pin, q, width=0.45)
        b.via(G, q)


def layout(b):
    marks(b)
    power(b)
    for i, x in enumerate((29.8, 65.5)):
        stage(b, i, x)
    from signals import connect

    connect(b)
    b.plane(G, pcb.In1_Cu)
    b.plane(
        M,
        pcb.In2_Cu,
        [
            (0, 0),
            (90, 0),
            (90, 21),
            (61, 21),
            (61, 26),
            (57, 26),
            (57, 21),
            (25, 21),
            (25, 26),
            (21, 26),
            (21, 21),
            (0, 21),
        ],
    )
    b.plane(
        V,
        pcb.In2_Cu,
        [
            (0, 21.5),
            (20.5, 21.5),
            (20.5, 26.5),
            (25.5, 26.5),
            (25.5, 21.5),
            (56.5, 21.5),
            (56.5, 26.5),
            (61.5, 26.5),
            (61.5, 21.5),
            (90, 21.5),
            (90, 70),
            (0, 70),
        ],
    )
    # Keep the adjacent F.Cu pour off the dedicated driver return up to the EP.
    top = b.plane(G, F)
    outline = top.Outline()
    for x in (29.8, 65.5):
        hole = outline.NewHole(0)
        for dx, dy in ((-4.5, 1.25), (-4.5, 5.55), (-1.20, 5.55), (-1.20, 1.25)):
            outline.Append(pt(x + dx, 20 + dy), 0, hole)
    b.plane(G, B)


def marks(b):
    # Viewed from the front lip. Mark polarity on both sides of each supply.
    for x, title in [(14.5, "12V MOTOR"), (52, "5V LOGIC")]:
        b.text(x-1.6, 0.84, title.split()[0], 0.78)
        b.text(x - 4.35, 11.15, "-", 1.1)
        b.text(x + 4.35, 11.15, "+", 1.1)
        b.text(x - 2.5, 9.3, "GND", 0.8, back=True)
        b.text(x + 2.5, 9.3, title.split()[0], 0.8, back=True)
    for x, axis in ((29.8, "X"), (65.5, "Y")):
        b.text(x, 1.5, axis + "   /   B2 B1 A1 A2", 0.8)
        b.text(x, 29.3, axis + "   16x   0.52A", 0.9)
    for x, y, label in [
        (9, 21.3, "PAPER"),
        (9, 32.4, "HOME"),
        (5, 45, "PANEL"),
        (13.5, 58.8, "G   TX   RX"),
        (13.5, 68.9, "UART   3V3"),
        (61, 60.5, "BOOT"),
        (70, 60.5, "RESET"),
        (83.5, 30.4, "PEN"),
        (83.5, 37.3, "G   +   S"),
    ]:
        b.text(x, y, label, 0.85)
    b.text(32, 36, "OpenPlotter", 2)
    b.text(32, 39.8, "MOTION   /   A3", 1)
    b.text(45, 31.5, "OpenPlotter     +     MOTION   A3", 1.6, back=True)
    b.text(45, 35, "12V MOTOR    /    5V LOGIC", 1.1, back=True)
    b.text(45, 39, "DISCONNECT POWER BEFORE SERVICE", 0.9, back=True)
    b.text(13.5, 59, "G    TX   RX", 0.9, back=True)
    b.text(9, 46, "PANEL", 0.9, back=True)
