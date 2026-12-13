"""Installed envelope checks. Both slot shapes, release, fork and smoked screen."""

from centre import model as m
from centre import slack
from electrics import ensure_clear
from hand_lever import model as h
from panels import rail
from rig import NIP, PAPER
from visor import model as visor


def envelopes():
    # Straight insertion at +1.9, then down over the lower edge.
    # Bound all widths. Keep the hanging lip separate from the sill.
    paths = {
        "outer": m.box(147.9, m.OUT, -180, -40, 9, m.TOP + m.LIFT),
        "push": m.box(m.EDGE, 156, -60, -34.3, 52 - m.DROP + m.LIFT, m.TOP + m.LIFT),
        "sill": m.box(m.EDGE, 156, -42, -34.3, 52, m.TOP + m.LIFT),
        "hook": m.box(m.EDGE, 156, -40 + 4.1, -34.3, 52 - m.DROP, m.TOP + m.LIFT),
    }
    result = {}
    for name, p in paths.items():
        result[name] = (p,)
        result[name + "_L"] = (p.mirror("YZ"),)
    return result


def check():
    guides = m.pair()
    path = envelopes()
    for jaw in (4.1, m.JAW):
        for index, p in enumerate(slack.contacts(m.guide(jaw=jaw), jaw=jaw)):
            path[f"contact_{jaw}_{index}R"] = (p,)
            path[f"contact_{jaw}_{index}L"] = (p.mirror("YZ"),)
    for angle in (0, h.OPEN):
        machine = visor.fit(h.build(angle, tool=True))
        cut = rail.install(machine)[0]
        for name, host in (("printed", machine), ("cut", cut)):
            ensure_clear(guides, host)
            ensure_clear(path, host)
            print(
                name, angle, len(host), "parts + insertion envelopes clear", flush=True
            )
        if angle == h.OPEN:
            # Test the widest card along the loading path, narrow guide
            # pairs have the same relationship to their own rated size.
            page = m.box(-149.5, 149.5, -400, 198, NIP, NIP + PAPER)
            ensure_clear(
                {"page": (page,)},
                {k: v for k, v in cut.items() if k not in ("sheet", "pusher")}
                | m.pair(299),
            )
            print("299 mm sheet through open nip clear", flush=True)
            return cut


if __name__ == "__main__":
    from centre.export import assembly

    assembly(check())
