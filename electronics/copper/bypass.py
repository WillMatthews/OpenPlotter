"""Find the two local 5VOUT return paths in the released top copper."""

from collections import deque

import shapely as sh

from electronics.copper.readback import HERE, read


def path(features, start, end, net):
    parts = [
        f
        for f in features
        if f.net == net and (f.kind == "track" or f.pad in (start, end))
    ]
    (src,) = [i for i, f in enumerate(parts) if f.pad == start]
    (dst,) = [i for i, f in enumerate(parts) if f.pad == end]
    todo = deque([[src]])
    seen = {src}
    tree = sh.STRtree([f.shape for f in parts])
    while todo:
        route = todo.popleft()
        i = route[-1]
        if i == dst:
            return [parts[k] for k in route]
        for j in tree.query(parts[i].shape, predicate="intersects"):
            if (
                j not in seen
                and parts[i].shape.intersection(parts[j].shape).area > 1e-5
            ):
                seen.add(j)
                todo.append(route + [j])
    raise ValueError("no direct top return " + start)


def inspect(features, drills):
    for u, c, axis in (("U2", "C12", "X"), ("U3", "C22", "Y")):
        plus = path(features, c + ".1", u + ".8", axis + "_REG")
        minus = path(features, c + ".2", u + ".29", "GND")
        target = minus[-1].shape
        ground = sh.union_all([f.shape for f in minus[:-1]]).difference(target)
        forbidden = [
            f
            for f in features
            if f.net == "GND"
            and f not in minus
            and f.shape.intersects(ground)
            and f.shape.intersection(ground).area > 1e-6
        ]
        if forbidden:
            raise ValueError(
                f"{c} shares a ground branch outside the exposed pad: {[f.pad or f.kind for f in forbidden]}"
            )
        if any(h.intersects(ground) for h in drills):
            raise ValueError(c + " return crosses a drill")
        yield u, c, plus, minus


if __name__ == "__main__":
    layers, d, _ = read(HERE.parent / "motion/fab/gerbers.zip")
    for u, c, p, m in inspect(layers["motion-F_Cu.gbr"], d):
        print(u, c, len(p) - 2, len(m) - 2)
