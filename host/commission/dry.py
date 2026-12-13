"""Record and inspect hand-operated dry paper trials. No device or network access."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import date
from decimal import Decimal, InvalidOperation
from html import escape
from io import StringIO
from math import comb
from pathlib import Path
from statistics import median

D = Decimal
KEYS = (
    "source",
    "date",
    "operator",
    "revision",
    "stock_lot_grain",
    "conditions",
    "evidence",
    "edge_error_mm",
    "insertion_error_mm",
    "time_error_ms",
    "no_stock",
    "blocked_path",
    "retained_tail",
)
DRILLS = KEYS[-3:]
FIELDS = (
    "batch",
    "slot",
    "id",
    "found",
    "left_mm",
    "right_mm",
    "insertion_mm",
    "drop_ms",
    "seat_ms",
    "result",
    "note",
)
FAULTS = {
    "jam",
    "pickup",
    "transfer",
    "exit",
    "double",
    "skip",
    "skew",
    "rub",
    "crease",
    "tear",
    "hang",
    "miss",
    "early",
    "order",
    "assist",
    "other",
}


def layout(tens):
    if tens not in (3, 10):
        raise ValueError("choose three or ten full batches")
    key = 0
    for batch, size in [("A", 1), ("B", 3)] + [
        (f"T{i:02}", 10) for i in range(1, tens + 1)
    ]:
        for slot in range(1, size + 1):
            key += 1
            yield batch, str(slot), str(key)


def save_csv(path, header, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def new(folder, tens):
    rows = [[*key, *([""] * 8)] for key in layout(tens)]
    folder.mkdir(parents=True, exist_ok=False)
    save_csv(
        folder / "setup.csv",
        ["field", "value"],
        [(k, "") for k in KEYS] + [("ten_sheet_batches", tens)],
    )
    save_csv(folder / "sheets.csv", FIELDS, rows)


def read(path, fields, hashes):
    raw = path.read_bytes()
    hashes[path.name] = hashlib.sha256(raw).hexdigest()
    rows = csv.reader(StringIO(raw.decode("utf-8-sig")), strict=True)
    if tuple(next(rows, ())) != tuple(fields):
        raise ValueError(f"{path} unexpected header")
    for i, row in enumerate(rows, 2):
        if len(row) != len(fields):
            raise ValueError(f"{path} row {i} expected {len(fields)} fields")
        yield tuple(v.strip() for v in row)


def number(value, label, positive=False):
    if not value:
        return None
    try:
        n = D(value)
    except InvalidOperation as exc:
        raise ValueError(f"invalid {label}") from exc
    if (
        not n.is_finite()
        or abs(n) > 1000000
        or n.as_tuple().exponent < -8
        or positive
        and n <= 0
    ):
        raise ValueError(f"invalid {label}")
    return n


def upper(bad, n):
    """Exact one-sided binomial 95% upper confidence bound for non-clean outcomes."""
    if not n:
        return None
    if bad == n:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(60):
        p = (lo + hi) / 2
        cdf = sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(bad + 1))
        if cdf > 0.05:
            lo = p
        else:
            hi = p
    return hi


def summarize(clean, n):
    return {
        "clean": clean,
        "n": n,
        "non_clean": n - clean,
        "upper95": upper(n - clean, n),
    }


def assess(key, row, errors):
    _batch, _slot, page = key
    found, l, r, entry, drop, seat, result, note = row
    failures = []
    pending = []
    flags = set(result.split("+")) if result else set()
    if (
        flags - FAULTS - {"ok", "excluded", "not_run"}
        or ("ok" in flags or "not_run" in flags)
        and len(flags) > 1
    ):
        raise ValueError(f"sheet {page} invalid result {result!r}")
    evidence = any(row[:6])
    attempted = evidence or bool(flags - {"not_run"})
    if flags == {"not_run"} and evidence:
        failures.append("readings on unstarted row")
    if not attempted:
        pending.append("not run" if result == "not_run" else "no record")
    else:
        failures.extend(sorted(flags & FAULTS))
        if "excluded" in flags:
            pending.append("excluded")
        if not result:
            pending.append("inspection missing")
        if flags != {"ok"} and not note:
            pending.append("reason missing")
        if found and found != page:
            failures.append("unexpected sheet ID")
        if not found:
            pending.append("output ID unknown")
        left, right, depth, fall, arrival = (
            number(value, f"{name} on sheet {page}")
            for name, value in zip(FIELDS[4:9], (l, r, entry, drop, seat), strict=True)
        )
        edge, insert, clock = errors

        def at_most(name, value, err, limit):
            if value > limit:
                failures.append(name)
            elif err is None or value + err > limit:
                pending.append(name + " uncertain")

        if left is None or right is None:
            pending.append("missing edge")
        for side, v in (("left origin", left), ("right origin", right)):
            if v is not None:
                at_most(side, abs(v), edge, D("0.5"))
        if left is not None and right is not None:
            at_most("skew", abs(left - right), 2 * edge if edge else None, D("0.20"))
        if depth is None:
            pending.append("missing insertion")
        else:
            at_most("shallow entry", -depth, insert, D(-10))
        if fall is None or arrival is None:
            pending.append("missing drop or seat")
        if fall is not None:
            if fall <= 0:
                failures.append("premature drop")
            elif clock is None or fall <= clock:
                pending.append("drop time uncertain")
        if arrival is not None and arrival <= 0:
            failures.append("invalid seat time")
        if fall is not None and arrival is not None:
            if arrival <= fall:
                failures.append("seat at or before drop")
            elif clock is None or arrival - fall <= 2 * clock:
                pending.append("drop order uncertain")
    return dict(zip(FIELDS, (*key, *row), strict=True)) | {
        "attempted": attempted,
        "excluded": "excluded" in flags,
        "failures": failures,
        "pending": pending,
        "status": "FAIL" if failures else "INCOMPLETE" if pending else "PASS",
    }


def evaluate(folder):
    hashes = {}
    rows = list(read(folder / "setup.csv", ("field", "value"), hashes))
    if [k for k, v in rows] != [*KEYS, "ten_sheet_batches"]:
        raise ValueError("missing, reordered or duplicate setup fields")
    setup = dict(rows)
    try:
        tens = int(setup["ten_sheet_batches"])
    except ValueError as exc:
        raise ValueError("invalid batch count") from exc
    keys = list(layout(tens))
    missing = [k for k, v in rows if not v]
    failures = []
    if setup["source"] not in ("", "synthetic", "bench"):
        raise ValueError("source must be bench or synthetic")
    if setup["date"]:
        date.fromisoformat(setup["date"])
    for drill in DRILLS:
        if setup[drill] not in ("", "held", "continued"):
            raise ValueError(f"expected held or continued for {drill}")
        if setup[drill] == "continued":
            failures.append(drill + " continued")
    errors = [number(setup[k], k, True) for k in KEYS[7:10]]
    records = {}
    for row in read(folder / "sheets.csv", FIELDS, hashes):
        key = row[:3]
        if key not in keys or key in records:
            raise ValueError(
                f"unplanned or duplicate row {key}. Preserve retries as separate trials."
            )
        records[key] = row[3:]
    IDs = Counter(row[0] for row in records.values() if row[0])
    pages = []
    batches = {}
    stop = None
    for key in keys:
        p = assess(key, records.get(key, ("",) * 8), errors)
        if key not in records:
            p["pending"] = ["deleted row"]
        if IDs[p["found"]] > 1:
            p["failures"].append("duplicate output ID")
            p["status"] = "FAIL"
        if stop and p["attempted"]:
            p["after_hold"] = stop
        if not stop and p["status"] != "PASS":
            stop = p["id"]
        pages.append(p)
        batches.setdefault(p["batch"], []).append(p)
    summary = []
    for name, group in batches.items():
        attempted = sum(p["attempted"] for p in group)
        passed = sum(p["status"] == "PASS" for p in group)
        failed = sum(p["status"] == "FAIL" for p in group)
        after = sum("after_hold" in p for p in group)
        state = (
            "FAIL"
            if failed or failures
            else "INCOMPLETE"
            if passed != len(group) or after or missing
            else "PASS"
        )
        summary.append(
            {
                "batch": name,
                "planned": len(group),
                "attempts": attempted,
                "clean": passed,
                "failed": failed,
                "excluded": sum(p["excluded"] for p in group),
                "after_hold": after,
                "status": state,
            }
        )
    attempted = [p for p in pages if p["attempted"]]
    clean = [p for p in attempted if p["status"] == "PASS"]
    started = [b for b in summary if b["planned"] == 10 and b["attempts"]]
    if any(b["failed"] for b in summary):
        failures.append("sheet fault")
    if any("after_hold" in p for p in pages):
        missing.append("observations after unresolved sheet " + stop)
    if len(clean) != len(pages):
        missing.append("clean sequence not complete")
    if any(setup[k] == "continued" for k in DRILLS) and attempted:
        failures.append("attempt after failed drill")
    # Cluster statistics count the ten-sheet outcome even if an earlier
    # attempt stopped the protocol. This does not clear that earlier hold.
    times = [float(p["seat_ms"]) for p in clean]
    return {
        "setup": setup,
        "hashes": hashes,
        "status": "FAIL" if failures else "INCOMPLETE" if missing else "PASS",
        "failures": failures,
        "pending": missing,
        "hold_at": stop,
        "planned": len(pages),
        "attempts": summarize(len(clean), len(attempted)),
        "tens": summarize(sum(b["clean"] == 10 for b in started), len(started)),
        "excluded": sum(p["excluded"] for p in pages),
        "not_run": sum(p["result"] == "not_run" and not p["attempted"] for p in pages),
        "no_record": sum(
            not p["attempted"] and p["result"] != "not_run" for p in pages
        ),
        "fault_counts": dict(Counter(f for p in pages for f in p["failures"])),
        "seat_ms": {"n": len(times), "median": median(times), "max": max(times)}
        if times
        else None,
        "batches": summary,
        "sheets": pages,
    }


def h(value):
    return escape(str(value))


def html(report):
    r = report
    s = r["setup"]
    banner = {"synthetic": "FICTIONAL EXAMPLE", "bench": "RECORDED BY OPERATOR"}.get(
        s["source"], "SOURCE MISSING"
    )

    def ratio(data):
        return f"{data['clean']} / {data['n']}"

    def interval(data):
        return f"{100 * data['upper95']:.1f}%" if data["n"] else "—"

    def table(labels, body):
        return (
            "<table><thead><tr>"
            + "".join(f"<th>{h(n)}</th>" for n in labels)
            + "</tr></thead><tbody>"
            + body
            + "</tbody></table>"
        )

    def row(values, status=""):
        return (
            f'<tr class="{status}">'
            + "".join(f"<td>{h(v)}</td>" for v in values)
            + "</tr>"
        )

    def metrics(label, data):
        return row([label, ratio(data), data["non_clean"], interval(data)])

    a = r["attempts"]
    timing = r["seat_ms"]
    body = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Dry paper trial · {banner}</title>
<style>
body{{background:#f4f5f1;color:#163644;font:15px/1.5 system-ui,sans-serif;max-width:1070px;margin:auto;padding:3%}}
h1{{font-size:clamp(22px,4vw,37px);margin:0}} h2{{margin-bottom:5px}}article{{overflow-x:auto}}
table{{width:100%;border-collapse:collapse;background:white;font-variant-numeric:tabular-nums}}
td,th{{padding:6px;border-bottom:1px solid #d9e1df;text-align:left}}th{{background:#163644;color:white}}
.FAIL{{background:#fce5d9;color:#852910}}.INCOMPLETE{{background:#fdf3ce;color:#654610}}
strong{{color:#096859}}small{{font-size:13px}} td{{overflow-wrap:anywhere}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}
@media print{{body{{padding:0;font-size:10px}} tr{{break-inside:avoid}} h2{{break-after:avoid}} article{{overflow:visible}}}}
</style><body>
<strong>OPENPLOTTER &nbsp; / &nbsp; {banner}</strong>
<h1>Hand-operated pocket trial · {r["status"]}</h1>
<p>{h(s["revision"])} &nbsp; / &nbsp; {h(s["stock_lot_grain"])} &nbsp; / &nbsp; {h(s["date"])}</p>
<p><b>{r["planned"]} planned</b> · {a["n"]} attempted including {r["excluded"]} excluded · {r["not_run"]} not run · {r["no_record"]} missing</p>
<p>{h("; ".join(r["failures"] + r["pending"]))}</p>
<p>{"First sheet requiring review is " + h(r["hold_at"]) + "." if r["hold_at"] else ""} This screen cannot qualify powered feeding, drawing quality or automatic operation.</p>
<h2>What was observed</h2>
{table(["Group", "Clean / started", "Not clean", "95% upper bound¹"], metrics("Sheets incl. warm-up", a) + metrics("Batches planned for ten", r["tens"]))}
<p><small>¹ One-sided exact binomial upper bound on the rate of outcomes without a clean record. Exclusions and incomplete starts count against success. Independence and a constant rate are assumptions. Shared stack conditions and stopping at a fault can invalidate those assumptions.</small></p>
"""
    if timing:
        body += f"<p>On {timing['n']} individually clean sheets the release-to-seat median was {timing['median']:g} ms. Slowest was {timing['max']:g} ms. A hang has no successful seat time.</p>"
    if r["fault_counts"]:
        body += (
            "<p><b>Faults, including overlapping causes</b> &nbsp; "
            + " · ".join(f"{h(k)} × {v}" for k, v in r["fault_counts"].items())
            + "</p>"
        )
    body += "<h2>Batch decisions</h2>" + table(
        [
            "Batch",
            "Plan",
            "Tried",
            "Clean",
            "Failed",
            "Excluded",
            "After hold",
            "Decision",
        ],
        "".join(row(b.values(), b["status"]) for b in r["batches"]),
    )
    body += "<p>After hold counts further attempts after the first failed or unresolved sheet. Such observations remain visible in the statistics and cannot rescue this sequence.</p>"
    body += (
        "<h2>Every planned sheet</h2><article>"
        + table(
            [
                "Batch",
                "Slot",
                "ID",
                "Found",
                "L mm",
                "R mm",
                "Entry mm",
                "Drop ms",
                "Seat ms",
                "Result",
                "Decision",
                "Evidence and notes",
            ],
            "".join(
                row(
                    [
                        *(p[k] or "–" for k in FIELDS[:-1]),
                        p["status"],
                        " · ".join(
                            filter(
                                None,
                                [
                                    *p["failures"],
                                    *p["pending"],
                                    "after #" + p["after_hold"]
                                    if "after_hold" in p
                                    else "",
                                    p["note"],
                                ],
                            )
                        ),
                    ],
                    p["status"],
                )
                for p in r["sheets"]
            ),
        )
        + "</article>"
    )
    body += "<h2>Setup and fault drills</h2>" + table(
        ["Field", "Record"], "".join(row([k, v or "—"]) for k, v in s.items())
    )
    return (
        body
        + "<details><summary>Input SHA-256 digests</summary><pre>"
        + h(json.dumps(r["hashes"], indent=2))
        + "</pre></details></body></html>"
    )


