"""Intermediate meshes for two views of a stationary cabinet during loading."""

import cadquery as cq
from manual import model
from stop import HERE, X, key, roof

CACHE = HERE.parent / "mesh" / "square"

if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    d = model.build(-132, 4, 198)
    roof(d)
    keep = []
    for k in ("barrel", "nib"):
        d.pop(k)
    for s, t in ((-1, "L"), (1, "R")):
        d["stop" + t] = (key(s * X), "sun", None)
    for name, (p, col, _) in d.items():
        if name.endswith(("_allowance", "_zone")):
            continue
        if name == "sheet":
            col = "paper"
        path = CACHE / f"{col}-{name}.stl"
        cq.exporters.export(p, str(path), tolerance=0.05)
        keep.append(path.name)
    (CACHE / "manifest.txt").write_text("\n".join(keep) + "\n")
