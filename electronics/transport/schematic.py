"""Write editable KiCad 9 single-sheet symbols and explicit, named connections."""

import json
import subprocess
import uuid
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from design import PARTS


def uid(s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "openplotter/transport/A/" + s))


ROOT = uid("root")
BASE = "transport"


def font(size=1.05, hidden=False, align=""):
    justify = f"(justify {align})" if align else ""
    return f"(effects (font (size {size} {size})) {justify} {'(hide yes)' if hidden else ''})"


def line(x1, y1, x2, y2, w=0.24):
    return f"(polyline (pts (xy {x1} {y1}) (xy {x2} {y2})) (stroke (width {w})(type default)) (fill(type none)))"


def box(w, h):
    return f"(rectangle(start {-w} {h})(end {w} {-h})(stroke(width 0.22)(type default))(fill(type background)))"


def pin_no(p, i):
    return "MP" if p.ref == "J5" and i == 4 else str(i + 1)


def package(p):
    # left/right topology or two-terminal passive. Local Y is upwards.
    n = len(p.nets)
    if p.kind in ("R", "C", "CP", "D"):
        coords = [(-5.08, 0), (5.08, 0)]
        w, h = 2.54, 1.0
        art = box(w, h)
        if p.kind in ("C", "CP"):
            art = line(-2.54, 0, -0.55, 0) + line(0.55, 0, 2.54, 0)
            for sign in (-1, 1):
                art += line(0.55 * sign, -1.45, 0.55 * sign, 1.45, 0.35)
            if p.kind == "CP":
                art += line(-1.9, 0.9, -0.9, 0.9) + line(-1.4, 0.4, -1.4, 1.4)
        if p.kind == "D":
            art = (
                line(-2.54, 0, -1.1, 0)
                + line(1.1, 0, 2.54, 0)
                + line(-1.1, -1.5, -1.1, 1.5)
            )
            art += (
                line(-1.1, 0, 1.1, 1.5)
                + line(1.1, 1.5, 1.1, -1.5)
                + line(1.1, -1.5, -1.1, 0)
            )
    else:
        count = (n + 1) // 2 if n > 5 and p.kind != "J" else n
        w = 10.16 if count > 4 or p.ref == "J5" else 5.08
        h = 1.27 * (count + 1)
        coords = [(-w - 2.54, (count - 1 - 2 * i) * 1.27) for i in range(count)]
        coords += [(w + 2.54, (2 * i - count + 1) * 1.27) for i in range(n - count)]
        art = box(w, h)
    return coords, h, art


def grid(z):
    return round(round(z / 1.27) * 1.27, 4)


