"""Free leading edge at the pocket rollers, with the original tray for comparison."""

import argparse
import json
from math import atan, atan2, degrees, hypot, isclose
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

from sim.sag import Stock

# mm, local coordinate s = -CAD Y. Height is positive up, curl positive down.
NIP, DECK, THICK = 54.3, 54.1, 0.10
LIP, LONG, GUIDE, EXIT = 39, 54, 46, 61
WING, WING_Z = 53, 53.9
STANDARD = Stock()
LANES = (100, 140, 148.5)
ANGLE = 30  # Trial limit, no friction or wheel inertia measurement available.


def lane(x):
    """Lower radius at exit, upper guide radius, raised drive radius, wing top."""
    x = abs(x)
    if not 0 <= x <= 148.5:
        raise ValueError("outside landscape A4")
    lower = 7.9 if 1 <= x <= 131 else 8 if 134.5 <= x <= 145.5 else 2
    guide, drive = (5, 8) if 135 <= x <= 145 else (2, 4)
    # Flat upper lands only. The inner 0.65 mm fillet is outside sampled lanes.
    wing = 96.65 <= x < 133.5 or x > 146.5
    return lower, guide, drive, wing


def drop(length, curl=0, slope=0, stock=STANDARD):
    """Small-deflection tip, returning drop (mm) and local tangent slope."""
    if stock.ey <= 0 or stock.thickness <= 0 or stock.gsm < 0:
        raise ValueError("nonphysical paper")
    q_over_b = stock.weight * 1e-6 / (stock.ey * 1000 * stock.thickness**3 / 12)
    return (
        slope * length + curl * length**2 / 2 + q_over_b * length**4 / 8,
        slope + curl * length + q_over_b * length**3 / 6,
    )


def trace(
    x, curl=0, slope=0, *, extended=False, tray=False, stock=STANDARD, steps=4400
):
    """First touch of the advancing edge. No continuation after solid contact."""
    if tray and extended:
        raise ValueError("long deck overlaps wing")
    lower, guide, drive, wing = lane(x)
    root = LONG if extended else LIP
    # A downward edge follows a flat extension. An upturned edge can fly
    # above it, so keep the original launch for upward tests.
    if curl < 0 or slope < 0:
        root = LIP
    flat = tray and wing
    if tray:
        lower = 8 if lower == 8 else None
    end = WING if flat else EXIT
    s = np.linspace(root, end, steps + 1)
    d, t = drop(s - root, curl, slope, stock)
    z = DECK - d
    # Lowest gap to each upper solid, through the first lower contact.
    gaps = np.hypot(s - EXIT, NIP + THICK + 13 - z - THICK / 2) - drive - THICK / 2
    if not tray:
        g = np.hypot(s - GUIDE, NIP + THICK + 5.5 - z - THICK / 2) - guide - THICK / 2
        gaps = np.minimum(gaps, g)
    i = steps
    attack = None
    if flat:
        gap = float(z[-1] - WING_Z)
        event = "wing lip" if gap <= 0 else "over wing"
    elif lower:
        h = z + THICK / 2 - (NIP - 8)
        hit = np.flatnonzero(np.hypot(s - EXIT, h) <= lower + THICK / 2)
        if hit.size:
            i = int(hit[0])
            attack = degrees(atan2(EXIT - s[i], h[i]) + atan(t[i]))
            event = "steep" if attack > ANGLE else "roll"
        else:
            event = "above" if h[-1] > 0 else "below"
        if lower == 2:
            event = "rod" if hit.size else "unsupported"
        gap = float(z[-1] - (NIP - 8 + lower))
    else:
        event = "notch"
        gap = None
    upper = float(np.min(gaps[: i + 1]))
    if root == LONG:
        upper = min(upper, NIP + 5.5 - guide - DECK)
    if upper <= 0:
        event = "upper interference"
        i = int(np.flatnonzero(gaps <= 0)[0])
        attack = None
    return {
        "event": event,
        "s_mm": float(s[i]),
        "z_mm": float(z[i]),
        "attack_deg": attack,
        "upper_mm": upper,
        "free_gap_mm": gap,
    }


def support(x, tray, extended):
    if tray and extended:
        raise ValueError("long deck overlaps wing")
    lower, _, _, wing = lane(x)
    if tray and wing:
        return WING, WING_Z
    if lower == 8 or (not tray and lower == 7.9):
        return EXIT, NIP - 8 + lower
    return None


def reverse(x, curl=0, slope=0, *, extended=False, tray=False, stock=STANDARD):
    """Loose tail fed back from the receiver, not a captured plot reversal."""
    seat = support(x, tray, extended)
    if not seat:
        return None
    launch, top = seat
    run = launch - (LONG if extended else LIP)
    return top - DECK - drop(run, curl, slope, stock)[0]


