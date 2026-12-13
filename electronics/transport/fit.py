"""Check KiCad STEP hardware and wire envelopes in the four pocket poses."""

import csv
import subprocess
import sys
import tempfile
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[1] / "cad"
sys.path.insert(0, str(CAD))
import cadquery as cq
import integration
import shelf
from case import on_bed
from rig import block

from verify import check_stl

OUT = HERE / "mount"
T = run_path(str(HERE / "design.py"))
PANEL = run_path(str(HERE.parent / "panel/fit.py"))
PAPER = run_path(str(HERE.parent / "paper/fit.py"))
BOARDS = {
    # Left, front, width, depth, screw, board clearance, holes in machine XY
    "transport": (2, 5, 116, 85, 3, 3.4, [(2 + u, 90 - v) for u, v in T["HOLES"]]),
    "mux": (
        -38,
        129,
        50,
        42,
        2.5,
        2.7,
        [(12 - v, 171 - u) for u in (13, 38) for v in (3.5, 46.5)],
    ),
}
HEIGHT = 8
POWER = {"motion_12V": -98.5, "motion_5V": -61, "actuators": 95.2}


def box(x1, x2, y1, y2, z1, z2):
    return block((x1 + x2) / 2, (y1 + y2) / 2, (z1 + z2) / 2, x2 - x1, y2 - y1, z2 - z1)


def post(screw):
    return cq.Workplane().circle(screw + 0.6).circle((screw + 0.5) / 2).extrude(HEIGHT)


def drill(x, y, d):
    return cq.Workplane(origin=(x, y, -13)).circle(d / 2).extrude(24)


def hardware(items):
    """Top nuts and underside button or cap heads, modelled at maximum envelopes."""
    fixed = {
        n: items[n][0] for n in ("base", "riser_112", "riser_198", "backL", "backR")
    }
    mount = {}
    for name, (left, front, w, h, size, d, holes) in BOARDS.items():
        pcb = box(left, left + w, front, front + h, HEIGHT, HEIGHT + 1.6)
        for i, (x, y) in enumerate(holes):
            key = f"{name}_{i}"
            pcb = pcb.cut(drill(x, y, d))
            fixed["base"] = fixed["base"].cut(drill(x, y, size + 0.5))
            mount[key + "_post"] = post(size).translate((x, y, 0))
            shank = cq.Workplane(origin=(x, y, -12)).circle(size / 2).extrude(25)
            head = cq.Workplane(origin=(x, y, -12)).circle(size).extrude(-size)
            nut = (
                cq.Workplane(origin=(x, y, 9.6))
                .circle(3.2 if size == 3 else 2.9)
                .extrude(size - 0.5)
            )
            mount[key + "_bolt"] = shank.union(head).union(nut)
        mount[name] = pcb
    for x in POWER.values():
        for n in ("riser_112", "riser_198", "backR" if x > 0 else "backL"):
            fixed[n] = fixed[n].cut(
                cq.Workplane("XZ", origin=(x, 211, 18)).circle(6).extrude(106)
            )
    fixed["riser_112"] = fixed["riser_112"].cut(
        cq.Workplane("XZ", origin=(-13, 119, 11.5)).circle(6).extrude(14)
    )
    return fixed, mount


def positions(board):
    with (HERE.parent / board / "fab/placements.csv").open() as f:
        return {
            row["Designator"]: (
                float(row["Mid X"].removesuffix("mm")),
                float(row["Mid Y"].removesuffix("mm")),
            )
            for row in csv.DictReader(f)
        }


