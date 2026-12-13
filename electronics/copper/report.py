"""Spacing between separate electrical groups and synthetic uniform copper loss."""

import csv
from collections import defaultdict

import shapely as sh
from shapely.ops import nearest_points

from electronics.copper.readback import HERE, audit, islands, read


def gap(groups):
    by_layer = defaultdict(list)
    for key, g in groups.items():
        for layer, p, _ in g:
            by_layer[layer].append((p, key))
    best = 1e6
    for name, pairs in by_layer.items():
        polys, ids = zip(*pairs)
        tree = sh.STRtree(polys)
        for i, p in enumerate(polys):
            for j in tree.query(p, predicate="dwithin", distance=min(0.5, best + 1e-6)):
                if i >= j or ids[i] == ids[j]:
                    continue
                d = p.distance(polys[j])
                if d < best - 1e-8:
                    best = d
                    a, b = nearest_points(p, polys[j])
                    at = (
                        name.split("-")[-1].split(".")[0],
                        (a.x + b.x) / 2,
                        (a.y + b.y) / 2,
                    )
    if best == 1e6:
        raise ValueError("no close pairs")
    return round(best, 5), at[0], round(at[1], 3), round(at[2], 3)


def report():
    rows = []
    for path in sorted(HERE.parent.rglob("fab/gerbers.zip")):
        name = path.parents[1].name
        layers, plated, plain = read(path)
        groups = islands(layers, plated, plain)
        n, pads, floating = audit(groups)
        if floating:
            raise ValueError("isolated copper")
        values = [name, len(layers), len(plated), len(plain), n, *gap(groups)]
        for loss in (0.025, 0.050):
            g = islands(layers, plated, plain, loss=loss)
            try:
                count, refs, unused = audit(g)
                values.append(
                    "OK" if (count, refs) == (n, pads) and not unused else "inspect"
                )
            except ValueError as err:
                values.append(str(err))
        rows.append(values)
        print(*values, flush=True)
    with (HERE / "results.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            [
                "board",
                "layers",
                "plated",
                "plain",
                "groups",
                "separation_mm",
                "layer",
                "x_mm",
                "y_mm",
                "inward_25um",
                "inward_50um",
            ]
        )
        writer.writerows(rows)


if __name__ == "__main__":
    report()