def captured(x, curl=0, *, extended=False, tray=False, stock=STANDARD):
    """Ordinary return, still supported at both ends. No imposed end moments."""
    seat = support(x, tray, extended)
    if not seat:
        return None
    launch, top = seat
    _, guide, _, _ = lane(x)
    root = LONG if extended else LIP
    length = launch - root
    u = np.linspace(0, length, 501)
    q_over_b = 8 * drop(1, stock=stock)[0]
    sag = q_over_b * u * (length**3 - 2 * length * u**2 + u**3) / 24
    rise = (top - DECK) / length
    z = DECK + rise * u + curl * u * (length - u) / 2 - sag
    tangent = rise + curl * length / 2 - q_over_b * length**3 / 24
    gap = None
    if not tray:
        g = (
            np.hypot(root + u - GUIDE, NIP + THICK + 5.5 - z - THICK / 2)
            - guide
            - THICK / 2
        )
        gap = NIP + 5.5 - guide - DECK if extended else float(np.min(g))
    return {
        "lip_angle_deg": degrees(atan(tangent)),
        "hold_mm": gap,
        "gravity_mm": float(np.max(sag)),
    }


def limits(x, **case):
    """Trial curvature for first lip contact, steep attack or upper overlap."""

    def margin(k):
        r = trace(x, k, **case)
        if r["event"] in ("over wing", "wing lip"):
            return r["free_gap_mm"]
        if r["attack_deg"] is not None:
            return ANGLE - r["attack_deg"]
        return None

    def cutoff(fn, cap=0.02):
        if fn(0) is None or fn(cap) is None or fn(cap) > 0:
            return None
        if fn(0) <= 0:
            return 0.0
        return brentq(fn, 0, cap, xtol=1e-7)

    return {
        "down_per_mm": cutoff(margin),
        "reverse_down_per_mm": cutoff(lambda k: reverse(x, k, **case)),
        "up_slope_at_004": cutoff(
            lambda m: trace(x, -0.004, -m, **case)["upper_mm"], 0.25
        ),
    }


def study():
    return {
        key: {
            x: {
                "flat": trace(x, **case),
                "curl": trace(x, 0.004, **case),
                "captured": captured(x, 0.004, **case),
                "reverse_mm": reverse(x, 0.004, **case),
                "limits": limits(x, **case),
            }
            for x in LANES
        }
        for key, case in (
            ("pocket", {}),
            ("extended", {"extended": True}),
            ("tray", {"tray": True}),
        )
    }


def verify_cad(powered=False):
    """Optional independent geometry check with PYTHONPATH=cad."""
    import basket
    import tray
    from rig import block, check

    def bounds(part):
        b = part[0].val().BoundingBox()
        return b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax

    def expect(actual, expected):
        if not all(
            isclose(a, b, abs_tol=1e-5) for a, b in zip(actual, expected, strict=True)
        ):
            raise ValueError((actual, expected))

    parts = basket.machine()
    expect(bounds(parts["deck"]), (-150, 150, -LIP, 205, DECK - 2, DECK))
    addon = block(0, -(LIP + LONG) / 2, DECK - 1, 300, LONG - LIP, 2)

    def clear(items):
        for name, item in items.items():
            xl, xh, yl, yh, zl, zh = bounds(item)
            if (
                xl < 150
                and xh > -150
                and yl < -LIP
                and yh > -LONG
                and zl < DECK
                and zh > DECK - 2
            ):
                check({name: item, "extension": (addon, "cream", False)})

    clear(parts)
    for side in ("L", "R"):
        expect((bounds(parts["throat" + side])[-1],), (52,))
    for engaged in (False, True):
        pocket = basket.basket(engaged)
        expect(bounds(pocket["holdR"]), (135, 145, -51, -41, 54.9, 64.9))
        expect(bounds(pocket["idlerR"]), (134.5, 145.5, -69, -53, 38.3, 54.3))
        expect(bounds(pocket["sleeveR"]), (1, 131, -68.9, -53.1, 38.4, 54.2))
        expect(bounds(pocket["support_bar"]), (-174, 174, -63, -59, 44.3, 48.3))
        expect(bounds(pocket["guide_bar"]), (-174, 174, -48, -44, 57.9, 61.9))
        z = 62.4 if engaged else 67.4
        expect(bounds(pocket["driveR"]), (135, 145, -69, -53, z - 8, z + 8))
        expect(bounds(pocket["exit_shaft"]), (-195, 195, -65, -57, z - 4, z + 4))
        clear(pocket)
    if powered:
        import exit_lift
        import pocket_lift
        from case import cabinet_frame

        clear(cabinet_frame())
        receiver = tray.tray()
        for lift in (0, 2.5, 5):
            clear(pocket_lift.install(exit_lift.install(receiver, lift)))
    leaf = tray.leaf()
    for x in LANES:
        probe = leaf.intersect(block(x, -54, 53.5, 0.1, 4, 1.8))
        if lane(x)[3]:
            b = probe.val().BoundingBox()
            expect((b.ymax, b.zmax), (-WING, WING_Z))
        elif probe.solids().vals():
            raise ValueError("notch blocked")
    return {"deck_to_idler_mm": hypot(EXIT - LONG, DECK - 2 - (NIP - 8)) - 8}


