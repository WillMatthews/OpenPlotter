"""Small-signal paths and forced load transients. Invoke from the repository root."""

import argparse
import json
import math
import re
import subprocess
import tempfile
from itertools import product
from pathlib import Path

if __package__:
    from .netlist import interfaces, read
else:
    from netlist import interfaces, read

HERE = Path(__file__).resolve().parent


class Solver:
    def __init__(self, folder):
        self.folder = folder
        self.count = 0

    def __call__(self, name, deck, measures, analysis=".tran 100n 2m"):
        self.count += 1
        path = self.folder / (name + ".cir")
        path.write_text(
            name
            + "\n"
            + deck
            + "\n"
            + analysis
            + "\n"
            + "".join(
                f".meas {analysis.split()[0][1:]} {key} {expr}\n"
                for key, expr in measures.items()
            )
            + ".end\n"
        )
        log = subprocess.run(
            ["ngspice", "-n", "-b", path], check=False, capture_output=True, text=True
        )
        result = {}
        for key in measures:
            match = re.search(rf"^{key}\s*=\s*(\S+)", log.stdout, re.MULTILINE)
            if log.returncode or not match or not math.isfinite(float(match[1])):
                raise RuntimeError(f"{name} failed: {log.stderr} {log.stdout[-800:]}")
            result[key] = float(match[1])
        return result


def rails(b, solve, trip):
    motion = b["motion"].part("C8", "V5", "GND")
    lean = b["lean"].part("C3", "SERVO_5V", "GND")
    transport = sum(
        b["transport"].part(ref, "ACT_5V1", "GND") for ref in ("C1", "C2", "C18", "C19")
    )
    results = {}
    # Voltage specified AT the converter. Measured lead loop includes both conductors.
    for name, v, path, bulk, cable, edge, dip, local in [
        ("hand", 5, 0, 0, 0.218, 10, 0, 1),
        ("hand_dip", 5, 0, 0, 0.218, 10, 0.05, 1),
        ("hand_fast", 5, 0, 0, 0.218, 1, 0, 1),
        ("hand_low_r", 5, 0, 0, 0.16, 1, 0.05, 47),
        ("lean", 5, 0.03, lean, 0.218, 10, 0, 1),
        ("lean_trim", 5.1, 0.03, lean, 0.218, 10, 0, 1),
        ("motion", 5.16, 0.086, motion + 0.0047, 0.16, 10, 0, 1),
        ("motion_fast", 5.16, 0.086, motion + 0.0047, 0.16, 1, 0, 1),
        ("motion_local", 5.16, 0.086, motion + 0.0047, 0.16, 1, 0, 47),
        ("motion_high", 5.20, 0.086, motion + 0.0047, 0.16, 1, 0, 47),
        ("motion_stock", 5.10, 0.086, motion, 0.32, 10, 0, 1),
        ("motion_dip", 5.16, 0.086, motion + 0.0047, 0.16, 10, 0.15, 1),
        ("hand_local", 5, 0, 0, 0.218, 1, 0, 47),
        ("hand_local_dip", 5, 0, 0, 0.218, 1, 0.05, 47),
        ("hand_trim", 5.1, 0, 0, 0.218, 1, 0.05, 47),
    ]:
        board = "src"
        deck = f"Vsrc src 0 PULSE({v} {v - dip} 100u 5u 5u 200u 4m)\n"
        if bulk:
            board = "board"
            deck += f"Rfeed src board {path}\nResr board cap .03\nCbulk cap 0 {bulk * 0.8}\n"
        if name.startswith("motion"):
            deck += f"Ilogic board 0 PULSE(.275 .55 100u {edge}u {edge}u 1m 4m)\n"
        deck += f"""Rwire {board} lead {cable}
Lwire lead load 0.5u
Rlocal load local .05
Clocal local 0 {local}u
Ipen load 0 PULSE(0 .8 100u {edge}u {edge}u 1m 4m)"""
        measures = {
            "min_v": "MIN v(load)",
            "max_v": "MAX v(load)",
            "held_v": "FIND v(load) AT=1m",
            "board_v": f"MIN v({board})",
        }
        results[name] = solve(name, deck, measures, ".tran 25n 2m")
        if name in ("hand", "motion_fast", "motion_local", "hand_trim"):
            for inductance in (0.2, 1):
                key = name + "_L" + str(int(inductance * 1000))
                results[key] = solve(
                    key,
                    deck.replace("0.5u", f"{inductance}u"),
                    measures,
                    ".tran 25n 2m",
                )
    for n in (1, 2, 4):
        for dip in (0, 0.20, 0.35):
            name = f"roller_{n}_dip{int(dip * 1000)}"
            deck = f"""Vsrc src 0 PULSE(5.05 {5.05 - dip} 100u 5u 5u 200u 4m)
Rfeed src tap .06
Rboard tap load .03
Resr load cap .03
Cbulk cap 0 {transport * 0.8}
Icoil load 0 .01
Imotor load 0 PULSE(0 {0.7 * n} 100u 10u 10u 1m 4m)"""
            results[name] = solve(
                name,
                deck,
                {
                    "min_v": "MIN v(load)",
                    "max_v": "MAX v(load)",
                    "held_v": "FIND v(load) AT=1m",
                    "tap_v": "MIN v(tap)",
                    **(
                        {
                            "below_s": f"TRIG v(tap) VAL={trip} FALL=1 TARG v(tap) VAL={trip} RISE=1"
                        }
                        if dip == 0.35
                        else {}
                    ),
                },
            )
    return results


