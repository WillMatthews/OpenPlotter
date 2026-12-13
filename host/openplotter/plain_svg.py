"""Studio's small, explicit SVG subset. Validate before vpype can repair or skip data."""

import math
import re

from PIL import ImageColor

NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
FLAG = re.compile("[01]")
SPACE = re.compile(r"[ \r\n\t]*")
ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
PRESENTATION = {
    "stroke",
    "stroke-width",
    "stroke-opacity",
    "stroke-linecap",
    "stroke-linejoin",
    "stroke-miterlimit",
    "opacity",
    "display",
    "visibility",
    "fill",
    "fill-rule",
    "fill-opacity",
    "color",
    "vector-effect",
    "paint-order",
    "shape-rendering",
}


def check_coordinates(data, points=False):
    """Read whole parameter groups, including implicit repeats and packed arc flags."""
    error = (
        "Check the SVG points list."
        if points
        else "Check for incomplete SVG path commands."
    )
    start = i = SPACE.match(data).end()
    if not data.isascii() or (not points and data[i : i + 1] not in ("m", "M")):
        raise ValueError(error)
    cmd = "L" if points else None
    groups = 0
    while i < len(data):
        explicit = not points and data[i].upper() in ARITY
        if explicit:
            cmd = data[i].upper()
            i = SPACE.match(data, i + 1).end()
            if cmd == "Z":
                cmd = None
                continue
        if not cmd:
            raise ValueError(error)
        for field in range(ARITY[cmd]):
            if data.startswith(",", i) and (field or (not explicit and i > start)):
                i = SPACE.match(data, i + 1).end()
            token = FLAG if cmd == "A" and field in (3, 4) else NUMBER
            match = token.match(data, i)
            if not match or not math.isfinite(float(match[0])):
                raise ValueError(error)
            if cmd == "A" and field in (0, 1) and float(match[0]) < 0:
                raise ValueError(error)
            i = SPACE.match(data, match.end()).end()
        if cmd == "M":
            cmd = "L"  # Remaining pairs after moveto are implicit lines.
        else:
            groups += 1
    if groups < (2 if points else 1):
        raise ValueError(error)


def colour(value):
    # svgelements silently maps unknown colours to black and vpype can drop alpha.
    if (
        value in ImageColor.colormap
        or re.fullmatch(r"#(?:[a-f0-9]{3}|[a-f0-9]{6})", value)
        or re.fullmatch(
            r"rgb\(\s*[0-9]{1,3}\s*,\s*[0-9]{1,3}\s*,\s*[0-9]{1,3}\s*\)", value
        )
    ):
        rgb = ImageColor.getrgb("".join(value.split()))
        if max(rgb) <= 255:
            return "#{:02x}{:02x}{:02x}".format(*rgb)
    raise ValueError(
        "Give every shape a solid stroke using a colour name, hex RGB or rgb(r,g,b)."
    )


def check_element(el, tag, inherited):
    """Resolve presentation attributes and the supported inline declarations once."""
    style = el.attrib.pop("style", "")
    for declaration in style.split(";"):
        if not declaration.strip():
            continue
        key, _, value = declaration.partition(":")
        key = key.strip().lower()
        if (
            key not in PRESENTATION
            or not value.strip()
            or "!" in value
            or "/*" in value
        ):
            raise ValueError(
                "Simplify inline styles to plain stroke and fill properties."
            )
        el.set(key, value.strip())

    if el.get("display", "inline").strip().lower() not in {
        "inline",
        "block",
        "inherit",
    } or el.get("visibility", "visible").strip().lower() not in {"visible", "inherit"}:
        raise ValueError("Remove hidden elements before plotting.")
    for key in ("opacity", "stroke-opacity"):
        if key in el.attrib:
            v = el.attrib.pop(key).strip()
            if not NUMBER.fullmatch(v) or float(v) != 1:
                raise ValueError("Use fully opaque strokes and groups.")
    state = inherited.copy()
    for key in ("stroke", "stroke-width"):
        v = el.attrib.pop(key, "inherit").strip().lower()
        if len(v) > 64:
            raise ValueError("Simplify stroke colours and widths.")
        if v != "inherit":
            state[key] = v
    if tag in {"svg", "g", "title", "desc"}:
        return state

    width = state.get("stroke-width", "1")
    number = NUMBER.match(width)
    if (
        not number
        or width[number.end() :] not in {"", "px", "pt", "in", "mm", "cm", "pc"}
        or not 0 < float(number[0]) < math.inf
    ):
        raise ValueError("Use positive, visible stroke widths.")
    el.set("stroke", colour(state.get("stroke", "")))
    el.set("stroke-width", width)
    if tag == "path":
        check_coordinates(el.get("d", ""))
    elif tag in {"polygon", "polyline"}:
        check_coordinates(el.get("points", ""), points=True)
    return state
