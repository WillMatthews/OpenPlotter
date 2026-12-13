"""Check Lean A1 board, kit and configuration. --export also produces fabrication and print files."""

import sys
from csv import DictReader
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import pcbnew as pcb
import yaml

from pins import HERE, ROOT, profile

sys.path.insert(0, str(ROOT / "electronics/tools"))
from check_fab import readback
from publish import Design, cli

OUT = HERE / "manufacturing"
LAYERS = "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def pinmap(d, ref):
    pads = sorted(d.footprints[ref].Pads(), key=lambda pad: int(pad.GetNumber()))
    return [
        "-" if p.GetNetname().startswith("unconnected-") else p.GetNetname()
        for p in pads
    ]


def inspect(d):
    check((d.width, d.height, d.layers, d.thickness) == (90, 70, 2, 1.6), "outline")
    check(
        sorted(t[1:] for t in d.holes)
        == [(x, y, 3.2) for x in (4, 86) for y in (4, 66)],
        "holes",
    )
    items = {}
    with (HERE / "parts/bom.csv").open() as file:
        for row in DictReader(file):
            refs = row["refs"].split()
            if refs == ["-"]:
                continue
            check(len(refs) == int(row["qty"]), row["refs"])
            for ref in refs:
                check(ref not in items, ref)
                items[ref] = row["pcb_value"]
    check(
        items == {r: f.GetValue() for r, f in d.footprints.items()},
        "assembly BOM differs",
    )
    check(
        (items["R1"], items["R2"], items["C5"]) == ("4k7", "330R", "100n"),
        "repeat switch.py for revised NC filter",
    )
    nets = {
        "U1": "- - - HOME PAPER PEN_PWM - - - - - - - GND - V3V3 GND - - - - - - Y_DIR Y_STEP DISABLE - - X_DIR X_STEP",
        "U4": "GND PWM_IN PWM_OUT SERVO_5V GND - GND - GND SERVO_5V - GND SERVO_5V SERVO_5V",
        "J1": "VIN24 GND",
        "D1": "VM VIN24",
        "J2": "VM GND GND SERVO_5V",
        "J5": "GND SW_NC",
        "J6": "LED_A GND GND SENSE",
        "J7": "SERVO SERVO_5V GND",
        "J8": "V3V3 AWAKE",
        "C1": "VM GND",
        "C2": "VM GND",
        "C3": "SERVO_5V GND",
        "C4": "SERVO_5V GND",
        "C5": "HOME GND",
        "C6": "PAPER GND",
        "R1": "V3V3 HOME",
        "R2": "SW_NC HOME",
        "R3": "V3V3 LED_A",
        "R4": "V3V3 SENSE",
        "R5": "SENSE PAPER",
        "R6": "V3V3 DISABLE",
        "R7": "AWAKE GND",
        "R8": "PEN_PWM PWM_IN",
        "R9": "PWM_IN GND",
        "R10": "PWM_OUT SERVO",
    }
    for i, a in enumerate("XY"):
        nets[f"U{i + 2}"] = (
            f"DISABLE GND GND V3V3 AWAKE AWAKE {a}_STEP {a}_DIR GND - {a}A2 {a}A1 {a}B1 {a}B2 GND VM"
        )
        nets[f"J{i + 3}"] = f"{a}B2 {a}B1 {a}A1 {a}A2"
    check(items.keys() == nets.keys(), "untested components")
    for r, n in nets.items():
        check(pinmap(d, r) == n.split(), f"{r} {pinmap(d, r)}")
    for r, pitch, count in [("U1", 25.4, 15), ("U2", 12.7, 8), ("U3", 12.7, 8)]:
        pads = sorted(d.footprints[r].Pads(), key=lambda p: int(p.GetNumber()))
        x, y = d.coords(pads[0].GetPosition())
        for i, p in enumerate(pads):
            u, v = d.coords(p.GetPosition())
            check(
                abs(x + pitch * (i >= count) - u) < 0.001
                and abs(y - 2.54 * min(i, count * 2 - i - 1) - v) < 0.001,
                r + " row pitch",
            )
    for t in d.board.GetTracks():
        n = t.GetNetname()
        if n in ["VM", "VIN24", "XA1", "XA2", "XB1", "XB2", "YA1", "YA2", "YB1", "YB2"]:
            check(
                not isinstance(t, pcb.PCB_VIA)
                and pcb.ToMM(t.GetWidth()) >= {"VM": 1.35, "VIN24": 1.6}.get(n, 0.9),
                n + " power width",
            )
    config = (HERE / "config.yaml").read_text()
    check(config == profile(), "run pins.py")
    c = yaml.safe_load(config)
    check(
        c["stepping"]["engine"] == "RMT" and "spi" not in c and "i2so" not in c,
        "wrong controller",
    )
    a = c["axes"]
    check(
        a["shared_stepper_disable_pin"] == "gpio.21"
        and a["x"]["motor0"]["limit_neg_pin"] == "gpio.34",
        "NC / enable",
    )
    for axis, step, direction in [("x", "23", "22"), ("y", "19", "18:low")]:
        drive = a[axis]["motor0"]["stepstick"]
        check(
            (drive["step_pin"], drive["direction_pin"])
            == ("gpio." + step, "gpio." + direction),
            axis,
        )
    check(a["z"]["motor0"]["rc_servo"]["output_pin"] == "gpio.32", "servo")


def manufacture(d, tmp):
    OUT.mkdir(exist_ok=True)
    cli(
        "pcb",
        "export",
        "gerbers",
        "--use-drill-file-origin",
        "--no-protel-ext",
        "--layers",
        LAYERS,
        "-o",
        tmp,
        d.path,
    )
    cli(
        "pcb",
        "export",
        "drill",
        "--drill-origin",
        "plot",
        "--excellon-separate-th",
        "-o",
        tmp,
        d.path,
    )
    with ZipFile(tmp / "gerbers.zip", "w", compression=ZIP_DEFLATED) as archive:
        for ext in ("gbr", "drl"):
            for p in sorted(tmp.glob("*." + ext)):
                archive.write(p, p.name)
    readback(d, tmp)
    (OUT / "gerbers.zip").write_bytes((tmp / "gerbers.zip").read_bytes())
    cli("sch", "export", "pdf", "-o", HERE / "schematic.pdf", d.sch)
    from gauge import draw

    draw(d)
    run(
        [
            "inkscape",
            HERE / "gauge.svg",
            "--export-filename=" + str(HERE / "gauge.pdf"),
        ],
        check=True,
    )


def main():
    d = Design(HERE / "lean.kicad_pcb")
    with TemporaryDirectory() as name:
        tmp = Path(name)
        for mode, target, flags in [
            ("sch", d.sch, ["erc"]),
            ("pcb", d.path, ["drc", "--schematic-parity"]),
        ]:
            cli(
                mode,
                *flags,
                "--severity-all",
                "--exit-code-violations",
                "-o",
                tmp / "report",
                target,
            )
        inspect(d)
        if sys.argv[1:] == ["--export"]:
            manufacture(d, tmp)
    with ZipFile(OUT / "gerbers.zip") as z:
        check(len(z.namelist()) == 9 and not z.testzip(), "incomplete plots")
    print(
        "ERC, DRC, parity, all 29 parts, pinout, socket spacing and configuration pass"
    )
    print("Gerber pad flashes, plated drills, mechanical holes", readback(d, OUT))


if __name__ == "__main__":
    main()
