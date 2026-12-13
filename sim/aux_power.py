"""Offline current, voltage and heat screening on the auxiliary converter."""

import argparse
import json
from dataclasses import asdict, dataclass, replace
from math import ceil, exp, isfinite, sqrt
from pathlib import Path

from openplotter.batch import load
from openplotter.job import program
from openplotter.virtual import run

from firmware.transport_control import MOTORS
from sim.feeder_trial import Bench
from sim.thermal import CAPACITIES, REVIEW

SERVOS = ("relay_lift", "exit_lift", "left_wing", "right_wing", "pen")
CAM = "grip_cam"
MOVING = {
    "load_release": (CAM,),
    "load_grip": (CAM,),
    "release": (CAM,),
    "grip": (CAM,),
    "lower_relay": ("relay_lift",),
    "raise_relay": ("relay_lift",),
    "lower_exit": ("exit_lift",),
    "raise_exit": ("exit_lift",),
    "open": ("left_wing", "right_wing"),
    "close": ("left_wing", "right_wing"),
}
FLOORS = {"servo": 4.8, "bridge": 2.7, "vsys": 1.8}


@dataclass(frozen=True)
class Supply:
    volts: float = 5.2
    limit_a: float = 5.0
    limit_w: float = 25.0
    path_ohm: float = 0.07
    response_s: float = 0.0002
    capacitance_f: float = 0.0022
    esr_ohm: float = 0.03
    efficiency: float = 0.86
    sink_c: float = 35
    cooling: float = 1.0
    pico_a: float = 0.10
    sensors_a: float = 0.21
    motor_a: float = 0.20
    motor_start_a: float = 0.70
    servo_a: float = 0.25
    servo_start_a: float = 0.75
    hold_a: float = 0.025
    burst_s: float = 0.04
    shared_cam: bool = False

    def __post_init__(self):
        if type(self.shared_cam) is not bool:
            raise ValueError("shared_cam must be boolean")
        for name, value in asdict(self).items():
            if name == "shared_cam":
                continue
            if type(value) not in (int, float) or not isfinite(value) or value < 0:
                raise ValueError(f"invalid {name}")
        if (
            min(
                self.volts,
                self.capacitance_f,
                self.cooling,
                self.limit_a,
                self.limit_w,
                self.efficiency,
            )
            <= 0
            or self.efficiency > 1
        ):
            raise ValueError("invalid power or heat model")
        if (
            not self.hold_a <= self.servo_a <= self.servo_start_a
            or self.motor_a > self.motor_start_a
        ):
            raise ValueError("invalid running current")

    @property
    def available(self):
        return min(self.limit_a, self.limit_w / self.volts)


@dataclass(frozen=True)
class Span:
    sheet: int
    stage: str
    seconds: float
    active: tuple = ()
    stalled: tuple = ()


def plot_spans(sheet, result, seconds):
    """Actual Z intervals on the virtual execution clock plus scan rounding."""
    t = previous = 0.0
    for move in result.moves:
        if move.start[2] != move.end[2]:
            if t > previous:
                yield Span(sheet, "plot", t - previous)
            yield Span(sheet, "plot", move.seconds, ("pen",))
            previous = t + move.seconds
        t += move.seconds
    if previous > seconds + 1e-7:
        raise ValueError("plot outside controller clock")
    if seconds > previous:
        yield Span(sheet, "plot", seconds - previous)


