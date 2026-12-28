"""A check of the FILLED config_round4.json before the round-4 freeze manifest is written.

Written 27 December 2026 by the agent `repair-check` (an AI agent) as a proposal for the coordinator
(first copy: notes/21_support_freeze_prep/prefreeze_config_check.py) and put here, with additions, by
the agent `config-fill` (an AI agent) for LOGBOOK.md entry 33, decision 15. It is NOT a module of the
pipeline: no stage imports it. It computes nothing on an orbit.

What it opens. Always: the two config files named on the command line and the module r4_lib.py of
the pipeline folder (which, when it is imported, reads the text of
experiments/080_lockbox/FREEZE_MANIFEST.txt for its list of files). With --sources also: LOGBOOK.md,
the summaries of simulations S1, S2, S3 and S5 under results/134_round4_sims/ (development data), and
the two outputs of the fixed readings under results/139_round4_freeze/. It opens NO list file, NO
label file, NO pilot file and NO ladder file, with or without --sources. The SHA-256 of the ladder
file is given on the command line; the coordinator forms it with shasum.

What it adds to r4_lib.check_test_config (which it calls first): the entries that check_test_config
does not look at and that a test run would stop on only after the freeze:
  - sets.<S>.ladder.sha256 of N1, N2, N3: 64 hexadecimal digits, the same for the three sets, and
    equal to the value given with --ladder-sha256 (LOGBOOK.md entry 31 gives it);
  - sets.<S>.t3.band: a number of the list `allowed`, or null with the withdrawal true;
  - fixed_readings.label_rule_fitted_on_pilot_orbits.<S>: pairs [column, transform] with a column of
    sets.<S>.labels.columns and a transform of id, log10, abs, sign; as many finite coefficients as
    pairs; a finite intercept; the pairs equal to sets.<S>.t3.rule_N.x (entry 33, decision 7);
  - fixed_readings.one_radius_from_all_development_families above 0; S1 sd above 0; p_lo <= p_hi in
    0..1; the S2 clause a text; the figures of S5 in 0..1;
  - the gate entry against the text given with --criterion;
  - EVERY leaf that differs between the config as it stood before filling (--before) and the filled
    one is printed in full, so that an entry changed by a slip (a quota, a ladder, the ceiling) is
    seen. A changed leaf that is neither an entry to be filled nor a text is a PROBLEM.
Added by `config-fill`:
  - both files are parsed strictly: a key that stands twice in one object, NaN and Infinity are
    PROBLEMS; the SHA-256 of the two files and of r4_lib.py is printed;
  - the plan in force is printed per set with the number of rungs of the ladders that the config
    itself holds (K and U4), and the cuts; the cuts entered are compared with --cuts (default: no
    cut, as LOGBOOK.md entry 31 has it), so that a cut entered by a slip is a PROBLEM;
  - with --sources every filled entry is compared with the file it was read from (see above), and
    the S2 clause and the figures of LOGBOOK.md entry 33 with the text of the logbook.
Added by `freeze-repair` (an AI agent) on 28 December 2026 GMT, after the review `review-config-and-readings`:
  - --before-sha256: the SHA-256 that the config before filling must have (the list of 21:45 GMT of
    27 December 2026 gives 7be48c452592...); another file is a PROBLEM, and so are two files with equal
    bytes. The file before filling is kept as results/139_round4_freeze/config_round4.before_fill.json;
  - a changed leaf counts as a text only if its key is `text` or ends in `_text`, or it is the
    top-level `status` or `registered_design.logbook_entries`; a leaf that was added or removed is
    never a text. Changed texts are shown in full and are not judged by this check;
  - simulation_figures.S1 holds `by_quota` and nothing else, and each size holds sd, p_lo, p_hi and
    nothing else; a negative zero anywhere in the filled config is a PROBLEM (it would print "-0.00");
  - any error raised inside r4_lib.check_test_config or r4_lib.effective_plan is a PROBLEM line.

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/139_round4_freeze/prefreeze_config_check.py \
        --filled experiments/137_round4_test/config_round4.json --before <copy of the config before filling> \
        --before-sha256 <64 digits> --ladder-sha256 <64 digits of LOGBOOK.md entry 31> \
        --criterion "criterion b: 19 of 768, fails from 16" [--sources] [--cuts 1,2]
Exit code 0: nothing found. Exit code 1: at least one line begins with PROBLEM.
The output holds no date, so that a second run on the same files gives the same text.
"""
import argparse, hashlib, json, math, pathlib, re, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRANSFORMS = ("id", "log10", "abs", "sign")
FILLED_BY_THE_COORDINATOR = (r"\.sets\.N[123]\.ladder\.sha256$", r"\.sets\.N[123]\.t3\.(band|words_ahead_and_behind_withdrawn)$", r"\.sets\.N1\.gate\.(met|criterion_text)$",
                             r"\.simulation_figures\.S[125]($|\.)", r"\.fixed_readings\.(one_radius_from_all_development_families|label_rule_fitted_on_pilot_orbits)($|\.)",
                             r"\.cost_rule\.cuts_applied_before_the_freeze($|\[)")