def diagram():
    """Two matched, undistorted sections through the right idler."""
    ink, muted, paper = "#122f42", "#446375", "#f3f6f5"
    orange, teal = "#b2461e", "#04756b"
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 790" width="1280" height="790" font-family="DejaVu Sans, sans-serif">',
        "<title>Pocket entry at X 140, current deck and longer trial</title>",
        f'<rect width="1280" height="790" fill="{paper}"/>',
    ]

    def text(x, y, value, size=18, color=ink, bold=False, anchor="start"):
        weight = 700 if bold else 400
        out.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{value}</text>'
        )

    def line(x, y, u, v, color=muted, width=1, dash="none"):
        out.append(
            f'<path d="M{x},{y} L{u},{v}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>'
        )

    text(42, 48, "How a curled sheet meets the pocket rollers", 31, ink, True)
    text(
        42,
        85,
        "Side sections at X = 140 mm    /    Travel to the right    /    Downward curl radius 250 mm    /    Long grain",
        20,
        muted,
    )
    for extended in (False, True):
        offset = 660 if extended else 30
        r = trace(140, 0.004, extended=extended)
        margin = reverse(140, 0.004, extended=extended)
        lip = LONG if extended else LIP
        accent = teal if extended else orange

        def px(s, offset=offset):
            return offset + (s - 30) * 14

        def py(z):
            return 416 - (z - DECK) * 14

        out.append(
            f'<rect x="{offset}" y="115" width="590" height="580" rx="18" fill="white"/>'
        )
        text(
            offset + 24,
            158,
            "B    Longer deck trial" if extended else "A    Current pocket",
            25,
            accent,
            True,
        )
        text(offset + 24, 192, f"{EXIT - lip} mm to roller centre", 20, muted)
        # Wheels, with the top drive clipped to the drawing field.
        ident = f"c{offset}"
        out.append(
            f'<clipPath id="{ident}"><rect x="{offset}" y="215" width="590" height="435"/></clipPath><g clip-path="url(#{ident})">'
        )
        for x, z, rad, label, dy in (
            (GUIDE, 59.9, 5, "Guide", 35),
            (EXIT, 46.3, 8, "Idler", 62),
            (EXIT, 67.4, 8, "Drive up", 61),
        ):
            out.append(
                f'<circle cx="{px(x)}" cy="{py(z)}" r="{rad * 14}" fill="#dce8ea" stroke="{muted}" stroke-width="2"/>'
            )
            out.append(
                f'<circle cx="{px(x)}" cy="{py(z)}" r="{28 if x == GUIDE or z < 50 else 56}" fill="{muted}"/>'
            )
            text(px(x), py(z) + dy + 10, label, 16, ink, True, "middle")
        out.append("</g>")
        out.append(
            f'<rect x="{px(31.5)}" y="416" width="{14 * (lip - 31.5)}" height="28" fill="{ink}"/>'
        )
        if extended:
            out.append(
                f'<rect x="{px(LIP)}" y="416" width="{14 * (lip - LIP)}" height="28" fill="{teal}"/>'
            )
            text(px(46.5), 436, "+15 mm", 16, "white", True, "middle")
        text(px(35), 436, "Deck", 16, "white", True, "middle")
        path = [(px(31.5), py(DECK + 0.05))] + [
            (px(s), py(DECK + 0.05 - drop(s - lip, 0.004)[0]))
            for s in np.linspace(lip, r["s_mm"], 100)
        ]
        points = " ".join(f"{x:.2f},{y:.2f}" for x, y in path)
        out.append(
            f'<polyline points="{points}" fill="none" stroke="{accent}" stroke-width="4"/>'
        )
        x, y = path[-1]
        out.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{accent}"/>')
        line(x - 3, y + 5, offset + 282, 503, accent, 2)
        text(offset + 25, 530, f"{r['attack_deg']:.1f}°", 37, accent, True)
        text(offset + 25, 561, "First contact angle", 18, muted)
        text(offset + 25, 607, f"{margin:+.2f} mm", 26, ink, True)
        text(offset + 25, 636, "Loose tail at deck on return", 17, muted)
        text(
            offset + 25,
            673,
            "Nominal clearance" if margin > 0 else "Below the deck lip",
            18,
            accent,
            True,
        )
    text(
        42,
        736,
        "Coloured trace shows the advancing tip. A negative return margin predicts a strike during a loose re-feed.",
        19,
        ink,
    )
    text(
        42,
        768,
        "The sheet stays captured during ordinary reversals. Neither case proves capture of a folded corner.",
        18,
        muted,
    )
    return "\n".join(out + ["</svg>"]) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cad", action="store_true")
    p.add_argument(
        "--powered",
        action="store_true",
        help="include cabinet and powered lift in CAD check",
    )
    p.add_argument("--svg", type=Path)
    args = p.parse_args()
    results = study()
    if args.cad or args.powered:
        results["geometry"] = verify_cad(args.powered)
    if args.svg:
        args.svg.write_text(diagram(), encoding="utf-8")
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