def envelopes():
    # Plug and wire reservations start just beyond each receptacle.
    ports = positions("transport")
    clear = {}
    for i in [4, *range(6, 35)]:
        ref = f"J{i}"
        p = T["PARTS"][ref]
        x, y = ports[ref]
        x += 2
        y += 5
        if i >= 30:
            w, h, z = 3.4, 8.4, 18.3
        else:
            w, h, z = 5.2 + 2.5 * (len(p.nets) - 1), 7.0, 16.8
            if p.angle:
                w, h = h, w
        clear[ref] = block(x, y, (45.6 + z) / 2, w, h, 45.6 - z)
    assert ports["J3"] == (93.2, 79.6) and ports["J5"] == (3.4, 17)
    for key, x in POWER.items():
        # Terminal lead starts lower, with the pair rising 3 mm before the first bore.
        clear[key] = box(x - 4, x + 4, 89.5, 105, 12.5, 20.5).union(
            box(x - 4, x + 4, 105, 221, 15.5, 20.5)
        )
    clear["antenna"] = box(50, 74, 44, 67, 26.2, 52)
    clear["usb"] = box(46, 69, -13, 3.8, 18, 28).union(box(-120, 47, -10, -4, 20, 26))
    # Tangent quarter turn from (-5,22) to (-13,30) then a straight trunk.
    arc = (
        cq.Workplane(origin=(-5, 30, 9.85))
        .circle(10.5)
        .circle(5.5)
        .extrude(3.3)
        .intersect(box(-16, -5, 19, 30, 9, 14))
    )
    clear["qwiic"] = (
        box(-5, 2.8, 18.5, 25.5, 9.85, 13.15)
        .union(arc)
        .union(box(-15.5, -10.5, 30, 123, 9.85, 13.15))
        .union(box(-16.5, -9.5, 123, 129.6, 9.85, 13.15))
    )
    mux = positions("mux")
    assert mux["J1"] == (38.7, 25)
    for i in range(2, 6):
        u, v = mux[f"J{i}"]
        assert u == 3.3
        x = v - 38
        clear[f"mux_J{i}"] = box(x - 3.5, x + 3.5, 170.4, 189, 9.85, 13.15)
    # Motion header centre positions in the sled frame. All sit 1 mm lower.
    for i, x, y, pins in [
        (3, -83.2, 84, 4),
        (4, -47.5, 84, 4),
        (5, -103.75, 53, 2),
        (6, -103.5, 63.5, 3),
        (9, -99.5, 26.5, 3),
    ]:
        clear[f"motion_J{i}"] = block(x, y, 30.2, 5.2 + 2.5 * (pins - 1), 7, 28.8)
    clear["motion_J7"] = box(-126, -112.4, 34.5, 43.5, 8.85, 12.15)
    clear["motion_J8"] = block(-29.46, 56, 30.95, 8.4, 3.4, 27.3)
    return clear


def read_step(board, path):
    if board == "motion":
        result = {
            f"motion_body_{i}": cq.Workplane().add(p.translate((-113, 20, 7)))
            for i, p in enumerate(cq.importers.importStep(str(path)).solids().vals())
        }
        if len(result) != 62:
            raise ValueError(("motion STEP changed", len(result)))
        for x in (-98.5, -61):
            if not any(
                abs((b.xmin + b.xmax) / 2 - x) < 0.5 and abs(b.ymax - 89) < 0.01
                for b in [p.val().BoundingBox() for p in result.values()]
            ):
                raise ValueError(("motion terminal moved", x))
        print("motion", len(result), "bodies including substrate", flush=True)
        return result
    left, front, w, h, _, d, holes = BOARDS[board]
    parts = {}
    pcb = None
    for i, part in enumerate(cq.importers.importStep(str(path)).solids().vals()):
        if board == "mux":
            part = part.rotate((0, 0, 0), (0, 0, 1), -90).translate(
                (left, front + h, HEIGHT)
            )
        else:
            part = part.translate((left, front, HEIGHT))
        b = part.BoundingBox()
        if abs(b.xlen - w) < 0.01 and abs(b.ylen - h) < 0.01:
            assert (
                pcb is None and abs(b.xmin - left) < 0.01 and abs(b.ymin - front) < 0.01
            )
            pcb = part
            for x, y in holes:
                if drill(x, y, d - 0.03).val().intersect(pcb).Volume() > 1e-6:
                    raise ValueError(("hole mismatch", board, x, y))
        else:
            parts[f"{board}_component_{i}"] = cq.Workplane().add(part)
    expected = {"transport": 106, "mux": 16}
    if pcb is None or len(parts) != expected[board]:
        raise ValueError(
            (board, len(parts), "Check KICAD9_3DMODEL_DIR or revised assembly")
        )
    print(
        board,
        len(parts),
        "component bodies, minimum lead clearance",
        round(min(p.val().BoundingBox().zmin for p in parts.values()), 3),
        flush=True,
    )
    if board == "transport":
        # Locate the A2 pull-ups by their actual model centres. Check the
        # neighbouring bodies and the overhanging Pico WH including sockets.
        boxes = {k: part.val().BoundingBox() for k, part in parts.items()}
        for ref in ("R50", "R51"):
            target = T["PARTS"][ref]
            (key,) = [
                k
                for k, b in boxes.items()
                if abs((b.xmin + b.xmax) / 2 - left - target.x) < 0.01
                and abs((b.ymin + b.ymax) / 2 - front - h + target.y) < 0.01
            ]
            b = boxes[key]
            near = {
                k: p
                for k, p in parts.items()
                if k != key
                and boxes[k].xmin <= b.xmax + 3
                and boxes[k].xmax >= b.xmin - 3
                and boxes[k].ymin <= b.ymax + 3
                and boxes[k].ymax >= b.ymin - 3
            }
            gap = min(parts[key].val().distance(p.val()) for p in near.values())
            # J1 and J2 span 17.78 mm about x60. Reserve 26 mm overall.
            pico_gap = left + 47 - b.xmax
            print(
                ref,
                "component and Pico envelope gaps (mm)",
                round(gap, 3),
                round(pico_gap, 3),
                flush=True,
            )
            if gap < 0.25 or pico_gap <= 0:
                raise ValueError((ref, gap, pico_gap))
    return parts


