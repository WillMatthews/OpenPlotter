"""Export the pilot outside the machine board catalogue."""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "electronics" / "tools"))
import drawings
import publish


def main():
    drawings.TITLES["pilot"] = "External DC pilot"
    original = drawings.draw

    def all_fitted(board, tmp, cli):
        # Plate includes the six through-hole hand-fitted parts too.
        board.footprints = {
            p.GetReference(): p
            for p in board.board.GetFootprints()
            if not p.GetReference().startswith("H")
        }
        original(board, tmp, cli)

    drawings.draw = all_fitted
    design = publish.Design(HERE / "pilot.kicad_pcb")
    check = "--check" in sys.argv
    design.publish(check)
    if not check:
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "export",
                "step",
                "--force",
                "--drill-origin",
                "-o",
                HERE / "pilot.step",
                design.path,
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
