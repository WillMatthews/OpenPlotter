"""Check the pocket loom directly against the KiCad 9 pad nets. No network."""

import argparse
import csv
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
TYPES = {
    "A": "motion",
    "B": "transport",
    "C": "mux",
    "D": "panel",
    **{str(i): "angle" for i in range(1, 5)},
    **{i: "paper/paper-reflect" for i in ("6", "8", "9L", "9R", "10")},
    **{str(i) + "T": "paper/paper-tx" for i in (5, 7, 11)},
    "5R": "paper/paper-rx",
    "7R": "paper/paper-analog",
    "11R": "paper/paper-rx",
}
X2, X3, X4 = "XHP-2", "XHP-3", "XHP-4"
S4, S6 = "SHR-04V-S", "SHR-06V-S"
S3 = "M20-1060300"
MATES = {
    "C158012": X2,
    "C144394": X3,
    "C144395": X4,
    "C160404": S4,
    "C160405": S6,
    "C2894926": S3,
    "C474881": "clamp",
    "C2897383": "Pico WH",
    "pads": "solder",
}
ROWS = []


def cable(
    label,
    port,
    mate,
    nets,
    device,
    pins,
    wire,
    length="measure",
    destination="",
    dest_nets="",
    status="fit",
):
    """Pins always follow board pad order. Dash denotes an empty cavity."""
    nets = nets.split()
    pins = pins.split()
    if len(nets) != len(pins) or destination and len(nets) != len(dest_nets.split()):
        raise ValueError("column mismatch " + port)
    ROWS.append(
        (
            label,
            port,
            mate,
            nets,
            device,
            pins,
            wire,
            length,
            destination,
            dest_nets.split(),
            status,
        )
    )


def unused(port, mate, nets, device):
    cable(
        "OPEN-" + port,
        port,
        mate,
        nets,
        device,
        "- " * len(nets.split()),
        "none",
        "none",
        status="open",
    )


def states(prefix, sockets):
    for number, name, nets, ends in sockets:
        cable(
            name,
            f"{prefix}.{number}",
            X3,
            "GND " + nets,
            name.replace("-", " ").lower(),
            "common " + ends,
            "26-contact",
        )


cable("PWR-X", "A.1", "clamp", "RAW12 GND", "motor supply", "+12V return", "power")
cable(
    "PWR-A", "A.2", "clamp", "RAW5 GND", "motion logic and pen", "+5.1V return", "power"
)
for num, axis in [(3, "X"), (4, "Y")]:
    cable(
        "STEP-" + axis,
        "A." + str(num),
        X4,
        " ".join(axis + "_" + k for k in ("B2", "B1", "A1", "A2")),
        axis + " stepper",
        "B- B+ A+ A-",
        "24-winding",
        "1m supplied; measure",
    )
cable("HOME", "A.5", X2, "GND HOME_N", "X limit", "COM asserted", "26-contact")
unused("A.6", X3, "GND V3V3 PAPER_N", "optional independent centre detector")
cable(
    "PANEL",
    "A.7",
    S6,
    "GND V3V3 LOAD_N PAUSE_N PEN_N STATUS",
    "panel",
    "1 2 3 4 5 6",
    "28-SH",
    "600mm trial",
    "D.1",
    "GND 3V3 LOAD_N PAUSE_N PEN_N STATUS",
)
cable("PEN", "A.8", S3, "GND V5 SERVO_OUT", "pen servo", "GND +5.1V PWM", "servo")
cable(
    "UART",
    "A.9",
    X3,
    "GND TXD RXD",
    "3V3 USB UART",
    "GND RX TX",
    "26-data",
    status="service",
)
# Header position 1 at J2 corresponds to physical Pico pin 21.
for j, first, nets in [
    (
        1,
        1,
        "PICK NC GND SEPARATE NC RELAY NC GND EXIT NC LIFT_R LIFT_E GND WING_L WING_R GRIP ENABLE GND FLT_A FLT_B",
    ),
    (
        2,
        21,
        "EDGE_L EDGE_R GND EXIT_BEAM DROP SDA SCL GND INDEX NC THICK PAD GND AT_RELAY NC V3V3 NC GND VSYS NC",
    ),
]:
    cable(
        "PICO-" + str(j),
        "B." + str(j),
        "Pico WH",
        nets,
        "Pico WH",
        " ".join(str(i) for i in range(first, first + 20)),
        "direct",
        "socket",
        status="module",
    )
