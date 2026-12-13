"""Removable low-voltage controller sled. Check both cabinets in assembly coordinates."""

from math import hypot, radians, sqrt

import cadquery as cq
from batch import assembled
from case import cabinet_frame, on_bed
from release import TRAVEL, Y, Z, release, twist
from rig import OUT, block, check, round_x
from sweep import prove
from verify import check_stl

RISER_X = (-81, 24, 111)
CLIPS = ((-138, 52), (-180, 113.5))

DEST = OUT / "electrics"
# PCB with the DC, USB and TF edge toward the front of the plotter.
LEFT, FRONT = -113, 20
BOARD_X, BOARD_Y = 90, 70
POST_Z, PCB_T = 7, 1.6
TOP = POST_Z + PCB_T
HEIGHT = TOP + 25
PORT_DC, PORT_USB, PORT_TF = (LEFT + x for x in (20.22, 35.8, 62.01))
HOLES = tuple((LEFT + x, FRONT + y) for x in (4, 86) for y in (4, 66))
FIXINGS = tuple((x, y) for x in (-120, -16) for y in (22, 88))
# If printed, tap the pilots after checking dimensions on a coupon.


def cylinder(x, y, bottom, height, diameter):
    return (
        cq.Workplane("XY", origin=(x, y, bottom)).circle(diameter / 2).extrude(height)
    )


def carrier():
    body = block(-68, 55, 1.5, 116, 82, 3).edges("|Z").fillet(4)
    # A short tongue takes a pull loop. Keep the plug extraction corridor clear.
    tongue = block(-31, 8, 1.5, 19, 18, 3).edges("|Z").fillet(3)
    body = body.union(tongue)
    body = body.cut(cq.Workplane("XY", origin=(-31, 6, -1)).slot2D(11, 4).extrude(5))
    for x, y in HOLES:
        body = body.union(cylinder(x, y, 3, POST_Z - 3, 7))
        body = body.cut(cylinder(x, y, -1, 10, 2.1))
    for x, y in FIXINGS:
        body = body.union(cylinder(x, y, 3, 6, 9))
        body = body.cut(cylinder(x, y, -1, 11, 2.5))
    # Slots in the bottom face reduce the mass without leaving a large opening.
    for x in range(-98, -37, 12):
        body = body.cut(
            cq.Workplane("XY", origin=(x, 55, -1)).slot2D(46, 6, 90).extrude(5)
        )
    # Lace a flat exit bundle through the right margin. Recess the tie below.
    for y in (55, 75):
        body = body.cut(block(-16, y, 1.5, 4, 2.5, 5))
    return body.cut(block(-16, 65, 0.2, 4, 20, 2))


def controller():
    pcb = (
        block(
            LEFT + BOARD_X / 2,
            FRONT + BOARD_Y / 2,
            POST_Z + PCB_T / 2,
            BOARD_X,
            BOARD_Y,
            PCB_T,
        )
        .edges("|Z")
        .fillet(2)
    )
    parts = {"sled": (carrier(), "ink", "flat")}
    for i, (x, y) in enumerate(HOLES):
        pcb = pcb.cut(cylinder(x, y, POST_Z - 1, 4, 3.2))
        screw = cylinder(x, y, TOP - 6, 6, 2).union(cylinder(x, y, TOP, 2, 5))
        parts[f"board_screw_{i}"] = (screw, "grey", None)
    parts["dlc32"] = (pcb, "mint", None)

    def above(label, x, y, width, length, h):
        parts[label] = (block(x, y, TOP + h / 2, width, length, h), "slate", None)

    # Heights, overhangs and rear header group are keep-outs, not detailed parts.
    above("dc_socket", PORT_DC, 26, 10, 16, 11)
    above("usb_socket", PORT_USB, 25, 12, 18, 12)
    above("tf_socket", PORT_TF, 26, 14.8, 16, 3)
    above("driver_zone", -68, 56.5, 74, 43, HEIGHT - TOP)
    above("loom_zone", -68, 88, 74, 20, HEIGHT - TOP)
    return parts


