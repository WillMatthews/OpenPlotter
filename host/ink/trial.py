"""Local logbook for a single pen, ink, speed, stock face and job. No device I/O."""

import argparse
import csv
import hashlib
import html
import io
import json
import math
from pathlib import Path

# Blank cells are unknown. 'yes' always identifies a problem in observation fields.
SETUP = [
    "pen",
    "nib",
    "ink",
    "paper",
    "gsm",
    "face",
    "holder",
    "conditions",
    "artwork",
    "full_proof",
    "fps",
    "gap_error_mm",
    "clock_error_s",
    "starts_missed",
    "tails",
    "wet_drag",
    "bleed",
    "roller_ink",
    "poor_detail",
    "binding",
]
HEAD = ["site", "settled_f", "draw_f", "clear_f", "travel_f", "gap_mm", "clip"]
CONTACT = [
    "target_s",
    "repeat",
    "press_id",
    "press_age_s",
    "offset",
    "stuck",
    "slide_id",
    "slide_age_s",
    "smear",
]
PAGES = [
    "page",
    "id",
    "feed_s",
    "plot_s",
    "dry_s",
    "eject_s",
    "service_s",
    "idle_tip_s",
    "restart_skip",
    "transfer",
    "smear",
    "marks",
    "stuck",
    "feed_fault",
]
BOOL = {
    "wet_drag",
    "bleed",
    "roller_ink",
    "poor_detail",
    "binding",
    "offset",
    "stuck",
    "smear",
    "restart_skip",
    "transfer",
    "marks",
    "feed_fault",
}
NUM = set(
    ["gsm", "fps", "gap_error_mm", "clock_error_s", "starts_missed", "tails"]
    + HEAD[1:6]
    + ["press_age_s", "slide_age_s"]
    + PAGES[2:8]
)
ZERO = {
    "dry_s",
    "service_s",
    "idle_tip_s",
    "starts_missed",
    "tails",
    "draw_f",
    "travel_f",
    "gap_mm",
}
WHOLE = set(["starts_missed", "tails"] + HEAD[1:5])


def template(speed, ages):
    if type(speed) != int or not 1 <= speed <= 40:
        raise ValueError("whole speed 1 to 40 mm/s")
    if (
        not isinstance(ages, list)
        or not ages
        or not all(type(n) == int and 1 <= n <= 86400 for n in ages)
        or sorted(set(ages)) != ages
    ):
        raise ValueError("list distinct whole waits in increasing order, 1 to 86400 s")
    return {
        "setup.csv": (["field", "value"], [[k] for k in SETUP]),
        "head.csv": (HEAD, [[k] for k in ["left", "centre", "right"]]),
        "contacts.csv": (
            CONTACT,
            [[str(n), str(i)] for n in ages for i in range(1, 4)],
        ),
        "pages.csv": (PAGES, [[str(i)] for i in range(1, 11)]),
    }


def proofs(folder, speed):
    from openplotter import job, pen_trial, virtual

    pen_trial.generate(folder, [speed])
    pattern = pen_trial.pattern(speed)
    paths = pattern.paths[-2:]
    if len(paths[0]) != 2 or len(paths[1]) != 37 or paths[-1][-1] != (245, 50):
        raise ValueError("pen pattern changed, review panel 06")
    patch = job.Layer(1, pattern.color, paths)
    commands, ink, _ = job.program(patch, draw_speed=speed)
    commands.append("M2")
    result = virtual.run(commands)
    if result.position != virtual.PARK:
        raise ValueError("patch did not park")
    stem = folder / f"wet-{speed}"
    stem.with_suffix(".nc").write_text("\n".join(commands) + "\n", encoding="ascii")
    stem.with_suffix(".svg").write_text(pen_trial.svg(patch, speed), encoding="utf8")
    print(f"Wet patch only   {ink:.1f} mm ink   {result.seconds:.1f} simulated seconds")
    return result.seconds