cable(
    "PWR-B",
    "B.3",
    "clamp",
    "RAW_5V1 GND",
    "transport actuators",
    "+5.1V return",
    "power",
)
unused("B.4", X2, "GND LOGIC_IN", "optional logic supply; baseline USB")
cable(
    "BUS",
    "B.5",
    S4,
    "GND V3V3 SDA SCL",
    "multiplexer",
    "1 2 3 4",
    "28-SH",
    "150mm trial",
    "C.1",
    "GND +3V3 SDA SCL",
)
cable(
    "SEAT",
    "B.7",
    X4,
    "GND V3V3 SEAT_DT SEAT_CLK",
    "seat pulse adapter",
    "GND 3V3 pulse-high -",
    "26-data",
    status="trial",
)
states(
    "B",
    [
        (8, "LIFT-R", "R_UP R_DOWN", "up down"),
        (9, "LIFT-E", "E_UP E_DOWN", "up down"),
        (10, "POCKET", "LEFT_OP LEFT_CL", "fitted stack-clear"),
        (11, "CAMS", "RIGHT_OP RIGHT_CL", "left-lock right-lock"),
        (12, "GRIT-L", "GL_UP GL_DOWN", "up down"),
        (13, "GRIT-R", "GR_UP GR_DOWN", "up down"),
    ],
)

cable(
    "STOP",
    "B.14",
    X2,
    "GND STOP_OK",
    "isolated stop status",
    "COM healthy",
    "26-contact",
)
cable("INDEX", "B.15", X2, "GND INDEX", "picker index", "COM home", "26-contact")
for j, board, label, signal in [
    (6, "7R", "DENSITY", "ADC_IN"),
    (16, "5R", "STOCK", "STOCK"),
    (17, "9L", "EDGE-L", "EDGE_L"),
    (18, "9R", "EDGE-R", "EDGE_R"),
    (19, "10", "EXIT", "EXIT_BEAM"),
    (20, "11R", "DROP", "DROP"),
    (21, "6", "PAD", "PAD"),
    (22, "8", "RELAY", "AT_RELAY"),
]:
    cable(
        label,
        "B." + str(j),
        X3,
        "GND V3V3 " + signal,
        "optical " + label,
        "1 2 3",
        "26-optics",
        "measure",
        board + ".1",
        "GND V3V3 " + ("LIGHT_N" if j == 6 else "PAPER_N"),
    )
for j, board, label in [
    (23, "5T", "TX-STOCK"),
    (24, "11T", "TX-DROP"),
    (25, "7T", "TX-DENSITY"),
]:
    cable(
        label,
        "B." + str(j),
        X2,
        "GND V3V3",
        label,
        "1 2",
        "26-optics",
        "measure",
        board + ".1",
        "GND V3V3",
    )
for n, name in enumerate(["PICK", "SEPARATE", "RELAY", "EXIT"]):
    cable(
        "DC-" + name,
        "B." + str(26 + n),
        X2,
        name + "_A " + name + "_B",
        name + " gearmotor",
        "OUT1 OUT2",
        "24-motor",
    )
    cable(
        "ENC-" + str(n),
        "C." + str(n + 2),
        S4,
        f"GND +3V3 SD{n} SC{n}",
        name + " encoder",
        "1 2 3 4",
        "28-SH",
        f"{(450, 400, 250, 550)[n]}mm trial per ../routes/",
        str(n + 1) + ".1",
        "GND +3V3 SDA SCL",
    )
for j, name in [
    (30, "LIFT_R"),
    (31, "LIFT_E"),
    (32, "WING_L"),
    (33, "WING_R"),
    (34, "GRIP"),
]:
    nets = "GND ACT_5V1 " + name + "_OUT"
    if j in (32, 33):
        unused("B." + str(j), S3, nets, "wing only")
    else:
        cable(
            "PWM-" + name,
            "B." + str(j),
            S3,
            nets,
            name + " servo",
            "GND - PWM" if j == 34 else "GND +5.1V PWM",
            "servo",
        )


def key(row):
    board, n = row[1].split(".")
    return board, int(n)


