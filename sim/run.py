"""Offline simulation runner for a real OpenPlotter queue. Requires CAD and host."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

import basket
import feed_physics
import numpy as np
import transport
from openplotter.batch import load
from openplotter.job import program
from openplotter.replay import replay
from openplotter.virtual import FAULTS, run

from sim import mechanics, sag, structure, thermal
from sim.sheet_fit.model import DEFAULT_LOAD, Load
from sim.sheet_fit.model import inspect as inspect_sheet


def rates(job):
    """Per-axis moving fractions from the planner. TX remains estimated."""
    on = [sum(m.seconds for m in job.moves if m.start[i] != m.end[i]) for i in range(3)]
    return thermal.Duty(
        *(min(1.0, s / job.seconds) for s in on), tx=thermal.DUTIES["draw"].tx
    )


def schedule(queue):
    """Turn completed coordinator transitions into thermal loading intervals."""
    previous = 0.0
    for event in queue.timeline:
        phase = event["phase"]
        dt = event["t_s"] - previous
        previous = event["t_s"]
        if dt < 0:
            raise ValueError("timeline went backwards")
        if dt < 1e-5:
            continue
        if phase == "plot":
            mode = f"sheet-{event['sheet']}"
        elif phase == "dry":
            mode = "dry"
        elif phase in ("inspect", "support", "pickup", "register"):
            mode = "feed"
        else:
            mode = "eject"
        yield mode, dt


def fault_trials(queue, tape):
    n = min(2, queue.size)
    rows = []
    receiver = tape["inputs"]["receiver"]
    for domain, names in [
        ("paper", transport.faults(receiver)),
        ("stream", tuple(FAULTS)),
    ]:
        for name in names:
            if domain == "paper":
                bad = transport.simulate(
                    sheets=queue.size,
                    dry_s=queue.dry_seconds,
                    fault=name,
                    fault_sheet=n,
                    receiver=receiver,
                    ring_picker=receiver == "pocket",
                )
                controller = replay(queue, bad)
            else:
                controller = replay(
                    queue, tape, stream_fault=name, fault_sheet=n, fault_at=1
                )
            if (
                controller.phase != "held"
                or controller.completed != n - 1
                or not controller.fault
            ):
                raise RuntimeError(f"{name}: interlock did not hold on sheet {n}")
            rows.append(
                {
                    "domain": domain,
                    "fault": name,
                    "confirmed": controller.completed,
                    "trigger": n,
                    "reason": controller.fault,
                    "at_s": controller.elapsed,
                    "phase": controller.timeline[-1]["phase"],
                }
            )
    return rows


def animation(samples, result):
    tx, ty, skew, _, z, down = result
    time, x, y, command, *_, draw, idx = samples
    # Preserve every junction and transition. Thin straight segments only.
    keep = (np.diff(idx, append=-999) != 0) | (np.diff(down, prepend=False) != 0)
    keep[::5] = True
    keep[0] = keep[-1] = True
    return (
        np.column_stack((time, x, y, command, tx, ty, z, skew, draw, down))[keep]
        .round(5)
        .tolist()
    )


def simulate(
    path,
    case="trial",
    ambient=23.0,
    current=0.65,
    dt=0.01,
    receiver="wings",
    *,
    sheet_load=DEFAULT_LOAD,
):
    queue = load(path)
    tape = transport.simulate(
        sheets=queue.size,
        dry_s=queue.dry_seconds,
        receiver=receiver,
        ring_picker=receiver == "pocket",
    )
    state = replay(queue, tape)
    if state.phase != "done" or state.completed != queue.size:
        raise ValueError(state.fault)
    duties = dict(thermal.DUTIES)
    rig = mechanics.CASES[case]
    jobs = []
    refs = []
    traces = []
    page = 0
    for j, job in enumerate(queue.jobs):
        commands, ink, _ = program(job.drawing)
        plan = run(commands)
        motion = mechanics.sample(plan.moves, dt)
        metrics, positions = mechanics.trace(motion, rig)
        duty = rates(plan)
        jobs.append(
            {
                "name": Path(job.svg).name,
                "layer": job.layer,
                "copies": job.copies,
                "ink_mm": ink,
                "blocks": len(plan.moves),
                "motion": metrics,
                "sheet_fit": inspect_sheet(motion, rig, positions[-1], sheet_load),
                "duty": asdict(duty),
            }
        )
        traces.append(animation(motion, positions))
        for _ in range(job.copies):
            page += 1
            duties[f"sheet-{page}"] = duty
            refs.append(j)
    load_schedule = list(schedule(state))
    temperatures, history = thermal.run_case(
        thermal.Inputs(current_a=current, ambient_c=ambient),
        load_schedule,
        dt_s=1,
        sample_s=2,
        duties=duties,
    )
    if abs(temperatures["duration_s"] - state.elapsed) > 0.001:
        raise ValueError("thermal clock mismatch")
    faults = fault_trials(queue, tape)
    return {
        "case": case,
        "receiver": receiver,
        "ambient_c": ambient,
        "current_a": current,
        "rig": asdict(rig),
        "sheet_load": asdict(sheet_load),
        "pages": refs,
        "jobs": jobs,
        "dry_s": queue.dry_seconds,
        "seconds": state.elapsed,
        "completed": state.completed,
        "events": state.timeline,
        "failures": faults,
        "thermal": temperatures,
        "transport": tape["geometry"],
        "tracking": mechanics.shuttles(rig),
    }, {
        "traces": traces,
        "heat": [
            [
                s["time_s"],
                *[
                    s["temperatures_c"][k]
                    for k in ("x_mount", "y_mount", "x_driver", "y_driver", "upper_air")
                ],
            ]
            for s in history
        ],
    }


def write_dashboard(path, report, series):
    template = Path(__file__).with_name("viewer.html").read_text()
    payload = json.dumps(
        dict(report, **series), separators=(",", ":"), allow_nan=False
    ).replace("<", r"\u003c")
    if template.count("/*DATA*/") != 1:
        raise ValueError("invalid dashboard")
    path.write_text(template.replace("/*DATA*/", payload))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("queue", nargs="?", type=Path, default=Path("examples/batch.json"))
    p.add_argument("--receiver", choices=("wings", "pocket"), default="wings")
    p.add_argument("--out", type=Path, default=Path("plots/simulation"))
    p.add_argument("--ambient", type=float, default=23.0)
    p.add_argument("--current", type=float, default=0.65)
    p.add_argument("--case", choices=mechanics.CASES, default="trial")
    p.add_argument(
        "--full",
        action="store_true",
        help="include bending, tray, basket, benchmark and thermal sweeps",
    )
    fit = p.add_argument_group("Sheet coverage during plotting only, in mm")
    for name, default in asdict(DEFAULT_LOAD).items():
        fit.add_argument(
            "--sheet-" + name.replace("_", "-"),
            type=float,
            default=default,
            help=f"{name} (default {default})",
        )
    args = p.parse_args()
    try:
        load_case = Load(
            **{k: getattr(args, "sheet_" + k) for k in asdict(DEFAULT_LOAD)}
        )
    except ValueError as exc:
        p.error(str(exc))
    report, series = simulate(
        args.queue,
        args.case,
        args.ambient,
        args.current,
        receiver=args.receiver,
        sheet_load=load_case,
    )
    args.out.mkdir(parents=True, exist_ok=True)
    write_dashboard(args.out / "replay.html", report, series)
    if args.full:
        report["analysis"] = {
            "sag": sag.study(),
            "shaft": structure.study(),
            "feed": feed_physics.simulate(),
            "basket": basket.simulate(),
            "thermal": thermal.simulate(),
            "calibration": mechanics.study(),
        }
    (args.out / "results.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )
    print(
        f"{report['completed']} simulated sheets in {report['seconds']:.2f} s. {len(report['failures'])} injected faults held. See {args.out}."
    )
    for i, job in enumerate(report["jobs"], 1):
        m = job["motion"]
        if not job["sheet_fit"]["clear"]:
            print(
                f"Review job {i} for paper edge contact: {job['sheet_fit']['first_touch']}"
            )
        if not m["valid_grip"] or m["missed_mm"] or m["tail_mm"]:
            print(f"Review job {i} for grip or lift faults.")
    if not report["tracking"]["tracking_ok"]:
        print("The model exceeds the 200-cycle return limit.")
    if report["thermal"]["review_crossings_s"]:
        print("One or more thermal review levels crossed.")


if __name__ == "__main__":
    main()
