"""Two-zone OpenPlotter thermal screening network. SI units except temperature in °C.

Run python3 sim/thermal.py --write-docs to regenerate the study and SVG plots.
See docs/thermal.md for unmeasured assumptions and validation requirements.
"""

import argparse
import json
import math
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np

# Effective heat capacities in J/K. These represent parts, not material constants.
CAPACITIES = {
    "x_winding": 36.0,
    "y_winding": 36.0,
    "x_shell": 92.0,
    "y_shell": 92.0,
    "x_mount": 11.0,
    "y_mount": 19.0,
    "x_driver": 0.35,
    "y_driver": 0.35,
    "x_carrier": 2.8,
    "y_carrier": 2.8,
    "board": 41.0,
    "esp32": 2.0,
    "buck": 9.0,
    "pen": 7.0,
    "transport": 80.0,
    "beam": 240.0,
    "lower_air": 5.0,
    "upper_air": 5.0,
    "cover": 730.0,
    "base": 1480.0,
}
NODE = {name: i for i, name in enumerate(CAPACITIES)}
N = len(NODE)
LOW, HIGH = NODE["lower_air"], NODE["upper_air"]
C = np.array(list(CAPACITIES.values()))
# Review triggers for this design study only. They are not device ratings.
REVIEW = {
    "x_mount": 50,
    "y_mount": 50,
    "x_winding": 90,
    "y_winding": 90,
    "x_driver": 100,
    "y_driver": 100,
    "esp32": 75,
    "buck": 70,
    "upper_air": 45,
    "lower_air": 45,
}


@dataclass(frozen=True)
class Inputs:
    ambient_c: float = 23
    current_a: float = 0.65  # RMS per phase under sine/cosine microstepping
    hold_ratio: float = 1.0  # treat any standstill hardware reduction as unverified
    resistance_25_ohm: float = 2.30
    driver: str = "TMC2209"
    inlet_free: float = 1
    outlet_free: float = 1
    discharge: float = 0.55
    fan_l_s: float = 0
    cooling_scale: float = 1  # changes local passive thermal paths
    driver_cooling: float = 1  # changes only the small driver carrier heat paths
    wall_scale: float = 1
    efficiency: float = 0.86
    servo_hold_a: float = 0.025
    accessories: bool = True

    def __post_init__(self):
        if self.driver not in ("TMC2209", "A4988"):
            raise ValueError("unknown driver")
        values = asdict(self)
        for name, value in values.items():
            if name not in ("driver", "accessories") and not math.isfinite(value):
                raise ValueError(f"{name} must be finite")
        if not (0 <= self.ambient_c <= 50 and 0 <= self.current_a <= 1.5):
            raise ValueError("study range is 0 to 50 °C and 0 to 1.5 A RMS")
        if not (
            0 <= self.hold_ratio <= 1
            and 0 <= self.inlet_free <= 1
            and 0 <= self.outlet_free <= 1
            and 0 <= self.discharge <= 1
        ):
            raise ValueError("duty, opening and discharge fractions must be 0 to 1")
        if not (
            0 < self.efficiency <= 1
            and min(
                self.cooling_scale,
                self.driver_cooling,
                self.wall_scale,
                self.resistance_25_ohm,
            )
            > 0
            and min(self.fan_l_s, self.servo_hold_a) >= 0
        ):
            raise ValueError("invalid physical parameter")


@dataclass(frozen=True)
class Duty:
    x: float
    y: float
    pen: float
    tx: float
    motors: float = 0  # average count of simultaneously powered N20 motors
    servos: float = 0  # average count of simultaneously moving accessory servos

    def __post_init__(self):
        if not all(0 <= v <= 1 for v in (self.x, self.y, self.pen, self.tx)):
            raise ValueError("duty fractions must be in 0..1")
        if not all(0 <= n <= 4 for n in (self.motors, self.servos)):
            raise ValueError("accessory count must be in 0..4")