def mounting():
    # Represent the pilot's engaged screw by its core. M3 x 18 from below.
    parts = {}
    for i, (x, y) in enumerate(FIXINGS):
        shank = cylinder(x, y, -12, 18, 2.4)
        parts[f"base_screw_{i}"] = (
            shank.union(cylinder(x, y, -15, 3, 6)),
            "grey",
            None,
        )
    return parts


def power_path():
    """6 mm loom keep-out with tangent 14 mm bends. Input remains external DC."""
    k = 14 / sqrt(2)
    path = (
        cq.Workplane("XY", origin=(0, 0, 14))
        .moveTo(-111, 7)
        .lineTo(-124, 7)
        .threePointArc((-124 - k, 21 - k), (-138, 21))
        .lineTo(-138, 75)
        .threePointArc((-152 + k, 75 + k), (-152, 89))
        .lineTo(-166, 89)
        .threePointArc((-166 - k, 103 - k), (-180, 103))
        .lineTo(-180, 124)
        .threePointArc((-194 + k, 124 + k), (-194, 138))
    )
    lead = cq.Workplane("YZ", origin=(-111, 7, 14)).circle(3).sweep(path)
    # Panel barrel enters the case via the existing hole at Y138 / Z23.
    inlet = round_x(-206.5, 138, 23, 5, 12).union(round_x(-210, 138, 23, 2, 16))
    inlet = inlet.union(block(-199, 138, 20.5, 10, 16, 19))
    plug = block((-111 + PORT_DC + 6) / 2, 9, 14, 111 + PORT_DC + 6, 18, 12)
    return {
        "dc_plug_allowance": (plug, "black", None),
        "dc_wire_allowance": (lead, "sun", None),
        "dc_inlet_allowance": (inlet, "black", None),
    }


def saddle():
    # The screw goes in first, behind a deep counterbore. Thread a narrow
    # zip tie through the transverse slot, then lower the cable into the seat.
    body = block(0, 0, 7, 16, 20, 14).edges("|Z").fillet(2)
    groove = cq.Workplane("XZ", origin=(0, 11, 14)).circle(3.5).extrude(22)
    body = body.cut(groove).cut(block(0, 4.5, 7.5, 18, 4.8, 2.4))
    return body.cut(cylinder(0, -4.5, -1, 17, 3.5)).cut(cylinder(0, -4.5, 4, 12, 7))


def restraint():
    parts = {}
    for i, (x, y) in enumerate(CLIPS):
        parts[f"tie_saddle_{i}"] = (saddle().translate((x, y, 0)), "ink", None)
        shank = cylinder(x, y - 4.5, -8, 12, 2.3)
        fastener = shank.union(cylinder(x, y - 4.5, 4, 2.5, 6))
        parts[f"saddle_screw_{i}"] = (fastener, "grey", None)
    return parts


def riser():
    """Replacement for the 12 mm wood strip at the front of the cabinet."""
    stock = block(0, -29, 26.05, 296, 12, 52.1)
    window = block(-126, -29, 23, 60, 14, 26).edges("|Y").fillet(4)
    part = stock.cut(window)
    for x in RISER_X:
        part = part.cut(cylinder(x, -29, -1, 21, 2.5))
    return part


def riser_mounts():
    # Core and head envelopes of three 3.5 x 30 pan head screws from below.
    return {
        f"riser_screw_{i}": (
            cylinder(x, -29, -12, 30, 2.3).union(cylinder(x, -29, -15.5, 3.5, 7)),
            "grey",
            None,
        )
        for i, x in enumerate(RISER_X)
    }


def riser_screen(old, new):
    """Area of each direct slot projection through the riser region only."""
    slots = (
        cq.Workplane("XZ", origin=(0, -24, 0))
        .pushPoints([(-178 + i * 5, 23) for i in range(16)])
        .slot2D(21, 2.6, 90)
        .extrude(10)
    )
    area = sum(s.Volume() for s in slots.solids().vals()) / 10
    for title, shape, target in (("solid", old, 6.5 / 16), ("relieved", new, 1)):
        blocked = sum(s.Volume() for s in shape.intersect(slots).solids().vals()) / 10
        free = area - blocked
        if abs(free / area - target) > 1e-5:
            raise ValueError(f"{title} riser direct vent area mismatch")
        print(f"{title} riser direct opening {free:.1f} / {area:.1f} mm²")
    # Local wood lip as a cantilever, bending and transverse shear, SI in N, mm.
    force, length, width, depth = 10.0, 52.0, 12.0, 16.1
    e, g = 4000.0, 250.0
    inertia = width * depth**3 / 12
    bend = force * length**3 / (3 * e * inertia)
    shear = force * length / (5 / 6 * g * width * depth)
    stress = force * length * depth / (2 * inertia)
    print(f"lip at {force} N: {bend:.4f} + {shear:.4f} mm, {stress:.3f} MPa")
    if bend + shear > 0.1:
        raise ValueError("lip study exceeds deflection budget")


