"""Event-driven sheet transport in CAD coordinates. Offline and deterministic."""

import argparse
import itertools
import json
from copy import deepcopy
from dataclasses import asdict
from functools import lru_cache
from math import acos, cos, isfinite, pi, sin, sqrt

import feeder as f
import rig
import tray
from feed_physics import Stock, analyse, spans
from motion import PEN_Y

STROKE = 195
EDGE_HALF_SPAN = 120
EXIT_OFFSET = 6  # Spot on centreline, upstream of the 8 mm shaft.
FAULTS = (
    "failed-pickup",
    "double-feed",
    "gate-jam",
    "picker-index",
    "late-relay",
    "sensor",
    "skew",
    "relay-held",
    "slip",
    "tracking",
    "jam",
    "exit-sensor",
    "grit-held",
    "exit-held",
    "stuck-support",
    "no-drop",
    "timeout",
)


POCKET_FAULTS = tuple(k for k in FAULTS if k != "stuck-support") + (
    "missing-pocket",
    "blocked-pocket",
    "missed-mouth",
    "blocked-beam",
    "no-seat",
    "hung-page",
)


def faults(receiver):
    if receiver == "wings":
        return FAULTS
    if receiver == "pocket":
        return POCKET_FAULTS
    raise ValueError("unknown receiver")


@lru_cache(maxsize=64)
def pocket_tip(length, rigidity, curl, tilt):
    import basket

    x, z, _ = basket.drape(length, rigidity, curl, tilt)
    return float(basket.EXIT_Y - x[-1]), float(basket.MID - z[-1])


@lru_cache(maxsize=32)
def mouth(length, rigidity, curl, tilt):
    import fabric

    return fabric.capture(rigidity, curl, tilt, sag=0.45, length=length)


@lru_cache(maxsize=1)
def geometry():
    """Read roller and tray extrema from the generated solids once per process."""
    machine = rig.assembly()
    feed = f.feeder(transfer_up=False)
    closed = tray.tray()
    released = tray.tray(angle=90)

    def box(parts, name):
        return parts[name][0].val().BoundingBox()

    floor = closed["tray_floorR"][0]
    floor_z = (
        floor.intersect(rig.block(85, -150, 0, 25, 2, 80)).val().BoundingBox().zmax
    )
    if abs(floor_z - getattr(tray, "FLOOR_Z", floor_z)) > 0.0001:
        raise ValueError("tray floor and CAD support plane differ")
    rim = (
        floor.intersect(rig.block(100, -270, floor_z + 6, 1, 100, 1))
        .val()
        .BoundingBox()
        .ymax
    )
    outside = min(
        box(released, n).xmin for n in ("tray_wingR", "tray_pinR", "tray_idlerR")
    )
    pickup = box(feed, "pick_tyreR")
    radius = pickup.zlen / 2
    flat = pickup.ymax - f.ROLL_Y
    alpha = acos(flat / radius)
    exit_spot = tray.EXIT_Y + EXIT_OFFSET
    path = spans(Stock())
    register = path["grit"] + f.LENGTH - f.REGISTER_Y
    return {
        "stations_mm": path,
        "register_mm": register,
        "sensor_y": box(machine, "edge_sensor").center.y,
        "detector_y": exit_spot,
        "sensor_shaft_gap_mm": exit_spot - box(closed, "exit_shaft").ymax,
        "pickup_dead_mm": alpha * radius,
        "pickup_live_mm": (2 * pi - 2 * alpha) * radius,
        "relay_gap_mm": box(feed, "relay_tyreR").zmin - box(machine, "deck").zmax,
        "contact_spacing_mm": 2 * box(machine, "right_grit").center.x,
        "exit_raised_gap_mm": box(closed, "tray_driveR").zmin - f.NIP - f.PAPER,
        "rim_y": rim,
        "floor_z": floor_z,
        "open_width_mm": 2 * outside,
        "unsupported_width_mm": 2 * box(closed, "tray_wingR").xmin,
        "open_wing_stack_gap_mm": box(released, "tray_wingR").zmin
        - floor_z
        - f.SHEETS * f.PAPER,
        "initial_pen_margin_mm": PEN_Y - (f.REGISTER_Y - f.LENGTH),
        "final_pen_margin_mm": f.REGISTER_Y - STROKE - PEN_Y,
    }


