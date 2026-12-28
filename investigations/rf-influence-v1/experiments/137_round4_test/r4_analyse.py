"""Round 4: the analysis of one set (bars over the five evaluations, words, sentences, tables).

STATUS: written in the DEVELOPMENT PHASE of round 4 (27 December 2026) by an AI research agent
(task label `analysis`); run on made-up tables and on development orbits only. It becomes
binding when the round-4 freeze manifest lists its checksum. Read, in whole or in part, by three
adversarial reviews, by the check of their repair and by the comparison of the lock with the
pipeline (27 December 2026; LOGBOOK.md entries 32 and 33); not reviewed by a mathematician or a
statistician. Since those readings this paragraph alone was changed in this file (task
`sentence-fix`, LOGBOOK.md entry 33): no statement of the code.

What it does. For one set it reads the sealed predictions (predictions.csv), the selection
(selection.json) and the two tables of the main runs (orbit_table.csv, share_curves.csv), forms
rho_50 and the near pairs again from the share curves, and computes every bar of
PREPILOT_LOCK_ROUND4.md section 5 over the five evaluations, the word and class of each form,
the readings with no verdict, intervals with fixed seeds, and the fixed sentences of section 6.
It integrates nothing, loads no catalogue, reads no neighbour record and no pilot outcome. The
statistics are the pure functions of r4_stats.py; the sentences are those of r4_sentences.py.

Command (the only call across the two halves of the pipeline, INTERFACE.md section 1):
    .env/bin/python -B experiments/137_round4_test/r4_analyse.py --config C --set S --anchor A
Exit code 0 and a last line "set S: form R: <word>; form V: <word>" mean done.

Phases (key `phase` of the config):
  test                    refuses unless ROUND4_FREEZE_MANIFEST.txt exists, lists this script, the
                          three other analysis modules and the config with their present SHA-256,
                          no listed file differs, and the SHA-256 of the manifest stands in
                          LOGBOOK.md and in the anchor; the config is the file config_round4.json
                          of this folder and no other; the anchor has the SHA-256 given with
                          --anchor, which stands in LOGBOOK.md; the seal of the set holds; the
                          figures of simulations S1, S2 and S5 and the fixed readings stand in
                          the config for the sets that are run.
  development_rehearsal   stand-in sets of development orbits only (list.source =
                          development_stand_in), under results/137_round4_test/rehearsal_dev/;
                          the seal and the rehearsal anchor are checked; no manifest is needed.
  made_up_tables          tables that a script made up (no orbit behind them), under
                          results/137_round4_test/rehearsal_tables/, under
                          results/137_round4_test/rehearsal_dev/made_up_outcomes/ (the second
                          rehearsal of the task `rehearsal`) or a folder given with --root
                          outside the campaign folder; no seal exists and none is checked.
Whatever the phase: with RFI_UNSEAL_LOCKBOX set the script stops; outside a test run whose
manifest holds it refuses a table that names an orbit id of a round-4 list (r4n1, r4n2, r4n3,
r4k, r4u4), a set that is served from results/131_round4_families/, and it opens nothing under
results/131_round4_families/ or results/133_round4_pilot/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pathlib
import sys

if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. The round-4 analysis never unseals.")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import r4_stats as S  # noqa: E402
import r4_sentences as T  # noqa: E402

# experiments/132_round4_rule/ holds a module of the same name, r4_stats.py, and the run stages
# put that folder on the import path. The analysis must have the statistics of this folder.
if pathlib.Path(S.__file__).resolve().parent != HERE or pathlib.Path(T.__file__).resolve().parent != HERE:
    raise SystemExit(f"STOPPED: r4_stats or r4_sentences was imported from another folder ({S.__file__}); the analysis uses "
                     "the modules of experiments/137_round4_test only. Nothing was analysed.")

VERSION = "r4_analyse 1.2 (27 December 2026)"
ROOT = HERE.parents[1]
MANIFEST = ROOT / "ROUND4_FREEZE_MANIFEST.txt"
LOGBOOK = ROOT / "LOGBOOK.md"
RESULTS = ROOT / "results" / "137_round4_test"
REHEARSAL_ROOT = RESULTS / "rehearsal_dev"
MADE_UP_ROOT = RESULTS / "rehearsal_tables"
#: the folders of the campaign in which made-up tables may lie; the second was added by the task
#: `rehearsal` for its rehearsal on made-up outcomes (every file there carries the made-up words)
MADE_UP_ROOTS = (MADE_UP_ROOT, REHEARSAL_ROOT / "made_up_outcomes")
#: the one config of a test run (the run stages hold the same name, r4_lib.TEST_CONFIG)
TEST_CONFIG = "experiments/137_round4_test/config_round4.json"
ANALYSIS_FILES = ("experiments/137_round4_test/r4_stats.py", "experiments/137_round4_test/r4_sentences.py",
                  "experiments/137_round4_test/r4_analyse.py", "experiments/137_round4_test/r4_conclude.py")
RULE_FILES = ("experiments/132_round4_rule/r4_rule.py", "experiments/136_round4_second_code/code/r4second.py",
              "experiments/132_round4_rule/RULE_TEXT_ROUND4.md")
SEAL_NAMES = ("predictions.csv", "selection.json", "prediction_inputs_of_selected_orbits", "second_input.jsonl",
              "second_code.csv", "ladder") + RULE_FILES
R4_ID_PREFIXES = ("r4n1", "r4n2", "r4n3", "r4k", "r4u4")
BLIND_PARTS = ("results/131_round4_families", "results/133_round4_pilot", "results/130_round4_design/families")
PHASES = ("test", "development_rehearsal", "made_up_tables")
WHAT = {"development_rehearsal": "rehearsal on development orbits", "made_up_tables": "made-up tables; no orbit was measured"}
N_BOOT_STRATUM = 2000          # PROTOCOL_ROUND3.md 7.5: the median x inside a stratum, 2,000 resamples
MIN_CELL_ORBITS = 32           # "With fewer than 32 in-scope orbits the block bootstrap is not computed."
REGISTERED_BARS = {"T1_abs_median_x_max": S.T1_BAR, "T2_min_difference": S.T2_BAR, "T2_min_spread_decades": S.T2_MIN_SPREAD,
                   "W_max_share": 0.1, "W_min_orbits": S.W_MIN_ORBITS, "C_min_difference": S.C_BAR, "K_abs_median_x_max": S.K_BAR,
                   "H1_min_median_change_dex": S.H1_BAR, "near_pair_half_width_decades": S.NEAR_HALF_WIDTH,
                   "near_pair_tolerance": S.NEAR_TOLERANCE, "cap_clause_above_share": 0.5}
FLAG_COLUMNS = {"tail": "tail", "re-crossing": "recrossing", "large displacement": "large_displacement_{X}",
                "ill-conditioned": "ill_conditioned_{X}", "second code beyond T_text": "second_beyond_T_text"}


# ---------------------------------------------------------------------------------------------
# small tools
# ---------------------------------------------------------------------------------------------
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode()).hexdigest()


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, (float, np.floating)):
        v = float(o)
        if math.isnan(v):
            return None
        if math.isinf(v):
            return "inf" if v > 0 else "-inf"
        return v
    return o


def unjson(v):
    """A number of an analysis file back as a float ("inf", "-inf", null)."""
    if v is None:
        return float("nan")
    if v == "inf":
        return float("inf")
    if v == "-inf":
        return float("-inf")
    return float(v)


def read_csv_text(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def numeric(series):
    return pd.to_numeric(series.replace("", np.nan), errors="coerce").to_numpy(float)


def stands_in_logbook(sha):
    sha = str(sha or "").strip().lower()
    if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
        return False
    return LOGBOOK.exists() and sha in LOGBOOK.read_text()


# ---------------------------------------------------------------------------------------------
# guards
# ---------------------------------------------------------------------------------------------
def manifest_entries():
    want, bad = {}, []
    for ln in MANIFEST.read_text().splitlines():
        if not ln.strip():
            continue
        sha, sep, rel = ln.partition("  ")
        if not sep or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha) or not rel.strip() or rel in want:
            bad.append(ln)
            continue
        want[rel] = sha
    return want, bad


def freeze_holds(config_rel):
    """Guard 1 as the analysis repeats it (INTERFACE.md section 2). Returns (state, reasons)."""
    why = []
    st = {"manifest": MANIFEST.name, "manifest_sha256": None, "n_files": 0, "entries": {}}
    if not MANIFEST.exists():
        return st, [f"{MANIFEST.name} does not exist in the campaign folder"]
    st["manifest_sha256"] = sha256(MANIFEST)
    want, bad = manifest_entries()
    st["n_files"], st["entries"] = len(want), want
    if bad:
        why.append(f"{len(bad)} lines of the manifest do not have the form '<SHA-256><two spaces><path>' or name a file twice "
                   "(the manifest holds checksum lines only; reasons, comments and headings belong in ROUND4_FREEZE_NOTES.md, "
                   "which is a line of the manifest)")
    missing = [rel for rel in ANALYSIS_FILES + RULE_FILES + (config_rel,) if rel not in want]
    if missing:
        why.append(f"not listed on the manifest: {missing}")
    diff = [rel for rel, sha in want.items() if not (ROOT / rel).exists() or sha256(ROOT / rel) != sha]
    if diff:
        why.append(f"files that differ from the manifest: {diff}")
    if not stands_in_logbook(st["manifest_sha256"]):
        why.append(f"the SHA-256 of the manifest does not stand in {LOGBOOK.name}")
    return st, why


def refuse_blind_text(text, what):
    for part in BLIND_PARTS:
        if part in text:
            raise SystemExit(f"REFUSED: {what} names {part}; outside a test run whose manifest holds the analysis opens "
                             "nothing of a round-4 family. Nothing was read.")


def refuse_r4_ids(ids, what):
    bad = [i for i in ids if str(i).lower().startswith(R4_ID_PREFIXES)]
    if bad:
        raise SystemExit(f"REFUSED: {what} names {len(bad)} orbit ids of a round-4 list (for example {bad[0]}); outside a "
                         "test run whose manifest holds no such orbit is analysed. Nothing was computed.")


def load_config(path):
    p = pathlib.Path(path)
    p = p if p.is_absolute() else (pathlib.Path.cwd() / p)
    cfg = json.loads(p.read_text())
    if cfg.get("phase") not in PHASES:
        raise SystemExit(f"REFUSED: the config has the phase {cfg.get('phase')!r}; the analysis knows {PHASES}")
    return cfg, p.resolve()


def check_registered(cfg):
    """The numbers of the config against those of the lock as r4_stats.py holds them."""
    bars = cfg.get("bars") or {}
    diff = {k: (bars.get(k), v) for k, v in REGISTERED_BARS.items() if k in bars and float(bars[k]) != float(v)}
    if diff:
        raise SystemExit(f"REFUSED: the config states bar values that differ from the registered ones: {diff}")
    tol = cfg.get("tolerance") or {}
    if not (0.01 <= float(tol.get("T_own", -1)) < 1.0) or not (1e-4 <= float(tol.get("T_text", -1)) < 1.0):
        raise SystemExit("REFUSED: tolerance.T_own must be at least 0.01 and tolerance.T_text at least 1e-4 (lock section 5, 4.8: "
                         "each is 'the larger of' its default and the largest measured difference)")
    if "T2_second_form" in bars and "not registered" not in str(bars["T2_second_form"]):
        raise SystemExit("REFUSED: the config tries to switch on the second form of T2, which is not registered in round 4")


def resolve_root(cfg, cfg_path, root_arg):
    """The output root of the phase, and the guards that go with it. Returns (root, freeze)."""
    phase = cfg["phase"]
    if phase == "test":
        if root_arg:
            raise SystemExit("REFUSED: --root is not allowed with a config of phase 'test'")
        try:
            rel = str(cfg_path.relative_to(ROOT))
        except ValueError:
            raise SystemExit("REFUSED: a config of phase 'test' must lie in the campaign folder")
        st, why = freeze_holds(rel)
        if rel != TEST_CONFIG:
            # the manifest fixes the config by its path: a second file of phase 'test', listed or not, is refused
            why.append(f"the config in use is {rel}, not {TEST_CONFIG}, the one config that the manifest fixes for the test")
        if why:
            raise SystemExit("REFUSED: phase 'test' and the round-4 freeze does not hold: " + "; ".join(why)
                             + ". No table of a round-4 set is read before the round-4 freeze. Nothing was analysed.")
        root = (ROOT / cfg["out_root"]).resolve()
        if root != (RESULTS / "test_run").resolve():
            raise SystemExit("REFUSED: the output root of a test run is results/137_round4_test/test_run")
        return root, {"phase": phase, "holds": True, "manifest_sha256": st["manifest_sha256"], "n_files": st["n_files"],
                      "entries": st["entries"]}
    refuse_blind_text(json.dumps({k: v for k, v in cfg.items() if k != "status"}), "the config")
    if phase == "development_rehearsal":
        if root_arg:
            raise SystemExit("REFUSED: --root is not allowed in a rehearsal on development orbits")
        root = (ROOT / cfg["out_root"]).resolve()
        if root != REHEARSAL_ROOT.resolve():
            raise SystemExit("REFUSED: a rehearsal writes only under results/137_round4_test/rehearsal_dev")
        for name, sc in cfg["sets"].items():
            lst = sc.get("list") or {}
            if lst.get("source") != "development_stand_in" or not str(lst.get("source_run", "")).startswith("results/110_round3_test/test_run"):
                raise SystemExit(f"REFUSED: set {name} of a rehearsal config is not a development stand-in")
    else:
        root = pathlib.Path(root_arg).resolve() if root_arg else (ROOT / cfg.get("out_root", "")).resolve()
        inside_campaign = ROOT.resolve() in root.parents or root == ROOT.resolve()
        if inside_campaign and not any(root == m.resolve() or m.resolve() in root.parents for m in MADE_UP_ROOTS):
            raise SystemExit("REFUSED: made-up tables lie under results/137_round4_test/rehearsal_tables, under "
                             "results/137_round4_test/rehearsal_dev/made_up_outcomes or outside the campaign folder")
    return root, {"phase": phase, "holds": False, "manifest_sha256": None, "n_files": 0,
                  "note": WHAT[phase] + ": no manifest is needed and none was checked"}


def status_differs(pred, asked, ids):
    """The selected orbits on which the status of the library (`prediction_kind`) and that of the
    second code (`second_status`) differ, with both statuses and both cases (LOGBOOK.md entry 28,
    decision 4). Only orbits for which the second code was asked are compared."""
    if "prediction_kind" not in pred.columns:
        # a table without the column of the library's status (the round-3 record read by a test)
        return {"n": None, "orbits": [], "note": "the table holds no column prediction_kind; not compared"}
    lib = pred["prediction_kind"].to_numpy()
    sec = pred["second_status"].to_numpy()
    reason = pred["abstain_reason"].to_numpy() if "abstain_reason" in pred.columns else [""] * len(ids)
    case = pred["second_case"].to_numpy() if "second_case" in pred.columns else [""] * len(ids)
    out = [{"orbit_id": ids[i], "library": str(lib[i]), "library_reason": str(reason[i]), "second_code": str(sec[i]),
            "second_code_case": str(case[i])} for i in range(len(ids)) if asked[i] and str(lib[i]) != str(sec[i])]
    return {"n": len(out), "orbits": out}


def _finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def simulation_entries_problems(cfg, plan):
    """What a config of phase 'test' lacks of the figures that fixed sentences carry (lock section
    11, rows S1, S2, S5) and of the fixed readings of lock section 5 (4.6), for the sets that the
    plan in force runs. plan: the `effective_plan` of a selection.json. A list of texts. (The run
    stages hold the same check, r4_lib.simulation_entries_problems, and make it before any
    stage; the analysis repeats it, because it is the analysis that would print a fixed sentence
    without its clause.)"""
    sim = cfg.get("simulation_figures") or {}
    fixed = cfg.get("fixed_readings") or {}
    bad = []
    run = {ps["plays"]: ps for ps in plan["sets"].values() if ps["run"]}
    s1 = sim.get("S1")
    for plays in ("N1", "N2", "N3"):
        if plays not in run:
            continue
        q = str(int(run[plays]["quota"]["deciding"]))
        e = ((s1 or {}).get("by_quota") or {}).get(q) if isinstance(s1, dict) else None
        if not isinstance(e, dict) or not _finite(e.get("sd")):
            bad.append(f"simulation_figures.S1.by_quota.{q}.sd (the deciding quota in force of the set that plays {plays})")
        elif (e.get("p_lo") is None) != (e.get("p_hi") is None) or not all(v is None or _finite(v) for v in (e.get("p_lo"), e.get("p_hi"))):
            bad.append(f"simulation_figures.S1.by_quota.{q}: p_lo and p_hi are both numbers, or both null when S1 holds no stand-in "
                       "family in the clause window")
    s2 = sim.get("S2")
    if any(p in run for p in ("N1", "N2", "N3")) and not (isinstance(s2, dict) and isinstance(s2.get("clause"), str) and s2["clause"].strip()):
        bad.append("simulation_figures.S2.clause (a text)")
    s5 = sim.get("S5")
    no_figure = (s5.get("no_figure_by_the_rule_of_row_S5") or {}) if isinstance(s5, dict) else {}
    for key, plays in (("K", "K"), ("C", "U4")):
        if plays not in run:
            continue
        clause = s5.get("clause_" + key) if isinstance(s5, dict) else None
        if not ((isinstance(clause, str) and clause.strip()) or _finite(no_figure.get(key))):
            bad.append(f"simulation_figures.S5: clause_{key} (a text), or no_figure_by_the_rule_of_row_S5.{key} (the chance that "
                       "simulation S5 gave, when by the rule of row S5 the sentence carries no figure)")
    if any(p in run for p in ("N1", "N2", "N3", "K", "U4")) and not _finite(fixed.get("one_radius_from_all_development_families")):
        bad.append("fixed_readings.one_radius_from_all_development_families (a number)")
    lr = fixed.get("label_rule_fitted_on_pilot_orbits") or {}
    for plays in ("N1", "N2", "N3"):
        if plays not in run:
            continue
        e = lr.get(plays)
        ok = (isinstance(e, dict) and _finite(e.get("intercept")) and isinstance(e.get("x"), list) and isinstance(e.get("coefficients"), list)
              and len(e["x"]) == len(e["coefficients"]) and all(_finite(c) for c in e["coefficients"]))
        if not ok:
            bad.append(f"fixed_readings.label_rule_fitted_on_pilot_orbits.{plays} ({{x, intercept, coefficients}})")
    return bad


def refuse_missing_simulation_entries(cfg, plan, phase):
    """Phase 'test' only: stop while a figure of a fixed sentence or a fixed reading is missing."""
    if phase != "test":
        return
    missing = simulation_entries_problems(cfg, plan)
    if missing:
        raise SystemExit("REFUSED: the config of the test lacks entries that fixed sentences and fixed readings of the lock need "
                         "(lock section 11, rows S1, S2, S5; section 5, 4.6): " + "; ".join(missing) + ". Nothing was analysed.")


def stand_ins_of(cfg, names=None):
    """[(name, plays, round-3 set)] of the stand-in sets of a rehearsal config, for the mark that
    every sentence of a rehearsal carries."""
    out = []
    for name in (names if names is not None else (cfg.get("order_of_sets") or list(cfg["sets"]))):
        sc = cfg["sets"][name]
        out.append((name, sc["plays"], str((sc.get("list") or {}).get("round3_set"))))
    return out


def mark_sentences(sentences, mark):
    """The sentences block of one set with the mark of a rehearsal before every sentence (in
    place). The head of the set sentence carries the mark, so that the set sentence which
    r4_conclude.py joins from the parts carries it too."""
    for k in ("set", "W", "W_bins", "C", "K", "every_set"):
        if sentences.get(k):
            sentences[k] = T.marked(sentences[k], mark)
    sentences["appended_clauses"] = [T.marked(a, mark) for a in sentences.get("appended_clauses") or []]
    if sentences.get("set_parts"):
        sentences["set_parts"]["head"] = T.marked(sentences["set_parts"]["head"], mark)
    sentences["rehearsal_mark"] = mark
    return sentences


def check_anchor(root, anchor_given, cfg_path, freeze, phase):
    """seals_anchor.json against --anchor (INTERFACE.md section 4). Returns the anchor."""
    if phase == "made_up_tables":
        return None
    f = root / "seals_anchor.json"
    if not f.exists():
        raise SystemExit(f"REFUSED: {f} does not exist; the analysis needs the anchor of the run")
    got = sha256(f)
    if not anchor_given or got != str(anchor_given).strip().lower():
        raise SystemExit("REFUSED: seals_anchor.json does not have the SHA-256 given with --anchor")
    anchor = json.loads(f.read_text())
    if anchor.get("config_sha256") != sha256(cfg_path):
        raise SystemExit("REFUSED: the anchor was written under another config")
    if phase == "test":
        if not stands_in_logbook(got):
            raise SystemExit("REFUSED: the SHA-256 of the anchor does not stand in LOGBOOK.md")
        if anchor.get("manifest_sha256") != freeze["manifest_sha256"]:
            raise SystemExit("REFUSED: the anchor was written under another manifest")
    return {"sha256": got, **anchor}


def read_jsonl(path):
    return [json.loads(ln) for ln in pathlib.Path(path).read_text().splitlines() if ln.strip()]


def check_seal(run, set_name, anchor, freeze, phase):
    """The seal of the set, formed again from the recipe of INTERFACE.md section 4 (nine lines).
    Returns {name: SHA-256, "seal": ...}; stops when a line differs."""
    f = run / "predictions.sha256"
    if not f.exists():
        raise SystemExit(f"REFUSED: {f} does not exist; the predictions of set {set_name} were not sealed")
    recorded = {}
    for ln in f.read_text().splitlines():
        if ln.strip() and not ln.startswith("#"):
            sha, _, name = ln.partition("  ")
            recorded[name.strip()] = sha.strip()
    if tuple(recorded) != SEAL_NAMES:
        raise SystemExit(f"REFUSED: predictions.sha256 of set {set_name} does not hold the nine lines of the seal in their order")
    sel = json.loads((run / "selection.json").read_text())
    now = {n: sha256(run / n) for n in ("predictions.csv", "selection.json", "second_input.jsonl", "second_code.csv")}
    prep = {r["id"]: r for r in read_jsonl(run / "prep.jsonl") if r.get("status") == "ok"}
    pred = {r["id"]: r for r in read_jsonl(run / "predict.jsonl") if r.get("status") == "ok"}
    h = hashlib.sha256()
    for e in sel["entries"]:
        if not e.get("selected"):
            continue
        if e["id"] not in prep or e["id"] not in pred:
            raise SystemExit(f"REFUSED: the selected orbit {e['id']} has no preparation row or no prediction row")
        pr, pd_ = prep[e["id"]], pred[e["id"]]
        tw = pr.get("twist") or {}
        m1, m2 = pd_.get("m_1"), pd_.get("m_2")
        obj = {"id": pr["id"], "orb": {k: v for k, v in pr["orb"].items() if k != "cpu_per_period"},
               "twist": {k: tw[k] for k in ("status", "omega", "sigma", "tau", "action_unit") if k in tw},
               "K": pd_.get("K"), "m": None if m1 is None or m2 is None else [m1, m2], "mu": pd_.get("mu")}
        h.update((json.dumps(obj, sort_keys=True) + "\n").encode())
    now["prediction_inputs_of_selected_orbits"] = h.hexdigest()
    now["ladder"] = sha256_text(json.dumps({"set": set_name, "rho_ladder": [float(r) for r in sel["ladder"]["rho_ladder"]],
                                            "n_neighbours": 32, "n_periods": 2000, "mid": 1000}, sort_keys=True) + "\n")
    for rel in RULE_FILES:
        now[rel] = sha256(ROOT / rel)
    diff = [n for n in SEAL_NAMES if now[n] != recorded[n]]
    if diff:
        raise SystemExit(f"REFUSED: the seal of set {set_name} does not hold; these lines differ from predictions.sha256: {diff}")
    if phase == "test":
        bad = [rel for rel in RULE_FILES if freeze["entries"].get(rel) != now[rel]]
        if bad:
            raise SystemExit(f"REFUSED: rule files of the seal differ from the manifest: {bad}")
    seal = sha256_text("".join(f"{now[n]}  {n}\n" for n in SEAL_NAMES))
    if anchor is not None and (anchor.get("seals") or {}).get(set_name) != seal:
        raise SystemExit(f"REFUSED: the seal of set {set_name} is not the one that the anchor holds")
    return {**now, "seal": seal}


# ---------------------------------------------------------------------------------------------
# tables
# ---------------------------------------------------------------------------------------------
def compare_with_predictions(pred, table):
    """orbit_table.csv against the sealed predictions.csv: the same orbits in the same order and
    every sealed column unchanged. Stops when they differ."""
    if list(pred["orbit_id"]) != list(table["orbit_id"]):
        raise SystemExit("REFUSED: orbit_table.csv and predictions.csv do not list the same orbits in the same order")
    bad = []
    for c in pred.columns:
        if c not in table.columns:
            bad.append(c)
            continue
        a, b = pred[c].to_numpy(), table[c].to_numpy()
        same = a == b
        if not same.all():
            x, y = numeric(pred[c]), numeric(table[c])
            with np.errstate(invalid="ignore"):
                same = same | (x == y)
        if not same.all():
            bad.append(c)
    if bad:
        raise SystemExit(f"REFUSED: the columns {bad} of orbit_table.csv differ from predictions.csv, which was sealed before the neighbour runs")
    return {"orbits": int(len(pred)), "columns_compared": int(len(pred.columns)), "equal": True}


def share_matrix(ids, curves, ladder, n_per_rung):
    """(O, R) shares at 2,000 periods (rows "final"), formed as n_regular_v2 / n; NaN where an
    orbit has no row at a rung or a rung with another number of neighbours than planned."""
    ladder = np.asarray(ladder, float)
    c = curves[curves["which"] == "final"]
    pos = {i: k for k, i in enumerate(ids)}
    share = np.full((len(ids), len(ladder)), np.nan)
    oid = c["orbit_id"].to_numpy()
    j = numeric(c["rho_index"]).astype(int)
    rho = numeric(c["rho"])
    n = numeric(c["n"])
    k = numeric(c["n_regular_v2"])
    wrong_rung = 0
    for a in range(len(c)):
        if oid[a] not in pos:
            continue
        if j[a] < 0 or j[a] >= len(ladder) or abs(rho[a] / ladder[j[a]] - 1.0) > 1e-12:
            wrong_rung += 1
            continue
        if n[a] == n_per_rung:
            share[pos[oid[a]], j[a]] = k[a] / n[a]
    if wrong_rung:
        raise SystemExit(f"REFUSED: {wrong_rung} rows of share_curves.csv name a rung that is not a rung of the ladder of the selection")
    return share


class T3Spec:
    """The opponents of T3 as `sets.<S>.t3` of the config declares them (INTERFACE.md 6.2)."""

    def __init__(self, t3):
        self.t3 = t3
        self.q, self.n = t3["rule_Q"], t3["rule_N"]

    def columns(self):
        cols = [c for c, _ in self.q["x"]] + [c for c, _ in self.n["x"]]
        if self.q.get("sign"):
            cols.append(self.q["sign"][0])
        if self.q.get("class"):
            cols.append(self.q["class"]["column"])
        cols += [c for c, _ in self.q.get("signs") or []]
        if self.n.get("within_class"):
            cols.append(self.n["within_class"])
        return sorted(set(cols))

    def opponent(self, curves, rows):
        """rows: the DataFrame of the scored orbits of `curves`, in draw order."""
        if curves.n == 0:
            return None
        with np.errstate(divide="ignore", invalid="ignore"):
            Lq = np.stack([S.transform(numeric(rows[c]), t) for c, t in self.q["x"]], axis=1)
            Ln = np.stack([S.transform(numeric(rows[c]), t) for c, t in self.n["x"]], axis=1)
        bad = int((~np.isfinite(Lq).all(axis=1) | ~np.isfinite(Ln).all(axis=1)).sum())
        if bad:
            raise SystemExit(f"REFUSED: {bad} deciding scored orbits have a label of the T3 opponents without a finite value "
                             f"(columns {self.columns()}); the opponents of T3 cannot be formed. Nothing was analysed.")
        kw = {}
        if self.q.get("sign"):
            kw["sign"] = S.transform(numeric(rows[self.q["sign"][0]]), self.q["sign"][1])
            self._refuse_other_than_plus_minus_one(kw["sign"], self.q["sign"][0])
        if self.q.get("class"):
            kw["classes"] = rows[self.q["class"]["column"]].to_numpy()
            kw["class_levels"] = list(self.q["class"]["indicators_for"])
            # a value that the config does not list would get no indicator: the design would lose
            # rank and rule Q would take the prediction of rule N on every orbit without a word
            levels = [str(v) for v in self.q["class"].get("levels") or self.q["class"]["indicators_for"]]
            other = sorted({str(v) for v in kw["classes"]} - set(levels))
            if other:
                raise SystemExit(f"REFUSED: the column {self.q['class']['column']} of the T3 opponents holds values that the config "
                                 f"does not list as levels ({other[:5]}; levels: {levels}); the opponents of T3 cannot be formed. "
                                 "Nothing was analysed.")
            if not set(str(v) for v in kw["class_levels"]) <= set(levels):
                raise SystemExit("REFUSED: rule_Q.class.indicators_for of the config names a level that rule_Q.class.levels does not hold")
        if self.q.get("signs"):
            kw["signs"] = np.stack([S.transform(numeric(rows[c]), t) for c, t in self.q["signs"]], axis=1)
            for k, (c, _) in enumerate(self.q["signs"]):
                self._refuse_other_than_plus_minus_one(kw["signs"][:, k], c)
        if self.n.get("within_class"):
            kw["n_class"] = rows[self.n["within_class"]].to_numpy()
            kw["within_class_min"] = int(self.n.get("within_class_min_fitted", 7))
        n_design = S.t3_design(np.zeros((1, Lq.shape[1])), self.q["design"], sign=np.ones(1),
                               classes=np.array(["-"]), class_levels=kw.get("class_levels") or [],
                               signs=np.ones((1, len(self.q.get("signs") or [])))).shape[1]
        if n_design != int(self.q["n_coefficients"]):
            raise SystemExit(f"REFUSED: the design {self.q['design']} has {n_design} coefficients, the config states {self.q['n_coefficients']}")
        opp = S.t3_opponents(curves.rho50, curves.code, Lq, Ln, self.q["design"], k=int(self.n.get("k", 6)), **kw)
        out = S.set_opponent(curves, opp)
        out["predictions"] = opp
        out["rule_Q_took_rule_N_on_every_scored_orbit"] = bool(curves.n > 0 and out["orbits_where_Q_took_N"] == curves.n)
        return out

    @staticmethod
    def _refuse_other_than_plus_minus_one(values, column):
        v = np.asarray(values, float)
        if not np.isin(v, (-1.0, 1.0)).all():
            raise SystemExit(f"REFUSED: the sign column {column} of the T3 opponents holds a value other than +1 or -1 on "
                             f"{int((~np.isin(v, (-1.0, 1.0))).sum())} deciding scored orbits; the opponents of T3 cannot be formed. "
                             "Nothing was analysed.")


def reading(curves, radius, opponent=None):
    """The statistics of one radius per orbit, with no verdict (one evaluation)."""
    n_near = int(curves.n_near.sum())
    if curves.n == 0:
        return {"n": 0}
    xb = S.x_and_bounds(curves.rho50, curves.code, radius, float(curves.rungs[0]), float(curves.rungs[-1]))
    m_low, m_high = S.t1_medians(xb)
    x = xb["x"][~np.isnan(xb["x"])]
    k = int(curves.right(radius).sum())
    c0 = S.c0_cut(curves.rungs, curves.yes, curves.near)
    out = {"n": int(curves.n), "n_x": int(len(x)), "without_a_finite_radius": int((~S.has_radius(radius)).sum()),
           "radius_below_inside_above": [int((curves.code == -1).sum()), int((curves.code == 0).sum()), int((curves.code == 1).sum())],
           "m_low": m_low, "m_high": m_high, "median_x_inside": S.median(x), "half_width_x": S.half_range(x),
           "near_pairs": n_near, "right": k, "share_right": (k / n_near) if n_near else None,
           "right_C0": int(c0["right"]), "difference_to_C0": ((k - c0["right"]) / n_near) if n_near else None}
    if opponent is not None:
        out["right_opponent"] = int(opponent["right"])
        out["difference_to_the_opponent"] = ((k - opponent["right"]) / n_near) if n_near else None
    return out


def interval(a):
    lo, hi = S.percentile_interval(a)
    return [lo, hi]


# ---------------------------------------------------------------------------------------------
# the analysis of one set
# ---------------------------------------------------------------------------------------------
def analyse_set(cfg, set_name, pred, table, curves, selection, *, n_boot=None, n_shuffles=None):
    """Every registered statistic of one set, from tables in memory.

    pred: the sealed predictions.csv; table: orbit_table.csv; curves: share_curves.csv (all three
    read as text); selection: selection.json. Returns the dict of INTERFACE.md 6.3."""
    sc = cfg["sets"][set_name]
    plays = sc["plays"]
    an = cfg["analysis"]
    n_boot = int(an["n_boot"] if n_boot is None else n_boot)
    n_shuffles = int(an.get("n_shuffles", 2000) if n_shuffles is None else n_shuffles)
    seed = int(an["seed"])
    set_no = int(an["set_numbers"][set_name])
    plan = selection["effective_plan"]["sets"][set_name]
    ladder = np.asarray(selection["ladder"]["rho_ladder"], float)
    n_per_rung = int(cfg["neighbours"]["n_per_rung"])
    t_own = float(cfg["tolerance"]["T_own"])
    t_text = float(cfg["tolerance"]["T_text"])
    ids = list(pred["orbit_id"])
    res = {"version": VERSION, "stats_version": S.VERSION, "sentences_version": T.VERSION, "set": set_name, "plays": plays,
           "horizon_periods": int(cfg["neighbours"]["n_periods"]), "ladder": ladder.tolist(),
           "seed": seed, "n_boot": n_boot, "n_shuffles": n_shuffles}

    role = pred["role"].to_numpy()
    deciding = numeric(pred["deciding"]) == 1
    complete = numeric(table["complete"]) == 1
    share = share_matrix(ids, curves, ladder, n_per_rung)
    full = ~np.isnan(share).any(axis=1)
    inconsistent = [ids[i] for i in np.flatnonzero(complete & ~full)]
    scored_any = complete & full
    scored = deciding & scored_any
    rows = pred[scored].reset_index(drop=True)
    C = S.Curves(ladder, share[scored])

    # ---- rho_50 against the table ----------------------------------------------------------
    if "rho50_v2_final" in table.columns and scored_any.any():
        allc = S.Curves(ladder, share[scored_any])
        t = numeric(table["rho50_v2_final"])[scored_any]
        tc = numeric(table["rho50_code_v2_final"])[scored_any]
        with np.errstate(invalid="ignore"):
            rel = np.abs(t / allc.rho50 - 1.0)
        res["rho50_check_against_table"] = {"n_compared": int((~np.isnan(t)).sum()),
                                            "largest_relative_difference": float(np.nanmax(rel)) if (~np.isnan(rel)).any() else None,
                                            "codes_that_differ": int((tc != allc.code).sum())}
        res["rho50_check_against_table"]["consistent"] = bool((res["rho50_check_against_table"]["largest_relative_difference"] or 0) < 1e-9
                                                              and res["rho50_check_against_table"]["codes_that_differ"] == 0)

    # ---- the five evaluations --------------------------------------------------------------
    radii, radii_all = {}, {}
    for f in S.FORMS:
        radii_all[f] = S.evaluation_radii(numeric(pred[f"P_{f}"]), numeric(pred[f"P_{f}_second"]), numeric(pred[f"P_{f}_cloud2"]),
                                          numeric(pred["cloud2_missing"]), t_own)
        radii[f] = [p[scored] for p in radii_all[f]]
    res["evaluations"] = [{"n": i + 1, "name": nm} for i, nm in enumerate(S.EVALUATIONS)]
    res["evaluations"][2]["factor"] = 1.0 - t_own
    res["evaluations"][3]["factor"] = 1.0 + t_own
    res["tolerance"] = {"T_text": t_text, "T_own": t_own}

    # ---- counts ----------------------------------------------------------------------------
    fts = selection.get("for_the_sentences") or {}
    n_failed = int(fts.get("predict_failed_not_linearly_unstable", 0) or 0)
    n_dec, n_scored = int(deciding.sum()), int(scored.sum())
    tech = deciding & ~scored
    groups = pred["group"].value_counts().to_dict()
    counts = {"orbits_in_table": len(ids), "by_group": {k: int(v) for k, v in groups.items()},
              "by_role": {k: int(v) for k, v in pred["role"].value_counts().to_dict().items()},
              "deciding": n_dec, "deciding_scored": n_scored, "technical_failures": int(tech.sum()),
              "technical_failure_ids": [ids[i] for i in np.flatnonzero(tech)],
              "marked_complete_without_a_full_share_curve": inconsistent,
              "radius_below_ladder": int((C.code == -1).sum()), "radius_inside_ladder": int((C.code == 0).sum()),
              "radius_above_ladder": int((C.code == 1).sum()), "near_pairs": int(C.n_near.sum()),
              "failed_predictions_counted_in_the_5_percent_rule": n_failed, "selection_counts": fts}
    for f in S.FORMS:
        counts[f"without_a_finite_radius_{f}"] = [int((~S.has_radius(p)).sum()) for p in radii[f]]
        base = "rho_geo" if f == "R" else "rho_res"
        counts[f"infinite_base_radius_{f}"] = int(np.isinf(numeric(rows[base])).sum()) if base in rows.columns else None
    flags = {}
    tab_scored = table[scored].reset_index(drop=True)
    for name, col in FLAG_COLUMNS.items():
        for f in (S.FORMS if "{X}" in col else (None,)):
            c = col.replace("{X}", f or "")
            src = tab_scored if c in ("tail", "recrossing") else rows
            key = name if f is None else f"{name} (form {f})"
            flags[key] = int((numeric(src[c]) == 1).sum()) if c in src.columns else None
    flags["seed-2 cloud without a value"] = int((numeric(rows["cloud2_missing"]) == 1).sum())
    counts["flags"] = flags
    # second code against the library on the selected orbits (design 6.4)
    asked = pred["second_status"].to_numpy() != "not_asked"
    with np.errstate(divide="ignore", invalid="ignore"):
        rel = np.fmax(np.abs(numeric(pred["P_R_second"]) / numeric(pred["P_R"]) - 1.0), np.abs(numeric(pred["P_V_second"]) / numeric(pred["P_V"]) - 1.0))
    both = asked & S.has_radius(numeric(pred["P_R"])) & S.has_radius(numeric(pred["P_R_second"]))
    beyond = both & (rel > t_text)
    one_code = asked & (S.has_radius(numeric(pred["P_R"])) != S.has_radius(numeric(pred["P_R_second"])))
    counts["second_code"] = {"selected_orbits_asked": int(asked.sum()), "both_codes_give_a_radius": int(both.sum()),
                             "only_one_code_gives_a_radius": int(one_code.sum()),
                             "beyond_T_text": int(beyond.sum()), "beyond_T_text_ids": [ids[i] for i in np.flatnonzero(beyond)],
                             "largest_relative_difference": float(np.nanmax(rel[both])) if both.any() else None,
                             "column_second_beyond_T_text_equals_recomputation": bool(
                                 "second_beyond_T_text" not in pred.columns
                                 or np.array_equal(numeric(pred["second_beyond_T_text"])[asked] == 1, beyond[asked])),
                             "more_than_5_percent_of_the_selected_orbits": bool(20 * int(beyond.sum()) > int(asked.sum())),
                             # LOGBOOK.md entry 28, decision 4: "In the test the library's status decides how an orbit
                             # is treated; an orbit on which library and second code differ in status is flagged and
                             # listed." The status of the library is `prediction_kind`, that of the second code
                             # `second_status`; the cases stand beside them (`abstain_reason`, `second_case`).
                             "library_and_second_code_differ_in_status": status_differs(pred, asked, ids),
                             "note": "CHOICE: 'more than 5 % of the selected orbits of a set' (design 6.4) is read on whole numbers, "
                                     "20 x (orbits beyond T_text) > (selected orbits for which the second code was asked)"}
    res["counts"] = counts

    # ---- uninformative; bars ---------------------------------------------------------------
    limit = int(plan["condition_1_min_deciding_scored"])
    forms = {}
    opponent = None
    spread = S.spread_s(C.rho50, C.code)
    res["spread"] = {"s": spread["s"], "percentile_16": spread["p16"], "percentile_84": spread["p84"], "orbits_inside_the_ladder": spread["n_inside"]}
    c0 = S.c0_cut(C.rungs, C.yes, C.near) if C.n else {"cut": None, "right": 0}
    res["C0"] = {"cut": c0["cut"], "near_pairs_right": int(c0["right"]), "near_pairs": int(C.n_near.sum())}
    band, withdrawn = None, False
    spec = None
    if plays in ("N1", "N2", "N3"):
        t3 = sc["t3"]
        withdrawn = t3.get("words_ahead_and_behind_withdrawn")
        band = t3.get("band")
        if withdrawn is None or (not withdrawn and band is None):
            raise SystemExit(f"REFUSED: sets.{set_name}.t3.band and words_ahead_and_behind_withdrawn are not entered in the config "
                             "(LOGBOOK.md entry 27, decision 1). Nothing was analysed.")
        if not withdrawn and float(band) not in S.T3_BANDS:
            raise SystemExit(f"REFUSED: the band {band} of set {set_name} is none of {S.T3_BANDS}")
        band = None if withdrawn else float(band)
        spec = T3Spec(t3)
        opponent = spec.opponent(C, rows)
        for f in S.FORMS:
            forms[f] = S.form_bars(C, radii[f], opponent=opponent, band=band, withdrawn=bool(withdrawn), n_failed_predictions=n_failed)
        ev1 = {f: forms[f]["T1"]["evaluations"][0]["outcome"] for f in S.FORMS}
        unin = S.uninformative(n_scored, n_dec, int(tech.sum()), limit, ev1)
    else:
        unin = S.uninformative(n_scored, n_dec, int(tech.sum()), limit, None)
    for f in S.FORMS:
        unin.setdefault("why", {})[f] = T.why_text(unin, f)
    res["uninformative"] = unin
    set_out = unin["condition_1"] or unin["condition_2"]
    if opponent is not None:
        res["opponent"] = {k: v for k, v in opponent.items() if k not in ("per_orbit", "per_orbit_Q", "per_orbit_N", "predictions")}
        res["opponent"].update({"band": band, "words_withdrawn": bool(withdrawn)})
    elif plays in ("N1", "N2", "N3"):
        res["opponent"] = {"chosen": None, "testable": False, "band": band, "words_withdrawn": bool(withdrawn)}

    sim = cfg.get("simulation_figures") or {}
    quota = int(plan["quota"].get("deciding", 0))
    s1 = ((sim.get("S1") or {}).get("by_quota") or {}).get(str(quota)) if isinstance(sim.get("S1"), dict) else None
    s2_clause = (sim.get("S2") or {}).get("clause") if isinstance(sim.get("S2"), dict) else None
    absent = []
    if plays in ("N1", "N2", "N3"):
        if s1 is None:
            absent.append("the clause and the standard deviation of simulation S1 in the order text (simulation_figures.S1 is not supplied)")
        if s2_clause is None:
            absent.append("the clause of simulation S2 in a 'size and order' sentence (simulation_figures.S2 is not supplied)")
    s5 = sim.get("S5") if isinstance(sim.get("S5"), dict) else {}
    s5_no_figure = s5.get("no_figure_by_the_rule_of_row_S5") or {}
    # lock section 4.3, "Every set: ..."; printed after the set sentence, the C sentence or the K sentence
    sentences = {"appended_clauses": [], "every_set": T.EVERY_SET_SENTENCE}
    cap = {}
    if plays in ("N1", "N2", "N3"):
        for f in S.FORMS:
            fb = forms[f]
            if set_out:
                fb["word"], fb["class"], fb["t3_with_the_word"] = "uninformative", "out", None
            nb = int((numeric(rows[f"cap_binds_{f}"]) == 1).sum()) if C.n else 0
            fb["cap_binds_orbits"] = nb
            fb["cap_clause"] = bool(2 * nb > n_scored)
            cap[f] = T.LOCK["cap_clause"] if fb["cap_clause"] else None
            fb["fragments"] = T.form_fragments(fb, res.get("opponent"), s1, s2_clause) if C.n else None
        res["forms"] = forms
        if set_out or all(unin["condition_3"][f] for f in S.FORMS):
            sentences["set"] = T.uninformative_sentence(set_name, plays, unin["why"]["R"])
            sentences["set_parts"] = None
        else:
            parts = T.set_sentence_parts(set_name, plays, n_scored, forms["R"]["fragments"], forms["V"]["fragments"])
            sentences["set_parts"] = {**parts, "cap": cap}
            sentences["set"] = T.join_set_sentence(parts, None, cap)
            sentences["set_note"] = "r4_conclude.py adds the clause of the control check of set K to the fragments of each form"

    # ---- W ---------------------------------------------------------------------------------
    res["W"] = bar_w_block(cfg, set_name, plays, pred, scored_any, share, role)
    sentences["W"] = T.w_sentence(set_name, plays, res["W"])
    sentences["W_bins"] = T.w_bins_sentence(res["W"])
    if res["W"]["left_out_orbits"]:
        sentences["appended_clauses"].append(T.fill(T.OWN["W_left_out"], {"{k}": res["W"]["left_out_orbits"]}))

    # ---- C on U4, the control check on K ---------------------------------------------------
    if plays == "U4":
        ev = []
        n_near = int(C.n_near.sum())
        for i in range(5):
            kr, kv = int(C.right(radii["R"][i]).sum()), int(C.right(radii["V"][i]).sum())
            d, met = S.bar_c(kv, kr, n_near)
            ev.append({"right_R": kr, "right_V": kv, "near_pairs": n_near, "share_R": kr / n_near if n_near else None,
                       "share_V": kv / n_near if n_near else None, "difference": d, "met": met})
        d = [e["difference"] for e in ev if e["difference"] is not None]
        res["C"] = {"evaluations": ev, "word": S.decide_over_five([e["met"] for e in ev]), "lowest": min(d) if d else None,
                    "highest": max(d) if d else None}
        if set_out:
            res["C"]["word_of_the_script"], res["C"]["word"] = res["C"]["word"], "uninformative"
            sentences["C"] = T.uninformative_sentence(set_name, plays, unin["why"]["R"])
        else:
            sentences["C"] = T.c_sentence(n_scored, res["C"])
            if res["C"]["word"] == "not met":
                if s5.get("clause_C"):
                    sentences["C"] += " " + s5["clause_C"]
                elif _finite(s5_no_figure.get("C")):
                    # the rule of row S5 gave no figure: that is said, and nothing is listed as absent
                    sentences["appended_clauses"].append(T.fill(T.OWN["S5_no_figure"], {"{what}": T.S5_WHAT["C"][0], "{v}": T.num(float(s5_no_figure["C"])),
                                                                                         "{when}": T.S5_WHAT["C"][1]}))
                else:
                    absent.append("the figure of simulation S5 in the 'not met' sentence of bar C (simulation_figures.S5 is not supplied)")
    if plays == "K":
        res["control"] = {}
        for f in S.FORMS:
            ev = []
            for p in radii[f]:
                ok = S.has_radius(p)
                five, num, den = S.five_percent_rule(int((~ok).sum()), n_scored, n_failed)
                xb = S.x_and_bounds(C.rho50, C.code, p, float(ladder[0]), float(ladder[-1]))
                m, met = S.control_k(xb["x"], five)
                ev.append({"median_x": m, "n_x": int((~np.isnan(xb["x"])).sum()), "censored": int((C.code != 0).sum()),
                           "without_a_finite_radius": num, "five_percent_rule": bool(five), "met": met})
            ms = [e["median_x"] for e in ev if not math.isnan(e["median_x"])]
            res["control"][f] = {"evaluations": ev, "word": S.decide_over_five([e["met"] for e in ev]),
                                 "lowest": min(ms) if ms else None, "highest": max(ms) if ms else None}
        if set_out:
            for f in S.FORMS:
                res["control"][f]["word_of_the_script"], res["control"][f]["word"] = res["control"][f]["word"], "uninformative"
            sentences["K"] = T.uninformative_sentence(set_name, plays, unin["why"]["R"])
        else:
            sentences["K"] = T.k_sentence(n_scored, res["control"])
            if any(res["control"][f]["word"] == "not met" for f in S.FORMS):
                if s5.get("clause_K"):
                    sentences["K"] += " " + s5["clause_K"]
                elif _finite(s5_no_figure.get("K")):
                    sentences["appended_clauses"].append(T.fill(T.OWN["S5_no_figure"], {"{what}": T.S5_WHAT["K"][0], "{v}": T.num(float(s5_no_figure["K"]), nd=4),
                                                                                         "{when}": T.S5_WHAT["K"][1]}))
                else:
                    absent.append("the figure of simulation S5 in the 'not as expected' sentence of the control check (simulation_figures.S5 is not supplied)")

    # ---- appended clauses (deciding nothing) -----------------------------------------------
    cl = sentences["appended_clauses"]
    if fts.get("linearly_stable_candidates_examined") is not None:
        cl.append(T.fill(T.OWN["scope"], {"{w}": fts["linearly_stable_candidates_examined"], "{k}": fts.get("of_them_out_of_scope", 0)}))
    cl.append(T.fill(T.OWN["censored"], {"{n}": n_scored, "{c}": int((C.code != 0).sum()), "{b}": int((C.code == -1).sum()), "{a}": int((C.code == 1).sum())}))
    cl.append(T.fill(T.OWN["flags"], {"{tail}": flags.get("tail"), "{recrossing}": flags.get("re-crossing"),
                                      "{ld_R}": flags.get("large displacement (form R)"), "{ld_V}": flags.get("large displacement (form V)"),
                                      "{ill_R}": flags.get("ill-conditioned (form R)"), "{ill_V}": flags.get("ill-conditioned (form V)"),
                                      "{beyond}": int(beyond[scored].sum()), "{cloud2}": flags["seed-2 cloud without a value"]}))
    for f in S.FORMS:
        k_abs = counts[f"without_a_finite_radius_{f}"][0]
        if k_abs:
            cl.append(T.fill(T.OWN["abstentions"], {"{X}": f, "{k}": k_abs, "{n}": n_scored}))
        col = f"large_displacement_{f}"
        if C.n and col in rows.columns:
            ld = numeric(rows[col]) == 1
            if ld.any():
                xb = S.x_and_bounds(C.rho50, C.code, radii[f][0], float(ladder[0]), float(ladder[-1]))["x"]
                cl.append(T.fill(T.OWN["large_displacement"], {"{k}": [int(ld.sum())] * 2, "{n}": n_scored, "{X}": [f, f], "{m}": int((~ld).sum()),
                                                               "{x_small}": T.num(S.median(xb[~ld & ~np.isnan(xb)]), sign=True),
                                                               "{x_large}": T.num(S.median(xb[ld & ~np.isnan(xb)]), sign=True)}))
    if counts["second_code"]["more_than_5_percent_of_the_selected_orbits"]:
        cl.append(f"Deviation (design 6.4): library and second code are further apart than T_text on {int(beyond.sum())} of the "
                  f"{int(asked.sum())} selected orbits for which the second code was asked; " + T.OWN["text_not_fixed"] + ".")
    if plays == "N1" and fts.get("built_candidates_not_closed") is not None:
        cb, pb = fts.get("not_closed_by_band_of_c") or [None] * 3, fts.get("not_closed_by_period") or [None] * 3
        cl.append(T.fill(T.OWN["not_closed_N1"], {"{k}": fts["built_candidates_not_closed"], "{c1}": cb[0], "{c2}": cb[1], "{c3}": cb[2],
                                                  "{p1}": pb[0], "{p2}": pb[1], "{p3}": pb[2]}))
    same_radius = bool(C.n and np.array_equal(radii["R"][0], radii["V"][0], equal_nan=True))
    res["same_radius_on_every_deciding_orbit"] = same_radius
    if same_radius:
        cl.append(T.fill(T.OWN["same_radius"], {"{S}": set_name}))

    # ---- readings with no verdict ----------------------------------------------------------
    res["no_verdict"] = no_verdict_block(cfg, set_name, plays, pred, table, rows, tab_scored, C, radii, spec, opponent, share,
                                         scored_any, role, n_failed, seed, set_no, n_boot, n_shuffles, sentences)
    res["recheck"] = {"neighbours_rechecked": int(np.nansum(numeric(table["n_recheck"]))) if "n_recheck" in table.columns else None,
                      "labels_changed": int(np.nansum(numeric(table["n_recheck_label_changed"]))) if "n_recheck_label_changed" in table.columns else None}
    res["absent_clauses"] = absent
    res["sentences"] = sentences
    return res


def bar_w_block(cfg, set_name, plays, pred, scored_any, share, role):
    """Bar W of lock section 5 (4.5) and the bins of the multiplier (deciding nothing)."""
    lu = role == "linearly_unstable"
    hier = (numeric(pred["hierarchical"]) == 1) if "hierarchical" in pred.columns else np.zeros(len(pred), bool)
    mu = numeric(pred["mu"])
    edges = tuple((cfg.get("bars") or {}).get("W_multiplier_bins") or (1.01, 1.1, 2.0))

    def block(mask):
        meas = mask & scored_any
        z = share[meas] >= S.LEVEL
        n, j = int(z.size), int(z.sum())
        m = mu[meas]
        b = S.w_bins(m, edges) if len(m) else np.zeros(0, int)
        per = z.sum(axis=1) if len(m) else np.zeros(0, int)
        bins = [{"orbits": int((b == i).sum()), "pairs": int((b == i).sum() * share.shape[1]), "pairs_at_half_or_more": int(per[b == i].sum())}
                for i in range(4)]
        return {"measured_orbits": int(meas.sum()), "left_out_orbits": int((mask & ~scored_any).sum()), "pairs": n,
                "pairs_at_half_or_more": j, "multiplier_min": float(m.min()) if len(m) else None,
                "multiplier_max": float(m.max()) if len(m) else None, "bins": bins,
                "orbits_with_a_rung_at_half_or_more": int((per > 0).sum())}

    counted = lu & ~hier if plays == "N2" else lu
    out = block(counted)
    word, sh = S.bar_w(out["pairs"], out["pairs_at_half_or_more"], out["measured_orbits"])
    out.update({"word": word, "share": sh, "bin_names": ["below 1.01", "1.01 to 1.1", "1.1 to 2", "above 2"]})
    if plays == "N2":
        out["hierarchical"] = block(lu & hier)
        out["note"] = "N2: only linearly unstable orbits that are not hierarchical count in bar W (lock section 5, 4.5)"
    return out


def no_verdict_block(cfg, set_name, plays, pred, table, rows, tab_scored, C, radii, spec, opponent, share, scored_any, role,
                     n_failed, seed, set_no, n_boot, n_shuffles, sentences):
    """Lock section 5 (4.6, 4.7) and section 4.5: readings that carry no verdict."""
    out = {"note": "no number of this block decides a bar, a word or a sentence"}
    sc = cfg["sets"][set_name]
    ladder = C.rungs
    if C.n == 0:
        return out
    fixed = cfg.get("fixed_readings") or {}
    # per form: evaluation 1 as a reading, also on K and U4 (lock 4.5: "T1 and T2 of both forms on U4 are printed with no verdict")
    out["forms_evaluation_1"] = {f: reading(C, radii[f][0], opponent) for f in S.FORMS}
    if plays in ("K", "U4"):
        out["T1_T2_of_the_forms"] = {}
        for f in S.FORMS:
            fb = S.form_bars(C, radii[f], n_failed_predictions=n_failed, read_t3=False)
            out["T1_T2_of_the_forms"][f] = {"T1": fb["T1"], "T2": fb["T2"], "note": "printed with no verdict (MD-2)"}
    if "rho_S2" in rows.columns:
        out["rho_S2"] = reading(C, numeric(rows["rho_S2"]), opponent)
    one = fixed.get("one_radius_from_all_development_families")
    out["one_radius_from_all_development_families"] = (dict(reading(C, np.full(C.n, float(one)), opponent), radius=float(one))
                                                       if one is not None else "not supplied (fixed_readings of the config is null)")
    lr = (fixed.get("label_rule_fitted_on_pilot_orbits") or {}).get(plays)
    if lr is not None:
        val = np.full(C.n, float(lr["intercept"]))
        for (col, how), coef in zip(lr["x"], lr["coefficients"]):
            val = val + float(coef) * S.transform(numeric(rows[col]), how)
        out["label_rule_fitted_on_pilot_orbits"] = dict(reading(C, 10.0 ** val, opponent), rule=lr)
    elif plays in ("N1", "N2", "N3"):
        out["label_rule_fitted_on_pilot_orbits"] = "not supplied (fixed_readings of the config is null)"
    n_near = int(C.n_near.sum())
    kR, kV = C.right(radii["R"][0]), C.right(radii["V"][0])
    out["paired_difference_V_minus_R"] = {"difference": (int(kV.sum()) - int(kR.sum())) / n_near if n_near else None,
                                          "orbits_where_the_forms_differ_in_pairs_right": int((kR != kV).sum())}
    # rho_p: rank correlation between what rule Q leaves of the measured and of the predicted radius
    if opponent is not None and spec is not None:
        inside = C.code == 0
        out["rho_p"] = {}
        with np.errstate(divide="ignore", invalid="ignore"):
            res_meas = np.log10(C.rho50) - np.log10(opponent["predictions"]["Q"])
        for f in S.FORMS:
            p = radii[f][0]
            ok = inside & S.has_radius(p)
            val = None
            if ok.sum() >= 12:
                fake = S.Curves(ladder, C.share)          # the same orbits; rule Q is fitted on log10 of the predicted radius
                fake.rho50 = np.where(S.has_radius(p), p, 1.0)
                fake.code = np.where(ok, 0, 1)
                q_of_p = spec.opponent(fake, rows)["predictions"]["Q"]
                with np.errstate(divide="ignore", invalid="ignore"):
                    res_pred = np.log10(p) - np.log10(q_of_p)
                good = ok & np.isfinite(res_pred) & np.isfinite(res_meas)
                val = S.spearman(res_meas[good], res_pred[good])
            out["rho_p"][f] = val
        out["rho_p"]["note"] = ("rank correlation between log10 rho_50 minus the prediction of rule Q for it and log10 of the predicted radius "
                                "minus the prediction of rule Q fitted to the predicted radii, each without the scored orbit; no bar; "
                                "the words 'adds to the labels' are not printed")
    # intervals (PROTOCOL_ROUND3.md 7.5): orbits and cells
    iv = {"orbits": {}, "cells": {}}
    rng = np.random.default_rng([seed, 1, set_no])
    Wo = S.weights_orbits(rng, C.n, n_boot)
    lu_meas = (role == "linearly_unstable") & scored_any
    if plays == "N2" and "hierarchical" in pred.columns:
        lu_meas &= ~(numeric(pred["hierarchical"]) == 1)
    Wx = S.weights_orbits(rng, int(lu_meas.sum()), n_boot)
    boots = {"orbits": Wo}
    cc = sc.get("cell_coords") or []
    pair = next((p for p in cc if all(c in rows.columns for c in p)), None)
    if pair is not None and C.n >= MIN_CELL_ORBITS:
        cells = S.mass_cells(numeric(rows[pair[0]]), numeric(rows[pair[1]]), list(rows["orbit_id"]))
        boots["cells"] = S.weights_cells(np.random.default_rng([seed, 2, set_no, cc.index(pair)]), cells, n_boot)
        iv["cells_info"] = {"coordinates": list(pair), "cells": int(len(np.unique(cells)))}
    else:
        iv["cells_info"] = {"coordinates": list(pair) if pair else None, "cells": 0,
                            "note": "block bootstrap not computed (coordinates missing or fewer than 32 deciding scored orbits)"}
    for name, W in boots.items():
        for f in S.FORMS:
            rs = S.resampled_statistics(C, radii[f][0], W, opponent)
            iv[name][f] = {k: interval(v) for k, v in rs.items()}
        with np.errstate(divide="ignore", invalid="ignore"):
            iv[name]["paired_difference_V_minus_R"] = interval((W @ (kV - kR).astype(float)) / (W @ C.n_near.astype(float)))
        lr50 = np.where(C.code == 0, np.log10(C.rho50), 0.0)
        o = np.argsort(lr50, kind="stable")
        w = (W * (C.code == 0))[:, o]
        iv[name]["spread_s"] = interval(S.expanded_percentile(lr50[o], w, 84.0) - S.expanded_percentile(lr50[o], w, 16.0))
    if lu_meas.sum():
        z = (share[lu_meas] >= S.LEVEL).sum(axis=1).astype(float)
        iv["orbits"]["W_share"] = interval((Wx @ z) / (Wx.sum(axis=1) * share.shape[1]))
    out["intervals"] = iv
    # each form shuffled among the orbits
    rng = np.random.default_rng([seed, 3, set_no])
    out["shuffled"] = {}
    c0r = int(S.c0_cut(C.rungs, C.yes, C.near)["right"])
    for f in S.FORMS:
        p = radii[f][0]
        met = np.zeros(n_shuffles, bool)
        diff = np.zeros(n_shuffles)
        for b in range(n_shuffles):
            q = p[rng.permutation(C.n)]
            xb = S.x_and_bounds(C.rho50, C.code, q, float(ladder[0]), float(ladder[-1]))
            met[b] = S.t1_outcome(*S.t1_medians(xb)) == "met"
            diff[b] = (int(C.right(q).sum()) - c0r) / n_near if n_near else np.nan
        out["shuffled"][f] = {"share_of_shuffles_with_T1_met_in_evaluation_1": float(met.mean()),
                              "difference_to_C0_mean": float(np.nanmean(diff)), "difference_to_C0_interval": interval(diff),
                              "share_of_shuffles_with_a_difference_of_at_least_0.03": float(np.mean(diff >= S.T2_BAR))}
    out["shuffled"]["note"] = "the level of the radii is kept; only their assignment to orbits is destroyed"
    # bars without the flagged orbits
    out["without_flagged_orbits"] = {}
    for f in S.FORMS:
        flagged = np.zeros(C.n, bool)
        for name, col in FLAG_COLUMNS.items():
            c = col.replace("{X}", f)
            src = tab_scored if c in ("tail", "recrossing") else rows
            if c in src.columns:
                flagged |= numeric(src[c]) == 1
        sub = C.subset(~flagged)
        opp = spec.opponent(sub, rows[~flagged].reset_index(drop=True)) if (spec is not None and sub.n) else None
        out["without_flagged_orbits"][f] = dict(reading(sub, radii[f][0][~flagged], opp), flagged_orbits_left_out=int(flagged.sum()))
    # the stratum "the cap is the smaller radius" (4.7)
    out["cap_stratum"] = {}
    for f in S.FORMS:
        col, base = f"cap_binds_{f}", ("rho_geo" if f == "R" else "rho_res")
        if col not in rows.columns:
            continue
        binds = numeric(rows[col]) == 1
        e = {}
        for nm, m in (("cap is the smaller radius", binds), ("the others", ~binds)):
            sub = C.subset(m)
            e[nm] = reading(sub, radii[f][0][m]) if sub.n else {"n": 0}
            if sub.n:
                e[nm]["spread_s"] = S.spread_s(sub.rho50, sub.code)["s"]
        if base in rows.columns:
            e["radius without the cap, all orbits"] = reading(C, numeric(rows[base]))
        out["cap_stratum"][f] = e
    # strata of lock section 4.5
    strata = {}
    names = list((sc.get("strata") or {}).keys()) + ["turns_band", "krein_signs", "definite_carrier_R", "large_displacement_R", "large_displacement_V"]
    for si, col in enumerate(names):
        if col not in rows.columns:
            strata[col] = "the sealed predictions hold no such column"
            continue
        vals = rows[col].to_numpy()
        levels = (sc.get("strata") or {}).get(col, {}).get("levels") or sorted(set(vals))
        st = {}
        for li, lev in enumerate(levels):
            m = vals == str(lev)
            sub = C.subset(m)
            e = {"n": int(m.sum())}
            if sub.n:
                for f in S.FORMS:
                    r = reading(sub, radii[f][0][m])
                    e[f] = {k: r[k] for k in ("m_low", "m_high", "median_x_inside", "n_x", "share_right", "radius_below_inside_above")}
                    if sub.n >= 3:
                        W = S.weights_orbits(np.random.default_rng([seed, 5, set_no, si, li]), sub.n, min(N_BOOT_STRATUM, n_boot))
                        rs = S.resampled_statistics(sub, radii[f][0][m], W)
                        e[f]["m_low_interval"], e[f]["m_high_interval"] = interval(rs["m_low"]), interval(rs["m_high"])
            st[str(lev)] = e
        strata[col] = st
    out["strata"] = strata
    out["strata_note"] = ("registered expectation, hindsight from set U: where a sign-definite line carries the level (definite_carrier_R = 1), the "
                          "median x of form R is positive and larger than on the other orbits of the set; printed with intervals and no word of agreement")
    # N2: the hierarchical members, measured and in no verdict; the division by turning number
    if plays == "N2":
        hm = (role == "hierarchical_in_scope") & scored_any
        e = {"measured": int(hm.sum()), "selected": int((role == "hierarchical_in_scope").sum())}
        if hm.any():
            Ch = S.Curves(ladder, share[hm])
            for f in S.FORMS:
                e[f] = reading(Ch, numeric(pred[f"P_{f}"])[hm])
            sentences["appended_clauses"].append(T.fill(T.OWN["hierarchical_N2"], {"{k}": int(hm.sum()), "{m_R}": T.num(e["R"]["median_x_inside"], sign=True),
                                                                                    "{m_V}": T.num(e["V"]["median_x_inside"], sign=True),
                                                                                    "{i}": int((Ch.code == 0).sum())}))
        out["hierarchical_members"] = e
        col = "light_pair_turns_in_rotating_frame"
        if col in pred.columns:
            ins = ((role == "hierarchical_in_scope") | (role == "deciding")) & scored_any
            turns = numeric(pred[col])
            d = {"note": "the division by the turning number of the light pair in the rotating frame, shown beside the registered geometric "
                         "rule with no verdict (lock section 4.4): a member whose light pair revolves (turning number not 0) against one "
                         "whose light pair swings (turning number 0)"}
            for nm, m in (("light pair revolves", ins & (turns != 0) & ~np.isnan(turns)), ("light pair swings", ins & (turns == 0))):
                e2 = {"n": int(m.sum()), "of_them_hierarchical_by_the_registered_rule": int((m & (role == "hierarchical_in_scope")).sum())}
                if m.any():
                    Cm = S.Curves(ladder, share[m])
                    for f in S.FORMS:
                        e2[f] = reading(Cm, numeric(pred[f"P_{f}"])[m])
                d[nm] = e2
            out["division_by_turning_number"] = d
    return out


# ---------------------------------------------------------------------------------------------
# report
# ---------------------------------------------------------------------------------------------
def _n(v, nd=3, sign=False):
    if isinstance(v, str):
        v = unjson(v)
    return T.num(v, nd, sign)


def to_markdown(res, mark=None):
    L = []
    if mark:
        L += [mark, ""]
    L += [f"# Round 4: analysis of set {res['set']}" + (f" (plays {res['plays']})" if res["plays"] != res["set"] else ""), "",
          f"Script {res['version']}; statistics {res['stats_version']}; sentences {res['sentences_version']}. Label v2, {res['horizon_periods']:,} periods. "
          f"Every bar is read over five evaluations; a bar is decided only when all five agree. Intervals are 95 % percentile intervals "
          f"from {res['n_boot']:,} resamples (seed {res['seed']}); they decide nothing.", ""]
    L += ["## Checksums", ""]
    for k, v in (res.get("inputs") or {}).items():
        if not isinstance(v, (dict, list)):
            L.append(f"- {k}: `{v}`")
    for k, v in ((res.get("inputs") or {}).get("seal_lines") or {}).items():
        L.append(f"- seal line `{k}`: `{v}`")
    c = res["counts"]
    L += ["", "## Counts", "", f"- orbits in the table: {c['orbits_in_table']}; by role: {c['by_role']}; by group: {c['by_group']}",
          f"- deciding orbits: {c['deciding']}; scored: {c['deciding_scored']}; technical failures: {c['technical_failures']} {c['technical_failure_ids'] or ''}",
          f"- radii of the deciding scored orbits below, inside, above the ladder: {c['radius_below_ladder']}, {c['radius_inside_ladder']}, {c['radius_above_ladder']}; near pairs: {c['near_pairs']}",
          f"- orbits without a finite radius, per evaluation: form R {c['without_a_finite_radius_R']}; form V {c['without_a_finite_radius_V']}; failed predictions counted in the 5 % rule: {c['failed_predictions_counted_in_the_5_percent_rule']}",
          f"- flags (the orbit stays in every statistic): {c['flags']}",
          f"- second code: {c['second_code']['beyond_T_text']} of {c['second_code']['selected_orbits_asked']} selected orbits beyond T_text; only one code gives a radius on {c['second_code']['only_one_code_gives_a_radius']}",
          f"- library and second code differ in status (LOGBOOK.md entry 28, decision 4: the status of the library decides how the orbit is treated; the orbit is flagged and listed) on {c['second_code']['library_and_second_code_differ_in_status']['n']}: {c['second_code']['library_and_second_code_differ_in_status']['orbits']}",
          f"- spread s of log10 rho_50: {_n(res['spread']['s'], 2)} decades over {res['spread']['orbits_inside_the_ladder']} radii inside the ladder",
          f"- C0: cut {res['C0']['cut']}, {res['C0']['near_pairs_right']} of {res['C0']['near_pairs']} near pairs right"]
    if "rho50_check_against_table" in res:
        L.append(f"- rho_50 formed again from the share curves against the table: {res['rho50_check_against_table']}")
    u = res["uninformative"]
    L += ["", "## Uninformative?", "", f"- condition 1 (fewer than {u['numbers']['limit']} deciding orbits scored): {u['condition_1']} ({u['numbers']['deciding_scored']})",
          f"- condition 2 (more than 10 % technical failures): {u['condition_2']} ({u['numbers']['technical_failures']} of {u['numbers']['deciding']})",
          f"- condition 3 (evaluation 1 of T1 split), per form: {u['condition_3']}"]
    ev_names = " | ".join(str(e["n"]) for e in res["evaluations"])
    for f in S.FORMS:
        fb = (res.get("forms") or {}).get(f)
        if not fb:
            continue
        L += ["", f"## Form {f}: word \"{fb['word']}\"" + (f", {T.slot_t(fb['t3_with_the_word'])}" if fb.get("t3_with_the_word") else "") + f"; class {fb['class']}", "",
              f"| Bar | {ev_names} | Reading |", "|---|" + "---|" * 6]
        t1 = fb["T1"]
        L.append("| T1: low median of x | " + " | ".join(_n(e["m_low"], sign=True) for e in t1["evaluations"]) + f" | {t1['word']} |")
        L.append("| T1: high median of x | " + " | ".join(_n(e["m_high"], sign=True) for e in t1["evaluations"]) + " | bar: both within 0.25 of zero |")
        L.append("| T1: outcome | " + " | ".join(e["outcome"] + (" (5 % rule)" if e["five_percent_rule"] else "") for e in t1["evaluations"]) + " | |")
        t2 = fb["T2"]
        L.append("| T2: difference to C0 | " + " | ".join(_n(e["difference"], sign=True) for e in t2["evaluations"]) + f" | {t2['word']}" + (f" ({t2['reason']})" if t2["reason"] else "") + "; bar: at least +0.03 |")
        L.append("| half width of x / half width of log10 rho_50 (no verdict; the second form of T2 is not registered) | " + " | ".join(_n(e["half_width_ratio"], 2) for e in t2["evaluations"]) + " | |")
        if fb.get("T3"):
            t3 = fb["T3"]
            L.append("| T3: difference to the opponent | " + " | ".join(_n(e["difference"], sign=True) for e in t3["evaluations"]) + f" | {t3['word']}; band {t3['band']} |")
        L.append(f"\nThe cap is the smaller radius on {fb.get('cap_binds_orbits')} deciding scored orbits.")
    if res.get("opponent"):
        L += ["", f"Opponent of T3: {res['opponent']}"]
        if res["opponent"].get("rule_Q_took_rule_N_on_every_scored_orbit"):
            L += ["", "NOTE: rule Q took the prediction of rule N on every scored orbit (too few fitted orbits, or a design matrix "
                      "below full rank on every fit): the two opponents are one rule on this set."]
    w = res["W"]
    L += ["", "## Bar W", "", f"- {w['measured_orbits']} linearly unstable orbits measured, {w['left_out_orbits']} left out; {w['pairs_at_half_or_more']} of {w['pairs']} pairs at 1/2 or more; word: {w['word']}",
          f"- by bin of the largest multiplier modulus {w['bin_names']}: {w['bins']}"]
    if "C" in res:
        L += ["", "## Bar C", "", f"| | {ev_names} | Reading |", "|---|" + "---|" * 6,
              "| share of form V minus share of form R | " + " | ".join(_n(e["difference"], sign=True) for e in res["C"]["evaluations"]) + f" | {res['C']['word']}; bar: at least +0.03 |"]
    if "control" in res:
        L += ["", "## Control check", "", f"| Median x | {ev_names} | Reading |", "|---|" + "---|" * 6]
        for f in S.FORMS:
            L.append(f"| form {f} | " + " | ".join(_n(e["median_x"], sign=True) for e in res["control"][f]["evaluations"]) + f" | {res['control'][f]['word']}; bar: abs at most 0.20 |")
    nv = res.get("no_verdict") or {}
    L += ["", "## Readings with no verdict", ""]
    for k in ("forms_evaluation_1", "rho_S2", "one_radius_from_all_development_families", "label_rule_fitted_on_pilot_orbits",
              "paired_difference_V_minus_R", "rho_p", "shuffled", "without_flagged_orbits", "cap_stratum", "hierarchical_members",
              "division_by_turning_number"):
        if k in nv:
            L.append(f"- {k}: `{json.dumps(jsonable(nv[k]))}`")
    if "intervals" in nv:
        L.append(f"- intervals, orbits resampled: `{json.dumps(jsonable(nv['intervals']['orbits']))}`")
        L.append(f"- intervals, cells resampled ({nv['intervals']['cells_info']}): `{json.dumps(jsonable(nv['intervals']['cells']))}`")
    if "strata" in nv:
        L += ["", "### Strata (reported, never deciding)", ""]
        for col, st in nv["strata"].items():
            L.append(f"- {col}: `{json.dumps(jsonable(st))}`")
    if res.get("absent_clauses"):
        L += ["", "## Clauses not printed because their figure is not supplied", ""] + [f"- {a}" for a in res["absent_clauses"]]
    s = res["sentences"]
    L += ["", "## Sentences", ""]
    for k in ("set", "C", "K"):
        if s.get(k):
            L += [s[k], ""]
    if s.get("every_set"):
        L += [s["every_set"], ""]
    for k in ("W", "W_bins"):
        if s.get(k):
            L += [s[k], ""]
    for a in s.get("appended_clauses") or []:
        L += [a, ""]
    return "\n".join(L) + "\n"


def write_report(res, out_dir, what=None):
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    obj = jsonable(res)
    if what:
        obj = {"what_this_is": what, **obj}
    fj = out_dir / f"r4_analysis_{res['set']}.json"
    fm = out_dir / f"r4_analysis_{res['set']}.md"
    fj.write_text(json.dumps(obj, indent=1) + "\n")
    fm.write_text(to_markdown(obj, mark=what))
    return fj, fm


def last_line(res):
    plays = res["plays"]
    if plays in ("N1", "N2", "N3"):
        w = {f: res["forms"][f]["word"] + (f", {T.slot_t(res['forms'][f]['t3_with_the_word'])}" if res["forms"][f].get("t3_with_the_word") else "") for f in S.FORMS}
    elif plays == "K":
        w = {f: "control " + ("uninformative" if res["control"][f]["word"] == "uninformative" else T.K_WORDS[res["control"][f]["word"]]) for f in S.FORMS}
    else:
        w = {f: f"no word of a form (bar C {res['C']['word']})" for f in S.FORMS}
    return f"set {res['set']}: form R: {w['R']}; form V: {w['V']}"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Round 4: the analysis of one set.")
    ap.add_argument("--config", required=True)
    ap.add_argument("--set", required=True)
    ap.add_argument("--anchor", help="SHA-256 of seals_anchor.json (needed except for made-up tables)")
    ap.add_argument("--root", help="made-up tables only: the folder that holds <set>/")
    ap.add_argument("--boot", type=int, help="made-up tables only: number of resamples")
    a = ap.parse_args(argv)
    cfg, cfg_path = load_config(a.config)
    phase = cfg["phase"]
    if a.boot is not None and phase != "made_up_tables":
        raise SystemExit("REFUSED: --boot is allowed for made-up tables only")
    check_registered(cfg)
    if a.set not in cfg["sets"]:
        raise SystemExit(f"REFUSED: the config has no set {a.set}")
    root, freeze = resolve_root(cfg, cfg_path, a.root)
    run = root / a.set
    if (run / "not_run.json").exists():
        why = json.loads((run / "not_run.json").read_text())
        print(f"set {a.set}: not run ({why.get('why')}); nothing is analysed")
        print(f"set {a.set}: form R: not run; form V: not run")
        return 0
    anchor = check_anchor(root, a.anchor, cfg_path, freeze, phase)
    seal = check_seal(run, a.set, anchor, freeze, phase) if phase != "made_up_tables" else None
    pred = read_csv_text(run / "predictions.csv")
    table = read_csv_text(run / "orbit_table.csv")
    curves = read_csv_text(run / "share_curves.csv")
    selection = json.loads((run / "selection.json").read_text())
    if phase != "test":
        refuse_r4_ids(list(pred["orbit_id"]) + list(curves["orbit_id"].unique()), "a table")
    cmp_ = compare_with_predictions(pred, table)
    refuse_missing_simulation_entries(cfg, selection["effective_plan"], phase)
    res = analyse_set(cfg, a.set, pred, table, curves, selection, n_boot=a.boot)
    if phase == "development_rehearsal":
        mark_sentences(res["sentences"], T.rehearsal_mark(stand_ins_of(cfg, [a.set])))
    res["inputs"] = {"config": str(cfg_path), "config_sha256": sha256(cfg_path), "phase": phase,
                     "manifest_sha256": freeze.get("manifest_sha256"), "anchor_sha256": anchor["sha256"] if anchor else None,
                     "seal": seal["seal"] if seal else None,
                     "seal_lines": {k: v for k, v in (seal or {}).items() if k != "seal"},
                     "predictions_sha256": sha256(run / "predictions.csv"), "selection_sha256": sha256(run / "selection.json"),
                     "orbit_table_sha256": sha256(run / "orbit_table.csv"), "share_curves_sha256": sha256(run / "share_curves.csv"),
                     "orbit_table_against_predictions": cmp_,
                     "script_sha256": {rel.rsplit("/", 1)[1]: sha256(ROOT / rel) for rel in ANALYSIS_FILES if (ROOT / rel).exists()}}
    fj, fm = write_report(res, run / "analysis", WHAT.get(phase))
    print(f"written: {fj}")
    print(f"written: {fm}")
    chk = res.get("rho50_check_against_table")
    if chk and not chk["consistent"]:
        print(f"WARNING: rho_50 formed again from the share curves differs from the table: {chk}")
    print(last_line(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