def drilled(base):
    for x, y in FIXINGS:
        base = base.cut(cylinder(x, y, -13, 14, 3.5))
    for x, y in CLIPS:
        base = base.cut(cylinder(x, y - 4.5, -9, 10, 2.5))
    for x in RISER_X:
        base = base.cut(cylinder(x, -29, -13, 14, 4))
    return base


def expect_gap(first, second, minimum, label):
    d = first.val().distance(second.val())
    if d < minimum - 1e-5:
        raise ValueError(f"{label} only {d:.3f} mm")
    print(f"{label} gap {d:.2f} mm")


def ensure_clear(moving, items):
    """Reject any solid interference across the two sets. Allow mating faces."""
    other = [(name, p.val(), p.val().BoundingBox()) for name, (p, *_) in items.items()]
    for name, (shape, *_) in moving.items():
        obj = shape.val()
        box = obj.BoundingBox()
        for label, part, b in other:
            if any(
                getattr(box, a + "min") >= getattr(b, a + "max") - 1e-6
                or getattr(box, a + "max") <= getattr(b, a + "min") + 1e-6
                for a in "xyz"
            ):
                continue
            if obj.intersect(part).Volume() > 1e-5:
                raise ValueError(f"{name} hits {label}")


def service(items, module):
    # Remove the exit tray. The front apron and throat slide with the riser.
    # Leave the higher fascia, shell sides, deck, gantry and grip shaft in place.
    removed = {
        "apronL",
        "apronR",
        "throatL",
        "throatR",
        "exit_shaft",
        "exit_coverL",
        "exit_coverR",
    }
    fixed = {
        k: v for k, v in items.items() if k not in removed and not k.startswith("tray_")
    }
    riser = fixed.pop("riser_-30")[0].val().BoundingBox()
    end = riser.ymax
    riser_path = block(0, end - 20, riser.zlen / 2, riser.xlen, 40, riser.zlen)
    # The apron and throat share a face. Three 1 mm pads on solid areas
    # leave the vented end free. The envelope extends 40 mm forward.
    front = block(0, -58, 26, 408, 44, 52)
    swept = {"riser_path": (riser_path,), "apron_path": (front,)}
    for x in (-70, 0, 100):
        swept[f"pad_{x}"] = (block(x, -55.5, 23, 30, 41, 34),)
    ensure_clear(swept, fixed | module)
    # Bound the entire moving assembly and pull it by 160 mm along -Y.
    # Cable ties stay on the fixed base, base screws are removed first.
    boxes = [v[0].val().BoundingBox() for v in controller().values()]
    left = min(b.xmin for b in boxes)
    right = max(b.xmax for b in boxes)
    front = min(b.ymin for b in boxes) - 160
    back = max(b.ymax for b in boxes)
    high = max(b.zmax for b in boxes)
    if back - 160 > -40:
        raise ValueError("tray has not cleared the front")
    path = block(
        (left + right) / 2,
        (front + back) / 2,
        high / 2,
        right - left,
        back - front,
        high,
    )
    parked = block(-143, 5, 15, 26, 20, 18)
    ensure_clear({"sled_sweep": (path,), "parked_dc": (parked,)}, fixed | restraint())
    expect_gap(path, parked, 3, "parked DC to sled")
    expect_gap(path, fixed["release_check"][0], 3.5, "release to service sweep")
    expect_gap(path, fixed["shaft"][0], 8, "grit shaft to service sweep")
    # Remove the right angle DC plug straight forward by 14 mm first.
    dc = block((-111 + PORT_DC + 6) / 2, 2, 14, 111 + PORT_DC + 6, 32, 12)
    ensure_clear({"unplug": (dc,)}, fixed | controller() | restraint())
    # Temporary access from the front only, never through the apron.
    usb = block(PORT_USB, -24, 15, 16, 80, 16)
    card = block(PORT_TF, -23, 10, 16, 82, 5)
    for port, opening in (("USB", usb), ("TF", card)):
        ensure_clear({port: (opening,)}, fixed | module)

    # After unplugging, move left below the shaft with up to 10 mm of barrel
    # exposed, then move the connector back to its parking area.
    aside = block((-156 + PORT_DC + 6) / 2, 0, 15, 156 + PORT_DC + 6, 28, 18)
    retract = block(-143, 5.5, 15, 26, 39, 18)
    ensure_clear(
        {"across": (aside,), "park": (retract,)}, fixed | controller() | restraint()
    )
    return swept | {
        "sled": (path,),
        "dc_pull": (dc,),
        "dc_left": (aside,),
        "dc_park": (retract,),
        "usb": (usb,),
        "card": (card,),
    }


