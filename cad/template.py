"""Generate a full-scale two-corner drill template for the 400 mm M1 base."""

from pathlib import Path

DEST = Path(__file__).resolve().parents[1] / "docs" / "base.svg"


def generate():
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">',
        '<rect width="210" height="297" fill="white"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#1e313b">',
    ]

    def line(x, y, a, b, color="#263b45", stroke=0.22, extra=""):
        out.append(
            f'<path d="M{x} {y}L{a} {b}" stroke="{color}" stroke-width="{stroke}" {extra}/>'
        )

    def label(x, y, text, size=3, anchor="start", weight=400):
        out.append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{text}</text>'
        )

    label(15, 17, "OpenPlotter", 6, weight=700)
    label(195, 17, "M1   /   BASE   •   400 × 250 × 12 mm", 3.6, "end", 700)
    label(
        15,
        26,
        "Print A4 at 100%. Verify both scale bars before cutting along the two rectangles.",
        3.6,
    )
    for name, front, d in [("LEFT", 139, 1), ("RIGHT", 253, -1)]:
        edge = 15 if d == 1 else 195
        out.append(
            f'<rect x="15" y="{front - 100}" width="180" height="100" fill="none" stroke="#243740" stroke-width=".25"/>'
        )
        label(105, front - 87, name + "   /   TOP VIEW", 5, "middle", 700)
        label(
            105,
            front - 79,
            "Match the marked corner to the front " + name.lower() + " corner.",
            3.3,
            "middle",
        )
        label(
            105, front - 68, "+    M4 mounting centre  •  two per side", 3.2, "middle"
        )
        label(
            105,
            front - 61,
            "○    Spring hook reference  •  check spring first",
            3.2,
            "middle",
        )
        line(15, front - 40, 195, front - 40, "#308493", 0.25, 'stroke-dasharray="3 2"')
        label(105, front - 43, "DRIVE SHAFT   /   40 FROM FRONT", 3.4, "middle", 700)
        for u, v in [(29, 24), (29, 63), (44, 15)]:
            x, y = edge + d * u, front - v
            color = "#cb5322" if u == 44 else "#152932"
            out.append(
                f'<circle cx="{x}" cy="{y}" r="2" stroke="{color}" stroke-width=".28" fill="none"/>'
            )
            if u != 44:
                line(x - 4, y, x + 4, y)
                line(x, y - 4, x, y + 4)
            label(x, y - 6, f"{u} × {v}", 2.7, "middle")
        line(edge, front, edge + d * 14, front, "#d65526", 1)
        line(edge, front, edge, front - 14, "#d65526", 1)
        label(105, front - 7, "FRONT EDGE   /   OPERATOR", 4, "middle", 700)
        # A 50 mm vertical check on each template.
        x = edge + 165 * d
        line(x, front - 73, x, front - 23)
        for y in (front - 73, front - 23):
            line(x - 2, y, x + 2, y)
        label(x, front - 18, "50 mm", 3, "middle")
    line(55, 274, 155, 274)
    for x in (55, 155):
        line(x, 271, x, 277)
    label(105, 270, "100 mm", 3.5, "middle", 700)
    label(
        105,
        286,
        "Hole coordinates measure inward from the marked side × back from the front, in mm.",
        3.2,
        "middle",
    )
    out.append("</g></svg>")
    DEST.write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    generate()