def native():
    import pcbnew

    result = {}
    for kind in sorted(set(TYPES.values())):
        root = HERE.parent / kind
        board = pcbnew.LoadBoard(str(root / (root.name + ".kicad_pcb")))
        with (root / "fab" / "bom.csv").open() as f:
            codes = {
                key.strip(): row["LCSC Part #"]
                for row in csv.DictReader(f)
                for key in row["Designator"].split(",")
            }
        for fp in board.GetFootprints():
            ref = fp.GetReference()
            if not ref.startswith("J"):
                continue
            pads = {}
            for p in fp.Pads():
                num = p.GetNumber()
                if num.isdigit():
                    net = p.GetNetname().removeprefix("/")
                    pads[int(num)] = "NC" if net.startswith("unconnected-") else net
            nets = [pads[i + 1] for i in range(len(pads))]
            mate = MATES[codes[ref]] if ref in codes else "solder"
            for k, t in TYPES.items():
                if t == kind:
                    result[k + "." + ref[1:]] = (mate, nets)
    return result


def verify():
    ports = native()
    count = len(ports)
    seen = set()
    for label, port, mate, nets, _, pins, _, _, dest, remote, _ in ROWS:
        if label in seen:
            raise ValueError(label)
        seen.add(label)
        for connector, plug, signals in [(port, mate, nets)] + (
            [(dest, "solder" if mate in (X2, X3) else mate, remote)] if dest else []
        ):
            expected = ports.pop(connector)
            if expected != (plug, signals):
                raise ValueError(f"{connector}: {expected} vs {(plug, signals)}")
        if dest and pins != [str(i + 1) for i in range(len(nets))]:
            raise ValueError("reversed lead " + label)
    if ports:
        raise ValueError(ports)
    print(f"Checked {count} connector positions on {len(TYPES)} installed boards")


def build():
    bundles = [
        [
            "label",
            "state",
            "board",
            "connector",
            "mate",
            "to",
            "remote board",
            "remote connector",
            "pin 1 onward",
            "wire class",
            "length",
        ]
    ]
    wires = [
        [
            "label",
            "wire",
            "source",
            "pad",
            "net",
            "destination",
            "end",
            "remote net",
            "wire class",
        ]
    ]
    extras = [["label", "source", "destination", "wire class", "length"]]
    tally = Counter()
    for (
        label,
        port,
        mate,
        nets,
        device,
        pins,
        wire,
        length,
        destination,
        remote,
        status,
    ) in sorted(ROWS, key=key):
        b, j = port.split(".")
        end, jend = destination.split(".") if destination else ("", "")
        bundles.append(
            [
                label,
                status,
                b,
                "J" + j,
                mate,
                device,
                end,
                "J" + jend if jend else "",
                " / ".join(nets),
                wire,
                length,
            ]
        )
        if status in ("open", "module"):
            continue
        if wire == "26-contact" and mate == X3:
            for index, contact in enumerate(pins[1:], 2):
                extras.append(
                    [
                        label + "-1." + str(index),
                        label + "-1 common splice",
                        label + " " + contact + " COM",
                        wire,
                        "measure",
                    ]
                )
        if mate in (X2, X3, X4, S3, S4, S6):
            tally[mate] += 2 if mate in (S4, S6) else 1
        for i, (net, pin) in enumerate(zip(nets, pins), 1):
            if pin == "-":
                continue
            wires.append(
                [
                    label,
                    label + "-" + str(i),
                    b + ".J" + j,
                    i,
                    net,
                    end + ".J" + jend if destination else device,
                    pin,
                    remote[i - 1] if remote else "",
                    wire,
                ]
            )
            if mate in (X2, X3, X4):
                tally["SXH-001T-P0.6"] += 1
            if mate in (S4, S6):
                tally["SSH-003T-P0.2-H"] += 2
            if mate == S3:
                tally["M20-1180042"] += 1
    print(
        len(bundles) - 1,
        "schedule rows,",
        len(wires) - 1,
        "board-side circuits",
        dict(tally),
    )
    extras += [
        ["GRIP-P", "switched grip supply +", "grip servo +", "power", "measure"],
        [
            "GRIP-N",
            "grip supply return",
            "grip servo GND star with PWM-GRIP-1",
            "power",
            "measure",
        ],
        ["USB-B", "host", "Pico WH Micro-B", "USB data + power", "measure"],
        ["USB-A", "host", "UART adapter", "USB service", "measure"],
    ]
    if (len(bundles), len(wires), len(extras)) != (48, 120, 17):
        raise ValueError("review schedule counts and update loom card")
    return {"schedule.csv": bundles, "wires.csv": wires, "breakouts.csv": extras}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    verify()
    for filename, rows in build().items():
        path = HERE / filename
        if args.write:
            with path.open("w", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows(rows)
        with path.open(newline="") as f:
            if list(csv.reader(f)) != [list(map(str, row)) for row in rows]:
                raise ValueError("stale file " + filename)