def timeline(queue, fault=None):
    """Record the controller's actual motor intents and verified actuator times."""
    if not 1 <= queue.size <= 10 or fault not in (None, "picker", "wing"):
        raise ValueError("invalid queue or obstruction")
    rig = Bench()
    spans = []
    for sheet in range(1, queue.size + 1):
        plot = run(program(queue.page(sheet).drawing)[0])
        rig.start(ceil(queue.dry_seconds * 1000), ceil(plot.seconds * 1000))
        while rig.unit.active:
            state = rig.unit.state
            start = rig.now
            forward = rig.unit.intents().get("forward", ())

            def obstruction(bench, beat, reply):
                if fault == "picker" and bench.unit.state == "unindex":
                    bench.frame.update(picker_count=0, index=True)
                if fault == "wing" and bench.unit.state == "open":
                    bench.frame["left_open"] = False
                return beat, reply

            while rig.unit.state == state:
                rig.scan(obstruction if fault else None)
            seconds = (rig.now - start) / 1000
            if state == "plot":
                spans.extend(plot_spans(sheet, plot, seconds))
            else:
                stalled = ()
                if state == "open" and fault == "wing":
                    stalled = ("left_wing",)
                if state == "unindex" and fault == "picker":
                    stalled = ("picker",)
                spans.append(
                    Span(
                        sheet, state, seconds, forward + MOVING.get(state, ()), stalled
                    )
                )
        if rig.unit.fault:
            break
    expected = {None: None, "picker": "unindex: picker speed", "wing": "open: timeout"}
    if rig.unit.fault != expected[fault]:
        raise RuntimeError(rig.unit.fault or "fault was missed")
    return spans, rig.unit.fault


def demand(spans, cfg):
    """Split only at electrical edges. Preserve starts across controller states."""
    remaining = {}
    for span in spans:
        if (
            not isfinite(span.seconds)
            or span.seconds <= 0
            or not set(span.stalled) <= set(span.active)
        ):
            raise ValueError("invalid load span")
        active = set(span.active)
        if not active <= set(MOTORS + SERVOS + (CAM,)):
            raise ValueError("unknown actuator")
        remaining = {name: remaining.get(name, cfg.burst_s) for name in span.active}
        left = span.seconds
        while left > 1e-12:
            dt = min([left] + [v for v in remaining.values() if v > 1e-12])
            loads = {"pico": cfg.pico_a, "sensors": cfg.sensors_a}
            for name in MOTORS + SERVOS + (CAM,):
                if name == CAM and not cfg.shared_cam:
                    continue
                if name in MOTORS:
                    idle, moving, peak = 0, cfg.motor_a, cfg.motor_start_a
                elif name == CAM:
                    idle, moving, peak = 0.1, 0.8, 2.0
                else:
                    idle, moving, peak = cfg.hold_a, cfg.servo_a, cfg.servo_start_a
                if name not in active:
                    loads[name] = idle
                elif name in span.stalled or remaining[name] > 1e-12:
                    loads[name] = peak
                else:
                    loads[name] = moving
            yield span, dt, loads
            remaining = {name: max(0, value - dt) for name, value in remaining.items()}
            left -= dt


def voltage(cfg, previous, current, seconds, debt):
    """Capacitor charge deficit in coulombs, then limited recharge."""
    steady = cfg.volts - current * cfg.path_ohm
    step = max(0, current - min(previous, cfg.available))
    wait = min(seconds, cfg.response_s) if current > previous else 0
    debt += step * wait
    low = steady - debt / cfg.capacitance_f - (step * cfg.esr_ohm if wait else 0)
    debt = max(0, debt + (current - cfg.available) * (seconds - wait))
    low = min(
        low,
        steady
        - debt / cfg.capacitance_f
        - max(0, current - cfg.available) * cfg.esr_ohm,
    )
    return max(0, low), debt


def thermal(t, sink, watts, seconds, capacity, conductance):
    equilibrium = sink + watts / conductance
    return equilibrium + (t - equilibrium) * exp(-seconds * conductance / capacity)


