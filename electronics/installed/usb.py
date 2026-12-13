"""Optional left-side, pre-threaded service lead. Reuses two base holes."""

import math
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import HERE, T, cq
from electrics import CLIPS, cylinder
from rig import block
from verify import check_stl


def saddle():
    # Reproduce the legacy saddle with its cable groove raised to Z23.
    body = block(0, 0, 11.5, 16, 20, 23).edges("|Z").fillet(2)
    groove = cq.Workplane("XZ", origin=(0, 11, 23)).circle(3.5).extrude(22)
    body = body.cut(groove).cut(block(0, 4.5, 16.5, 18, 4.8, 2.4))
    return body.cut(cylinder(0, -4.5, -1, 26, 3.5)).cut(cylinder(0, -4.5, 13, 14, 7))


def route():
    q = 16 / math.sqrt(2)
    curve = (
        cq.Workplane("XY", origin=(0, 0, 23))
        .moveTo(-120, -7)
        .lineTo(-122, -7)
        .threePointArc((-122 - q, 9 - q), (-138, 9))
        .lineTo(-138, 70)
        .threePointArc((-154 + q, 70 + q), (-154, 86))
        .lineTo(-164, 86)
        .threePointArc((-164 - q, 102 - q), (-180, 102))
        .lineTo(-180, 122)
        .threePointArc((-196 + q, 122 + q), (-196, 138))
        .lineTo(-230, 138)
    )
    return curve


def proposed():
    cable = cq.Workplane("YZ", origin=(-120, -7, 23)).circle(3).sweep(route())
    out = {"service_lead": cable}
    for i, (x, y) in enumerate(CLIPS):
        out[f"high_saddle_{i}"] = saddle().translate((x, y, 0))
        out[f"M3x20_{i}"] = cylinder(x, y - 4.5, -7, 20, 2.3).union(
            cylinder(x, y - 4.5, 13, 2.5, 6)
        )
    return out


def objects():
    with TemporaryDirectory() as tmp, ZipFile(HERE / "installed.step.zip") as f:
        model = cq.Assembly.importStep(f.extract("installed.step", tmp))
    found = {}
    for shape, path, loc, _ in model:
        name = path.split("/")[-1]
        if not name.startswith(("tie_saddle_", "saddle_screw_")):
            found[path] = cq.Workplane().add(shape.moved(loc))
    return found


def drawing():
    path = route().wire().val()
    line = " ".join(
        f"{245 + p.x:.2f},{235 - p.y:.2f}"
        for p in path.positions(i / 320 for i in range(321))
    )
    print(f"USB branch {path.Length():.2f} mm from x−120 to x−230")
    (
        HERE / "service.svg"
    ).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">
<title>USB service lead, left side of the plotter</title>
<rect width="210" height="297" fill="#f8f7f1"/>
<g font-family="DejaVu Sans,sans-serif" font-size="4.1" fill="#173342">
<text x="12" y="16" font-size="6.4" font-weight="bold">USB service lead   /   Left side</text>
<text x="12" y="24">Top view   •   A4 at 100%   •   Front below   •   All dimensions in mm</text>
<path d="M45 40H198V275H45Z" fill="#f0e5d2"/>
<path d="M36 40V275H41V40" fill="#849499"/>
<path d="M36 90.75H41V103.25H36Z" fill="#fff"/>
<g fill="#c4d1d2" stroke="#76878b" stroke-width=".3">
<rect x="80.5" y="69" width="12" height="42" rx="1"/>
<rect x="81.5" y="170" width="12" height="29.5" rx="1"/>
<rect x="69" y="202" width="10" height="56" rx="1"/>
<rect x="119" y="139" width="79" height="96" rx="4"/>
</g>
<g fill="#cfb187">
<rect x="97" y="117" width="101" height="12"/>
<rect x="97" y="258" width="101" height="12"/>
</g>
<g fill="#98afc3" stroke="#4b6d7b" stroke-width=".5">
<rect x="42.8" y="125.8" width="42.4" height="42.4" stroke-dasharray="2 1"/>
</g>
<rect x="132" y="145" width="66" height="70" rx="2" fill="#0b766d"/>
<g stroke="#263e4a" fill="#38536a">
<rect x="57" y="111.5" width="16" height="20" rx="2"/>
<rect x="99" y="173" width="16" height="20" rx="2"/>
</g>
<path d="M125 242H198" stroke="#1b6a8d" stroke-width="6"/>
<polyline points="{line}" fill="none" stroke="#1b6a8d" stroke-width="6"/>
<polyline points="{line}" fill="none" stroke="#e1f9ff" stroke-width=".35" stroke-dasharray="2 1"/>
<path d="M57 117H73M99 178.5H115" stroke="#e99649" stroke-width="2.4"/>
<path d="M65 126H104M107 187.5H127" stroke="#173342" stroke-width=".35"/>
<g fill="white" stroke="#173342" stroke-width=".4"><circle cx="65" cy="126" r="1.6"/><circle cx="107" cy="187.5" r="1.6"/></g>
<text x="12" y="79">Ø12.5</text><text x="12" y="86">Y138</text>
<text x="12" y="109">Exit</text>
<text x="64" y="162" text-anchor="middle">X motor above</text>
<text x="104" y="124.5">Rear saddle   /   X−180   Y113.5</text>
<text x="139" y="182" fill="white">Front saddle</text>
<text x="139" y="190" fill="white">X−138   Y52</text>
<text x="166" y="155" text-anchor="middle" fill="white" font-weight="bold">Motion board</text>
<text x="158" y="230" text-anchor="middle">Slide-out sled</text>
<text x="189" y="252" text-anchor="end">From Pico USB elbow</text>
<text x="100" y="266" font-weight="bold">Front support</text>
<text x="106" y="56" font-size="5" font-weight="bold">Cable centre at Z23</text>
<text x="106" y="67">Ø6 envelope   /   R16 bends</text>
<text x="106" y="76">White dots mark screw centres.</text>
<text x="106" y="85">Orange bands mark tie locations.</text>
<text x="106" y="94">Fit before installing the upper frame.</text>
<path d="M45 282v5m0 -2.5h50m0 2.5v-5" stroke="#173342" stroke-width=".4"/>
<text x="102" y="286">50 mm check   /   Existing holes only</text>
</g></svg>
''')


def main():
    additions = proposed()
    T["pairs"](additions)
    T["pairs"](additions, T["envelopes"]())
    fixed = objects()
    T["pairs"](additions, fixed)
    print(len(fixed), "retained mounted STEP solids", flush=True)
    area = cq.Assembly(name="ServiceCable")
    for name, p in additions.items():
        if not p.val().isValid():
            raise ValueError(name)
        col = "orange" if name == "service_lead" else "slategray"
        area.add(p, name=name, color=cq.Color(col))
    for k in ("x_motor", "left_stand", "transferL", "sideL"):
        shape = fixed["OpenPlotter/Shelf/" + k]
        print(
            k,
            "to cable",
            round(shape.val().distance(additions["service_lead"].val()), 3),
            flush=True,
        )
    path = HERE / "service.step"
    area.export(str(path))
    solids = cq.importers.importStep(str(path)).solids().vals()
    if len(solids) != 5 or not all(p.isValid() for p in solids):
        raise ValueError("service STEP")
    path = HERE / "usb-saddle.stl"
    cq.exporters.export(saddle(), str(path), tolerance=0.02, angularTolerance=0.1)
    check_stl(path)
    drawing()


if __name__ == "__main__":
    main()
