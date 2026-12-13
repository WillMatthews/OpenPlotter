"""Route low-current signals around the completed power stage and keepouts."""

from pathlib import Path
from subprocess import run, PIPE
from tempfile import TemporaryDirectory
import pcbnew as pcb
from board import local, F, B

HERE = Path(__file__).parent
SIGNALS = {
    "RESET_N",
    "BOOT_N",
    "TXD",
    "RXD",
    "HOME_N",
    "PAPER_N",
    "LOAD_N",
    "PAUSE_N",
    "PEN_N",
    "STATUS",
    "X_STEP",
    "X_DIR",
    "Y_STEP",
    "Y_DIR",
    "ENN",
    "PEN_PWM",
    "SERVO_OUT",
}
DECOUPLE = {
    "C4",
    "C5",
    "R1",
    "R2",
    "R3",
    "R4",
    "R5",
    "R6",
    "R7",
    "R8",
    "R9",
    "J7",
    "SW1",
    "SW2",
}


def geometry(b):
    for ref, fp in sorted(b.items.items()):
        for pad in fp.Pads():
            num = pad.GetNumber() or "-"
            name = pad.GetNetname() or "-"
            bounds = pad.GetBoundingBox()
            box = bounds.GetSize()
            assert 0 < pcb.ToMM(box.x) < 10 and 0 < pcb.ToMM(box.y) < 10
            enabled = name in SIGNALS or (name in {"V3V3", "GND"} and ref in DECOUPLE)
            yield (
                "pad",
                name,
                num,
                *local(pad.GetPosition()),
                pcb.ToMM(box.x),
                pcb.ToMM(box.y),
                int(bool(pad.GetDrillSize().x)),
                int(enabled),
            )
    for tr in b.b.GetTracks():
        if isinstance(tr, pcb.PCB_VIA):
            yield "via", tr.GetNetname(), *local(tr.GetPosition())
        else:
            yield (
                "seg",
                tr.GetNetname(),
                *local(tr.GetStart()),
                *local(tr.GetEnd()),
                pcb.ToMM(tr.GetWidth()),
                int(tr.GetLayer() == B),
            )


def connect(b):
    data = "".join(" ".join(map(str, line)) + "\n" for line in geometry(b))
    with TemporaryDirectory() as folder:
        exe = Path(folder) / "route"
        run(["c++", "-std=c++17", "-O3", HERE / "route.cpp", "-o", exe], check=True)
        result = run([exe], input=data, stdout=PIPE, text=True)
    for line in result.stdout.splitlines():
        kind, name, *values = line.split()
        coord = list(map(float, values))
        if kind == "via":
            b.via(name, tuple(coord), 0.6, 0.3)
        elif kind == "seg":
            b.route(name, coord[:2], coord[2:4], layer=B if coord[4] else F, width=0.2)
        else:
            raise ValueError(line)
    return result.returncode
