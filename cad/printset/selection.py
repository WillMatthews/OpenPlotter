"""MKS shelf prototypes. Keys are installed CAD names, values are relative STL stems."""

import csv
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "out"


def selection(pocket):
    parts = {}

    def use(folder, names):
        for name in names.split():
            if name in parts:
                raise ValueError(name)
            parts[name] = folder + name

    use(
        "case/",
        "apronL apronR throatL throatR key0 key1 key2 fasciaL fasciaR endL endR lipL lipR sideR roofL roofR sillL sillR",
    )
    use("", "sensor_holder left_arm right_arm")
    use("motion/", "left_shelf right_shelf left_stand carriage belt_link belt_clamp")
    parts.update(
        right_stand="motion/left_stand",
        adapter="motion/collar_12" if pocket else "motion/collar_10",
        sled="electrics/sled",
    )
    for i in (0, 1):
        parts[f"tie_saddle_{i}"] = "electrics/tie_saddle"
    use("release/", "clevisL clevisR")
    if not pocket:
        use("case/", "sideL backL backR")
        use("", "left_cheek right_cheek")
        return parts
    use(
        "release/",
        "left_cheek right_cheek lever stop_sleeve camL camR journalL journalR pivot_bushL pivot_bushR axle_washerL axle_washerR",
    )
    parts["sideL"] = "relay_lift/sideL_both"
    use("feeder/", "backL backR outerL outerR innerL innerR")
    use("auxiliary/", "magazineR")
    use("feedback/", "magazineL")
    use("covers/", "feed_coverL feed_coverR")
    use("exit_lift/", "exit_coverL exit_coverR exit_knob")
    use("relay_lift/", "relay_dial dial_sleeve spring_trimL")
    use("pocket_lift/", "exit_slideL exit_slideR")
    use("basket/", "holdL holdR sleeveL sleeveR")
    use("pocket_stops/", "linkL linkR stop_guideL stop_guideR stop_centre")
    for axis in ("pick", "separate", "relay", "exit"):
        parts[axis + "_insert"] = "auxiliary/insert"
        parts[axis + "_cradle"] = (
            "auxiliary/slotted" if axis == "relay" else "auxiliary/fixed"
        )
        parts[axis + "_sense_carrier"] = "feedback/carrier"
        parts[axis + "_sense_cap"] = "feedback/magnet_cap"
        if axis in ("pick", "separate"):
            parts[axis + "_sense_spacer"] = "feedback/thrust_spacer"
        hub = {"pick": "picker", "exit": "exit"}.get(axis, "round")
        for side in "LR":
            parts[axis + "_hub" + side] = "treads/" + hub
    for side in "LR":
        for k in ("transfer", "relay_block", "relay_cap", "relay_journal", "relay_cam"):
            parts[k + side] = "relay_lift/" + k + "R"
        parts["exit_cam" + side] = "exit_lift/exit_camR"
        for cap in ["stop_lower", "stop_front", "stop_rear"]:
            parts[cap + side] = "pocket_stops/stop_rearR"
        for k in ("stop_out", "stop_in", "stop_guide_out"):
            parts[k + side] = "pocket_stops/" + k + "R"
    for i in range(5):
        parts[f"stop_bridge{i}"] = "pocket_stops/stop_bridge0"
    return parts


def color(name):
    if name.startswith(
        ("stopL", "stopR", "pusher", "key0", "lever", "exit_knob", "relay_dial")
    ):
        return "orange"
    if name.startswith(
        (
            "apron",
            "back",
            "side",
            "roof",
            "lip",
            "link",
            "magazine",
            "feed_cover",
            "transfer",
            "inner",
            "outer",
        )
    ):
        return "shell"
    return "graphite"


CHANGES = {
    "lean": 6,
    "socket": 1,
    "square": 4,
    "glazing": 8,
    "wire": 15,
    "cam": 7,
    "passive": 1,
    "visor": 2,
    "handle": 11,
}


