"""Offline acquisition and cable budget. Run with Python 3, no hardware access.

Transport A1 J5 -> mux A1 J1, then J2..J5 -> four angle A1 boards. Use Pico W
I2C0, GP20 SDA (physical 26), GP21 SCL (27), 3.3 V. GP1/3/5/7 aren't wired
to encoder pulses. J7 takes GP10 data and GP11 clock for the separate seat
adapter. Do not block waiting for it. The TCA9535 at 0x20 shares the upstream
bus. Its INT and the TCA9548A reset are not routed to the Pico. Poll every
scan and reserve an independent actuator inhibit. A stuck downstream line
can also prevent deselection and reading STOP_OK. Stop before any recovery.

A C adapter should use i2c_write_blocking_until and i2c_read_blocking_until
with one absolute deadline per scan, nostop only between pointer and data.
Check byte counts, mux mask, magnet and monotonic acquisition times. Poll
in fixed order at a timer deadline, do not sleep for a full period AFTER
scanning. Timestamp the two GP16/17 beams together on hardware. Schedule
USB, GC, seat and motor supervision outside the acquisition critical path.
A readback confirms a switch mask, not a moving magnet or a moving sheet.
Profile the worst scan on the board under load before enabling any motors.
Disable software pull-ups. One 2k2 on each line before the mux and one 2k2
on the selected branch are enough. Additional breakout pulls could overload
the bus. R9 (4k7 RESET) is not a bus pull. Compare 300 ns Fast-mode versus
the 120 ns edge in the AS5600 1 MHz table separately. The 400 mm trial uses
150 mm common and 250 mm on one selected branch. Measure every branch, both
directions, at the receiving end. The estimate does not include probe loading.
This file simulates the proposed transactions. It does not implement a driver.

References:
https://www.ti.com/lit/ds/symlink/tca9548a.pdf pp. 6–7, 17, 21
https://www.ti.com/lit/ds/symlink/tca9535.pdf pp. 20–22
https://www.ti.com/lit/an/slva689/slva689.pdf eq. 5
https://cdn-learn.adafruit.com/assets/assets/000/138/130/original/Magnetic_Rotary_Position_Sensor_AS5600_Datasheet.pdf pp. 10–13, 18, 29
https://www.raspberrypi.com/documentation/pico-sdk/hardware.html#hardware_i2c
"""

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from firmware.transport_control import COUNTERS, MAX_GAP, MOTORS
from firmware.transport_io import POCKET_EXPANDER, AngleCounter

MUX, SENSOR, EXPANDER = 0x70, 0x36, 0x20
TICK_US = MAX_GAP * 1000
CHANNELS = ("picker", "separator", "relay", "exit")
GPIO = {
    0: "picker",
    2: "separator",
    4: "relay",
    6: "exit",
    8: "relay_lift",
    9: "exit_lift",
    10: "seat_dt",
    11: "seat_clk",
    12: "grit_cam",
    13: "bridge_enable",
    14: "drive_a_ok",
    15: "drive_b_ok",
    16: "edge_left",
    17: "edge_right",
    18: "exit_beam",
    19: "drop",
    20: "sda",
    21: "scl",
    22: "index",
    26: "thickness",
    27: "pad",
    28: "at_relay",
}


@dataclass(frozen=True)
class Transfer:
    """One STOP-terminated transfer. A pointer + read uses repeated START."""

    name: str
    address: int
    write: bytes = b""
    read: int = 0

    @property
    def phases(self):
        return int(bool(self.write)) + int(bool(self.read))

    @property
    def clocks(self):
        return 9 * (self.phases + len(self.write) + self.read)


def plan(verify=True):
    if CHANNELS != MOTORS:
        raise ValueError("shaft assignment differs from controller")
    for i, name in enumerate(CHANNELS + ("off",)):
        mask = 0 if name == "off" else 1 << i
        yield Transfer("select_" + name, MUX, bytes([mask]))
        if verify:
            yield Transfer("verify_" + name, MUX, read=1)
        if mask:
            yield Transfer(name, SENSOR, b"\x0b", 3)
    yield Transfer("contacts", EXPANDER, b"\x00", 2)