def optics(b, solve):
    t = b["transport"]
    pull = t.part("R29", "DROP", "V3V3")
    results = {}
    for kind in ("rx", "reflect"):
        p = b["paper-" + kind]
        rx = kind == "rx"
        fb = "REF" if rx else "LIGHT_N"
        values = [
            p.part("R" + str(i), a, z)
            for i, (a, z) in enumerate(
                [
                    ("V3V3", "LIGHT_N"),
                    ("LIGHT_N", "GND"),
                    ("V3V3", "REF"),
                    ("GND", "REF"),
                    (fb, "PAPER_N"),
                ],
                1,
            )
        ]

        # Bound both switching directions using the output state BEFORE transition.
        def threshold(high, v, r, bias, offset, low, rx=rx):
            r1, r2, r3, r4, r5 = r
            feedback = r5 + pull if high else r5
            out = v if high else low
            ref = (v / r3 + bias + (out / feedback if rx else 0)) / (
                1 / r3 + 1 / r4 + (1 / feedback if rx else 0)
            )
            light = ref + offset
            return 1e6 * (
                (v - light) / r1
                - light / r2
                + bias
                + (0 if rx else (out - light) / feedback)
            )

        for high in (True, False):
            label = kind + ("_assert" if high else "_clear")
            deck = "Vrail V3V3 0 3.3\nVphoto sweep 0 0\nGphoto LIGHT_N 0 sweep 0 1u\n"
            for i, r in enumerate(values, 1):
                a, z = [p.nets["R" + str(i), str(n)] for n in (1, 2)]
                deck += f"R{i} {a} {z} {r}\n"
            deck += f"Rpull V3V3 PAPER_N {pull}\nEdiff diff 0 LIGHT_N REF 1\n"
            if not high:
                deck += "Vlow PAPER_N 0 0\n"
            deck = deck.replace("GND", "0")
            result = solve(
                label,
                deck,
                {"nominal_ua": "WHEN v(diff)=0 CROSS=1"},
                ".dc Vphoto 0 150 .01",
            )
            if not math.isclose(
                result["nominal_ua"],
                threshold(high, 3.3, values, 0, 0, 0),
                rel_tol=1e-5,
            ):
                raise ValueError(label)
            corners = [
                threshold(
                    high, v, [r * s for r, s in zip(values, signs)], bias, offset, low
                )
                for signs in product((0.99, 1.01), repeat=5)
                for v, bias, offset, low in product(
                    (3.2, 3.4), (-250e-9, 250e-9), (-0.007, 0.007), (0, 0.15)
                )
            ]
            results[label] = dict(result, min_ua=min(corners), max_ua=max(corners))
    p = b["paper-analog"]
    deck = f"""Vcc supply 0 3.3
R1 supply light {p.part("R1", "V3V3", "LIGHT_N")}
R2 light 0 {p.part("R2", "GND", "LIGHT_N")}
R3 light adc {t.part("R3", "ADC_IN", "THICK")}
C6 adc 0 {t.part("C6", "THICK", "GND")}
Iphoto light 0 PULSE(0 100u 10u 1n 1n 800u 2m)"""
    results["analog"] = solve(
        "analog",
        deck,
        {
            "dark_v": "FIND v(adc) AT=5u",
            "lit_v": "FIND v(adc) AT=750u",
            "settle_s": "TRIG v(adc) VAL=1.649 FALL=1 TARG v(adc) VAL=1.155 FALL=1",
        },
        ".tran 50n 800u",
    )
    for kind in ["reflect", "tx"]:
        r = b["paper-" + kind].part("R6", "V3V3", "IR_A")
        results[kind + "_led_ma"] = 1000 * (3.3 - 1.2) / r
    return results


