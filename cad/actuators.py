"""Removable, one-axis-at-a-time bench stands. Models do not command hardware."""

from functools import cache
from pathlib import Path

import cadquery as cq
import exit_lift
import relay_lift
import release
import sector
from case import on_bed
from rig import block, check, round_x, tube
from verify import check_stl

DEST = Path(__file__).resolve().parent / "out" / "actuators"
# Front plane of printed panel, servo axis Y and Z.
MOUNTS = {
    "grip": (-240.7, release.Y + sector.SPACING, release.Z),
    "transfer": (-255, relay_lift.Y, relay_lift.SHAFT),
    "exit": (-244, exit_lift.Y, exit_lift.ROD),
}
GREY = "grey"
SUN = "orange"


def rotate(part, y, z, angle):
    return part.rotate((0, y, z), (1, y, z), angle)


def vertical(x, y, z, d, h):
    return cq.Workplane("XY", origin=(x, y, z)).circle(d / 2).extrude(h)


def anchors(name):
    x, y, _ = MOUNTS[name]
    start = -31 if name == "exit" else y - 14
    return [(x - d, start + k) for k in (0, 30) for d in (12, 32)]


@cache
def stand(name):
    x, y, z = MOUNTS[name]
    low = y - 23
    high = 9 if name == "exit" else y + 43
    # U slot, leaving open access to both cable and flanges.
    face = block(x - 3, (low + high) / 2, (z + 1) / 2, 6, high - low, z + 35)
    face = face.cut(block(x - 3, y + 9.8, z + 8, 10, 41.2, 37.2))
    for dy in (-14.95, 34.55):
        for dz in (-5, 5):
            face = face.cut(round_x(x - 3, y + dy, z + dz, 10, 3.5))
    foot = block(x - 20, (low + high) / 2, -13, 40, high - low, 8)
    for u, v in anchors(name):
        foot = foot.cut(vertical(u, v, -19, 4.6, 12))
    base = foot.union(face)
    for v in (low, high - 4):
        rib = (
            cq.Workplane("XZ", origin=(0, v + 4, 0))
            .polyline([(x - 6, -9), (x - 38, -9), (x - 6, z - 14)])
            .close()
            .extrude(4)
        )
        base = base.union(rib)
    if name == "transfer":
        base = base.cut(round_x(x - 3, 138, 23, 12, 17))
    return base


@cache
def servo(name):
    x, y, z = MOUNTS[name]
    body = block(x - 7.45, y + 9.8, z, 39.9, 39.6, 19.6)
    body = body.union(block(x + 1.4, y + 9.8, z, 2.8, 53.6, 19.6))
    body = body.union(round_x(x + 15, y, z, 5, 5.8))
    for dy in (-14.95, 34.55):
        for dz in (-5, 5):
            body = body.cut(round_x(x + 1.4, y + dy, z + dz, 5, 4.1))
    return body


@cache
def disc(name):
    x, y, z = MOUNTS[name]
    # Proxy for a 20 mm horn with face at X+20 from back of ears.
    body = tube(x + 18.25, y, z, 3.5, 20, 6)
    for dy, dz in [(7, 0), (-7, 0), (0, 7), (0, -7)]:
        body = body.cut(round_x(x + 18, y + dy, z + dz, 6, 3.1))
    return body


def prism(teeth, x, y, z, width):
    return (
        cq.Workplane("YZ", origin=(x, y, z))
        .polyline(sector.profile(teeth))
        .close()
        .extrude(width)
    )


@cache
def driven():
    # Trim off the long hand grip and preserve the positive stop and nut slot.
    old = release.handle().cut(block(-214, release.Y - 50, 40, 20, 78, 100))
    return old.union(prism(sector.LARGE, -218.7, release.Y, release.Z, 8.7))


@cache
def driver():
    x, y, z = MOUNTS["grip"]
    body = prism(sector.SMALL, x + 20, y, z, 8.7).cut(round_x(x + 24, y, z, 14, 7.2))
    for d in (-7, 7):
        body = body.cut(round_x(x + 24, y + d, z, 14, 3.4))
    return body


@cache
def transfer():
    # New dog pocket, inboard of the original horn pilot.
    _, y, z = MOUNTS["transfer"]
    return relay_lift.dial().cut(round_x(-215.5, y - 7, z, 7, 3.5))