def timing(
    hz=400000,
    *,
    verify=True,
    period_us=1800,
    call_us=15,
    work_us=200,
    delay_us=0,
    speed=20,
    filter_us=2200,
):
    """Provisional software allowances. Delay is aggregate extra time per scan.

    Clock arithmetic excludes START, restart and STOP. Add separate setup,
    hold and bus-free allowances, conservatively charging them outside SCL
    periods. Replace costs with logic-analyser measurements, including IRQs.
    """
    if not (0 < hz <= 400000 and 1000 <= period_us <= TICK_US) or not all(
        math.isfinite(v) and v >= 0
        for v in (call_us, work_us, delay_us, speed, filter_us)
    ):
        raise ValueError("invalid bus speed, period or cost")
    # TCA9548A timing requirements. Start hold, restart setup, stop setup, idle.
    hold, setup, stop, free = (4, 4.7, 4, 4.7) if hz <= 100000 else (0.6, 0.6, 0.6, 1.3)
    us = 0
    clocks = phases = 0
    finish = {}
    for tr in plan(verify):
        clocks += tr.clocks
        phases += tr.phases
        us += (
            tr.clocks * 1e6 / hz
            + tr.phases * (call_us + hold)
            + (tr.phases - 1) * setup
            + stop
            + free
        )
        if tr.address == SENSOR:
            finish[tr.name] = us
    total = us + work_us + delay_us
    skew = max(finish.values()) - min(finish.values())
    # Worst alignment of a continuously sampled quantity with a poll. The
    # earliest read waits for the other axes and the rest of the control tick.
    # A failed schedule cannot sample faster than the full loop runtime.
    interval = max(total, period_us)
    age = interval + filter_us + total - min(finish.values())
    return {
        "hz": hz,
        "clocks": clocks,
        "calls": phases,
        "clock_only_us": clocks * 1e6 / hz,
        "encoder_finish_us": finish,
        "axis_skew_us": skew,
        "scan_us": total,
        "period_us": period_us,
        "spare_us": period_us - total,
        "max_mean_call_us": call_us + (period_us - total) / phases,
        "max_positive_interval_jitter_us": TICK_US - period_us,
        "meets_period": total <= period_us,
        "fits_controller_ceiling": total <= TICK_US,
        "sample_delay_distance_mm": age * speed / 1e6,
        "exit_counts_per_scan": interval * speed * 4096 / (1e6 * math.pi * 16),
    }


def wiring(
    trunk_m=0.15,
    branch_m=0.25,
    *,
    pf_m=100,
    hz=400000,
    root_pf=55,
    leaf_pf=25,
    upstream=2200,
    downstream=2200,
):
    """Approximate a single selected bus. The three inactive cables are isolated.

    Per line, assume 28 pF switch input + 8 pF expander + 19 pF board/Pico,
    7.5 pF switched port + 10 pF encoder + 7.5 pF board. Cable capacitance is
    an example, not a JST rating. Use measured values with fixture capacitance.
    Model the parallel pulls and charge the switch's 30 ohm on-resistance as
    a series allowance. The pass gate is nonlinear, so scope both ends.
    """
    if (
        not 0 < hz <= 400000
        or not all(
            math.isfinite(x) and x > 0
            for x in (pf_m, root_pf, leaf_pf, upstream, downstream)
        )
        or not all(math.isfinite(x) and x >= 0 for x in (trunk_m, branch_m))
    ):
        raise ValueError("invalid bus parameters")
    limit = 1000 if hz <= 100000 else 300
    root = root_pf + trunk_m * pf_m
    leaf = leaf_pf + branch_m * pf_m
    pull = 1 / (1 / upstream + 1 / downstream)
    selected = pull + 30

    def rise(r, pf):
        return 0.8473 * r * pf / 1000

    def max_c(r, ns):
        return min(400, ns * 1000 / (0.8473 * r))

    def length(r, ns, pf):
        # None means the fixed load already violates the selected limit.
        room = max_c(r, ns) - pf
        return room / pf_m if room >= 0 else None

    sink_ma = (3.3 - 0.4) * 1000 / pull
    valid = (
        root <= max_c(upstream, limit)
        and root + leaf <= max_c(selected, limit)
        and leaf <= max_c(downstream, limit)
        and sink_ma <= 3
    )
    return {
        "hz": hz,
        "trunk_m": trunk_m,
        "upstream_ohm": upstream,
        "downstream_ohm": downstream,
        "branch_m": branch_m,
        "selected_pf": root + leaf,
        "selected_pull_ohm": pull,
        "sink_at_vol_ma": sink_ma,
        "sink_3v6_low_1pct_ma": (3.6 - 0.4) * 1000 / (pull * 0.99),
        "selected_high_1pct_ns": rise(pull * 1.01 + 30, root + leaf),
        "selected_room_high_1pct_pf": max_c(pull * 1.01 + 30, 120) - root - leaf,
        "max_combined_high_1pct_m_120ns": length(
            pull * 1.01 + 30, 120, root_pf + leaf_pf
        ),
        "isolated_trunk_rise_ns": rise(upstream, root),
        "isolated_leaf_rise_ns": rise(downstream, leaf),
        "selected_rise_ns": rise(selected, root + leaf),
        "max_trunk_m_when_isolated": length(upstream, limit, root_pf),
        "max_branch_m_when_selected": length(selected, limit, root + leaf_pf),
        "max_branch_m_when_isolated": length(downstream, limit, leaf_pf),
        "max_branch_m_selected_120ns": length(selected, 120, root + leaf_pf),
        "mode_rise_cap_sink_ok": valid,
        "selected_as5600_120ns_ok": rise(selected, root + leaf) <= 120,
    }


