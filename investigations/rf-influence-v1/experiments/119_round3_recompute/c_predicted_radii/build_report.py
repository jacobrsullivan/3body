#!/usr/bin/env python
"""Round 3, protocol 8.4 step 5 (c): writes REPORT.md from the files of this recomputation.

Reads own_values.jsonl, own_values_pass2.jsonl, comparison_first_pass.json, comparison_pass2.json,
explain.json, cheap_checks.json, input_checks.json, basis_sensitivity.json, selection_order.json.
Every number of the report is taken from those files; the prose is fixed text of this script.

Run:  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B \
        experiments/119_round3_recompute/c_predicted_radii/build_report.py
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results" / "110_round3_test" / "recompute" / "c_predicted_radii"
CODE = Path(__file__).resolve().parent
SETS = ["A", "D", "C2", "L", "H", "U"]
QS = ("rho_geo", "E_perp", "P")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def g(x, n=10):
    return "none" if x is None else f"{x:.{n}g}"


def e(x):
    return "none" if x is None else f"{x:+.1e}"


def pct(x):
    return f"{100 * x:+.2f} %"


def main():
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "REPORT.md"
    c1 = json.load(open(OUT / "comparison_first_pass.json"))
    c2 = json.load(open(OUT / "comparison_pass2.json"))
    ex = json.load(open(OUT / "explain.json"))
    ch = json.load(open(OUT / "cheap_checks.json"))
    ic = json.load(open(OUT / "input_checks.json"))
    bs = json.load(open(OUT / "basis_sensitivity.json"))
    so = json.load(open(OUT / "selection_order.json"))
    r1 = {(r["set"], r["orbit_id"]): r for r in c1["rows"]}
    r2 = {(r["set"], r["orbit_id"]): r for r in c2["rows"]}
    keys = list(r1)
    assert keys == list(r2) and len(keys) == 60

    def worst(comp, q, var):
        return comp["largest_relative_difference"][f"{q}|{var}"]

    out1_own = [o for o in c1["outside_tolerance"] if o["variant"] == "own"]
    out1_fro = [o for o in c1["outside_tolerance"] if o["variant"] == "frozen"]
    out2_own = [o for o in c2["outside_tolerance"] if o["variant"] == "own"]
    out2_fro = [o for o in c2["outside_tolerance"] if o["variant"] == "frozen"]
    own_orbits = sorted({(o["set"], o["orbit_id"]) for o in out1_own}, key=keys.index)
    a = ex["a_frozen_basis_two_passes"]
    b = ex["b_against_full_precision_rows"]
    c = ex["c_five_own_bases"]
    d = ex["d_own_basis_turned_at_every_phase"]
    ein = ex["e_inputs"]
    f = ex["f_own_basis_P_shift_in_decades"]
    flips = ex["f_cap_flag_differs_with_own_basis"]
    nout = c["n_values_more_than_5_percent_from_script_per_own_basis"]
    L = []
    w = L.append

    w("# Round 3, independent recomputation, step 5 (c): the predicted radii of the earliest 10 in-scope orbits of each set")
    w("")
    w("Label `c_predicted_radii`. Protocol: `PROTOCOL_ROUND3.md`, section 8.4, step 5 (c). Written by an agent that wrote "
      "neither the pipeline nor the analysis script. This file is built by `build_report.py` from the JSON files beside it; "
      "every number below is in one of them at full precision.")
    w("")
    w("## 1. Result in brief")
    w("")
    w(f"- **60 orbits recomputed** (10 per set, sets A, D, C2, L, H, U), five quantities each: kappa_exact, rho_S2, rho_geo, E_perp, P.")
    w(f"- **kappa_exact and rho_S2 (tolerance 1e-5): all 120 values inside.** Largest relative difference "
      f"{abs(worst(c1, 'kappa_exact', 'own')['rel']):.1e} (kappa_exact) and {abs(worst(c1, 'rho_S2', 'own')['rel']):.1e} (rho_S2), "
      f"already in the first pass, which was written from the protocol text alone.")
    w(f"- **Frozen basis on the pipeline's states (tolerance 1e-9): all 180 values of rho_geo, E_perp and P inside.** "
      f"Largest relative difference {abs(worst(c2, 'rho_geo', 'frozen')['rel']):.1e} (rho_geo), "
      f"{abs(worst(c2, 'E_perp', 'frozen')['rel']):.1e} (E_perp), {abs(worst(c2, 'P', 'frozen')['rel']):.1e} (P). "
      f"This needed a second pass: see the next point.")
    w(f"- **A finding on the way (first pass).** With the frozen basis function on states that I integrated from the protocol "
      f"text, all 180 values lay outside 1e-9: up to {abs(worst(c1, 'rho_geo', 'frozen')['rel']):.1e} in rho_geo and P and "
      f"{abs(worst(c1, 'E_perp', 'frozen')['rel']):.1e} in E_perp. Cause, shown in section 6.1: the text does not fix the last digits "
      f"of the phase times, and the frozen basis function turns a change of a state in its last bit into a rotation of the "
      f"basis by tens of degrees. With the pipeline's arithmetic of the phase times (five lines taken from the frozen code "
      f"after the first pass was on disk) the difference is gone.")
    w(f"- **Own basis of the reduced normal space (tolerance 5 %): {len(out1_own)} of 180 values outside, on {len(own_orbits)} of 60 "
      f"orbits.** Largest: rho_geo and P {pct(worst(c1, 'rho_geo', 'own')['rel'])} ({worst(c1, 'rho_geo', 'own')['set']}, "
      f"`{worst(c1, 'rho_geo', 'own')['orbit_id']}`), E_perp {pct(worst(c1, 'E_perp', 'own')['rel'])} "
      f"({worst(c1, 'E_perp', 'own')['set']}, `{worst(c1, 'E_perp', 'own')['orbit_id']}`). Sets A and C2: none outside. "
      f"Explanation, with numbers, in section 6.2: the registered cloud of 128 directions is fixed in the coordinates of the "
      f"basis, so another basis is another cloud; five own bases differ from each other by a median of "
      f"{100 * c['spread_of_the_five_own_bases_over_script']['rho_geo']['median']:.1f} % and up to "
      f"{100 * c['spread_of_the_five_own_bases_over_script']['rho_geo']['max']:.1f} % in rho_geo. I did not change my basis to "
      f"reach agreement. **The registered tolerance of 5 % is not met by this variant; the script's numbers are not shown wrong by it.**")
    w("- **Checks on all in-scope orbits of all six sets: all hold.** P = PE = min(rho_geo, 1.41 / E_perp) to 1e-12 on "
      + ", ".join(f"{ch[s]['primary']['n_in_scope']} ({s})" for s in SETS)
      + " orbits; the cap binds on " + ", ".join(f"{ch[s]['cap_binds']['from_columns_rho_geo_and_E_perp']} of {ch[s]['cap_binds']['of_in_scope']} ({s})" for s in SETS)
      + ", as `LOGBOOK.md` entry 20 says; the scope flags follow from the scope columns by the conditions of section 4 on every row.")
    w("- No verdict is computed in this part (verdicts: not applicable).")
    w("")
    w("## 2. What was and what was not recomputed")
    w("")
    w("**Recomputed with my own code, from the stored preparation rows (`prep.jsonl`):**")
    w("")
    w("- the stretched time, the 2,048 phases and their weights (section 3.2, steps 1 and 3), from my own integration of the stored state with the frozen integrator;")
    w("- the states and the Jacobians of the flow at the phases (step 2), the monodromy matrix M = R(-theta) Phi(T), the two mode vectors and their scaling (step 4);")
    w("- the mode projections c_j(phi) (step 5) in two variants of the basis B: (1) my own basis of the reduced normal space, built from the conditions of the text; (2) the frozen function `rfi.neighbourhood.normal_basis`;")
    w("- kappa_exact (step 6); rho_S2 (section 3.6, comparator C1);")
    w("- K and m by calculation A of section 3.2 (own implementation);")
    w("- the lines, the rays, the levels and rho_geo (section 3.3); the shape points, the excursion of every ray and E_perp (section 3.4); P = min(rho_geo, 1.41 / E_perp).")
    w("")
    w("**Not recomputed (taken as stored, or left out):**")
    w("")
    w("- **The stability angles omega, the Krein signs sigma, the twist matrix tau and the action unit** (field `twist` of the preparation row, from the frozen `rfi.normal_form.analyse`). They are inputs here. What I checked of them: "
      f"the stored angles are eigenvalue angles of my monodromy matrix (largest distance {ein['eigenvalue_distance_max']:.1e}); the sign of Omega(Re v, Im v) of my mode vectors equals the stored Krein signs on {ein['sigma_from_Omega_equals_stored_on']} of 60 orbits; "
      f"the stored tau is symmetric; the action unit equals T x |energy| to {ein['action_unit_vs_T_times_abs_energy_max_rel']:.0e}. The twist matrix itself (the normal form of degree 3) is not rebuilt.")
    w(f"- **The scales ell and u and the reference state**: taken from the field `orb` of the preparation row, as the task says. Checked: my own average over 4,096 samples gives ell and u to {max(ein['ell_recomputed_vs_stored_max_rel'], ein['u_recomputed_vs_stored_max_rel']):.0e}. The preparation itself (refinement of the state, labels, verdicts) is not recomputed.")
    w("- **K and m by calculations B and C**: not recomputed. My calculation A gives the K and m of the column `K`, `m_1`, `m_2` for all 60 orbits (K = 3, m = (2, 1) for the ten orbits of set D; K = 1 elsewhere).")
    w("- **The pipeline's own states.** No file of the test run stores the states at the 2,048 phases. For variant (2) I could not read them; I recomputed them with the frozen integrator. In the first pass I did this from the text; in the second pass with the pipeline's arithmetic of the phase times, read from `r3_predict.mode_projections` after the first pass. That the states are then the pipeline's own is not shown directly; it is inferred from the agreement to 4e-15 of all 300 values and from "
      f"{b['rho_geo']['n_equal_bit_for_bit']} of 60 values of rho_geo that equal the full-precision rows of `predict.jsonl` bit for bit (section 5).")
    w("- **The secondary readings** (PN, PEN, rho_cov, rho_cov_c, rho_self, aLb, rho_geo_dense, P_dense, E_perp_dense, rho_geo_K1, rho_first_prim, NN, C3, L, the strata): not recomputed. One diagnostic of section 6.2 touches the dense columns; it is no recomputation of them.")
    w("- **Orbits beyond the earliest 10 in-scope orbits of each set**: no radius recomputed; only the checks of section 7.")
    w("- **The third line of the seal** (digest of the preparation rows) was recomputed as a check of my inputs (section 4); the seals themselves belong to part (a).")
    w("")
    w("## 3. Which orbits: \"the earliest 10 in-scope orbits in selection order\"")
    w("")
    w("Determined in two ways that must agree: (i) `selection.json`: the entries with `selected` = true and `group` = \"in_scope\", in the order of the key `walk_index` (the entries of the file are in strictly increasing `walk_index`); "
      "(ii) `predictions.csv`: the rows with `in_scope` = 1, in file order. The rows of `predictions.csv` are the selected entries of `selection.json` in the same order in all six sets. The two readings give the same list of in-scope orbits in every set, so the earliest ten are the same.")
    w("")
    w("| Set | in-scope orbits | `walk_index` of the earliest 10 |")
    w("|---|---|---|")
    for s in SETS:
        w(f"| {s} | {so[s]['n_in_scope_selection_json']} | {', '.join(str(x) for x in so[s]['walk_index_of_the_earliest'])} |")
    w("")
    w("## 4. Inputs")
    w("")
    w("Per orbit, from its row of `prep.jsonl`: `orb.masses`, `orb.state0`, `orb.period`, `orb.relative_rotation`, `orb.ell`, `orb.u`; `twist.omega`, `twist.sigma`, `twist.tau`, `twist.action_unit`. "
      "The row also holds `twist.period`, `twist.relative_rotation` and `twist.state0`, which differ from the `orb` values in the last digits (the normal-form code refines them); I used the `orb` values, which are those of the columns `T` and `relative_rotation` of `predictions.csv`. No catalogue data were loaded.")
    w("")
    w("The inputs are the sealed files: for every set the SHA-256 of `predictions.csv` and of `selection.json` and the digest of the preparation rows of the selected orbits (rule read in `r3_lib.prep_digest`, recomputed with my own lines) equal the three lines of `predictions.sha256`, and the SHA-256 of those three lines equals the seal in the file and in `LOGBOOK.md` entry 20 "
      f"({'all six: yes' if all(ic[s]['all_three_equal_the_recorded'] and ic[s]['seal_equal'] for s in SETS) else 'NOT all six'}; `input_checks.json`). "
      "The digest covers the field `orb` only. The field `twist`, from which the predictions take omega, sigma, tau and the action unit, is not under it; those values stand in columns of `predictions.csv` with 15 significant digits, and for the 60 orbits the values I used equal those columns to "
      f"{max(ic[s]['twist_and_orbit_inputs_of_the_10_orbits_vs_csv_columns_max_rel'] for s in SETS):.0e}.")
    w("")
    w("## 5. Method")
    w("")
    w("**Own implementation** (`experiments/119_round3_recompute/c_predicted_radii/recompute_c.py`), written from sections 2, 3.2, 3.3, 3.4, 3.6 and Appendix A of the protocol before any file of `experiments/110_round3_test` was opened. Registered numbers typed in from Appendix A: f_1 = f_2 = 0.25, f_3 = 0.5, f_4 = 1, C_E = 1.41, 128 directions of seed [20261228, 1], every 2nd of 2,048 phases, 180 directions of E_perp, turning-point floor 1e-6, K from 1 to 6, mismatch below 1e-4.")
    w("")
    w("From the frozen library I used three building blocks: `rfi.dynamics.propagate` (flow on a time grid, tolerance 1e-18), `rfi.dynamics.integrator(2, 1)` (flow with the variational equations of order 1), and, for variant (2) only, `rfi.neighbourhood.normal_basis`. I checked the layout of the Jacobian against finite differences. Nothing was imported or copied from `r3_candidates.py`, `r3_predict.py`, `r3_caps.py`, `r3_workers.py` or a generator module.")
    w("")
    w("Steps, per orbit:")
    w("")
    w("1. Orbit at 32,768 equal time steps; g = (sum of r_ij^-2)^(-3/4); stretched time by the trapezoid sum of dt / g; 2,048 phases equally spaced in the stretched time; their times by linear interpolation.")
    w("2. States X and Jacobians Phi at the phase times and at T, in one run of the variational integrator. Weights w proportional to g at X, normalised.")
    w("3. M = R(-theta) Phi(T); for j = 1, 2 the eigenvector with eigenvalue nearest exp(2 pi i omega_j) among those not taken, scaled to |Omega(Re v, Im v)| = 1/2.")
    w("4. c_j(phi) = B^T J Phi v_j. Variant (1): B from my own construction: the six gradient conditions and the two orthogonality conditions of the text are written in coordinates in which the scale-free norm is Euclidean; a fixed 12 x 4 matrix (seed [119, 3], my choice) is projected onto their null space and made orthonormal by a QR step. Variant (2): B from the frozen function. Both bases span the same space (checked: B_own^T G B_frozen is orthogonal to "
      f"{ein['span_defect_frozen_against_own_max']:.0e}) and are orthonormal to {ein['basis_orthonormality_defect_max']:.0e}.")
    w("5. kappa_exact = sum of w (|c_1|^2 + |c_2|^2) / 4 over the 2,048 phases. rho_S2 by section 3.6.")
    w("6. K and m by calculation A. Lines by section 3.3 step 1 (20 vectors, admitted whole numbers, both sides, one line per reduced triple with the lowest order). Rays: 128 directions x 1,024 phases, weight w. Level of a ray: largest (g . a) / f_order. rho_geo: level at cumulated weight 1/2 x (1 - 1e-12) of the rays in decreasing order (stable sort), to the power -1/2.")
    w("7. Shape points (h_1, h_2) at every phase that is no turning point and for 180 directions; A = 2 x the largest a_1 h_1 + a_2 h_2 over all points (I take the maximum over the points that no other point exceeds in both coordinates, which is the same maximum exactly); E_perp by the rule of step 6. P = min(rho_geo, 1.41 / E_perp).")
    w("")
    w("**Order of the work, with checksums** (protocol: no frozen prediction file is opened before the first-pass numbers are on disk).")
    w("")
    w("| Step | File | SHA-256 |")
    w("|---|---|---|")
    w(f"| first-pass code | `recompute_c.py` | `{sha(CODE / 'recompute_c.py')}` |")
    w(f"| first-pass numbers, written before `r3_predict.py`, `r3_candidates.py`, `r3_caps.py` were opened | `own_values.jsonl` | `{sha(OUT / 'own_values.jsonl')}` |")
    w(f"| which orbits | `selection_order.json` | `{sha(OUT / 'selection_order.json')}` |")
    w(f"| first comparison with `predictions.csv` | `comparison_first_pass.json` | `{sha(OUT / 'comparison_first_pass.json')}` |")
    w(f"| second-pass code, written after the frozen files were read | `recompute_c_pass2.py` | `{sha(CODE / 'recompute_c_pass2.py')}` |")
    w(f"| second-pass numbers | `own_values_pass2.jsonl` | `{sha(OUT / 'own_values_pass2.jsonl')}` |")
    w(f"| second comparison | `comparison_pass2.json` | `{sha(OUT / 'comparison_pass2.json')}` |")
    w("")
    w("After the first comparison I read `r3_predict.py` (functions `mode_projections`, `_record_modes`, `candidate_radii`, `capped_radii`, `predict_orbit`, `scope_flags`), `r3_candidates.py` (`ray_amplitudes`, `radius_at_share`, `primitive_lines`, `rho_geo`, `twist_reach`, `rho_S2`), `r3_caps.py` (`half_weight_level`, `E_perp`, `shape_points`, `e_perp_checked`) and `r3_lib.prep_digest`. "
      "**The second pass changes one thing**: the arithmetic of the phase times follows `mode_projections` to the last bit (stretched time and interpolation in fractions of the period, sorted distinct fractions times T). Every other line is the code of the first pass, imported unchanged. I found no place where the frozen code computes something else than sections 3.2 to 3.4 and 3.6 say.")
    w("")
    w("Bit-for-bit comparison of the second pass (frozen basis) with the full-precision rows of `predict.jsonl` (`predictions.csv` holds 15 significant digits and equals those rows to that precision):")
    w("")
    w("| Quantity | equal bit for bit | largest difference, units of the last place |")
    w("|---|---|---|")
    for q in ("kappa_exact", "rho_S2", "S2", "rho_geo", "E_perp", "P"):
        w(f"| {q} | {b[q]['n_equal_bit_for_bit']} of {b[q]['of']} | {b[q]['largest_difference_in_units_of_the_last_place']:.0f} |")
    w("")
    w(f"The pair (k, k0, mode) behind S2 is the pair of the column `S2_pair` on 60 of 60 orbits: {'yes' if b['S2_pair_equal'] else 'NO'}.")
    w("")
    w("## 6. Differences and their explanations")
    w("")
    w("### Largest relative difference per quantity (60 orbits)")
    w("")
    w("| Quantity | tolerance | own basis (first pass) | frozen basis, my phase times (first pass) | frozen basis, pipeline's phase times (second pass) |")
    w("|---|---|---|---|---|")
    for q, tol in (("kappa_exact", "1e-5"), ("rho_S2", "1e-5"), ("rho_geo", "5 % / 1e-9"), ("E_perp", "5 % / 1e-9"), ("P", "5 % / 1e-9")):
        w(f"| {q} | {tol} | {e(worst(c1, q, 'own')['rel'])} ({worst(c1, q, 'own')['set']}) | {e(worst(c1, q, 'frozen')['rel'])} ({worst(c1, q, 'frozen')['set']}) | {e(worst(c2, q, 'frozen')['rel'])} ({worst(c2, q, 'frozen')['set']}) |")
    w("")
    w("Per set (largest absolute relative difference over the 10 orbits):")
    w("")
    w("| Set | rho_geo, own | E_perp, own | P, own | rho_geo, frozen 1st | E_perp, frozen 1st | P, frozen 1st | rho_geo, frozen 2nd | E_perp, frozen 2nd | P, frozen 2nd |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for s in SETS:
        cells = [f"{abs(c1['largest_relative_difference_per_set'][f'{s}|{q}|own']):.1e}" for q in QS]
        cells += [f"{a[f'{q}|{s}']['first_pass_own_phase_times_max']:.1e}" for q in QS]
        cells += [f"{a[f'{q}|{s}']['second_pass_pipeline_phase_times_max']:.1e}" for q in QS]
        w(f"| {s} | " + " | ".join(cells) + " |")
    w("")
    w(f"Values outside tolerance: first pass, own basis {len(out1_own)}; first pass, frozen basis {len(out1_fro)}; second pass, frozen basis {len(out2_fro)}; second pass, own basis {len(out2_own)} "
      f"(the own basis gives the same numbers in both passes to a relative 2e-12). kappa_exact and rho_S2: none in any pass.")
    w("")
    w("### 6.1 First pass, frozen basis on my own states: 180 values outside 1e-9. Explained; gone in the second pass")
    w("")
    w(f"**What differed.** rho_geo, E_perp and P of all 60 orbits, by a median of {a['rho_geo|all']['first_pass_median']:.1e} (rho_geo), {a['E_perp|all']['first_pass_median']:.1e} (E_perp) and at most {a['rho_geo|all']['first_pass_own_phase_times_max']:.1e}. "
      f"kappa_exact and rho_S2, which do not depend on the basis, agreed to {a['kappa_exact|all']['first_pass_own_phase_times_max']:.0e} in the same pass, so the states, the Jacobians, the mode vectors and the weights were right.")
    w("")
    w("**Cause.** Section 3.2 step 1 says \"the time of each phase is read by linear interpolation between the steps\". I interpolated in units of time. The pipeline interpolates in fractions of the period and multiplies by T. The two give phase times that differ in the last digits "
      f"(largest difference {a['phase_times']['largest_difference_over_T']:.0e} of a period; between {a['phase_times']['n_phase_times_differing_first_vs_second_pass_min']} and {a['phase_times']['n_phase_times_differing_first_vs_second_pass_max']} of the 2,048 times differ per orbit), and states that differ by at most " + f"{max(bs[s]['largest_state_difference_between_the_two_sets_of_phase_times'] for s in SETS):.0e}" + " on the six orbits of the table below. "
      "The frozen basis function returns the last four right singular vectors of the 8 x 12 matrix of conditions, that is, a basis of its null space. The null space belongs to a four-fold singular value 0, so every orthonormal basis of it is a correct answer, and which one the library returns is decided by rounding (the eight other singular values are also equal in pairs and in a group of four; table below). Measured on the earliest in-scope orbit of each set (`basis_sensitivity.json`):")
    w("")
    w("| Set | orbit | largest state difference | phases with bitwise equal states | phases where the frozen basis differs by more than 1e-6 | of them with equal states | my own basis: largest entry difference | the eight non-zero singular values of the conditions at one phase |")
    w("|---|---|---|---|---|---|---|---|")
    for s in SETS:
        x = bs[s]
        sv = ", ".join(f"{v:.4f}" for v in x["singular_values_of_the_conditions_at_one_phase"])
        w(f"| {s} | `{x['orbit_id']}` | {x['largest_state_difference_between_the_two_sets_of_phase_times']:.1e} | {x['n_phases_with_bitwise_equal_states']} | "
          f"{x['frozen_basis']['n_phases_where_the_basis_differs_by_more_than_1e-6']} of 2048 | {x['frozen_basis']['of_them_with_bitwise_equal_states']} | {x['own_basis']['largest_entry_difference']:.1e} | {sv} |")
    w("")
    w("Where the two states are bitwise equal the frozen basis is equal; where they differ in the last bits it is turned by tens of degrees (entries change by order 1). Moving one coordinate of one state by one unit in the last place changes the frozen basis by more than 1e-6 for "
      + ", ".join(f"{bs[s]['one_unit_in_the_last_place_in_one_coordinate_changes_the_frozen_basis_by_more_than_1e-6_for']} ({s})" for s in SETS)
      + ". My own basis changes by 1e-10 or less under the same change of the states. The cloud of 128 directions is fixed in the coordinates of the basis, so a turned basis at a phase is a turned cloud at that phase, and rho_geo and E_perp move by a few parts in a thousand.")
    w("")
    w("**Second pass.** With the pipeline's arithmetic of the phase times, and nothing else changed, the frozen basis gives rho_geo, E_perp and P of all 60 orbits to "
      f"{max(a[f'{q}|all']['second_pass_pipeline_phase_times_max'] for q in QS):.1e} or better (tolerance 1e-9).")
    w("")
    w("**What this means.** (a) The text of section 3.2 determines rho_geo, E_perp and P to a few parts in a thousand and not further; the frozen code determines them to the last digits, on this machine and environment. The protocol says so in outline (section 9: another build or machine \"can change integration steps and the last digits of the basis of the reduced normal space\", and with the basis \"the trailing digits of rho_geo, E_perp and P (up to about 3 %; section 10.8)\"; Appendix B: \"the basis of the reduced normal space, which rounding decides\"). Two things are sharper than that wording: the basis changes by a rotation of order 1 and not in its last digits, and it does so on one machine and environment as soon as a state changes in its last bit. The size I measured in the radii for a change in the last digits of the phase times is "
      f"up to {100 * a['rho_geo|all']['first_pass_own_phase_times_max']:.2f} %. (b) The tolerance 1e-9 of step 5 (c) can be reached only by a recomputation that reproduces the pipeline's states to the last bit, which the text alone does not allow; I had to take the arithmetic of the phase times from the frozen code. Both values of every orbit are in the tables of section 9 (columns \"frozen, my times\" and \"frozen, pipeline's times\").")
    w("")
    w("### 6.2 Own basis: values outside 5 %. Explained by the dependence on the basis; not removed")
    w("")
    w(f"**What differs.** {len(out1_own)} of 180 values on {len(own_orbits)} of 60 orbits:")
    w("")
    w("| Set | # | orbit | quantity | script | mine (own basis) | relative difference |")
    w("|---|---|---|---|---|---|---|")
    for o in out1_own:
        w(f"| {o['set']} | {o['pos'] + 1} | `{o['orbit_id']}` | {o['quantity']} | {g(o['script'])} | {g(o['mine'])} | {pct(o['rel'])} |")
    w("")
    w("P is outside wherever the quantity that sets it is outside (rho_geo, or E_perp where the cap binds).")
    w("")
    w("**Why I conclude that this is the basis and not an error of the script or of my code.**")
    w("")
    w("1. The same code of mine, with only the function that returns the basis exchanged, reproduces the script to 4e-15 (section 6.1). Everything except the basis is therefore the same calculation.")
    w(f"2. kappa_exact, which sums |c_j|^2 over the same phases and does not depend on the basis, agrees to {abs(worst(c1, 'kappa_exact', 'own')['rel']):.0e} with my own basis.")
    w("3. Other own bases move the numbers as much. I repeated the own-basis reading with four more fixed seed matrices (`own_values_pass2.jsonl`, key `diagnostics`). Number of the 60 orbits with a value more than 5 % from the script, per own basis (seed [119, 3] first): "
      f"rho_geo {', '.join(str(x) for x in nout['rho_geo'])}; E_perp {', '.join(str(x) for x in nout['E_perp'])}; P {', '.join(str(x) for x in nout['P'])}. "
      f"The five own bases differ from each other (largest minus smallest, over the script's value) by a median of {100 * c['spread_of_the_five_own_bases_over_script']['rho_geo']['median']:.1f} % in rho_geo and {100 * c['spread_of_the_five_own_bases_over_script']['E_perp']['median']:.1f} % in E_perp, at most "
      f"{100 * c['spread_of_the_five_own_bases_over_script']['rho_geo']['max']:.1f} % and {100 * c['spread_of_the_five_own_bases_over_script']['E_perp']['max']:.1f} %; the spread exceeds 5 % on {c['spread_of_the_five_own_bases_over_script']['rho_geo']['n_above_0.05']} (rho_geo) and {c['spread_of_the_five_own_bases_over_script']['E_perp']['n_above_0.05']} (E_perp) of 60 orbits. "
      f"The script's value lies inside the range of my five values on {c['n_orbits_where_script_lies_inside_the_range_of_the_five_own_bases']['rho_geo']} (rho_geo) and {c['n_orbits_where_script_lies_inside_the_range_of_the_five_own_bases']['E_perp']} (E_perp) of 60 orbits. No fixed own basis can be expected to stay inside 5 % on all 60.")
    w("4. A basis without any relation between neighbouring phases (my own basis turned at every phase by its own random orthogonal matrix; two such draws) gives values that agree with each other to a median of "
      f"{100 * d['rho_geo']['two_turned_bases_against_each_other']['median']:.2f} % (rho_geo) and with the script's dense columns `rho_geo_dense`, `E_perp_dense`, `P_dense` (512 directions on all phases) to a median of {100 * d['rho_geo']['turned_basis_vs_script_dense_column']['median_abs']:.2f} %, {100 * d['E_perp']['turned_basis_vs_script_dense_column']['median_abs']:.2f} %, {100 * d['P']['turned_basis_vs_script_dense_column']['median_abs']:.2f} % "
      f"(largest {100 * d['rho_geo']['turned_basis_vs_script_dense_column']['max_abs']:.1f} %, {100 * d['E_perp']['turned_basis_vs_script_dense_column']['max_abs']:.1f} %, {100 * d['P']['turned_basis_vs_script_dense_column']['max_abs']:.1f} %). The script's registered reading differs from its own dense reading by a median of "
      f"{100 * d['rho_geo']['script_registered_vs_script_dense_column']['median_abs']:.1f} % and up to {100 * d['rho_geo']['script_registered_vs_script_dense_column']['max_abs']:.1f} % on these 60 orbits. So the quantity itself is reproduced with an independent basis once the cloud is dense; what moves by more than 5 % is the reading with 128 directions held fixed in a smooth basis.")
    w("5. The protocol states the dependence: section 10.8, \"rho_geo depends on its fixed cloud of 128 directions by more than 10 % on 12 of 120 development orbits recomputed (largest factor 1.67)\" and \"E_perp changes ... by at most 13 % with other clouds\". A tolerance of 5 % for a recomputation with another basis is narrower than these two statements.")
    w("")
    w("**Size against the bars.** Shift of P with my own basis against the script, in decades (the bars on the median of x are 0.1 to 0.3 decades):")
    w("")
    w("| Set | median of log10(P own / P script) | largest size | own above script |")
    w("|---|---|---|---|")
    for s in SETS:
        w(f"| {s} | {f[s]['median_log10_own_over_script']:+.4f} | {f[s]['max_abs_log10']:.4f} | {f[s]['n_own_above_script']} of {f[s]['of']} |")
    w("")
    w(f"The shift has a direction within a family (set U: my P is above the script's on {f['U']['n_own_above_script']} of 10 orbits; set D: below on {10 - f['D']['n_own_above_script']} of 10). It is 10 orbits per set and no statistic of the test; I report it because a reader who rebuilds the rule with another basis will see it.")
    w("")
    if flips:
        w("**One flag changes with the basis.** " + "; ".join(
            f"Set {x['set']}, `{x['orbit_id']}`: the script has the cap binding (rho_geo {g(x['script_rho_geo'], 6)}, cap {g(x['script_cap_E'], 6)}); with my own basis rho_geo is {g(x['own_rho_geo'], 6)} and the cap {g(x['own_cap_E'], 6)}, so the cap does not bind" for x in flips)
          + ". P itself differs by " + ", ".join(pct(r1[(x['set'], x['orbit_id'])]['q']['P']['own']['rel']) for x in flips) + " there, inside the tolerance. With the frozen basis the flag equals the script's on 60 of 60.")
        w("")
    w("**Standing under section 8.6, as I read it.** Neither difference is a difference in a measured radius, a bar statistic or a verdict (the three cases that step 5 names as deviations), and I found no place where the text of sections 3.2 to 3.4 and the frozen code compute different things. The first (6.1) is a place where the text does not determine the number to the registered 1e-9. The second (6.2) is a registered tolerance (5 %) that this recomputation did not meet on 20 values. Both are reported here with both values. Whether either is entered as a deviation is the coordinator's decision; I entered nothing in `LOGBOOK.md` or `DEVIATIONS.md`.")
    w("")
    w("## 7. Checks on all in-scope orbits of the six sets (`cheap_checks.json`)")
    w("")
    w("| Set | in-scope orbits | P = PE (largest rel. diff.) | P = min(rho_geo, 1.41 / E_perp) (largest rel. diff.) | cap binds, from rho_geo and E_perp | column `PE_binds` | `LOGBOOK.md` entry 20 | rows where the scope flags differ | walked candidates checked, differing |")
    w("|---|---|---|---|---|---|---|---|---|")
    for s in SETS:
        p, cb, sc, wk = ch[s]["primary"], ch[s]["cap_binds"], ch[s]["scope_predictions_csv"], ch[s]["scope_all_walked_candidates"]
        nd = sc["n_rows_where_flags_differ_using_csv_angles"] + sc["n_rows_where_flags_differ_using_prep_angles"] + sc["n_rows_where_in_scope_is_not_the_conjunction_of_the_five_columns"] + sc["n_rows_where_group_differs"]
        w(f"| {s} | {p['n_in_scope']} | {p['largest_rel_difference_P_vs_PE']:.1e} | {p['largest_rel_difference_P_vs_min_rho_geo_and_1.41_over_E_perp']:.1e} | {cb['from_columns_rho_geo_and_E_perp']} | {cb['from_column_PE_binds']} | {cb['logbook_entry_20']} | {nd} of {sc['n_rows_checked']} | {wk['n_checked']}, {wk['n_where_flags_or_group_differ']} |")
    w("")
    w("- P, PE, rho_geo and E_perp are read from `predictions.csv` (15 significant digits); the tolerance is 1e-12. No in-scope orbit has an abstaining or an infinite P.")
    w("- \"The cap binds\": 1.41 / E_perp strictly below rho_geo. The count from the two columns equals the count of the column `PE_binds` and the statement of `LOGBOOK.md` entry 20 in all six sets (37 of 64 in L, 4 of 64 in H, none in A, D, C2, U).")
    w("- Scope: for every row of `predictions.csv` (in scope or not) I recomputed the five conditions of section 4 from the columns `verdict`, `twist_status`, `omega_1`, `omega_2`, `K`, `m_1`, `m_2`, `n_periods`, and again with the angles of the preparation row at full precision: (1) verdict \"stable\"; (2) twist status \"ok\"; (3) no vector k of order 4 or less with k . omega equal to an admitted whole number in double precision; (4) both angles at least 0.003 from 0 and from 1/2; (5) N x min(omega_j, 1 - omega_j) >= 20 for both j. "
      "They equal the columns `scope_linearly_stable`, `scope_twist_ok`, `scope_off_line`, `scope_angle_margin`, `scope_turns`; `in_scope` is their conjunction; `out_of_scope_only_turns` is \"1 to 4 hold and 5 does not\"; the column `group` follows. For a linearly unstable orbit the pipeline leaves conditions 3 to 5 empty (no twist is computed), and the orbit is out of scope by condition 1. "
      "As an extra, the same check on every walked candidate, selected or not, from `predict.jsonl` and the groups of `selection.json`: no difference.")
    w("- Nearest in-scope orbit to a threshold (from the angles at full precision): angle margin minus 0.003: "
      + ", ".join(f"{ch[s]['scope_predictions_csv']['closest_in_scope_orbit_to_a_threshold']['angle_margin_minus_0.003']:.2g} ({s})" for s in SETS)
      + "; turns minus 20: " + ", ".join(f"{ch[s]['scope_predictions_csv']['closest_in_scope_orbit_to_a_threshold']['turns_minus_20']:.2g} ({s})" for s in SETS)
      + ". No scope decision hangs on the 15 digits of the csv.")
    w("")
    w("## 8. Other observations")
    w("")
    w(f"- All 60 orbits have exactly 2 turning points among the 2,048 phases, in my count and in the column `E_perp_turning_points`. None is reported apart for turning points.")
    w(f"- My integration closes the orbits to {ein['closure_of_my_integration_max']:.0e} or better (largest difference of the state after T, turned back by theta, from the starting state).")
    w("- The seal's third line fixes the reference state and the scales (`orb`) and not the field `twist` of the preparation row (section 4). The predictions do not depend on this, since the twist values are also columns of the sealed `predictions.csv`; a reader who recomputes from `prep.jsonl` should know that only part of the row is under the seal.")
    w("- I ran no pipeline entry point, no pytest and no git command; set no `RFI_UNSEAL_LOCKBOX`; opened nothing under `data/`; wrote only into `results/110_round3_test/recompute/c_predicted_radii/` and `experiments/119_round3_recompute/c_predicted_radii/`; read no file of another recomputation agent.")
    w("- Environment: `.env/bin/python` 3.12.16, heyoka 7.15.0, NumPy 2.5.5, on the campaign's machine. At most 3 processes.")
    w("")
    w("## 9. Tables per set: the 10 orbits, script value, my value, relative difference")
    w("")
    w("\"own\": my own basis, first pass (tolerance 5 % for rho_geo, E_perp, P). \"frozen, my times\": frozen basis function on states at my own phase times, first pass. \"frozen, pipeline's times\": frozen basis function on states at the pipeline's phase times, second pass (tolerance 1e-9). Values with 10 significant digits; full precision in `comparison_first_pass.json` and `comparison_pass2.json`. **Bold**: outside its tolerance, in the columns \"own\" (5 %) and \"frozen, pipeline's times\" (1e-9). The column \"frozen, my times\" lies outside 1e-9 in every row (section 6.1) and is not marked.")
    w("")
    for s in SETS:
        w(f"### Set {s}")
        w("")
        w("kappa_exact and rho_S2 (tolerance 1e-5; these do not depend on the basis; \"mine\" is the own-basis value of the first pass)")
        w("")
        w("| # | orbit | kappa_exact, script | mine | rel. diff. | rel. diff., second pass | rho_S2, script | mine | rel. diff. | rel. diff., second pass |")
        w("|---|---|---|---|---|---|---|---|---|---|")
        for k in keys:
            if k[0] != s:
                continue
            a1, a2 = r1[k]["q"], r2[k]["q"]
            w(f"| {r1[k]['pos'] + 1} | `{k[1]}` | {g(a1['kappa_exact']['script'])} | {g(a1['kappa_exact']['own']['mine'])} | {e(a1['kappa_exact']['own']['rel'])} | {e(a2['kappa_exact']['frozen']['rel'])} | "
              f"{g(a1['rho_S2']['script'])} | {g(a1['rho_S2']['own']['mine'])} | {e(a1['rho_S2']['own']['rel'])} | {e(a2['rho_S2']['frozen']['rel'])} |")
        w("")
        for q in QS:
            w(f"{q}")
            w("")
            w("| # | orbit | script | own | rel. diff. | frozen, my times | rel. diff. | frozen, pipeline's times | rel. diff. |")
            w("|---|---|---|---|---|---|---|---|---|")
            for k in keys:
                if k[0] != s:
                    continue
                a1, a2 = r1[k]["q"][q], r2[k]["q"][q]
                ro = pct(a1["own"]["rel"])
                if not a1["own"]["inside"]:
                    ro = f"**{ro}**"
                rf1 = e(a1["frozen"]["rel"])
                rf2 = e(a2["frozen"]["rel"])
                if not a2["frozen"]["inside"]:
                    rf2 = f"**{rf2}**"
                w(f"| {r1[k]['pos'] + 1} | `{k[1]}` | {g(a1['script'])} | {g(a1['own']['mine'])} | {ro} | {g(a1['frozen']['mine'])} | {rf1} | {g(a2['frozen']['mine'])} | {rf2} |")
            w("")
    w("## 10. Files and commands to rerun")
    w("")
    w("Code: `experiments/119_round3_recompute/c_predicted_radii/`. Outputs: `results/110_round3_test/recompute/c_predicted_radii/`. Every script reads the test run and writes only into the output folder; each refuses to overwrite a file that exists, so a rerun goes into an empty copy of the output folder or gives other file names with the options shown in the scripts.")
    w("")
    w("```")
    w("cd <campaign folder>")
    w("export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX")
    w("PY=.env/bin/python; X=experiments/119_round3_recompute/c_predicted_radii; O=results/110_round3_test/recompute/c_predicted_radii")
    w("$PY -B $X/recompute_c.py --workers 3                      # first pass  -> own_values.jsonl, selection_order.json   (about 1 minute)")
    w("$PY -B $X/compare_c.py --own $O/own_values.jsonl --tag first_pass          # -> comparison_first_pass.json / .md")
    w("$PY -B $X/recompute_c_pass2.py --workers 3                # second pass -> own_values_pass2.jsonl                   (about 2 minutes)")
    w("$PY -B $X/compare_c.py --own $O/own_values_pass2.jsonl --tag pass2         # -> comparison_pass2.json / .md")
    w("$PY -B $X/cheap_checks.py                                 # all rows of predictions.csv -> cheap_checks.json")
    w("$PY -B $X/input_checks.py                                 # inputs against the seals   -> input_checks.json")
    w("$PY -B $X/basis_sensitivity.py                            # section 6.1                -> basis_sensitivity.json")
    w("$PY -B $X/explain_c.py                                    # sections 5 and 6           -> explain.json")
    w("$PY -B $X/build_report.py                                 # this file")
    w("```")
    w("")
    w("| File | SHA-256 |")
    w("|---|---|")
    for p in sorted(CODE.glob("*.py")):
        w(f"| `{p.relative_to(ROOT)}` | `{sha(p)}` |")
    for p in sorted(OUT.iterdir()):
        if p.name != out_path.name and p.is_file():
            w(f"| `{p.relative_to(ROOT)}` | `{sha(p)}` |")
    w("")
    with open(out_path, "w") as fh:
        fh.write("\n".join(L))
    print("written", out_path, len(L), "lines")


if __name__ == "__main__":
    main()
