"""Offline A4 batch rehearsal and manual sheet export. No transport, controller or hardware calls."""

import argparse
import json
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree.ElementTree import ParseError

from .job import Layer, prepare, preview, program


@dataclass(frozen=True)
class Job:
    svg: str
    layer: int
    copies: int
    drawing: Layer
    ink_mm: float
    seconds: float


@dataclass(frozen=True)
class Queue:
    jobs: tuple[Job, ...]
    color: str
    dry_seconds: float

    @property
    def size(self):
        return sum(job.copies for job in self.jobs)

    def page(self, number):
        for job in self.jobs:
            if 1 <= number <= job.copies:
                return job
            number -= job.copies
        raise IndexError("sheet outside queue")


def load(path: Path) -> Queue:
    """Resolve and validate every drawing before simulating the first pickup."""
    data = json.loads(path.read_text(encoding="utf8"))
    if not isinstance(data, dict) or set(data) != {"dry_seconds", "jobs"}:
        raise ValueError("expected dry_seconds and jobs")
    dry = data["dry_seconds"]
    if type(dry) not in (int, float) or not isfinite(dry) or dry < 0:
        raise ValueError("dry_seconds must be finite and non-negative")
    if not isinstance(data["jobs"], list) or not data["jobs"]:
        raise ValueError("expected a nonempty jobs list")
    jobs = []
    color = None
    for i, spec in enumerate(data["jobs"], 1):
        if not isinstance(spec, dict) or set(spec) - {
            "svg",
            "layer",
            "copies",
            "actual_size",
        }:
            raise ValueError(f"invalid keys for job {i}")
        svg = spec.get("svg")
        layer = spec.get("layer", "all")
        copies = spec.get("copies", 1)
        actual_size = spec.get("actual_size", False)
        if not isinstance(svg, str) or not svg.lower().endswith(".svg"):
            raise ValueError(f"expected an SVG filename for job {i}")
        if "layer" in spec and (type(layer) is not int or layer < 1):
            raise ValueError(f"expected positive layer number for job {i}")
        if type(copies) is not int or copies < 1 or type(actual_size) is not bool:
            raise ValueError(f"invalid copies or actual_size for job {i}")
        layers = prepare(path.parent / svg, layer=layer, fit=not actual_size)
        if len(layers) != 1 or color not in (None, layers[0].color):
            raise ValueError(
                f"job {i} requires a pen change, select one matching stroke colour"
            )
        drawing = layers[0]
        color = drawing.color
        _, ink, seconds = program(drawing)
        jobs.append(Job(svg, drawing.number, copies, drawing, ink, seconds))
    return Queue(tuple(jobs), color, dry)


# Ordered phase -> required confirmation. The next phase cannot begin earlier.
SEQUENCE = {
    "inspect": "input_ready_path_clear_tray_free",
    "support": "supports_closed",
    "pickup": "single_sheet",
    "register": "registered",
    "plot": "idle_pen_up_parked",
    "dry": "dwell_elapsed",
    "eject": "exit_occupied",
    "clear": "exit_clear",
    "drop": "supports_open",
    "settle": "stack_settled",
    "close": "supports_closed",
}
POCKET_SEQUENCE = {
    **SEQUENCE,
    "support": "pocket_fitted_stack_clear",
    "drop": "drop_seen_clear",
    "settle": "sheet_seated",
    "close": "pocket_ready",
}
RECEIVERS = {"wings": SEQUENCE, "pocket": POCKET_SEQUENCE}
PHASES = tuple(SEQUENCE)


class Coordinator:
    """Process one confirmation at a time, with elapsed time in virtual seconds."""

    def __init__(self, queue: Queue, *, receiver="wings"):
        if receiver not in RECEIVERS:
            raise ValueError("unknown receiver")
        self.receiver = receiver
        self.sequence = RECEIVERS[receiver]
        self.queue = queue
        self.completed = 0
        self.phase = "inspect"
        self.elapsed = 0.0
        self.fault = None

    @property
    def job(self):
        return self.queue.page(self.completed + 1)

    @property
    def duration(self):
        if self.phase == "plot":
            return self.job.seconds
        if self.phase == "dry":
            return self.queue.dry_seconds
        return 1.0

    def confirm(self, event: str, seconds: float):
        if self.phase in ("held", "done"):
            raise RuntimeError(f"queue is {self.phase}")
        if not isfinite(seconds) or seconds < 0:
            raise ValueError("invalid elapsed time")
        self.elapsed += seconds
        fault = None
        if seconds > 2 * self.duration + 10:
            fault = "timeout"
        elif event != self.sequence[self.phase]:
            fault = event or "missing confirmation"
        elif self.phase == "dry" and seconds < self.queue.dry_seconds:
            fault = "ink still drying"
        if fault is not None:
            self.fault = f"{self.phase}: {fault}"
            self.phase = "held"
        elif self.phase == "close":
            self.completed += 1
            self.phase = "done" if self.completed == self.queue.size else "inspect"
        else:
            self.phase = PHASES[PHASES.index(self.phase) + 1]

    def retry(self, *, path_clear, pen_up, homed, suspect_sheet_removed):
        """Restart only the unconfirmed sheet, never midway through a page."""
        if self.phase != "held":
            raise RuntimeError("no held sheet")
        if not all(
            v is True for v in (path_clear, pen_up, homed, suspect_sheet_removed)
        ):
            raise RuntimeError(
                "clear path, remove suspect sheet, raise pen and re-home first"
            )
        self.fault = None
        self.phase = "inspect"


