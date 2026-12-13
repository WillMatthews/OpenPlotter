"""Optional local native firmware check. Never opens a serial port or network socket."""

import argparse
from pathlib import Path
from unittest.mock import patch

import firmware_smoke
import yaml


def simulator():
    obj = yaml.safe_load(Path(__file__).with_name("config.yaml").read_text())
    if obj["stepping"]["engine"] != "RMT":
        raise ValueError("review simulator substitutions")
    obj["stepping"]["engine"] = "Simulator"
    obj["axes"]["x"]["homing"]["cycle"] = -1
    for i, k in enumerate("xy"):
        motor = obj["axes"][k]["motor0"]["stepstick"]
        motor.update(step_pin=f"sim.{i}", direction_pin=f"sim.{i}")
    return yaml.safe_dump(obj, sort_keys=False).replace("Cartesian: null", "Cartesian:")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    args = parser.parse_args()
    with patch.object(firmware_smoke, "profile", simulator):
        firmware_smoke.smoke(args.binary, None, False, True)