def changes(kind):
    if kind == "visor":
        return {k: "../visor/" + k for k in ("socketL", "socketR")}
    if kind == "handle":
        parts = {
            k: "release/" + k
            for k in (
                "sideL",
                "left_cheek",
                "right_cheek",
                "lever",
                "camL",
                "camR",
                "journalL",
                "journalR",
                "stop_sleeve",
                "key_coupon",
            )
        }
        parts["pusher"] = "../hand_lever/pusher"
        return parts
    if kind == "passive":
        return {"left_switch_shoe": "../../electronics/far_exit/shoe"}
    if kind == "cam":
        return {
            **{
                k: "../exit_cam/" + k
                for k in (
                    "exit_camR",
                    "exit_slideL",
                    "exit_slideR",
                    "linkL",
                    "linkR",
                    "exit_knob",
                )
            },
            "exit_camL": "../exit_cam/exit_camR",
        }
    if kind == "wire":
        return {
            "seat": "pen_drive/seat",
            "railL": "pen_drive/railL",
            "lipL": "../pen_wire/lipL_bored",
            **{
                k: "../pen_wire/" + k
                for k in ("bridge", "mast", "pad", "plinth", "rack", "short", "tab")
            },
            **{f"holder{i}": "../pen_wire/holder" for i in range(3)},
            **{f"cap{i}": "../pen_wire/cap" for i in range(2)},
        }
    if kind == "glazing":
        return {
            "lipL": "../glazing/lipL",
            "lipR": "../glazing/lipR",
            **{f"turn{s}{i}": "../glazing/turn" for s in "LR" for i in range(3)},
        }
    if kind == "square":
        return {
            "stopL": "../square/stop",
            "stopR": "../square/stop",
            "roofL": "../square/roofL",
            "roofR": "../square/roofR",
        }
    parts = {}
    with (OUT.parent / "lean/print-changes.csv").open() as stream:
        for row in csv.DictReader(stream):
            if row["fit"] != ("both" if kind == "lean" else "socket"):
                continue
            path = Path(row["mesh_from_root"])
            if path.is_absolute() or ".." in path.parts or path.suffix != ".stl":
                raise ValueError(path)
            parts[row["installed_part"]] = "../../" + path.with_suffix("").as_posix()
    return parts


def rail350():
    """Standalone DLC32 hand build, including the removable loading keys."""
    parts = selection(False)
    for name in (
        "apronL",
        "apronR",
        "throatL",
        "throatR",
        "endL",
        "endR",
        "fasciaL",
        "fasciaR",
        "key0",
        "key1",
        "key2",
        "carriage",
    ):
        del parts[name]
    return (
        parts
        | changes("glazing")
        | changes("square")
        | {
            k: "../hand/" + k
            for k in ("frontL", "frontR", "sillL", "sillR", "lipR", "sideR")
        }
        | {
            "moving_seat": "pen_drive/seat",
            "moving_support": "../pen_wire/mast",
            "moving_rack": "../pen_wire/rack",
            "moving_tab": "../pen_wire/tab",
            "moving_cap": "../pen_wire/cap",
            "fixed_cap": "../pen_wire/cap",
            "home_carrier": "../hand_home/carrier",
        }
    )


def kit(kind):
    if kind in ("fitted", "fitted-cut"):
        parts = rail350() | changes("handle") | changes("visor")
        for end in "LR":
            del parts["turn" + end + "2"]
        return cut(parts) if kind.endswith("-cut") else parts
    if kind == "rail350-cut":
        return cut(rail350())
    if kind == "rail350":
        return rail350()
    if kind in CHANGES:
        return changes(kind)
    option = kind.removesuffix("-cut")
    if option not in ("hand", "pocket"):
        raise ValueError(kind)
    parts = selection(option == "pocket")
    if option != kind:
        for stem in (
            "roof",
            "side",
            "back",
            "end",
            "lip",
            "apron",
            "throat",
            "fascia",
            "sill",
        ):
            for side in "LR":
                del parts[stem + side]
    return parts


def cut(parts):
    parts = parts.copy()
    for stem in ("front", "side", "roof", "back"):
        for suffix in "LR":
            del parts[stem + suffix]
    return {**parts, "buck_tab": "../panels/buck_tab"}