def assembly(cam=0, turn=127, out=180):
    objects = {}

    def add(n, p, c=GREY, bed=None):
        objects[n] = (p, c, bed)

    for name, (x, y, z) in MOUNTS.items():
        add(name + "_stand", stand(name), "teal", "base")
        add(name + "_body", servo(name), "darkslategray")
        for i, dy in enumerate((-14.95, 34.55)):
            for j, dz in enumerate((-5, 5)):
                screw = round_x(x - 5.2, y + dy, z + dz, 16, 3).union(
                    round_x(x + 4.3, y + dy, z + dz, 3, 5.5)
                )
                add(f"{name}_screw{i}{j}", screw)
                add(f"{name}_nut{i}{j}", tube(x - 7.5, y + dy, z + dz, 3, 6.4, 3.2))
        angle = {"grip": sector.pinion_angle(cam), "transfer": turn, "exit": out}[name]

        def spin(p, y=y, z=z, angle=angle):
            return rotate(p, y, z, angle)

        add(name + "_disc", spin(disc(name)), "burlywood")
        add(name + "_centre_head", round_x(x + 21.25, y, z, 2.5, 6))
        if name == "grip":
            add("pinion", spin(driver()), SUN, "side")
            for sign in (-1, 1):
                bolt = round_x(x + 22.7, y + sign * 7, z, 12, 3).union(
                    round_x(x + 29.7, y + sign * 7, z, 2, 5.5)
                )
                add(f"pinion_screw{sign}", spin(bolt))
        else:
            length = 25 if name == "transfer" else 20
            add(
                name + "_pin", spin(round_x(x + 16.5 + length / 2, y - 7, z, length, 3))
            )
    add("sector", release.twist(driven(), cam), SUN, "side")
    add("dial", relay_lift.rotated(transfer(), turn), SUN, "side")
    return objects


def interface(cam, turn, out):
    # Rebuild just the controls. No changes to the internal roller drives.
    grip = release.release(cam)
    relay = relay_lift.lifted(turn)
    result = {
        n: v
        for n, v in grip.items()
        if n.startswith(("drive_", "stop_")) or n == "crossrod"
    }
    result.update(
        {
            n: v
            for n, v in relay.items()
            if n.startswith("dial_") or n == "relay_crossrod"
        }
    )
    y, z = exit_lift.Y, exit_lift.ROD
    knob = tube(-209, y, z, 10, 22, 4.1)
    for q in (-7, 7):
        knob = knob.cut(round_x(-209, y + q, z, 12, 3.4))
    result["exit_knob"] = (rotate(knob, y, z, out), SUN, None)
    result["exit_rod"] = (round_x(-16, y, z, 396, 4), GREY, None)
    return result


def trial():
    import integration

    fixed = integration.build()
    # All other installed parts end inboard of the interface. The dedicated USB
    # extension continues straight to the left through the transfer stand.
    skip = set(interface(0, 127, 180)) | {
        "lever",
        "relay_dial",
        "exit_lock",
        "dc_inlet_allowance",
        "shelf",
    }
    fixed = {
        n: v
        for n, v in fixed.items()
        if n not in skip and v[0].val().BoundingBox().xmin < -204.01
    }
    fixed.update(
        {
            "bench": (block(0, 110, -29.5, 600, 300, 25), "burlywood", None),
            "usb": (round_x(-251, 138, 23, 82, 6), "black", None),
        }
    )
    print(list(fixed), flush=True)
    for cam, turn, out in [(0, 127, 180), (30, 0, 0), (15, 63, 90), (25, 115, 145)]:
        items = assembly(cam, turn, out)
        print("checking", cam, turn, out, flush=True)
        check(items | fixed | interface(cam, turn, out))
        print("checked", len(items), flush=True)
    export()


def export():
    import gallery

    DEST.mkdir(exist_ok=True, parents=True)
    parts = assembly()
    group = cq.Assembly(name="Bench")
    for name, (part, colour, bed) in parts.items():
        group.add(
            part, name=name, color=cq.Color("gray" if colour == "grey" else colour)
        )
        if bed:
            path = DEST / (name + ".stl")
            # Gear tooth phase in the STEP differs from bed orientation only.
            cq.exporters.export(
                on_bed(part, bed), str(path), tolerance=0.02, angularTolerance=0.12
            )
            check_stl(path)
    step = DEST / "bench.step"
    group.export(str(step))
    objs = cq.importers.importStep(str(step)).solids().vals()
    if len(objs) != len(parts) or not all(s.isValid() for s in objs):
        raise ValueError("STEP")
    print("read back", len(objs), "solids", flush=True)

    def view(prefix):
        return {
            n: (p, {"darkslategray": "ink", "burlywood": "gold"}.get(c, c), b)
            for n, (p, c, b) in parts.items()
            if n.startswith(prefix)
        }

    gallery.pair(
        "actuators",
        gallery.panel(
            view(("grip_", "sector", "pinion")),
            "Grit release",
            "4:1 printed sector   /   30° stroke",
            (1, -0.5, 0.32),
        ),
        gallery.panel(
            view(("transfer_", "dial")),
            "Roller lift",
            "Direct drive   /   127° stroke",
            (1, -0.65, 0.45),
            {"dial": (25, 0, 0)},
        ),
    )


if __name__ == "__main__":
    trial()