class Replay:
    """Check an offline bus trace, returning only complete, fresh partial frames.

    Every operation is (actual Transfer, bytes received, absolute end time us).
    A short write or NACK must be represented by a missing/failed operation.
    Fresh bus reads cannot prove that the sensor updates internally. Keep the
    controller's independent speed, index, heartbeat and paper checks.
    """

    def __init__(self, signs):
        if len(signs) != 4:
            raise ValueError("need four measured signs")
        self.counters = [AngleCounter(sign) for sign in signs]
        self.done = None
        self.last = {}
        self.failed = False

    def frame(self, start_us, trace):
        if self.failed:
            raise ValueError("latched acquisition fault")
        self.failed = True
        if (
            type(start_us) is not int
            or start_us < 0
            or (self.done is not None and start_us < self.done)
        ):
            raise ValueError("overlapping scans")
        previous = start_us
        mask = None
        results = {}
        for expected, record in zip(plan(), trace, strict=True):
            tr, data, stamp = record
            if (
                tr != expected
                or type(data) is not bytes
                or len(data) != tr.read
                or type(stamp) is not int
                or not previous < stamp <= start_us + TICK_US
            ):
                raise ValueError("bad transfer or timeout")
            previous = stamp
            if tr.read:
                if not 0 < stamp - self.last.get(tr.name, start_us) <= TICK_US:
                    raise ValueError("stale read")
                self.last[tr.name] = stamp
            if tr.address == MUX:
                if tr.write:
                    mask = tr.write
                elif data != mask:
                    raise ValueError("wrong mux mask")
            elif tr.address == SENSOR:
                i = CHANNELS.index(tr.name)
                status, high, low = data
                if high > 15:
                    raise ValueError("bad raw angle")
                results[COUNTERS[i]] = self.counters[i].sample(
                    status, (high << 8) | low
                )
            else:
                word = int.from_bytes(data, "little")
                # Normally open, pulled up. STOP_OK requires a closed healthy
                # loop to ground. Confirm external module polarities at assembly.
                results.update(
                    {
                        key: not bool(word & (1 << i))
                        for i, key in enumerate(POCKET_EXPANDER)
                        if key
                    }
                )
                if not results["stop_ok"]:
                    raise ValueError("open stop loop")
        self.done = previous
        self.failed = False
        return results


if __name__ == "__main__":
    print(
        json.dumps(
            {
                "gpio": GPIO,
                "channels": CHANNELS,
                "timing": [
                    timing(),
                    timing(100000),
                    timing(verify=False),
                    timing(call_us=40),
                ],
                "wiring": [
                    wiring(),
                    wiring(hz=100000),
                    wiring(branch_m=1.8),
                    wiring(downstream=4700),
                ],
            },
            indent=2,
        )
    )
