"""Custom OpenPlotter board heat and rail estimates. Run as python -m electronics.heat.model."""

import json
import math
from dataclasses import dataclass, replace

import numpy as np

from electronics.motion import current
from sim import thermal as cabinet

POINT = current.stage()
HOT = current.corners(True)["run_rms_a"][1]
HOLD = POINT["hold_rms_a"] / POINT["run_rms_a"]
LOADS = {
    "batch": cabinet.BATCH,
    "manual": (("draw", 3600),),
    "fast": (("feed", 20), ("draw", 84), ("dry", 15), ("eject", 25)) * 10,
    "idle": (("idle", 7200),),
    "continuous": (("active", 7200),),
}
# Preserve only the mechanical nodes and their room paths in sim.thermal.
MECHANICAL = (
    "x_winding",
    "y_winding",
    "x_shell",
    "y_shell",
    "x_mount",
    "y_mount",
    "pen",
    "transport",
    "beam",
    "lower_air",
    "upper_air",
    "cover",
    "base",
)
CAPACITY = {n: cabinet.CAPACITIES[n] for n in MECHANICAL}
CAPACITY.update(
    motion=28,
    aux=45,
    tmc_x=0.35,
    tmc_y=0.35,
    regulator=0.45,
    esp=2,
    pico=6,
    bridge_a=0.35,
    bridge_b=0.35,
)
IDX = {name: i for i, name in enumerate(CAPACITY)}
C = np.array(list(CAPACITY.values()))
REVIEW = {
    "regulator": 100,
    "tmc_x": 100,
    "tmc_y": 100,
    "esp": 75,
    "y_mount": 50,
    "bridge_a": 100,
    "bridge_b": 100,
}
LOW, HIGH = IDX["lower_air"], IDX["upper_air"]


@dataclass(frozen=True)
class Case:
    duty: str = "batch"
    ambient: float = 23
    rms: float = POINT["run_rms_a"]
    hold: float = HOLD
    tx: float | None = None
    input_v: float = 5.10
    rail_stress: bool = False
    inlet: float = 1
    roof: float = 1
    bypass_mm2: float = 850
    flow_l_s: float | None = None
    cooling: float = 1
    spread: float = 1
    servo_hold: float = 0.025
    n20_a: float = 0.20

    def __post_init__(self):
        values = [x for x in vars(self).values() if isinstance(x, (float, int))]
        if self.duty not in LOADS or not all(math.isfinite(x) for x in values):
            raise ValueError("unknown duty or nonfinite parameter")
        if not all(
            0 <= x <= 1 for x in (self.hold, self.inlet, self.roof, self.tx or 0)
        ):
            raise ValueError("duty or clear fraction outside 0..1")
        if not (
            0 <= self.ambient <= 45
            and 4.8 <= self.input_v <= 5.5
            and 0 < self.rms <= 1
            and 0.3 <= self.cooling <= 2
            and 0.5 <= self.spread <= 2
            and 0 <= self.n20_a <= 1
            and 0 <= self.servo_hold <= 0.2
            and self.bypass_mm2 >= 0
            and 0 <= (self.flow_l_s or 0) <= 5
        ):
            raise ValueError("outside screening ranges")


def transport_rail(stress=False, seat_ma=10, led_r=150):
    """External Pico 3V3. Control and sensor currents in mA."""
    if not (0 <= seat_ma <= 500 and 75 <= led_r <= 330):
        raise ValueError("unsupported sensor load")
    v, vf, factor = (3.45, 1.0, 0.99) if stress else (3.30, 1.20, 1)
    # Six low-impedance light dividers and two high impedance receivers.
    # Bound each by its upper resistor, even when the detector saturates.
    inputs = v / factor * (6 / 10 + 2 / 1000 + 7 / 30 + 7 / 470)
    # 21 contact + optical pullups, two faults, ENABLE and five PWM pulldowns.
    # One selected I2C channel, two 2k2 pulls per line.
    items = {
        "infrared": 8 * 1000 * (v - vf) / (led_r * factor),
        "angle": 4 * (10 if stress else 6.5),
        "optical_bias": inputs + 7 * (0.15 if stress else 0.026),
        "logic_pulls": v * (29 if stress else 10) / (10 * factor),
        "bus_pulls": v * (4 if stress else 1.5) / (2.2 * factor),
        "mux_expander": 2 if stress else 1,
        "seat": seat_ma,
    }
    total = sum(items.values())
    # Internal Pico load excluded from the external pin allowance.
    pico_w = v * (75 if stress else 45) / 1000
    external_w = v * total / 1000
    output_w = pico_w + external_w
    input_w = output_w / (0.78 if stress else 0.85)
    diode_v = 0.45 if stress else 0.35
    j4_ma = 1000 * input_w / (5.1 - diode_v)
    return {
        "items_ma": items,
        "total_ma": total,
        "margin_ma": 300 - total,
        "j4_ma": j4_ma,
        "pico_w": pico_w + input_w - output_w,
        "external_w": external_w,
        "diode_w": diode_v * j4_ma / 1000,
    }


