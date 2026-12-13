"""Build editable single-sheet KiCad 9 schematics with the same pin identities as the board."""

from collections import defaultdict
from dataclasses import dataclass
import json

from board import uid


def q(value):
    return json.dumps(str(value), ensure_ascii=False)


def at(x, y, a=0):
    return f"(at {x:.4f} {y:.4f} {a})"


def style(size=1.27, align="", hide=False):
    return (
        f"(effects (font (size {size} {size}))"
        + (f" (justify {align})" if align else "")
        + (" (hide yes)" if hide else "")
        + ")"
    )


def field(name, value, x, y, hide=False, align="", size=1.27):
    return f"(property {q(name)} {q(value)} {at(x, y)} {style(size, align, hide)})"


def box(x, y, w, h, fill="background"):
    return f"(rectangle (start {x} {y}) (end {x + w} {y + h}) (stroke (width 0.254) (type default)) (fill (type {fill})))"


def line(points):
    return (
        "(polyline (pts "
        + " ".join(f"(xy {x} {y})" for x, y in points)
        + ") (stroke (width 0.254) (type default)) (fill (type none)))"
    )


@dataclass
class Device:
    name: str
    prefix: str
    pins: dict
    art: str
    top: float
    bottom: float
    half: float
    simple: bool = False

    def source(self, library=False):
        name = self.name if library else "OP:" + self.name
        text = (
            f"(symbol {q(name)} (pin_names (offset 0.762)"
            + (" (hide yes)" if self.simple else "")
            + ")"
        )
        if self.simple:
            text += " (pin_numbers (hide yes))"
        text += " (exclude_from_sim no) (in_bom yes) (on_board yes)"
        for n, v, a in (
            ("Reference", self.prefix, self.top + 2.54),
            ("Value", self.name, self.bottom - 2.54),
            ("Footprint", "", 0),
            ("Datasheet", "", 0),
            ("Description", "", 0),
        ):
            text += field(n, v, 0, a, not v)
        text += f' (symbol "{self.name}_0_1" {self.art}) (symbol "{self.name}_1_1"'
        for i, (label, kind, x, y, angle, length) in self.pins.items():
            text += f"(pin {kind} line {at(x, y, angle)} (length {length})(name {q(label)} {style(1.1)}) (number {q(i)} {style(1.1)}))"
        return text + "))"


def chip(name, left, right, width=20.32, prefix="U"):
    # Entries are (pad number, label, KiCad pin type). None reserves a row.
    n = max(len(left), len(right))
    top = (n + 1) * 1.27
    pins = {}
    for s, entries in ((-1, left), (1, right)):
        for i, record in enumerate(entries):
            if not record:
                continue
            num, label, kind = record
            if str(num) in pins:
                raise ValueError(name + " duplicate pin " + str(num))
            pins[str(num)] = (
                label,
                kind,
                s * (width / 2 + 5.08),
                top - 2.54 * (i + 1),
                0 if s < 0 else 180,
                5.08,
            )
    return Device(
        name, prefix, pins, box(-width / 2, -top, width, 2 * top), top, -top, width / 2
    )


def connector(name, labels, *, source=(), start=1, width=17.78):
    return chip(
        name,
        [
            (j, label, "power_out" if j in source else "passive")
            for j, label in enumerate(labels, start)
        ],
        [],
        width,
        "J",
    )


def passive(name):
    pins = {
        "1": ("~", "passive", -5.08, 0, 0, 2.54),
        "2": ("~", "passive", 5.08, 0, 180, 2.54),
    }
    if name == "R":
        art = box(-2.54, -1.016, 5.08, 2.032, "none")
    elif name in ("C", "CP"):
        art = "".join(
            line([(s * 2.54, 0), (s * 0.508, 0)])
            + line([(s * 0.508, -1.778), (s * 0.508, 1.778)])
            for s in (-1, 1)
        )
        if name == "CP":
            art += line([(-1.8, 0.9), (-1.8, 1.9)]) + line([(-2.3, 1.4), (-1.3, 1.4)])
    elif name in ("D", "LED"):
        art = (
            line([(-2.54, 0), (2.54, 0)])
            + line([(-1.27, -1.27), (-1.27, 1.27)])
            + line([(-1.27, 0), (1.27, -1.27), (1.27, 1.27), (-1.27, 0)])
        )
        if name == "LED":
            for x in (0.2, 1.3):
                art += line([(x, -0.9), (x + 0.95, -1.85), (x + 0.45, -1.85)])
    elif name == "SW":
        art = line([(-2.54, 0), (1.85, 1.9)])
    elif name == "L":
        art = line([(-2.54, 0), (-1.27, 1.27), (0, -1.27), (1.27, 1.27), (2.54, 0)])
    else:
        raise ValueError(name)
    return Device(
        name,
        {"LED": "D", "CP": "C"}.get(name, name),
        pins,
        art,
        1.78,
        -1.78,
        2.54,
        True,
    )


