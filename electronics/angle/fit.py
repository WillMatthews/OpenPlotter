"""Fit the populated KiCad STEP against the feedback carrier and screw heads.

kicad-cli pcb export step -f --drill-origin --subst-models -o /tmp/angle.step electronics/angle/angle.kicad_pcb
PYTHONPATH=cad python electronics/angle/fit.py /tmp/angle.step
"""

import argparse
from pathlib import Path
import cadquery as cq
import feedback as fb


def check(path):
    loaded = cq.importers.importStep(str(path))
    parts = sorted(loaded.solids().vals(), key=lambda s: s.BoundingBox().xmin)
    if len(parts) != 4:
        raise ValueError(f"Expected board plus three components, got {len(parts)}")
    hardware = {
        k: s.val()
        for k, (s, *_) in fb.head().items()
        if k not in {"pcb", "ic", "socket_-1", "socket_1", "connector"}
    }
    gap = {}
    for name, s in zip(("pcb", "C1", "U1", "J1"), parts):
        installed = (
            s.translate((-12.7, -8.89, -fb.PCB_T))
            .rotate((0, 0, 0), (0, 0, 1), 90)
            .rotate((0, 0, 0), (0, 1, 0), 90)
            .translate((fb.PCB_X, 0, 0))
        )
        bb = installed.BoundingBox()
        if name == "U1":
            assert abs(bb.center.y) < 0.01 and abs(bb.center.z) < 0.01
        if name == "pcb":
            # Check a nominal Ø2 major diameter through the drilled stack
            # independently of the existing printed thread core mockup.
            for y, z in fb.BOARD_HOLES:
                probe = fb.round_x(fb.PCB_X - 0.8, y, z, 6, 2).val()
                gap[name, "M2"] = installed.distance(probe)
                assert gap[name, "M2"] >= 0.099
        for ref, solid in hardware.items():
            clearance = installed.distance(solid)
            if clearance < 0.0001 and installed.intersect(solid).Volume() > 0.00001:
                raise ValueError(f"{name} interferes with {ref}")
            gap[name, ref] = clearance
    for key in [("U1", "magnet"), ("C1", "carrier"), ("J1", "carrier"), ("pcb", "M2")]:
        print(" / ".join(key), f"{gap[key]:.3f} mm")
    assert gap["U1", "magnet"] >= 1.49
    return gap


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", type=Path)
    check(parser.parse_args().step)
