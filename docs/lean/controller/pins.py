"""Front view, antenna at top and USB at bottom. Names are physical silkscreen."""

from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ESP_LEFT = [
    "EN",
    "VP",
    "VN",
    "IO34",
    "IO35",
    "IO32",
    "IO33",
    "IO25",
    "IO26",
    "IO27",
    "IO14",
    "IO12",
    "IO13",
    "GND",
    "VIN",
]
ESP_RIGHT = [
    "IO23",
    "IO22",
    "TX0",
    "RX0",
    "IO21",
    "IO19",
    "IO18",
    "IO5",
    "TX2",
    "RX2",
    "IO4",
    "IO2",
    "IO15",
    "GND",
    "3V3",
]
GPIO = {
    "X_STEP": 23,
    "X_DIR": 22,
    "Y_STEP": 19,
    "Y_DIR": 18,
    "DISABLE": 21,
    "HOME": 34,
    "PEN_PWM": 32,
    "PAPER": 35,
}
DRV_LEFT = ["EN_N", "M0", "M1", "M2", "RESET_N", "SLEEP_N", "STEP", "DIR"]
DRV_RIGHT = ["VMOT", "GND", "B2", "B1", "A1", "A2", "FAULT_N", "GND"]


def profile():
    import yaml

    obj = yaml.safe_load((ROOT / "firmware/config.yaml").read_text())
    obj["board"] = "OpenPlotter Lean A1"
    obj["name"] = "OpenPlotter A4 Lean"
    for n in ("i2so", "spi", "sdcard"):
        del obj[n]
    obj["stepping"].update(engine="RMT", dir_delay_us=2)
    axes = obj["axes"]

    def pin(n):
        return f"gpio.{GPIO[n]}"

    axes["shared_stepper_disable_pin"] = pin("DISABLE")
    for n in "XY":
        drive = axes[n.lower()]["motor0"]["stepstick"]
        drive["step_pin"] = pin(n + "_STEP")
        drive["direction_pin"] = pin(n + "_DIR") + (":low" if n == "Y" else "")
    axes["x"]["motor0"]["limit_neg_pin"] = pin("HOME")
    axes["z"]["motor0"]["rc_servo"]["output_pin"] = pin("PEN_PWM")
    return (
        "# Lean A1 only, with normally closed X limit. Verify switch, travel, pulse limits and direction first.\n"
        "# Manual paper registration. GPIO35 is an unconfigured diagnostic input.\n"
        + yaml.safe_dump(obj, sort_keys=False).replace("Cartesian: null", "Cartesian:")
    )


if __name__ == "__main__":
    (HERE / "config.yaml").write_text(profile())