def yz(s, stations):
    """Map a signed distance from stack foot onto the CAD reference path."""
    if s <= stations["turn_in"]:
        return f.STACK_FACE + f.PAPER / 2, f.STACK_Z - s
    if s <= stations["turn_out"]:
        a = (s - stations["turn_in"]) / f.RADIUS
        return f.BEND_Y + f.RADIUS * cos(a), f.BEND_Z - f.RADIUS * sin(a)
    dist = s - stations["turn_out"]
    points = [
        (f.BEND_Y, f.NIP),
        (f.TONGUE, f.NIP),
        (f.RAMP_REAR, f.DECK_Z),
        (f.RAMP_FRONT, f.DECK_Z),
        (f.FLAT_END, f.NIP),
    ]
    for (y, z), (yy, zz) in itertools.pairwise(points):
        length = ((yy - y) ** 2 + (zz - z) ** 2) ** 0.5
        if dist <= length:
            return y + (yy - y) * dist / length, z + (
                zz - z
            ) * dist / length + f.PAPER / 2
        dist -= length
    return stations["grit"] - s, f.NIP + f.PAPER / 2


class Hold(Exception):
    """No subsequent sheet can start after a missing confirmation."""


def stroke_time(distance, speed, acceleration):
    if distance >= speed**2 / acceleration:
        return distance / speed + speed / acceleration
    return 2 * sqrt(distance / acceleration)


