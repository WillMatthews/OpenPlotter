"""Small KiCad 9 layout helpers for the OpenPlotter motion and angle boards.

Use KiCad's Python interpreter. Dimensions are mm in front view, +Y down.
Sources and fabrication data are separate so a manual KiCad edit is exportable.
"""

from dataclasses import dataclass
import json
from math import hypot
import os
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

import pcbnew as pcb

FP_ROOT = Path(os.environ.get("KICAD9_FOOTPRINT_DIR", "/usr/share/kicad/footprints"))
mm = pcb.FromMM
F = pcb.F_Cu
B = pcb.B_Cu
ORIGIN = (100, 70)


def uid(name):
    return str(
        uuid5(NAMESPACE_URL, "https://github.com/WillMatthews/OpenPlotter/pcb/" + name)
    )


def vec(x, y):
    return pcb.VECTOR2I(mm(x), mm(y))


def pt(x, y):
    return vec(ORIGIN[0] + x, ORIGIN[1] + y)


def local(v):
    return round(pcb.ToMM(v.x) - ORIGIN[0], 5), round(pcb.ToMM(v.y) - ORIGIN[1], 5)


@dataclass(frozen=True)
class Part:
    value: str
    footprint: str
    lcsc: str = ""
    mpn: str = ""
    datasheet: str = ""
    angle: float = 0
    offset: tuple = (0.0, 0.0)


