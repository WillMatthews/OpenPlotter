"""External low-voltage distribution screens. SI units, no hardware I/O."""

import csv
import json
from dataclasses import dataclass
from math import log, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_min(source, peak, step, path, cap_uF, esr=0.03, response_ms=0.20):
    """Conservative coincidence of wire drop, ESR and charge deficit."""
    return source - peak * path - step * (esr + response_ms * 1000 / cap_uF)


def pen(source=5.16, cable=0.16, path=0.086, cap_uF=4136, response_ms=0.2, servo=0.8):
    # 550 mA covers wireless controller, panel and optical home.
    return (
        load_min(
            source,
            servo + 0.55,
            servo + 0.55 - 0.275,
            path,
            cap_uF,
            response_ms=response_ms,
        )
        - servo * cable
    )


def supply(
    axes=1.2, logic=1.35, rollers=1.41, vin=11.64, eff=0.80, shared=0.10, res=0.08
):
    # Worst low plug voltage. Solve constant input power at the buck pair
    # including common wiring, relay and bypass FET.
    watts = (5.20 * logic + 5.10 * rollers) / eff
    direct = axes + 0.065  # relay, indicators and pilot logic allowance
    start = vin - shared * direct - res * axes
    d = start**2 - 4 * (shared + res) * watts
    if d < 0:
        raise ValueError("no steady high-voltage solution")
    bus = (start + sqrt(d)) / 2
    bucks = watts / bus
    raw = vin - shared * (direct + bucks)
    return {
        "source_A": direct + bucks,
        "supervisor_V": raw,
        "buck_input_V": bus,
        "motor_V": bus - 0.50 - axes * 0.10,
        "common_loss_W": res * (axes + bucks) ** 2,
        "converter_loss_W": watts * (1 - eff),
    }


def cold(cap_uF, res=3.135, volts=12.36):
    # RC step for one isolated capacitor branch. No converter model.
    c = cap_uF * 1e-6
    return {
        "initial_A": volts / res,
        "t95_ms": 3 * res * c * 1e3,
        "energy_J": 0.5 * c * volts**2,
        "i2t": volts**2 * c / (2 * res),
    }


def reconnect(delta, series=0.12, load=0.15, cap_uF=1180):
    # Instantaneous fast bypass, no guarantee of FET slew limiting.
    return {
        "step_A": load + delta / series,
        "residual_J": 0.5 * cap_uF * 1e-6 * delta**2,
    }


def crossing(top, bottom=10000):
    # 0.5% reference, +/-10 mV input error allowance, 1% divider.
    return tuple(
        (2.495 * (1 + s * 0.005) + s * 0.01)
        * (1 + top * (1 + s * 0.01) / (bottom * (1 - s * 0.01)))
        for s in (-1, 0, 1)
    )


@dataclass
class Interlock:
    """Logical intent at qualified edges. Delay and threshold corners tested separately."""

    armed: bool = False
    last_button: bool = False

    def tick(
        self,
        button,
        *,
        stop=False,
        reset=False,
        settled=True,
        branches=(True, True, True, True),
    ):
        fault = stop or reset or (self.armed and settled and not all(branches))
        if fault:
            self.armed = False
        elif button and not self.last_button:
            self.armed = True
        self.last_button = button
        return self.armed


def cost(assisted, group):
    with (HERE / "parts.csv").open() as f:
        entries = list(csv.DictReader(f))
    totals = {"ex": 0, "inc": 0, "allowance": 0}
    for r in entries:
        if group == "bench":
            if r["group"] == "supervisor" or r["item"].startswith(
                ("GST", "UK C13", "721AFMS")
            ):
                continue
        elif group != r["group"]:
            continue
        installed = int(r["assisted" if assisted else "hand"])
        if not installed:
            continue
        cost = max(installed, int(r["minimum"])) * float(r["GBP_each"])
        cls = r["class"]
        totals[cls] = totals.get(cls, 0) + cost
    totals["estimate_GBP"] = totals["inc"] + 1.2 * totals["ex"] + totals["allowance"]
    return {k: round(v, 3) for k, v in totals.items()}


def compare(assisted):
    groups = {k: cost(assisted, k) for k in ("distribution", "supervisor", "bench")}
    groups["complete"] = round(
        sum(groups[k]["estimate_GBP"] for k in ("distribution", "supervisor")), 2
    )
    return groups


def delay(res, cap_uF, threshold):
    return -res * cap_uF * 1e-6 * log(1 - threshold)


def precharge(amps, cap_uF=1180, vin=11.64, ballast=3.465):
    # Constant prerelease current sensitivity only. Late conversion transients excluded.
    settled = vin - amps * (ballast + 0.18)
    return {
        "bus_V": settled,
        "passes_bus": settled > crossing(28700)[2],
        "bypass_hard_step_A": reconnect(amps * ballast, load=amps, cap_uF=cap_uF)[
            "step_A"
        ],
        "precharge_W": amps**2 * ballast,
    }


def report():
    return {
        "loads": {
            "hand": supply(rollers=0),
            "assisted": supply(),
            "four_stalls": supply(rollers=2.81),
            "stress": supply(axes=2.0, rollers=2.81, shared=0.13),
        },
        "servo_V": {
            "wire_only": 5.1 - 0.8 * 0.32,
            "standard": pen(source=5.1, cable=0.32, cap_uF=470),
            "add_cap_only": pen(cable=0.32),
            "target": pen(),
            "slow": pen(response_ms=0.5),
            "stressed_path": pen(path=0.13),
            "0.6A": pen(servo=0.6),
        },
        "transport_V": {
            "relay_start_previous": load_min(5.1, 1.70, 1.425, 0.070, 1880),
            "two_at_once": load_min(5.05, 1.41, 1.4, 0.09, 1504),
            "four_at_once": load_min(5.05, 2.81, 2.8, 0.09, 1504),
        },
        "cold": {
            "combined": cold(1180),
            "double": cold(2360),
            "unlimited": cold(1180, 0.12),
            "handover": reconnect(0.5),
            "handover_high": reconnect(1.5),
            "logic_direct_5V_step": cold(6204, 0.086, 5.20),
            "logic_ramp_A": {
                f"{ms}ms": 6204e-6 * 5.2 / (ms * 0.001) for ms in (2, 10, 20, 50)
            },
        },
        "sense_V": {
            "motor": crossing(24000),
            "5": crossing(8660),
            "bus": crossing(28700),
        },
        "delay_ms": [
            1000 * delay(r, c, t)
            for r, c, t in [(99000, 1.76, 0.3), (100000, 2.2, 0.5), (101000, 2.64, 0.8)]
        ],
        "startup": [precharge(i) for i in (0.1, 0.15, 0.25, 0.50)],
        "parts": {"hand": compare(False), "assisted": compare(True)},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