def new(root, speed=20, ages=None, proof=False):
    ages = [15, 30, 60] if ages is None else ages
    tables = template(speed, ages)
    root.mkdir(parents=True)
    (root / "plan.json").write_text(
        json.dumps({"speed_mm_s": speed, "ages_s": ages}, indent=2) + "\n"
    )
    for name, (fields, keys) in tables.items():
        with (root / name).open("x", encoding="utf8", newline="") as f:
            w = csv.writer(f)
            w.writerow(fields)
            for row in keys:
                w.writerow(row + [""] * (len(fields) - len(row)))
    if proof:
        proofs(root / "proof", speed)


def value(key, raw):
    if not raw:
        return None
    if key in BOOL:
        if raw.lower() not in ("yes", "no"):
            raise ValueError(f"{key} needs yes, no or a blank")
        return raw.lower() == "yes"
    if key not in NUM:
        return raw
    x = float(raw)
    if (
        not math.isfinite(x)
        or x < 0
        or (x == 0 and key not in ZERO)
        or x > 1e7
        or 0 < x < 1e-6
    ):
        raise ValueError(f"invalid {key}")
    if key in WHOLE and not x.is_integer():
        raise ValueError(f"{key} requires whole counts")
    if key in ("starts_missed", "tails") and x > 48:
        raise ValueError(f"{key} exceeds 48")
    return x


def read(root):
    hashes = {}

    def source(name):
        raw = (root / name).read_bytes()
        hashes[name] = hashlib.sha256(raw).hexdigest()
        return raw.decode("utf-8-sig")

    plan = json.loads(source("plan.json"))
    if not isinstance(plan, dict) or set(plan) != {"speed_mm_s", "ages_s"}:
        raise ValueError("unexpected plan")
    tables = template(plan["speed_mm_s"], plan["ages_s"])
    result = {}
    labels = set()
    for name, (fields, keys) in tables.items():
        rows = list(csv.reader(io.StringIO(source(name)), strict=True))
        if not rows or rows[0] != fields or len(rows) != len(keys) + 1:
            raise ValueError(f"{name} header or trial count changed")
        group = []
        for i, (r, key) in enumerate(zip(rows[1:], keys, strict=True), 2):
            row = [x.strip() for x in r]
            if row[: len(key)] != key or len(row) != len(fields):
                raise ValueError(
                    f"{name} row {i} expected {key} and {len(fields)} cells"
                )
            try:
                item = (
                    {key[0]: value(key[0], row[1])}
                    if name == "setup.csv"
                    else {k: value(k, x) for k, x in zip(fields, row, strict=True)}
                )
                for k in ("press_id", "slide_id", "id", "full_proof"):
                    if item.get(k):
                        label = item[k].casefold()
                        if label in labels:
                            raise ValueError(f"duplicate page or patch {label}")
                        labels.add(label)
                group.append(item)
            except ValueError as e:
                raise ValueError(f"{name} row {i} {e}") from e
        result[name[:-4]] = group
    result["setup"] = {k: v for item in result["setup"] for k, v in item.items()}
    return plan, result, hashes


