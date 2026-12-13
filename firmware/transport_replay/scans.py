"""Decode full-rate Pico pocket diagnostic snapshots. All values are observations."""

import itertools

from firmware.transport_control import COUNTERS, POCKET_SWITCHES, EdgeBounds
from firmware.transport_io import POCKET_EXPANDER, POCKET_GPIO, AngleCounter

LOW = (16, 17, 18, 19, 22, 27, 28)
HIGH = (14, 15)
DIRECT = sum(1 << i for i in LOW + HIGH + (10, 13))
PERIOD = 1800


def require(ok, message):
    if not ok:
        raise ValueError(message)


def integer(n, name, low=0, high=2**64 - 1):
    require(type(n) is int and low <= n <= high, "invalid " + name)
    return n


def vector(values, n, name):
    require(type(values) is list and len(values) == n, "invalid " + name)
    return values


class Decoder:
    def __init__(self, cfg):
        require(
            type(cfg) is dict
            and set(cfg)
            == {
                "empty",
                "single",
                "seat_active",
                "direction",
                "left_um",
                "right_um",
                "max_mm_s",
            },
            "expected calibrated pocket profile",
        )
        self.windows = []
        for key in ("empty", "single"):
            a, b = vector(cfg[key], 2, key)
            self.windows.append((integer(a, key, 1, 4094), integer(b, key, a, 4094)))
        a, b = sorted(self.windows)
        require(a[1] + 1 < b[0], "need ambiguous ADC guard band")
        self.signs = vector(cfg["direction"], 4, "direction")
        self.counters = [AngleCounter(v) for v in self.signs]
        self.seat = integer(cfg["seat_active"], "seat polarity", 0, 1)
        self.edges = EdgeBounds(
            tuple(cfg["left_um"]), tuple(cfg["right_um"]), max_mm_s=cfg["max_mm_s"]
        )
        require(self.edges.accepts(0), "insufficient registration margin")
        self.previous = None
        self.edges_us = {}
        self.sampled_at = {}
        self.origin = None
        self.max_gap = 0
        self.max_age = 0

    def decode(self, r):
        require(type(r) is dict, "expected USB object")
        require(r["fault"] == [], f"scanner {r['fault']}")
        require(r["ever"] == [] and r["halted"] is False, "latched diagnostic fault")
        for name in ("missed", "dropped", "axes_bad", "ever_axes", "bad"):
            require(integer(r[name], name) == 0, name + " nonzero")
        require(
            r["contacts_only"] is False
            and integer(r["period_us"], "period") == PERIOD
            and 380000 <= integer(r["hz"], "bus") <= 420000,
            "need full fast scans",
        )
        require(integer(r["epoch"], "epoch") == 1, "lost angle epoch")
        scan = integer(r["scans"], "scans", 2)
        gpio = integer(r["gpio"], "gpio")
        changed = integer(r["changed"], "changed")
        require((gpio | changed) & ~DIRECT == 0, "unexpected GPIO")
        require((gpio | changed) & (1 << 13) == 0, "ENABLE high or changed")
        stamp = integer(r["us"], "timestamp")
        start = integer(r["start_us"], "scan start", stamp, stamp + PERIOD)
        lag = integer(r["late_us"], "late_us", 0, PERIOD)
        due = start - lag
        require(0 <= stamp - due <= lag, "inconsistent acquisition slot")
        duration = integer(r["scan_us"], "scan_us", 1, PERIOD - lag)
        age = integer(r["age_us"], "age_us", start + duration - stamp, 100000)
        self.max_age = max(self.max_age, age)
        peak = integer(r["max_us"], "max_us", duration, PERIOD)
        max_gap = integer(r["max_gap_us"], "max_gap_us", 0, 2000)
        raw = r["frame"]
        require(type(raw) is dict, "missing sensor frame")
        contacts = integer(raw["contacts"], "contacts", 0, 0x3FFF)
        c_change = integer(raw["contacts_changed"], "contact changes", 0, 0x3FFF)
        frame = {
            name: bool(contacts & (1 << i))
            for i, name in enumerate(POCKET_EXPANDER)
            if name
        }
        for i in LOW + HIGH + (10,):
            frame[POCKET_GPIO[i]] = (gpio >> i) & 1 == (
                self.seat if i == 10 else int(i in HIGH)
            )
        require(set(frame) == set(POCKET_SWITCHES), "pocket mapping changed")
        require(
            frame["stop_ok"] and frame["drive_a_ok"] and frame["drive_b_ok"],
            "drive or stop fault",
        )
        for side in ("left", "right"):
            require(
                not frame["cam_" + side + "_locked"] or frame["grit_" + side + "_up"],
                side + " cam without raised arm",
            )
        for name in ("edge_left", "edge_right"):
            if frame[name]:
                self.edges_us.setdefault(name, stamp)
            else:
                self.edges_us.pop(name, None)
        adc = integer(r["adc"], "adc", 0, 4095)
        match = [i for i, (lo, hi) in enumerate(self.windows) if lo <= adc <= hi]
        require(len(match) == 1, "unclassified thickness or double")
        frame["thickness"] = match[0]
        counts = vector(raw["counts"], 4, "counts")
        times = [stamp]
        for i, head in enumerate(vector(raw["heads"], 4, "heads")):
            status, angle, offset = vector(head, 3, "head")
            integer(counts[i], "signed count", -(2**63), 2**63 - 1)
            times.append(start + integer(offset, "head offset", 1, duration))
            frame[COUNTERS[i]] = self.counters[i].sample(status, angle)
        times.append(start + integer(raw["contacts_us"], "contacts_us", 1, duration))
        require(
            all(a < b for a, b in itertools.pairwise(times))
            and times[-1] == start + duration,
            "sensor order or completion",
        )
        if self.previous is None:
            self.origin = times[-1]
            self.baseline = counts[:]
            require(
                (scan == 2 and max_gap == 0 and c_change == 0)
                or (scan > 2 and max_gap > 0),
                "impossible initial history",
            )
            require(
                all(abs(v) <= 8 * (scan - 2) for v in counts),
                "impossible initial counts",
            )
        else:
            old, old_due, old_gpio, old_contacts, old_times = self.previous
            require(
                scan == old + 1 and due == old_due + PERIOD, "missing or reordered scan"
            )
            gaps = [a - b for a, b in zip(times, old_times, strict=True)]
            require(
                1000 <= gaps[0] <= 2000
                and min(gaps) > 0
                and max(gaps) <= 2000
                and max(gaps[1:]) <= max_gap,
                "sensor gap",
            )
            require(r["hz"] == self.hz, "changed bus rate")
            require(
                peak == max(self.peak, duration)
                and max_gap == max(self.reported_gap, *gaps[1:]),
                "inconsistent diagnostic maxima",
            )
            require(stamp + age >= self.sent, "USB report clock reversed")
            self.max_gap = max(self.max_gap, max(gaps))
            require(
                changed == gpio ^ old_gpio and c_change == contacts ^ old_contacts,
                "hidden or missing transition",
            )
        # A mux selection and angle read use 90 SCL clocks per head.
        # Deselect plus the expander read need another 81. Allow 1 µs
        # quantisation at each difference, never a zero-cost bus transfer.
        for earlier, later, clocks in zip(
            [start, *times[1:-1]], times[1:], (90, 90, 90, 90, 81), strict=True
        ):
            require(
                (later - earlier + 1) * r["hz"] >= clocks * 1_000_000,
                "impossible bus interval",
            )
        for i, counter in enumerate(self.counters):
            require(
                counter.position == (counts[i] - self.baseline[i]) * self.signs[i],
                "signed count disagreement",
            )
        self.previous = scan, due, gpio, contacts, times
        self.sent = stamp + age
        self.hz = r["hz"]
        self.peak = peak
        self.reported_gap = max_gap
        self.sampled_at = {name: times[-1] for name in POCKET_SWITCHES}
        for i in LOW + HIGH + (10,):
            self.sampled_at[POCKET_GPIO[i]] = stamp
        # ADC conversion ends before I2C starts. The diagnostic records no
        # finer ADC timestamp, so use the start of the I2C scan.
        self.sampled_at["thickness"] = start
        return times[-1], frame