def pairs(new, old=None):
    """Candidate pairs from bounding boxes, then exact positive common volume."""
    a = list(new.items())
    b = list(old.items()) if old is not None else a
    bounds = {n: p.val().BoundingBox() for n, p in a + b}
    for i, (n, p) in enumerate(a):
        s = bounds[n]
        for m, q in b if old is not None else b[:i]:
            t = bounds[m]
            if (
                s.xmin >= t.xmax - 1e-5
                or t.xmin >= s.xmax - 1e-5
                or s.ymin >= t.ymax - 1e-5
                or t.ymin >= s.ymax - 1e-5
                or s.zmin >= t.zmax - 1e-5
                or t.zmin >= s.zmax - 1e-5
            ):
                continue
            vol = p.val().intersect(q.val()).Volume()
            if vol > 1e-5:
                raise ValueError((n, m, vol))


def sensors():
    return (
        {"site_" + k: block(*v) for k, v in PAPER["SITES"].items()}
        | PAPER["pocket"]()
        | {"bracket_" + k: p for k, (p, _) in PAPER["brackets"]().items()}
        | {"light_" + k: p for k, p in PAPER["paths"]().items()}
    )


def audit(items, components):
    fixed, mount = hardware(items)
    clear = envelopes()
    pairs(mount | clear)
    pairs({n: p for n, p in (mount | clear).items() if n not in BOARDS}, components)
    return fixed, mount, clear


def drill_guide(clear):
    """A4 top view, aligned to the base centreline and front edge."""
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">',
        '<rect width="210" height="297" fill="#fff"/>',
        '<g font-family="sans-serif" font-size="3.35" fill="#132f40">',
        '<text x="12" y="12" font-size="5" font-weight="bold">OpenPlotter   /   Transport + mux</text>',
        '<text x="12" y="19">Base top, A4 actual size   •   8 through holes only   •   rear at top</text>',
        '<path d="M136 9v6m0 -3h50m0 -3v6" stroke="#132f40" stroke-width=".25"/>',
        '<text x="161" y="19" text-anchor="middle">Check 50 mm</text>',
    ]
    x0, y0 = 68, 235

    def rect(x, y, w, h, fill):
        out.append(
            f'<rect x="{x0 + x:g}" y="{y0 - y - h:g}" width="{w:g}" height="{h:g}" fill="{fill}"/>'
        )

    for y in (-35, 106, 192):
        rect(-59, y, 192, 12, "#f2ede0")
    for x, y, w, h, size, _, holes in BOARDS.values():
        rect(x, y, w, h, "#d5ece9")
    for k, p in clear.items():
        b = p.val().BoundingBox()
        if k == "usb":
            rect(-59, -10, 105, 6, "#d7e1e8")
            rect(46, -13, 23, 16.8, "#d7e1e8")
        elif k == "qwiic":
            out.append(
                '<path d="M70 213H63a8 8 0 0 1 -8 -8V106" fill="none" stroke="#85bbc9" stroke-width="5"/>'
            )
        elif b.xmin >= -59 and not k.startswith("motion_"):
            rect(
                b.xmin,
                b.ymin,
                b.xlen,
                min(b.ymax, 210) - b.ymin,
                "#f8c998" if k == "antenna" else "#aacbd5",
            )
    for x, y, w, h, size, _, holes in BOARDS.values():
        for a, b in holes:
            out.append(
                f'<g transform="translate({x0 + a:g} {y0 - b:g})" fill="#fff" stroke="#102b37" stroke-width=".18"><circle r="{(size + 0.5) / 2:g}"/><path d="M-3.25 0H3.25M0 -3.25V3.25"/></g>'
            )
    out.extend(
        [
            '<path d="M68 25V275" stroke="#405769" stroke-width=".18" stroke-dasharray="2 1"/>',
            '<path d="M9 25H201M9 275H201M68 272v6" stroke="#132f40" stroke-width=".28"/>',
            '<text x="86" y="83" font-size="5" font-weight="bold">MUX   /   4 × Ø3 mm</text>',
            '<text x="86" y="91">Input faces the front.</text>',
            '<text x="86" y="99">Blue marks cable reservations.</text>',
            '<text x="12" y="125">X = 0   →</text>',
            '<text x="96" y="125">Centre support   /   Y112</text>',
            '<text x="83" y="140" font-size="5" font-weight="bold">TRANSPORT   /   4 × Ø3.5 mm</text>',
            '<text x="130" y="181" text-anchor="middle">Antenna</text>',
            '<text x="130" y="241" text-anchor="middle">USB</text>',
            '<text x="87" y="264">Front support</text>',
            '<text x="68" y="285" text-anchor="middle">Align with midpoint of front edge</text>',
            '<text x="197" y="285" text-anchor="end">Use the crosshairs only</text>',
            "</g></svg>",
        ]
    )
    (OUT / "base.svg").write_text("\n".join(out) + "\n")