def simulate(spans, cfg=Supply()):
    spans = tuple(spans)
    previous = (
        cfg.pico_a
        + cfg.sensors_a
        + len(SERVOS) * cfg.hold_a
        + (0.1 if cfg.shared_cam else 0)
    )
    debt = elapsed = charge = i2 = loss = over = 0.0
    low = cfg.volts
    peak = -1
    heat = {"buck": cfg.sink_c}
    hot = {}
    wh = {}
    for span, dt, loads in demand(spans, cfg):
        current = sum(loads.values())
        minimum, debt = voltage(cfg, previous, current, dt, debt)
        if current > peak:
            peak = current
            peak_event = [span.sheet, span.stage, elapsed]
            peak_loads = loads
        if minimum < low or not elapsed:
            low = minimum
            low_event = [span.sheet, span.stage, elapsed]
        charge += current * dt
        i2 += current**2 * dt
        if current > cfg.available:
            over += dt
        buck = cfg.volts * min(current, cfg.available) * (1 / cfg.efficiency - 1)
        loss += buck * dt
        for name, amps in loads.items():
            wh[name] = wh.get(name, 0) + cfg.volts * amps * dt / 3600
        # Local thermal screens are independent, with a fixed case-air sink.
        # For actuators allocate all branch power to the body as an upper stress.
        for name in (*MOTORS, *SERVOS, CAM, "buck"):
            if name == "buck":
                watts, capacity, g = buck, CAPACITIES["buck"], 0.055
            elif name in loads:
                watts = cfg.volts * loads[name]
                capacity, g = (6, 0.035) if name in MOTORS else (7, 0.025)
            else:
                continue
            heat[name] = thermal(
                heat.get(name, cfg.sink_c),
                cfg.sink_c,
                watts,
                dt,
                capacity,
                g * cfg.cooling,
            )
            hot[name] = max(heat[name], hot.get(name, 0))
        previous = current
        elapsed += dt
    if not elapsed:
        raise ValueError("empty load timeline")
    return {
        "seconds": elapsed,
        "peak_a": peak,
        "peak_event": peak_event,
        "peak_loads_a": peak_loads,
        "mean_a": charge / elapsed,
        "rms_a": sqrt(i2 / elapsed),
        "available_a": cfg.available,
        "overload_s": over,
        "minimum_v": low,
        "minimum_event": low_event,
        "below_floor": [name for name, v in FLOORS.items() if low < v],
        "vsys_overvoltage": cfg.volts > 5.5,
        "bridge_over_1a": any(
            cfg.motor_start_a > 1 and set(s.active).intersection(MOTORS) for s in spans
        ),
        "mean_wire_w": cfg.path_ohm * i2 / elapsed,
        "mean_buck_w": loss / elapsed,
        "peak_c": hot,
        "buck_review": hot["buck"] >= REVIEW["buck"],
        "demand_wh": wh,
    }


def study(queue):
    base = Supply()
    adverse = replace(
        base,
        volts=5.0,
        path_ohm=0.15,
        limit_a=3,
        efficiency=0.80,
        capacitance_f=0.001,
        response_s=0.0005,
        esr_ohm=0.06,
        pico_a=0.22,
        sensors_a=0.28,
        motor_a=0.35,
        servo_a=0.45,
        hold_a=0.10,
        sink_c=40,
        cooling=0.5,
    )
    spans, _ = timeline(queue)
    cases = {}

    def case(name, cfg, events=spans, hold=None):
        cases[name] = {
            "supply": asdict(cfg),
            "controller_fault": hold,
            **simulate(events, cfg),
        }

    case("reference", base)
    case("nominal_5v", replace(base, volts=5))
    case("small_reservoir", replace(base, capacitance_f=0.00047))
    case("shared_cam", replace(base, shared_cam=True))
    case("adverse", adverse)
    case("adverse_shared_cam", replace(adverse, shared_cam=True))
    for fault in ("picker", "wing"):
        stalled, hold = timeline(queue, fault)
        case(fault + "_blocked", base, stalled, hold)
        if fault == "wing":
            # Electrical stress if hardware fails to remove power after hold.
            jam = ("left_wing",)
            tail = Span(1, "failed cutoff", 60, jam, jam)
            case("wing_no_cutoff", base, [*stalled, tail], hold)
    all_on = MOTORS + SERVOS
    case("all_stalled", base, [Span(0, "electrical stress", 0.2, all_on, all_on)])
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--repeat-first", type=int, choices=range(1, 11))
    args = parser.parse_args()
    queue = load(args.manifest)
    if args.repeat_first:
        queue = replace(queue, jobs=(replace(queue.jobs[0], copies=args.repeat_first),))
    print(json.dumps(study(queue), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
