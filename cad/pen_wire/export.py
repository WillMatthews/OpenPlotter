"""Export millimetre meshes and colour STEP without altering main CAD."""

import wire as w
from case import on_bed
from glazing import model as glazing
from verify import check_stl
from wire import cq, d


def write():
    mobile = w.moving()
    fixed = w.fixed()
    scene = cq.Assembly(name="Pen_wire")
    count = 0
    for prefix, parts in (
        ("moving", mobile),
        ("fixed", fixed),
        (
            "reference",
            {k: p for k, p in d.additions().items() if k != "mast"}
            | {"loop": d.ribbon(0)},
        ),
    ):
        for k, p in parts.items():
            color = "278878" if prefix == "moving" else "385a6d"
            if prefix == "reference":
                color = "928c7a"
            if k in (
                "land",
                "transition",
                "pigtail",
                "tail",
                "lead",
                "loop",
                "flat",
                "fan",
                "gather",
            ):
                color = "d97732"
            if k in ("socket", "plug"):
                color = "272a3a"
            if k == "stock":
                color = "d6ab40"
            if k.startswith(("lace", "screw")):
                color = "a8bbcc"
            scene.add(
                p,
                name=prefix + "_" + k,
                color=cq.Color(*(v / 255 for v in bytes.fromhex(color))),
            )
            count += 1
    path = w.HERE / "wire.step"
    scene.export(str(path))
    solids = cq.importers.importStep(str(path)).solids().vals()
    if len(solids) != count or any(not s.isValid() for s in solids):
        raise ValueError("STEP readback", len(solids), count)
    print(f"{count} STEP solids")
    flip = lambda p: p.rotate((0, 0, 0), (1, 0, 0), 180)
    prints = {
        "lipL_bored": (w.bored(glazing.parts()["lipL"][0]), "slope"),
        "mast": (mobile["support"], "side"),
        "rack": (mobile["rack"], "front"),
        "tab": (mobile["tab"], "side"),
        "cap": (mobile["cap"], None),
        "plinth": (flip(fixed["support"]), None),
        "pad": (fixed["pad"], "front"),
        "bridge": (flip(fixed["bridge"]), None),
        "holder": (fixed["holder_0"], None),
        "short": (fixed["railR"], "slope"),
    }
    for name, (part, orient) in prints.items():
        path = w.HERE / (name + ".stl")
        cq.exporters.export(on_bed(part, orient), str(path), tolerance=0.02)
        check_stl(path)
        print(name, round(part.val().Volume() / 1000, 2), "cm3")


if __name__ == "__main__":
    write()
