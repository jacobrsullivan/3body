"""Round 4, experiment 137: the second rehearsal, on made-up outcomes.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026), written by an AI research agent (task
label `rehearsal`). Every table that this script writes is made up: no orbit stands behind any
number, and no number is a result. Not reviewed.

What it is for. The rehearsal on development stand-in sets (results/137_round4_test/
rehearsal_dev/) reaches only the branches that its five stand-ins happen to take. This script
reaches, with made-up tables, the branches that it does not:

    a set not run (the gate failed)            case A
    a set cut to 48 (cut 5; cuts 1 to 4 too)   case A
    the one-set mark ("on one family only")    case A
    a set uninformative (condition 1)          case B
    a narrow set (order could not be tested)   case B
    a form that abstains on more than 5 %      case B
    a bar not decided within tolerance         case B (T1 of a form; the control check of K; bar C)
    library and second code differ in status   case B (flagged and listed; LOGBOOK.md entry 28, decision 4)
    cuts 1 and 3 after the main runs           case C
    T3 words withdrawn (PL-62)                 case C
    an H1 median that rests on bounds (PL-61)  case C ("at most"; bounded on neither side)
    the sentence that follows H2 under cut 3   case A (added after the reviews of 27 December 2026)
    the text "Every set: ..." of lock 4.3      case A (the same)
    a family left out of the horizon part,
    named while the other enters               case B (the same)

How the two halves meet in it. The tables of a set are made up by the builders of
test_r4_analysis.py. The pieces that the run stages hand to the analysis are written by the
functions of the run stages themselves, so that the formats are those of a run and not those
of a test: `effective_plan` of every selection.json is r4_lib.effective_plan(config);
cost_after_main.json is r4_run.cost_after_main(...) on made-up CPU seconds; the text of
not_run.json is r4_lib.NOT_RUN_TEXT. The analysis and the conclusion are then run through
their command lines, as stage `analyse` and stage `conclude` of r4_run.py call them.

It opens no list, label file or pilot file of a round-4 family, computes on no orbit, and
writes only under results/137_round4_test/rehearsal_dev/made_up_outcomes/. Every file there
carries the words "made-up tables; no orbit was measured".

Run from the campaign folder (about half a minute, one process):

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/137_round4_test/rehearse_made_up.py

The script stops with an error when a branch of the list above was not reached.
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
# The analysis modules are imported first: experiments/132_round4_rule/ holds a module named
# r4_stats as well, and r4_lib puts that folder on the import path.
import r4_analyse as A  # noqa: E402
import test_r4_analysis as M  # noqa: E402  (the builders of made-up tables)
import r4_lib as RL  # noqa: E402  (the run stages: the plan in force, the text of a set that is not run)
import r4_run as RUN  # noqa: E402  (the run stages: the second decision point)

WHAT = M.WHAT
BASE = A.REHEARSAL_ROOT / "made_up_outcomes"
CRITERION = "criterion d: 11 of 768, fails from 8"


def cost_file(cfg, main_hours, plan_hours_per_orbit, n_plan):
    """cost_after_main.json as stage `cost` writes it, from made-up CPU hours: main_hours per set
    that is played; plan_hours_per_orbit: the made-up cost of the main runs on the planned rungs
    of one orbit of a horizon list, in CPU hours; n_plan: orbits in each plan file."""
    plan = RL.effective_plan(cfg)
    plans = {p: [(rank, plan_hours_per_orbit[p] * 3600.0) for rank in range(n_plan[p])] for p in ("N1", "N2", "N3")}
    return RUN.cost_after_main(cfg, plan, {p: h * 3600.0 for p, h in main_hours.items()}, plans)


CASES = {
    # the gate of N1 not met; all five cuts made before the freeze (U4 not run, N3 at 48, lists of 16)
    "case_A_gate_not_met_five_cuts_one_set_mark": dict(
        cfg=dict(gate=False, criterion=CRITERION, cuts=(1, 2, 3, 4, 5)),
        sets={"N2": dict(family="hidden", R=M.perfect, n_hier=12),
              "N3": dict(family="smooth", R=M.perfect, n=48, quota=48, n_unstable=16),
              "K": dict(R=M.offset(0.02), n=32)},
        not_run={"N1": "gate", "U4": "cut 2"},
        horizon={"N2": dict(n_orbits=16, lose=6), "N3": dict(n_orbits=16, lose=6)}),
    # N3 uninformative; N1 narrow; on N2 form R abstains on 4 of 64 orbits and T1 of form V is not decided;
    # the control check of form R and bar C are not decided
    "case_B_uninformative_narrow_abstention_not_decided": dict(
        sets={"N1": dict(family="narrow", R=M.perfect),
              "N2": dict(family="smooth", R=M.abstain(4), V=M.offset(0.248), n_hier=12),
              "N3": dict(family="smooth", R=M.perfect, incomplete=30, n_unstable=16),
              "K": dict(R=M.offset(0.198), V=M.offset(0.02), n=32),
              "U4": dict(family="hidden", R=M.constant, V=M.perfect, second={"R": M.perfect, "V": M.perfect}, n=32)},
        # 7 of the 24 horizon orbits of N3 lack a long run: 4 x 17 < 3 x 24, condition (a); N2 enters
        horizon={"N2": dict(lose=1), "N3": dict(lose=1, incomplete=7), "N1": dict(n_orbits=8, final=8000, horizons=(2000, 4000, 8000), lose=2)}),
    # cuts 1 and 3 at the second decision point; T3 words withdrawn; radii that leave their planned rungs
    "case_C_cuts_after_the_main_runs_withdrawn_words_bounds": dict(
        cfg=dict(withdrawn=True),
        sets={"N1": dict(family="smooth", R=M.perfect), "N2": dict(family="smooth", R=M.perfect, n_hier=12),
              "N3": dict(family="smooth", R=M.perfect, n_unstable=16), "K": dict(R=M.offset(0.02), n=32),
              "U4": dict(family="hidden", R=M.constant, V=M.perfect, n=32)},
        horizon={"N2": dict(n_orbits=24, lose=6, below=13), "N3": dict(n_orbits=24, lose=6, below=8, above=8),
                 "N1": dict(n_orbits=8, final=8000, horizons=(2000, 4000, 8000), lose=2)},
        # made-up CPU hours, chosen so that the projection is above the ceiling of 240 CPU hours (LOGBOOK.md entry 28,
        # decision 1) before any cut and after cut 1, and below it after cut 3
        cost=dict(main_hours={"N1": 80.0, "N2": 27.0, "N3": 26.0, "K": 3.0, "U4": 6.5},
                  plan_hours_per_orbit={"N1": 0.60, "N2": 0.090, "N3": 0.090}, n_plan={"N1": 8, "N2": 24, "N3": 24})),
}


def run_case(case, spec, base):
    root = base / case
    cfg = M.made_up_config(n_boot=2000, n_shuffles=500, **spec.get("cfg", {}))
    inside = ROOT.resolve() in root.resolve().parents
    cfg["out_root"] = str(root.relative_to(ROOT)) if inside else str(root)      # a folder outside the campaign folder: its full path
    plan = RL.effective_plan(cfg)                       # the plan in force as the run stages derive it from the config
    not_run = spec.get("not_run") or {}
    for name, ps in plan["sets"].items():               # the made-up case and the plan must agree on what is run
        assert ps["run"] == (name not in not_run), (case, name)
        assert not ps["run"] and ps["why_not_run"] == not_run[name] or ps["run"], (case, name)
    sets = {}
    for name, kw in spec["sets"].items():
        pred, table, curves, sel = M.build_set(name, **kw)
        assert sel["effective_plan"]["sets"][name]["quota"]["deciding"] == plan["sets"][name]["quota"]["deciding"], (case, name)
        sel["effective_plan"] = plan                     # in the format of r4_lib.effective_plan, not in that of the test builders
        sel["horizon_list"] = sel["horizon_list"][:plan["sets"][name]["horizon_first_n"]]
        sets[name] = (pred, table, curves, sel)
    cost = None
    if spec.get("cost"):
        cost = cost_file(cfg, **spec["cost"])
        cost["written"] = "made up"
    cfg_path = M.write_run(root, cfg, sets, horizon=spec.get("horizon"), not_run=not_run, cost=cost)
    for name, why in not_run.items():                    # the text that the run stages write for such a set
        f = root / name / "not_run.json"
        f.write_text(json.dumps({"what_this_is": WHAT, "set": name, "why": why, "text": RL.NOT_RUN_TEXT[why]}, indent=1) + "\n")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    env.pop("RFI_UNSEAL_LOCKBOX", None)
    lines = []
    for name in cfg["order_of_sets"]:
        r = subprocess.run([sys.executable, "-B", str(HERE / "r4_analyse.py"), "--config", str(cfg_path), "--set", name],
                           env=env, capture_output=True, text=True, cwd=str(ROOT))
        assert r.returncode == 0, (case, name, r.stdout[-400:], r.stderr[-1200:])
        lines.append(r.stdout.strip().splitlines()[-1])
    r = subprocess.run([sys.executable, "-B", str(HERE / "r4_conclude.py"), "--config", str(cfg_path)],
                       env=env, capture_output=True, text=True, cwd=str(ROOT))
    assert r.returncode == 0, (case, r.stdout[-400:], r.stderr[-1200:])
    lines.append(r.stdout.strip().splitlines()[-1])
    (root / "LAST_LINES.txt").write_text(WHAT + "\n" + "\n".join(lines) + "\n")
    con = json.loads((root / "r4_conclusion.json").read_text())
    an = {}
    for name in cfg["order_of_sets"]:
        f = root / name / "analysis" / f"r4_analysis_{name}.json"
        if f.exists():
            an[name] = json.loads(f.read_text())
    return con, an, lines, cost


def need(branches, key, ok, text):
    """Record one branch: it must have been reached, and the sentence that shows it is kept."""
    if not ok:
        raise SystemExit(f"BRANCH NOT REACHED: {key}: {text!r}")
    branches.append((key, text))


def main(base=None):
    """base: the folder to write to; the default is the folder of the record. A test hands in a
    temporary folder outside the campaign folder."""
    base = pathlib.Path(base) if base is not None else BASE
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True)
    out = {}
    for case, spec in CASES.items():
        out[case] = run_case(case, spec, base)
        print(case)
        for ln in out[case][2]:
            print("   ", ln)
    br = []

    # ---- case A ------------------------------------------------------------------------------
    con, an, _, _ = out["case_A_gate_not_met_five_cuts_one_set_mark"]
    s = con["patterns"]["R"]["sentence"]
    need(br, "A1 a set not run: the gate failed (pattern F names the criterion)",
         con["sets"]["N1"]["run"] is False and con["patterns"]["R"]["letter"] == "F"
         and f"Set N1 was not run because the criteria of the horseshoe gate were not met ({CRITERION})" in s, s)
    s = con["combination"]["sentence"]
    need(br, "A2 the one-set mark",
         con["mark"]["R"]["reached"] and con["mark"]["V"]["reached"] and con["named_rule"] == "V"
         and "reached the registered mark for transfer on N2, on one family only." in s, s)
    u = an["N3"]["uninformative"]
    need(br, "A3 a set cut to 48 (cut 5): 48 deciding orbits, the limit of condition 1 is 30",
         an["N3"]["counts"]["deciding"] == 48 and u["numbers"] == {"deciding_scored": 48, "limit": 30, "deciding": 48, "technical_failures": 0}
         and not u["condition_1"] and an["N3"]["forms"]["R"]["class"] == "O+", json.dumps(u["numbers"]))
    cuts = [c["sentence"] for c in con["cuts"]]
    need(br, "A4 the five cut sentences, all before the freeze",
         len(cuts) == 5 and all(f"cut {i + 1} of the registered order of cuts was applied before the freeze" in c for i, c in enumerate(cuts))
         and all(c.endswith("against the ceiling of 240.") for c in cuts), " | ".join(cuts))
    need(br, "A5 control U4 not run (cut 2): no bar C", con["C"] == {"set": "U4", "word": "not run", "why": "cut 2"}, json.dumps(con["C"]))
    h = con["horizon"]
    need(br, "A6 the horizon lists of N2 and N3 hold 16 orbits (cut 3); no list of N1 (cut 1; the gate)",
         h["conditions"]["N2"]["planned"] == 16 and h["conditions"]["N3"]["planned"] == 16 and h["N1"]["read"] is False,
         json.dumps({p: h["conditions"][p].get("planned") for p in ("N1", "N2", "N3")}))
    need(br, "A7 with cut 3 the sentence that 'not decided' was the likely word follows the H2 sentence (lock section 10)",
         h["H2"]["cut_3_applied"] is True and h["sentences"][h["sentences"].index(h["H2"]["sentence"]) + 1] == A.T.OWN["H2_cut_3"],
         h["H2"]["sentence"] + " " + h["H2"]["sentence_of_cut_3"])
    md = (base / "case_A_gate_not_met_five_cuts_one_set_mark" / "r4_conclusion.md").read_text()
    need(br, "A8 the text 'Every set: ...' of lock section 4.3 is printed once in the conclusion and with every set",
         md.count(A.T.EVERY_SET_SENTENCE) == 1 and con["every_set_sentence"] == A.T.EVERY_SET_SENTENCE
         and all(an[n]["sentences"]["every_set"] == A.T.EVERY_SET_SENTENCE for n in an), con["every_set_sentence"])

    # ---- case B ------------------------------------------------------------------------------
    con, an, _, _ = out["case_B_uninformative_narrow_abstention_not_decided"]
    s = con["sentences_of_the_sets"]["N3"]
    need(br, "B1 a set uninformative (condition 1)", s.startswith("Set N3 is uninformative (fewer than 40 deciding orbits were scored: 34)"), s)
    s = con["sentences_of_the_sets"]["N1"]
    need(br, "B2 a narrow set: order could not be tested",
         an["N1"]["forms"]["R"]["class"] == "O?" and "fewer than 0.5, and no order bar is registered for such a set: order could not be tested" in s, s)
    s = con["sentences_of_the_sets"]["N2"]
    need(br, "B3 a form that abstains on more than 5 % of a set (form R, 4 of 64)",
         an["N2"]["forms"]["R"]["class"] == "X"
         and "counts as not having the registered size: the form gave no radius for 4 of 64 deciding orbits" in s, s)
    need(br, "B4 a bar not decided within tolerance: T1 of form V on N2",
         an["N2"]["forms"]["V"]["word"] == "size not decided" and "has no decided size bar (median x" in s and "no level is given" in s, s)
    s = con["K"]["sentence"]
    need(br, "B5 a bar not decided within tolerance: the control check of form R",
         "control not decided within the recomputation tolerance for form R, as expected for form V" in s, s)
    s = con["sentences_of_the_sets"]["N1"]
    need(br, "B6 the clause that the undecided control check adds to the set sentences of form R",
         "the control set of the same run gave no decided reading for this form" in s, s)
    s = con["C"]["sentence"]
    need(br, "B7 a bar not decided within tolerance: bar C", s.endswith("bar C not decided within the recomputation tolerance."), s)
    d = an["N2"]["counts"]["second_code"]["library_and_second_code_differ_in_status"]
    need(br, "B9 orbits on which library and second code differ in status are flagged and listed (entry 28, decision 4)",
         d["n"] == 8 and {o["library"] for o in d["orbits"]} == {"abstain"} and {o["second_code"] for o in d["orbits"]} == {"radius"},
         f"{d['n']} selected orbits (4 deciding, 4 hierarchical in scope): " + ", ".join(o["orbit_id"] for o in d["orbits"]))
    h = con["horizon"]
    need(br, "B10 a family left out of the horizon part is named in a sentence while the other enters (lock section 7)",
         h["families_entering"] == ["N2"] and h["left_out"] == {"N3": ["a"]}
         and h.get("left_out_sentence") == "Horizon: left out of H1 to H4 by the registered conditions: set N3: condition a."
         and h["left_out_sentence"] in h["sentences"], str(h.get("left_out_sentence")))
    need(br, "B8 the patterns of a mixed outcome: form R pattern E, form V pattern F without the mark",
         con["patterns"]["R"]["letter"] == "E" and con["patterns"]["V"]["letter"] == "F" and not con["mark"]["V"]["reached"]
         and con["named_rule"] in (None, "none"), con["patterns"]["R"]["sentence"] + " || " + con["patterns"]["V"]["sentence"])

    # ---- case C ------------------------------------------------------------------------------
    con, an, _, cost = out["case_C_cuts_after_the_main_runs_withdrawn_words_bounds"]
    steps = cost["steps"]
    cuts = [c["sentence"] for c in con["cuts"]]
    need(br, "C1 cuts 1 and 3 at the second decision point, each with the projection at which it was applied",
         cost["cuts_applied_after_the_main_runs"] == [1, 3] and len(cuts) == 2
         and f"cut 1 of the registered order of cuts was applied after the main runs, at a projected cost of {steps[0]['terms']['projection']:.1f} CPU hours" in cuts[0]
         and f"cut 3 of the registered order of cuts was applied after the main runs, at a projected cost of {steps[1]['terms']['projection']:.1f} CPU hours" in cuts[1]
         and all(c.endswith("against the ceiling of 240.") for c in cuts) and cost["ceiling_cpu_hours"] == 240.0
         and steps[0]["terms"]["projection"] > 240 and steps[1]["terms"]["projection"] > 240 >= steps[2]["terms"]["projection"],
         " | ".join(cuts))
    h = con["horizon"]
    need(br, "C2 after cut 3 the horizon part reads the earliest 16 orbits of N2 and of N3; after cut 1 no reading of N1",
         h["conditions"]["N2"]["planned"] == 16 and h["conditions"]["N3"]["planned"] == 16 and h["H1"]["n"] == 32 and h["N1"]["read"] is False,
         json.dumps({p: h["conditions"][p].get("planned") for p in ("N1", "N2", "N3")}))
    s = h["H1"]["sentence"]
    need(br, "C3 H1 with bounds: a median that is only an upper bound reads 'beyond' (PL-61)",
         h["H1"]["M_words"] == "at most" and h["H1"]["met"] is False and "The median change was at most " in s
         and "beyond the registered limit of 0.05 dex" in s, s)
    need(br, "C4 a median that the bounds limit on neither side (PL-61), in the median per set",
         h["H1"]["per_set"]["N3"]["M_words"] == "neither side" and " dex, which the orbits entered as bounds limit on neither side (16 orbits)" in s, s)
    s = con["sentences_of_the_sets"]["N1"]
    need(br, "C5 T3 words withdrawn (PL-62): the word is 'size and order', the fragment gives the difference",
         an["N1"]["forms"]["R"]["word"] == "size and order" and an["N1"]["forms"]["R"]["T3"]["word"] == "not read"
         and "the words 'ahead', 'level' and 'behind' are not read on this set, because no registered band met the rule of simulation S3" in s, s)
    s = con["patterns"]["R"]["sentence"]
    need(br, "C6 pattern A with the slot 'not read'", con["patterns"]["R"]["letter"] == "A" and "it was not read on set N1 and not read on set N2" in s, s)

    # ---- the record ---------------------------------------------------------------------------
    lines = [WHAT, "", "# The second rehearsal of the round-4 pipeline: made-up outcomes", "",
             "Written by `experiments/137_round4_test/rehearse_made_up.py`. Every table in this folder was made up by that script and by the "
             "builders of `test_r4_analysis.py`; no orbit stands behind any number, and no number here is a result. The plan in force of every "
             "`selection.json`, the cost file of case C and the text of every `not_run.json` were written by the functions of the run stages "
             "(`r4_lib.effective_plan`, `r4_run.cost_after_main`, `r4_lib.NOT_RUN_TEXT`); the analysis and the conclusion were run through "
             "their command lines.", "", "## Last lines of the two scripts", ""]
    for case in CASES:
        lines.append(f"`{case}`")
        lines.append("")
        lines += [f"- {ln}" for ln in out[case][2]]
        lines.append("")
    lines += ["## Branches reached, each with the text that shows it", ""]
    for key, text in br:
        lines += [f"**{key}.** {text}", ""]
    (base / "README.md").write_text("\n".join(lines))
    (base / "BRANCHES.json").write_text(json.dumps({"what_this_is": WHAT, "branches": [{"branch": k, "text": t} for k, t in br]}, indent=1) + "\n")
    print(f"{len(br)} branches reached; record under {base}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