def publish(fixed, mount, clear):
    OUT.mkdir(exist_ok=True)
    for n, s in {
        "post_m3": post(3),
        "post_m2_5": post(2.5),
        **{n: on_bed(fixed[n], "front") for n in ("backL", "backR")},
    }.items():
        path = OUT / (n + ".stl")
        cq.exporters.export(s, str(path), tolerance=0.02, angularTolerance=0.1)
        check_stl(path)
    model = cq.Assembly(name="BoardMounts")
    for group, colour in ((fixed, "burlywood"), (mount, "teal"), (clear, "orange")):
        for n, p in group.items():
            if not p.val().isValid() or len(p.val().Solids()) != 1:
                raise ValueError(("invalid solid", n))
            model.add(p, name=n, color=cq.Color(colour))
    dest = OUT / "mount.step"
    model.export(str(dest))
    shapes = cq.importers.importStep(str(dest)).solids().vals()
    expected = len(fixed) + len(mount) + len(clear)
    if len(shapes) != expected or not all(s.isValid() for s in shapes):
        raise ValueError((len(shapes), expected))
    drill_guide(clear)
    print("Verified", len(shapes), "STEP solids and 4 bed-oriented meshes", flush=True)


def main():
    components = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name in (*BOARDS, "motion"):
            step = Path(tmp) / (name + ".step")
            subprocess.run(
                [
                    "kicad-cli",
                    "pcb",
                    "export",
                    "step",
                    "--subst-models",
                    "--drill-origin",
                    "-o",
                    str(step),
                    str(HERE.parent / name / (name + ".kicad_pcb")),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            components.update(read_step(name, step))
    extra = sensors()
    for pose in ("draw", "registered", "handoff", "eject"):
        items = PANEL["install"](shelf.build(**integration.POSES[pose]))
        if pose == "eject":
            del items["sheet"]
        if pose == "draw":
            fixed, mount, clear = audit(items, components)
            check = mount | clear | components
            pairs(check, extra)
            for k, p in (
                ("qwiic", items["sled"][0]),
                ("J13", items["sensor_holder"][0]),
                ("J28", extra["bracket_right_sled"]),
                ("antenna", items["deck"][0]),
            ):
                print(
                    k,
                    "clearance (mm)",
                    round(clear[k].val().distance(p.val()), 3),
                    flush=True,
                )
        # Retain the slide-out sled and screws, replace the DLC assembly and barrel input.
        legacy = {
            "dlc32",
            "dc_socket",
            "usb_socket",
            "tf_socket",
            "driver_zone",
            "loom_zone",
            "dc_plug_allowance",
            "dc_wire_allowance",
            "dc_inlet_allowance",
        }
        obstacles = {k: v[0] for k, v in items.items() if k not in legacy} | fixed
        pairs(check, obstacles)
        print(
            pose,
            len(check),
            "probes against",
            len(obstacles) + len(extra),
            "surroundings",
            flush=True,
        )
    publish(fixed, mount, clear)


if __name__ == "__main__":
    main()
