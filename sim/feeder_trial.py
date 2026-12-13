"""Synthetic sensor bench for the optional gripper-cam controller. Offline only."""

from math import ceil, pi

from firmware.transport_control import COUNTERS, MOTORS, Transport

# Trial waits are simulated plant responses, independent of controller deadlines.
RESPONSES = {
    "prepare": (3500, "idle_centred_pen_up"),
    "datum": (16500, "registered_pen_up"),
    "plot": (None, "idle_pen_up_parked"),
    "eject": (6000, "idle_centred_pen_up_y195"),
    "repark": (5300, "idle_pen_up_parked"),
}


def rest(receiver="wings"):
    unit = Transport(receiver=receiver)
    values = {key: key in unit.high for key in unit.switches}
    values.update({key: 0 for key in COUNTERS})
    values.update(stock=True, thickness=0)
    return values


class Bench:
    """Move an imaginary sheet and supply fresh switch, encoder and host data."""

    def __init__(self, counts_per_rev=256, *, receiver="wings", edge_bounds=None):
        self.unit = Transport(
            counts_per_rev, receiver=receiver, edge_bounds=edge_bounds
        )
        self.counts_per_rev = counts_per_rev
        self.frame = rest(receiver)
        self.now = 0
        self.motor_time = dict.fromkeys(MOTORS, 0)
        self.actuators = {}
        self.transitions = []
        for t in range(0, 10, 2):
            self.now = t
            self.unit.tick(t, self.frame, 0)

    def start(self, dry_ms=50, plot_ms=200):
        self.plot_ms = plot_ms
        self.pick = None
        self.unit.start(
            self.now, path_clear=True, tray_free=True, dry_ms=dry_ms, plot_ms=plot_ms
        )
        self.transitions.append((self.now, self.unit.state))

    def advance(self):
        self.now += 2
        unit = self.unit
        if not unit.active:
            return None
        s = unit.state
        age = self.now - unit.since
        f = self.frame
        outputs = unit.intents()
        for drive in outputs.get("forward", ()):
            self.motor_time[drive] += 2
            diameter = 16 if drive == "exit" else 20
            f[drive + "_count"] = int(
                self.motor_time[drive]
                * 20
                * self.counts_per_rev
                / (1000 * pi * diameter)
            )
        for name in ("relay", "exit", "grit", "wings"):
            if name not in outputs:
                continue
            target = outputs[name]
            if self.actuators.get(name, (None,))[0] != target:
                self.actuators[name] = (target, self.now)
            travel = {"wings": 400, "relay": 500, "exit": 600, "grit": 1000}
            if self.now - self.actuators[name][1] >= travel[name]:
                stems = {
                    "grit": ("grit_left", "grit_right"),
                    "wings": ("left", "right"),
                }.get(name, (name,))
                for stem in stems:
                    if name == "grit" and unit.pocket:
                        f["cam_" + stem.removeprefix("grit_") + "_locked"] = (
                            target == "up"
                        )
                    for end in (
                        ("open", "closed") if name == "wings" else ("up", "down")
                    ):
                        f[stem + "_" + end] = end == target

        if s == "unindex" and self.pick is None:
            self.pick = unit.since
        if self.pick is not None:
            t = self.now - self.pick
            f["index"] = not 100 <= t < 3142
            f["pad"] = 1224 <= t < 11724
            f["thickness"] = int(t >= 5635)
            f["at_relay"] = t >= 7935
            f["edge_left"] = t >= 14685
            f["edge_right"] = t >= 14689
        if s == "plot":
            # Exit beam can be crossed during drawing. It must re-arm at park.
            f["exit_beam"] = self.plot_ms // 4 < age < self.plot_ms // 2
        if s == "eject":
            self.pick = None
            f["exit_beam"] = age >= 1300
            if age >= 4900:
                f.update(thickness=0, at_relay=False, edge_left=False, edge_right=False)
        if s == "outfeed" and age >= 2900:
            f["exit_beam"] = False
        if unit.pocket:
            # Independent synthetic contacts. The drop can complete before the
            # exit reaches the upper switch. Do not derive seat from drop.
            if s == "raise_exit":
                if age >= 24:
                    f["exit_down"] = False
                f["drop"] = 120 <= age < 220
                f["seat"] = 246 <= age < 270
        else:
            if s == "fall" and age >= 120:
                f["drop"] = True
            if s == "land" and age >= 60:
                f["drop"] = False
        if unit.request:
            ticket, request = unit.request
            wait, response = RESPONSES[request]
            if age >= (wait if wait is not None else self.plot_ms):
                return ticket, response
        return None

    def scan(self, inject=None):
        before = self.unit.state
        reply = self.advance()
        beat = self.now // 100
        if inject:
            beat, reply = inject(self, beat, reply)
        self.unit.tick(self.now, self.frame, beat, reply)
        if before != self.unit.state:
            self.transitions.append((self.now, self.unit.state))
        return self.unit.confirmation

    def until(self, target):
        while self.unit.active and self.unit.state != target:
            self.scan()
        if self.unit.state != target:
            raise RuntimeError(
                f"expected {target}, got {self.unit.state} {self.unit.fault}"
            )