DUTIES = {
    "feed": Duty(0, 0.35, 0, 0.04, 1.8, 0.2),
    "draw": Duty(0.75, 0.55, 0.08, 0.12),
    "dry": Duty(0, 0, 0, 0.02),
    "eject": Duty(0, 0.4, 0, 0.04, 0.6, 0.45),
    "active": Duty(1, 1, 0.12, 0.15),
    "idle": Duty(0, 0, 0, 0.02),
}
# Ten single-colour sheets in two hours. The logistics timings are examples.
BATCH = (("feed", 20), ("draw", 660), ("dry", 15), ("eject", 25)) * 10
SECONDS = 7200


def slot_area(count, width, length):
    """Through-slot geometric area in m² from an end-to-end capsule in mm."""
    return count * (width * (length - width) + math.pi * (width / 2) ** 2) * 1e-6


INLET = slot_area(16, 2.6, 21)
ROOF = slot_area(38, 3, 46)
AIR_HEAT = 1.18 * 1006  # density x heat capacity in J/(m³ K)
HEIGHT = 0.087  # roof mid Z110 minus inlet Z23, in metres


def airflow_l_s(cfg, rise_k):
    """Two openings in series. Exclude uncertain flow through the pen and sheet slots."""
    lo, hi = INLET * cfg.inlet_free, ROOF * cfg.outlet_free
    area = lo * hi / math.hypot(lo, hi) if lo and hi else 0.0
    kelvin = cfg.ambient_c + 273.15 + max(rise_k, 0.0)
    velocity = math.sqrt(2 * 9.81 * HEIGHT * max(rise_k, 0.0) / kelvin)
    return 1000 * area * cfg.discharge * velocity + cfg.fan_l_s


def conductance(cfg):
    """Assemble symmetric conduction matrix in W/K. Room is the zero-rise reference."""
    k = np.zeros((N, N))

    def edge(first, second, g):
        i, j = NODE[first], NODE[second]
        k[i, i] += g
        k[j, j] += g
        k[i, j] -= g
        k[j, i] -= g

    s = cfg.cooling_scale
    for axis in ("x", "y"):
        shell = axis + "_shell"
        mount = axis + "_mount"
        carrier = axis + "_carrier"
        edge(axis + "_winding", shell, 0.65)
        edge(shell, mount, 0.12)
        edge(shell, "lower_air", s * (0.020 if axis == "x" else 0.037))
        if axis == "x":
            edge(shell, "upper_air", s * 0.019)
        edge(shell, "cover" if axis == "x" else "base", s * 0.038)
        edge(
            mount,
            "beam" if axis == "x" else "base",
            s * (0.018 if axis == "x" else 0.012),
        )
        edge(mount, "upper_air" if axis == "x" else "lower_air", s * 0.012)
        edge(axis + "_driver", carrier, 1 / 8)
        edge(carrier, "board", cfg.driver_cooling / 30)
        edge(carrier, "lower_air", cfg.driver_cooling * s * 0.016)
    edge("esp32", "board", 0.060)
    edge("esp32", "lower_air", s * 0.008)
    edge("board", "lower_air", s * 0.055)
    edge("board", "base", s * 0.045)
    edge("buck", "lower_air", s * 0.025)
    edge("buck", "base", s * 0.030)
    edge("pen", "upper_air", s * 0.020)
    edge("pen", "beam", s * 0.025)
    edge("transport", "upper_air", s * 0.04)
    edge("beam", "upper_air", s * 0.12)
    edge("beam", "cover", s * 0.045)
    edge("lower_air", "upper_air", 0.14 * s)
    edge("lower_air", "base", 0.42 * s)
    edge("upper_air", "cover", 0.52 * s)
    edge("base", "cover", 0.08)
    # Room loss includes approximate linearized radiation. The base faces a shelf.
    for name, g in (("cover", 1.22), ("base", 0.55), ("transport", 0.13)):
        k[NODE[name], NODE[name]] += g * cfg.wall_scale
    return k


