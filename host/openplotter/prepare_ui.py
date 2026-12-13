"""Local SVG conversion, virtual motion and manual export for Studio. No device API."""

import io
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from . import batch, job, virtual
from .paper_order import feed

ALLOWED = {
    "svg",
    "g",
    "line",
    "polyline",
    "polygon",
    "rect",
    "circle",
    "ellipse",
    "path",
    "title",
    "desc",
}
LIMIT = 120000


def validate(text):
    from .plain_svg import check_element

    if not isinstance(text, str) or not text or len(text.encode()) > 2_000_000:
        raise ValueError("Choose a plain SVG of at most 2 MB.")
    if "<!" in text.replace("<!--", "") or re.search(
        r"<\?(?!xml\s)", text, re.IGNORECASE
    ):
        raise ValueError(
            "Save a plain SVG without an external document type or instructions."
        )
    try:
        root = ET.fromstring(text)
    except (ET.ParseError, ValueError) as exc:
        raise ValueError("This file is not valid SVG XML.") from exc
    if root.tag not in ("svg", "{http://www.w3.org/2000/svg}svg"):
        raise ValueError("Expected an SVG document.")
    stack = [(root, 0, {})]
    count = 0
    while stack:
        el, depth, inherited = stack.pop()
        count += 1
        if count > 12000 or depth > 32:
            raise ValueError("Simplify the drawing or split it into smaller files.")
        tag = el.tag.removeprefix("{http://www.w3.org/2000/svg}")
        if tag not in ALLOWED:
            raise ValueError(f"Convert {tag[:48]} to plain stroked paths first.")
        for attr, v in el.attrib.items():
            local = attr.split("}")[-1].lower()
            if (
                local in {"href", "src", "filter", "mask", "clip-path", "base"}
                or local.startswith("on")
                or re.search(r"url\s*\(|@|\\", v, re.IGNORECASE)
            ):
                raise ValueError(
                    "Remove external references, masks, effects and event attributes."
                )
            if local in {"stroke-dasharray", "stroke-dashoffset"} or (
                local == "style" and "stroke-dash" in v.lower()
            ):
                raise ValueError("Convert dashed strokes to separate paths.")
        if tag not in {"svg", "g"} and any(
            child.tag.removeprefix("{http://www.w3.org/2000/svg}")
            not in {"title", "desc"}
            for child in el
        ):
            raise ValueError("Keep shapes directly inside the SVG or a group.")
        state = check_element(el, tag, inherited)
        stack.extend((child, depth + 1, state) for child in el)
    # Normalise the parsed tree before passing it to a second XML reader.
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    return ET.tostring(root, encoding="utf-8")


def paths(item, root, i):
    if not isinstance(item, dict) or set(item) - {
        "name",
        "svg",
        "copies",
        "actual",
        "layer",
    }:
        raise ValueError("Invalid drawing options.")
    name = item.get("name")
    copies = item.get("copies", 1)
    actual = item.get("actual", False)
    which = item.get("layer")
    if not isinstance(name, str) or not re.fullmatch(
        r"[^/\\\x00-\x1f\x7f]{1,160}\.svg", name, re.IGNORECASE
    ):
        raise ValueError("Choose an SVG file with a short filename.")
    if type(copies) is not int or not 1 <= copies <= 10 or type(actual) is not bool:
        raise ValueError("Check the sheet count and sizing.")
    if which is not None and (type(which) is not int or which < 1):
        raise ValueError("Select a valid layer.")
    p = root / f"source{i}.svg"
    p.write_bytes(validate(item.get("svg")))
    try:
        layers = job.prepare(p, fit=not actual)
    except Exception as exc:
        raise ValueError(
            f"Could not prepare {name}. Check stroke paths and size. {str(exc)[:160]}"
        ) from exc
    choices = [(a.number, a.color) for a in layers]
    if which is not None:
        layers = [a for a in layers if a.number == which]
    if not layers:
        raise ValueError("Selected layer is missing.")
    if len(choices) > 40 or any(
        not re.fullmatch("#[A-Fa-f0-9]{6}", c) for _, c in choices
    ):
        raise ValueError("Use up to 40 solid stroke colours.")
    return name, copies, layers, choices


