"""Offline transport logic. Integer clocks and normalised samples only.

No I/O, threads, sleeps, automatic startup or recovery. A request describes a
desired state in a model. It must never be connected directly to a driver.
"""

MOTORS = ("picker", "separator", "relay", "exit")
COUNTERS = tuple(m + "_count" for m in MOTORS)
WING_PAIRS = (("left_open", "left_closed"), ("right_open", "right_closed"))
PAIRS = (
    (
        ("relay_up", "relay_down"),
        ("exit_up", "exit_down"),
    )
    + WING_PAIRS
    + (
        ("grit_left_up", "grit_left_down"),
        ("grit_right_up", "grit_right_down"),
    )
)
SWITCHES = (
    "stock",
    "index",
    "pad",
    "at_relay",
    "edge_left",
    "edge_right",
    "exit_beam",
    "drop",
    "drive_a_ok",
    "drive_b_ok",
    "stop_ok",
) + tuple(name for pair in PAIRS for name in pair)
BASE_HIGH = (
    "index",
    "relay_up",
    "exit_up",
    "left_closed",
    "right_closed",
    "grit_left_down",
    "grit_right_down",
    "drive_a_ok",
    "drive_b_ok",
    "stop_ok",
)

POCKET_PAIRS = tuple(pair for pair in PAIRS if pair not in WING_PAIRS)
WING_CONTACTS = tuple(name for pair in WING_PAIRS for name in pair)
POCKET_SWITCHES = tuple(k for k in SWITCHES if k not in WING_CONTACTS) + (
    "pocket_fitted",
    "stack_clear",
    "seat",
    "cam_left_locked",
    "cam_right_locked",
)
POCKET_HIGH = tuple(k for k in BASE_HIGH if k not in WING_CONTACTS) + (
    "pocket_fitted",
    "stack_clear",
)

DEBOUNCE = 4
MAX_GAP = 2
HEARTBEAT = 250
SKEW_WINDOW = 8  # +2 ms sampling uncertainty at 20 mm/s = 0.20 mm
PULSES_PER_REV = 256
REGISTER = 89  # 21.84 mm on a 20 mm tyre, plus sensing and stopping delay
RUNOUT = 28  # nominal 16 mm exit tyre, 5.50 mm
# A non-zero request calls for forward travel at a nominal tread speed.
DRIVES = {
    "unindex": ("picker", "separator"),
    "pad": ("picker", "separator"),
    "index": ("picker", "separator"),
    "single": ("separator",),
    "transfer": ("separator",),
    "lower_relay": ("separator", "relay"),
    "pad_clear": ("separator", "relay"),
    "edges": ("relay",),
    "register": ("relay",),
    "outfeed": ("exit",),
    "runout": ("exit",),
}
# Minimum throw budgets in addition to stable end switch checks. These do not
# imply that an actuator of adequate torque or range has been selected.
MINIMUM = {
    "lower_relay": 500,
    "raise_relay": 500,
    "lower_exit": 600,
    "raise_exit": 600,
    "load_release": 1000,
    "load_grip": 1000,
    "release": 1000,
    "grip": 1000,
}
# Per-step deadlines are trial settings. No sensor can be replaced by a timeout.
DEADLINES = {
    "prepare": 6000,
    "support": 100,
    "load_release": 1800,
    "unindex": 900,
    "pad": 2000,
    "index": 3100,
    "single": 3800,
    "transfer": 3400,
    "lower_relay": 1100,
    "pad_clear": 4800,
    "edges": 4000,
    "register": 1800,
    "load_grip": 1800,
    "raise_relay": 1100,
    "datum": 40000,
    "eject": 11500,
    "lower_exit": 1200,
    "release": 1800,
    "outfeed": 4200,
    "runout": 500,
    "raise_exit": 1200,
    "open": 1000,
    "fall": 1000,
    "land": 1000,
    "settle": 1000,
    "close": 1000,
    "grip": 1800,
    "repark": 8000,
}
# Request -> required acknowledgement. Each has a new in-memory ticket.
REPLIES = {
    "prepare": "idle_centred_pen_up",
    "datum": "registered_pen_up",
    "plot": "idle_pen_up_parked",
    "eject": "idle_centred_pen_up_y195",
    "repark": "idle_pen_up_parked",
}
RELAY_DOWN = ("lower_relay", "pad_clear", "edges", "register", "load_grip")
EXIT_DOWN = ("lower_exit", "release", "outfeed", "runout")
GRIT_UP = (
    "load_release",
    "unindex",
    "pad",
    "index",
    "single",
    "transfer",
    "lower_relay",
    "pad_clear",
    "edges",
    "register",
    "release",
    "outfeed",
    "runout",
    "raise_exit",
    "open",
    "fall",
    "land",
    "settle",
    "close",
)
WINGS_OPEN = ("open", "fall", "land", "settle")


