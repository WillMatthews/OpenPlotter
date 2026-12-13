"""Compare the previous drill coordinates with the current mask and paste plots."""

import shapely as sh
from audit import HERE, read


def path(p):
    ring = p.exterior.simplify(0.002).coords
    return "M" + " ".join(f"{x:.3f},{y:.3f}" for x, y in ring) + "Z"


def figure():
    _, _mask, paste, holes = read(HERE.parent / "motion/fab/gerbers.zip")
    # Prior A1 plated via centres in the published Gerber frame, mm.
    old = {
        "C16": [(x, y) for x in (41.15, 42.65) for y in (61.8, 65.2)],
        "C8": [(x, y) for x in (80.55, 83.5) for y in (11, 12, 13)],
        "U4": [(63.2, 21.025), (64.3, 21.025)],
    }
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 612">',
        '<rect width="1000" height="612" fill="#f9f6ee"/>',
        '<g font-family="sans-serif" fill="#203442">',
        '<text x="30" y="44" font-size="25" font-weight="bold">Motion   /   Solder paste and drill clearance</text>',
        '<text x="30" y="77" font-size="16">Green shows paste. Circles mark actual drill diameters. Each column uses its own scale.</text>',
    ]
    for j, (ref, x, y, w, h) in enumerate(
        [
            ("C16", 41.9, 63.5, 4.5, 4.8),
            ("C8", 82, 12, 6.0, 4.8),
            ("U4", 63.5, 21, 4.8, 4.8),
        ]
    ):
        cx = 275 + j * 285
        bounds = sh.box(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        apertures = [p for _, p in paste if p.intersects(bounds)]
        legend = ref if ref != "C16" else "C16   /   also C26"
        lines.append(
            f'<text x="{cx}" y="116" font-size="19" font-weight="bold" text-anchor="middle">{legend}</text>'
        )
        for row in range(2):
            cy = 232 + row * 222
            zoom = min(255 / w, 188 / h)
            if not j:
                label = ["A1", "A2"][row]
                desc = ["Withdrawn", "For review"][row]
                lines.append(
                    f'<text x="30" y="{cy}" font-size="23" font-weight="bold">{label}</text><text x="30" y="{cy + 23}" font-size="15">{desc}</text>'
                )
            lines.append(
                f'<g transform="translate({cx} {cy}) scale({zoom} {-zoom}) translate({-x} {-y})"><path d="{path(bounds)}" fill="#e2e7e5"/>'
            )
            for p in apertures:
                lines.append(
                    f'<path d="{path(p.intersection(bounds))}" fill="#429888"/>'
                )
            drills = (
                holes if row else [sh.Point(x0, y0).buffer(0.15) for x0, y0 in old[ref]]
            )
            for d in drills:
                if not bounds.contains(d):
                    continue
                color = (
                    "#c63317"
                    if min(d.distance(p) for p in apertures) < 0.00001
                    else "#17374a"
                )
                lines.append(
                    f'<path d="{path(d)}" fill="{color}" stroke="#fff" stroke-width=".027"/>'
                )
            lines.append("</g>")
        r = sh.union_all([a for n, a in paste if n == ref])
        gap = min(r.distance(d) for d in holes)
        lines.append(
            f'<text x="{cx}" y="590" text-anchor="middle" font-size="18">{gap:.2f} mm minimum</text>'
        )
    return "\n".join(lines + ["</g></svg>"]) + "\n"


if __name__ == "__main__":
    (HERE / "clearance.svg").write_text(figure())