def measure(layer):
    commands, ink, _ = job.program(layer)
    outcome = virtual.run(commands)
    if outcome.position != virtual.PARK:
        raise ValueError("Pen failed to return to park.")
    feed_mm, turns = feed(outcome.moves)
    return {
        "color": layer.color,
        "number": layer.number,
        "strokes": len(layer.paths),
        "seconds": outcome.seconds,
        "ink": ink,
        "feed": feed_mm,
        "turns": turns,
        "moves": [
            [
                m.seconds,
                m.end[0] - 2,
                m.end[1],
                m.end[2],
                int(m.drawing),
                m.entry,
                m.peak,
                m.exit,
                m.acceleration,
            ]
            for m in outcome.moves
        ],
    }


def archive(root, records, dry):
    guide = [
        "OpenPlotter / manual A4 pack",
        "",
        "For a commissioned controller only. Inspect every preview before use.",
        "Remove both loading keys. Home and register a fresh sheet before each page.",
        "Run the numbered files in order. Wait for Idle at park (2,0,4) before handling.",
        "Change pens manually. Keep the same sheet gripped and the origin unchanged between colours.",
        f"Dry at least {dry:g} s per page and check for smearing. Verify your pen and paper first.",
        "After any interruption inspect the last good page before starting again.",
        "",
    ]
    buff = io.BytesIO()
    with ZipFile(buff, "w", compression=ZIP_DEFLATED) as z:
        page = 0
        for name, copies, layers in records:
            png = root / "preview.png"
            job.preview(layers, png)
            for _ in range(copies):
                page += 1
                stem = f"page{page:02}"
                guide.append(f"{stem}   {name!r}")
                z.write(png, stem + ".png")
                for i, layer in enumerate(layers, 1):
                    commands, _, _ = job.program(layer)
                    filename = stem + (f"-pen{i:02}" if len(layers) > 1 else "") + ".nc"
                    z.writestr(filename, "\n".join([*commands, "M2", ""]))
                    guide.append(
                        f"  [ ] {filename}   stroke {layer.color}   source layer {layer.number}"
                    )
        z.writestr("run.txt", "\n".join(guide) + "\n")
    return buff.getvalue()


def process(action, payload):
    if (
        action not in ("preview", "export")
        or not isinstance(payload, dict)
        or set(payload) - {"jobs", "dry", "fault", "sheet"}
    ):
        raise ValueError("Invalid request.")
    items = payload.get("jobs")
    dry = payload.get("dry", 15)
    fault = payload.get("fault")
    sheet = payload.get("sheet", 1)
    if type(dry) is not int or not 0 <= dry <= 3600 or type(sheet) is not int:
        raise ValueError("Use whole seconds from 0 to 3600 and a valid sheet number.")
    if not isinstance(items, list) or not 1 <= len(items) <= 10:
        raise ValueError("Choose between one and ten drawings.")
    if fault is not None and (not isinstance(fault, str) or action == "export"):
        raise ValueError("Clear the simulated fault before export.")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        records = []
        drawings = []
        count = points = 0
        for i, item in enumerate(items):
            name, copies, layers, choices = paths(item, root, i)
            count += copies
            if count > 10:
                raise ValueError("Split the queue into batches of ten sheets.")
            points += sum(len(path) for a in layers for path in a.paths)
            if points > LIMIT:
                raise ValueError(
                    "Simplify the paths or split the job into smaller batches."
                )
            stats = [measure(a) for a in layers]
            records.append((name, copies, layers))
            drawings.append(
                {"name": name, "copies": copies, "layers": stats, "choices": choices}
            )
        if not 1 <= sheet <= count:
            raise ValueError("Choose a fault sheet in the current batch.")
        if action == "export":
            return archive(root, records, dry)
        summary = None
        if (
            all(len(x[2]) == 1 for x in records)
            and len({x[2][0].color for x in records}) == 1
        ):
            jobs = []
            for (name, copies, layers), data in zip(records, drawings):
                a = layers[0]
                stat = data["layers"][0]
                jobs.append(
                    batch.Job(name, a.number, copies, a, stat["ink"], stat["seconds"])
                )
            log = []
            result = batch.simulate(
                batch.Queue(tuple(jobs), jobs[0].drawing.color, dry),
                receiver="pocket",
                fault=fault,
                sheet=sheet,
                trace=log.append,
            )
            summary = {
                "completed": result.completed,
                "seconds": result.elapsed,
                "fault": result.fault,
                "trace": log,
            }
        elif fault is not None:
            raise ValueError(
                "Select one matching pen across all sheets to rehearse a fault."
            )
        return {"jobs": drawings, "batch": summary}
