"""Check the released KiCad board against the external pilot net schedule."""

import csv
import json
import math
import sys
import zipfile
from itertools import product
from pathlib import Path

import pcbnew as pcb

HERE = Path(__file__).resolve().parent
E = HERE.parents[1] / "electronics"
sys.path.insert(0, str(E / "power"))
import power


def read(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def connectivity(board):
    names = {
        a: r["node"]
        for r in read(E / "power" / "pilot.csv")
        for a in r["connections"].split()
    }
    # Pin order from the component drawings, not extracted from layout.py.
    names.update(STOP_F="STOP_F", ARM_RET="ARM_RET")
    pinout = {
        "F4": "STOP.IN STOP_F",
        "R25": "ARM.OUT ARM_RET",
        "J1": "F0.OUT JACK.SLEEVE",
        "J2": "RP.B JACK.SLEEVE",
        "J3": "RP.B RP.A",
        "J4": "STOP_F STOP.OUT -",
        "J5": "ARM_RET ARM.IN",
        "J6": "R20.B R21.B R22.B -",
        "K1": "K1.COM K1.A1 K1.NO - K1.A2",
        "U5": "REF.REF REF.A REF.K",
        "Q1": "Q1.G Q1.S Q1.D",
        "Q3": "Q3.G Q3.S Q3.D",
        "Q2": "Q2.S Q2.S Q2.S Q2.G Q2.D Q2.D Q2.D Q2.D",
    }
    for ref, n in [("U1", 8), ("U2", 14), ("U3", 14), ("U4", 14)]:
        pinout[ref] = " ".join(ref + "." + str(i) for i in range(1, n + 1))
    for prefix, suffix, indices in [
        ("C", "+-", range(1, 10)),
        ("D", "KA", range(1, 9)),
        ("R", "AB", list(range(1, 20)) + [23, 24]),
    ]:
        for i in indices:
            ref = prefix + str(i)
            pinout[ref] = " ".join(ref + "." + a for a in suffix)
    expected = {
        (ref, str(i)): names.get(key, "")
        for ref, sequence in pinout.items()
        for i, key in enumerate(sequence.split(), 1)
    }
    found = {
        (fp.GetReference(), pad.GetNumber()): pad.GetNetname()
        for fp in board.GetFootprints()
        for pad in fp.Pads()
        if pad.GetNumber()
    }
    assert expected.keys() == found.keys()
    for key, value in expected.items():
        assert (
            found[key] == value if value else found[key].startswith("unconnected-")
        ), key
    for node in ("P0", "BUS", "RAMP"):
        assert any(
            p.GetNetname() == node and p.GetWidth() >= pcb.FromMM(3)
            for p in board.GetTracks()
        )
    return len(found)


def geometry(board):
    # Conservative rectangular pad bounds on all orthogonal SMD footprints.
    pads = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if p.GetDrillSize().x:
                continue
            a = p.GetPosition()
            w, h = p.GetSizeX(), p.GetSizeY()
            if round(p.GetOrientationDegrees()) % 180:
                w, h = h, w
            pads.append((a.x, a.y, w / 2, h / 2))
    vias = [v for v in board.GetTracks() if isinstance(v, pcb.PCB_VIA)]
    clearance = min(
        pcb.ToMM(
            math.hypot(
                max(0, abs(v.GetPosition().x - x) - w),
                max(0, abs(v.GetPosition().y - y) - h),
            )
            - v.GetWidth(pcb.F_Cu) / 2
        )
        for v in vias
        for x, y, w, h in pads
    )
    assert clearance >= 0.18
    # Require the principal return strip on the back to stay free of signal tracks.
    for t in board.GetTracks():
        if t.GetLayer() == pcb.B_Cu or isinstance(t, pcb.PCB_VIA):
            assert min(t.GetStart().y, t.GetEnd().y) >= pcb.FromMM(70 + 9.6)
    return {"vias": len(vias), "minimum_via_to_SMD_pad_mm": round(clearance, 4)}


def money(board):
    parts = {
        p["code"]: p
        for source in [HERE / "extra.csv", E / "assembly" / "catalogue.csv"]
        for p in read(source)
    }
    fab = HERE / "fab"
    placed = {r["Designator"]: r for r in read(fab / "placements.csv")}
    unique = set()
    by_method = {}
    for group in read(fab / "bom.csv"):
        code = group["LCSC Part #"]
        row = parts[code]
        refs = group["Designator"].split(", ")
        assert group["Comment"] == row["mpn"] and int(row["presale"]) >= len(refs)
        assert not unique.intersection(refs)
        unique.update(refs)
        method = row["method"]
        by_method[method] = by_method.get(method, 0) + float(row["usd"]) * len(refs)
        for ref in refs:
            fp = board.FindFootprintByReference(ref)
            angle = (
                fp.GetOrientationDegrees() + float(placed[ref]["Rotation"]) * -1
            ) % 360
            if ref[0] in "DQJ":
                # D1-D8 band and Q2 pin 1. The KiCad SOT-23 pad 1-2 axis is -90.
                axis = -90 if ref in ("Q1", "Q2", "Q3") else 0
                assert (axis + angle) % 360 == int(row["axis_ccw"]), ref
    assert unique == set(placed)
    hand = {p["ref"] for p in read(HERE / "hand.csv")}
    assert hand.isdisjoint(unique)
    assert unique | hand == {
        p.GetReference()
        for p in board.GetFootprints()
        if not p.GetReference().startswith("H")
    }
    with zipfile.ZipFile(fab / "gerbers.zip") as z:
        assert z.testzip() is None and any(n.endswith(".drl") for n in z.namelist())
    ex_pilot = sum(float(r["ex_GBP"]) for r in read(HERE / "hand.csv"))
    # Remove replaced transistors, perfboard and loose parts from the original pilot.
    ref = read(E / "power" / "parts.csv")
    replaced = sum(
        float(r["GBP_each"]) * int(r["minimum"]) * (1.2 if r["class"] == "ex" else 1)
        for r in ref
        if r["item"].startswith(("Q1/", "Q2 ", "Pilot perfboard"))
    )
    loose = (
        1.2 * (0.043 + 0.048 + 0.070 + 7 * 0.0347) + 1
    )  # three sense arms, remote diode allowance
    out = {
        "placed": len(unique),
        "USD": {k: round(v, 4) for k, v in by_method.items()},
        "hand_GBP_ex": round(ex_pilot, 4),
    }
    for assisted in (False, True):
        amount = (
            power.cost(assisted, "supervisor")["estimate_GBP"]
            - replaced
            + loose
            + 1.2 * 0.50
        )
        out["assisted_GBP" if assisted else "handfeed_GBP"] = round(amount, 3)
    return out


def checks():
    for inputs in product((False, True), repeat=4):
        for stop, reset in product((False, True), repeat=2):
            latch = power.Interlock()
            assert not latch.tick(True, reset=True)
            assert not latch.tick(True)
            assert not latch.tick(False)
            assert latch.tick(True, settled=False, branches=inputs)
            ok = all(inputs) and not (stop or reset)
            assert latch.tick(True, stop=stop, reset=reset, branches=inputs) == ok
            assert latch.tick(True) == ok
    # Nominal constant-current precharge model, fixed-low source 11.64 V.
    threshold = power.crossing(30000)
    steady = (11.64 - max(threshold)) / (3.465 + 0.18)
    step = 5 / (1 + 3.465 / 0.12)
    return {
        "bus_V": threshold,
        "steady_A": steady,
        "step_limit_A": step,
        "blind_ms": [
            1e3 * power.delay(r, c, k)
            for r, c, k in [
                (99000, 0.88, 0.30),
                (100000, 2.2, 0.5),
                (101000, 2.64, 0.8),
            ]
        ],
        "case_V": {r: power.supply(res=r)["buck_input_V"] for r in (0.08, 0.16, 0.24)},
    }


if __name__ == "__main__":
    board = pcb.LoadBoard(str(HERE / "pilot.kicad_pcb"))
    print(
        json.dumps(
            {
                "geometry": geometry(board),
                "pads": connectivity(board),
                "budget": money(board),
                "screen": checks(),
            },
            indent=2,
        )
    )
