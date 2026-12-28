"""A check of the FILLED config_round4.json before the round-4 freeze manifest is written.

Written 27 December 2026 by the agent `repair-check` (an AI agent) as a proposal for the coordinator.
It is NOT part of the pipeline and stands on no manifest. It opens the two config files named on the
command line and the module r4_lib.py of the pipeline folder, and NO list, label, pilot or ladder
file. It computes nothing on an orbit.

What it adds to r4_lib.check_test_config (which it calls first): the entries that check_test_config
does not look at and that a test run would stop on only after the freeze:
  - sets.<S>.ladder.sha256 of N1, N2, N3: 64 hexadecimal digits, the same for the three sets, and
    equal to the value given with --ladder-sha256 (the coordinator copies it from LOGBOOK.md entry 31);
  - sets.<S>.t3.band: a number of the list `allowed`, or null with the withdrawal true;
  - fixed_readings.label_rule_fitted_on_pilot_orbits.<S>.x: pairs [column, transform] with a column of
    sets.<S>.labels.columns and a transform of id, log10, abs, sign;
  - fixed_readings.one_radius_from_all_development_families above 0; S1 sd above 0; p_lo <= p_hi in 0..1;
  - the gate entry against the text given with --criterion;
  - EVERY leaf that differs between the config as it stood before filling (--before) and the filled
    one is printed, so that an entry changed by a slip (a quota, a ladder, the ceiling) is seen.

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B prefreeze_config_check.py --filled <config> --before <copy of the config before filling> \
        --ladder-sha256 <64 digits of LOGBOOK.md entry 31> --criterion "criterion b: 19 of 768, fails from 16" [--pipeline <folder of r4_lib.py>]
Exit code 0: nothing found. Exit code 1: at least one line begins with PROBLEM.
"""
import argparse, json, math, pathlib, re, sys
sys.dont_write_bytecode = True
TRANSFORMS = ("id", "log10", "abs", "sign")
FILLED_BY_THE_COORDINATOR = (r"\.sets\.N[123]\.ladder\.sha256$", r"\.sets\.N[123]\.t3\.(band|words_ahead_and_behind_withdrawn)$", r"\.sets\.N1\.gate\.(met|criterion_text)$",
                             r"\.simulation_figures\.S[125]($|\.)", r"\.fixed_readings\.(one_radius_from_all_development_families|label_rule_fitted_on_pilot_orbits)($|\.)",
                             r"\.cost_rule\.cuts_applied_before_the_freeze($|\[)")