def motion_rail(tx, input_v=5.1, stress=False):
    if not (0 <= tx <= 1 and 4.8 <= input_v <= 5.5):
        raise ValueError("check input voltage or airtime")
    esp = 112 + (239 - 112) * tx
    # Reserve current for two logic supplies, pulls and status. Optional
    # detector on J6 only in the upper case. J8 servo is on 5.1 V.
    extra = 12 + (20 if stress else 0)
    total = esp + extra
    return {
        "total_ma": total,
        "peak_ma": 379 + extra,
        "provision_ma": 500 + extra,
        "esp_w": 3.3 * esp / 1000,
        "extra_w": 3.3 * extra / 1000,
        "regulator_w": (input_v - 3.3) * total / 1000 + input_v * 80e-6,
    }


def air_resistance(c):
    """Pressure = linear * Q + quadratic * Q². Q in m³/s."""
    if not c.inlet or not c.roof or not c.bypass_mm2:
        return math.inf, math.inf
    linear = 0
    for n, slot, length in ((16 * c.inlet, 0.0026, 0.021), (38 * c.roof, 0.003, 0.046)):
        width = length - slot * (1 - math.pi / 4)
        linear += (
            12 * 1.85e-5 * 0.004 / (n * width * slot**3 * (1 - 0.63 * slot / width))
        )
    areas = (cabinet.INLET * c.inlet, cabinet.ROOF * c.roof, c.bypass_mm2 * 1e-6)
    return linear, 0.5 * 1.18 * sum((0.55 * area) ** -2 for area in areas)


def airflow(c, rise, resistance=None):
    if c.flow_l_s is not None:
        return c.flow_l_s
    a, b = resistance or air_resistance(c)
    if rise <= 0 or not math.isfinite(b):
        return 0
    pressure = 1.18 * 9.81 * cabinet.HEIGHT * rise / (273.15 + c.ambient + rise)
    return 2000 * pressure / (a + math.sqrt(a * a + 4 * b * pressure))


def network(c):
    indices = [cabinet.NODE[n] for n in MECHANICAL]
    old = cabinet.conductance(cabinet.Inputs(cooling_scale=c.cooling))
    k = np.zeros((len(C), len(C)))
    k[: len(indices), : len(indices)] = old[np.ix_(indices, indices)]
    # Remove old boards and their paths without introducing phantom room losses.
    np.fill_diagonal(k, 0)
    if c.duty == "manual":
        k[IDX["transport"], :] = 0
        k[:, IDX["transport"]] = 0
    room = np.zeros(len(C))
    room[: len(indices)] = old.sum(axis=1)[indices]
    if c.duty == "manual":
        room[IDX["transport"]] = 0
    np.fill_diagonal(k, room - k.sum(axis=1))

    def link(a, b, g):
        i, j = IDX[a], IDX[b]
        k[i, i] += g
        k[j, j] += g
        k[i, j] -= g
        k[j, i] -= g

    for board, area, parts in [
        (
            "motion",
            0.09 * 0.07,
            {"tmc_x": 60, "tmc_y": 60, "regulator": 110, "esp": 30},
        ),
        ("aux", 0.116 * 0.085, {"bridge_a": 55, "bridge_b": 55, "pico": 35}),
    ]:
        if c.duty == "manual" and board == "aux":
            continue
        # Two faces, 4.5 W/(m² K) natural convection and 3.5 effective
        # radiation to nearby structure. Both PCBs are in the lower bay.
        link(board, "lower_air", 2 * area * 4.5 * c.cooling)
        link(board, "base", 2 * area * 3.5 * c.cooling)
        # Package-to-board proxy adjusted to give the stated total impedance
        # with board boundaries held at equal temperature at nominal cooling.
        for node, theta in parts.items():
            link(board, node, 1 / ((theta - 1 / (2 * area * 8)) * c.spread))
    return k


