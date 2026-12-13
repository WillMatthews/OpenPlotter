"""Build or verify the offline full-population quote kit. No network access."""

import argparse
import csv
import hashlib
import io
import sys
from html import escape
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "tools"))
from revisions import revision, summary

KIT = HERE / "OpenPlotter-PCBA.zip"
# Installed quantity, board width and height in mm, assembly checks
SPECS = {
    "motion": (
        1,
        90,
        70,
        "U1 antenna faces out. Check the ground array, U2/U3 pin 1 and thermal pads, D1 band, capacitor polarity and non-R regulator U4. Confirm tenting between U1 pad windows.",
    ),
    "panel": (
        1,
        116,
        20,
        "Check J1 opening, indicator polarity and the actuator heights of all three keys.",
    ),
    "transport": (
        1,
        116,
        85,
        "Check Pico socket spacing, underside lead trim, J3 entry, both bridge thermal pads and all socket orientations. Pico WH plugs in separately.",
    ),
    "mux": (1, 42, 50, "Confirm U1 first pin and the five side-entry JST cable exits."),
    "angle": (
        4,
        25.4,
        17.78,
        "Confirm AS5600-ASOT C499458 availability before quoting. Verify U1 rotation, package centre and side-entry cable exit.",
    ),
    "paper-reflect": (
        5,
        27,
        14,
        "Confirm optical orientation. Check C144928 supply across all three receiver jobs together. Fit leads separately.",
    ),
    "paper-tx": (
        3,
        20,
        14,
        "Confirm emitter polarity, C3151600 availability and top emission. Fit leads separately.",
    ),
    "paper-rx": (
        2,
        27,
        14,
        "Check Q1 collector and C144928 supply. This board uses the beam receiver threshold. Fit leads separately.",
    ),
    "paper-analog": (
        1,
        27,
        14,
        "Check C144928 supply. Match Q1 collector to the drawing. This analogue board has no comparator. Fit leads separately.",
    ),
}


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def job(name, folder, catalogue):
    qty, w, h, note = SPECS[name]
    layers = 4 if name in ("motion", "transport") else 2
    thickness = 0.8 if name.startswith("paper-") else 1.6
    ident = name + "-" + revision(folder / (name + ".kicad_sch"))
    parts = {}
    for row in rows(folder / "fab/bom.csv"):
        code = row["LCSC Part #"]
        if row["Comment"] != catalogue[code]["mpn"]:
            raise ValueError(code)
        for ref in row["Designator"].split(","):
            ref = ref.strip()
            if ref in parts or not ref:
                raise ValueError(ref)
            parts[ref] = code
    placements = rows(folder / "fab/placements.csv")
    if len(placements) != len(parts) or set(parts) != {
        p["Designator"] for p in placements
    }:
        raise ValueError(name)
    for pos in placements:
        if pos["Layer"] != "Top":
            raise ValueError(pos)
        for key, limit in [("Mid X", w), ("Mid Y", h)]:
            value = pos[key]
            if not value.endswith("mm") or not 0 < float(value[:-2]) < limit:
                raise ValueError(value)
    with ZipFile(folder / "fab/gerbers.zip") as z:
        suffixes = [
            "F_Cu.gbr",
            "B_Cu.gbr",
            "F_Mask.gbr",
            "B_Mask.gbr",
            "F_Silkscreen.gbr",
            "B_Silkscreen.gbr",
            "F_Paste.gbr",
            "Edge_Cuts.gbr",
            "PTH.drl",
            "NPTH.drl",
        ]
        if layers == 4:
            suffixes += ["In1_Cu.gbr", "In2_Cu.gbr"]
        if z.testzip() or sorted(z.namelist()) != sorted(
            name + "-" + s for s in suffixes
        ):
            raise ValueError(name + " layer set")
    files = {}
    links = []
    for i, suffix in enumerate(["gerbers.zip", "bom.csv", "placements.csv"]):
        key = f"{ident}/{ident}-{suffix}"
        files[key] = (folder / "fab" / suffix).read_bytes()
        links.append(f'<a href="{key}" download>{i + 1} · {suffix}</a>')
    files[f"{ident}/preview.png"] = (folder / "preview.png").read_bytes()
    manual = [
        ref for ref, code in parts.items() if catalogue[code]["method"] == "manualWeld"
    ]
    checks = "".join(
        f'<label><input type="checkbox"> {title}</label>'
        for title in [
            "Layers and thickness",
            "BOM and stock",
            "Orientation and offsets",
            "Manual parts and rail costs",
        ]
    )
    card = f"""<article data-core="{int(name in ("motion", "panel"))}">
    <img src="{ident}/preview.png" alt="{ident} drawing">
    <section><h2>{ident} <small>× {qty} fitted</small></h2>
    <b>{w} × {h} mm &nbsp; · &nbsp; {layers} layers &nbsp; · &nbsp; {thickness} mm FR4</b>
    <p>{len(parts)} parts, top only. {len(manual)} listed for manual assembly.</p>
    <p>{escape(note)}</p><nav>{"".join(links)}</nav>
    <details><summary>Review this job</summary>
    <p>Manual parts &nbsp; {", ".join(manual) or "None listed"}</p>{checks}</details></section></article>"""
    return files, card, [ident, qty, w, h, layers, thickness, len(parts), len(manual)]


def contents():
    folders = {f.parent.parent.name: f.parent.parent for f in ROOT.rglob("fab/bom.csv")}
    if set(folders) != set(SPECS):
        raise ValueError("review board list")
    catalogue = {r["code"]: r for r in rows(ROOT / "assembly/catalogue.csv")}
    table = io.StringIO()
    writer = csv.writer(table, lineterminator="\n")
    writer.writerow(
        [
            "job",
            "fitted_per_pocket",
            "width_mm",
            "height_mm",
            "layers",
            "thickness_mm",
            "placements",
            "manual",
        ]
    )
    cards = []
    files = {}
    for name in SPECS:
        uploads, card, record = job(name, folders[name], catalogue)
        files.update(uploads)
        cards.append(card)
        writer.writerow(record)
    files["jobs.csv"] = table.getvalue().encode()
    files["index.html"] = (
        (HERE / "card.html")
        .read_text()
        .replace("<!--REVISIONS-->", escape(summary(dict(sorted(folders.items())))))
        .replace("<!--CARDS-->", "\n".join(cards))
        .encode()
    )
    files["SHA256SUMS"] = "".join(
        digest(v) + "  " + k + "\n" for k, v in sorted(files.items())
    ).encode()
    return files


def verify(path, files):
    with ZipFile(path) as archive:
        if sorted(archive.namelist()) != sorted(files):
            raise ValueError("incorrect package inventory")
        for name, data in files.items():
            if archive.read(name) != data:
                raise ValueError("stale or modified " + name)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    files = contents()
    if args.write:
        with ZipFile(KIT, "w") as z:
            for key, value in sorted(files.items()):
                z.writestr(
                    ZipInfo(key), value, compress_type=ZIP_DEFLATED, compresslevel=9
                )
    verify(KIT, files)
    print(len(SPECS), "jobs", len(files), "files", digest(KIT.read_bytes()))


if __name__ == "__main__":
    main()