def release_compatibility(paths, hardware):
    """Guard the service corridor for all lever and cam angles."""
    ensure_clear(paths, hardware)
    n = 0
    for key in ("lever", "camL", "camR", "jamL", "jamR"):
        obj = hardware[key][0].val()
        box = obj.BoundingBox()
        radius = max(
            hypot(y - Y, z - Z)
            for y in (box.ymin, box.ymax)
            for z in (box.zmin, box.zmax)
        )
        for label, (envelope, *_) in paths.items():
            n += prove(
                lambda angle, obj=obj: twist(obj, angle),
                envelope.val(),
                radians(radius),
                0,
                TRAVEL,
                key + "/" + label,
            )
    expect_gap(paths["apron_path"][0], hardware["lever"][0], 5.9, "handle to apron")
    expect_gap(
        paths["apron_path"][0], hardware["stop_bolt"][0], 40, "stop bolt to apron"
    )
    print(n, "release intervals checked")


def audit():
    module = controller() | power_path() | mounting() | restraint()
    support = {"vented_riser": (riser(), "wood", None)} | riser_mounts()
    check(module | support)
    hardware = release()
    ensure_clear(module | support, hardware)
    for name, factory in (("cabinet", cabinet_frame), ("batch", assembled)):
        print(name, flush=True)
        items = factory()
        if name == "cabinet":
            riser_screen(items["riser_-30"][0], support["vented_riser"][0])
        old = items.pop("riser_-30")
        ensure_clear(module, {"original_riser": old})
        base = drilled(items["base"][0])
        items["base"] = (base, "wood", None)
        items["release_check"] = hardware["crossrod"]
        ensure_clear(module | support, items)
        # The separate low harness reserve can accept a service loop and inline connections.
        corridor = block(54, 52, 18, 128, 92, 30)
        ensure_clear({"harness_allowance": (corridor,)}, items | module | support)
        items["riser_-30"] = support["vented_riser"]
        if name == "batch":
            expect_gap(
                items["x_motor"][0],
                module["dc_wire_allowance"][0],
                11,
                "X motor to DC lead",
            )
        expect_gap(items["deck"][0], module["driver_zone"][0], 18, "deck to driver")
        expect_gap(items["riser_112"][0], module["loom_zone"][0], 7, "riser to plugs")
        paths = service(items, module)
        if name == "batch":
            release_compatibility(paths, hardware)
    return module | support, base


