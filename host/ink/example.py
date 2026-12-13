"""Rebuild the fictional, deliberately blocked HTML walkthrough. No saved observations."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory

if __package__:
    from . import trial
else:
    import trial


def edit(root, name, change):
    path = root / (name + ".csv")
    with path.open(encoding="utf8", newline="") as f:
        rows = list(csv.reader(f))
    change(rows)
    with path.open("w", encoding="utf8", newline="") as f:
        csv.writer(f).writerows(rows)


def fictional(root):
    trial.new(root)
    values = [
        "Fictional pen A",
        "Fine",
        "Black",
        "Example lot Q",
        "80",
        "Face 1",
        "Rig F · 14 gf",
        "Illustration only",
        "Dense hatch example",
        "F0",
        120,
        0.1,
        0.5,
        0,
        1,
        "no",
        "no",
        "no",
        "no",
        "no",
    ]

    def setup(rows):
        for row, v in zip(rows[1:], values, strict=True):
            row[1] = v

    def head(rows):
        for i, row in enumerate(rows[1:]):
            row[1:] = [
                11,
                18,
                17 if i == 1 else 10,
                18,
                3.93 if i == 1 else 4.2,
                "clip-" + row[0],
            ]

    def contacts(rows):
        for i, row in enumerate(rows[1:7]):
            t = int(row[0])
            row[2:] = [
                f"P{i}",
                t + 0.1,
                "yes" if i == 0 else "no",
                "no",
                f"S{i}",
                t + 0.2,
                "yes" if i < 3 else "no",
            ]

    def pages(rows):
        for i, row in enumerate(rows[1:3]):
            row[1:] = [
                f"Art{i}",
                18 + i,
                370,
                32,
                22,
                26 * i,
                47 + 32 * i,
                "no",
                "yes" if i else "no",
                "no",
                "no",
                "no",
                "no",
            ]

    for key, func in [
        ("setup", setup),
        ("head", head),
        ("contacts", contacts),
        ("pages", pages),
    ]:
        edit(root, key, func)


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        root = Path(temp) / "fiction"
        fictional(root)
        result = trial.assess(root)
        if not result["issues"] or result["next_trial_wait_s"]:
            raise ValueError("example must stop")
        Path(__file__).with_name("example.html").write_text(
            trial.render(result, example=True), encoding="utf8"
        )
