"""Comparison of the independent recomputation with the analysis files of the pipeline.

Written AFTER the first version of recompute.py was frozen (results/141_round4_recompute/frozen_v1).
It reads r4_analysis_<set>.json and r4_conclusion.json of the run folder and the JSON files that
recompute.py wrote, lists every number and word compared and every difference.

Tolerance: 1e-9 relative for numbers (floating point); exact equality for words, counts
(whole numbers) and classes.  It holds no statistics: where the two sides name one thing with
two words, the table VOCABULARY below translates the word of the recomputation.
"""
import json
import math
import os
import re

REL_TOL = 1e-9

# word of the recomputation -> word of the pipeline's files (names only; nothing is computed)
VOCABULARY = {
    "T1.side": {"too strict": "strict", "too generous": "generous"},
    "T2.reason": {"narrow set": "narrow", "few radii": "few radii"},
    "T3.evaluation_word": {"not read": None},
    "control.word": {"control as expected": "met", "control not as expected": "not met",
                     "control not decided": "not decided"},
    "H1.word": {"inside": "inside the registered limit", "beyond": "beyond the registered limit"},
    "horizon.kind": {"change": "value", "below": "bound_below", "above": "bound_above"},
}


def voc(table, word):
    t = VOCABULARY[table]
    return t[word] if word in t else word


def norm(v):
    """Infinities of both files to floats."""
    if isinstance(v, str):
        s = v.strip()
        if s in ("inf", "+inf", "Infinity", "+Infinity"):
            return math.inf
        if s in ("-inf", "-Infinity"):
            return -math.inf
    return v


