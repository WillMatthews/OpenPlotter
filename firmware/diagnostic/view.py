"""Decode complete diagnostic JSON lines from stdin. No device commands."""

import json
import sys

AXES = ("pickup", "separator", "transfer", "exit")
LOW = {
    16: "left",
    17: "right",
    18: "exit_beam",
    19: "drop",
    22: "index",
    27: "pad",
    28: "at_transfer",
}
CONTACTS = {
    0: "stock",
    1: "transfer_up",
    2: "transfer_down",
    3: "exit_up",
    4: "exit_down",
    5: "pocket",
    6: "stack_clear",
    7: "stop_closed",
    8: "cam_L_locked",
    9: "cam_R_locked",
    10: "grit_L_up",
    11: "grit_L_down",
    12: "grit_R_up",
    13: "grit_R_down",
}


def names(value, mapping):
    return [name for i, name in mapping.items() if value & (1 << i)]


def describe(row):
    if row["fault"] == ["sampler_silent"]:
        return "SAMPLER SILENT, discard previous values"
    frame = row["frame"]
    pins = row["gpio"]
    faults = list(row["fault"])
    if pins & (1 << 13):
        faults.append("ENABLE_HIGH")
    if row["age_us"] > 100000:
        faults.append("old_report")
    if row["missed"]:
        faults.append(f"slots_lost={row['missed']}")
    if row["dropped"]:
        faults.append(f"reports_lost={row['dropped']}")
    out = [
        f"{row['us'] / 1e6:.3f}s",
        f"scan/max/gap={row['scan_us']}/{row['max_us']}/{row['max_gap_us']}us",
        f"fault={','.join(faults) or '-'}",
        f"ever={','.join(row['ever']) or '-'}",
        f"adc={row['adc']}",
        f"seat_level={pins >> 10 & 1}",
        f"nFAULT_AB={pins >> 14 & 1}{pins >> 15 & 1}",
        f"low={','.join(names(~pins, LOW)) or '-'}",
    ]
    if row["halted"]:
        out.append(
            f"I2C_HALTED addr={row['addr']:#04x} stage={row['stage']} rc={row['rc']}"
        )
        if row["addr"] == 0x70:
            out.append(f"mask={row['mask']:#04x} echo={row['echo']:#04x}")
    elif frame is not None:
        out.append(f"closed={','.join(names(frame['contacts'], CONTACTS)) or '-'}")
        changed = names(row["changed"], LOW) + names(
            frame["contacts_changed"], CONTACTS
        )
        if changed:
            out.append("changed=" + ",".join(changed))
        if row["contacts_only"]:
            out.append("contacts_only")
        else:
            counts = frame["counts"]
            out.append(f"epoch={row['epoch']}")
            for i, axis in enumerate(AXES):
                status, raw, _ = frame["heads"][i]
                delta = counts[i] if counts is not None else "?"
                flag = "!" if row["axes_bad"] & (1 << i) else ""
                out.append(f"{axis}{flag}={status:#04x}/{raw}/{delta}")
    else:
        raise ValueError("missing frame")
    return "  ".join(out)


if __name__ == "__main__":
    for data in sys.stdin.buffer:
        try:
            print(describe(json.loads(data)), flush=True)
        except (ValueError, TypeError, KeyError, IndexError):
            print("Incomplete or invalid USB record, discarded", file=sys.stderr)