def controls(b, solve):
    p = b["pilot"]
    results = {}
    for i, (line, top) in enumerate(
        [
            ("X", 24000),
            ("A", 8660),
            ("B", 8660),
            ("BUS", p.part("R23", "MON_BUS", "BUS")),
        ]
    ):
        node = "MON_" + line
        p.pin("U4", 5 + i * 2, node)
        p.pin("U4", 4 + i * 2, "REF")
        bottom = p.part(f"R{11 + i}", node, "GND")
        if i < 3:
            p.pin("J6", i + 1, node)
        key = "pilot_" + line
        measures = {}
        deck = "Vrail rail 0 0\n"
        for sign, corner in enumerate(["low", "nom", "high"], -1):
            ref = 2.495 * (1 + sign * 0.005) + sign * 0.01
            deck += f"Rt{corner} rail {corner} {top * (1 + sign * 0.01)}\nRb{corner} {corner} 0 {bottom * (1 - sign * 0.01)}\n"
            measures[corner] = "WHEN v(" + corner + ")=" + str(ref) + " RISE=1"
        results[key] = solve(key, deck, measures, ".dc Vrail 0 12 .001")
    results["delay"] = solve(
        "delay",
        f"""Vrun run 0 PULSE(0 12 1u 1n 1n 1 2)
R17 run dly {p.part("R17", "RUN", "DLY")}
C8 dly 0 {p.part("C8", "GND", "DLY")}""",
        {"mid_s": "WHEN v(dly)=6 RISE=1"},
        ".tran 10u .2",
    )
    a = b["motion"]
    for i, axis in enumerate("XY", 1):
        node = axis + "_REF"
        a.pin(f"U{i + 1}", 17, node)
        a.pin(f"U{i + 1}", 8, axis + "_REG")
        deck = f"""Vreg reg 0 PULSE(0 5 1u 1n 1n 10m 20m)
Eint bias 0 reg 0 .365
Rint bias ref 240k
Rtop reg ref {a.part(f"R{i}2", node, axis + "_REG")}
Rbot ref 0 {a.part(f"R{i}3", node, "GND")}
Cref ref 0 {a.part(f"C{i}7", node, "GND")}"""
        result = solve(
            "vref_" + axis,
            deck,
            {"vref": "FIND v(ref) AT=5m", "at_1ms": "FIND v(ref) AT=1m"},
            ".tran 1u 6m",
        )
        for j, phase in enumerate("AB"):
            shunt = axis + "_BR" + phase
            a.pin(f"U{i + 1}", (23, 27)[j], shunt)
            r = a.part(f"R{i}{j}", shunt, "GND")
            result[phase + "_rms"] = (
                result["vref"] / 2.5 * 0.325 / (r + 0.02) / math.sqrt(2)
            )
        results[axis] = result
    t = b["transport"]
    for i, name in enumerate(["PICK", "SEPARATE", "RELAY", "EXIT"]):
        t.pin(f"U{2 + i // 2}", (3, 6)[i % 2], name + "_S")
        r = t.part(f"R{32 + i}", name + "_S", "GND")
        results[name] = {
            "trip_min_a": 0.16 / (r * 1.01),
            "trip_max_a": 0.24 / (r * 0.99),
            "shunt_max_w": 0.24**2 / (r * 0.99),
        }
    lean = b["lean"]
    results["home"] = solve(
        "home",
        f"""Vcc rail 0 3.3
R1 rail home {lean.part("R1", "HOME", "V3V3")}
R2 home nc {lean.part("R2", "HOME", "SW_NC")}
C5 home 0 {lean.part("C5", "HOME", "GND")}
Vkey key 0 PULSE(3.3 0 1u 1n 1n 10m 20m)
Skey nc 0 key 0 contact
.model contact sw(ron=.1 roff=1e12 vt=1.65 vh=.1)""",
        {"closed_v": "FIND v(home) AT=.5u", "high_s": "WHEN v(home)=2.475 RISE=1"},
        ".tran 100n 2m",
    )
    panel = b["panel"]
    for i, line in enumerate(["LOAD_N", "PAUSE_N", "PEN_N"], 1):
        r = panel.part(f"R{i}", "3V3", line)
        if i == 2:
            r = 1 / (1 / r + 1 / a.part("R9", "V3V3", line))
        results[line] = {"closed_ma": 3300 / r}
    return results


