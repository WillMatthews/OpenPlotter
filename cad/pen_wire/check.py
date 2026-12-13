"""Static and carriage-mounted fit screens."""

from runpy import run_path

import wire as w
from wire import d


def fixture():
    fascia = run_path(str(w.ROOT / "electronics/fascia/fit.py"))
    model = fascia["model"]
    items = model.shelf.build(**model.integration.POSES["draw"])
    obs = fascia["overlay"](model.build(items))
    obs.update(
        {
            "panel_" + k: p.val()
            for k, p in (fascia["loom"]()[0] | fascia["anchors"](94)).items()
        }
    )
    for k in list(d.m.moving(0, 0, 12)) + list(d.sweep.installed()[1]) + ["motion_J8"]:
        obs.pop(k, None)
    from glazing import model as glass

    obs.update(d.sweep.solids(glass.parts()))
    obs["clevisL"] = w.block(-156, -25, 16.25, 10.5, 13, 32.5).val()
    obs["lipL"] = obs["lipL"].cut(w.post(*w.BORE, 87, 101, 4).val())
    return obs


def carriage():
    parts = d.pose(0, 0)
    for name in ("mast", "loop", "railL", "railR"):
        del parts[name]
    obs = d.sweep.solids(parts | d.sweep.pack(d.sweep.installed()[1]))
    v = d.sweep.vertical
    obs["barrel"] = v(0, -9, 54.9, 19.5, 8).union(v(0, -9, 70.4, 131.6, 12)).val()
    obs["adapter"] = (
        v(0, -9, 71, 20, 14)
        .union(v(0, -9, 87, 6, 19))
        .union(v(0, -9, 89, 11, 15))
        .val()
    )
    obs["horn"] = w.block(13, -8.625, 87.8, 13, 2.25, 7).val()
    return obs


def candidates(a, b, dx=(0, 0), margin=0):
    return not (
        a.xmax + dx[1] + margin < b.xmin
        or a.xmin + dx[0] - margin > b.xmax
        or a.ymax + margin < b.ymin
        or a.ymin - margin > b.ymax
        or a.zmax + margin < b.zmin
        or a.zmin - margin > b.zmax
    )


def inspect(parts, obs):
    bounds = {k: s.BoundingBox() for k, s in obs.items()}
    fails = []
    for name, s in parts.items():
        b = s.BoundingBox()
        if not s.isValid() or len(s.Solids()) != 1:
            fails.append(name)
        for k, o in obs.items():
            if not candidates(b, bounds[k], margin=0.65):
                continue
            if candidates(b, bounds[k]):
                vol = s.intersect(o).Volume()
                if vol > 1e-5:
                    fails.append((name, k, vol))
                    print("HIT", fails[-1], flush=True)
            if name in (
                "static_tail",
                "static_lead",
                "static_socket",
                "mobile_stock",
                "mobile_pigtail",
            ):
                gap = s.distance(o)
                if gap < 2:
                    print("GAP", name, k, round(gap, 3), flush=True)
        obs[name] = s
        bounds[name] = b
    return fails


def run():
    oldfixed = fixture()
    oldmobile = carriage()
    newfixed = {"static_" + k: p.val() for k, p in w.fixed().items()}
    newmobile = {"mobile_" + k: p.val() for k, p in w.moving().items()}
    fails = inspect(newfixed, oldfixed.copy()) + inspect(newmobile, oldmobile.copy())
    bounds = {k: s.BoundingBox() for k, s in (oldfixed | newfixed).items()}
    for k, s in (newmobile | oldmobile).items():
        b = s.BoundingBox()
        for n, o in ((newfixed | oldfixed) if k in newmobile else newfixed).items():
            if candidates(b, bounds[n], (-132, 130), 0.1):
                c = bounds[n]
                # Project each box over the entire relative X stroke in both frames.
                sweep = w.box(
                    c.xmin - 130, c.xmax + 132, c.ymin, c.ymax, c.zmin, c.zmax
                ).val()
                gap = s.distance(sweep)
                if gap < 0.1:
                    rev = w.box(
                        b.xmin - 132, b.xmax + 130, b.ymin, b.ymax, b.zmin, b.zmax
                    ).val()
                    gap = max(gap, o.distance(rev))
                print("X", k, n, round(gap, 3), flush=True)
                if gap < 0.1:
                    fails.append((k, n, gap))
    if fails:
        raise ValueError(fails)
    print(
        f"Screen passed, {len(oldfixed)} stationary items, {len(oldmobile)} moving. {len(newmobile) + len(newfixed)} new parts."
    )


if __name__ == "__main__":
    run()
    import elastic

    elastic.audit()