def sources(cfg, duty):
    """Return intercept and slope for heat in W at temperature rise above room."""
    q = np.zeros(N)
    slope = np.zeros(N)

    def add(name, power, alpha=0.0, reference=25.0):
        # P(T) = P_ref * (1 + alpha * (T - T_ref)).
        i = NODE[name]
        q[i] += power * (1 + alpha * (cfg.ambient_c - reference))
        slope[i] += power * alpha

    copper = 0.00393 / (1 + 5 * 0.00393)
    for axis, run in (("x", duty.x), ("y", duty.y)):
        i2 = cfg.current_a**2 * (run + (1 - run) * cfg.hold_ratio**2)
        add(axis + "_winding", 2 * i2 * cfg.resistance_25_ohm, copper)
        # Estimated iron and friction loss at the commissioning feeds.
        add(axis + "_shell", run * (0.15 if axis == "x" else 0.25))
        if cfg.driver == "TMC2209":
            # Fit the manufacturer's 24 V, 1 A RMS, 70 °C surface example.
            add(axis + "_driver", 0.14)
            add(axis + "_driver", 1.26 * i2 / (1 + 0.005 * 45), 0.005)
        else:
            add(axis + "_driver", 0.20)
            add(axis + "_driver", 2 * i2 * (0.32 + 0.32), 0.005)
        add(axis + "_carrier", 2 * i2 * 0.10)  # allowance for sense resistors
    add("esp32", 3.3 * (0.10 * (1 - duty.tx) + 0.24 * duty.tx))
    add("board", 0.35)
    pen_w = 5 * (cfg.servo_hold_a * (1 - duty.pen) + 0.20 * duty.pen)
    add("pen", pen_w)
    extra = 0.0
    if cfg.accessories:
        # 5 V bus, treating actuator input energy as eventually dissipated inside
        # each subsystem. Exposed feeder and wings reject some directly to room.
        transport = 5 * (
            0.20 * duty.motors
            + 0.20 * duty.servos
            + cfg.servo_hold_a * (4 - duty.servos)
        )
        logic = 0.65  # auxiliary processor, H bridges and sensing
        add("transport", transport)
        add("board", logic)
        extra = transport + logic
    add("buck", (pen_w + extra) * (1 / cfg.efficiency - 1))
    return q, slope


def _step(cfg, k, q, slope, previous, dt=None):
    """Implicit Euler or steady balance. Iterate stack conductance to convergence."""
    storage = C / dt if dt is not None else 0.0
    rhs = q + storage * previous
    matrix = k + np.diag(storage - slope)
    rise = previous
    for _ in range(45):
        flow = airflow_l_s(cfg, (rise[LOW] + rise[HIGH]) / 2)
        g = flow * AIR_HEAT * 0.001
        # Ambient enters below, lower air flows upward, upper air exits.
        a = matrix.copy()
        a[LOW, LOW] += g
        a[HIGH, LOW] -= g
        a[HIGH, HIGH] += g
        new = np.linalg.solve(a, rhs)
        if np.min(new) < -1e-7 or not np.all(np.isfinite(new)):
            raise ValueError("no credible positive thermal balance")
        if np.max(np.abs(new - rise)) < 1e-8:
            return new, flow
        rise = new
    raise ArithmeticError("stack-flow iteration did not converge")


def _named(values):
    return {name: round(float(values[index]), 4) for name, index in NODE.items()}


def steady_state(cfg, duty):
    """Steady node temperatures in °C for a constant duty."""
    q, slope = sources(cfg, duty)
    return _step(cfg, conductance(cfg), q, slope, np.zeros(N))[0] + cfg.ambient_c


