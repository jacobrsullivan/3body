"""Step 8. Small numbers quoted in the note and the report, each from stored columns or files.

  - ranges of the family labels that decide how near a family is to a problem of two degrees of
    freedom (mass ratio of the two light bodies in N2 and N3; eccentricity and mass parameter of
    the Lagrange sets);
  - the share of neighbours regular over 2,000 periods at the smallest measured distance
    (the statement of the KAM theorem concerns the limit of small distances);
  - CPU seconds stored by campaign 1 for the twist calculation per orbit (prep.jsonl, cpu_twist),
    for the prediction per orbit and for a neighbour run (timing.csv of the round-4 test sets),
    used for the cost column of the hypotheses.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import theory_lib as T

V1 = T.V2.parent / "rf-influence-v1"


def main():
    d, m = T.load_main()
    out = {}
    for g in ("G08_quasi_satellite", "G09_resonant"):
        s = m[m[T.GROUP] == g]
        r = np.minimum(s.lab_m_in, s.lab_m_out) / np.maximum(s.lab_m_in, s.lab_m_out)
        out[g] = {"n": len(s), "light_mass_ratio_min": float(r.min()), "light_mass_ratio_median": float(r.median()),
                  "light_mass_ratio_max": float(r.max()),
                  "smaller_light_mass_over_heavy_min": float(np.minimum(s.lab_m_in, s.lab_m_out).min()),
                  "mu_light_min": float(s.mu_light.min()), "mu_light_max": float(s.mu_light.max()),
                  "abs_eps_in_min": float(s.lab_eps_in.abs().min()), "abs_eps_in_max": float(s.lab_eps_in.abs().max())}
    s = m[m[T.GROUP] == "G05_lagrange"]
    out["G05_lagrange"] = {"n": len(s), "e_min": float(s.lab_e.min()), "e_max": float(s.lab_e.max()),
                           "beta_min": float(s.lab_beta.min()), "beta_max": float(s.lab_beta.max()),
                           "q_min": float(s.lab_q.min()), "q_max": float(s.lab_q.max()),
                           "mu_light_min": float(s.mu_light.min()), "mu_light_max": float(s.mu_light.max())}
    c = pd.read_csv(T.CURVES)
    c = c[(c.measurement == "main") & (c.horizon == 2000) & c.uid.isin(m.uid)]
    low = c.sort_values("rho").groupby("uid").first()
    low = low.join(m.set_index("uid")[[T.GROUP, "rho50"]])
    low["share"] = low.n_regular / low.n
    low["rho_over_rho50"] = low.rho / low.rho50
    out["share_regular_at_the_smallest_distance"] = {
        "orbits": int(len(low)), "all_neighbours_regular": int((low.share == 1).sum()),
        "share_at_least_0.9": int((low.share >= 0.9).sum()),
        "median_smallest_distance_over_rho50": float(low.rho_over_rho50.median()),
        "by_group_all_regular": {g: f"{int((s.share == 1).sum())} of {len(s)}" for g, s in low.groupby(T.GROUP)}}
    cpu = {}
    for S in ("K", "U4", "N2", "N3"):
        base = V1 / "results" / "137_round4_test" / "test_run" / S
        tw = [json.loads(l).get("cpu_twist") for l in open(base / "prep.jsonl")]
        tw = [x for x in tw if x and x > 0.01]
        t = pd.read_csv(base / "timing.csv")
        t = t[t.measurement == "main"]
        cpu[S] = {"cpu_twist_median_s": float(np.median(tw)), "n_twist": len(tw),
                  "main_measurement_rows": int(len(t)),
                  "neighbours_per_orbit_median": float(t.n.median()),
                  "cpu_total_per_orbit_median_s": float(t.cpu_total.median()),
                  "cpu_total_per_neighbour_s": float(t.cpu_total.sum() / t.n.sum()),
                  "cpu_total_sum_hours": float(t.cpu_total.sum() / 3600)}
    out["cpu_seconds_stored_by_campaign_1"] = cpu
    # two statements of the note that the table can check
    ident = {}
    for g in ("G05_lagrange", "G08_quasi_satellite", "G09_resonant"):
        s = m[m[T.GROUP] == g]
        k = np.polyfit(np.log10(s.mu_light), np.log10(s.ell / s.r_max), 1)
        ident[g] = {"slope_of_log_ell_over_r_max_on_log_mu_light": float(k[0]),
                    "median_ell_over_r_max_times_inverse_root_mu_light": float((s.ell / s.r_max / np.sqrt(s.mu_light)).median())}
    s = m[m[T.GROUP] == "G05_lagrange"]
    om_s = s[["omega_1", "omega_2"]].min(axis=1)
    om_l = s[["omega_1", "omega_2"]].max(axis=1)
    lowe = s.lab_e < 0.15
    ident["G05_lagrange"].update({
        "median_omega_small_over_beta_over_8": float((om_s / (s.lab_beta / 8)).median()),
        "median_omega_small_over_beta_over_8_for_e_below_0.15": float((om_s[lowe] / (s.lab_beta[lowe] / 8)).median()),
        "median_omega_large_over_half_root_beta_for_e_below_0.15": float((om_l[lowe] / (np.sqrt(s.lab_beta[lowe]) / 2)).median()),
        "n_e_below_0.15": int(lowe.sum()),
        "median_beta_over_27_mu_light": float((s.lab_beta / (27 * s.mu_light)).median())})
    out["identities_checked"] = ident
    json.dump(out, open(T.OUT / "small_numbers.json", "w"), indent=1)
    print(json.dumps(out["identities_checked"], indent=1))


if __name__ == "__main__":
    main()
