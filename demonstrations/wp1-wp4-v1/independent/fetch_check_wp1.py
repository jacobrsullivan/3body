#!/usr/bin/env python
"""Are the pinned external data still what their publishers serve?  (needs network)

1. NASA/JPL: re-query one complete family (Saturn-Titan L1 Lyapunov) and compare every row
   and the mass ratio with the snapshot pinned in this repository; also find the corpus rows
   drawn from that family.  The other JPL families are not re-queried.
2. Li, Li & Liao: download the authors' full table at the pinned commit, check its SHA-256
   and find the 169 pinned rows in it.

Pass criteria were fixed before the first run, except where CRITERIA_CHANGES says otherwise.
The downloads share one deadline.  The output file is always written: a check that could not
run, for example without network, is recorded there as failed with the reason.
"""
import argparse
import hashlib
import json
import math
import re
import sys
import threading
import time
from collections import Counter
from pathlib import Path
from urllib.request import Request, urlopen

import pyarrow.parquet as pq

API = "https://ssd-api.jpl.nasa.gov/periodic_orbits.api?sys=saturn-titan&family=lyapunov&libr={}"
CRITERIA_CHANGES = [
    "After an independent review, with all outcomes known (4/4 passed before): F1 also compares the number of rows, so that duplicates count, "
    "and requires finite numbers. F2 and F4 require finite numbers. F3 only asked that the L1 and L2 row sets differ; it now asks for "
    "no common row and for the detection of a change in the last digit of one number in one row.",
]


class Downloads:
    """Fetch several URLs in parallel; every wait ends at the common deadline."""

    def __init__(self, urls, limit):
        self.end, self.data = time.monotonic() + limit, {}
        self.threads = {
            u: threading.Thread(target=self._get, args=(u,), daemon=True) for u in urls
        }
        for t in self.threads.values():
            t.start()

    def _get(self, url):
        try:
            req = Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (compatible; reproducibility-check)"
                },
            )
            with urlopen(req, timeout=30) as r:
                self.data[url] = r.read()
        except Exception as exc:
            self.data[url] = exc

    def __getitem__(self, url):
        self.threads[url].join(max(0.0, self.end - time.monotonic()))
        got = self.data.get(url, TimeoutError("no complete answer before the deadline"))
        if isinstance(got, Exception):
            raise RuntimeError(f"download failed: {type(got).__name__}: {got}")
        return got


def finite(rows):
    return all(math.isfinite(float(v)) for r in rows for v in r)