class Sheet:
    def __init__(self, run, index, fault):
        self.run = run
        self.pocket = run["inputs"]["receiver"] == "pocket"
        self.seated = False
        stock = run["stock"]
        self.rigidity = stock["modulus_mpa"] * f.WIDTH * stock["thickness_mm"] ** 3 / 12
        self.number = index
        self.fault = fault
        self.geo = run["geometry"]
        self.p = run["inputs"]
        self.s = self.geo["stations_mm"]
        self.t = run["elapsed_s"]
        self.lead = 0.0
        self.dropped = 0.0
        self.slope = (0.6 if fault == "skew" else self.p["skew_mm"]) / (
            2 * EDGE_HALF_SPAN
        )
        self.speed = self.p["speed"]
        self.feed = 1 - self.p["feed_slip"]
        self.report = {"number": index, "completed": False}
        run["sheets"].append(self.report)

    def event(self, name, **details):
        y, z = yz(self.lead, self.s)
        rear, rz = yz(self.lead - f.LENGTH, self.s)
        if self.pocket and y < tray.EXIT_Y:
            y, z = pocket_tip(
                tray.EXIT_Y - y, self.rigidity, self.p["curl"], self.p["tilt"]
            )
            if name in ("drop beam broken", "drop beam clear"):
                # Reference pose only. Neither beam transition measures orientation.
                y = rear = -85.0
                z = self.geo["drop_beam_z"] - (
                    f.LENGTH if name == "drop beam clear" else 0
                )
                rz = z + f.LENGTH
            if self.seated:
                y = rear = -85
                z = self.geo["floor_z"]
                rz = z + f.LENGTH
        self.run["events"].append(
            dict(
                sheet=self.number,
                event=name,
                t_s=self.t,
                lead_y=y,
                lead_z=z - self.dropped,
                tail_y=rear,
                tail_z=rz - self.dropped,
                skew_mm=self.slope * self.geo["contact_spacing_mm"],
                **details,
            )
        )

    def wait(self, name, delay, missing=False):
        self.t += delay if not missing else max(1, delay * 2)
        if missing:
            raise Hold(name + " timeout")
        self.event(name)

    def advance_to(self, target):
        if target < self.lead - 1e-8:
            raise Hold("station passed before it could engage")
        remaining = self.run["elapsed_s"] + self.p["load_timeout_s"] - self.t
        interval = (target - self.lead) / (self.feed * self.speed)
        if interval > remaining:
            self.lead += max(0, remaining) * self.feed * self.speed
            self.t += max(0, remaining)
            raise Hold("load timeout")
        self.t += interval
        self.lead = target

    def pick(self):
        self.event("path clear")
        if self.pocket:
            self.wait("pocket fitted", 0.1, self.fault == "missing-pocket")
            self.wait("stack clear", 0.1, self.fault == "blocked-pocket")
        else:
            self.event("supports closed")
        failed = self.run["feed_limit"]
        if failed or self.fault == "gate-jam":
            raise Hold(failed or "rest_blocked")
        self.wait("picker touches", self.geo["pickup_dead_mm"] / self.speed)
        active = self.geo["pickup_live_mm"]
        if self.fault == "failed-pickup" or active * self.feed < self.s["pad"]:
            self.t += active / self.speed
            raise Hold("pad not reached")
        self.advance_to(self.s["pad"])
        self.event("separator engaged")
        self.advance_to((active + self.geo["pickup_dead_mm"]) * self.feed)
        if self.fault == "picker-index":
            raise Hold("picker did not park")
        self.event("picker parked")
        # The independent double-sheet station samples after the turn, before the relay.
        self.advance_to(self.s["turn_out"] + 20)
        if self.fault == "double-feed" or self.run["double_feed_possible"]:
            self.event("thickness check", sheets_seen=2)
            raise Hold("double sheet")
        self.event("single sheet")
        self.advance_to(self.s["relay"])
        self.event("relay entry")
        late = (
            f.LENGTH / (self.feed * self.speed)
            if self.fault == "late-relay"
            else self.p["relay_delay_s"]
        )
        remaining = self.s["pad"] + f.LENGTH - self.lead - late * self.feed * self.speed
        self.report["pad_overlap_mm"] = remaining
        if remaining <= 0:
            self.advance_to(self.s["pad"] + f.LENGTH)
            raise Hold("lost pad before relay")
        self.advance_to(self.lead + late * self.feed * self.speed)
        self.event("relay engaged")
        self.advance_to(self.s["pad"] + f.LENGTH)
        self.event("separator clear")

    def register(self):
        sensor = self.s["grit"] - self.geo["sensor_y"]
        delta = abs(EDGE_HALF_SPAN * self.slope)
        self.advance_to(sensor - delta)
        first = self.t
        self.event("first edge")
        if self.fault == "timeout":
            self.t = self.run["elapsed_s"] + self.p["load_timeout_s"]
            raise Hold("load timeout")
        if self.fault == "sensor":
            self.advance_to(self.s["grit"] - 1)
            raise Hold("missing second edge")
        self.advance_to(sensor + delta)
        difference = self.t - first
        self.event("both edges", crossing_dt_s=difference)
        if difference * self.speed > 0.2 + 1e-8:
            raise Hold("skew at registration")
        # Centre detection defines the start of the 22 mm offset. Check both
        # side beams while the sheet still moves. No instantaneous stop assumed.
        lag = self.p["latency_s"]
        known = max(delta, self.speed * self.feed * lag)
        if known >= self.geo["sensor_y"]:
            raise Hold("registration response missed nip")
        self.advance_to(sensor + known)
        self.event("register command")
        to_grit = (self.s["grit"] - self.lead) / self.feed
        if to_grit > self.geo["register_mm"] - sensor:
            raise Hold("registration move ends before grit")
        self.advance_to(self.s["grit"])
        self.report["grit_overlap_mm"] = self.s["relay"] + f.LENGTH - self.lead
        if self.report["grit_overlap_mm"] <= 0:
            raise Hold("lost relay before grit")
        self.event("grit engaged")
        self.grit(self.geo["register_mm"] - sensor - to_grit, ramp=False)
        self.report["driven_overlap_mm"] = self.lead - self.s["grit"]
        self.wait("relay raised", 0.5, self.fault == "relay-held")
        self.report["origin_error_mm"] = self.lead - self.geo["register_mm"]
        if abs(self.report["origin_error_mm"]) > 0.5:
            raise Hold("registration error")
        if self.t - self.run["elapsed_s"] > self.p["load_timeout_s"]:
            raise Hold("load timeout")
        self.event("registered")

    def grit(self, distance, ramp=True):
        if distance < 0:
            loss = self.p["grit_slip"] + self.p["reverse_slip"]
        else:
            loss = self.p["grit_slip"] + (0.01 if self.fault == "slip" and ramp else 0)
        differential = self.p["diameter_difference_mm"] + (
            0.025 if self.fault == "tracking" else 0
        )
        delivered = distance * (1 - loss)
        diff = delivered * differential / rig.GRIT_OD
        self.slope += diff / self.geo["contact_spacing_mm"]
        self.lead += delivered + diff / 2
        self.t += (
            stroke_time(abs(distance), self.speed, 200)
            if ramp
            else distance / self.speed
        )
        offset = self.slope * rig.TRACK
        if abs(offset * 2) > 0.2 + 1e-8:
            raise Hold("grit differential exceeds 0.2 mm")
        if self.lead - f.LENGTH + abs(offset) >= self.s["grit"]:
            raise Hold("trailing edge left grit")
        if self.lead - abs(offset) < self.s["grit"]:
            raise Hold("leading edge left grit")
        return delivered + diff / 2

    def draw(self):
        origin = self.lead
        for i in range(self.p["cycles"]):
            distance = self.grit(STROKE)
            self.event("turnaround", cycle=i + 1)
            if abs(distance - STROKE) > 0.2:
                raise Hold("scale error")
            self.grit(-STROKE)
            error = self.lead - origin
            self.event("return", cycle=i + 1, error_mm=error)
            if abs(error) > 0.2:
                raise Hold("return drift")
        self.report["return_error_mm"] = error
        self.wait("dry complete", self.p["dry_s"])

    def eject(self):
        # Re-arm the exit detector after the final return. Its transitions
        # during ordinary plotting cannot confirm ejection.
        spot = self.s["grit"] - self.geo["detector_y"]
        if self.lead >= spot:
            raise Hold("exit not clear at park")
        self.grit(STROKE)
        if not self.lead - f.LENGTH < spot < self.lead or self.fault == "exit-sensor":
            raise Hold("exit did not become occupied")
        self.event("exit occupied")
        # Refuse the exchange if either pair of tyres has lost the sheet.
        half_skew = abs(self.slope) * f.WIDTH / 2
        if (
            self.lead - half_skew < self.s["grit"] - tray.EXIT_Y
            or self.lead - f.LENGTH + half_skew > self.s["grit"]
        ):
            raise Hold("incomplete grit to exit overlap")
        self.wait("exit engaged", 0.6)
        self.wait("grit raised", 1.0, self.fault == "grit-held")
        stop = self.s["grit"] - tray.EXIT_Y + f.LENGTH
        remaining = spot + f.LENGTH - self.lead
        if self.fault == "jam" or remaining <= 0:
            self.t += 5
            raise Hold("exit clear timeout")
        self.t += remaining / (self.speed * self.feed)
        self.lead = spot + f.LENGTH
        self.event("exit clear")
        # The last nip cannot impart displacement beyond its centreline.
        command = self.p["runout_mm"]
        self.t += command / self.speed
        self.lead = min(stop, self.lead + command * self.feed)
        rear = self.s["grit"] - self.lead + f.LENGTH
        self.report["tail_y"] = rear
        if self.pocket:
            self.pocket_drop(rear)
            return
        self.report["rim_margin_mm"] = (
            rear - f.LENGTH - self.geo["rim_y"] - abs(self.slope) * f.WIDTH / 2
        )
        if self.report["rim_margin_mm"] <= 0 or rear > self.geo["detector_y"] + 1e-8:
            raise Hold("sheet outside receiver")
        self.wait("exit raised", 0.6, self.fault == "exit-held")
        self.report["release_residual_mm"] = max(0, rear - tray.EXIT_Y)
        self.report["guaranteed_throw_mm"] = 0.0
        if self.geo["open_width_mm"] <= f.WIDTH + 2 * abs(self.slope) * f.LENGTH:
            raise Hold("insufficient wing clearance")
        self.wait("wings open", 0.4, self.fault == "stuck-support")
        fall = (
            f.NIP
            - self.geo["floor_z"]
            - (self.number - 1) * self.run["stock"]["thickness_mm"]
        )
        if fall <= 0:
            raise Hold("stack touches transport")
        self.report["minimum_free_fall_s"] = sqrt(2 * fall / 9810)
        if self.fault != "no-drop":
            self.dropped = fall
        self.wait(
            "drop confirmed",
            self.report["minimum_free_fall_s"] + 0.5,
            self.fault == "no-drop",
        )
        self.wait("wings closed", 0.4)
        self.report["completed"] = True

    def pocket_drop(self, rear):
        residual = max(0, rear - tray.EXIT_Y)
        length = f.LENGTH - residual
        self.report["release_residual_mm"] = residual
        self.report["guaranteed_throw_mm"] = 0.0
        if self.geo["open_width_mm"] <= f.WIDTH + 2 * abs(self.slope) * f.LENGTH:
            raise Hold("insufficient pocket width")
        hit, depth, room = mouth(length, self.rigidity, self.p["curl"], self.p["tilt"])
        self.report.update(insertion_mm=depth, wall_clearance_mm=room)
        if not hit or self.fault == "missed-mouth":
            raise Hold("sheet misses pocket")
        self.wait("exit raised", 0.6, self.fault == "exit-held")
        # Synthetic pulse times for a vertical sheet translating under gravity.
        # A real pulse can overlap the lift, and must be latched before sampling.
        beam = self.geo["drop_beam_z"]
        top = f.NIP + f.PAPER / 2
        start = sqrt(2 * (top - f.LENGTH - beam) / 9810)
        clear = sqrt(2 * (top - beam) / 9810)
        floor = sqrt(2 * (top - f.LENGTH - self.geo["floor_z"]) / 9810)
        self.report["ideal_vertical_fall_s"] = floor
        self.wait("drop beam broken", start, self.fault == "no-drop")
        self.wait("drop beam clear", clear - start, self.fault == "blocked-beam")
        self.seated = self.fault != "no-seat"
        self.wait("sheet seated", floor - clear + 0.5, not self.seated)
        self.wait("pocket ready", 0.15, self.fault == "hung-page")
        self.report["completed"] = True


