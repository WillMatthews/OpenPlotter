"""Orthographic and exploded views of the assisted modules."""

import integration
import views as v
from rig import block

LEFT = ((-1, 0, 0), (0, -1, 0))
ISO_LEFT = ((-1, -2, 1.5), (2, -1, 0))


def build():
    parts = integration.build()

    def pick(keys):
        return v.selected(parts, keys)

    def prefix(*starts):
        return {n: p for n, p in parts.items() if n.startswith(starts)}

    def crop(items, bounds):
        out = {}
        box = block(*bounds)
        for name, (shape, *meta) in items.items():
            p = shape.intersect(box)
            if p.solids().size():
                out[name] = (p, *meta)
        return out

    v.save(
        "a_side",
        pick(
            "sideL lever relay_dial exit_coverL exit_knob exit_lock stop_lock dial_stop_nut drive_lock dial_lock"
        ),
        LEFT,
    )
    base = pick("base")
    v.save("a_base", base, v.TOP)
    v.save(
        "a_sled",
        prefix(
            "sled",
            "board_screw",
            "base_screw",
            "tie_saddle",
            "saddle_screw",
            "riser_screw",
        )
        | pick("riser_-30 dlc32 dc_socket usb_socket tf_socket driver_zone"),
        v.ISO,
        {
            n: (0, 0, 40 if n.startswith("board_screw") else 18)
            for n in parts
            if n.startswith(
                ("dlc", "dc_socket", "usb", "tf_socket", "driver_zone", "board_")
            )
        },
    )
    v.save(
        "a_grip",
        pick(
            "lever stop_bolt stop_in stop_out stop_sleeve stop_lock drive_lock drive_key drive_washer left_cheek camL journalL keyL shimL jamL"
        )
        | crop(pick("crossrod"), (-180, -15, 45, 115, 60, 50)),
        ISO_LEFT,
        {
            "stop_lock": (-54, 0, 0),
            "stop_out": (-43, 0, 0),
            "lever": (-27, 0, 0),
            "stop_sleeve": (-14, 0, 0),
            "drive_lock": (-53, 0, 0),
            "drive_key": (-13, 0, 0),
            "drive_washer": (-42, 0, 0),
            "camL": (25, 0, 0),
            "shimL": (33, 0, 0),
            "jamL": (40, 0, 0),
            "keyL": (13, 0, 0),
        },
    )
    lever = "lever camL journalL keyL axleL topL left_arm left_pinch left_grit clevisL springL"
    v.save("a_down", pick(lever), LEFT)
    other = integration.release.combined(integration.base(), integration.release.TRAVEL)
    v.save("a_up", v.selected(other, lever), LEFT)
    drive = prefix("pick_motor", "pick_insert", "pick_cradle", "pick_stud") | crop(
        pick("pick_axle"), (148, 230, 137, 40, 25, 25)
    )
    v.save(
        "a_drive",
        drive,
        v.ISO,
        {
            "pick_motor": (37, 0, 0),
            "pick_insert": (14, 0, 0),
            "pick_cradle": (24, 0, 0),
            "pick_stud_-1": (54, 0, 0),
            "pick_stud_1": (54, 0, 0),
        },
    )
    v.save(
        "a_pick",
        {n: p for n, p in prefix("pick_hub", "pick_ring").items() if n.endswith("R")},
        v.RIGHT,
    )
    v.save("a_axle", prefix("pick_"), v.FRONT)
    left = prefix("pick_sense") | crop(pick("pick_axle"), (-148, 230, 137, 40, 30, 30))
    dist = {
        "spacer": 6,
        "cap": 20,
        "magnet": 26,
        "carrier": 37,
        "fix": 51,
        "pcb": 67,
        "ic": 67,
        "connector": 67,
        "socket": 67,
    }
    moves = {}
    for n in left:
        if "sense" in n:
            moves[n] = (-82 if "screw" in n else -dist[n.split("_")[2]], 0, 0)
    v.save("a_sensor", left, ISO_LEFT, moves)
    v.save("a_pcb", pick("pick_sense_pcb pick_sense_ic"), LEFT)
    v.save("a_gap", left, v.FRONT)
    relay = pick(
        "transferR relay_bearingR relay_blockR relay_capR relay_camR relay_journalR relay_springR relay_shimR relay_collarR relay_keyR relay_ringR relay_lockR journal_bolt-1R journal_bolt1R cap_bolt-1R cap_bolt1R"
    )
    v.save(
        "a_relay",
        relay,
        v.ISO,
        {
            "relay_bearingR": (35, 0, 12),
            "relay_blockR": (0, 0, 12),
            "relay_capR": (0, 0, 42),
            "relay_camR": (-26, 0, 12),
            "relay_springR": (0, 0, 30),
            "relay_journalR": (-44, 0, 12),
            "relay_keyR": (-35, 0, 12),
            "relay_shimR": (-17, 0, 12),
            "relay_collarR": (-30, 0, 12),
            "relay_ringR": (-16, 0, 12),
            "relay_lockR": (21, 0, 12),
            "cap_bolt-1R": (0, 0, 59),
            "cap_bolt1R": (0, 0, 59),
            "journal_bolt-1R": (-66, 0, 12),
            "journal_bolt1R": (-66, 0, 12),
        },
    )
    v.save("a_relay_face", relay, v.FRONT)
    v.save("a_dial", pick("relay_dial dial_lock dial_stop_nut dial_sleeve"), LEFT)
    exit = pick("exit_slideR exit_bushR exit_camR exit_stopR exit_collarR") | crop(
        pick("tray_floorR"), (170, -61, 64, 22, 40, 58)
    )
    v.save(
        "a_exit",
        exit,
        v.ISO,
        {
            "exit_slideR": (0, 0, 43),
            "exit_camR": (-26, 0, 43),
            "exit_bushR": (22, 0, 43),
            "exit_collarR": (-26, 0, 43),
            "exit_stopR": (-46, 0, 43),
        },
    )
    v.save("a_exit_face", pick("exit_slideR exit_camR exit_bushR"), v.RIGHT)
    v.save(
        "a_exit_front",
        prefix("exit_") | pick("tray_idlerR tray_idlerL"),
        v.FRONT,
        {n: (0, 0, 27) for n in ("exit_coverR", "exit_coverL")},
    )


if __name__ == "__main__":
    build()