def main():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    p.add_argument("--output", required=True)
    p.add_argument(
        "--time-limit",
        type=float,
        default=120,
        help="seconds for all downloads together",
    )
    a = p.parse_args()
    t0, repo, checks = time.monotonic(), Path(a.repo).resolve(), []
    ext = repo / "validation-external"
    output = Path(a.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    save = lambda out: output.write_text(json.dumps(out, indent=1) + "\n")
    save(
        dict(
            work_package="WP1 (network)",
            all_passed=False,
            checks=[],
            errors="run was interrupted",
        )
    )  # replaces an older result

    def run(id, claim, method, criterion, test, kind="reference"):
        try:
            observed, passed = test()
        except Exception as exc:
            observed, passed = f"NO RESULT: {type(exc).__name__}: {exc}", False
        for path, name in ((str(repo), "<repo>"), (str(Path.home()), "~")):
            observed = observed.replace(path, name)
        checks.append(
            dict(
                id=id,
                claim_tested=claim,
                method=method,
                observed=observed,
                criterion=criterion,
                passed=bool(passed),
                kind=kind,
            )
        )
        print("PASS" if passed else "FAIL", id, observed, flush=True)

    try:
        source = json.loads(
            (ext / "wp1-catalogue-n3bp-validation/sources/manifest.json").read_text()
        )["external_snapshot"]
    except Exception:
        source = {
            "raw_url": "",
            "upstream_sha256": None,
        }  # F4 then fails with the reason
    web = Downloads([API.format(1), API.format(2), source["raw_url"]], a.time_limit)
    pinned = lambda: json.loads(
        (ext / "wp1-validation/data/qualification/raw/saturn-titan.json").read_text()
    )
    count = lambda rows: Counter(tuple(r) for r in rows)

    def f1():
        old, live = pinned(), json.loads(web[API.format(1)])
        x, y = count(old["queries"][0]["data"]), count(live["data"])
        mu = live["system"]["mass_ratio"], old["system"]["mass_ratio"]
        return (
            f"{y.total()} live rows, {x.total()} pinned, {(x & y).total()} identical; mass ratio live {mu[0]}, pinned {mu[1]}",
            x == y
            and y.total() > 0
            and finite(y)
            and math.isfinite(float(mu[0]))
            and float(mu[0]) == float(mu[1]),
        )

    def f2():
        live = json.loads(web[API.format(1)])
        rows = [
            r
            for r in pq.read_table(
                ext / "wp1-validation/data/qualification/corpus.parquet"
            ).to_pylist()
            if (r["system"], r["family"], r["lpoint"])
            == ("saturn-titan", "lyapunov", "L1")
        ]
        keys = ("x", "y", "z", "vx", "vy", "vz", "jacobi", "period", "stability")
        order = [live["fields"].index(k) for k in keys]
        vals = {tuple(float(r[i]) for i in order) for r in live["data"]}
        mine = [tuple(r[k] for k in keys) for r in rows]
        hit = sum(r in vals for r in mine)
        return f"{hit}/{len(rows)} found", len(rows) > 0 and hit == len(
            rows
        ) and finite(mine)

    def f3():
        old, other = (
            pinned()["queries"][0]["data"],
            json.loads(web[API.format(2)])["data"],
        )
        common = (count(old) & count(other)).total()
        changed = [list(r) for r in old]
        text = changed[0][0]
        changed[0][0] = re.sub(
            r"\d(?=[eE]|\s*$)", lambda d: str((int(d[0]) + 1) % 10), text, count=1
        )  # last digit
        seen = count(changed) != count(old)
        return (
            f"{common} rows in common with {len(other)} L2 rows; {text} -> {changed[0][0]} in one row is {'detected' if seen else 'MISSED'}",
            len(other) > 0 and common == 0 and seen,
        )

    def f4():
        table = web[source["raw_url"]]
        sha = hashlib.sha256(table).hexdigest()
        lines = table.decode().splitlines()
        text = (
            ext / "wp1-catalogue-n3bp-validation/sources/sjtu_mass_patch.txt"
        ).read_text()
        sel = [l.split() for l in text.splitlines() if l and not l.startswith("#")]
        same = 0
        for f in sel:
            u = lines[int(f[0]) - 1].split()
            same += (
                [float(v) for v in f[1:8]] == [float(v) for v in u[:7]]
                and f[8] == u[7]
                and finite([f[1:8]])
            )
        return (
            f"SHA-256 {'equal' if sha == source['upstream_sha256'] else 'DIFFERENT: ' + sha}; {same}/{len(sel)} rows equal",
            sha == source["upstream_sha256"] and same == len(sel) == 169,
        )

    run(
        "F1",
        "The pinned JPL rows of this family are what NASA serves",
        API.format(1),
        "identical rows and mass ratio",
        f1,
    )
    run(
        "F2",
        "Corpus rows of that family are genuine JPL rows",
        "look up all nine numbers in the live response",
        "all, and at least one",
        f2,
    )
    run(
        "F3",
        "The row comparison can fail",
        "compare the pinned L1 rows with the live L2 family and with a copy in which the last digit of one number is changed",
        "no common row; the change is detected",
        f3,
        "negative_control",
    )
    run(
        "F4",
        "The 169 pinned three-body rows are the published ones",
        source["raw_url"],
        "hash equal, 169/169 rows",
        f4,
    )

    passed = sum(c["passed"] for c in checks)
    out = dict(
        work_package="WP1 (network)",
        all_passed=passed == len(checks),
        checks_total=len(checks),
        checks_passed=passed,
        failed=[c["id"] for c in checks if not c["passed"]],
        checks=checks,
        criteria_changes=CRITERIA_CHANGES,
        checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        seconds=round(time.monotonic() - t0, 1),
    )
    save(out)
    print(f"{passed}/{len(checks)} checks passed in {out['seconds']} s")
    sys.exit(not out["all_passed"])


if __name__ == "__main__":
    main()
