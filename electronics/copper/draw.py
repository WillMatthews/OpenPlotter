"""Two magnified views from the driver Gerbers. No board layout dependency."""

from html import escape

import shapely as sh

from electronics.copper.bypass import inspect
from electronics.copper.readback import HERE, read


def geometry(p):
    if p.is_empty:
        return ""
    if p.geom_type != "Polygon":
        return "".join(geometry(q) for q in getattr(p, "geoms", []))
    return "".join(
        "M" + " ".join(f"{x:.4f},{y:.4f}" for x, y in ring.coords) + "Z"
        for ring in [p.exterior, *p.interiors]
    )


def render():
    layers, d, _ = read(HERE.parent / "motion/fab/gerbers.zip")
    top = layers["motion-F_Cu.gbr"]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 686" role="img"><title>Two 5VOUT return paths on Motion A3</title><rect width="1200" height="686" fill="#f8f5ec"/><g font-family="DejaVu Sans,sans-serif" fill="#173842">'
    ]

    def text(x, y, value, size, colour="#173842", weight="normal"):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" font-weight="{weight}">{escape(value)}</text>'
        )

    text(
        38,
        49,
        "Motion A3    /    Top copper at the two motor drivers",
        30,
        weight="bold",
    )
    text(
        38,
        83,
        "The filter capacitor returns to the exposed pad. The surrounding fill stops short of that path.",
        20,
    )
    for j, (u, c, plus, minus) in enumerate(inspect(top, d)):
        centre = minus[-1].shape.centroid
        x, y = centre.x, centre.y
        x0 = 38 + j * 580
        text(
            x0,
            137,
            ("X" if j == 0 else "Y") + "    /    " + u + "   +   " + c,
            24,
            weight="bold",
        )
        scale = 64
        crop = sh.box(x - 5.2, y - 5.95, x + 3.25, y + 0.86)
        out.append(
            f'<g transform="translate({x0},{158}) scale({scale},{-scale}) translate({-x + 5.2},{-y - 0.86})">'
        )

        def add(parts, colour, crop=crop):
            inside = [q for q in parts if q.intersects(crop)]
            g = sh.union_all([q.intersection(crop) for q in inside]).simplify(0.002)
            out.append(f'<path d="{geometry(g)}" fill="{colour}" fill-rule="evenodd"/>')

        add([crop], "#142e39")
        add([f.shape for f in top], "#4c7280")
        add([f.shape for f in top if f.pad], "#91a9ac")
        add([f.shape for f in minus], "#4bd8b5")
        add([f.shape for f in plus], "#ff9950")
        add(d, "#0b1e28")
        out.append("</g>")
        text(x0 + 290, 222, "EP 29", 23, weight="bold")
        text(x0 + 231, 375, "8", 15, weight="bold")
        text(x0 + 106, 498, "2", 19, weight="bold")
        text(x0 + 227, 498, "1", 19, weight="bold")
    for x, col, s in [
        (38, "#ff9950", "5VOUT"),
        (212, "#4bd8b5", "Direct return"),
        (452, "#91a9ac", "Other pads"),
        (675, "#4c7280", "Other copper"),
        (921, "#0b1e28", "Drilled holes"),
    ]:
        out.append(
            f'<rect x="{x}" y="628" width="24" height="24" rx="5" fill="{col}"/>'
        )
        text(x + 36, 648, s, 19)
    (HERE / "drivers.svg").write_text("\n".join(out + ["</g></svg>"]) + "\n")


if __name__ == "__main__":
    render()
