"""Proposed Pico W allocation and offline conversion. Never imports a board API."""

# Keyed by GPIO number, not header position. Forward-only bridge inputs.
GPIO = {
    0: "picker",
    1: "picker_count",
    2: "separator",
    3: "separator_count",
    4: "relay",
    5: "relay_count",
    6: "exit",
    7: "exit_count",
    8: "relay_lift",
    9: "exit_lift",
    10: "left_wing",
    11: "right_wing",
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

# Proposed input-only TCA9535. P0.0..P0.7 followed by P1.0..P1.7.
EXPANDER = (
    "stock",
    "relay_up",
    "relay_down",
    "exit_up",
    "exit_down",
    "left_open",
    "left_closed",
    "stop_ok",
    "right_open",
    "right_closed",
    "grit_left_up",
    "grit_left_down",
    "grit_right_up",
    "grit_right_down",
    None,
    None,
)


class AngleCounter:
    """Alternative to one pulse input. Synthetic AS5600 samples at 1–2 ms."""

    def __init__(self, sign):
        if type(sign) is not int or sign not in (1, -1):
            raise ValueError("measure orientation first")
        self.sign = sign
        self.previous = None
        self.position = 0
        self.peak = 0

    def sample(self, status, angle):
        # MD=1, ML=MH=0. The GPIO-independent adapter must also reject bus
        # errors and stale samples. Never substitute a cached angle on failure.
        if type(status) is not int or not 0 <= status <= 255 or status & 0x38 != 0x20:
            raise ValueError("check magnet")
        if type(angle) is not int or not 0 <= angle < 4096:
            raise ValueError("invalid angle")
        if self.previous is not None:
            delta = (angle - self.previous + 2048) % 4096 - 2048
            position = self.position + self.sign * delta
            # A 16 mm roller at 20 mm/s moves ~3 raw units per 2 ms scan.
            # The 8-unit allowance for noise and filter lag needs bench data.
            if abs(delta) > 8 or self.peak - position > 8:
                raise ValueError("shaft reversed or implausible change")
            self.position = position
            self.peak = max(self.peak, position)
        self.previous = angle
        return self.peak


# Pocket only. No wing outputs. GP10 samples the separate seating pulse.
POCKET_GPIO = {pin: name for pin, name in GPIO.items() if pin not in (10, 11)}
POCKET_GPIO[10] = "seat"
POCKET_EXPANDER = (
    EXPANDER[:5]
    + ("pocket_fitted", "stack_clear", "stop_ok", "cam_left_locked", "cam_right_locked")
    + EXPANDER[10:]
)