ABSENT = type("Absent", (), {"__repr__": lambda self: "<absent>"})()      # a leaf that one of the two files does not hold


def is_text_key(p):
    """A leaf that describes and that no stage reads: a key `text` or `..._text`, the top-level
    `status`, or `registered_design.logbook_entries`."""
    last = p.rsplit(".", 1)[-1]
    return last == "text" or last.endswith("_text") or p in (".status", ".registered_design.logbook_entries")


def negative_zeros(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from negative_zeros(v, p + "." + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from negative_zeros(v, f"{p}[{i}]")
    elif isinstance(o, float) and o == 0.0 and math.copysign(1.0, o) < 0:
        yield p


def leaves(a, b, p, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                out.append((p + "." + k, ABSENT, b[k]))
            elif k not in b:
                out.append((p + "." + k, a[k], ABSENT))
            else:
                leaves(a[k], b[k], p + "." + k, out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            leaves(x, y, f"{p}[{i}]", out)
    elif a != b or type(a) != type(b):
        out.append((p, a, b))


def fin(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def share(v):
    return fin(v) and 0 <= v <= 1


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def strict_json(path, bad):
    """The parsed file. A key twice in one object, NaN and Infinity are reported through bad()."""
    def pairs(items):
        keys = [k for k, _ in items]
        for k in sorted({k for k in keys if keys.count(k) > 1}):
            bad(f"{pathlib.Path(path).name}: the key {k!r} stands more than once in one object")
        return dict(items)

    def constant(text):
        bad(f"{pathlib.Path(path).name} holds {text}, which is not a number of JSON")
        return None
    return json.loads(pathlib.Path(path).read_text(), object_pairs_hook=pairs, parse_constant=constant)


def check_sources(cfg, bad):
    """Every filled entry against the file it was read from. Opens LOGBOOK.md, four summaries of
    results/134_round4_sims (development data) and the two outputs of results/139_round4_freeze."""
    n = [0]

    def same(what, got, want):
        n[0] += 1
        if got != want or type(got) != type(want):
            bad(f"{what}: the config holds {got!r}, the source gives {want!r}")
        else:
            print(f"  equal to its source: {what} = {json.dumps(got)[:110]}")
    log = (ROOT / "LOGBOOK.md").read_text()
    sims = ROOT / "results" / "134_round4_sims"
    sim = cfg.get("simulation_figures") or {}
    # S1: the five stand-in cases in the clause window, 'met' as the pipeline reads T2; sd: the median over 16 cases
    s1 = json.loads((sims / "S1" / "s1_summary.json").read_text())["clause"]
    for q in ("64", "48"):
        five = s1[q]["reading_ii_every_stand_in_in_the_window_difference_alone"]["stand_ins"]
        met = [x["T2_met"] for x in five]
        e = (((sim.get("S1") or {}).get("by_quota") or {}).get(q)) or {}
        same(f"S1 at {q} orbits, sd (median over {s1[q]['sd_over_the_stand_ins_with_a_spread_of_at_least_0.5']['cases']} cases)", e.get("sd"),
             s1[q]["sd_over_the_stand_ins_with_a_spread_of_at_least_0.5"]["median"])
        same(f"S1 at {q} orbits, p_lo (lowest share T2_met of the {len(five)} stand-in cases in the window)", e.get("p_lo"), min(met))
        same(f"S1 at {q} orbits, p_hi (highest such share)", e.get("p_hi"), max(met))
    # S2: the clause of LOGBOOK.md entry 33, decision 3, and its figures against s2_summary.json (64 orbits)
    clause = (sim.get("S2") or {}).get("clause")
    i = log.find('"In simulation S2, on development families')
    logged = re.sub(r"\s+", " ", log[i + 1:log.index('"', i + 1)]) if i >= 0 else None
    same("S2 clause, letter for letter as in LOGBOOK.md (line breaks read as one space)", clause, logged)
    f = json.loads((sims / "S2" / "s2_summary.json").read_text())["figures"]["64"]
    o, m = f["rules_fitted_on_another_sample"], f["monotone_fitted_on_the_same_orbits_upper_figure"]
    for what, part in (("lowest and highest share, cases, cases of at least one half",
                        f"{o['lowest']['share']:.2f} to {o['highest']['share']:.2f} over {o['cases']} cases and at least one half in "
                        f"{o['cases_with_a_share_of_at_least_one_half']} of them"),
                       ("upper figure of a monotone function fitted on the scored orbits", f"up to {m['highest']['share']:.3f}")):
        n[0] += 1
        if not isinstance(clause, str) or part not in clause:
            bad(f"S2 clause: s2_summary.json gives {part!r}, which does not stand in the clause")
        else:
            print(f"  stands in the S2 clause, formed from s2_summary.json: {part!r} ({what})")
    # S5
    r5 = json.loads((sims / "S5" / "s5_summary.json").read_text())["rule"]
    s5 = sim.get("S5") or {}
    nf = s5.get("no_figure_by_the_rule_of_row_S5") or {}
    same("S5, K (chance of 'not as expected' for at least one form)", nf.get("K"), r5["K"]["chance_not_as_expected_two_stage_L_and_devL"]["at_least_one_form"])
    same("S5, C (share of the draws in which bar C was met)", nf.get("C"), r5["C"]["share_met_two_stage_set_U"])
    same("S5, a clause for K (the rule of row S5 gives a figure)", s5.get("clause_K") is not None, bool(r5["K"]["exceeds_the_limit"]))
    same("S5, a clause for C (the rule of row S5 gives a figure)", s5.get("clause_C") is not None, bool(r5["C"]["below_the_limit"]))
    # S3: the band at the deciding quota of the config
    bands = json.loads((sims / "S3" / "s3_band.json").read_text())["band_per_quota"]
    for name, sc in cfg["sets"].items():
        if sc.get("t3") is None:
            continue
        b = bands[str(int(sc["quota"]["deciding"]))]
        same(f"T3 band of {name} at {sc['quota']['deciding']} orbits", sc["t3"].get("band"), b["band"])
        same(f"T3 words withdrawn of {name}", sc["t3"].get("words_ahead_and_behind_withdrawn"), b["words_ahead_and_behind_withdrawn"])
    # fixed readings
    fr = cfg.get("fixed_readings") or {}
    out139 = ROOT / "results" / "139_round4_freeze"
    same("one radius", fr.get("one_radius_from_all_development_families"), json.loads((out139 / "one_radius.json").read_text())["value"])
    rules = json.loads((out139 / "label_rule.json").read_text())["label_rule_fitted_on_pilot_orbits"]
    same("label rules: the families", sorted(fr.get("label_rule_fitted_on_pilot_orbits") or {}), sorted(rules))
    for s in sorted(rules):
        same(f"label rule of {s}", (fr.get("label_rule_fitted_on_pilot_orbits") or {}).get(s), rules[s])
    # the figures as LOGBOOK.md writes them (text search; the logbook is not parsed by entry)
    for what, v in (("S1 sd at 64", (((sim.get("S1") or {}).get("by_quota") or {}).get("64") or {}).get("sd")),
                    ("S1 sd at 48", (((sim.get("S1") or {}).get("by_quota") or {}).get("48") or {}).get("sd")),
                    ("S1 p_hi at 64", (((sim.get("S1") or {}).get("by_quota") or {}).get("64") or {}).get("p_hi")),
                    ("S1 p_hi at 48", (((sim.get("S1") or {}).get("by_quota") or {}).get("48") or {}).get("p_hi")),
                    ("S5 K", nf.get("K")), ("S5 C", nf.get("C")), ("one radius", fr.get("one_radius_from_all_development_families")),
                    ("ladder checksum", cfg["sets"]["N2"]["ladder"].get("sha256")), ("criterion text", cfg["sets"]["N1"]["gate"].get("criterion_text"))):
        n[0] += 1
        if v is None or (repr(v) if not isinstance(v, str) else v) not in log:
            bad(f"{what}: {v!r} does not stand in LOGBOOK.md as text")
        else:
            print(f"  stands in LOGBOOK.md as text: {what} = {v!r}")
    print(f"  {n[0]} comparisons with sources.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--filled", required=True); ap.add_argument("--before", required=True)
    ap.add_argument("--before-sha256", default=None, help="the SHA-256 that the config before filling must have")
    ap.add_argument("--ladder-sha256", default=None); ap.add_argument("--criterion", default=None)
    ap.add_argument("--sources", action="store_true", help="also compare every filled entry with the file it was read from")
    ap.add_argument("--cuts", default="", help="the cuts that the logbook has applied before the freeze, as 1,2,...; default: none")
    ap.add_argument("--pipeline", default=str(ROOT / "experiments" / "137_round4_test"))
    a = ap.parse_args()
    problems = []
    def bad(t):
        problems.append(t); print("PROBLEM:", t)
    print("prefreeze_config_check.py of experiments/139_round4_freeze: a check of the filled config of the round-4 test before the freeze.")
    print("It opens no list, label, pilot or ladder file and computes nothing on an orbit.")
    print(f"Given: --before-sha256 {a.before_sha256}; --ladder-sha256 {a.ladder_sha256}; --criterion {a.criterion!r}; --cuts {a.cuts!r}; --sources {a.sources}")
    print(f"This script: SHA-256 {sha256(__file__)}")
    cfg = strict_json(a.filled, bad); old = strict_json(a.before, bad)
    print(f"filled config: SHA-256 {sha256(a.filled)} ({pathlib.Path(a.filled).stat().st_size} bytes)")
    print(f"config before filling: SHA-256 {sha256(a.before)} ({pathlib.Path(a.before).stat().st_size} bytes)")
    if sha256(a.before) == sha256(a.filled):
        bad("the config before filling and the filled config have equal bytes: the same file was given twice")
    if a.before_sha256 is None:
        print("NOTE: no --before-sha256 given; the config before filling was taken on trust")
    elif sha256(a.before) != a.before_sha256.strip().lower():
        bad("the config before filling does not have the SHA-256 given with --before-sha256")
    else:
        print("  the config before filling has the SHA-256 given with --before-sha256")
    for q in negative_zeros(cfg):
        bad(f"{q} is a negative zero (-0.0); a sentence would print it with a minus sign")
    # 1. what changed
    out = []; leaves(old, cfg, "", out)
    kinds = {"filled": 0, "text": 0, "OTHER": 0}
    print(f"\n{len(out)} leaves differ between the config before filling and the filled config:")
    for p, x, y in out:
        expected = any(re.search(r, p) for r in FILLED_BY_THE_COORDINATOR)
        text = not expected and isinstance(x, str) and isinstance(y, str) and is_text_key(p)
        kind = "filled" if expected else "text" if text else "OTHER"
        kinds[kind] += 1
        show = lambda v: "<absent>" if v is ABSENT else json.dumps(v)
        print(f"  {kind:<6} {p}:\n         before: {show(x)}\n         now:    {show(y)}")
        if kind == "OTHER":
            bad(f"{p} changed and is neither an entry that the coordinator fills (README.md section 11) nor a text")
    print(f"  of these: {kinds['filled']} entries to be filled, {kinds['text']} texts, {kinds['OTHER']} others.")
    print("  A changed text is shown above in full; this check does not judge its wording.")
    # 2. the check of the pipeline itself
    sys.path.insert(0, a.pipeline)
    import r4_lib as RL
    print(f"\nr4_lib.py: SHA-256 {sha256(pathlib.Path(a.pipeline) / 'r4_lib.py')}")
    try:
        print("r4_lib.check_test_config returns:", RL.check_test_config(cfg))
        plan = RL.effective_plan(cfg)
        print("r4_lib.effective_plan: cuts applied before the freeze:", plan["cuts_applied_before_the_freeze"])
        expected_cuts = [int(x) for x in a.cuts.split(",") if x.strip()]
        if plan["cuts_applied_before_the_freeze"] != expected_cuts:
            bad(f"the config applies the cuts {plan['cuts_applied_before_the_freeze']}; expected (--cuts) are {expected_cuts}")
        for k, v in plan["sets"].items():
            lad = cfg["sets"][k]["ladder"]
            rungs = f"{len(lad['rho_ladder'])} rungs in the config" if lad.get("source") == "config" else "ladder from the pilot's ladder file (not opened here)"
            print(f"  {k}: run {v['run']}, why not run {v['why_not_run']!r}, quota {v['quota']}, search limits {v['search_limits']}, "
                  f"condition 1 from {v['condition_1_min_deciding_scored']}, horizon list {v['horizon_first_n']} orbits to {v['n_periods_long']} periods; {rungs}")
    except SystemExit as e:
        bad("r4_lib.check_test_config: " + str(e)); plan = None
    except Exception as e:                                                  # a wrong layout can raise inside r4_lib
        bad(f"r4_lib.check_test_config or r4_lib.effective_plan raised {type(e).__name__}: {e}"); plan = None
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
    if len({(cfg['sets'][n]['ladder'] or {}).get('file') for n in shas}) > 1:
        bad(f"the sets {sorted(shas)} do not name one ladder file")
    if a.ladder_sha256:
        print(f"\n  ladder checksums of {sorted(shas)}: one value, equal to the one given with --ladder-sha256: {not any('ladder' in p for p in problems)}")
    else:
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
    print(f"  one radius: {one!r}")
    for n, sc in cfg["sets"].items():
        plays = sc["plays"]
        rule = (fr.get("label_rule_fitted_on_pilot_orbits") or {}).get(plays)
        if rule is None:
            if plan is not None and plan["sets"][n]["run"] and sc.get("t3") is not None:
                bad(f"label rule of {plays}: null for a set that is run")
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
        coef = rule.get("coefficients") or []
        if len(x) != len(coef):
            bad(f"label rule of {plays}: {len(x)} columns and {len(coef)} coefficients")
        if not (fin(rule.get("intercept")) and all(fin(c) for c in coef)):
            bad(f"label rule of {plays}: the intercept or a coefficient is not a finite number")
        if set(rule) != {"x", "intercept", "coefficients"}:
            bad(f"label rule of {plays}: the keys are {sorted(rule)}, not x, intercept, coefficients")
        if x != ((sc.get("t3") or {}).get("rule_N") or {}).get("x"):
            bad(f"label rule of {plays}: x is not sets.{n}.t3.rule_N.x (LOGBOOK.md entry 33, decision 7: the labels and transforms of rule N)")
        print(f"  label rule of {plays}: x {json.dumps(x)}, intercept {rule.get('intercept')!r}, coefficients {coef!r}")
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
    sim = cfg.get("simulation_figures") or {}
    s1 = (sim.get("S1") or {}).get("by_quota") or {}
    if not (isinstance(sim.get("S1"), dict) and set(sim["S1"]) == {"by_quota"}):
        bad("simulation_figures.S1 does not hold exactly the key by_quota")
    for q, e in s1.items():
        if not (isinstance(e, dict) and set(e) == {"sd", "p_lo", "p_hi"}):
            bad(f"simulation_figures.S1.by_quota.{q} does not hold exactly sd, p_lo and p_hi")
        if not (isinstance(e, dict) and fin(e.get("sd")) and e["sd"] > 0):
            bad(f"simulation_figures.S1.by_quota.{q}.sd is not a number above 0")
        lo, hi = (e or {}).get("p_lo"), (e or {}).get("p_hi")
        if lo is not None and hi is not None and not (fin(lo) and fin(hi) and 0 <= lo <= hi <= 1):
            bad(f"simulation_figures.S1.by_quota.{q}: p_lo {lo!r} and p_hi {hi!r} are not shares with p_lo <= p_hi")
        print(f"  S1 at {q} orbits: sd {(e or {}).get('sd')!r}, p_lo {lo!r}, p_hi {hi!r}")
    if sorted(s1) != ["48", "64"]:
        bad(f"simulation_figures.S1.by_quota holds the sizes {sorted(s1)}, not 48 and 64")
    s2 = sim.get("S2")
    if not (isinstance(s2, dict) and set(s2) == {"clause"} and isinstance(s2["clause"], str) and s2["clause"].strip() == s2["clause"] and s2["clause"]):
        bad("simulation_figures.S2 is not {\"clause\": text} with a text that has no blank at either end")
    else:
        print(f"  S2 clause ({len(s2['clause'])} characters): {s2['clause']!r}")
    s5 = sim.get("S5")
    if not (isinstance(s5, dict) and set(s5) == {"clause_K", "clause_C", "no_figure_by_the_rule_of_row_S5"}):
        bad("simulation_figures.S5 does not hold exactly clause_K, clause_C and no_figure_by_the_rule_of_row_S5")
    else:
        nf = s5["no_figure_by_the_rule_of_row_S5"] or {}
        for key in ("K", "C"):
            cl = s5["clause_" + key]
            if cl is None and not share(nf.get(key)):
                bad(f"simulation_figures.S5: no clause for {key} and no_figure_by_the_rule_of_row_S5.{key} = {nf.get(key)!r} is not a share")
            if cl is not None and not (isinstance(cl, str) and cl.strip()):
                bad(f"simulation_figures.S5.clause_{key} is neither null nor a text")
        print(f"  S5: clause_K {s5['clause_K']!r}, clause_C {s5['clause_C']!r}, no figure by the rule of row S5: {nf!r}")
    # 8. the gate
    for n, sc in cfg["sets"].items():
        g = sc.get("gate")
        if g is not None:
            print(f"  gate of {n}: met {g.get('met')!r}; criterion_text {g.get('criterion_text')!r}")
            if a.criterion is not None and g.get("criterion_text") != a.criterion:
                bad(f"sets.{n}.gate.criterion_text is not the text given with --criterion, letter for letter")
            if g.get("met") is not False:
                bad(f"sets.{n}.gate.met is {g.get('met')!r}; LOGBOOK.md entry 30 says the gate is not met")
    # 9. the sources
    if a.sources:
        print("\nThe filled entries against the files they were read from (--sources):")
        try:
            check_sources(cfg, bad)
        except (OSError, KeyError, ValueError, TypeError) as e:
            bad(f"the comparison with the sources could not be made: {type(e).__name__}: {e}")
    else:
        print("\nNOTE: --sources not given; no filled entry was compared with the file it was read from")
    print(f"\n{len(problems)} problems." if problems else "\nNothing found.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
