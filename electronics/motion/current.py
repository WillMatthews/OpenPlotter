"""Standalone TMC2209 operating-point screen. Run directly for checks and JSON."""

import json
from itertools import product
from math import isclose, pi, sqrt

TOP, BOTTOM, R_SENSE = 10_000, 5600, 0.30
R_INTERNAL = 0.020
V_FS = 0.325
PHASE_R = 2.3
PHASE_L = 0.0044


def stage(top=TOP, bottom=BOTTOM, shunt=R_SENSE, bias=240_000, vout=5.0, gain=1.0):
    """External sense, analogue VREF, IRUN=31, default OTP. Values in SI units."""
    if min(top, bottom, shunt, bias, vout, gain) <= 0:
        raise ValueError("all stage parameters must be positive")
    conductance = 1 / top + 1 / bottom + 1 / bias
    vref = (vout / top + 0.73 * vout / 2 / bias) / conductance
    # Section 9.1 scales at 2.5 V. Absolute 2.5 V denominator conservatively
    # retains regulator variation, which may partially cancel in silicon.
    rms = min(1, vref / 2.5) * gain * V_FS / (shunt + R_INTERNAL) / sqrt(2)
    return {
        "reference_v": vref,
        "reference_tau_ms": 100e-6 / conductance,
        "run_rms_a": rms,
        "hold_rms_a": rms * 17 / 32,
        "peak_a": sqrt(2) * rms,
        "peak_shunt_w": 2 * rms * rms * shunt,
        "phase_average_shunt_upper_w": rms * rms * shunt,
        "motor_25c_w": 2 * rms * rms * PHASE_R,
    }


def corners(hot=False):
    # Independent parameter endpoints, including optional TCR magnitudes.
    dt = 75 if hot else 0
    d = 0.01 + dt * 100e-6
    s = 0.01 + dt * 600e-6
    samples = [
        stage(
            TOP * (1 + a * d), BOTTOM * (1 + b * d), R_SENSE * (1 + c * s), bias, v, g
        )
        for a, b, c, bias, v, g in product(
            (-1, 1),
            (-1, 1),
            (-1, 1),
            (190000, 300000),
            (4.65, 5.40) if hot else (4.8, 5.25),
            (0.95, 1.05) if hot else (1.0,),
        )
    ]
    return {
        k: [min(p[k] for p in samples), max(p[k] for p in samples)] for k in samples[0]
    }


def thermal(rms, local_c=45, theta=60):
    """Solve the linear temperature-dependent driver loss screen analytically."""
    conduct = 1.26 * rms * rms / (1 + 0.005 * 45)
    if theta <= 0 or 0.005 * theta * conduct >= 1:
        raise ValueError("no stable physical solution")
    power = (0.14 + conduct * (1 + 0.005 * (local_c - 25))) / (
        1 - 0.005 * theta * conduct
    )
    return {"driver_w": power, "junction_c": local_c + theta * power}


def rail(rms, initial=12.6, rpm=0):
    """Energy balance for two motors switched off into two minimum-size capacitors."""
    capacitance = 2 * 100e-6 * 0.8
    magnetic = 2 * PHASE_L * 1.2 * rms * rms
    kinetic = 2 * 0.5 * 5.4e-6 * (rpm * pi / 30) ** 2
    return {
        "magnetic_mj": 1000 * magnetic,
        "rotor_mj": 1000 * kinetic,
        "unclamped_v": sqrt(initial**2 + 2 * (magnetic + kinetic) / capacitance),
    }


def tune_minimum(vs=12, ohm=PHASE_R):
    """StealthChop2 automatic tuning, factory TBL=10 and PWM_FREQ=01."""
    return 32 * 2 / 683 * vs / ohm


def simulate():
    point = stage()
    high = corners(True)["run_rms_a"][1]
    return {
        "nominal": point,
        "stealth_tune_nominal_a": tune_minimum(),
        "stealth_tune_high_supply_low_resistance_a": tune_minimum(12.6, 0.9 * PHASE_R),
        "room_sweep": corners(),
        "stress_sweep": corners(True),
        "reference_high_fault_a": stage(bottom=1e10)["run_rms_a"],
        "shunt_allowance_100c_w": 0.5 * (125 - 100) / (125 - 70),
        "driver_nominal": thermal(point["run_rms_a"]),
        "driver_hold": thermal(point["hold_rms_a"]),
        "driver_stress": thermal(high, local_c=60, theta=90),
        "stop_at_rest": rail(high),
        "stop_300rpm": rail(high, rpm=300),
    }


def verify():
    nominal = stage()
    assert isclose(stage(bias=1e20)["reference_v"], 5 * 5600 / 15600)
    assert 0.51 < nominal["run_rms_a"] < 0.52
    assert tune_minimum() < nominal["run_rms_a"] < tune_minimum(12.6, 0.9 * PHASE_R)
    assert isclose(nominal["peak_shunt_w"], nominal["peak_a"] ** 2 * R_SENSE)
    assert stage(bottom=3300)["run_rms_a"] < nominal["run_rms_a"]
    assert stage(shunt=0.2)["run_rms_a"] > nominal["run_rms_a"]
    for hot in (False, True):
        for k, (lo, hi) in corners(hot).items():
            assert lo <= nominal[k] <= hi
    assert isclose(thermal(1.0, 28, 30)["junction_c"], 70)
    assert rail(0)["unclamped_v"] == 12.6
    assert rail(0.5, rpm=300)["unclamped_v"] > rail(0.5)["unclamped_v"]


if __name__ == "__main__":
    verify()
    print(json.dumps(simulate(), indent=2))