def run_case(cfg, schedule=BATCH, dt_s=5, sample_s=30, *, duties=None):
    """Return a summary and regularly sampled states, including the final time."""
    duties = DUTIES if duties is None else duties
    if not schedule or any(not math.isfinite(t) or t < 1e-5 for t in (dt_s, sample_s)):
        raise ValueError("a non-empty schedule and positive time steps are required")
    if any(
        mode not in duties or not math.isfinite(seconds) or seconds < 1e-5
        for mode, seconds in schedule
    ):
        raise ValueError("invalid schedule")
    k = conductance(cfg)
    weights = {mode: sources(cfg, duties[mode]) for mode, _ in schedule}
    rise = np.zeros(N)
    peak = np.zeros(N)
    elapsed = 0.0
    injected = rejected = vented = 0.0
    nominal_q, nominal_slope = np.zeros(N), np.zeros(N)
    room = k.sum(axis=0)
    crossings = {name: 0.0 for name, limit in REVIEW.items() if cfg.ambient_c >= limit}
    trace = []

    def record(mode, watts, flow):
        trace.append(
            {
                "time_s": round(elapsed, 5),
                "mode": mode,
                "temperatures_c": _named(cfg.ambient_c + rise),
                "heat_w": round(float(watts), 5),
                "airflow_l_s": round(float(flow), 6),
            }
        )

    record(schedule[0][0], weights[schedule[0][0]][0].sum(), airflow_l_s(cfg, 0))
    tick = sample_s
    for mode, duration in schedule:
        q, slope = weights[mode]
        nominal_q += duration * q
        nominal_slope += duration * slope
        end = elapsed + duration
        while elapsed < end - 1e-8:
            dt = min(dt_s, end - elapsed, tick - elapsed)
            rise, flow = _step(cfg, k, q, slope, rise, dt)
            watts = (q + slope * rise).sum()
            injected += dt * watts
            rejected += dt * (room @ rise)
            vented += dt * flow * 0.001 * AIR_HEAT * rise[HIGH]
            elapsed += dt
            peak = np.maximum(peak, rise)
            for name, bound in REVIEW.items():
                if name not in crossings and rise[NODE[name]] + cfg.ambient_c >= bound:
                    crossings[name] = round(elapsed, 4)
            if elapsed >= tick - 1e-8:
                record(mode, watts, flow)
                tick += sample_s
    if abs(trace[-1]["time_s"] - elapsed) > 1e-5:
        record(schedule[-1][0], watts, flow)
    equilibrium, steady_flow = _step(
        cfg, k, nominal_q / elapsed, nominal_slope / elapsed, rise
    )
    stored = C @ rise
    result = {
        "duration_s": round(elapsed, 4),
        "peak_c": _named(peak + cfg.ambient_c),
        "end_c": _named(rise + cfg.ambient_c),
        "mean_load_steady_c": _named(equilibrium + cfg.ambient_c),
        "steady_flow_l_s": round(float(steady_flow), 6),
        "review_crossings_s": crossings,
        "mean_heat_w": round(float(injected / elapsed), 4),
        "energy_j": {
            key: round(float(value), 6)
            for key, value in {
                "input": injected,
                "structure_to_room": rejected,
                "ventilation": vented,
                "stored": stored,
                "residual": injected - rejected - vented - stored,
            }.items()
        },
    }
    return result, trace


def mean_duty(schedule=BATCH):
    """Averaging duties preserves the heat coefficients at fixed temperature."""
    total = sum(seconds for _, seconds in schedule)
    return Duty(
        **{
            name: sum(
                getattr(DUTIES[mode], name) * seconds for mode, seconds in schedule
            )
            / total
            for name in asdict(DUTIES["idle"])
        }
    )


def sensitivity(cfg):
    """One input changed at a time, evaluated at steady mean batch loads."""
    values = {
        "current_a": [0.50, 0.60, 0.75, 0.90],
        "ambient_c": [18, 30, 35],
        "resistance_25_ohm": [cfg.resistance_25_ohm * f for f in (0.9, 1.1)],
        "hold_ratio": [0.5, 0.75],
        "driver_cooling": [0.5, 1.5],
        "cooling_scale": [0.75, 1.25],
        "wall_scale": [0.7, 1.3],
        "servo_hold_a": [0.01, 0.10],
        "inlet_free": [0, 0.25],
        "outlet_free": [0, 0.25],
        "efficiency": [0.75, 0.95],
        "fan_l_s": [0.5],
        "accessories": [False],
        "driver": ["A4988"],
    }
    duty = mean_duty()
    base = steady_state(cfg, duty)
    changes = []
    for name, options in values.items():
        for value in options:
            changed = replace(cfg, **{name: value})
            temps = steady_state(changed, duty)
            changes.append(
                {
                    "parameter": name,
                    "value": value,
                    "steady_c": _named(temps),
                    "delta_c": _named(temps - base),
                }
            )
    return changes