def guide():
    """True-size top-view templates for both base corners and the left riser end."""
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">',
        "<title>OpenPlotter removable controller drill guide</title>",
        '<g font-family="DejaVu Sans,sans-serif" font-size="3.5" fill="#163149">',
        '<text x="12" y="14" font-size="5" font-weight="bold">OPENPLOTTER    /    CONTROLLER</text>',
        '<text x="198" y="14" text-anchor="end">A4    /    print 100%    /    mm</text>',
        '<path d="M10 22H198V183H10Z M12 197H198V225H12Z" stroke="#163149" fill="none" stroke-width=".25"/>',
        '<path d="M22 54V154M19 54H25M19 154H25" fill="none" stroke="#163149" stroke-width=".25"/>',
        '<text transform="translate(19,104) rotate(-90)" text-anchor="middle">100 mm</text>',
        '<text x="103" y="32" font-weight="bold">LEFT   /   base top face</text>',
        '<text x="103" y="39">Align left edge and front edge.</text>',
        '<text x="103" y="49">A    Ø3.5 through   /   sled</text>',
        '<text x="103" y="56">B    Ø2.5 pilot, 9 deep   /   cable saddles</text>',
        '<text x="103" y="63">C    Ø4 through   /   removable riser</text>',
        '<text x="103" y="72">Check pilot sizes in scrap first.</text>',
        '<text x="103" y="79">Centre-punch the wood through this sheet.</text>',
        '<text x="103" y="86">Remove the paper before drilling.</text>',
        '<text x="105" y="159" text-anchor="middle">Front edge of 400 × 250 base</text>',
        '<text x="190" y="204" text-anchor="end" font-weight="bold">RIGHT   /   base top face</text>',
        '<text x="190" y="214" text-anchor="end">Align right edge and front edge.</text>',
        '<text x="105" y="222" text-anchor="middle">Front edge</text>',
        '<path d="M12 235.9H86M12 235.9V288H86" stroke="#163149" stroke-width=".25" fill="none"/>',
        '<path d="M12 252H60A4 4 0 0 1 64 256V274A4 4 0 0 1 60 278H12" stroke="#bf491e" stroke-width=".3" fill="#faeadf"/>',
        '<text x="18" y="245" font-weight="bold">RISER   /   front face</text>',
        '<text x="18" y="262">Remove shaded area</text>',
        '<text x="18" y="269">52 × 26   /   R4</text>',
        '<text x="18" y="285">Bottom edge</text>',
        '<text x="96" y="243" font-weight="bold">Riser stock   /   296 × 12 × 52.1</text>',
        '<text x="96" y="251">Align notch to bottom and left edges.</text>',
        '<text x="96" y="259">Transfer C centres through the base.</text>',
        '<text x="96" y="267">Mark the riser underside, then pilot.</text>',
        '<path d="M96 281H196M96 278V284M196 278V284" fill="none" stroke="#163149" stroke-width=".3"/>',
        '<text x="146" y="277" text-anchor="middle">100 mm   /   verify before use</text>',
    ]
    for label, diameter, points in (
        ("A", 3.5, FIXINGS),
        ("B", 2.5, [(x, y - 4.5) for x, y in CLIPS]),
        ("C", 4, [(x, -29) for x in RISER_X]),
    ):
        for x, y in points:
            u, v = (
                (10 + x + 200, 183 - y - 40) if x < 0 else (198 + x - 200, 225 - y - 40)
            )
            if not 15 <= u <= 195:
                raise ValueError("template point outside print area")
            svg.append(
                f'<g transform="translate({u} {v})"><circle r="{diameter / 2}" stroke="#bf491e" stroke-width=".25" fill="none"/>'
                f'<path d="M-3 0H3M0 -3V3" stroke="#163149" stroke-width=".15"/>'
                f'<text x="-1.2" y="-4">{label}</text></g>'
            )
    (DEST / "drilling.svg").write_text(
        "\n".join([*svg, "</g></svg>", ""]), encoding="utf-8"
    )


def export():
    module, base = audit()
    DEST.mkdir(exist_ok=True)
    guide()
    for name, part in (("sled", module["sled"][0]), ("tie_saddle", saddle())):
        path = DEST / f"{name}.stl"
        cq.exporters.export(on_bed(part, "flat"), str(path), tolerance=0.025)
        check_stl(path)
        cq.exporters.export(part, str(path.with_suffix(".step")))
    cq.exporters.export(module["vented_riser"][0], str(DEST / "vented_riser.step"))
    model = cq.Assembly(name="OpenPlotterDLC32")
    model.add(base, name="base_drill_reference")
    for name, (p, *_) in module.items():
        model.add(p, name=name)
    dest = DEST / "electrics.step"
    model.export(str(dest))
    shapes = cq.importers.importStep(str(dest)).solids().vals()
    if len(shapes) != len(module) + 1 or not all(s.isValid() for s in shapes):
        raise ValueError("STEP re-import failed")
    print(len(shapes), "solids in controller study")


if __name__ == "__main__":
    export()
