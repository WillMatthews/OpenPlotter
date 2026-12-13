"""Create pairs of 2.54 sockets as one replaceable module footprint."""

from pins import HERE


def module(name, n, pitch):
    path = HERE / "Lean.pretty"
    path.mkdir(exist_ok=True)
    sy = (n - 1) * 2.54
    out = [
        f'(footprint "{name}" (version 20241229) (generator "OpenPlotter") (layer "F.Cu") (attr through_hole)',
        '(property "Reference" "REF**" (at 0 -2.5)(layer "F.SilkS")(effects(font(size 1 1)(thickness 0.15))))',
        '(property "Value" "Module" (at 0 2.5)(layer "F.Fab")(effects(font(size 1 1)(thickness 0.15))))',
    ]
    for side in range(2):
        x = pitch * side
        for j in range(n):
            pin = 2 * n - j if side else j + 1
            shape = "rect" if pin == 1 else "circle"
            out.append(
                f'(pad "{pin}" thru_hole {shape} (at {x} {2.54 * j}) (size 1.7 1.7) (drill 1) (layers "*.Cu" "*.Mask"))'
            )
        out.append(
            f'(model "${{KICAD9_3DMODEL_DIR}}/Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x{n:02}_P2.54mm_Vertical.step" (offset (xyz {x} 0 0))(scale(xyz 1 1 1))(rotate (xyz 0 0 0)))'
        )
    for layer, w in [("F.SilkS", 0.15), ("F.Fab", 0.1), ("F.CrtYd", 0.05)]:
        d = {"F.SilkS": 1.5, "F.Fab": 1.4, "F.CrtYd": 2.0}[layer]
        if n == 15 and layer == "F.CrtYd":
            for x in (0, pitch):
                out.append(
                    f'(fp_rect(start {x - 1.8} {-d})(end {x + 1.8} {sy + d})(stroke(width {w})(type default))(fill none)(layer "{layer}"))'
                )
            continue
        out.append(
            f'(fp_rect(start {-d} {-d})(end {pitch + d} {sy + d})(stroke(width {w})(type default))(fill none)(layer "{layer}"))'
        )
    module_file = "esp" if n == 15 else "drv"
    out.append(
        f'(model "${{KIPRJMOD}}/parts/{module_file}.step" (offset (xyz 0 0 0))(scale (xyz 1 1 1))(rotate (xyz 0 0 0)))'
    )
    out.append(")")
    (path / (name + ".kicad_mod")).write_text("\n".join(out) + "\n")
    return "Lean:" + name
