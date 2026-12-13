"""Generate explicitly fictional records. Never use these values as measurements."""

from pathlib import Path

from dry import FIELDS, KEYS, layout, save_csv

SETUP = (
    "synthetic",
    "2026-03-04",
    "Example operator",
    "Mock jig A",
    "80 gsm scrap mock lot, long grain",
    "A4 dry blanks, illustrative values",
    "Fictional frames only",
    "0.04",
    "1",
    "8",
    "held",
    "held",
    "held",
)


def clean(tens=3):
    return [
        [
            *key,
            key[2],
            f"{(i % 5 - 2) * 0.05:.2f}",
            f"{(i % 5 - 2) * 0.05 + 0.03:.2f}",
            str(22 - i % 4),
            str(38 + i % 6),
            str(239 + i % 27),
            "ok",
            "",
        ]
        for i, key in enumerate(layout(tens))
    ]


def save(folder, rows, setup=SETUP, tens=3):
    folder.mkdir(parents=True, exist_ok=False)
    save_csv(
        folder / "setup.csv",
        ("field", "value"),
        [*zip(KEYS, setup, strict=True), ("ten_sheet_batches", str(tens))],
    )
    save_csv(folder / "sheets.csv", FIELDS, rows)


def failures():
    rows = clean()
    rows[15][3:] = [
        "",
        "0.11",
        "0.14",
        "16",
        "41",
        "",
        "jam+exit+crease+excluded",
        "Trailing corner trapped. Exclusion requested for camera bump.",
    ]
    for row in rows[16:24]:
        row[3:] = [""] * 6 + ["not_run", "Stopped after sheet 16"]
    rows[24][10] = "Further attempt despite hold. Invalid sequence."
    rows[25][3:] = [
        "",
        "0.03",
        "0.01",
        "20",
        "42",
        "",
        "hang",
        "Hanging by one corner. Never seated.",
    ]
    for row in rows[26:]:
        row[3:] = [""] * 6 + ["not_run", "Trial stopped"]
    return rows


if __name__ == "__main__":
    for name, rows in [("clean", clean()), ("faults", failures())]:
        save(Path(__file__).with_name("examples") / name, rows)
