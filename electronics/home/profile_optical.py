"""Generate a fresh OpenPlotter Motion optical home profile. No hardware I/O."""

import argparse
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / "firmware" / "motion.yaml"
PIN = "      limit_neg_pin: gpio.34:low\n"
HEADER = "# TCST2103 ONLY. HOME_N now asserts HIGH at A.J5. Supply IR LED via 82 ohm from A.J6.2.\n"


def optical(text):
    if (
        text.count("board: OpenPlotter Motion\n") != 1
        or text.count(PIN) != 1
        or text.count("gpio.34") != 1
        or text.count("limit_neg_pin:") != 1
    ):
        raise ValueError("expected the Motion dry-contact X profile")
    original = SOURCE.read_text()
    if text != original:
        # Allow the optional FS90 trial as the only other change.
        import re
        import sys

        sys.path.insert(0, str(SOURCE.parent))
        from pen_profile import trial

        pulses = re.findall(
            r"^        (?:min|max)_pulse_us: (\d+)$", text, re.MULTILINE
        )
        if (
            len(pulses) != 2
            or trial(original, down=int(pulses[0]), up=int(pulses[1])) != text
        ):
            raise ValueError("review changes to source profile")
    return HEADER + text.replace(PIN, PIN.replace(":low", ":high"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path, default=SOURCE)
    args = parser.parse_args()
    try:
        result = optical(args.source.read_text())
        with args.output.open("x") as out:
            out.write(result)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
