"""KiCad 9 Python API. Coordinates relative to top left. Run from this directory."""

import subprocess
from itertools import pairwise
from pathlib import Path
from tempfile import TemporaryDirectory

import pcbnew as k

from copper import manual
from design import HOLES, LOCAL, PARTS, A, G, V
from markings import apply
from schematic import ROOT, netlist, uid, write_schematic

folder = Path("/usr/share/kicad/footprints")
mm = k.FromMM


def xy(x, y):
    return k.VECTOR2I(mm(x + 45), mm(y + 55))


def pos(point):
    return round(k.ToMM(point.x) - 45, 5), round(k.ToMM(point.y) - 55, 5)


class Build:
    def __init__(self):
        write_schematic()
        self.lookup = netlist()
        self.b = k.BOARD()
        self.b.SetFileName(str(Path("transport.kicad_pcb").resolve()))
        self.b.SetCopperLayerCount(4)
        self.b.GetDesignSettings().SetAuxOrigin(xy(0, 85))
        self.nets = {}
        self.footprints = {}
        self.blocks = []
        self.manual = set()
        for name in sorted(set(self.lookup.values())):
            self.nets[name.lstrip("/")] = net = k.NETINFO_ITEM(self.b, name)
            self.b.Add(net)
        local = Path("Transport.pretty")
        local.mkdir(exist_ok=True)
        for fp, (name, old, new) in LOCAL.items():
            lib, base = fp.split(":")
            src = (folder / (lib + ".pretty") / (base + ".kicad_mod")).read_text()
            src = src.replace(f'(footprint "{base}"', f'(footprint "{name}"')
            src = src.replace(f"(drill {old:g})", f"(drill {new:g})")
            (local / (name + ".kicad_mod")).write_text(src)
        for p in PARTS.values():
            self.place(p.ref, p.fp, p.value, p.x, p.y, p.angle)
        libs = sorted({p.fp.split(":")[0] for p in PARTS.values()} - {"Transport"})
        src = (
            folder / "MountingHole.pretty/MountingHole_3.2mm_M3.kicad_mod"
        ).read_text()
        (local / "Hole3.4.kicad_mod").write_text(
            src.replace("MountingHole_3.2mm_M3", "Hole3.4").replace("3.2", "3.4")
        )
        for i, (x, y) in enumerate(HOLES):
            self.place("H" + str(i + 1), "Transport:Hole3.4", "M3", x, y, 0)
        with open("fp-lib-table", "w") as f:
            f.write("(fp_lib_table (version 7)\n")
            for name in [*libs, "Transport"]:
                root = (
                    "${KIPRJMOD}" if name == "Transport" else "${KICAD9_FOOTPRINT_DIR}"
                )
                f.write(
                    f' (lib(name "{name}")(type "KiCad")(uri "{root}/{name}.pretty")(options "")(descr ""))\n'
                )
            f.write(")\n")
        corners = [(0, 0), (116, 0), (116, 85), (0, 85)]
        for i, pt in enumerate(corners):
            self.line(pt, corners[(i + 1) % 4], k.Edge_Cuts, 0.05)
        self.zone(k.In1_Cu, G, corners)
        self.zone(k.In2_Cu, V, [(0, 0), (73, 0), (73, 85), (0, 85)])
        self.zone(k.In2_Cu, A, [(73.3, 0), (116, 0), (116, 85), (73.3, 85)])
        for layer in [k.F_Cu, k.In1_Cu, k.In2_Cu, k.B_Cu]:
            self.zone(layer, None, [(52.6, 26), (67.4, 26), (67.4, 43), (52.6, 43)])

    def zone(self, layer, name, points):
        z = k.ZONE(self.b)
        z.SetLayer(layer)
        if name:
            z.SetNet(self.nets[name])
            z.SetLocalClearance(mm(0.22))
            z.SetMinThickness(mm(0.2))
            z.SetPadConnection(k.ZONE_CONNECTION_FULL)
        else:
            z.SetIsRuleArea(True)
            z.SetDoNotAllowVias(True)
            z.SetDoNotAllowTracks(True)
            z.SetDoNotAllowCopperPour(True)
            z.SetDoNotAllowPads(True)
            z.SetDoNotAllowFootprints(False)
        for p in points:
            z.AppendCorner(xy(*p), -1)
        self.b.Add(z)

    def place(self, ref, fp, value, x, y, angle):
        lib, base = fp.split(":")
        path = (Path(".") if lib == "Transport" else folder) / (lib + ".pretty")
        obj = k.FootprintLoad(str(path.resolve()), base)
        if not obj:
            raise ValueError(fp)
        obj.SetFPIDAsString(fp)
        obj.SetReference(ref)
        obj.SetValue(value)
        obj.Reference().SetVisible(False)
        obj.Value().SetVisible(False)
        obj.SetPosition(xy(x, y))
        obj.SetOrientationDegrees(angle)
        if ref.startswith("H"):
            obj.SetBoardOnly(True)
        else:
            obj.SetPath(k.KIID_PATH("/" + ROOT + "/" + uid(ref)))
            obj.SetSheetfile("transport.kicad_sch")
            obj.SetSheetname("/")
        self.b.Add(obj)
        self.footprints[ref] = obj
        for pad in obj.Pads():
            num = pad.GetNumber()
            if not num:
                continue
            net = self.lookup[ref, num].lstrip("/")
            pad.SetNet(self.nets[net])
            pt = pos(pad.GetPosition())
            w, h = k.ToMM(pad.GetSizeX()), k.ToMM(pad.GetSizeY())
            if round(pad.GetOrientationDegrees()) % 180:
                w, h = h, w
            tht = pad.GetDrillSize().x > 0
            self.blocks.append(("pad", net, ref + "." + num, *pt, w, h, int(tht)))

    def line(self, start, end, layer=k.F_SilkS, width=0.16):
        l = k.PCB_SHAPE(self.b)
        l.SetShape(k.SHAPE_T_SEGMENT)
        l.SetStart(xy(*start))
        l.SetEnd(xy(*end))
        l.SetLayer(layer)
        l.SetWidth(mm(width))
        self.b.Add(l)

    def text(self, x, y, s, h=0.88, a=0, layer=k.F_SilkS):
        t = k.PCB_TEXT(self.b)
        t.SetText(s)
        t.SetPosition(xy(x, y))
        t.SetLayer(layer)
        t.SetTextSize(k.VECTOR2I(mm(h), mm(h)))
        t.SetTextThickness(mm(max(0.13, h * 0.16)))
        t.SetTextAngleDegrees(a)
        if layer == k.B_SilkS:
            t.SetMirrored(True)
        self.b.Add(t)

    def wire(self, name, width, *points, back=False):
        for p, q in pairwise(points):
            if p == q:
                continue
            t = k.PCB_TRACK(self.b)
            t.SetStart(xy(*p))
            t.SetEnd(xy(*q))
            t.SetWidth(mm(width))
            t.SetLayer(k.B_Cu if back else k.F_Cu)
            t.SetNet(self.nets[name])
            self.b.Add(t)
            self.blocks.append(("seg", name, *p, *q, width, int(back)))

    def via(self, name, x, y):
        v = k.PCB_VIA(self.b)
        v.SetPosition(xy(x, y))
        v.SetWidth(mm(0.6))
        v.SetDrill(mm(0.3))
        v.SetLayerPair(k.F_Cu, k.B_Cu)
        v.SetNet(self.nets[name])
        self.b.Add(v)
        self.blocks.append(("via", name, x, y))

    def save(self):
        k.SaveBoard("transport.kicad_pcb", self.b, True)
        self.b = k.LoadBoard("transport.kicad_pcb")
        self.b.BuildConnectivity()
        k.ZONE_FILLER(self.b).Fill(self.b.Zones())
        k.SaveBoard("transport.kicad_pcb", self.b, True)


def route(b, work):
    tool = work / "route"
    subprocess.run(["c++", "-std=c++17", "-O3", "route.cpp", "-o", tool], check=True)
    lines = []
    for row in b.blocks:
        if row[0] == "pad":
            row += (int(row[1] not in b.manual and row[2] not in b.manual),)
        lines.append(" ".join(map(str, row)))
    routed = subprocess.check_output([tool], input="\n".join(lines) + "\n", text=True)
    for row in routed.splitlines():
        op, n, *v = row.split()
        if op == "via":
            b.via(n, *map(float, v))
        else:
            x, y, u, v, z = map(float, v)
            b.wire(n, 0.2, (x, y), (u, v), back=bool(z))


if __name__ == "__main__":
    board = Build()
    manual(board)
    apply(board)
    with TemporaryDirectory() as tmp:
        route(board, Path(tmp))
    board.save()