def simulate(
    sheets=10,
    *,
    fault=None,
    fault_sheet=1,
    speed=20.0,
    feed_slip=0.0,
    grit_slip=0.0,
    reverse_slip=0.0,
    diameter_difference_mm=0.0,
    skew_mm=0.0,
    latency_s=0.005,
    relay_delay_s=0.5,
    load_timeout_s=25.0,
    runout_mm=5.5,
    dry_s=15.0,
    cycles=1,
    stock=None,
    ring_picker=False,
    receiver="wings",
    curl=0.0,
    tilt=0.0,
):
    """Simulate full-stroke reversals for one to ten A4 pages. Never send motion."""
    values = locals().copy()
    del values["stock"]
    allowed = faults(receiver)
    if fault is not None and fault not in allowed:
        raise ValueError("unknown fault")
    if not all(type(n) is int for n in (sheets, fault_sheet, cycles)) or not (
        1 <= fault_sheet <= sheets <= f.SHEETS and 1 <= cycles <= 200
    ):
        raise ValueError("check counts: 1..10 sheets and 1..200 cycles")
    for k, v in values.items():
        if k not in ("fault", "receiver") and (
            not isfinite(v)
            or v < 0
            and k not in ("skew_mm", "diameter_difference_mm", "curl", "tilt")
        ):
            raise ValueError(f"invalid {k}")
    if (
        not 0 < speed <= 40
        or feed_slip >= 1
        or grit_slip + reverse_slip >= 1
        or abs(diameter_difference_mm) >= rig.GRIT_OD
        or abs(skew_mm) > 10
        or abs(curl) > 0.002
        or abs(tilt) > 0.09
        or (receiver == "wings" and (curl or tilt))
    ):
        raise ValueError("speed, slip or skew outside simulation range")
    stock = stock or Stock()
    if abs(stock.radius_mm - f.RADIUS) > 1e-6 or stock.width_mm != f.WIDTH:
        raise ValueError("use CAD bend radius and width for transport")
    physics = analyse(stock, speed)
    result = {
        "ok": False,
        "completed": 0,
        "fault": None,
        "elapsed_s": 0.0,
        "inputs": values,
        "geometry": deepcopy(geometry()),
        "feed_limit": physics["first_limit"],
        "stock": asdict(stock),
        "double_feed_possible": physics["double_feed_possible"],
        "feed_warnings": physics["warnings"],
        "events": [],
        "sheets": [],
    }
    geo = result["geometry"]
    if receiver == "pocket":
        import basket

        for key in ("open_wing_stack_gap_mm", "rim_y", "unsupported_width_mm"):
            del geo[key]
        if stock.gsm != 80:
            raise ValueError(
                "pocket drape currently calibrated for the 80 gsm model only"
            )
        geo.update(
            open_width_mm=basket.CLEAR - 5,
            floor_z=basket.FLOOR,
            drop_beam_z=-166,
            stack_gap_mm=basket.clearance(f.LENGTH),
        )
        if not (
            basket.FLOOR + f.LENGTH + 8 < geo["drop_beam_z"] < basket.MID - f.LENGTH - 4
        ):
            raise ValueError("drop beam cannot isolate a released page")
    if ring_picker:
        from treads import fit

        geo["pickup_live_mm"] = fit()["full_radius_feed_mm"]
        geo["pickup_dead_mm"] = pi * f.TYRE_RADIUS - geo["pickup_live_mm"] / 2
    if (
        min(
            geo["sensor_shaft_gap_mm"],
            geo["stack_gap_mm" if receiver == "pocket" else "open_wing_stack_gap_mm"],
            geo["exit_raised_gap_mm"],
            geo["initial_pen_margin_mm"],
            geo["final_pen_margin_mm"],
        )
        <= 0
        or abs(geo["relay_gap_mm"] - f.PAPER) > 0.0001
    ):
        raise ValueError("CAD detector, transfer gap or print margins invalid")
    for index in range(1, sheets + 1):
        page = Sheet(result, index, fault if index == fault_sheet else None)
        try:
            page.pick()
            page.register()
            page.draw()
            page.eject()
        except Hold as exc:
            page.event("hold", reason=str(exc))
            result["fault"] = str(exc)
            break
        else:
            result["completed"] += 1
        finally:
            result["elapsed_s"] = page.t
    result["ok"] = result["completed"] == sheets
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ring-picker", action="store_true")
    parser.add_argument("--sheets", type=int, default=10)
    parser.add_argument("--receiver", choices=("wings", "pocket"), default="wings")
    parser.add_argument("--fault", choices=sorted(set(FAULTS + POCKET_FAULTS)))
    parser.add_argument("--fault-sheet", type=int, default=1)
    parser.add_argument("--cycles", type=int, default=1)
    for name, value in {
        "speed": 20.0,
        "curl": 0.0,
        "tilt": 0.0,
        "feed_slip": 0.0,
        "grit_slip": 0.0,
        "reverse_slip": 0.0,
        "diameter_difference_mm": 0.0,
        "skew_mm": 0.0,
        "latency_s": 0.005,
        "relay_delay_s": 0.5,
        "load_timeout_s": 25.0,
        "runout_mm": 5.5,
        "dry_s": 15.0,
    }.items():
        parser.add_argument("--" + name.replace("_", "-"), type=float, default=value)
    try:
        report = simulate(**vars(parser.parse_args()))
        print(json.dumps(report, indent=2, allow_nan=False))
        return 0 if report["ok"] else 1
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