def mechanical():
    return Device(
        "Mount",
        "H",
        {},
        "(circle (center 0 0) (radius 1.905) (stroke (width 0.35) (type default)) (fill (type none)))",
        1.91,
        -1.91,
        1.91,
        True,
    )


def note(board, x, y, message, h=1.5):
    board.additions.append(
        f'(text {q(message)} (exclude_from_sim no) {at(x, y)} {style(h, "left")} (uuid "{uid(board.name + str((x, y, message)))}"))'
    )


def draw(b):
    name = b.name
    types = {}
    lines = []
    endpoints = defaultdict(list)
    for ref, (model, x, y) in b.models.items():
        if model.name in types and types[model.name] != model:
            raise ValueError("conflicting symbol: " + model.name)
        types[model.name] = model
        if set(model.pins) != set(b.pins[ref]):
            raise ValueError(f"{ref} {set(model.pins) ^ set(b.pins[ref])}")
        part = b.parts[ref]
        stem = name + "/" + ref
        include = "yes" if part.lcsc else "no"
        obj = f'(symbol (lib_id "OP:{model.name}") {at(x, y)} (unit 1) (exclude_from_sim no) (in_bom {include}) (on_board yes) (dnp no) (uuid "{uid(stem)}")'
        obj += field("Reference", ref, x, y - model.top - 1.9)
        obj += field("Value", part.value, x, y - model.bottom + 1.9, size=1.1)
        for tag, value in [
            ("Footprint", part.footprint),
            ("Datasheet", part.datasheet),
            ("Description", part.mpn),
            ("LCSC", part.lcsc),
            ("MPN", part.mpn),
        ]:
            obj += field(tag, value, x, y, True)
        for pin, (_, _, dx, dy, angle, _) in model.pins.items():
            base = f"{stem}.{pin}"
            obj += f'(pin {q(pin)} (uuid "{uid(base)}"))'
            net = b.pins[ref][pin]
            xx, yy = round(x + dx, 5), round(y - dy, 5)
            if not net:
                lines.append(
                    f'(no_connect {at(xx, yy)[:-3]}) (uuid "{uid(base + "-nc")}"))'
                )
                continue
            direction = -1 if angle == 0 else 1
            stop = round(xx + direction * 2.54, 5)
            end = f"(xy {stop} {yy})"
            lines.append(
                f'(wire (pts (xy {xx} {yy}) {end}) (stroke (width 0) (type default)) (uuid "{uid(base + "-wire")}"))'
            )
            endpoints[net].append(base)
            lines.append(
                f'(global_label {q(net)} (shape bidirectional) {at(stop, yy, 180 if direction < 0 else 0)} {style(0.975, "right" if direction < 0 else "left")} (uuid "{uid(base + "-label")}"))'
            )
        obj += f'(instances (project {q(name)} (path "/{b.root}" (reference {q(ref)}) (unit 1)))))'
        lines.append(obj)
    singles = [(k, v) for k, v in endpoints.items() if len(v) < 2]
    if singles:
        raise ValueError("Orphan signals " + str(singles))
    symbols = "\n".join(m.source() for m in types.values())
    local = "\n".join(m.source(True) for m in types.values())
    sheet = (
        f'''(kicad_sch (version 20250114) (generator "OpenPlotter") (uuid "{b.root}") (paper "{b.paper}")
    (title_block (title {q(b.title)}) (rev {q(getattr(b, "revision", "A1"))}) (company "OpenPlotter   /   Prototype"))
    (lib_symbols {symbols})
    '''
        + "\n".join(b.additions + lines)
        + """
    (sheet_instances (path "/" (page "1"))) (embedded_fonts no))
"""
    )
    b.path.with_suffix(".kicad_sch").write_text(sheet)
    (b.path.parent / "OP.kicad_sym").write_text(
        f'(kicad_symbol_lib (version 20241209) (generator "OpenPlotter")\n{local})\n'
    )
    (b.path.parent / "sym-lib-table").write_text(
        '(sym_lib_table (version 7) (lib (name "OP")(type "KiCad")(uri "${KIPRJMOD}/OP.kicad_sym")(options "")(descr "OpenPlotter local symbols")))\n'
    )
