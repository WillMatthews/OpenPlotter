"""Optional CadQuery check of reserved volumes over the OPEN M1 bench."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cad"))
import rig
from rig import block


def reserve():
    # Example boxes only. Measure the particular mouse and its optical offset.
    z = rig.NIP + rig.PAPER + 0.5
    models = {"bridge": block(0, 7.5, 134, 500, 20, 20)}
    for s in (-1, 1):
        models[f"post{s}"] = block(s * 232, 7.5, 56, 20, 20, 136)
        models[f"mouse{s}"] = block(s * 90, 7.5, z + 20, 70, 132, 40)
        models[f"clip{s}"] = block(
            s * 90, 7.5, (z + 40 + 124) / 2, 70, 20, 124 - (z + 40)
        )
    return models


def main():
    boxes = reserve()
    for narrow in (False, True):
        for economy in (False, True):
            for lift in (0, 4, 8):
                original = rig.assembly(lift=lift, narrow=narrow, economy=economy)
                closest = min(
                    (p.val().distance(q.val()), a, b)
                    for a, p in boxes.items()
                    for b, (q, *_) in original.items()
                )
                if closest[0] < 0.49:
                    raise ValueError((narrow, economy, lift, closest))
                print(narrow, economy, lift, closest)


if __name__ == "__main__":
    main()
