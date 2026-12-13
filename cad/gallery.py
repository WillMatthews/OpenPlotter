"""Prepare paired illustrations of the actual hardware choices for Blender."""

import json
from pathlib import Path

import cadquery as cq
import flexure
import motion
import pens
import rig

ROOT = Path(__file__).resolve().parent / "mesh" / "choices"
ISO = (0.7, -1, 0.65)


def pick(parts, keys):
    return {n: parts[n] for n in keys.split()}


def cut(parts, limits):
    result = {}
    box = rig.block(*limits)
    for n, (p, c, b) in parts.items():
        piece = p.intersect(box)
        if piece.solids().size():
            result[n] = (piece, c, b)
    return result


def panel(parts, title, subtitle, angle=ISO, moves=None, colors=None):
    return parts, title, subtitle, angle, moves or {}, colors or {}


def pair(key, *views):
    print(key, flush=True)
    folder = ROOT / key
    folder.mkdir(exist_ok=True, parents=True)
    output = []
    for i, (parts, title, subtitle, angle, moves, colors) in enumerate(views):
        shapes = []
        for n, (p, c, _) in parts.items():
            file = f"{i}_{n}.stl"
            cq.exporters.export(
                p.translate(moves.get(n, (0, 0, 0))),
                str(folder / file),
                tolerance=0.02,
                angularTolerance=0.13,
            )
            shapes.append((file, colors.get(n, c)))
        output.append([title, subtitle, angle, shapes])
    (folder / "panels.json").write_text(json.dumps(output))


def basic():
    def transmission(economy):
        items = rig.assembly(economy=economy)
        del items["deck"]
        return cut(
            {
                k: v
                for k, v in items.items()
                if k.startswith(("motor", "shaft", "right_", "belt", "20T"))
            },
            (160, 25, 40, 95, 170, 100),
        )

    pair(
        "ratios",
        panel(
            transmission(True),
            "Economy   /   1:1",
            "20 to 20 teeth    ·    180 mm belt",
            (1, -0.35, 0.5),
        ),
        panel(
            transmission(False),
            "Reduction   /   3:1",
            "20 to 60 teeth    ·    220 mm belt",
            (1, -0.35, 0.5),
        ),
    )
    coupon = rig.fit_coupon().rotate((0, 15, 5), (1, 15, 5), 180)
    bearing = (
        rig.tube(0, 0, 0, 7, 22, 8)
        .rotate((0, 0, 0), (0, 1, 0), 90)
        .translate((45, 15, 23))
    )
    pair(
        "fit",
        panel(
            {"sample": (coupon, "blue", None)},
            "Start at the small dot",
            "22.0     /     22.1     /     22.2 mm",
            (0, -0.1, 1),
        ),
        panel(
            {"sample": (coupon, "blue", None), "bearing": (bearing, "gold", None)},
            "Try a 608 bearing",
            "Look for a snug sliding fit",
            (0.4, -1, 0.83),
        ),
    )
    moving = motion.moving(0, 0)
    shade = {
        "adapter": "sun",
        "carriage": "blue",
        "servo": "black",
        "horn": "cream",
        "barrel": "gold",
        "top": "teal",
        "bottom": "teal",
    }
    zone = (0, 8, 83, 90, 100, 60)
    pair(
        "lifts",
        panel(
            cut(moving, zone),
            "Sliding sleeve",
            "Gravity return   ·   test for side play",
            (-0.8, -1, 0.38),
            colors=shade,
        ),
        panel(
            cut(flexure.module(), zone),
            "Parallel leaves",
            "Spring return   ·   check fatigue",
            (-0.8, -1, 0.38),
            colors=shade,
        ),
    )
    item = motion.collar(10).translate((0, -motion.PEN_Y, -54.4))
    pen = (
        motion.pen_body(0, 10)
        .translate((0, -motion.PEN_Y, -54.4))
        .intersect(rig.block(0, 0, 26, 20, 20, 52))
    )
    parts = {
        "setter": (pens.setter(), "blue", None),
        "collar": (item, "sun", None),
        "pen": (pen, "gold", None),
    }
    pair(
        "pens",
        panel(
            {
                str(i): (motion.collar(i).translate(((i - 10) * 13, 0, 0)), c, None)
                for i, c in [(8, "slate"), (10, "sun"), (12, "teal")]
            },
            "Split collars",
            "8, 10 and 12 mm round grips",
            (0.3, -1, 0.7),
        ),
        panel(parts, "Shoulder setter", "32.6 mm above the paper", (-0.6, -1, 0.45)),
    )