FAULTS = {
    "failed-pickup": "pickup",
    "double-feed": "pickup",
    "skew": "register",
    "jam": "eject",
    "timeout": "clear",
    "stuck-support": "close",
}


def simulate(
    queue, *, stock=10, space=10, fault=None, sheet=1, trace=print, receiver="wings"
):
    if stock < 0 or space < 0 or not 1 <= sheet <= queue.size:
        raise ValueError("check remaining stock, free tray places and fault sheet")
    faults = FAULTS
    if receiver == "pocket":
        faults = {
            **FAULTS,
            "missing-pocket": "support",
            "no-drop": "drop",
            "no-seat": "settle",
            "hung-page": "close",
        }
        del faults["stuck-support"]
    if fault is not None and fault not in faults:
        raise ValueError("unknown simulated fault")
    run = Coordinator(queue, receiver=receiver)
    while run.phase not in ("done", "held"):
        number = run.completed + 1
        phase, delay, event = run.phase, run.duration, run.sequence[run.phase]
        if phase == "inspect":
            if stock == 0:
                event = "empty hopper"
            elif space == 0:
                event = "full tray"
        if number == sheet and phase == faults.get(fault):
            if fault == "timeout":
                delay = 30
            else:
                event = fault
        if phase == "pickup" and event == "single_sheet":
            stock -= 1
        if phase == "settle" and event == run.sequence[phase]:
            space -= 1
        name = run.job.svg
        run.confirm(event, delay)
        result = run.fault or f"{phase}: {event}"
        trace(f"{run.elapsed:8.1f}s  {number}/{queue.size}  {name}  {result}")
    return run


def export(queue: Queue, directory: Path):
    """Keep all pages on one physical pen, with one independent file per sheet."""
    if queue.size > 10:
        raise ValueError("split manual packs into at most ten sheets")
    if directory.exists():
        raise ValueError("choose a new folder to preserve the previous run")
    directory.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=directory.parent) as scratch:
        pack = Path(scratch) / "sheets"
        pack.mkdir()
        guide = [
            "OpenPlotter  /  manual batch",
            f"{queue.size} landscape A4 sheets    pen {queue.color}",
            "",
            "Inspect every PNG before running the matching NC file.",
            "Register each fresh sheet and home. Confirm Idle with MPos 2,0,4.",
            "Run one file at a time. Wait for the raised pen to park.",
            f"Allow at least {queue.dry_seconds:g} s and verify the ink is dry.",
            "Release the rollers, remove the paper and tick off the sheet.",
            "After any interruption, check the last good sheet before restarting.",
            "",
        ]
        for i in range(1, queue.size + 1):
            job = queue.page(i)
            name = f"page{i:02d}"
            commands, _, _ = program(job.drawing)
            (pack / f"{name}.nc").write_text(
                "\n".join([*commands, "M2", ""]), encoding="ascii"
            )
            preview([job.drawing], pack / f"{name}.png")
            guide.append(
                f"[ ] {name}.nc   {Path(job.svg).name!r}   layer {job.layer}   ~{job.seconds:.0f} s"
            )
        (pack / "run.txt").write_text("\n".join(guide) + "\n", encoding="utf8")
        pack.rename(directory)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--stock", type=int, default=10, help="sheets available")
    parser.add_argument(
        "--space", type=int, default=10, help="free places in the output tray"
    )
    mode = parser.add_mutually_exclusive_group()
    parser.add_argument("--receiver", choices=RECEIVERS, default="wings")
    mode.add_argument(
        "--fault",
        choices=[*FAULTS, "missing-pocket", "no-drop", "no-seat", "hung-page"],
    )
    mode.add_argument(
        "--export",
        type=Path,
        metavar="NEW_FOLDER",
        help="write a manual feed pack instead of simulating",
    )
    parser.add_argument("--sheet", type=int, default=1, help="sheet for injected fault")
    args = parser.parse_args()
    try:
        queue = load(args.manifest)
        if args.export:
            export(queue, args.export)
            print(f"Wrote {queue.size} manual sheets to {args.export}")
            return
        print(
            f"SIMULATION   {queue.size} sheets   {queue.color}   dry delay {queue.dry_seconds:g} s"
        )
        run = simulate(
            queue,
            stock=args.stock,
            receiver=args.receiver,
            space=args.space,
            fault=args.fault,
            sheet=args.sheet,
        )
    except (ValueError, OSError, ParseError, OverflowError) as exc:
        parser.error(str(exc))
    print(f"{run.completed}/{queue.size} sheets confirmed in simulation")
    if run.fault:
        parser.exit(1, f"Held on sheet {run.completed + 1} ({run.fault})\n")


if __name__ == "__main__":
    main()
