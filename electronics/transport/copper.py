"""Power and motor conductors are fixed geometry. Never pass them to signal routing."""

from design import A, G


def manual(b):
    def tie(net, diam, *p):
        b.wire(net, diam, *p)

    def pad(ref, pos):
        return next(
            (x, y)
            for t, n, s, x, y, *_ in b.blocks
            if t == "pad" and s == ref + "." + str(pos)
        )

    def fan(net, point, ports, width=0.6):
        for p in ports:
            b.via(net, *p)
            tie(net, width, point, p)

    b.manual.update(["RAW_5V1", "LOGIC_IN", "VSYS"])
    tie("RAW_5V1", 3.8, (95.7, 5.4), (95.7, 7), (94, 8.7), (94, 10.3))
    tie("RAW_5V1", 1.7, (92.095, 10.5), (95.905, 10.5))
    tie(A, 1.6, (91.2, 19.5), (94.8, 19.5))
    for i in (1, 2, 3, 5, 6, 7, 8):
        p = pad("Q1", i)
        tie(A if i <= 3 else "RAW_5V1", 0.59, p, (p[0], 19.5 if i <= 3 else 10.5))
    for i in range(6):
        b.via(A, 91 + 0.8 * i, 19.5)
    b.manual.update(f"Q1.{n}" for n in range(1, 4))
    tie("LOGIC_IN", 1, (37.5, 79), pad("D1", 2))
    tie("VSYS", 1, pad("D1", 1), (48, 79), (49.91, 80.91), (51.11, 80.91))
    tie("VSYS", 0.6, pad("C3", 1), pad("D1", 1))
    for i in (1, 2, 18, 19):
        for n, net in ((1, A), (2, G)):
            point = pad("C" + str(i), n)
            x, y = point
            ports = [
                (x + 1.95, y + d) if i == 1 else (x + d, y - 1.95)
                for d in (-0.65, 0.65)
            ]
            fan(net, point, ports, 0.85)
            b.manual.add(f"C{i}.{n}")
    for k, y in enumerate((43, 64)):
        u = "U" + str(2 + k)
        for n in (10, 12, 13, 15, 17):
            b.manual.add(f"{u}.{n}")
        for n in (10, 13, 15):
            p = pad(u, n)
            tie(G, 0.38, p, (95, p[1]))
        for sign in (-1, 1):
            tie(G, 2.4, (96, y), (96, y + sign * 3.3))
            for dx in (-1, 0, 1):
                b.via(G, 96 + dx, y + sign * 3.35)
        vcp, vint = "VCP" + str(k), "VINT" + str(k)
        b.manual.update([vcp, vint])
        tie(
            vcp,
            0.22,
            pad(u, 11),
            (91.95, y - 0.975),
            (91.05, y - 1.875),
            (90.5, y - 1.875),
        )
        tie(A, 0.4, pad(u, 12), (90.5, y - 0.325))
        tie(
            A,
            0.65,
            (90.5, y - 0.325),
            (89.3, y - 0.325),
            (88.15, y - 1.475),
            (84.3, y - 1.475),
        )
        b.via(A, 89.3, y - 0.325)
        b.via(A, 85.65, y - 1.475)
        tie(
            vint,
            0.3,
            pad(u, 14),
            (91.75, y + 0.975),
            (91.025, y + 1.7),
            (90.5, y + 1.7),
        )
        tie(G, 0.8, (87, y + 1.475), (84.3, y + 1.475))
        b.via(G, 85.65, y + 1.475)
        fan(G, (90.5, y + 3.6), [(89.1, y + 3.6)])
        for i in (10 + k * 3, 11 + k * 3, 12 + k * 3, 16 + k):
            b.manual.update([f"C{i}.1", f"C{i}.2"])
        for i, sign in enumerate((1, -1)):
            name = (("PICK", "SEPARATE"), ("RELAY", "EXIT"))[k][i]
            na, nb, ns = [name + "_" + end for end in "ABS"]
            b.manual.update([na, nb, ns])
            tie(
                na,
                0.4,
                (98.8625, y + 1.625 * sign),
                (99.8, y + 1.625 * sign),
                (102.9, y + 4.725 * sign),
            )
            tie(
                na,
                0.55,
                (102.9, y + 4.725 * sign),
                (109.225, y + 4.725 * sign),
                (111, y + 6.5 * sign),
            )
            tie(
                nb,
                0.4,
                (98.8625, y + 0.325 * sign),
                (106.6, y + 0.325 * sign),
                (110.275, y + 4 * sign),
                (111, y + 4 * sign),
            )
            tie(
                ns,
                0.4,
                (98.8625, y + 0.975 * sign),
                (101, y + 0.975 * sign),
                (102.175, y + 2.15 * sign),
                (102.9375, y + 2.15 * sign),
            )
            fan(G, (105.8625, y + 2.15 * sign), [(107.15, y + 2.15 * sign)])
            b.manual.add(f"R{32 + 2 * k + i}.2")