class Board:
    def __init__(self, path, title, w, h, *, layers=2, paper="A4", radius=0):
        self.path = Path(path)
        self.name = self.path.stem
        self.title = title
        self.w, self.h = w, h
        self.root = uid(self.name)
        self.b = pcb.BOARD()
        self.b.SetCopperLayerCount(layers)
        self.b.GetDesignSettings().SetAuxOrigin(pt(0, h))
        self.nets = {}
        self.parts = {}
        self.pins = {}
        self.models = {}
        self.items = {}
        self.additions = []
        self.nodes = {}
        self.paper = paper
        self.frame(radius)

    def line(self, a, b, layer=pcb.F_SilkS, width=0.14):
        seg = pcb.PCB_SHAPE(self.b)
        seg.SetShape(pcb.SHAPE_T_SEGMENT)
        seg.SetStart(pt(*a))
        seg.SetEnd(pt(*b))
        seg.SetLayer(layer)
        seg.SetWidth(mm(width))
        self.b.Add(seg)

    def frame(self, r):
        from math import sqrt

        w, h = self.w, self.h
        for x, y, s, t in ((0, 0, 1, 1), (w, 0, -1, 1), (w, h, -1, -1), (0, h, 1, -1)):
            if r:
                arc = pcb.PCB_SHAPE(self.b)
                c = r * (1 - 1 / sqrt(2))
                arc.SetShape(pcb.SHAPE_T_ARC)
                arc.SetArcGeometry(
                    pt(x + s * r, y), pt(x + s * c, y + t * c), pt(x, y + t * r)
                )
                arc.SetWidth(mm(0.05))
                arc.SetLayer(pcb.Edge_Cuts)
                self.b.Add(arc)
        for a, b in [
            ((0, r), (0, h - r)),
            ((w, r), (w, h - r)),
            ((r, 0), (w - r, 0)),
            ((r, h), (w - r, h)),
        ]:
            self.line(a, b, pcb.Edge_Cuts, 0.05)

    def text(self, x, y, body, h=0.9, *, angle=0, back=False, layer=None, width=None):
        t = pcb.PCB_TEXT(self.b)
        t.SetText(body)
        t.SetPosition(pt(x, y))
        t.SetLayer(layer if layer is not None else pcb.B_SilkS if back else pcb.F_SilkS)
        t.SetMirrored(back)
        t.SetTextAngle(pcb.EDA_ANGLE(angle, pcb.DEGREES_T))
        t.SetTextSize(vec(h, h))
        t.SetTextThickness(mm(width or max(0.13, h * 0.16)))
        self.b.Add(t)

    def net(self, name):
        if name not in self.nets:
            item = pcb.NETINFO_ITEM(self.b, name)
            self.b.Add(item)
            self.nets[name] = item
        return self.nets[name]

    def add(self, ref, part, x, y, angle, nets, sch, *, label=None, exclude=False):
        if ref in self.parts:
            raise ValueError("duplicate " + ref)
        lib, key = part.footprint.split(":")
        local_lib = self.path.parent / (lib + ".pretty")
        directory = local_lib if local_lib.is_dir() else FP_ROOT / (lib + ".pretty")
        fp = pcb.FootprintLoad(str(directory), key)
        if not fp:
            raise ValueError(part.footprint)
        fp.SetFPIDAsString(part.footprint)
        fp.SetReference(ref)
        fp.SetValue(part.value)
        fp.SetPath(pcb.KIID_PATH("/" + self.root + "/" + uid(self.name + "/" + ref)))
        fp.SetSheetfile(self.name + ".kicad_sch")
        fp.SetPosition(pt(x, y))
        fp.SetOrientationDegrees(angle)
        fp.Value().SetVisible(False)
        fp.Reference().SetVisible(label is not None)
        if label is not None:
            a, b, *r = label
            text = fp.Reference()
            text.SetTextSize(vec(0.75, 0.75))
            text.SetTextThickness(mm(0.13))
            text.SetPosition(pt(a, b))
            text.SetTextAngle(pcb.EDA_ANGLE((r or [0])[0] - angle, pcb.DEGREES_T))
        if exclude or not part.lcsc:
            fp.SetExcludedFromPosFiles(True)
            fp.SetExcludedFromBOM(True)
        if isinstance(nets, (tuple, list)):
            nets = {str(i): v for i, v in enumerate(nets, 1)}
        nets = {str(k): v for k, v in nets.items()}
        available = {pad.GetNumber() for pad in fp.Pads()}
        if set(nets) - available or available - set(nets) - {"", "MP"}:
            raise ValueError(f"footprint pins {ref} {available ^ set(nets)}")
        for pad in fp.Pads():
            num = pad.GetNumber()
            net = nets.get(num)
            if num and num in nets and not net:
                name = sch[0].pins[num][0]
                net = f"unconnected-({ref}-{name}-Pad{num})"
            if net:
                pad.SetNet(self.net(net))
            if num:
                self.nodes.setdefault(ref + "." + num, local(pad.GetPosition()))
        self.b.Add(fp)
        self.items[ref] = fp
        self.parts[ref] = part
        self.pins[ref] = nets
        self.models[ref] = sch
        return fp

    def route(self, net, *points, width=0.25, layer=F):
        def xy(p):
            if not isinstance(p, str):
                return p
            ref, pin = p.split(".")
            if self.pins[ref][pin] != net:
                raise ValueError(f"{p} not on {net}")
            return self.nodes[p]

        for a, b in zip(points, points[1:]):
            start, end = xy(a), xy(b)
            if hypot(end[0] - start[0], end[1] - start[1]) < 0.0001:
                continue
            t = pcb.PCB_TRACK(self.b)
            t.SetLayer(layer)
            t.SetStart(pt(*start))
            t.SetEnd(pt(*end))
            t.SetWidth(mm(width))
            t.SetNet(self.net(net))
            self.b.Add(t)

    def via(self, net, pos, d=0.65, hole=0.3):
        v = pcb.PCB_VIA(self.b)
        v.SetPosition(pt(*pos))
        v.SetWidth(mm(d))
        v.SetDrill(mm(hole))
        v.SetViaType(pcb.VIATYPE_THROUGH)
        v.SetLayerPair(F, B)
        v.SetNet(self.net(net))
        self.b.Add(v)

    def plane(self, net, layer, xy=None, *, clearance=0.22, priority=0):
        z = pcb.ZONE(self.b)
        z.SetNet(self.net(net))
        z.SetLayer(layer)
        z.SetAssignedPriority(priority)
        z.SetPadConnection(pcb.ZONE_CONNECTION_FULL)
        z.SetLocalClearance(mm(clearance))
        z.SetMinThickness(mm(0.2))
        z.SetIslandRemovalMode(pcb.ISLAND_REMOVAL_MODE_ALWAYS)
        outline = z.Outline()
        outline.NewOutline()
        for p in xy or [(0, 0), (self.w, 0), (self.w, self.h), (0, self.h)]:
            outline.Append(pt(*p))
        self.b.Add(z)
        return z

    def save(self):
        from circuit import draw

        # KiCad 9 ZONE_FILLER needs a board associated with a project.
        path = str(self.path.with_suffix(".kicad_pcb"))
        pcb.SaveBoard(path, self.b)
        board = pcb.LoadBoard(path)
        board.BuildConnectivity()
        pcb.ZONE_FILLER(board).Fill(board.Zones())
        pcb.SaveBoard(str(self.path.with_suffix(".kicad_pcb")), board)
        pro = json.loads(Path("/usr/share/kicad/template/kicad.kicad_pro").read_text())
        pro["meta"]["filename"] = self.name + ".kicad_pro"
        pro["sheets"] = [[self.root, "Root"]]
        rules = pro["board"]["design_settings"]
        rules["rules"] = {
            "min_clearance": 0.15,
            "min_track_width": 0.15,
            "min_copper_edge_clearance": 0.3,
            "min_hole_clearance": 0.22,
            "min_via_diameter": 0.55,
            "min_through_hole_diameter": 0.3,
            "min_via_annular_width": 0.125,
            "min_hole_to_hole": 0.25,
            "min_text_height": 0.7,
            "min_text_thickness": 0.12,
            "min_silk_clearance": 0.1,
        }
        rules["track_widths"] = [0, 0.18, 0.2, 0.25, 0.35, 0.5, 0.8, 1, 1.5, 2]
        pro["net_settings"] = {
            "classes": [
                {
                    "name": "Default",
                    "clearance": 0.18,
                    "track_width": 0.25,
                    "via_diameter": 0.65,
                    "via_drill": 0.3,
                }
            ],
            "meta": {"version": 4},
        }
        self.path.with_suffix(".kicad_pro").write_text(json.dumps(pro, indent=2) + "\n")
        libs = sorted({p.footprint.split(":")[0] for p in self.parts.values()})
        tables = [
            f'(lib (name "{k}")(type "KiCad")(uri "{root}/{k}.pretty")(options "")(descr ""))'
            for k in libs
            for root in [
                "${KIPRJMOD}"
                if (self.path.parent / (k + ".pretty")).is_dir()
                else "${KICAD9_FOOTPRINT_DIR}"
            ]
        ]
        (self.path.parent / "fp-lib-table").write_text(
            "(fp_lib_table (version 7)\n  " + "\n  ".join(tables) + ")\n"
        )
        draw(self)