def assess(root):
    plan, tables, hashes = read(root)
    s = tables["setup"]
    issues = []
    missing = []

    def faults(row):
        return [k for k, v in row.items() if k in BOOL and v]

    missing.extend("setup " + k for k, v in s.items() if v is None)
    issues.extend(
        "proof " + k
        for k in faults(s) + [k for k in ("starts_missed", "tails") if s[k]]
    )
    timings = []
    for row in tables["head"]:
        site = row["site"]
        if None in row.values() or not s["fps"] or not s["gap_error_mm"]:
            missing.append("head " + site)
            continue
        period = 1000 / s["fps"]
        timing = {
            "site": site,
            "settle_ms": row["settled_f"] * period,
            "clear_ms": row["clear_f"] * period,
            "draw_margin_ms": (row["draw_f"] - row["settled_f"] - 2) * period,
            "travel_margin_ms": (row["travel_f"] - row["clear_f"] - 2) * period,
            "gap_lower_mm": row["gap_mm"] - s["gap_error_mm"],
        }
        if timing["draw_margin_ms"] <= 0:
            issues.append(site + " late settle or unresolved")
        if timing["travel_margin_ms"] <= 0:
            issues.append(site + " late lift or unresolved")
        if timing["gap_lower_mm"] < 4:
            issues.append(site + " lift below 4 mm trial target")
        timings.append(timing)
    err = s["clock_error_s"]
    ladder = []
    # A candidate needs six fresh coupons. Do not pool nominal waits or
    # assume that a longer wait cures an observed contrary result.
    for age in plan["ages_s"]:
        group = [r for r in tables["contacts"] if int(r["target_s"]) == age]
        touched = [r for r in group if any(v is not None for v in list(r.values())[2:])]
        done = [r for r in touched if None not in r.values()]
        failures = [f"pair {r['repeat']} {k}" for r in touched for k in faults(r)]
        actual = [
            r[k]
            for r in touched
            for k in ("press_age_s", "slide_age_s")
            if r[k] is not None
        ]
        if any(abs(t - age) > max(2, age * 0.10) for t in actual):
            failures.append("outside timing window")
        low = high = None
        if actual and err:
            low = min(actual) - err
            high = max(actual) + err
            if low <= 0:
                failures.append("timer unresolved")
        wait = (
            math.ceil(max(age, high))
            if len(done) == 3 and high and not failures
            else None
        )
        ladder.append(
            {
                "age_s": age,
                "complete": len(done),
                "started": len(touched),
                "failures": failures,
                "min_s": low,
                "max_s": high,
                "test_wait_s": wait,
            }
        )
    available = []
    for row in ladder:
        if not row["test_wait_s"]:
            continue
        conflict = any(
            other["started"]
            and not other["test_wait_s"]
            and (
                other["age_s"] >= row["age_s"]
                or other["max_s"] is None
                or other["max_s"] >= row["min_s"]
            )
            for other in ladder
            if other is not row
        )
        if not conflict:
            available.append(row["test_wait_s"])
    candidate = min(available, default=None)
    if not candidate:
        missing.append("no consistent set of three paired contacts")
        if any(t["failures"] for t in ladder):
            issues.append("contact fault without a later consistent interval")
    if issues or any(m.startswith(("setup", "head")) for m in missing):
        candidate = None
    observed = []
    segments = ["feed_s", "plot_s", "dry_s", "eject_s", "service_s"]
    for r in tables["pages"]:
        label = "page " + r["page"]
        issues.extend(label + " " + k for k in faults(r))
        if None in r.values():
            missing.append(label)
        if candidate and r["dry_s"] is not None and r["dry_s"] - err < candidate:
            issues.append(label + " short or unresolved wait")
        if all(r[k] is not None for k in segments):
            observed.append(r)
    totals = {k: sum(p[k] for p in observed) for k in segments}
    elapsed = sum(totals.values())
    estimates = []
    if observed:
        work = (elapsed - totals["dry_s"]) / len(observed)
        for wait in sorted(set(plan["ages_s"] + ([candidate] if candidate else []))):
            estimates.append(
                {
                    "dry_s": wait,
                    "ten_s": 10 * (work + wait),
                    "pages_h": 3600 / (work + wait),
                }
            )
    recommendation = candidate if not issues else None
    if issues:
        stage = "Stop and investigate"
    elif candidate and all(m.startswith("page ") for m in missing) and missing:
        stage = "Supervised page trial only"
    elif missing:
        stage = "Incomplete observations"
    else:
        stage = "Review the ten sheets in person"
    return {
        "stage": stage,
        "approval": False,
        "plan": plan,
        "input_sha256": hashes,
        "observations": tables,
        "timing": timings,
        "ladder": ladder,
        "next_trial_wait_s": recommendation,
        "issues": issues,
        "missing": missing,
        "timed_pages": len(observed),
        "phase_totals_s": totals,
        "elapsed_s": elapsed,
        "pages_h": len(observed) * 3600 / elapsed if elapsed else None,
        "max_idle_tip_s": max(
            (p["idle_tip_s"] for p in tables["pages"] if p["idle_tip_s"] is not None),
            default=None,
        ),
        "scenarios": estimates,
    }