def leaves(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from leaves(v, prefix + "/" + str(k))
    elif isinstance(obj, list):
        if not obj:
            yield prefix, obj
        for i, v in enumerate(obj):
            yield from leaves(v, prefix + "/" + str(i))
    else:
        yield prefix, obj


class Comparison:
    def __init__(self, name, pipeline_obj):
        self.name = name
        self.p = pipeline_obj
        self.rows = []
        self.visited = []

    def pget(self, path):
        """Value of the pipeline's file at a path 'a/b/0/c'; marks it as compared."""
        cur = self.p
        for part in [x for x in path.split("/") if x != ""]:
            if isinstance(cur, list):
                idx = int(part)
                if idx >= len(cur):
                    return KeyError
                cur = cur[idx]
            elif isinstance(cur, dict):
                if part not in cur:
                    return KeyError
                cur = cur[part]
            else:
                return KeyError
        self.visited.append("/" + path.strip("/"))
        return cur

    def add(self, path, mine, label=None):
        pv = self.pget(path)
        self._cmp(label or path, pv, mine)

    def add_value(self, label, pv, mine):
        self._cmp(label, pv, mine)

    def _cmp(self, label, pv, mv):
        if pv is KeyError:
            self.rows.append({"what": label, "kind": "word", "pipeline": "(no such entry)", "recomputation": mv,
                              "equal": False})
            return
        pv, mv = norm(pv), norm(mv)
        if isinstance(pv, dict) or isinstance(mv, dict):
            if not (isinstance(pv, dict) and isinstance(mv, dict)):
                self.rows.append({"what": label, "kind": "word", "pipeline": _short(pv), "recomputation": _short(mv), "equal": False})
                return
            for k in list(pv.keys()) + [k for k in mv if k not in pv]:
                self._cmp(label + "/" + str(k), pv.get(k, KeyError), mv.get(k, "(no such entry)"))
            return
        if isinstance(pv, list) or isinstance(mv, list):
            if not (isinstance(pv, list) and isinstance(mv, list)) or len(pv) != len(mv):
                self.rows.append({"what": label, "kind": "word", "pipeline": _short(pv), "recomputation": _short(mv), "equal": False})
                return
            for i, (a, b) in enumerate(zip(pv, mv)):
                self._cmp(label + "/" + str(i), a, b)
            return
        is_num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
        if is_num(pv) and is_num(mv):
            if isinstance(pv, int) and isinstance(mv, int):
                kind, equal = "count", pv == mv
            else:
                kind = "number"
                if math.isinf(pv) or math.isinf(mv):
                    equal = pv == mv
                else:
                    equal = abs(pv - mv) <= REL_TOL * max(abs(pv), abs(mv))
            row = {"what": label, "kind": kind, "pipeline": _j(pv), "recomputation": _j(mv), "equal": bool(equal)}
            if kind == "number" and not equal and not (math.isinf(pv) or math.isinf(mv)):
                row["absolute_difference"] = abs(pv - mv)
            self.rows.append(row)
            return
        kind = "number" if (is_num(pv) or is_num(mv)) else "word"
        self.rows.append({"what": label, "kind": kind, "pipeline": _j(pv), "recomputation": _j(mv), "equal": pv == mv and type(pv) == type(mv)})

    def not_compared(self, skip_patterns):
        """Leaves of the pipeline's file that no comparison touched, without the skipped ones."""
        vis = set(self.visited)
        out = []
        for path, value in leaves(self.p):
            if any(re.search(pat, path) for pat in skip_patterns):
                continue
            parts = path.split("/")
            touched = any("/".join(parts[:i]) in vis for i in range(2, len(parts) + 1))
            if not touched:
                out.append(path)
        return out


def _j(x):
    if isinstance(x, float) and math.isinf(x):
        return "inf" if x > 0 else "-inf"
    return x


def _short(x):
    s = json.dumps(x, default=str)
    return s if len(s) < 300 else s[:300] + "..."


def strip_mark(sentence):
    """A rehearsal marks every sentence with a text in square brackets at its beginning."""
    if isinstance(sentence, str) and sentence.startswith("["):
        return sentence[sentence.index("]") + 1:].lstrip()
    return sentence


# ---------------------------------------------------------------------------------------
# one set
# ---------------------------------------------------------------------------------------

def compare_set(P, M, files_sha):
    c = Comparison(M["set"], P)
    plays = M["plays"]
    c.add("set", M["set"])
    c.add("plays", plays)
    c.add("ladder", M["ladder"])
    c.add("evaluations/2/factor", M["evaluation_factors"][0])
    c.add("evaluations/3/factor", M["evaluation_factors"][1])
    c.add("rho50_check_against_table/consistent", len(M["rho50_check_against_table"]["differences"]) == 0)
    c.add("rho50_check_against_table/n_compared", M["rho50_check_against_table"]["orbits_compared"])
    mc = M["counts"]
    c.add("counts/orbits_in_table", mc["selected"])
    c.add("counts/by_role", mc["by_role"])
    c.add("counts/deciding", mc["deciding"])
    c.add("counts/deciding_scored", mc["deciding_scored"])
    c.add("counts/technical_failures", mc["technical_failures"])
    c.add("counts/technical_failure_ids", mc["technical_failure_ids"])
    c.add("counts/radius_below_ladder", mc["radii_censored_below"])
    c.add("counts/radius_inside_ladder", mc["radii_inside_the_ladder"])
    c.add("counts/radius_above_ladder", mc["radii_censored_above"])
    c.add("counts/near_pairs", mc["near_pairs"])
    c.add("counts/failed_predictions_counted_in_the_5_percent_rule", mc["failed_predictions_in_the_5_percent_rule"])
    for X in ("R", "V"):
        c.add("counts/without_a_finite_radius_" + X, mc["abstentions_per_evaluation"][X])
        if c.pget("counts/infinite_base_radius_" + X) is not KeyError:
            c.add("counts/infinite_base_radius_" + X, mc["infinite_base_radius"][X])
    c.add("counts/by_group", mc["by_group"])
    c.add("counts/selection_counts", mc["selection_counts"])
    for label, value in mc["flags_of_the_sealed_columns_deciding_scored"].items():
        if c.pget("counts/flags/" + label) is not KeyError:
            c.add("counts/flags/" + label, value)
    # the pipeline counts these two flags from the columns of the orbit table; the recomputation
    # forms them from the share curves and gives both counts
    c.add("counts/flags/tail", mc["flags_deciding_scored_as_the_orbit_table_holds_them"]["tail"])
    c.add("counts/flags/re-crossing", mc["flags_deciding_scored_as_the_orbit_table_holds_them"]["recrossing"])
    c.add_value("counts/flags/tail (formed here from the share curves)", c.pget("counts/flags/tail"),
                mc["flags_deciding_scored"]["tail"])
    c.add_value("counts/flags/re-crossing (formed here from the share curves)", c.pget("counts/flags/re-crossing"),
                mc["flags_deciding_scored"]["recrossing"])
    ms = M["second_code"]
    c.add("counts/second_code/selected_orbits_asked", ms["asked"])
    c.add("counts/second_code/only_one_code_gives_a_radius", ms["only_one_code_gives_a_radius"])
    c.add("counts/second_code/both_codes_give_a_radius", ms["both_codes_give_a_radius"])
    c.add("counts/second_code/beyond_T_text", ms["beyond_T_text"])
    c.add("counts/second_code/largest_relative_difference", ms["largest_relative_difference"])
    c.add("counts/second_code/more_than_5_percent_of_the_selected_orbits", ms["deviation_more_than_5_percent_beyond_T_text"])
    c.add("spread/s", M["spread"]["s"])
    c.add("spread/percentile_16", M["spread"]["p16"])
    c.add("spread/percentile_84", M["spread"]["p84"])
    c.add("spread/orbits_inside_the_ladder", M["spread"]["inside"])
    c.add("C0/cut", M["C0"]["cut"])
    c.add("C0/near_pairs_right", M["C0"]["right"])
    c.add("C0/near_pairs", M["C0"]["near_pairs"])
    mu = M["uninformative"]
    c.add("uninformative/condition_1", mu["condition_1"]["holds"])
    c.add("uninformative/condition_2", mu["condition_2"]["holds"])
    c.add("uninformative/numbers/deciding_scored", mu["condition_1"]["deciding_scored"])
    c.add("uninformative/numbers/limit", mu["condition_1"]["limit"])
    c.add("uninformative/numbers/deciding", mu["condition_2"]["deciding"])
    c.add("uninformative/numbers/technical_failures", mu["condition_2"]["technical_failures"])
    for X in ("R", "V"):
        c.add("uninformative/condition_3/" + X, bool((mu.get("condition_3") or {}).get(X, False)))
        c.add("uninformative/why/" + X, M["uninformative_why_per_form"][X])
        c.add("uninformative/first/" + X, M["uninformative_first_condition_per_form"][X])
    if "opponent" in M and c.pget("opponent") is not KeyError:
        mo = M["opponent"]
        if mo is None:
            c.add("opponent/testable", False)
        else:
            c.add("opponent/testable", True)
            for pk, mk in (("chosen", "chosen"), ("right_Q", "right_Q"), ("right_N", "right_N"), ("right", "right"),
                           ("orbits_where_Q_took_N", "rule_Q_took_rule_N_on"),
                           ("radii_inside_the_ladder", "fitted_orbits_inside_the_ladder"),
                           ("rule_Q_took_rule_N_on_every_scored_orbit", "rule_Q_took_rule_N_on_every_scored_orbit"),
                           ("band", "band"), ("words_withdrawn", "words_withdrawn")):
                c.add("opponent/" + pk, mo[mk])
    elif "opponent" in M:
        c.add("opponent", M["opponent"])
    forms_base = "forms/" if c.pget("forms") is not KeyError else (
        "no_verdict/T1_T2_of_the_forms/" if c.pget("no_verdict/T1_T2_of_the_forms") is not KeyError else None)
    if forms_base is not None:
        for X in ("R", "V"):
            f = M["forms"][X]
            base = forms_base + "%s/" % X
            t1 = f["T1"]
            for i, e in enumerate(t1["evaluations"]):
                eb = base + "T1/evaluations/%d/" % i
                c.add(eb + "m_low", e["m_low"])
                c.add(eb + "m_high", e["m_high"])
                c.add(eb + "n_x", e["n_finite_x"])
                c.add(eb + "median_x_inside", e["median_x_inside"])
                c.add(eb + "half_width_x", e["half_width_x"])
                c.add(eb + "censored_below", e["censored_below"])
                c.add(eb + "censored_above", e["censored_above"])
                c.add(eb + "without_a_finite_radius", e["five_percent_rule"]["without_finite_radius"])
                c.add(eb + "five_percent_denominator", e["five_percent_rule"]["of"])
                c.add(eb + "five_percent_rule", e["five_percent_rule"]["holds"])
                c.add(eb + "outcome", e["outcome"])
            c.add(base + "T1/word", t1["word"])
            c.add(base + "T1/side", voc("T1.side", t1["side"]))
            c.add(base + "T1/factor", t1["factor"])
            c.add(base + "T1/factor_is_a_lower_limit", bool(t1["factor_at_least"]))
            c.add(base + "T1/censored_deciding_radii", mc["radii_censored_below"] + mc["radii_censored_above"])
            t2 = f["T2"]
            diffs = []
            for i, e in enumerate(t2["evaluations"]):
                eb = base + "T2/evaluations/%d/" % i
                c.add(eb + "right_form", e["right_form"])
                c.add(eb + "right_C0", e["right_C0"])
                c.add(eb + "near_pairs", e["near_pairs"])
                c.add(eb + "difference", e["difference"])
                c.add(eb + "met", e["meets"])
                c.add(eb + "half_width_log10_rho50_over_x", e["half_width_log10_rho50"])
                c.add(eb + "half_width_ratio", e["half_width_ratio"])
                if e["difference"] is not None:
                    diffs.append(e["difference"])
            c.add(base + "T2/read", t2["read"])
            c.add(base + "T2/word", t2["word"])
            c.add(base + "T2/reason", voc("T2.reason", t2["reason"]))
            c.add(base + "T2/spread", M["spread"]["s"])
            c.add(base + "T2/n_inside", M["spread"]["inside"])
            c.add(base + "T2/lowest", min(diffs) if diffs else None)
            c.add(base + "T2/highest", max(diffs) if diffs else None)
            c.add(base + "T2/within_0.03_of_the_bar", t2["within_0.03_of_the_bar"])
            c.add(base + "T2/half_width_ratio", t2["half_width_ratio_no_verdict"])
            if "T3" in f and c.pget(base + "T3") is not KeyError:
                t3 = f["T3"]
                diffs = []
                if c.pget(base + "T3/evaluations") is not KeyError:
                    c.add_value(base + "T3/evaluations (how many)", len(c.pget(base + "T3/evaluations")), len(t3["evaluations"]))
                for i, e in enumerate(t3["evaluations"]):
                    eb = base + "T3/evaluations/%d/" % i
                    c.add(eb + "right_form", e["right_form"])
                    c.add(eb + "right_opponent", e["right_opponent"])
                    c.add(eb + "near_pairs", e["near_pairs"])
                    c.add(eb + "difference", e["difference"])
                    c.add(eb + "word", voc("T3.evaluation_word", e["word"]))
                    if e["difference"] is not None:
                        diffs.append(e["difference"])
                c.add(base + "T3/word", t3["word"])
                c.add(base + "T3/lowest", min(diffs) if diffs else None)
                c.add(base + "T3/highest", max(diffs) if diffs else None)
            if "word" in f:
                w = f["word"]
                if w.startswith("size and order, "):
                    c.add(base + "word", "size and order")
                    c.add(base + "t3_with_the_word", w[len("size and order, "):])
                else:
                    c.add(base + "word", w)
                    c.add(base + "t3_with_the_word", None)
                c.add(base + "class", f["class"])
            if c.pget(base + "cap_binds_orbits") is not KeyError:
                c.add(base + "cap_binds_orbits", f["cap_binds_orbits"])
                c.add(base + "cap_clause", f["cap_clause"])
    mw = M["W"]

    def w_block(pbase, w):
        c.add(pbase + "measured_orbits", w["measured"])
        c.add(pbase + "left_out_orbits", w["left_out"])
        c.add(pbase + "pairs", w["pairs_n"])
        c.add(pbase + "pairs_at_half_or_more", w["pairs_j"])
        c.add(pbase + "orbits_with_a_rung_at_half_or_more", w["orbits_with_a_rung_at_half_or_more"])
        c.add(pbase + "multiplier_min", w["mu_min"])
        c.add(pbase + "multiplier_max", w["mu_max"])
        names = c.pget("W/bin_names")
        if names is not KeyError:
            c.add(pbase + "bins", [w["bins"].get(nm, "(no such bin)") for nm in names])
    w_block("W/", mw)
    c.add("W/bin_names", list(mw["bins"].keys()))
    c.add("W/word", mw["word"])
    c.add("W/share", mw["share"])
    if plays == "N2":
        w_block("W/hierarchical/", mw["hierarchical_linearly_unstable_reported_apart"])
    if "C" in M:
        diffs = []
        for i, e in enumerate(M["C"]["evaluations"]):
            eb = "C/evaluations/%d/" % i
            for pk, mk in (("right_R", "right_R"), ("right_V", "right_V"), ("near_pairs", "near_pairs"),
                           ("share_R", "share_R"), ("share_V", "share_V"), ("difference", "difference"), ("met", "meets")):
                c.add(eb + pk, e[mk])
            if e["difference"] is not None:
                diffs.append(e["difference"])
        c.add("C/word", M["C"]["word"])
        c.add("C/lowest", min(diffs) if diffs else None)
        c.add("C/highest", max(diffs) if diffs else None)
    if "control" in M:
        for X in ("R", "V"):
            meds = []
            for i, e in enumerate(M["control"][X]["evaluations"]):
                eb = "control/%s/evaluations/%d/" % (X, i)
                c.add(eb + "median_x", e["median_x"])
                c.add(eb + "n_x", e["n_x"])
                c.add(eb + "censored", e["censored"])
                c.add(eb + "without_a_finite_radius", e["five_percent_rule"]["without_finite_radius"])
                c.add(eb + "five_percent_rule", e["five_percent_rule"]["holds"])
                c.add(eb + "met", e["meets"])
                if e["median_x"] is not None:
                    meds.append(e["median_x"])
            c.add("control/%s/word" % X, voc("control.word", M["control"][X]["word"]))
            c.add("control/%s/lowest" % X, min(meds) if meds else None)
            c.add("control/%s/highest" % X, max(meds) if meds else None)
    c.add("same_radius_on_every_deciding_orbit", M["same_radius_on_every_deciding_orbit"])
    c.add("recheck/neighbours_rechecked", M["recheck"]["neighbours"])
    c.add("recheck/labels_changed", M["recheck"]["labels_changed"])
    # readings with no verdict that rest on no resampling stream
    nv = M["no_verdict"]

    def nv_block(pbase, r):
        c.add(pbase + "m_low", r["T1"]["m_low"])
        c.add(pbase + "m_high", r["T1"]["m_high"])
        c.add(pbase + "n_x", r["T1"]["n_finite_x"])
        c.add(pbase + "median_x_inside", r["T1"]["median_x_inside"])
        c.add(pbase + "half_width_x", r["T1"]["half_width_x"])
        c.add(pbase + "right", r["T2"]["right"])
        c.add(pbase + "difference_to_C0", r["T2"]["difference"])
        for key in ("n", "without_a_finite_radius", "radius_below_inside_above", "near_pairs", "right_C0", "share_right"):
            c.add(pbase + key, r[key])
        if "right_opponent" in r and c.pget(pbase + "right_opponent") is not KeyError:
            c.add(pbase + "right_opponent", r["right_opponent"])
        if "T3" in r and c.pget(pbase + "difference_to_the_opponent") is not KeyError:
            c.add(pbase + "difference_to_the_opponent", r["T3"]["difference"])
    for key in ("rho_S2", "one_radius_from_all_development_families", "label_rule_fitted_on_pilot_orbits"):
        if key in nv:
            nv_block("no_verdict/%s/" % key, nv[key])
    for X in ("R", "V"):
        if "forms_evaluation_1" in nv:
            nv_block("no_verdict/forms_evaluation_1/%s/" % X, nv["forms_evaluation_1"][X])
    if "paired_difference_V_minus_R" in nv:
        c.add("no_verdict/paired_difference_V_minus_R/difference", nv["paired_difference_V_minus_R"])
    if "hierarchical_members" in M and (M["hierarchical_members"]["selected"] > 0
                                        or c.pget("no_verdict/hierarchical_members") is not KeyError):
        h = M["hierarchical_members"]
        c.add("no_verdict/hierarchical_members/measured", h["measured"])
        c.add("no_verdict/hierarchical_members/selected", h["selected"])
        for X in ("R", "V"):
            pb = "no_verdict/hierarchical_members/%s/" % X
            if h["measured"] == 0 and c.pget("no_verdict/hierarchical_members/" + X) is KeyError:
                continue            # no member measured: the pipeline's file holds no block of the form
            c.add(pb + "m_low", h[X]["median_x_low"])
            c.add(pb + "m_high", h[X]["median_x_high"])
            c.add(pb + "median_x_inside", h[X]["median_x_inside_the_ladder"])
            c.add(pb + "n_x", h[X]["n_finite_x"])
            c.add(pb + "radius_below_inside_above/1", h["radii_inside_the_ladder"])
    # the files read
    c.add("inputs/config_sha256", files_sha.get("config"))
    for pk, fk in (("predictions_sha256", "predictions.csv"), ("selection_sha256", "selection.json"),
                   ("orbit_table_sha256", "orbit_table.csv"), ("share_curves_sha256", "share_curves.csv")):
        c.add("inputs/" + pk, files_sha.get(fk))
    return c


SKIP_SET = [r"/sentences/", r"/fragments$", r"note$", r"/what_this_is$", r"version$", r"/absent_clauses",
            r"/inputs/(config|phase|manifest_sha256|anchor_sha256|seal|seal_lines|script_sha256|orbit_table_against_predictions)",
            r"/strata_note$", r"/horizon_periods$", r"/seed$", r"/n_boot$", r"/n_shuffles$", r"/evaluations/\d+/(n|name)$",
            r"/tolerance/", r"_ids/", r"/orbits/\d+$"]
SKIP_CON = [r"sentence", r"note$", r"/what_this_is$", r"version$", r"/rehearsal_mark$", r"/script_sha256/",
            r"/analysis_files_sha256/", r"/files_present$", r"/P_[RV]$", r"/id$", r"/text$", r"/why$"]


# ---------------------------------------------------------------------------------------
# the conclusion
# ---------------------------------------------------------------------------------------

def compare_conclusion(P, M, per_set, cfg):
    c = Comparison("conclusion", P)
    plays_of = {n: cfg["sets"][n]["plays"] for n in cfg["sets"]}
    for name, d in M["sets"].items():
        b = "sets/%s/" % name
        c.add(b + "plays", d["plays"])
        c.add(b + "run", d["run"])
        c.add(b + "why_not_run", d.get("why_not_run"))
        if d["run"]:
            ms = per_set[name]
            mu = ms["uninformative"]
            c.add(b + "uninformative/condition_1", mu["condition_1"]["holds"])
            c.add(b + "uninformative/condition_2", mu["condition_2"]["holds"])
            for X in ("R", "V"):
                c.add(b + "uninformative/condition_3/" + X, bool((mu.get("condition_3") or {}).get(X, False)))
                c.add(b + "uninformative/why/" + X, ms["uninformative_why_per_form"][X])
            c.add(b + "same_radius_on_every_deciding_orbit", ms["same_radius_on_every_deciding_orbit"])
            c.add("same_radius_on_every_deciding_orbit/" + name, ms["same_radius_on_every_deciding_orbit"])
            if d["plays"] in ("N1", "N2", "N3"):
                for X in ("R", "V"):
                    w = d[X]["word"]
                    c.add(b + "forms/%s/word" % X, "size and order" if w.startswith("size and order, ") else w)
                    c.add(b + "forms/%s/class" % X, d[X]["class"])
                    c.add(b + "forms/%s/T1" % X, ms["forms"][X]["T1"]["word"])
                    c.add(b + "forms/%s/T2" % X, ms["forms"][X]["T2"]["word"])
                    c.add(b + "forms/%s/T3" % X, ms["forms"][X]["T3"]["word"])
            c.add("W/%s/word" % name, ms["W"]["word"])
    for X in ("R", "V"):
        c.add("control_clauses/%s/control_word" % X, M["control_clauses"][X]["control_word"])
        pc = c.pget("control_clauses/%s/clause" % X)
        c.add_value("control_clauses/%s/clause (which clause)" % X,
                    None if pc in (None, KeyError) else ("did not reproduce" if "did not reproduce" in pc else "no decided reading"),
                    M["control_clauses"][X]["clause"])
    for name, w in M["C"].items():
        c.add("C/set", name)
        c.add("C/word", w)
    for name, w in M["K"].items():
        c.add("K/set", name)
        if isinstance(w, dict):
            for X in ("R", "V"):
                c.add("K/word/" + X, voc("control.word", w[X]))
        else:
            c.add("K/word", w)
    for X in ("R", "V"):
        pat = M["patterns"][X]
        c.add("patterns/%s/letter" % X, pat["letter"])
        c.add("patterns/%s/name" % X, pat["name"])
        c.add("patterns/%s/classes" % X, pat["classes"])
        if "sentence" in pat:
            c.add_value("patterns/%s/sentence (without the mark of a rehearsal)" % X,
                        strip_mark(c.pget("patterns/%s/sentence" % X)), pat["sentence"])
        mk = M["mark"][X]
        c.add("mark/%s/reached" % X, mk["reached"])
        c.add("mark/%s/sets_not_excused" % X, mk["sets_counted"])
        pe = c.pget("mark/%s/sets_excused" % X)
        c.add_value("mark/%s/sets_excused (which sets)" % X, sorted(pe.keys()) if isinstance(pe, dict) else pe,
                    sorted(mk["sets_excused"].keys()))
        c.add("mark/%s/one_family_only" % X, mk["one_family_only"])
    c.add("combination/case", M["combination"]["case"])
    c.add_value("combination/sentence (without the mark of a rehearsal)", strip_mark(c.pget("combination/sentence")),
                M["combination"]["sentence"])
    c.add_value("combination/always_sentence (without the mark of a rehearsal)",
                strip_mark(c.pget("combination/always_sentence")), M["combination"]["always_sentence"])
    c.add("named_rule", M["named_rule"])
    pcuts = c.pget("cuts")
    if pcuts is not KeyError:
        c.add_value("cuts (numbers of the cuts, in order)", [x.get("cut") for x in pcuts], M["cuts_in_order"])
    if M.get("seals") is not None:
        c.add("seals", M["seals"])
        c.add("anchor_sha256", M["inputs"]["anchor_sha256"])
    # ---- horizon
    H = M["horizon"]
    fam = H.get("families", {})
    for name, f in fam.items():
        pb = "horizon/conditions/%s/" % plays_of[name]
        cd = f["conditions"]
        c.add(pb + "set", name)
        c.add(pb + "planned", cd["a"]["planned"])
        c.add(pb + "scored", cd["a"]["scored"])
        c.add(pb + "L", cd["b"]["L"])
        c.add(pb + "E", cd["b"]["E"])
        c.add(pb + "R", cd["c"]["R"])
        c.add(pb + "C", cd["c"]["C"])
        c.add(pb + "d", cd["d"]["differ"])
        c.add(pb + "letters", "".join(f["letters"]))
        c.add(pb + "final_horizon", f["final_horizon"])
        po = c.pget("horizon/orbits/%s" % name)
        mine = [e for e in f["orbits"] if e.get("scored")]
        if po is not KeyError:
            c.add_value("horizon/orbits/%s (ids of the scored orbits)" % name, [o.get("id") for o in po], [e["id"] for e in mine])
            if len(po) == len(mine):
                for i, e in enumerate(mine):
                    ob = "horizon/orbits/%s/%d/" % (name, i)
                    c.add(ob + "rank", e["rank"])
                    c.add(ob + "change", e["value"])
                    c.add(ob + "kind", voc("horizon.kind", e["kind"]))
                    c.add(ob + "turns_band", e["turns_band"])
                    c.add(ob + "first_step_net_loss", e["net_losses"][0])
                    if e["net_losses"][1] is not None and c.pget(ob + "second_step_net_loss") is not KeyError:
                        c.add(ob + "second_step_net_loss", e["net_losses"][1])
                    c.add(ob + "inner_regular_2000", e["h3_n"])
                    c.add(ob + "inner_not_regular_final", e["h3_k"])
                    c.add(ob + "rho50_2000", e["rho50_2000"])
                    c.add(ob + "rho50_final", e["rho50_final"])
                    c.add(ob + "code_final", e["code_final"])
                    c.add(ob + "lowest_planned_rho", e["lowest_planned_rho"])
                    c.add(ob + "top_planned_rho", e["top_planned_rho"])
    if c.pget("horizon/families_entering") is not KeyError:
        c.add("horizon/families_entering", H.get("families_entering", []))
        c.add("horizon/left_out", {k: v["letters"] for k, v in (H.get("left_out") or {}).items()})

    def h1_block(pb, h):
        c.add(pb + "n", h["n"])
        c.add(pb + "smaller", h["smaller"])
        c.add(pb + "equal", h["equal"])
        c.add(pb + "larger", h["larger"])
        c.add(pb + "M", h["M"])
        c.add(pb + "M_words", h["M_words"])
        c.add(pb + "factor", h["factor"])
        c.add(pb + "met", h["word"] == "inside")
        c.add(pb + "changed_by_more_than_0.10_dex", h["changed_by_more_than_0.10_dex"])
        c.add(pb + "entered_with_a_bound_below", h["bound_below"])
        c.add(pb + "entered_with_a_bound_above", h["bound_above"])
    if "H1" in H:
        h1_block("horizon/H1/", H["H1"])
        c.add("horizon/H1/word", voc("H1.word", H["H1"]["word"]))
        c.add("horizon/H1/per_set", H["H1"]["per_set"])
        c.add("horizon/H1/per_band", H["H1"]["per_band_of_turns"])
        h2 = H["H2"]
        c.add("horizon/H2/N1", h2["net_lost_2000_to_8000"])
        c.add("horizon/H2/N2", h2["net_lost_8000_to_32000"])
        c.add("horizon/H2/orbits", H["H1"]["n"])
        c.add("horizon/H2/read", h2["read"])
        c.add("horizon/H2/q", h2["q"])
        c.add("horizon/H2/word", h2["word"])
        if h2["read"]:
            c.add("horizon/H2/interval", h2["interval"])
            c.add("horizon/H2/n_boot", h2["resamples"])
            c.add("horizon/H2/resamples_with_a_first_step_of_0_or_less", h2["resamples_with_first_step_0_or_less"])
        c.add("horizon/H2/cut_3_applied", M["cut_3_applied"])
        c.add("horizon/H3/n", H["H3"]["n"])
        c.add("horizon/H3/k", H["H3"]["k"])
        for name, per_h in H["H4_no_verdict_per_family"].items():
            c.add("horizon/H4/%s/orbits" % name, per_h["orbits"])
            for h, d in per_h["horizons"].items():
                pb = "horizon/H4/%s/%s/" % (name, h)
                c.add(pb + "near_pairs", d["C0"]["near_pairs"])
                c.add(pb + "right_C0", d["C0"]["right"])
                c.add(pb + "radii_inside_the_planned_rungs", d["spread"]["inside"])
                if d["opponent"] is not None:
                    c.add(pb + "opponent", d["opponent"]["chosen"])
                    c.add(pb + "right_opponent", d["opponent"]["right"])
                for X in ("R", "V"):
                    c.add(pb + X + "/m_low", d[X]["T1"]["m_low"])
                    c.add(pb + X + "/m_high", d[X]["T1"]["m_high"])
                    c.add(pb + X + "/right", d[X]["T2"]["right_form"])
                    c.add(pb + X + "/difference_to_C0", d[X]["T2"]["difference"])
                    if "T3" in d[X]:
                        c.add(pb + X + "/difference_to_the_opponent", d[X]["T3"]["difference"])
    elif H.get("uninformative"):
        c.add_value("horizon: no family enters", c.pget("horizon/families_entering"), [])
    if "N1" in H:
        n1 = H["N1"]
        c.add("horizon/N1/read", bool(n1.get("enters")))
        if n1.get("enters"):
            h1_block("horizon/N1/", n1)
    else:
        pr = c.pget("horizon/N1/read")
        if pr is not KeyError:
            c.add_value("horizon/N1/read", pr, False)
    return c


# ---------------------------------------------------------------------------------------
# the report
# ---------------------------------------------------------------------------------------

KNOWN = {
    "factor without a side": "the pipeline's file holds a factor of T1, and the flag that it is a lower limit, only where a side "
                             "is defined (low median above 0 or high median below 0, and no 5 % rule in evaluation 1); protocol "
                             "8.2 defines the factor without that condition; in these cases no sentence prints a factor",
    "no scored orbit": "with no deciding scored orbit the pipeline's file holds no cut of C0, no block of T3 and no block of the "
                       "hierarchical members; the recomputation gives the smallest cut (every cut is right on 0 near pairs), "
                       "'could not be tested' and the block; the set is uninformative by condition 1",
    "T3 that could not be tested": "with fewer than two radii inside the ladder T3 reads 'could not be tested' on both sides; the "
                                   "pipeline's file still holds five evaluations, formed against an opponent without a fit; the "
                                   "recomputation holds none",
    "second code where one form alone has a radius": "the pipeline reads 'both codes give a radius' and 'one code gives a radius' "
        "on the radius of form R; the recomputation reads them on either form; they differ only where one form alone has a "
        "radius, which protocol 3.5 rules out (both forms abstain together)",
    "spread of fewer than two radii": "with fewer than two radii inside the ladder the pipeline's file holds no spread; the "
                                      "recomputation gives the range of the percentile arithmetic (0 for one radius); T2 reads "
                                      "'order could not be tested' on both sides",
    "same radius read on the scored orbits": "the pipeline reads 'the same radius on every deciding orbit' on the deciding scored "
                                             "orbits; the recomputation reads it on every deciding orbit, as protocol 8.9 words it; "
                                             "they differ only where a technical failure has two different radii",
    "side under the 5 % rule": "the pipeline's file holds no side of T1 where the 5 % rule holds in evaluation 1; the recomputation "
                               "names the side of the medians of the orbits that have a radius; no sentence prints a side in that case",
}


def annotate(c, M=None):
    """Marks the differences whose cause is known in advance (README.md, section 6)."""
    M = M or {}
    n_scored = (M.get("counts") or {}).get("deciding_scored")
    n_inside = (M.get("spread") or {}).get("inside")
    odd = M.get("radius_cells_of_deciding_orbits_that_are_not_empty_and_not_a_positive_finite_number") or []
    for r in c.rows:
        if r["equal"]:
            continue
        if n_scored == 0 and (r["what"] == "C0/cut" or "/T3/" in r["what"] or r["what"].startswith("no_verdict/hierarchical_members")):
            r["cause_known_in_advance"] = "no scored orbit"
        elif n_inside is not None and n_inside < 2 and re.search(r"/T3/(evaluations \(how many\)|lowest|highest)$", r["what"]):
            r["cause_known_in_advance"] = "T3 that could not be tested"
        if n_inside is not None and n_inside < 2 and re.search(r"(^spread/(s|percentile_16|percentile_84)$|/T2/spread$)", r["what"]):
            r["cause_known_in_advance"] = "spread of fewer than two radii"
        if r["what"].startswith("counts/second_code/") and \
                (M.get("second_code") or {}).get("orbits_on_which_one_form_alone_has_a_radius_in_a_code", 0) > 0:
            r["cause_known_in_advance"] = "second code where one form alone has a radius"
        if r["what"] == "same_radius_on_every_deciding_orbit" and r["pipeline"] == M.get("same_radius_on_every_deciding_scored_orbit"):
            r["cause_known_in_advance"] = "same radius read on the scored orbits"
        m = re.match(r"(.*T1)/(factor|factor_is_a_lower_limit)$", r["what"])
        if m and c.pget(m.group(1) + "/side") is None and c.pget(m.group(1) + "/factor") is None:
            r["cause_known_in_advance"] = "factor without a side"
        m = re.match(r"(.*T1)/side$", r["what"])
        if m and r["pipeline"] is None and c.pget(m.group(1) + "/evaluations/0/five_percent_rule") is True:
            r["cause_known_in_advance"] = "side under the 5 % rule"


def summarise(comps):
    tot = {"number": [0, 0, 0], "count": [0, 0, 0], "word": [0, 0, 0]}
    for c in comps:
        for r in c.rows:
            tot[r["kind"]][0] += 1
            if not r["equal"]:
                tot[r["kind"]][1] += 1
                if "cause_known_in_advance" in r:
                    tot[r["kind"]][2] += 1
    return {k: {"compared": v[0], "differing": v[1], "of_them_with_a_cause_known_in_advance": v[2]} for k, v in tot.items()}


def run(run_folder, out_folder, cfg, set_names):
    comps, missing, not_cmp = [], [], {}
    per_set = {}
    for name in set_names:
        mp = os.path.join(out_folder, "recompute_%s.json" % name)
        if not os.path.exists(mp):
            continue
        with open(mp) as f:
            M = json.load(f)
        per_set[name] = M
        if not M.get("run"):
            continue
        pp = os.path.join(run_folder, name, "analysis", "r4_analysis_%s.json" % name)
        if not os.path.exists(pp):
            missing.append(pp)
            continue
        with open(pp) as f:
            P = json.load(f)
        c = compare_set(P, M, M.get("files_sha256", {}))
        annotate(c, M)
        comps.append(c)
        not_cmp[name] = c.not_compared(SKIP_SET)
    with open(os.path.join(out_folder, "recompute_conclusion.json")) as f:
        MC = json.load(f)
    pp = os.path.join(run_folder, "r4_conclusion.json")
    if os.path.exists(pp):
        with open(pp) as f:
            PC = json.load(f)
        c = compare_conclusion(PC, MC, per_set, cfg)
        comps.append(c)
        not_cmp["conclusion"] = c.not_compared(SKIP_CON)
    else:
        missing.append(pp)
    summary = summarise(comps)
    diffs = [dict(r, file=c.name) for c in comps for r in c.rows if not r["equal"]]
    report = {"what": "comparison of the independent recomputation with the analysis files of the pipeline",
              "tolerance": "numbers: %g relative; words, counts and classes: exact" % REL_TOL,
              "vocabulary_translated": {k: {str(a): b for a, b in v.items()} for k, v in VOCABULARY.items()},
              "causes_known_in_advance": KNOWN,
              "pipeline_files_missing": missing,
              "summary": summary,
              "per_file": {c.name: summarise([c]) for c in comps},
              "differences": diffs,
              "entries_of_the_pipeline_files_not_compared": {k: {"how_many": len(v), "paths": v} for k, v in not_cmp.items()},
              "rows": {c.name: c.rows for c in comps}}
    with open(os.path.join(out_folder, "comparison.json"), "w") as f:
        json.dump(report, f, indent=1)
        f.write("\n")
    lines = ["# Comparison of the independent recomputation with the pipeline's analysis files", "",
             "Run folder: `%s`" % run_folder, "",
             "Tolerance: numbers 1e-9 relative; words, counts and classes exact.", "",
             "| Kind | Compared | Differing | Of them with a cause known in advance |", "|---|---|---|---|"]
    for k in ("number", "count", "word"):
        lines.append("| %s | %d | %d | %d |" % (k, summary[k]["compared"], summary[k]["differing"],
                                                summary[k]["of_them_with_a_cause_known_in_advance"]))
    lines += ["", "## Per file", "", "| File | Numbers | Counts | Words | Differing |", "|---|---|---|---|---|"]
    for c in comps:
        s = summarise([c])
        lines.append("| %s | %d | %d | %d | %d |" % (c.name, s["number"]["compared"], s["count"]["compared"], s["word"]["compared"],
                                                    sum(s[k]["differing"] for k in ("number", "count", "word"))))
    lines += ["", "## Differences", ""]
    if not diffs:
        lines.append("None.")
    for d in diffs:
        extra = "" if "absolute_difference" not in d else " (absolute difference %.3g)" % d["absolute_difference"]
        if "cause_known_in_advance" in d:
            extra += " -- cause known in advance: " + KNOWN[d["cause_known_in_advance"]]
        lines.append("- `%s` `%s` [%s]: pipeline `%s`; recomputation `%s`%s" % (d["file"], d["what"], d["kind"],
                                                                             _short(d["pipeline"]), _short(d["recomputation"]), extra))
    lines += ["", "## Entries of the pipeline's files that were not compared", "",
              "Sentences, notes, versions and checksums of scripts are left out of this list by rule; the paths below are the rest.", ""]
    for k, v in not_cmp.items():
        groups = {}
        for p in v:
            parts = p.strip("/").split("/")
            key = "/".join(parts[:3]) if parts[0] in ("no_verdict", "horizon") else "/".join(parts[:2])
            groups[key] = groups.get(key, 0) + 1
        lines.append("- **%s**: %d entries%s" % (k, len(v), "" if not v else ": " + "; ".join("%s (%d)" % kv for kv in sorted(groups.items()))))
    if missing:
        lines += ["", "## Pipeline files missing", ""] + ["- `%s`" % m for m in missing]
    lines += ["", "## Every row", "", "All rows, equal or not, stand in `comparison.json` under `rows`.", ""]
    with open(os.path.join(out_folder, "comparison.md"), "w") as f:
        f.write("\n".join(lines))
    return report
