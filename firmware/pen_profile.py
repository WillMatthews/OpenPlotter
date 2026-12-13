"""Write a separate unloaded FEETECH FS90 trial profile for a matching board."""

import argparse
from pathlib import Path

HERE = Path(__file__).resolve().parent


def trial(text, *, down=1658, up=1362):
    # Restrict this first unloaded trial to a small sweep around centre.
    if (
        type(up) is not int
        or type(down) is not int
        or not 1340 <= up < 1500 < down <= 1660
    ):
        raise ValueError("expected FS90 trial with shorter pulse at Z4")
    for field, old, new in (("min_pulse_us", 1350, down), ("max_pulse_us", 1650, up)):
        target = f"        {field}: {old}\n"
        if text.count(target) != 1:
            raise ValueError("review changed controller profile")
        text = text.replace(target, f"        {field}: {new}\n")
    return (
        "# Unloaded FS90 trial only. Verify sense and travel before coupling.\n" + text
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", choices=("motion", "dlc32"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--down", type=int, default=1658)
    parser.add_argument("--up", type=int, default=1362)
    args = parser.parse_args()
    path = HERE / ("motion.yaml" if args.board == "motion" else "config.yaml")
    try:
        result = trial(path.read_text(), down=args.down, up=args.up)
        with args.output.open("x") as f:
            f.write(result)
    except (OSError, ValueError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