def display(x):
    if x is None:
        return "—"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, float):
        return f"{x:.2f}"
    return html.escape(str(x))


def table(fields, rows):
    def cells(items, tag):
        return "<tr>" + "".join(f"<{tag}>{display(v)}</{tag}>" for v in items) + "</tr>"

    return (
        '<div class="scroll"><table><thead>'
        + cells(fields, "th")
        + "</thead><tbody>"
        + "".join(cells(row, "td") for row in rows)
        + "</tbody></table></div>"
    )


def render(result, example=False):
    r = result
    setup = r["observations"]["setup"]

    def summary(key):
        return ", ".join(display(x) for x in r[key]) or "None recorded"

    stamp = (
        "GENERATED EXAMPLE · FICTIONAL READINGS"
        if example
        else "LOCAL OBSERVATIONS · UNVERIFIED"
    )
    wait = r["next_trial_wait_s"] if not example else None
    out = [
        """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>OpenPlotter | Ink trial</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:26px;max-width:1040px;background:#faf8ee;color:#143749;font:16px/1.5 system-ui,sans-serif}header{border-bottom:3px solid #19735d;padding:12px 0;font-weight:bold;letter-spacing:.06em;font-size:.91em}
h1{margin:.5em 0 .15em;font-size:2em}h2{font-size:1.23em;margin:.4em 0}section{padding:14px 20px;margin:18px 0;background:white;border-radius:10px;break-inside:avoid}p{margin:.5em 0}strong{color:#a83a13}small{font-size:.88em;color:#425969}.scroll{overflow-x:auto}table{border-collapse:collapse;font-size:.91em;width:100%;font-variant-numeric:tabular-nums}td,th{padding:.5em .45em;border-bottom:1px solid #cad7d3;text-align:left;vertical-align:top}th{color:#10705e}td{overflow-wrap:anywhere}.bar{display:flex;height:20px;margin-top:1em;width:100%;border-radius:4px;overflow:hidden}.key{font-size:.85em;display:flex;justify-content:space-between;flex-wrap:wrap;gap:.5em;margin:.6em 0}summary{cursor:pointer} @media print{body{padding:0;font-size:12px}.scroll{overflow:visible}}
</style>""",
        f"<header>OPENPLOTTER &nbsp; / &nbsp; {stamp}</header>",
        f"<h1>{display(r['stage'])}</h1><p>{display(setup['pen'])} · {display(setup['nib'])} · {display(setup['paper'])} · {display(setup['gsm'])} gsm · {r['plan']['speed_mm_s']} mm/s</p>",
        "<p>No automatic approval or queue changes. Blank cells mean unknown.</p>",
        "<section><h2>What needs attention</h2>",
        f"<p><strong>{summary('issues')}</strong></p>",
        f"<p>Missing observations · {summary('missing')}</p>",
        (
            f"<p>Supervised comparison only · test at least {wait} s after raised, parked Idle. Include the timing allowance when checking actual waits. Never shorten a longer interval on this evidence alone.</p>"
            if wait
            else "<p>No delay proposed for a page trial.</p>"
        ),
        "</section>",
        "<section><h2>Pen response</h2><p>Two frame intervals are deducted from each time margin. Gap is measured lift less its stated error. Check 4 mm clearance and positive timing margins.</p>",
        table(
            [
                "Site",
                "Settle ms",
                "Draw margin ms",
                "Clear ms",
                "Travel margin ms",
                "Lower gap mm",
            ],
            (
                [
                    v[k]
                    for k in (
                        "site",
                        "settle_ms",
                        "draw_margin_ms",
                        "clear_ms",
                        "travel_margin_ms",
                        "gap_lower_mm",
                    )
                ]
                for v in r["timing"]
            ),
        ),
        "<small>Inspect any tails, skips, crossings and wheel marks before changing a drying interval.</small></section>",
        "<section><h2>Independent contact tests</h2>",
        table(
            ["Age s", "Pairs logged", "Earliest s", "Latest s", "Exceptions"],
            (
                [
                    v["age_s"],
                    f"{v['complete']} / 3",
                    v["min_s"],
                    v["max_s"],
                    ", ".join(v["failures"])
                    or ("None observed" if v["complete"] == 3 else "Incomplete"),
                ]
                for v in r["ladder"]
            ),
        ),
        "<small>Times include clock uncertainty. Each pair needs two fresh patches. Timings start at final ink.</small></section>",
        "<section><h2>Observed service time</h2>",
    ]
    if r["timed_pages"]:
        n = r["timed_pages"]
        out.append(
            f"<p>{n} timed page attempts · {r['elapsed_s']:.1f} s total · {r['pages_h']:.2f} attempts/h · longest uncapped interval {display(r['max_idle_tip_s'])} s</p>"
        )
        segments = list(
            zip(
                r["phase_totals_s"].items(),
                ("#17596c", "#1f866c", "#dc9a39", "#997650", "#954060"),
                strict=True,
            )
        )
        out.append(
            '<div class="bar">'
            + "".join(
                f'<span style="background:{colour};width:{100 * seconds / r["elapsed_s"]:.5f}%"></span>'
                for (_, seconds), colour in segments
            )
            + "</div>"
        )
        out.append(
            '<div class="key">'
            + "".join(
                f"<span>{key[:-2].capitalize()} {sec / n:.1f} s/page</span>"
                for (key, sec), _ in segments
            )
            + "</div>"
        )
        out.append("<h2>What if only the wait changes?</h2>")
        out.append(
            table(
                ["Wait s", "Ten attempts, min", "Attempts / h"],
                ([v["dry_s"], v["ten_s"] / 60, v["pages_h"]] for v in r["scenarios"]),
            )
        )
        out.append(
            "<small>Includes recorded interruptions. Assumes a serial process and unchanged artwork. These rates include rejects. A shorter time here gives no evidence that ink dried.</small>"
        )
    else:
        out.append(
            "<p>Measure feed, plot, dry, eject and service seconds on a real page to calculate rates.</p>"
        )
    out.append("</section><details><summary>Inspect the inputs</summary>")
    out.append(table(["Setting", "Observation"], setup.items()))
    for key in ("head", "contacts", "pages"):
        rows = r["observations"][key]
        out.extend(
            [
                f"<h2>{key.capitalize()}</h2>",
                table(list(rows[0]), [list(row.values()) for row in rows]),
            ]
        )
    out.append("</details><footer>" + stamp + "</footer></html>")
    return "\n".join(out) + "\n"


def publish(root, out):
    r = assess(root)
    out.mkdir(parents=True)
    (out / "report.json").write_text(
        json.dumps(r, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    (out / "report.html").write_text(render(r), encoding="utf8")
    print(r["stage"], "·", out / "report.html", "· no automated approval")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="operation", required=True)
    init = commands.add_parser("new")
    init.add_argument("root", type=Path)
    init.add_argument("--speed", type=int, default=20)
    init.add_argument("--ages", nargs="+", type=int, default=[15, 30, 60])
    init.add_argument(
        "--proof",
        action="store_true",
        help="export local pen trial and wet patch files via installed host",
    )
    report = commands.add_parser("report")
    report.add_argument("root", type=Path)
    report.add_argument("--out", type=Path)
    args = p.parse_args()
    try:
        if args.operation == "new":
            new(args.root, args.speed, args.ages, args.proof)
        else:
            publish(args.root, args.out or args.root / "report")
    except (ValueError, RuntimeError, OSError, csv.Error, ImportError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
