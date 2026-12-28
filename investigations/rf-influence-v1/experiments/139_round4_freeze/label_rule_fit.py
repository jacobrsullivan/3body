"""Round 4, experiment 139: the fixed reading "label rule fitted on pilot orbits" for the sets
N2 and N3 (lock section 5, 4.6; LOGBOOK.md entry 33, decision 7).

STATUS ON 27 DECEMBER 2026: before the round-4 freeze. This is the one computation on pilot
outcomes that the lock registers beside the ladder rule. It is a reading with no verdict.

    .env/bin/python -B experiments/139_round4_freeze/label_rule_fit.py              (the fit)
    .env/bin/python -B experiments/139_round4_freeze/label_rule_fit.py --out PATH   (the same, written to PATH)
    .env/bin/python -B experiments/139_round4_freeze/label_rule_fit.py --selftest   (made-up numbers only)

What the fit is, as entry 33, decision 7, fixed it before the fit by a rule that reads no pilot
radius. For each of N2 and N3:

    orbits  the 16 in-scope pilot orbits of the family that entered the ladder rule (N2: the two
            hierarchical pilot orbits did not enter it). Every one must have a measured radius
            inside the pilot ladder (code 0).
    y       log10 of rho_50. rho_50 is the measured radius of an orbit as the ladder script
            `experiments/133_round4_pilot/p4_ladder.py` stored it in `ladder_result.json`: the
            distance at which the share of neighbours that are regular over 2,000 periods falls
            through one half.
    x       the three labels that rule N of lock section 5 (4.4) takes for the family, with the
            transforms rule N gives them, read from
            `experiments/137_round4_test/config_round4.json`, `sets.<S>.t3.rule_N.x`. The labels
            of a pilot orbit are the entries of the "given" block of its record in
            `results/131_round4_families/lists/<S>_pilot_records.json`, under the keys that
            `sets.<S>.labels` of the config names. The transforms are the four of
            `r4_stats.transform` of experiment 137 (id, log10, abs, sign).
    fit     ordinary least squares with an intercept: `numpy.linalg.lstsq` on the design
            [1, x1, x2, x3], rows in the order of the sorted orbit ids. No standardisation, no
            weights, no selection of orbits or of terms.

What this script stores and prints, per family: the list x, the intercept, the three
coefficients, the number of orbits, the ids of the orbits that entered; and for the file: the
SHA-256 of every pilot file and list file read, the SHA-256 of this script, and one line that
says what the file is. Nothing else. It stores and prints no fitted value, no residual, no
measure of fit, no standard error and no pilot radius, it draws no plot, and it evaluates the
rule on no orbit. `numpy.linalg.lstsq` returns the sum of the squared residuals beside the
solution; this script takes the solution and the rank and discards the rest unread.

The script refuses, and writes nothing, if: the config gives another x than entry 33 expects;
a file read has another SHA-256 than the registered one; fewer or more than 16 orbits enter for a
family; the orbits of the ladder file are not the 16 that the pilot selection names as deciding;
a radius code is not 0; a radius is not a positive finite number; a label is missing or its
transform is not finite; the design matrix has a rank below 4; the output file exists with
another content.

The set N1 has no rule: the horseshoe gate is not met and set N1 is not run (LOGBOOK.md entry 30).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCRIPT_REL = "experiments/139_round4_freeze/label_rule_fit.py"
OUT_REL = "results/139_round4_freeze/label_rule.json"
CONFIG_REL = "experiments/137_round4_test/config_round4.json"
LADDER_REL = "results/133_round4_pilot/pilot/ladder_result.json"
SELECTION_REL = "results/131_round4_families/pilot_selection.json"
RECORDS_REL = {"N2": "results/131_round4_families/lists/N2_pilot_records.json",
               "N3": "results/131_round4_families/lists/N3_pilot_records.json"}
FAMILIES = ("N2", "N3")
N_ORBITS = 16

# What entry 33, decision 7, expects of `sets.<S>.t3.rule_N.x` of the config (lock section 5, 4.4).
EXPECTED_X = {"N2": [["m_in", "log10"], ["m_out", "log10"], ["eps_in", "id"]],
              "N3": [["m_in", "log10"], ["m_out", "log10"], ["eps_in", "id"]]}

# The registered SHA-256 of every pilot file and list file read: `ladder_result.json` as LOGBOOK.md
# entry 31 gives it; the three files of experiment 131 as `PREPILOT_LOCK_ROUND4.sha256` and
# `results/131_round4_families/LISTS_SHA256.txt` give them.
REGISTERED_SHA256 = {
    LADDER_REL: "19187c76ad20de42ad5b93f4fdf57f2d6b06d4f159562c2df3c5fa26cd59facb",
    RECORDS_REL["N2"]: "8f43f9f8b176b4a57c303ed963a81148736abbbce701cff6347c798b104f944f",
    RECORDS_REL["N3"]: "0e0a953149f7f89261d1980c7661ad5ee140179b121c9211be074036cb9d3a57",
    SELECTION_REL: "8994954fc3edd4f94ebd6748e71cce9361f161671f012299edbfe8abb69dac17",
}

WHAT_THIS_IS = (
    "A label rule fitted on pilot orbits (lock section 5, 4.6; LOGBOOK.md entry 33, decision 7), for each of the sets N2 and N3: "
    "log10 of the radius, linear in the transformed labels that rule N takes for the family. It was fitted by ordinary least "
    "squares with an intercept (numpy.linalg.lstsq on the design [1, x1, x2, x3], rows in the order of the ids listed) to log10 "
    "of rho_50, the measured radius at which the share of neighbours that are regular over 2,000 periods falls through one half, "
    "on the 16 in-scope pilot orbits of the family that entered the ladder rule. It is a reading with no verdict. It was fitted "
    "once, with the pilot radii in view. When this file was written, it had been evaluated on no test orbit and on no other orbit. This file holds the "
    "intercept and the three coefficients per family and no fitted value, no residual and no measure of fit. Set N1 has no rule: "
    "it is not run."
)


class Refused(Exception):
    """A condition of entry 33, decision 7, does not hold. Nothing is written."""


def sha256_of(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def transform(values, how):
    """The four transforms of `r4_stats.transform` of experiment 137: id, log10, abs, sign."""
    v = np.asarray(values, float)
    if how == "id":
        return v
    if how == "log10":
        return np.log10(v)
    if how == "abs":
        return np.abs(v)
    if how == "sign":
        return np.sign(v)
    raise Refused(f"unknown transform {how!r}")


def fit_family(family, x, ids, rho_50, codes, labels):
    """The fit of one family. x: [[column, transform], ...]; ids, rho_50, codes: one entry per
    orbit that entered the ladder rule; labels: {id: {column: value}}. Returns the rule in the
    layout that the config asks for, {"x", "intercept", "coefficients"}, and the sorted ids.
    Forms no fitted value and no residual."""
    ids = [str(i) for i in ids]
    if len(ids) != N_ORBITS or len(rho_50) != len(ids) or len(codes) != len(ids):
        raise Refused(f"{family}: {len(ids)} orbits enter; the fit is fixed for exactly {N_ORBITS}")
    if len(set(ids)) != len(ids):
        raise Refused(f"{family}: an orbit id stands twice")
    if len(x) != 3 or any(len(p) != 2 for p in x):
        raise Refused(f"{family}: x must be three pairs [column, transform]")
    order = sorted(range(len(ids)), key=lambda i: ids[i])
    y = np.empty(N_ORBITS)
    A = np.ones((N_ORBITS, 1 + len(x)))
    with np.errstate(all="ignore"):
        for row, i in enumerate(order):
            oid = ids[i]
            if isinstance(codes[i], bool) or codes[i] != 0:
                raise Refused(f"{family}: the radius code of {oid} is not 0")
            r = rho_50[i]
            if isinstance(r, bool) or not isinstance(r, (int, float)) or not math.isfinite(r) or r <= 0.0:
                raise Refused(f"{family}: the radius of {oid} is not a positive finite number")
            y[row] = math.log10(float(r))
            lab = labels.get(oid)
            if lab is None:
                raise Refused(f"{family}: no labels for {oid}")
            for col, (name, how) in enumerate(x, start=1):
                v = lab.get(name)
                if v is None or isinstance(v, (bool, str)) or not isinstance(v, (int, float)) or not math.isfinite(v):
                    raise Refused(f"{family}: the label {name} of {oid} is missing or not a finite number")
                t = float(transform([float(v)], how)[0])
                if not math.isfinite(t):
                    raise Refused(f"{family}: the transform {how} of the label {name} of {oid} is not finite")
                A[row, col] = t
    if int(np.linalg.matrix_rank(A)) < A.shape[1]:
        raise Refused(f"{family}: the design matrix has a rank below {A.shape[1]}")
    solution, _unread, rank, _unread2 = np.linalg.lstsq(A, y, rcond=None)
    del _unread, _unread2
    if int(rank) < A.shape[1]:
        raise Refused(f"{family}: numpy.linalg.lstsq reports a rank below {A.shape[1]}")
    if not all(math.isfinite(float(c)) for c in solution):
        raise Refused(f"{family}: a coefficient is not finite")
    rule = {"x": [[str(n), str(h)] for n, h in x],
            "intercept": float(solution[0]),
            "coefficients": [float(c) for c in solution[1:]]}
    return rule, [ids[i] for i in order]


def read_checked(rel):
    """The JSON content of a registered file and its SHA-256; refuses another checksum."""
    path = ROOT / rel
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != REGISTERED_SHA256[rel]:
        raise Refused(f"{rel}: the SHA-256 is not the registered one")
    return json.loads(path.read_text()), got


def build():
    """The content of the output file, as text."""
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        raise Refused("RFI_UNSEAL_LOCKBOX is set")
    cfg = json.loads((ROOT / CONFIG_REL).read_text())
    inputs = {}
    ladder, inputs[LADDER_REL] = read_checked(LADDER_REL)
    selection, sel_sha = read_checked(SELECTION_REL)
    by_family = {f.get("family"): f for f in ladder["families"]}
    rules, entered = {"N1": None}, {}
    for S in FAMILIES:
        sc = cfg["sets"][S]
        x = sc["t3"]["rule_N"]["x"]
        if x != EXPECTED_X[S]:
            raise Refused(f"{S}: sets.{S}.t3.rule_N.x of the config is {x!r}; entry 33, decision 7, expects {EXPECTED_X[S]!r}")
        key_of = dict(zip(sc["labels"]["columns"], sc["labels"]["given_keys"]))
        for name, _how in x:
            if name not in key_of:
                raise Refused(f"{S}: the column {name} is not among sets.{S}.labels.columns of the config")
        fam = by_family.get(S)
        if fam is None or not isinstance(fam.get("radii"), list):
            raise Refused(f"{S}: the ladder file holds no radii for this family")
        rows = fam["radii"]
        if fam.get("orbits_that_enter_the_rule") != N_ORBITS or len(rows) != N_ORBITS:
            raise Refused(f"{S}: the ladder file does not hold exactly {N_ORBITS} orbits that entered the ladder rule")
        ids = [str(r["id"]) for r in rows]
        sel = selection["sets"][S]
        deciding = [str(i) for i in sel["deciding_orbits_taken_in_walk_order"]]
        taken = sel["taken"]
        if sorted(ids) != sorted(deciding) or sorted(ids) != sorted(str(i) for i in taken["plain"] + taken["edge"]):
            raise Refused(f"{S}: the orbits of the ladder file are not the deciding orbits of the pilot selection")
        others = [str(i) for k, v in taken.items() if k not in ("plain", "edge") for i in v]
        if set(ids) & set(others):
            raise Refused(f"{S}: an orbit of the ladder file is hierarchical or linearly unstable by the pilot selection")
        records, inputs[RECORDS_REL[S]] = read_checked(RECORDS_REL[S])
        given = {}
        for rec in records["records"]:
            rid = str(rec.get("id"))
            if rid in ids:
                if rid in given:
                    raise Refused(f"{S}: the record of {rid} stands twice in the pilot list")
                given[rid] = rec.get("given") or {}
        labels = {rid: {name: g.get(key_of[name]) for name, _how in x} for rid, g in given.items()}
        rule, order = fit_family(S, x, ids, [r["rho_50"] for r in rows], [r["code"] for r in rows], labels)
        rules[S] = rule
        entered[S] = {"n_orbits": len(order), "ids": order}
    inputs[SELECTION_REL] = sel_sha
    doc = {
        "what_this_is": WHAT_THIS_IS,
        "script": SCRIPT_REL,
        "script_sha256": sha256_of(Path(__file__).resolve()),
        "sha256_of_the_files_read": inputs,
        "orbits_that_entered": entered,
        "label_rule_fitted_on_pilot_orbits": rules,
    }
    return json.dumps(doc, indent=1, ensure_ascii=True, allow_nan=False) + "\n"


def selftest():
    """Made-up numbers with a known answer; reads no pilot file and no list file, writes nothing."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("r4_stats_of_137_for_selftest", ROOT / "experiments/137_round4_test/r4_stats.py")
    r4s = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(r4s)
    made_up = np.array([0.5, 2.0, 3.25, 10.0, 1e-4])
    with np.errstate(all="ignore"):
        for how in ("id", "log10", "abs", "sign"):
            assert np.array_equal(transform(made_up, how), r4s.transform(made_up, how)), how
            assert np.array_equal(transform(-made_up, how), r4s.transform(-made_up, how), equal_nan=True), how
    checks = 4
    rng = np.random.default_rng(20261227)
    x = EXPECTED_X["N2"]
    ids = [f"made-up-{i:03d}" for i in rng.permutation(N_ORBITS)]
    labels = {i: {"m_in": float(10.0 ** rng.uniform(-6, -3)), "m_out": float(10.0 ** rng.uniform(-6, -3)),
                  "eps_in": float(rng.uniform(-0.3, 0.3))} for i in ids}
    truth = (-1.25, 0.5, -0.125, 2.0)

    def radius(i):
        g = labels[i]
        return 10.0 ** (truth[0] + truth[1] * math.log10(g["m_in"]) + truth[2] * math.log10(g["m_out"]) + truth[3] * g["eps_in"])

    rho = [radius(i) for i in ids]
    rule, order = fit_family("made-up", x, ids, rho, [0] * N_ORBITS, labels)
    got = [rule["intercept"]] + rule["coefficients"]
    assert set(rule) == {"x", "intercept", "coefficients"} and rule["x"] == x and len(rule["coefficients"]) == 3
    assert max(abs(a - b) for a, b in zip(got, truth)) < 1e-10, "the known answer is not recovered"
    assert order == sorted(ids)
    checks += 3
    # the same orbits handed over in another order give the same numbers bit for bit (the rows are sorted by id)
    perm = [int(k) for k in rng.permutation(N_ORBITS)]
    rule2, _ = fit_family("made-up", x, [ids[k] for k in perm], [rho[k] for k in perm], [0] * N_ORBITS, labels)
    assert rule2 == rule
    checks += 1
    # the layout is the one that the analysis of experiment 137 reads: intercept + sum of coefficient x transform(column)
    probe = {"m_in": 3e-5, "m_out": 7e-4, "eps_in": -0.2}
    val = rule["intercept"]
    for (col, how), coef in zip(rule["x"], rule["coefficients"]):
        val += coef * float(r4s.transform([probe[col]], how)[0])
    want = truth[0] + truth[1] * math.log10(3e-5) + truth[2] * math.log10(7e-4) + truth[3] * (-0.2)
    assert abs(val - want) < 1e-10
    checks += 1

    def refuses(**change):
        a = dict(family="made-up", x=x, ids=list(ids), rho_50=list(rho), codes=[0] * N_ORBITS,
                 labels={k: dict(v) for k, v in labels.items()})
        a.update(change)
        try:
            fit_family(**a)
        except Refused:
            return True
        return False

    assert refuses(ids=ids[:-1], rho_50=rho[:-1], codes=[0] * (N_ORBITS - 1)), "15 orbits"
    more = ids + ["made-up-extra"]
    assert refuses(ids=more, rho_50=rho + [0.01], codes=[0] * (N_ORBITS + 1),
                   labels=dict(labels, **{"made-up-extra": {"m_in": 1e-4, "m_out": 1e-4, "eps_in": 0.1}})), "17 orbits"
    assert refuses(ids=ids[:-1] + [ids[0]]), "an id twice"
    assert refuses(codes=[0] * (N_ORBITS - 1) + [1]), "code +1"
    assert refuses(codes=[-1] + [0] * (N_ORBITS - 1)), "code -1"
    assert refuses(rho_50=rho[:-1] + [0.0]), "radius 0"
    assert refuses(rho_50=rho[:-1] + [float("nan")]), "radius not finite"
    assert refuses(rho_50=rho[:-1] + [None]), "radius missing"
    lab = {k: dict(v) for k, v in labels.items()}
    del lab[ids[3]]["m_out"]
    assert refuses(labels=lab), "a label missing"
    lab = {k: dict(v) for k, v in labels.items()}
    lab[ids[5]]["eps_in"] = None
    assert refuses(labels=lab), "a label null"
    lab = {k: dict(v) for k, v in labels.items()}
    del lab[ids[7]]
    assert refuses(labels=lab), "an orbit without labels"
    lab = {k: dict(v) for k, v in labels.items()}
    lab[ids[2]]["m_in"] = -1e-4
    assert refuses(labels=lab), "log10 of a negative label"
    lab = {k: dict(v, eps_in=0.25) for k, v in labels.items()}
    assert refuses(labels=lab), "rank 3: one label is the same on every orbit"
    lab = {k: dict(v, m_out=v["m_in"]) for k, v in labels.items()}
    assert refuses(labels=lab), "rank 3: two labels are equal on every orbit"
    assert refuses(x=x[:2]), "two terms"
    assert refuses(x=[["m_in", "log10"], ["m_out", "log10"], ["eps_in", "cube"]]), "an unknown transform"
    checks += 16
    print(f"selftest: {checks} checks on made-up numbers hold; no pilot file and no list file was read; nothing was written")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=str(ROOT / OUT_REL), help="output file (default: results/139_round4_freeze/label_rule.json)")
    ap.add_argument("--selftest", action="store_true", help="fit made-up numbers with a known answer; reads no pilot file")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    try:
        text = build()
        out = Path(a.out)
        if out.exists():
            if out.read_text() != text:
                raise Refused(f"{out} exists with another content; it is not overwritten")
            state = "exists with exactly this content; not written again"
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(text)
            state = "written"
    except Refused as e:
        print(f"REFUSED: {e}. Nothing was written.")
        return 2
    sys.stdout.write(text)
    print(f"{out}: {state}. SHA-256 {hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
