"""Optional installed STEP inspection with CadQuery 2.6+."""

from itertools import combinations
from pathlib import Path

from cadquery import importers


def check(path):
    case = importers.importStep(str(path)).val()
    solids = case.Solids()
    bounds = [s.BoundingBox() for s in solids]
    envelope = case.BoundingBox()
    assert len(solids) == 56, (
        f"{len(solids)} solids, expected 55 components and the board"
    )
    assert abs(envelope.xlen - 92) < 0.01 and abs(envelope.ylen - 72) < 0.01
    assert -4 < envelope.zmin and envelope.zmax < 22
    tested = 0
    headers = set()
    pcb = max(range(len(solids)), key=lambda i: bounds[i].xlen)
    for a, b in combinations(range(len(solids)), 2):
        x, y = bounds[a], bounds[b]
        if any(
            min(getattr(x, d + "max"), getattr(y, d + "max"))
            - max(getattr(x, d + "min"), getattr(y, d + "min"))
            <= 0.001
            for d in "xyz"
        ):
            continue
        tested += 1
        common = solids[a].intersect(solids[b])
        volume = common.Volume()
        if volume >= 0.001 and pcb in (a, b):
            # The JST library solids have a jog in the pins below the header.
            # Report that fit question separately and reject any other overlap.
            part = b if a == pcb else a
            centre = round(bounds[part].center.x, 2)
            assert centre in (15.5, 35.25, 75.75)
            contact = common.BoundingBox()
            assert volume < 0.12 and 8.3 < contact.ymin < contact.ymax < 8.7
            assert contact.zmax < 0.65 and contact.zmin > -0.01
            print(f"Inspect XH at X {centre}, model overlap {volume:.4f} mm³")
            headers.add(centre)
            continue
        assert volume < 0.001, (a, b, volume)
    assert len(headers) == 3
    print(
        f"{len(solids)} solids, {tested} candidate pairs. Z range {envelope.zmin:g} to {envelope.zmax:g} mm."
    )


if __name__ == "__main__":
    check(Path(__file__).with_name("pilot.step"))