def simulate():
    """JSON-ready default report. Cases share the same room-start initialization."""
    cfg = Inputs()
    active = (("active", SECONDS),)
    idle = (("idle", SECONDS),)
    scenarios = {
        "batch": (BATCH, {}),
        "active": (active, {}),
        "idle": (idle, {}),
        "reduced_hold": (idle, {"hold_ratio": 0.5}),
        "lower_current": (BATCH, {"current_a": 0.5}),
        "original_riser": (BATCH, {"inlet_free": 6.5 / 16}),
        "tight_carrier": (
            BATCH,
            {"inlet_free": 6 / 16, "cooling_scale": 0.75, "driver_cooling": 0.5},
        ),
        "tight_low_current": (
            BATCH,
            {
                "inlet_free": 6 / 16,
                "cooling_scale": 0.75,
                "driver_cooling": 0.5,
                "current_a": 0.50,
            },
        ),
        "blocked": (BATCH, {"inlet_free": 0, "outlet_free": 0}),
        "hot_shelf": (BATCH, {"ambient_c": 35}),
        "stress": (
            BATCH,
            {"ambient_c": 35, "inlet_free": 0, "outlet_free": 0, "current_a": 0.90},
        ),
        "economy": (BATCH, {"driver": "A4988"}),
    }
    cases = {}
    for name, (schedule, changes) in scenarios.items():
        summary, trace = run_case(replace(cfg, **changes), schedule)
        summary.update(
            changes=changes, schedule="batch" if schedule == BATCH else schedule[0][0]
        )
        cases[name] = summary
        if name == "batch":
            nominal_trace = trace
    finer, _ = run_case(cfg, dt_s=2.5)
    return {
        "inputs": asdict(cfg),
        "cases": cases,
        "sensitivity": sensitivity(cfg),
        "nominal_trace": nominal_trace,
        "assumptions": {
            "design_review_c": REVIEW,
            "capacity_j_k": CAPACITIES,
            "opening_mm2": {
                "inlet": round(INLET * 1e6, 3),
                "roof": round(ROOF * 1e6, 3),
            },
            "stack_height_m": HEIGHT,
            "dt_s": 5,
            "sample_s": 30,
            "duties": {name: asdict(duty) for name, duty in DUTIES.items()},
            "one_sheet_s": dict(BATCH[:4]),
            "sheets": len(BATCH) // 4,
            "scope": "Uncalibrated screening model. Review points are not component limits.",
        },
        "convergence_max_abs_c": {
            key: round(
                max(abs(finer[key][node] - cases["batch"][key][node]) for node in NODE),
                4,
            )
            for key in ("end_c", "peak_c")
        },
    }


def _canvas(height, title, subtitle):
    return [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" width="900" '
            f'height="{height}" viewBox="0 0 900 {height}" role="img">'
        ),
        f"<title>{title}</title><desc>{subtitle}</desc>",
        '<rect width="100%" height="100%" fill="#fbfaf5"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#183244" font-size="14">',
        f'<text x="30" y="39" font-weight="bold" font-size="23">{title}</text>',
        f'<text x="30" y="67">{subtitle}</text>',
    ]


