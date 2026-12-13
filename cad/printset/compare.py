"""Compare the plates to CAD by volume, including parts installed at an angle."""

import shelf
from build import OUT, measure
from manual import model
from selection import selection


def compare(data, parts):
    missing = {name for name, (_, _, bed) in data.items() if bed} - parts.keys()
    if missing:
        raise ValueError(missing)
    errors = {}
    for name, stem in parts.items():
        size = measure(OUT / (stem + ".stl"))
        shape = data[name][0].val()
        volume = shape.Volume()
        errors[name] = abs(size[3] / volume - 1)
        if errors[name] > 0.002:
            raise ValueError((name, volume, size))
    print(
        len(parts),
        "matches. Worst relative volume difference",
        max(errors.items(), key=lambda p: p[1]),
        flush=True,
    )


if __name__ == "__main__":
    compare(model.build(), selection(False))
    compare(shelf.build(), selection(True))