class EdgeBounds:
    """Limits for one qualified paper and speed. All distances in micrometres.

    The offset on each side is signed paper advance beyond its detector
    centre when the raw signal changes. Include alignment, sensor delay and
    measurement uncertainty. No minimum feed speed is assumed.
    """

    def __init__(self, left, right, *, max_mm_s):
        for pair in (left, right):
            if (
                type(pair) is not tuple
                or len(pair) != 2
                or any(type(v) is not int for v in pair)
                or pair[0] > pair[1]
            ):
                raise ValueError("expected ordered integer edge offsets in um")
        if type(max_mm_s) is not int or max_mm_s <= 0:
            raise ValueError("expected positive integer speed ceiling")
        self.left, self.right = left, right
        self.speed = max_mm_s

    def skew_um(self, difference_ms):
        """Bound right lag using asynchronous crossing within each scan."""
        lo = min(0, difference_ms - MAX_GAP) * self.speed
        hi = max(0, difference_ms + MAX_GAP) * self.speed
        return (lo + self.left[0] - self.right[1], hi + self.left[1] - self.right[0])

    def accepts(self, difference_ms):
        # A separate conservative offset screen protects the fixed 89-count
        # advance against a common early/late trigger. Measure final stop too.
        return (
            max(map(abs, self.left + self.right)) <= 50
            and max(map(abs, self.skew_um(difference_ms))) <= 200
        )


