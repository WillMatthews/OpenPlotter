"""Assemble the optional full-rate version of the unpowered Pico diagnostic in a fresh directory."""

import shutil
from argparse import ArgumentParser
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "diagnostic"


def prepare(dest):
    text = (SOURCE / "main.c").read_text()
    for original, replacement in [
        ("next_report = r.stamp + 100000;", "next_report = r.stamp + 1;"),
        (
            "queue_init(&messages, sizeof(Snapshot), 2);",
            "queue_init(&messages, sizeof(Snapshot), 32);",
        ),
    ]:
        if text.count(original) != 1:
            raise ValueError("diagnostic sampling loop changed, review capture cadence")
        text = text.replace(original, replacement)
    dest.mkdir(exist_ok=False)
    for name in (
        "CMakeLists.txt",
        "report.c",
        "report.h",
        "diagnostic.c",
        "diagnostic.h",
    ):
        shutil.copyfile(SOURCE / name, dest / name)
    (dest / "main.c").write_text(text)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    prepare(parser.parse_args().destination)