def write_schematic():
    library = []
    objects = []

    def title(s, x, y, size=1.55):
        objects.append(
            f'(text "{s}" (exclude_from_sim no)(at {x} {y} 0) {font(size, False, "left")}(uuid "{uid(s)}"))'
        )

    for i, (s, x, y) in enumerate(
        [
            ("PICO WH   /   removable, USB at board front", 24, 26),
            ("POWER   /   independent logic and switched actuator feeds", 24, 131),
            ("MOTORS   /   current chopping, separate faults", 24, 222),
            ("SENSING   /   3.3 V only", 245, 26),
            ("LIMITS   /   dry contacts", 337, 26),
            ("BIAS   /   active low", 410, 26),
            ("BEAMS   /   open drain", 481, 26),
            ("SERVO OUTPUTS   /   5 V buffered, disabled at reset", 407, 239),
        ]
    ):
        title(f"{i + 1:02d}   {s}", x, y)
    title(
        "OPENPLOTTER    /    TRANSPORT     +     FIXED POCKET OR FOLDING WINGS",
        24,
        17,
        2.4,
    )
    title(
        "3V3 = pico supply.  Seat adapter on J7 replaces both wing servos.  J10 monitors fit and clearance in pocket mode.",
        24,
        389,
        1.45,
    )
    title(
        "J14 is feedback only.  Disconnect the actuator feed externally.  GP13 enables both bridges and both buffer banks.",
        24,
        396,
        1.45,
    )
    for x1, y1, x2, y2 in [
        (19, 21, 234, 124),
        (19, 126, 234, 217),
        (19, 219, 234, 380),
        (237, 21, 328, 384),
        (331, 21, 399, 264),
        (401, 21, 473, 224),
        (475, 21, 575, 224),
        (401, 229, 575, 372),
        (331, 267, 399, 372),
    ]:
        objects.append(
            f'(rectangle(start {x1} {y1})(end {x2} {y2})(stroke(width 0.22)(type default))(fill(type none))(uuid "{uid(str(x1) + str(y1))}"))'
        )
    for x, y, t in [
        (
            29,
            38,
            "J1 pin 1 receives Pico pin 1.   J2 pin 1 receives Pico pin 21.   Leave VBUS isolated.",
        ),
        (
            29,
            44,
            "Motion feedback uses the external I2C multiplexer on J5.   GP1, GP3, GP5 and GP7 are spare.",
        ),
        (
            29,
            51,
            "Keep metal and cables away from the antenna.   Prefer wired USB for the first trials.",
        ),
        (
            27,
            182,
            "Connect the fused actuator input to J3.   Q1 drain faces supply, gate goes to ground.",
        ),
        (
            27,
            188,
            "Supply J4 separately at 5.1 V or use USB for logic.   Grounds are common.",
        ),
        (27, 284, "A = picker     B = separator"),
        (27, 290, "Sense target 0.20 V / 0.20 ohm"),
        (27, 363, "A = relay     B = exit"),
        (27, 369, "Swap leads at the load to reverse."),
        (244, 40, "TCA9535 at 0x20.   Read both ports."),
        (244, 46, "Leave all 16 pins configured as inputs."),
        (244, 52, "J5 to the four-channel multiplexer."),
        (244, 58, "Do not add pull-ups without a bus check."),
        (244, 214, "J6 needs a conditioned 0 to 3.3 V input."),
        (244, 329, "Seat data on GP10, clock on GP11."),
        (336, 276, "J23 to J25 supply the extra emitters."),
        (336, 282, "GP13 high pulls DISABLE low through Q2."),
        (
            407,
            246,
            "Each 1k resistor feeds the corresponding 3-pin servo header.  GND on pin 1.",
        ),
        (
            407,
            366,
            "Use a separate supply for a high-torque grip actuator.  Omit pin 2 of J34 then.",
        ),
    ]:
        title(t, x, y, 1.13)
    for p in PARTS.values():
        x, y = map(grid, p.sch)
        ref = p.ref
        coords, h, art = package(p)
        fields = [
            ("Reference", ref),
            ("Value", p.value),
            ("Footprint", p.fp),
            ("Datasheet", f"https://www.lcsc.com/product-detail/{p.code}.html"),
            ("MPN", p.mpn),
            ("LCSC", p.code),
        ]

        def props(global_coords, fields=fields, x=x, y=y, h=h):
            out = ""
            for i, (field, value) in enumerate(fields):
                a, b = (x, y) if global_coords else (0, 0)
                off = (h + 1.6 if not i else -h - 1.6) if i <= 1 else 0
                b += -off if global_coords else off
                out += f'(property "{field}" "{value}" (at {a} {b:.3f} 0){font(1.05, i > 1)})'
            return out

        legs = links = ""
        for i, (dx, dy) in enumerate(coords):
            num = pin_no(p, i)
            name = p.pins[i]
            typ = p.types[i]
            if (ref, num) in [("J2", "16"), ("J1", "3"), ("Q1", "1")]:
                typ = "power_out"
            elif p.kind == "J" and name.startswith("GP"):
                typ = "bidirectional"
            legs += f'(pin {typ} line(at {dx:.3f} {dy:.3f} {0 if dx < 0 else 180})(length 2.54)(name "{name}" {font(0.95)})(number "{num}" {font(0.85)}))'
            links += f'(pin "{num}" (uuid "{uid(ref + ":" + num)}"))'
            nx, ny = round(x + dx, 3), round(y - dy, 3)
            net = p.nets[i]
            if not net:
                objects.append(
                    f'(no_connect(at {nx} {ny})(uuid "{uid(ref + "nc" + num)}"))'
                )
                continue
            far = round(nx + (2.54 if dx > 0 else -2.54), 3)
            objects.append(
                f'(wire(pts(xy {nx} {ny})(xy {far} {ny}))(stroke(width 0)(type default))(uuid "{uid(ref + "wire" + num)}"))'
            )
            objects.append(
                f'(label "{net}"(at {far} {ny} {180 if dx < 0 else 0}){font(1.0, False, "right bottom" if dx < 0 else "left bottom")}(uuid "{uid(ref + "label" + num)}"))'
            )
        hidden = (
            "(pin_numbers(hide yes))(pin_names(hide yes))"
            if p.kind not in ("IC", "J")
            else "(pin_names(offset 1.016))"
        )
        key = f"OP_{ref}"
        library.append(
            f'(symbol "Transport:{key}" {hidden}(exclude_from_sim no)(in_bom yes)(on_board yes){props(False)}(symbol "{key}_0_1" {art})(symbol "{key}_1_1" {legs})(embedded_fonts no))'
        )
        objects.append(
            f'(symbol(lib_id "Transport:{key}")(at {x} {y} 0)(unit 1)(exclude_from_sim no)(in_bom yes)(on_board yes)(dnp no)(uuid "{uid(ref)}"){props(True)}{links}(instances(project "transport"(path "/{ROOT}"(reference "{ref}")(unit 1)))))'
        )
    lib = "\n".join(library)
    Path("transport.kicad_sym").write_text(
        '(kicad_symbol_lib(version 20241209)(generator "openplotter")\n'
        + lib.replace('symbol "Transport:', 'symbol "')
        + "\n)"
    )
    Path("sym-lib-table").write_text(
        '(sym_lib_table (version 7)(lib(name "Transport")(type "KiCad")(uri "${KIPRJMOD}/transport.kicad_sym")(options "")(descr "OpenPlotter Rev A2")))\n'
    )
    Path("transport.kicad_sch").write_text(
        f'''(kicad_sch(version 20250114)(generator "openplotter")(uuid "{ROOT}")(paper "A2")
    (title_block(title "OpenPlotter / auxiliary transport")(rev "A2")(company "Offline engineering prototype"))
    (lib_symbols {lib})\n'''
        + "\n".join(objects)
        + '\n(sheet_instances(path "/"(page "1")))(embedded_fonts no))\n'
    )
    pro = json.loads(Path("/usr/share/kicad/template/kicad.kicad_pro").read_text())
    pro["meta"]["filename"] = "transport.kicad_pro"
    pro["board"]["design_settings"]["rules"] = {
        "min_clearance": 0.16,
        "min_track_width": 0.18,
        "min_hole_clearance": 0.22,
        "min_hole_to_hole": 0.25,
        "min_via_diameter": 0.6,
        "min_through_hole_diameter": 0.3,
        "min_copper_edge_clearance": 0.4,
        "min_text_height": 0.8,
        "min_text_thickness": 0.12,
    }
    pro["net_settings"]["classes"] = [
        {
            "name": "Default",
            "clearance": 0.20,
            "track_width": 0.2,
            "via_diameter": 0.6,
            "via_drill": 0.3,
        }
    ]
    pro["net_settings"]["meta"]["version"] = 4
    pro["sheets"] = [[ROOT, ""]]
    Path("transport.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n")


def netlist():
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "net.xml"
        subprocess.run(
            [
                "kicad-cli",
                "sch",
                "export",
                "netlist",
                "--format",
                "kicadxml",
                "-o",
                path,
                "transport.kicad_sch",
            ],
            check=True,
        )
        tree = ElementTree.parse(path)
    assignment = {}
    for net in tree.iter("net"):
        for node in net.findall("node"):
            key = node.get("ref"), node.get("pin")
            assert key not in assignment, key
            assignment[key] = net.get("name")
    for p in PARTS.values():
        for i, n in enumerate(p.nets):
            found = assignment[p.ref, pin_no(p, i)]
            assert found == "/" + n if n else found.startswith("unconnected-"), (
                p.ref,
                i,
                n,
                found,
            )
    return assignment


if __name__ == "__main__":
    write_schematic()
    netlist()