class Transport:
    """Call tick with a complete frame every 1–2 ms, including while disarmed.

    The default clock is integer milliseconds. With ticks_per_ms=1000 pass
    integer microseconds to tick/start/reset. Duration arguments stay in ms.
    """

    def __init__(
        self, counts_per_rev=256, *, receiver="wings", edge_bounds=None, ticks_per_ms=1
    ):
        if type(ticks_per_ms) is not int or ticks_per_ms not in (1, 1000):
            raise ValueError("expected millisecond or microsecond clock")
        self.ticks_per_ms = ticks_per_ms
        self.observed = {}
        self.rest_since = None
        self.rest_counts = {}

        if edge_bounds is not None and type(edge_bounds) is not EdgeBounds:
            raise ValueError("expected EdgeBounds")
        self.edge_bounds = edge_bounds
        if receiver not in ("wings", "pocket"):
            raise ValueError("unknown receiver")
        self.receiver = receiver
        self.pocket = receiver == "pocket"
        self.switches = POCKET_SWITCHES if self.pocket else SWITCHES
        self.high = POCKET_HIGH if self.pocket else BASE_HIGH
        self.pairs = POCKET_PAIRS if self.pocket else PAIRS
        if type(counts_per_rev) is not int or counts_per_rev not in (256, 4096):
            raise ValueError("expected 256 pulse or 4096 angle counts per turn")
        self.scale = counts_per_rev // PULSES_PER_REV
        self.state = "disarmed"
        self.fault = None
        self.confirmation = None
        self.request = None
        self.completed = 0
        self.serial = 0
        self.last = None
        self.beat = -1
        self.beat_at = None
        self.raw = {}
        self.changed = {}
        self.counts = {}
        self.running = {}

    @property
    def active(self):
        return self.state not in ("disarmed", "held")

    def intents(self):
        """No requests at boot, after completion or while held. No PWM values."""
        if not self.active or self.state == "prepare":
            return {}
        s = self.state
        result = {
            "forward": DRIVES.get(s, ()),
            "relay": "down" if s in RELAY_DOWN else "up",
            "exit": "down" if s in EXIT_DOWN else "up",
            "grit": "up" if s in GRIT_UP else "down",
        }
        if not self.pocket:
            result["wings"] = "open" if s in WINGS_OPEN else "closed"
        return result

    def _stable(self, key, value=True):
        return (
            self.raw.get(key) == value
            and self.observed[key] - self.changed[key] >= DEBOUNCE * self.ticks_per_ms
        )

    def _grit_ready(self, lifted):
        for side in ("left", "right"):
            if not self._stable("grit_" + side + ("_up" if lifted else "_down")):
                return False
            if self.pocket and not self._stable("cam_" + side + "_locked", lifted):
                return False
        return True

    def _base(self):
        return (
            self.rest_since is not None
            and self.last - self.rest_since >= DEBOUNCE * self.ticks_per_ms
            and self._stable("thickness", 0)
            and all(
                self._stable(k, k in self.high) for k in self.switches if k != "stock"
            )
        )

    def start(self, now, *, path_clear, tray_free, dry_ms, plot_ms):
        if (
            type(now) is not int
            or self.state != "disarmed"
            or self.last != now
            or self.beat_at is None
        ):
            raise RuntimeError("fresh disarmed scan required")
        if now - self.beat_at > HEARTBEAT * self.ticks_per_ms or not self._base():
            raise RuntimeError("heartbeat or rest positions missing")
        if path_clear is not True or tray_free is not True or not self._stable("stock"):
            raise RuntimeError("clear path, stock and tray space required")
        if not all(type(n) is int and n >= 0 for n in (dry_ms, plot_ms)):
            raise ValueError("expected integer millisecond budgets")
        self.dry_ms = dry_ms
        self.plot_ms = plot_ms
        self.confirmation = None
        self._enter("prepare")

    def reset(self, now, *, path_clear, pen_up, homed, suspect_sheet_removed):
        if (
            type(now) is not int
            or self.state != "held"
            or not all(
                v is True for v in (path_clear, pen_up, homed, suspect_sheet_removed)
            )
        ):
            raise RuntimeError("manual inspection required")
        if (
            self.last != now
            or self.beat_at is None
            or now - self.beat_at > HEARTBEAT * self.ticks_per_ms
            or not self._base()
        ):
            raise RuntimeError("restore heartbeat and stable clear mechanism")
        self.state = "disarmed"
        self.fault = None

    def stop(self, reason):
        if self.state != "held":
            self.fault = self.state + ": " + reason
            self.state = "held"
            self.request = None
            self.confirmation = None
            self.running.clear()
        # Every rejected sample, even during manual recovery, invalidates
        # earlier proof. Keep the first cause and require a new heartbeat.
        self.raw.clear()
        self.beat_at = None

    def _enter(self, state, confirmation=None):
        self.state = state
        if state == "datum":
            self.stationary = self.counts.copy()
        self.since = self.last
        self.confirmation = confirmation
        self.request = None
        if state in REPLIES:
            self.serial += 1
            self.request = (self.serial, state)
        for motor in MOTORS:
            if motor not in DRIVES.get(state, ()):
                self.running.pop(motor, None)
            elif motor not in self.running:
                self.running[motor] = (self.last, self.counts[motor + "_count"])

    def _sample(self, now, frame, beat, sampled_at):
        if (
            type(now) is not int
            or now < 0
            or self.last is not None
            and now <= self.last
        ):
            return "invalid clock"
        previous = self.last
        self.last = now
        if previous is not None and now - previous > MAX_GAP * self.ticks_per_ms:
            self.raw.clear()
            self.beat_at = None
            if self.active:
                return "scan timeout"
        if type(beat) is not int or beat < 0 or beat < self.beat:
            return "invalid heartbeat"
        if self.active and (
            self.beat_at is None or now - self.beat_at > HEARTBEAT * self.ticks_per_ms
        ):
            return "heartbeat timeout"
        if beat > self.beat:
            self.beat = beat
            self.beat_at = now
        if not isinstance(frame, dict) or any(
            type(frame.get(k)) is not bool for k in self.switches
        ):
            return "missing digital input"
        if any(not frame[k] for k in ("drive_a_ok", "drive_b_ok", "stop_ok")):
            return "drive or stop fault"
        if any(frame[a] and frame[b] for a, b in self.pairs):
            return "contradictory switches"
        if type(frame.get("thickness")) is not int or frame["thickness"] not in (0, 1):
            return "double or ambiguous sheet"
        for key in COUNTERS:
            count = frame.get(key)
            if type(count) is not int or count < self.counts.get(key, 0):
                return "missing or reversed counter"
            if self.active and count - self.counts[key] > self.scale:
                return "counter jump"
            if (
                self.state in ("datum", "plot", "dry")
                and count - self.stationary[key] > self.scale // 2
            ):
                return "unexpected shaft motion"
        keys = self.switches + ("thickness",)
        if sampled_at is not None:
            if not isinstance(sampled_at, dict):
                return "missing sample time"
            for key in keys:
                stamp = sampled_at.get(key)
                if (
                    type(stamp) is not int
                    or stamp < 0
                    or stamp > now
                    or now - stamp > MAX_GAP * self.ticks_per_ms
                    or (previous is not None and stamp <= previous)
                    or (
                        self.active
                        and key in self.observed
                        and stamp - self.observed[key] > MAX_GAP * self.ticks_per_ms
                    )
                ):
                    return "stale or invalid sample time"
        # Commit the frame only after all four counters and timestamps pass.
        for key in COUNTERS:
            self.counts[key] = frame[key]
        # A moving roller cannot establish a clear rest position. Use the
        # same half-pulse allowance as the stationary plot interlock.
        if not self.raw or any(
            self.counts[k] - self.rest_counts[k] > self.scale // 2 for k in COUNTERS
        ):
            self.rest_since = now
            self.rest_counts = self.counts.copy()
        for key in keys:
            self.observed[key] = now if sampled_at is None else sampled_at[key]
            if self.raw.get(key) != frame[key]:
                self.raw[key] = frame[key]
                self.changed[key] = self.observed[key]
        for motor, (then, previous) in self.running.items():
            elapsed = now - then
            if elapsed >= 200 * self.ticks_per_ms:
                count = self.counts[motor + "_count"]
                # 20 mm/s at 256 counts/rev. Generous trial speed window.
                rate = (102 if motor == "exit" else 81) * self.scale
                if (
                    not 7 * rate * elapsed
                    <= 10000 * (count - previous) * self.ticks_per_ms
                    <= 13 * rate * elapsed
                ):
                    return motor + " speed"
                self.running[motor] = (now, count)
        return None

    def _pocket_feedback(self):
        # The sheet can fall before exit_up. Keep independent edge history
        # during the lift and only acknowledge delivery after the lift is up.
        if not self.raw["pocket_fitted"]:
            return "pocket missing"
        if not self.raw["stack_clear"]:
            return "stack obstructed"
        drop, seat = self.raw["drop"], self.raw["seat"]
        if self.state not in ("raise_exit", "fall", "land", "settle"):
            return "unexpected pocket event" if drop or seat else None
        if self.raw["exit_down"] and self.delivery != "wait":
            return "exit reclosed during drop"
        if drop and not self._stable("exit_down", False):
            return "drop before release"
        if drop and self.delivery not in ("wait", "passing"):
            return "second drop"
        if seat and self.delivery not in ("arrive", "seating"):
            return "unexpected seat"
        if self.delivery == "wait" and self._stable("drop"):
            self.delivery = "passing"
        elif self.delivery == "passing" and self._stable("drop", False):
            self.delivery = "arrive"
        elif self.delivery == "arrive" and self._stable("seat"):
            self.delivery = "seating"
        elif self.delivery == "seating" and self._stable("seat", False):
            self.delivery = "done"
            self.seated_at = self.last
        return None

    def _interlock(self):
        s = self.state
        # Loss of required feedback takes effect on the first raw sample.
        if self.pocket:
            fault = self._pocket_feedback()
            if fault:
                return fault
        if s in ("prepare", "support") and (not self._base() or not self.raw["stock"]):
            return "lost rest position or stock"
        if s == "load_release" and not self.raw["stock"]:
            return "empty hopper"
        if s == "pad" and self.raw["index"]:
            return "picker returned before pad"
        if s not in ("unindex", "pad", "index") and not self.raw["index"]:
            return "picker left home"
        if (
            s == "index"
            and self.counts["picker_count"] - self.pick_count
            > (PULSES_PER_REV + 12) * self.scale
        ):
            return "picker overrun"
        if (
            s in ("load_grip", "raise_relay")
            and self.counts["relay_count"] - self.edge_count
            > (REGISTER + 1) * self.scale
        ):
            return "registration overrun"
        if (
            s in ("raise_exit", "open", "fall", "land", "settle", "close")
            and self.counts["exit_count"] - self.runout_count
            > (RUNOUT + 1) * self.scale
        ):
            return "exit overrun"
        if (
            s not in ("lower_relay", "raise_relay")
            and not self.raw["relay_down" if s in RELAY_DOWN else "relay_up"]
        ):
            return "relay position"
        if (
            s not in ("lower_exit", "raise_exit")
            and not self.raw["exit_down" if s in EXIT_DOWN else "exit_up"]
        ):
            return "exit position"
        for side in ("left", "right"):
            if self.pocket:
                locked = self.raw["cam_" + side + "_locked"]
                if locked and not self.raw["grit_" + side + "_up"]:
                    return side + " cam without raised arm"
                if s not in (
                    "release",
                    "load_release",
                    "grip",
                    "load_grip",
                ) and locked != (s in GRIT_UP):
                    return side + " cam position"
            if (
                s not in ("release", "grip", "load_release", "load_grip")
                and not self.raw["grit_" + side + ("_up" if s in GRIT_UP else "_down")]
            ):
                return "grit position"
            if (
                not self.pocket
                and s not in ("open", "close")
                and not self.raw[side + ("_open" if s in WINGS_OPEN else "_closed")]
            ):
                return "wing position"
        if not self.pocket and s not in ("fall", "land") and self.raw["drop"]:
            return "unexpected drop"
        if s in ("load_release", "unindex", "pad", "index") and self.raw["thickness"]:
            return "early thickness reading"
        if (
            s in ("load_release", "unindex", "pad", "index", "single")
            and self.raw["at_relay"]
        ):
            return "early relay entry"
        if s in ("transfer", "lower_relay", "pad_clear") and not self.raw["thickness"]:
            return "lost single sheet"
        if s in ("lower_exit", "release") and not self.raw["exit_beam"]:
            return "exit lost during handoff"
        if (
            s not in ("plot", "eject", "lower_exit", "release", "outfeed")
            and self.raw["exit_beam"]
        ):
            return "unexpected exit obstruction"
        if s in ("index", "single", "transfer", "lower_relay") and not self.raw["pad"]:
            return "lost separator grip"
        if s in RELAY_DOWN and not self.raw["at_relay"]:
            return "lost relay sheet"
        if (
            s
            not in (
                "unindex",
                "pad",
                "index",
                "single",
                "transfer",
                "lower_relay",
                "pad_clear",
            )
            and self.raw["pad"]
        ):
            return "second pickup"
        if s in (
            "load_release",
            "unindex",
            "pad",
            "index",
            "single",
            "transfer",
            "lower_relay",
            "pad_clear",
        ) and (self.raw["edge_left"] or self.raw["edge_right"]):
            return "early registration"
        if s in ("load_grip", "raise_relay", "datum", "dry") and not (
            self.raw["edge_left"] and self.raw["edge_right"]
        ):
            return "lost registration"
        if s in (
            "lower_exit",
            "release",
            "outfeed",
            "runout",
            "raise_exit",
            "open",
            "fall",
            "land",
            "settle",
            "close",
            "grip",
            "repark",
        ) and any(
            self.raw[k] for k in ("edge_left", "edge_right", "at_relay", "thickness")
        ):
            return "paper still in path"
        return None

    def tick(self, now, frame, heartbeat, reply=None, *, sampled_at=None):
        self.confirmation = None
        error = self._sample(now, frame, heartbeat, sampled_at)
        if error:
            # A sequence seen on a rejected scan (including late/duplicate
            # clocks) cannot be re-used as a new beat during recovery.
            if type(heartbeat) is int and heartbeat > self.beat:
                self.beat = heartbeat
            return self.stop(error)
        if not self.active:
            if reply is not None:
                self.stop("unexpected host response")
            return
        s = self.state
        elapsed = now - self.since
        limit = DEADLINES.get(s)
        if s == "plot":
            limit = 2 * self.plot_ms + 10000
        elif s == "dry":
            limit = self.dry_ms + MAX_GAP
        if elapsed > limit * self.ticks_per_ms:
            if self.pocket and s in ("fall", "land", "settle"):
                reason = {
                    "wait": "drop missing",
                    "passing": "drop did not clear",
                    "arrive": "seat missing",
                    "seating": "seat did not clear",
                    "done": "insufficient settling time",
                }[self.delivery]
                return self.stop("timeout, " + reason)
            return self.stop("timeout")
        error = self._interlock()
        if error:
            return self.stop(error)
        if reply is not None and (
            not self.request
            or type(reply) is not tuple
            or len(reply) != 2
            or type(reply[0]) is not int
            or reply != (self.serial, REPLIES[s])
        ):
            return self.stop("unexpected host response")
        if elapsed >= MINIMUM.get(s, 0) * self.ticks_per_ms:
            self._step(s, elapsed, reply)

    def _step(self, s, elapsed, reply):
        on = self._stable
        enter = self._enter
        if s == "prepare" and reply:
            enter("support", "input_ready_path_clear_tray_free")
        elif s == "support":
            enter(
                "load_release",
                "pocket_fitted_stack_clear" if self.pocket else "supports_closed",
            )
        elif s == "load_release" and self._grit_ready(True):
            self.pick_count = self.counts["picker_count"]
            enter("unindex")
        elif s == "unindex" and on("index", False):
            enter("pad")
        elif s == "pad" and on("pad"):
            enter("index")
        elif s == "index" and on("index"):
            if (
                abs(
                    (self.counts["picker_count"] - self.pick_count)
                    - PULSES_PER_REV * self.scale
                )
                > 12 * self.scale
            ):
                return self.stop("picker revolution")
            enter("single")
        elif s == "single" and on("thickness", 1):
            enter("transfer", "single_sheet")
        elif s == "transfer" and on("at_relay"):
            enter("lower_relay")
        elif s == "lower_relay" and on("relay_down"):
            enter("pad_clear")
        elif s == "pad_clear" and on("pad", False):
            enter("edges")
        elif s == "edges" and (on("edge_left") or on("edge_right")):
            self.latched_edges = {key for key in ("edge_left", "edge_right") if on(key)}
            self.edge_count = self.counts["relay_count"]
            enter("register")
        elif s == "register":
            if any(not self.raw[key] for key in self.latched_edges):
                return self.stop("lost edge during advance")
            both = on("edge_left") and on("edge_right")
            if both:
                self.latched_edges.update(("edge_left", "edge_right"))
                delta = self.changed["edge_right"] - self.changed["edge_left"]
                if self.edge_bounds is not None and not self.edge_bounds.accepts(
                    ((abs(delta) + self.ticks_per_ms - 1) // self.ticks_per_ms)
                    * (1 if delta >= 0 else -1)
                ):
                    return self.stop("uncertain registration")
            if not both and elapsed >= SKEW_WINDOW * self.ticks_per_ms:
                return self.stop("missing edge")
            if (
                both
                and abs(self.changed["edge_left"] - self.changed["edge_right"])
                > SKEW_WINDOW * self.ticks_per_ms
            ):
                return self.stop("skew")
            if (
                both
                and self.counts["relay_count"] - self.edge_count
                >= REGISTER * self.scale
            ):
                enter("load_grip")
        elif s == "load_grip" and self._grit_ready(False):
            enter("raise_relay")
        elif s == "raise_relay" and on("relay_up"):
            enter("datum")
        elif s == "datum" and reply:
            enter("plot", "registered")
        elif s == "plot" and reply:
            if not (on("edge_left") and on("edge_right") and on("exit_beam", False)):
                return self.stop("invalid sheet at park")
            enter("dry", "idle_pen_up_parked")
        elif s == "dry" and elapsed >= self.dry_ms * self.ticks_per_ms:
            self.seen_exit = False
            enter("eject", "dwell_elapsed")
        elif s == "eject":
            self.seen_exit |= on("exit_beam")
            if self.seen_exit and not self.raw["exit_beam"]:
                return self.stop("early exit clearance")
            if reply:
                if not (
                    self.seen_exit
                    and on("edge_left", False)
                    and on("edge_right", False)
                    and on("at_relay", False)
                    and on("thickness", 0)
                ):
                    return self.stop("missing exit occupancy or tail")
                enter("lower_exit", "exit_occupied")
        elif s == "lower_exit" and on("exit_down"):
            enter("release")
        elif s == "release" and self._grit_ready(True):
            enter("outfeed")
        elif s == "outfeed" and on("exit_beam", False):
            self.runout_count = self.counts["exit_count"]
            enter("runout", "exit_clear")
        elif (
            s == "runout"
            and self.counts["exit_count"] - self.runout_count >= RUNOUT * self.scale
        ):
            if self.pocket:
                self.delivery = "wait"
            enter("raise_exit")
        elif self.pocket and s in ("raise_exit", "fall", "land"):
            if s == "raise_exit" and not on("exit_up"):
                return
            if self.delivery == "wait":
                if s != "fall":
                    enter("fall")
            elif self.delivery == "passing":
                if s != "land":
                    enter("land")
            else:
                enter("settle", "drop_seen_clear")
        elif self.pocket and s == "settle":
            if (
                self.delivery == "done"
                and elapsed >= 500 * self.ticks_per_ms
                and self.last - self.seated_at >= 500 * self.ticks_per_ms
            ):
                enter("grip", "sheet_seated")
        elif s == "raise_exit" and on("exit_up"):
            enter("open")
        elif s == "open" and on("left_open") and on("right_open"):
            enter("fall", "supports_open")
        elif s == "fall" and on("drop"):
            enter("land")
        elif s == "land" and on("drop", False):
            enter("settle")
        elif s == "settle" and elapsed >= 500 * self.ticks_per_ms:
            enter("close", "stack_settled")
        elif s == "close" and on("left_closed") and on("right_closed"):
            enter("grip")
        elif s == "grip" and self._grit_ready(False):
            enter("repark")
        elif s == "repark" and reply:
            if not self._base():
                return self.stop("path not clear")
            self.completed += 1
            enter("disarmed", "pocket_ready" if self.pocket else "supports_closed")