def bridge(active, amps):
    # Conservative 85 C path, plus 30 mW switching allowance per active bridge.
    return 5.1 * 0.003 + active * (0.60 * amps**2 + 0.03)


def bridge_screen(amps, local_c=45, theta=55):
    """Two simultaneous identical loads per DRV8833. Fixed local environment."""
    if not (0 <= amps <= 1 and 0 <= local_c <= 85 and 0 < theta < 150):
        raise ValueError("outside bridge screen")
    power = bridge(2, amps)
    return {
        "bridge_w": power,
        "shunt_w_each": 0.2 * amps**2,
        "junction_c": local_c + power * theta,
    }


def sources(c, phase):
    d = cabinet.DUTIES[phase]
    q = np.zeros(len(C))
    slope = np.zeros(len(C))

    def add(name, power, alpha=0):
        q[IDX[name]] += power * (1 + alpha * (c.ambient - 25))
        slope[IDX[name]] += power * alpha

    for axis, fraction in (("x", d.x), ("y", d.y)):
        i2 = c.rms**2 * (fraction + (1 - fraction) * c.hold**2)
        add(axis + "_winding", 2 * i2 * current.PHASE_R, 0.00393 / (1 + 5 * 0.00393))
        add(axis + "_shell", fraction * (0.15 if axis == "x" else 0.25))
        add("tmc_" + axis, 0.14)
        add("tmc_" + axis, 1.26 * i2 / 1.225, 0.005)
        add("motion", 2 * i2 * current.R_SENSE)
    m = motion_rail(d.tx if c.tx is None else c.tx, c.input_v, c.rail_stress)
    add("regulator", m["regulator_w"])
    add("esp", m["esp_w"])
    add("motion", m["extra_w"] + 0.03)
    add("pen", c.input_v * (0.20 * d.pen + c.servo_hold * (1 - d.pen)))
    if c.duty != "manual":
        aux = transport_rail(c.rail_stress)
        add("pico", aux["pico_w"])
        add("aux", aux["diode_w"] + 0.04 + 0.20 * c.n20_a**2 * d.motors)
        a = d.motors * 2 / 3 if phase == "feed" else 0
        add("bridge_a", bridge(a, c.n20_a))
        add("bridge_b", bridge(d.motors - a, c.n20_a))
        # Conservative allocation of motor terminal heat in addition to
        # bridge losses. Three remote servo mechanisms including the grip.
        add(
            "transport",
            aux["external_w"]
            + 5.1
            * (c.n20_a * d.motors + 0.20 * d.servos + c.servo_hold * (3 - d.servos)),
        )
    if c.flow_l_s:
        add("lower_air", 0.22)
    return q, slope


