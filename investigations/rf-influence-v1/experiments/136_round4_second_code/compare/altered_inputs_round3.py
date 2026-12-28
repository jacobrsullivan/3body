"""Round 4, round 3 of the comparison (agent label compare-3, 27 December 2026): the library after
rule amendment 1 (r4_rule 1.1) and the second code brought to the amended text (r4second 1.2) on
altered copies of development rows and on one made-up row.

No abstention occurs on the 855 development orbits and the 24 stand-ins, so the two tables say
nothing about the undefined cases of section 4.2 of the rule text. Both codes are handed the same
row:

  library      r4_rule.predict(row.get("orb"), row.get("twist"), row.get("K"), row.get("m"))   (seed 1 and seed 2)
  second code  r4second.predict(row)             (seed 1, seed 2, its own cloud, its check on K: as its command line)

Rows 0 to 43 are the alterations of round 1 (altered_inputs.py, unchanged), rows 44 to 50 those
of round 2 (altered_inputs_round2.py, unchanged). Rows 51 and after are new in round 3:
  - entries that are not numbers (sentence A1.22 of the amended text): texts, truth values, null,
    lists and a whole number too large for a double in the place of a number; Krein signs; K; m;
  - the shapes of twist.tau (A1.4); the angles as stored (A1.3); K and m missing from the line (A1.6);
  - two cases at once (A1.19, A1.20): 1 and 2, 1 and 3, 2 and 3, 1 and 4, 2 and 4, 3 and 4,
    8 and 3, 3 and 10, 1 and 24, 2 and 24, 24 and 3, 6 and 3, 3 and 23;
  - case 10 through the whole prediction: omega_1 is replaced by n - omega_2, so that
    omega_1 + omega_2 is the whole number n exactly; exp(2 pi i omega_1) is then the complex
    conjugate of the eigenvalue of mode 2, which is an eigenvalue of the real matrix M_T, so the
    eigenvalue miss of case 4 stays small;
  - case 6 (or case 4): the stored rotation replaced by 0, on the first row of each development
    set whose stored rotation is not 0, alone and together with K = null;
  - case 8: a made-up row, the circular Lagrange solution of three masses (a relative equilibrium)
    with the angles of Routh's linear analysis as stored angles; alone and with K = null.

Both codes are imported read-only; neither file is edited. Development rows of rounds 1 to 3 and
one made-up row only. No neighbour is integrated. The altered rows are made up: no number of this
script is a prediction for an orbit.

    python -B altered_inputs_round3.py --workers 3
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import math
import multiprocessing as mp
import os
import pathlib
import sys
import time

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LIB = ROOT / "experiments" / "132_round4_rule"
CODE = ROOT / "experiments" / "136_round4_second_code" / "code"
OUT = ROOT / "results" / "136_round4_second_code" / "compare"
INP = ROOT / "results" / "136_round4_second_code" / "inputs" / "dev_prep.jsonl"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

DEV_SETS = ["A", "D", "C2", "L", "H", "U", "devA", "devD", "devC2", "devC2p", "devR2b", "devL", "devH"]
MADE_UP = "made-up circular Lagrange"
BIG = 10 ** 400                      # a whole number too large for a double

# words of an abstention of the library -> the case of section 4.2 of the amended text
REASON_CASE = [
    ("an input of the prediction is missing or not a number", "1"), ("an input of the prediction has the wrong length", "1"),
    ("a non-finite input", "1"), ("a mass, the period or a scale is not positive", "1"),
    ("a Krein sign that is not +1 or -1", "2"), ("a non-positive action unit", "2"),
    ("K and m: no agreed value", "3"), ("K or m is not a whole number", "3"),
    ("a non-finite state or flow along the orbit", "non-finite"),
    ("the stored angles are not eigenvalue angles", "4"), ("the conditions of the reduced normal space have rank below 8", "8"),
    ("a ray without a direction", "9"), ("the orbit sits on a resonance line", "10"),
    ("the cap is not defined: no shape point", "15"), ("the cap is not defined: E_perp", "16"),
]


def lib_case(reason):
    for text, case in REASON_CASE:
        if reason.startswith(text):
            return case
    return "?"


def circular_lagrange_row():
    """A made-up row (no orbit of the campaign): three masses at the corners of a triangle of side 1
    on circles about their centre of mass, one revolution; a relative equilibrium. The stored angles
    are those of Routh's linear analysis: in the rotating frame the two oscillations have the
    frequencies s with (s / n)^2 = (1 +- sqrt(1 - 27 b)) / 2, b = (m1 m2 + m1 m3 + m2 m3) / M^2 and
    n the rate of rotation; over one revolution the return map has the eigenvalues exp(+-2 pi i s / n).
    Signs, twist matrix and action unit are made up."""
    m = [0.97, 0.02, 0.01]
    M = m[0] + m[1] + m[2]
    q = [[0.0, 0.0], [1.0, 0.0], [0.5, math.sqrt(3.0) / 2.0]]
    cx = sum(mb * qb[0] for mb, qb in zip(m, q)) / M
    cy = sum(mb * qb[1] for mb, qb in zip(m, q)) / M
    q = [[qb[0] - cx, qb[1] - cy] for qb in q]
    n = math.sqrt(M)                                                   # side 1, G = 1
    v = [[-n * qb[1], n * qb[0]] for qb in q]
    T = 2.0 * math.pi / n
    ell = math.sqrt(sum(mb * (qb[0] ** 2 + qb[1] ** 2) for mb, qb in zip(m, q)) / M)
    u = math.sqrt(sum(mb * (vb[0] ** 2 + vb[1] ** 2) for mb, vb in zip(m, v)) / M)
    b = (m[0] * m[1] + m[0] * m[2] + m[1] * m[2]) / M ** 2
    root = math.sqrt(1.0 - 27.0 * b)
    s_fast, s_slow = math.sqrt((1.0 + root) / 2.0), math.sqrt((1.0 - root) / 2.0)
    return {"id": MADE_UP, "K": 1, "m": [0, 0],
            "orb": {"masses": m, "state0": [c for qb in q for c in qb] + [c for vb in v for c in vb], "period": T,
                    "relative_rotation": 0.0, "ell": ell, "u": u},
            "twist": {"omega": [1.0 - s_fast, 1.0 - s_slow], "sigma": [1, -1], "tau": [[1.0, 0.0], [0.0, 1.0]], "action_unit": 1.0,
                      "status": "ok"}}


def alterations3(rot_ids):
    """The rows that are new in round 3: (name, base id, case aimed at, function on a copy of the row)."""
    from altered_inputs_round2 import on_the_line

    def setk(path, value):
        def f(r):
            d = r
            for p in path[:-1]:
                d = d[p]
            d[path[-1]] = value
        return f

    def as_text(path):
        def f(r):
            d = r
            for p in path[:-1]:
                d = d[p]
            d[path[-1]] = repr(d[path[-1]])
        return f

    def many(*fs):
        def f(r):
            for g in fs:
                g(r)
        return f

    def omega_up(r):
        r["twist"]["omega"][0] = r["twist"]["omega"][0] + 0.001

    def same_place(r):
        r["orb"]["state0"][2:4] = r["orb"]["state0"][0:2]

    def sign_at(value):
        """Puts `value` in the place of a Krein sign: of the first sign that is +1, of sigma_1 if there is none."""
        def f(r):
            s = r["twist"]["sigma"]
            j = s.index(1) if 1 in s else 0
            s[j] = value
        return f

    def conj_line(n):
        """omega_1 = n - omega_2 as the double for which omega_1 + omega_2 = n exactly (k = (1, 1))."""
        def f(r):
            om = r["twist"]["omega"]
            c = on_the_line([n - om[1], om[1]], 0, (1, 1), n)
            assert c is not None and c + om[1] == n
            om[0] = c
        return f

    def exchange(r):
        t = r["twist"]
        tau = t["tau"]
        t["omega"] = [t["omega"][1], t["omega"][0]]
        t["sigma"] = [t["sigma"][1], t["sigma"][0]]
        t["tau"] = [[tau[1][1], tau[1][0]], [tau[0][1], tau[0][0]]]

    def flat(r):
        tau = r["twist"]["tau"]
        r["twist"]["tau"] = [tau[0][0], tau[0][1], tau[1][0], tau[1][1]]

    B, D = "devH#008", "D#000"
    A = [
        # ---- entries of section 2.1 that are not numbers (A1.22): case 1
        ("orb.period given as a text that reads as its number", B, "1", as_text(("orb", "period"))),
        ("orb.relative_rotation given as a text that reads as its number", B, "1", as_text(("orb", "relative_rotation"))),
        ("orb.relative_rotation given as the truth value false", B, "1", setk(("orb", "relative_rotation"), False)),
        ("orb.relative_rotation = null", B, "1", setk(("orb", "relative_rotation"), None)),
        ("orb.ell given as the truth value true", B, "1", setk(("orb", "ell"), True)),
        ("orb.state0[3] given as a text that reads as its number", B, "1", as_text(("orb", "state0", 3))),
        ("orb.state0[3] = null", B, "1", setk(("orb", "state0", 3), None)),
        ("orb.masses given as a list that holds the list of the three masses", B, "1", lambda r: r["orb"].__setitem__("masses", [r["orb"]["masses"]])),
        ("orb.masses given as a text of three characters", B, "1", setk(("orb", "masses"), "abc")),
        ("twist.omega[1] given as a text that reads as its number", B, "1", as_text(("twist", "omega", 1))),
        ("twist.omega[0] given as the truth value true", B, "1", setk(("twist", "omega", 0), True)),
        ("twist.action_unit given as a text that reads as its number", B, "1", as_text(("twist", "action_unit"))),
        ("twist.action_unit given as the truth value true", B, "1", setk(("twist", "action_unit"), True)),
        ("twist.action_unit = null", B, "1", setk(("twist", "action_unit"), None)),
        ("twist.action_unit = +infinity", B, "1", setk(("twist", "action_unit"), math.inf)),
        ("orb.period = 10^400 (a whole number too large for a double)", B, "1", setk(("orb", "period"), BIG)),
        ("twist.tau[1][0] given as a text that reads as its number", B, "1", as_text(("twist", "tau", 1, 0))),
        ("twist.tau[0][0] given as the truth value true", B, "1", setk(("twist", "tau", 0, 0), True)),
        ("the field twist removed from the row", B, "1", lambda r: r.pop("twist")),
        # ---- the shapes of twist.tau (A1.4)
        ("twist.tau given as one list of its four numbers", B, "none (A1.4: the same matrix)", flat),
        ("twist.tau given as four rows of one number", B, "1", lambda r: r["twist"].__setitem__("tau", [[x] for row in r["twist"]["tau"] for x in row])),
        ("twist.tau given as one row of four numbers", B, "1", lambda r: r["twist"].__setitem__("tau", [[x for row in r["twist"]["tau"] for x in row]])),
        ("twist.tau given as one list of three numbers", B, "1", lambda r: r["twist"].__setitem__("tau", [x for row in r["twist"]["tau"] for x in row][:3])),
        ("twist.tau given as two rows, the second of one number", B, "1", lambda r: r["twist"]["tau"][1].pop()),
        ("twist.tau given as one list of its four numbers", D, "none (A1.4: the same matrix)", flat),
        # ---- Krein signs (A1.22): case 2 for a sign that is not the number +1 or -1; case 1 for the list
        ("a Krein sign = null", B, "2", sign_at(None)),
        ("a Krein sign = NaN", B, "2", sign_at(math.nan)),
        ("a Krein sign = +infinity", B, "2", sign_at(math.inf)),
        ("a Krein sign given as the truth value true (in the place of +1 if there is one)", B, "2", sign_at(True)),
        ("a Krein sign = 1.5", B, "2", sign_at(1.5)),
        ("twist.sigma = null", B, "1", setk(("twist", "sigma"), None)),
        ("twist.sigma with one sign", B, "1", lambda r: r["twist"]["sigma"].pop()),
        ("twist.sigma with three signs", B, "1", lambda r: r["twist"]["sigma"].append(1)),
        ("twist.sigma given as a text of two characters", B, "1", setk(("twist", "sigma"), "+-")),
        # ---- K and m (A1.6, A1.22): case 3
        ("K given as the truth value false", B, "3", setk(("K",), False)),
        ("K given as the list [1]", B, "3", setk(("K",), [1])),
        ("K = -1", B, "3", setk(("K",), -1)),
        ("K = NaN", B, "3", setk(("K",), math.nan)),
        ("K = +infinity", B, "3", setk(("K",), math.inf)),
        ("K = 10^400 (a whole number too large for a double)", B, "not fixed by the text (step R4-7 cannot form (y - r) / K)", setk(("K",), BIG)),
        ("m = null, K kept", B, "3", setk(("m",), None)),
        ("K = null, m kept", B, "3", setk(("K",), None)),
        ("m = [0, 0, 0]", B, "3", setk(("m",), [0, 0, 0])),
        ("m given as a text of two characters", B, "3", setk(("m",), "00")),
        ("m = [true, 0]", B, "3", setk(("m",), [True, 0])),
        ("m given as two texts", B, "3", setk(("m",), ["0", "0"])),
        ("m = [NaN, 0]", B, "3", setk(("m",), [math.nan, 0])),
        ("m = 0 (one number, not a list)", B, "3", setk(("m",), 0)),
        ("m = [[0], [0]]", B, "3", setk(("m",), [[0], [0]])),
        ("the entries K and m removed from the line", B, "3", many(lambda r: r.pop("K"), lambda r: r.pop("m"))),
        ("K given as the truth value true", D, "3", setk(("K",), True)),
        ("m = [2] (not a pair)", D, "3", setk(("m",), [2])),
        ("m = [10^400, 0] (a whole number too large for a double)", B, "not fixed by the text", setk(("m",), [BIG, 0])),
        # ---- two cases at once (A1.19, A1.20)
        ("orb.masses[0] = -1 and twist.sigma = [2, 1]", B, "1 and 2", many(lambda r: r["orb"]["masses"].__setitem__(0, -1.0), setk(("twist", "sigma"), [2, 1]))),
        ("orb.period = NaN and K = null", B, "1 and 3", many(setk(("orb", "period"), math.nan), setk(("K",), None))),
        ("twist.sigma = [1, 0] and K = null", B, "2 and 3", many(setk(("twist", "sigma"), [1, 0]), setk(("K",), None))),
        ("twist.action_unit = 0 and omega_1 raised by 0.001 turns", B, "2 and 4", many(setk(("twist", "action_unit"), 0.0), omega_up)),
        ("orb.u given as a text and omega_1 raised by 0.001 turns", B, "1 and 4", many(as_text(("orb", "u")), omega_up)),
        ("K given as the text 'one' and omega_1 raised by 0.001 turns", B, "3 and 4", many(setk(("K",), "one"), omega_up)),
        ("m = [0] and omega_1 raised by 0.001 turns", B, "3 and 4", many(setk(("m",), [0]), omega_up)),
        ("bodies 1 and 2 at one place and orb.masses[0] = -1", B, "1 and 24", many(same_place, lambda r: r["orb"]["masses"].__setitem__(0, -1.0))),
        ("bodies 1 and 2 at one place and twist.sigma = [2, 1]", B, "2 and 24", many(same_place, setk(("twist", "sigma"), [2, 1]))),
        ("bodies 1 and 2 at one place and K = null", B, "24 and 3", many(same_place, setk(("K",), None))),
        ("K = null and twist.tau = 0", B, "3 and 23", many(setk(("K",), None), setk(("twist", "tau"), [[0.0, 0.0], [0.0, 0.0]]))),
        ("K given as the truth value true and twist.tau = 0", B, "3 and 23", many(setk(("K",), True), setk(("twist", "tau"), [[0.0, 0.0], [0.0, 0.0]]))),
        # ---- case 10 through the whole prediction
        ("omega_1 replaced by 1 - omega_2 (omega_1 + omega_2 = 1 exactly; line k = (1, 1), n = 1)", B, "10", conj_line(1)),
        ("omega_1 replaced by 1 - omega_2, and K = null", B, "3 and 10", many(conj_line(1), setk(("K",), None))),
        ("omega_1 replaced by 1 - omega_2, and m = [0]", B, "3 and 10", many(conj_line(1), setk(("m",), [0]))),
        ("omega_1 replaced by 3 - omega_2 (omega_1 + omega_2 = 3 exactly; line k = (1, 1), n = 3, admitted with K = 3)", D, "10", conj_line(3)),
        ("omega_1 replaced by 1 - omega_2 (omega_1 + omega_2 = 1 exactly; n = 1 is not admitted with K = 3, m = (2, 1))", D, "none", conj_line(1)),
        # ---- the angles as stored (A1.3), and the action unit
        ("omega_1 raised by 1 turn", B, "none (A1.3: used as stored)", lambda r: r["twist"]["omega"].__setitem__(0, r["twist"]["omega"][0] + 1.0)),
        ("omega_1 replaced by -omega_1, sigma_1 reversed", B, "none (A1.3: used as stored)",
         many(lambda r: r["twist"]["omega"].__setitem__(0, -r["twist"]["omega"][0]), lambda r: r["twist"]["sigma"].__setitem__(0, -r["twist"]["sigma"][0]))),
        ("the two angles exchanged, with their signs and the rows and columns of tau", B, "none (A1.3: not put in order)", exchange),
        ("twist.action_unit multiplied by 1000", B, "none (the action unit cancels in g . a)", lambda r: r["twist"].__setitem__("action_unit", r["twist"]["action_unit"] * 1000.0)),
    ]
    # ---- case 6 or case 4: the stored rotation replaced by 0
    for rid in rot_ids:
        A.append(("orb.relative_rotation = 0 in place of the stored rotation", rid, "6 or 4", setk(("orb", "relative_rotation"), 0.0)))
        A.append(("orb.relative_rotation = 0 in place of the stored rotation, and K = null", rid, "6 or 4, and 3",
                  many(setk(("orb", "relative_rotation"), 0.0), setk(("K",), None))))
    # ---- case 8: a made-up relative equilibrium
    A.append(("made-up row: the circular Lagrange solution of the masses 0.97, 0.02, 0.01", MADE_UP, "8", lambda r: None))
    A.append(("the same made-up row with K = null", MADE_UP, "8 and 3", setk(("K",), None)))
    A.append(("the same made-up row with omega_1 raised by 0.001 turns", MADE_UP, "4 and 8", omega_up))
    return A


def work(job):
    n, name, base, aim, base_line, kind, arg = job
    for p in (LIB, CODE, HERE):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import numpy as np
    np.seterr(all="ignore")                       # made-up inputs: warnings of the arithmetic are not printed
    import r4_rule as R
    import r4second as S
    import altered_inputs as A1
    import altered_inputs_round2 as A2
    if base == MADE_UP:
        row = circular_lagrange_row()
    else:
        row = json.loads(base_line)
        assert row["id"] == base and "#" in base and base.split("#")[0] in DEV_SETS and not base.startswith("r4")   # development rows only
    row = copy.deepcopy(row)
    if kind == "round1":
        alt = A1.alterations()[n]
        assert alt[0] == name and alt[1] == base
        alt[3](row)
    elif kind == "round2":
        A2.apply_spec(row, arg)
    else:
        alt = alterations3(arg[1])[arg[0]]
        assert alt[0] == name and alt[1] == base
        alt[3](row)
    out = {"n": n, "alteration": name, "base_row": base, "case_aimed_at": aim, "first_run_in_round": {"round1": 1, "round2": 2, "round3": 3}[kind]}
    try:
        o = R.predict(row.get("orb"), row.get("twist"), row.get("K"), row.get("m"))
        out["lib_outcome"] = o["status"]
        out["lib_reason"] = o["abstain_reason"] or ""
        out["lib_case"] = lib_case(o["abstain_reason"]) if o["status"] == "abstain" else ""
        for k, _ in A2.NUMBERS + A2.FLAGS:
            out["lib_" + k] = o[k]
        for k in ("eig_miss", "sigma_equals_stored", "K", "m_1", "m_2", "rank_ratio_min", "on_a_line"):
            out["lib_" + k] = o[k]
        out["lib_keys_with_a_value"] = "; ".join(k for k in R.KEYS if not k.startswith("cpu") and k not in ("status", "abstain_reason", "n_dir", "seed", "second_seed", "library")
                                                 and o[k] is not None and not (isinstance(o[k], float) and math.isnan(o[k])))
    except Exception as exc:                      # "prediction failed": the library raises an error and returns no result
        out["lib_outcome"] = "error raised"
        out["lib_reason"] = "%s: %s" % (type(exc).__name__, exc)
        out["lib_case"] = "6" if "cannot be scaled" in str(exc) else "24"
    s = S.predict(row)                            # three clouds and the check on K, as the command line of the second code
    out["sec_outcome"], out["sec_case"], out["sec_note"] = s["status"], ("" if s["case"] is None else str(s["case"])), s["note"]
    for k, ks in A2.NUMBERS + A2.FLAGS:
        out["sec_" + k] = s.get(ks)
    out["sec_eig_miss"] = s.get("eig_miss")
    out["sec_sigma_equals_stored"] = None if s.get("flag_krein_differs") is None else 1 - s["flag_krein_differs"]
    for k in ("K", "m_1", "m_2", "K_text_check", "P_R_own", "P_V_own", "cloud_case_s1", "cloud_case_s2", "cloud_case_own", "n_on_line"):
        out["sec_" + k] = s.get(k)
    out["sec_rank_ratio_min"] = s.get("sv_ratio_min")
    out["sec_keys_with_a_value"] = "; ".join(k for k, v in s.items() if not k.startswith("cpu") and k not in ("id", "status", "case", "note")
                                             and v is not None and v != "" and not (isinstance(v, float) and math.isnan(v)))
    out["lib_version"], out["sec_version"] = R.VERSION, S.VERSION
    out["_sec_all"] = {k: v for k, v in s.items() if not k.startswith("cpu") and k not in ("id",)}
    return out


def isnum(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and not (isinstance(v, float) and math.isnan(v))


def judge(o):
    """(same status and case?, words). The same: both give radii, with numbers within 1e-4 and equal flags; or both
    abstain under the same case; or the library raises an error ("prediction failed") and the second code reports
    'failed', under the same case (6 or 24)."""
    import altered_inputs_round2 as A2
    lo, so = o["lib_outcome"], o["sec_outcome"]
    if lo == "radius" and so == "radius":
        worst, bad = 0.0, []
        for k, _ in A2.NUMBERS:
            a, b = o.get("lib_" + k), o.get("sec_" + k)
            if isnum(a) != isnum(b):
                bad.append(k + " has a value in one code only")
            elif isnum(a) and a != b:
                if math.isinf(a) or math.isinf(b):
                    bad.append(k + " is infinite in one code only")
                else:
                    worst = max(worst, abs(b / a - 1.0))
        for k, _ in A2.FLAGS + [("sigma_equals_stored", ""), ("K", ""), ("m_1", ""), ("m_2", "")]:
            a, b = o.get("lib_" + k), o.get("sec_" + k)
            a, b = ("" if a is None else str(a)), ("" if b is None else str(b))
            if a != b:
                bad.append("%s: library %r, second code %r" % (k, a, b))
        o["largest_relative_difference"] = worst
        if bad or worst > 1e-4:
            return False, "both give radii; they differ: " + "; ".join(bad + (["numbers by %.3g" % worst] if worst > 1e-4 else []))
        return True, "both give radii, numbers to %.2g, flags equal" % worst
    if lo == "abstain" and so == "abstain":
        words = []
        for k in ("rho_S2", "kappa_exact"):
            a, b = o.get("lib_" + k), o.get("sec_" + k)
            if isnum(a) and isnum(b):
                words.append("%s of both, relative difference %.2g" % (k, 0.0 if a == b else (math.inf if a == 0 or math.isinf(a) or math.isinf(b) else abs(b / a - 1.0))))
            elif isnum(a) != isnum(b):
                words.append("%s has a value in one code only" % k)
            else:
                words.append("%s in neither" % k)
        o["rho_S2_in_library"], o["rho_S2_in_second"] = int(isnum(o.get("lib_rho_S2"))), int(isnum(o.get("sec_rho_S2")))
        o["kappa_exact_in_library"], o["kappa_exact_in_second"] = int(isnum(o.get("lib_kappa_exact"))), int(isnum(o.get("sec_kappa_exact")))
        if o["lib_case"] == o["sec_case"]:
            return True, "both abstain, case %s; %s" % (o["sec_case"], "; ".join(words))
        return False, "both abstain, under different cases (library %s, second code %s); %s" % (o["lib_case"], o["sec_case"], "; ".join(words))
    if lo == "error raised" and so == "failed":
        if o["lib_case"] == o["sec_case"]:
            return True, "prediction failed in both (the library raises an error, the second code reports 'failed'), case %s" % o["sec_case"]
        return False, "prediction failed in both, under different cases (library %s, second code %s)" % (o["lib_case"], o["sec_case"])
    return False, "DIFFERENT OUTCOME: library %s %s, second code %s %s" % (lo, o["lib_case"], so, o["sec_case"])


def cells_that_differ(a, b):
    bad = []
    for k in a:
        x, y = a[k], b.get(k)
        if x == y or (isinstance(x, float) and isinstance(y, float) and math.isnan(x) and math.isnan(y)):
            continue
        bad.append(k)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.workers > 3:
        raise SystemExit("at most 3 workers beside the parent")
    import altered_inputs as A1
    import altered_inputs_round2 as A2
    lines = {json.loads(l)["id"]: l for l in INP.read_text().splitlines() if l.strip()}
    assert len(lines) == 855 and all("#" in i and i.split("#")[0] in DEV_SETS for i in lines)        # development rows only
    old = A1.alterations()
    assert len(old) == 44
    jobs = [(n, alt[0], alt[1], alt[2], lines[alt[1]], "round1", None) for n, alt in enumerate(old)]
    new2, info = A2.new_rows(lines)
    assert len(new2) == 7
    for name, base, aim, spec in new2:
        jobs.append((len(jobs), name, base, aim, lines[base], "round2", spec))
    # the first row of each development set whose stored rotation is not 0
    rot_ids = []
    for g in DEV_SETS:
        for rid, line in lines.items():
            if rid.split("#")[0] == g and float(json.loads(line)["orb"]["relative_rotation"]) != 0.0:
                rot_ids.append(rid)
                break
    new3 = alterations3(rot_ids)
    for i, (name, base, aim, _fn) in enumerate(new3):
        jobs.append((len(jobs), name, base, aim, lines.get(base, ""), "round3", (i, rot_ids)))
    t0 = time.time()
    with mp.get_context("spawn").Pool(a.workers) as pool:
        rows = list(pool.imap(work, jobs, chunksize=1))
    unaltered = {r["base_row"]: r["_sec_all"] for r in rows if r["alteration"] == "unaltered"}
    for r in rows:
        ok, words = judge(r)
        r["same_status_and_case"], r["judgement"] = int(ok), words
        allc = r.pop("_sec_all")
        if r["base_row"] in unaltered and (r["case_aimed_at"].startswith("none (A1.4") or "twist.status" in r["alteration"]):
            bad = cells_that_differ(allc, unaltered[r["base_row"]])
            r["sec_columns_compared_with_the_unaltered_row"] = len(allc)
            r["sec_columns_that_differ_from_the_unaltered_row"] = len(bad)
            r["sec_columns_that_differ_names"] = "; ".join(bad)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    front = ["n", "alteration", "base_row", "case_aimed_at", "first_run_in_round", "same_status_and_case", "judgement", "largest_relative_difference",
             "lib_outcome", "lib_case", "lib_reason", "sec_outcome", "sec_case", "sec_note"]
    keys = front + [k for k in keys if k not in front]

    def cell(v):
        if v is None:
            return ""
        if isinstance(v, float):
            return repr(v)
        if isinstance(v, int) and not isinstance(v, bool) and abs(v) > 10 ** 30:
            return "a whole number of %d digits" % len(str(abs(v)))
        return v

    with (OUT / "altered_inputs_round3.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: cell(v) for k, v in r.items()})
    lp = A1.lines_part()
    # round 2, for a side-by-side of the outcomes of the first 51 rows
    r2 = json.loads((OUT / "altered_inputs_round2.json").read_text())["rows"]
    changed = []
    for a_, b_ in zip(rows[:51], r2):
        assert a_["alteration"] == b_["alteration"] and a_["base_row"] == b_["base_row"]
        now = [a_["lib_outcome"], str(a_["lib_case"]), a_["sec_outcome"], str(a_["sec_case"] or "")]
        b_lib_case = str(b_["lib_case"]) if b_["lib_outcome"] == "abstain" else ""
        was = [b_["lib_outcome"], b_lib_case, b_["sec_outcome"], str(b_["sec_case"] or "")]
        if a_["lib_outcome"] == "error raised":
            now[1] = ""                                  # round 2 stored no case for an error of the library
        if now != was:
            changed.append({"n": a_["n"], "alteration": a_["alteration"], "round 2 (library, case, second, case)": was, "round 3": now})

    def js(v):
        if isinstance(v, float) and not math.isfinite(v):
            return repr(v)
        if isinstance(v, int) and not isinstance(v, bool) and abs(v) > 10 ** 30:
            return "a whole number of %d digits" % len(str(abs(v)))
        return v

    out = {"rows": [{k: js(v) for k, v in r.items()} for r in rows],
           "rows_total": len(rows), "same_status_and_case": sum(r["same_status_and_case"] for r in rows),
           "same_status_and_case_first_51": sum(r["same_status_and_case"] for r in rows[:51]),
           "rows_not_the_same": [r["n"] for r in rows if not r["same_status_and_case"]],
           "rows_whose_outcome_changed_since_round_2": changed, "case_10_scan_of_round_2": info,
           "rows_with_the_rotation_replaced": rot_ids, "lines_of_step_R4_7": lp,
           "library_version": sorted({r["lib_version"] for r in rows}), "second_code_version": sorted({r["sec_version"] for r in rows}),
           "wall_seconds": time.time() - t0}
    (OUT / "altered_inputs_round3.json").write_text(json.dumps(out, indent=1) + "\n")
    for r in rows:
        print("%3d %-9s %-95s | aim %-12s | %s | %s" % (r["n"], r["base_row"][:9], r["alteration"][:95], r["case_aimed_at"][:12],
                                                       "same" if r["same_status_and_case"] else "NOT THE SAME", r["judgement"]))
        if not r["same_status_and_case"]:
            print("      library: %s %s | second: %s %s %s" % (r["lib_outcome"], r["lib_reason"], r["sec_outcome"], r["sec_case"], r["sec_note"]))
        if "sec_columns_that_differ_from_the_unaltered_row" in r:
            print("      second code against its unaltered row: %d of %d columns differ %s" % (
                r["sec_columns_that_differ_from_the_unaltered_row"], r["sec_columns_compared_with_the_unaltered_row"], r["sec_columns_that_differ_names"]))
    print("outcome changed since round 2:", json.dumps(changed, indent=1))
    print(json.dumps(lp, indent=1))
    print("same status and case on %d of %d rows; %.0f s wall" % (out["same_status_and_case"], len(rows), time.time() - t0))


if __name__ == "__main__":
    main()