def leaves(a, b, p, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                out.append((p + "." + k, "<absent>", b[k]))
            elif k not in b:
                out.append((p + "." + k, a[k], "<absent>"))
            else:
                leaves(a[k], b[k], p + "." + k, out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            leaves(x, y, f"{p}[{i}]", out)
    elif a != b or type(a) != type(b):
        out.append((p, a, b))


def fin(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filled", required=True); ap.add_argument("--before", required=True)
    ap.add_argument("--ladder-sha256", default=None); ap.add_argument("--criterion", default=None)
    ap.add_argument("--pipeline", default="/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1/experiments/137_round4_test")
    a = ap.parse_args()
    cfg = json.loads(pathlib.Path(a.filled).read_text()); old = json.loads(pathlib.Path(a.before).read_text())
    problems = []
    def bad(t):
        problems.append(t); print("PROBLEM:", t)
    # 1. what changed
    out = []; leaves(old, cfg, "", out)
    print(f"{len(out)} leaves differ between the config before filling and the filled config:")
    for p, x, y in out:
        expected = any(re.search(r, p) for r in FILLED_BY_THE_COORDINATOR)
        print(f"  {'filled' if expected else 'OTHER '} {p}: {json.dumps(x)[:70]} -> {json.dumps(y)[:160]}")
        if not expected and not (isinstance(x, str) and isinstance(y, str) and p.endswith(("text", "status", "logbook_entries"))):
            bad(f"{p} changed and is not one of the entries that the coordinator fills (README.md section 11)")
    # 2. the check of the pipeline itself
    sys.path.insert(0, a.pipeline)
    import r4_lib as RL
    try:
        RL.check_test_config(cfg)
        plan = RL.effective_plan(cfg)
        print("r4_lib.check_test_config: passed; plan in force:", {k: (v["run"], v["why_not_run"], v["quota"], v["horizon_first_n"]) for k, v in plan["sets"].items()})
    except SystemExit as e:
        bad("r4_lib.check_test_config: " + str(e)); plan = None
    # 3. the ladder checksums
    shas = {}
    for n, sc in cfg["sets"].items():
        lad = sc.get("ladder") or {}
        if lad.get("source") == "pilot_ladder_file":
            s = lad.get("sha256"); shas[n] = s
            if not (isinstance(s, str) and re.fullmatch(r"[0-9a-f]{64}", s)):
                bad(f"sets.{n}.ladder.sha256 is not 64 hexadecimal digits ({s!r}); a test run stops on it at the first stage of {n}, after the stages of the sets before it")
            elif a.ladder_sha256 and s != a.ladder_sha256.strip().lower():
                bad(f"sets.{n}.ladder.sha256 is not the checksum given with --ladder-sha256")
    if len({str(v) for v in shas.values()}) > 1:
        bad(f"the ladder checksums of {sorted(shas)} are not one value (they name one file)")
    if not a.ladder_sha256:
        print("NOTE: no --ladder-sha256 given; the three entries were compared with each other only")
    # 4. T3 bands
    for n, sc in cfg["sets"].items():
        t3 = sc.get("t3")
        if t3 is None:
            continue
        wd, band = t3.get("words_ahead_and_behind_withdrawn"), t3.get("band")
        if wd is False and not (fin(band) and any(float(band) == float(x) for x in t3.get("allowed") or [])):
            bad(f"sets.{n}.t3.band = {band!r} is not a number of the allowed list {t3.get('allowed')}")
        if wd is True and band is not None:
            bad(f"sets.{n}.t3: the words are withdrawn and a band is entered ({band!r})")
        if wd not in (True, False):
            bad(f"sets.{n}.t3.words_ahead_and_behind_withdrawn is {wd!r}")
        print(f"  T3 of {n}: band {band!r}, words withdrawn {wd!r}")
    # 5. fixed readings
    fr = cfg.get("fixed_readings") or {}
    one = fr.get("one_radius_from_all_development_families")
    if not (fin(one) and one > 0):
        bad(f"fixed_readings.one_radius_from_all_development_families = {one!r} is not a number above 0")
    for n, sc in cfg["sets"].items():
        plays = sc["plays"]
        rule = (fr.get("label_rule_fitted_on_pilot_orbits") or {}).get(plays)
        if rule is None:
            continue
        cols = list((sc.get("labels") or {}).get("columns") or [])
        x = rule.get("x")
        ok = isinstance(x, list) and all(isinstance(e, list) and len(e) == 2 for e in x)
        if not ok:
            bad(f"label rule of {plays}: x is not a list of pairs [column, transform]"); continue
        for col, how in x:
            if col not in cols:
                bad(f"label rule of {plays}: the column {col!r} is not one of sets.{n}.labels.columns {cols}; the analysis of the set would stop on it")
            if how not in TRANSFORMS:
                bad(f"label rule of {plays}: the transform {how!r} is not one of {TRANSFORMS}; the analysis of the set would stop on it")
        if len(x) != len(rule.get("coefficients") or []):
            bad(f"label rule of {plays}: {len(x)} columns and {len(rule.get('coefficients') or [])} coefficients")
    # 6. T3 columns of the config against the label columns
    for n, sc in cfg["sets"].items():
        t3 = sc.get("t3") or {}
        cols = set((sc.get("labels") or {}).get("columns") or [])
        need = [c for c, _ in (t3.get("rule_Q") or {}).get("x") or []] + [c for c, _ in (t3.get("rule_N") or {}).get("x") or []]
        q = t3.get("rule_Q") or {}
        need += [q["sign"][0]] if q.get("sign") else []
        need += [q["class"]["column"]] if q.get("class") else []
        need += [c for c, _ in q.get("signs") or []]
        miss = sorted(set(need) - cols)
        if miss:
            bad(f"sets.{n}.t3 names columns that are not in sets.{n}.labels.columns: {miss}")
    # 7. simulation figures
    s1 = ((cfg.get("simulation_figures") or {}).get("S1") or {}).get("by_quota") or {}
    for q, e in s1.items():
        if not (isinstance(e, dict) and fin(e.get("sd")) and e["sd"] > 0):
            bad(f"simulation_figures.S1.by_quota.{q}.sd is not a number above 0")
        lo, hi = (e or {}).get("p_lo"), (e or {}).get("p_hi")
        if lo is not None and hi is not None and not (fin(lo) and fin(hi) and 0 <= lo <= hi <= 1):
            bad(f"simulation_figures.S1.by_quota.{q}: p_lo {lo!r} and p_hi {hi!r} are not shares with p_lo <= p_hi")
    # 8. the gate
    for n, sc in cfg["sets"].items():
        g = sc.get("gate")
        if g is not None:
            print(f"  gate of {n}: met {g.get('met')!r}; criterion_text {g.get('criterion_text')!r}")
            if a.criterion is not None and g.get("criterion_text") != a.criterion:
                bad(f"sets.{n}.gate.criterion_text is not the text given with --criterion, letter for letter")
            if g.get("met") is not False:
                bad(f"sets.{n}.gate.met is {g.get('met')!r}; LOGBOOK.md entry 30 says the gate is not met")
    print(f"\n{len(problems)} problems." if problems else "\nNothing found.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