def solve(c, dt=5, schedule=None, *, every_step=False):
    """Implicit Euler with the same directional lower-to-upper airflow as sim.thermal."""
    if not 0 < dt <= 30:
        raise ValueError("invalid time step")
    schedule = LOADS[c.duty] if schedule is None else schedule
    if not schedule or any(
        p not in cabinet.DUTIES or not (0 < t <= 86400) for p, t in schedule
    ):
        raise ValueError("invalid schedule")
    k = network(c)
    loss = k.sum(axis=1)
    air = air_resistance(c)
    cache = {}
    temp = np.zeros(len(C))
    peak = temp.copy()

    def named(v):
        return {n: round(float(v[i]) + c.ambient, 3) for n, i in IDX.items()}

    log = [(0, named(temp))]
    first = {}
    t = energy = rejected = flow_sum = 0
    for phase, seconds in schedule:
        q, slope = sources(c, phase)
        end = t + seconds
        while t < end - 1e-8:
            step = min(dt, end - t)
            key = phase, step
            if key not in cache:
                system = k + np.diag(C / step - slope)
                # Two independent ventilation entries. Eliminate the other
                # nodes once per phase. Only a 2x2 correction varies with flow.
                inv = np.linalg.inv(system)
                cache[key] = inv, inv[:, LOW] - inv[:, HIGH], inv[:, HIGH]
            inv, u, v = cache[key]
            fixed = inv @ (q + C / step * temp)
            mean = (temp[LOW] + temp[HIGH]) / 2
            for _ in range(30):
                flow = airflow(c, mean, air)
                g = cabinet.AIR_HEAT * flow / 1000
                a, b = 1 + g * u[LOW], g * v[LOW]
                e, f = g * u[HIGH], 1 + g * v[HIGH]
                det = a * f - b * e
                low = (f * fixed[LOW] - b * fixed[HIGH]) / det
                high = (a * fixed[HIGH] - e * fixed[LOW]) / det
                if abs((low + high) / 2 - mean) < 1e-8:
                    break
                mean = (low + high) / 2
            else:
                raise ArithmeticError("airflow failed to converge")
            temp = fixed - g * (low * u + high * v)
            if not np.all(np.isfinite(temp)) or temp.min() < -1e-6:
                raise ArithmeticError("unphysical temperatures")
            peak = np.maximum(peak, temp)
            energy += step * (q + slope * temp).sum()
            rejected += step * (loss @ temp + g * temp[HIGH])
            flow_sum += step * flow
            t += step
            for node, threshold in REVIEW.items():
                if node not in first and temp[IDX[node]] + c.ambient >= threshold:
                    first[node] = t
            if every_step or t % 60 == 0:
                log.append((t, named(temp)))
    if log[-1][0] != t:
        log.append((t, named(temp)))
    return {
        "peak_c": named(peak),
        "crossing_s": first,
        "final_c": named(temp),
        "heat_w": round(float(energy / t), 4),
        "mean_l_s": round(float(flow_sum / t), 5),
        "residual_j": float(energy - rejected - C @ temp),
        "duration_s": t,
        "trace": log,
    }


def scenarios():
    normal = Case()
    warm = replace(normal, ambient=35)
    stress = replace(
        warm,
        inlet=6.5 / 16,
        roof=0.6,
        cooling=0.75,
        spread=1.30,
        hold=1,
        rail_stress=True,
        input_v=5.25,
        rms=HOT,
    )
    return {
        "hand": replace(normal, duty="manual"),
        "hold": replace(normal, duty="idle"),
        "quick": replace(normal, duty="fast"),
        "batch": normal,
        "warm": warm,
        "warm_hold": replace(warm, hold=1),
        "radio": replace(warm, tx=1),
        "adverse": stress,
        "combined": replace(stress, tx=1),
        "forced": replace(stress, tx=1, flow_l_s=0.5),
        "improved": replace(warm, tx=1, spread=0.7),
    }


def sensitivity():
    return {
        "no_hold_reduction": Case(hold=1),
        "hot_driver": Case(rms=HOT),
        "inlet_restricted": Case(inlet=6.5 / 16),
        "no_flow": Case(flow_l_s=0),
        "tight_passage": Case(bypass_mm2=250),
        "better_spreading": Case(spread=0.70),
        "poor_spreading": Case(spread=1.30),
        "high_tx": Case(tx=1),
        "loaded_servos": Case(servo_hold=0.1),
        "fast_air": Case(flow_l_s=0.50),
    }


def summary(c):
    report = solve(c)
    del report["trace"]
    return report


if __name__ == "__main__":
    print(
        json.dumps(
            {
                "transport": [transport_rail(stress) for stress in (False, True)],
                "bridge_pair": [bridge_screen(a) for a in (0.20, 0.70, 1.0)],
                "motion": [motion_rail(tx) for tx in (0, 0.12, 1)],
                "cases": {name: summary(c) for name, c in scenarios().items()},
                "sensitivity": {name: summary(c) for name, c in sensitivity().items()},
            },
            indent=2,
        )
    )