def bus(b, solve):
    results = {}
    for i, (line, length) in enumerate(
        zip(["pickup", "separator", "transfer", "exit"], [0.45, 0.4, 0.25, 0.55])
    ):
        for pf in (50, 100):
            name = f"{line}_{pf}"
            deck = f"""Vcc rail 0 3.3
Rroot rail root {1.01 * b["transport"].part("R1", "SDA", "V3V3")}
Rleaf rail leaf {1.01 * b["mux"].part(f"R{2 * i + 1}", "+3V3", f"SD{i}")}
Croot root 0 {55 + 0.15 * pf}p
Cleaf leaf 0 {30 + length * pf}p
Rswitch root leaf 15
Vkey key 0 PULSE(3.3 0 200n .5n .5n 2u 4u)
Ssink leaf 0 key 0 contact
.model contact sw(ron=100 roff=1e12 vt=1.65 vh=.1)"""
            result = solve(
                name,
                deck,
                {
                    x: f"TRIG v({x}) VAL=.99 RISE=1 TARG v({x}) VAL=2.31 RISE=1"
                    for x in ["root", "leaf"]
                },
                ".tran .1n 1u",
            )
            results[name] = {k + "_ns": v * 1e9 for k, v in result.items()}
    return results


def shutdown(b, solve):
    """Isolated motor bus after disconnect. Four recirculating phase currents."""
    results = {}
    for name, refs, start in [
        ("lean", ("C1", "C2"), 24),
        ("motion", ("C16", "C26"), 12.6),
    ]:
        p = b[name]
        p.plug("D1", "VM VIN24" if name == "lean" else "VM GND")
        for chip in ["U2", "U3"]:
            for pin in [16] if name == "lean" else [22, 28]:
                p.pin(chip, pin, "VM")
        cap = 0.8 * sum(p.part(ref, "VM", "GND") for ref in refs)
        for rpm in (0, 300):
            energy = 5.4e-6 * (rpm * math.pi / 30) ** 2
            for loss in (False, True):
                # Nearly lossless limit for comparison against energy balance.
                winding = 2.3 if loss else 0.0001
                deck = f""".options method=gear reltol=1e-5 abstol=1e-9
Cbus bus 0 {cap} IC={start}
.model return_path d(is=1n n={1 if loss else 0.001} rs=.001 cjo=50p)
Vpower watts 0 PULSE(0 {energy / 0.001} 1u 1u 1u 999u 5m)
Brotor 0 bus I=v(watts)/max(1,v(bus))
"""
                for i in range(4):
                    deck += f"""L{i} 0 w{i} 5.28m IC=.63
R{i} w{i} d{i} {winding}
D{i} d{i} bus return_path
"""
                key = f"{name}_{rpm}_" + ("loss" if loss else "ideal")
                results[key] = solve(
                    key,
                    deck,
                    {"peak_v": "MAX v(bus)", "final_v": "FIND v(bus) AT=1.4m"},
                    ".tran 100n 1.5m uic",
                )
    return results


def simulate(folder, rules=False):
    b = read(folder, rules)
    interfaces(b)
    solve = Solver(folder)
    data = {f.__name__: f(b, solve) for f in [controls, bus, optics, shutdown]}
    data["rails"] = rails(b, solve, data["controls"]["pilot_B"]["high"])
    data.update(boards=sorted(b), experiments=solve.count)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="update tracked results")
    parser.add_argument(
        "--decks", type=Path, help="retain netlists and SPICE files in a new directory"
    )
    parser.add_argument(
        "--rules",
        action="store_true",
        help="also require KiCad ERC, DRC and schematic parity",
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        if args.decks:
            args.decks.mkdir()
        data = simulate(args.decks or Path(tmp), args.rules)
    report = json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"
    path = HERE / "results.json"
    if args.write:
        path.write_text(report)
    elif path.read_text() != report:
        raise SystemExit("Results changed. Inspect locally with --write and git diff.")
    print(len(data["boards"]), "projects,", data["experiments"], "ngspice decks")
