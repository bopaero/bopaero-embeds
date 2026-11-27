#!/usr/bin/env python3
"""Build the monthly Program Page Engagement report from bopaero-telemetry.

Usage:
  python3 tools/telemetry_report/build.py --days 29 --findings findings.html --out report.html

- Pulls /report?days=N (the current window) and /report?days=N+PREV (to derive the
  previous window by subtraction - the endpoint returns sums only, no per-day rows).
- Token is read from the macOS Keychain at run time. NEVER write it to disk:
  this repo is PUBLIC.
- Drops /internal-login (staff traffic); groups Squarespace layout ids as
  "(other page element)".
- findings.html is written by hand each month: the numbers need judgment.
  Each finding is <div class="finding"><span class="big">X</span><p>...</p></div>.
- Output is a self-contained page for the Artifact tool (publish a NEW artifact
  each month; the previous one stays as the record).
"""
import argparse, collections, datetime, json, re, subprocess, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = "https://bopaero-telemetry.compilotrc.workers.dev/report?token={t}&days={d}"
SQUARESPACE = re.compile(r"^#(block-|yui_|collection-|header$|page-regions$|siteWrapper$)")
SKIP = {"/internal-login"}


def fetch(days):
    tok = subprocess.run(["security", "find-generic-password", "-a", "bopaero",
                          "-s", "bopaero-telemetry-report-token", "-w"],
                         capture_output=True, text=True, check=True).stdout.strip()
    req = urllib.request.Request(URL.format(t=tok, d=days), headers={"User-Agent": "bopaero-report"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def metrics(raw):
    out = collections.defaultdict(lambda: {"phone": {}, "desktop": {}})
    for x in raw["metrics"]:
        if x["path"] in SKIP:
            continue
        out[x["path"]][x["view"]][x["name"]] = x["n"]
    return out


def shape(raw):
    bins = collections.defaultdict(list)
    for b in raw["bins"]:
        if b["path"] not in SKIP:
            bins[b["path"] + "|" + b["view"]].append([b["x"], b["y"], b["n"]])
    ctl = collections.defaultdict(collections.Counter)
    for c in raw["controls"]:
        if c["path"] in SKIP:
            continue
        el = "(other page element)" if SQUARESPACE.match(c["el"]) else c["el"]
        ctl[c["path"] + "|" + c["view"]][el] += c["n"]
    return {"metrics": metrics(raw), "bins": bins,
            "controls": {k: v.most_common() for k, v in ctl.items()}}


def subtract(big, small):
    out = {}
    for p, views in big.items():
        out[p] = {}
        for v, names in views.items():
            out[p][v] = {n: names[n] - small.get(p, {}).get(v, {}).get(n, 0) for n in names}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, required=True)
    ap.add_argument("--prev-days", type=int, default=None, help="length of the comparison window (default = --days)")
    ap.add_argument("--findings", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    prev = a.prev_days or a.days

    cur = fetch(a.days)
    both = fetch(a.days + prev)
    data = shape(cur)
    data["prev"] = subtract(metrics(both), metrics(cur))

    start = datetime.date.fromisoformat(cur["since"])
    end = datetime.date.today()
    pstart = datetime.date.fromisoformat(both["since"])
    f = lambda d: d.strftime("%-d %b %Y")
    rng = f"{f(start)} – {f(end)} · {a.days} days"
    prevrng = f"{f(pstart)} – {f(start - datetime.timedelta(days=1))}"

    html = (HERE / "template.html").read_text()
    for k, v in {"__DATA__": json.dumps(data, separators=(",", ":")),
                 "__RANGE__": rng, "__PREVRANGE__": prevrng,
                 "__DAYS__": str(a.days),
                 "__FINDINGS__": Path(a.findings).read_text()}.items():
        assert k in html, f"placeholder {k} missing from template"
        html = html.replace(k, v)
    Path(a.out).write_text(html)
    print(f"wrote {a.out} ({len(html):,} bytes) window {rng}; previous {prevrng}")


if __name__ == "__main__":
    main()