def _trace_svg(report):
    lines = _canvas(
        452,
        "Ten A4 sheets over two hours",
        "Estimated temperature (°C)   /   23 °C room   /   0.65 A RMS   /   full hold   /   passive vents",
    )
    trace = report["nominal_trace"]

    def x(minutes):
        return 70 + minutes * 5

    def y(temp):
        return 395 - 6 * (temp - 20)

    for t in range(20, 71, 10):
        lines.append(
            f'<path d="M70 {y(t)}H670" stroke="#ccd4d6"/>'
            f'<text x="52" y="{y(t) + 5}" text-anchor="end">{t}</text>'
        )
    for m in range(0, 121, 12):
        lines.append(
            f'<path d="M{x(m)} 95V395" stroke="#ccd4d6" stroke-dasharray="2 5"/>'
            f'<text x="{x(m)}" y="421" text-anchor="middle">{m}</text>'
        )
    lines.append('<text x="694" y="421">minutes</text>')
    for node, label, color in (
        ("x_driver", "Driver", "#904781"),
        ("y_winding", "Y winding", "#006e73"),
        ("esp32", "ESP32", "#45699d"),
        ("y_mount", "Y mount", "#c44211"),
        ("x_mount", "X mount", "#79562d"),
        ("lower_air", "Lower air", "#3d7651"),
        ("cover", "Cover", "#405564"),
    ):
        points = " ".join(
            f"{x(r['time_s'] / 60):.1f},{y(r['temperatures_c'][node]):.2f}"
            for r in trace
        )
        temp = trace[-1]["temperatures_c"][node]
        lines.append(
            f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.7"/>'
            f'<text x="688" y="{y(temp) + 5:.1f}" font-weight="bold" fill="{color}">{label}</text>'
            f'<text x="857" y="{y(temp) + 5:.1f}" text-anchor="end" fill="{color}">{temp:.1f} °C</text>'
        )
    return "\n".join([*lines, "</g></svg>", ""])


def _sensitivity_svg(report):
    lines = _canvas(
        480,
        "Which changes matter most?",
        "Steady temperature change (°C) at the mean batch load, varying one assumption at a time",
    )
    selection = {
        ("current_a", 0.9): "Current at 0.90 A RMS",
        ("driver_cooling", 0.5): "Carrier cooling halved",
        ("ambient_c", 35): "Room at 35 °C",
        ("cooling_scale", 0.75): "Local cooling down 25%",
        ("inlet_free", 0): "Intake blocked",
        ("fan_l_s", 0.5): "Extra 0.50 L/s flow",
        ("hold_ratio", 0.5): "Half current when still",
        ("current_a", 0.5): "Current at 0.50 A RMS",
    }
    data = {
        (row["parameter"], row["value"]): row["delta_c"]
        for row in report["sensitivity"]
    }
    for value in range(-10, 31, 10):
        pos = 435 + 12 * value
        stroke = "#183244" if not value else "#ccd4d6"
        lines.append(
            f'<path d="M{pos} 116V460" stroke="{stroke}"/>'
            f'<text x="{pos}" y="106" text-anchor="middle">{value}</text>'
        )
    for i, (key, label) in enumerate(selection.items()):
        centre = 135 + i * 44
        lines.append(f'<text x="30" y="{centre + 5}">{label}</text>')
        for node, name, color, offset in (
            ("y_mount", "Y mount", "#c44211", -8),
            ("x_driver", "Driver", "#006e73", 8),
        ):
            if i == 0:
                pos = 30 if offset < 0 else 140
                lines.append(
                    f'<rect x="{pos}" y="92" width="15" height="15" fill="{color}"/>'
                    f'<text x="{pos + 23}" y="105">{name}</text>'
                )
            d = data[key][node]
            end = 435 + 12 * d
            anchor = "start" if d >= 0 else "end"
            label_x = end + (6 if d >= 0 else -6)
            lines.append(
                f'<rect x="{min(end, 435):.2f}" y="{centre + offset - 6}" '
                f'width="{12 * abs(d):.2f}" height="12" fill="{color}"/>'
                f'<text x="{label_x:.2f}" y="{centre + offset + 5}" text-anchor="{anchor}" '
                f'fill="{color}">{d:+.1f}</text>'
            )
    return "\n".join([*lines, "</g></svg>", ""])


def write_report(report, destination):
    """Store one compact record per line for trace and sensitivity arrays."""
    for name, svg in (("transient", _trace_svg), ("sensitivity", _sensitivity_svg)):
        (destination / f"thermal-{name}.svg").write_text(svg(report), encoding="utf-8")
    compact = json.dumps(report, allow_nan=False, separators=(",", ":"))
    (destination / "thermal.json").write_text(
        compact.replace("},{", "},\n{") + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write-docs",
        action="store_true",
        help="update JSON and two SVG plots in docs",
    )
    args = parser.parse_args()
    report = simulate()
    if args.write_docs:
        write_report(report, Path(__file__).resolve().parents[1] / "docs")
    else:
        print(json.dumps(report, allow_nan=False))