def write(folder, out):
    r = evaluate(folder)
    out.mkdir(parents=True, exist_ok=False)
    (out / "report.json").write_text(
        json.dumps(r, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    (out / "report.html").write_text(html(r), encoding="utf8")
    return r


def history(folder, out):
    """Re-read every run beneath one lab folder, including abandoned attempts."""
    files = (*folder.rglob("setup.csv"), *folder.rglob("sheets.csv"))
    directories = sorted({p.parent for p in files})
    if not directories:
        raise ValueError("no records under " + str(folder))
    reports = {str(p.relative_to(folder)): evaluate(p) for p in directories}
    body = "<meta charset='utf-8'><title>Dry trial history</title><style>body{font:16px system-ui;color:#163644;padding:3%}td,th{padding:9px;border-bottom:1px solid #aac;text-align:left}th{background:#163644;color:white}.FAIL{background:#fce5d9}.INCOMPLETE{background:#fdf3ce}</style>"
    body += (
        "<h1>Dry trial history</h1><p>All "
        + str(len(reports))
        + " record folders in "
        + h(folder)
        + ". Each row is independent. A later result cannot erase an earlier stop.</p><table><tr>"
    )
    body += (
        "".join(
            f"<th>{title}</th>"
            for title in (
                "Folder",
                "Source",
                "Date",
                "Revision",
                "Paper",
                "Planned",
                "Attempts",
                "Clean",
                "Excluded",
                "First hold",
                "Decision",
            )
        )
        + "</tr>"
    )
    for k, r in reports.items():
        s = r["setup"]
        cells = [
            k,
            s["source"] or "?",
            s["date"],
            s["revision"],
            s["stock_lot_grain"],
            r["planned"],
            r["attempts"]["n"],
            r["attempts"]["clean"],
            r["excluded"],
            r["hold_at"] or "–",
            r["status"],
        ]
        body += (
            f'<tr class="{r["status"]}">'
            + "".join("<td>" + h(v) + "</td>" for v in cells)
            + "</tr>"
        )
    body += "</table><p>No pooling across changes of equipment, paper, operator or synthetic examples. Missing files and trials kept elsewhere cannot be inferred.</p>"
    out.mkdir(parents=True, exist_ok=False)
    (out / "history.html").write_text(body, encoding="utf8")
    (out / "history.json").write_text(
        json.dumps(reports, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    return reports


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(required=True, dest="action")
    start = commands.add_parser("new")
    start.add_argument("folder", type=Path)
    start.add_argument("--tens", choices=[3, 10], default=3, type=int)
    review = commands.add_parser("report")
    review.add_argument("folder", type=Path)
    review.add_argument("--out", type=Path)
    log = commands.add_parser("history")
    log.add_argument("folder", type=Path)
    log.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    try:
        if args.action == "new":
            new(args.folder, args.tens)
            print("Blank setup and page log", args.folder)
            return 0
        if args.action == "history":
            runs = history(args.folder, args.out)
            print(len(runs), "records in", args.out / "history.html")
            return int(any(r["status"] != "PASS" for r in runs.values()))
        out = args.out or args.folder / "report"
        r = write(args.folder, out)
        a = r["attempts"]
        print(
            f"{r['setup']['source'] or 'NO SOURCE'}  {r['status']}  {a['clean']}/{a['n']} clean, {r['excluded']} excluded, {r['planned']} planned. See {out / 'report.html'}"
        )
        return int(r["status"] != "PASS")
    except (ValueError, OSError, csv.Error) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