FAULTS = {
    "double-feed": ("single", {"thickness": 2}),
    "skew": ("register", {"edge_right": False}),
    "grip": ("load_grip", {"grit_right_down": False}),
    "heartbeat": ("plot", {}),
    "jam": ("outfeed", {"exit_beam": True}),
    "stuck-wing": ("open", {"right_open": False}),
    "no-drop": ("fall", {"drop": False}),
}


POCKET_FAULTS = {name: item for name, item in FAULTS.items() if name != "stuck-wing"}
POCKET_FAULTS.update(
    {
        "missing-pocket": ("support", {"pocket_fitted": False}),
        "hung-page": ("repark", {"stack_clear": False}),
        "early-drop": ("runout", {"drop": True}),
        "no-drop": ("raise_exit", {"drop": False, "seat": False}),
        "stuck-drop": ("raise_exit", {"seat": False}),
        "no-seat": ("raise_exit", {"seat": False}),
        "stuck-seat": ("raise_exit", {}),
        "early-seat": ("raise_exit", {"seat": True}),
        "second-drop": ("settle", {"drop": True}),
    }
)


def rehearse(queue, *, trace=print, fault=None, sheet=1, receiver="wings"):
    from openplotter.batch import Coordinator
    from openplotter.job import program
    from openplotter.virtual import run

    class WithDatum(Coordinator):
        @property
        def duration(self):
            # The X homing trip from centre exceeds the generic 12 s timeout.
            return 25.0 if self.phase == "register" else super().duration

    faults = POCKET_FAULTS if receiver == "pocket" else FAULTS
    if not 1 <= sheet <= queue.size <= 10 or fault is not None and fault not in faults:
        raise ValueError("expected one to ten sheets and a valid trial fault")

    def inject(rig, beat, reply):
        state, overrides = faults[fault]
        if rig.unit.state == state:
            rig.frame.update(overrides)
            if fault == "stuck-drop" and rig.now - rig.unit.since >= 120:
                rig.frame["drop"] = True
            if fault == "stuck-seat" and rig.now - rig.unit.since >= 246:
                rig.frame["seat"] = True
            if fault == "heartbeat":
                return rig.unit.beat, None
        return beat, reply

    sim = Bench(receiver=receiver)
    host = WithDatum(queue, receiver=receiver)
    for page in range(1, queue.size + 1):
        seconds = run(program(host.job.drawing)[0]).seconds
        since = sim.now
        sim.start(ceil(1000 * queue.dry_seconds), ceil(1000 * seconds))
        while sim.unit.active:
            confirmation = sim.scan(inject if fault and sheet == page else None)
            if sim.unit.fault:
                reason = sim.unit.fault.removeprefix(host.phase + ": ")
                host.confirm(reason, (sim.now - since) / 1000)
                return host
            if confirmation:
                host.confirm(confirmation, (sim.now - since) / 1000)
                since = sim.now
                trace(f"{host.elapsed:8.3f}s  {page}/{queue.size}  {confirmation}")
                if host.fault:
                    sim.unit.stop(host.fault)
                    return host
        if sim.unit.fault or host.completed != page:
            raise RuntimeError(sim.unit.fault or "host count mismatch")
    return host


def main():
    import argparse
    from pathlib import Path

    from openplotter.batch import load

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--receiver", choices=("wings", "pocket"), default="wings")
    parser.add_argument("--fault", choices=sorted(set(FAULTS) | set(POCKET_FAULTS)))
    parser.add_argument("--sheet", type=int, default=1)
    args = parser.parse_args()
    try:
        host = rehearse(
            load(args.manifest),
            fault=args.fault,
            sheet=args.sheet,
            receiver=args.receiver,
        )
    except (OSError, RuntimeError, ValueError) as exc:
        parser.error(str(exc))
    if host.fault:
        noun = "sheet" if host.completed == 1 else "sheets"
        parser.exit(1, f"Held after {host.completed} {noun} ({host.fault})\n")
    print(f"Completed {host.completed} sheets in simulation")


if __name__ == "__main__":
    main()