def modules():
    import auxiliary
    import electrics as el
    import exit_lift
    import feedback
    import feeder
    import integration
    import tray
    import treads

    def prefix(parts, *keys):
        return {k: v for k, v in parts.items() if k.startswith(keys)}

    def roll(pickup):
        parts = treads.wheel(pickup)
        parts["tube"] = (rig.tube(0, 0, 0, 36, 8, 6), "grey", None)
        return parts

    hues = {f"ring{i}": "slate" for i in range(5)} | {"hub": "sun"}
    pair(
        "treads",
        panel(
            roll(True),
            "Indexed pickup",
            "Five 15 × 2 rings   ·   flat faces stack",
            (1, 0.75, 0.4),
            colors=hues,
        ),
        panel(
            roll(False),
            "Continuous feed",
            "Five 16 × 2 rings   ·   round hub",
            (1, 0.75, 0.4),
            colors=hues,
        ),
    )
    tube = rig.tube(-12, 0, 0, 24, 8, 6)
    drive = {
        "tube": (tube, "grey", None),
        "insert": (auxiliary.insert(), "sun", None),
        "motor": (auxiliary.motor(), "gold", None),
        "cradle": (auxiliary.cradle(), "blue", None),
    }
    pair(
        "motor",
        panel(
            drive,
            "Nested D drive",
            "Tube   /   insert   /   cradle   /   motor",
            (0.4, -1, 0.52),
            {"insert": (15, 0, 0), "motor": (36, 0, 0), "cradle": (23, 0, 0)},
        ),
        panel(drive, "Assembled", "Motor and tube share one axis", (-0.65, -1, 0.58)),
    )
    head = feedback.head()
    pair(
        "feedback",
        panel(
            head,
            "AS5600 shaft angle",
            "Board and carrier on the left",
            (-1, -0.58, 0.35),
        ),
        panel(
            head,
            "Magnetic target",
            "6 × 2.5 button   ·   poles across diameter",
            (0.65, -1, 0.5),
            {n: (-18, 0, 0) for n in head if n not in ("magnet", "cap", "carrier")}
            | {"cap": (12, 0, 0), "magnet": (6, 0, 0)},
            {"magnet": "gold", "carrier": "blue"},
        ),
    )
    pair(
        "sled",
        panel(
            el.controller(),
            "Removable controller",
            "DLC32 V2.1 footprint   ·   driver space",
            (1, -1.5, 1.4),
            {
                k: (0, 0, 32 if "screw" in k else 17)
                for k in el.controller()
                if k != "sled"
            },
            {"driver_zone": "blue"},
        ),
        panel(
            el.controller() | el.restraint() | el.power_path(),
            "Cable support",
            "Orange marks the power lead envelope",
            (0.25, -1, 1.2),
            colors={k: "sun" for k in el.power_path()},
        ),
    )
    pair(
        "wings",
        panel(
            tray.tray(), "Support", "Two side wings   ·   192 mm gap", (0.3, -1, 0.85)
        ),
        panel(tray.tray(90), "Release", "Both wings rotate 90°", (0.3, -1, 0.85)),
    )
    p = integration.build()
    hand = pick(
        p,
        "sideL lever drive_lock stop_lock relay_dial dial_stop_nut dial_lock exit_coverL exit_lock exit_knob",
    )
    pair(
        "controls",
        panel(
            hand,
            "Operator side",
            "Transfer dial   /   grip lever   /   exit",
            (-1, -0.06, 0.15),
        ),
        panel(
            pick(
                p,
                "lever drive_lock drive_key stop_bolt stop_sleeve stop_lock left_cheek journalL keyL camL left_pinch left_arm left_grit axleL pivotL springL",
            ),
            "Grit release",
            "Lift the orange lever by 30°",
            (-1, -0.7, 0.65),
        ),
    )
    drive = pick(
        p,
        "shaft motor motor_shaft belt 20T shaft_60T right_cheek left_cheek left_arm right_arm right_pinch left_pinch right_grit left_grit",
    )
    pair(
        "grit",
        panel(
            drive,
            "One common shaft",
            "Both wheels turn together at 3:1",
            (0.25, -1, 0.85),
        ),
        panel(
            cut(drive, (153, 3, 53, 52, 61, 52)),
            "Pinch and grit",
            "Free wheel above the driven track",
            (-1, -1, 0.45),
        ),
    )
    pair(
        "rail",
        panel(
            pick(
                p,
                "guide beam left_stand right_stand x_motor x_drive_shaft left_pulley right_pulley belt_front belt_back carriage adapter horn servo block",
            ),
            "Belt-driven X axis",
            "MGN12H on a 2020 beam",
            (0.3, -1, 0.75),
        ),
        panel(
            cut(
                pick(
                    p,
                    "guide beam block carriage adapter servo horn barrel belt_link belt_clamp belt_front belt_back",
                ),
                (0, 20, 83, 96, 110, 69),
            ),
            "Carriage",
            "Sliding collar and lifting horn",
            (0.72, -1, 0.53),
            colors={"adapter": "sun", "carriage": "blue"},
        ),
    )
    lifts = pick(
        p,
        "relay_camR relay_blockR relay_bearingR relay_capR relay_springR relay_journalR transferR relay_keyR",
    )
    pair(
        "relay",
        panel(
            lifts, "Transfer tower", "Spring seats the bearing slide", (-1, -0.76, 0.36)
        ),
        panel(
            lifts,
            "Lift parts",
            "Cap   /   spring   /   cam   /   bearing",
            (-1, -0.76, 0.36),
            {
                "relay_capR": (0, 0, 43),
                "relay_springR": (0, 0, 30),
                "relay_blockR": (0, 0, 10),
                "relay_camR": (-27, 0, 10),
                "relay_keyR": (-34, 0, 10),
                "relay_journalR": (-50, 0, 10),
                "relay_bearingR": (21, 0, 10),
            },
        ),
    )

    def exit_end(parts):
        return cut(
            pick(
                parts,
                "exit_shaft exit_motor exit_bushR exit_slideR exit_insert exit_rod exit_cradle exit_camR exit_hubR exit_ring0R exit_ring1R exit_ring2R tray_idlerR tray_pinR",
            ),
            (172, -61, 66, 101, 50, 69),
        )

    pair(
        "exit",
        panel(exit_end(p), "Plotting", "Drive lifted 5 mm clear", (-0.45, -1, 0.32)),
        panel(
            exit_end(exit_lift.install(tray.tray(), 0)),
            "Ejecting",
            "Lower onto the free idler",
            (-0.45, -1, 0.32),
        ),
    )
    feeder_parts = {
        k: v
        for k, v in p.items()
        if k.startswith(
            (
                "stack",
                "separate_",
                "pad",
                "pick_",
                "outer",
                "inner",
                "magazine",
                "stock",
                "separator_",
            )
        )
    }
    section = cut(
        {k: v for k, v in feeder_parts.items() if k != "stock"}
        | {"path": (feeder.feed_path(), "sun", None)},
        (80, 221, 115, 22, 110, 100),
    )
    pair(
        "feed",
        panel(
            feeder_parts,
            "Top magazine",
            "Ten A4 sheets   ·   long edge first",
            (0.55, -1, 0.35),
        ),
        panel(
            section, "Paper turn", "Pickup above the separating pad", (1, -0.12, 0.07)
        ),
    )
    import case

    manual = case.cabinet_frame()
    del manual["insert"]
    manual.update(motion.gantry())
    manual.update(motion.moving(0, 4))
    pair(
        "stages",
        panel(
            manual,
            "Single sheet",
            "Rail and window   ·   £232 core estimate",
            (0.58, -1, 0.58),
        ),
        panel(
            {k: v for k, v in p.items() if k not in ("shelf", "sheet", "copies")},
            "Batch development",
            "Magazine, moving tray and shaft sensors",
            (0.62, -1, 0.55),
        ),
    )


if __name__ == "__main__":
    basic()
    modules()
