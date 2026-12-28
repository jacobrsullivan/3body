"""T00: the columns of the development table that the conclusions of this experiment rest on,
compared cell by cell with the stored files of campaign 1 (read-only). DEVELOPMENT DATA."""
import json
import numpy as np
import pandas as pd
from ra_common import load_orbits, load_curves, write, v1_path, test_run_dir, ROUND3_TEST, ROUND4_TEST

d = load_orbits()
rows = []


def cmp(name, a, b, what):
    a = pd.to_numeric(pd.Series(np.asarray(a)), errors="coerce").to_numpy(float)
    b = pd.to_numeric(pd.Series(np.asarray(b)), errors="coerce").to_numpy(float)
    both = np.isfinite(a) & np.isfinite(b)
    one = np.isfinite(a) ^ np.isfinite(b)
    rel = np.abs(a[both] - b[both]) / np.maximum(np.abs(b[both]), 1e-300)
    rows.append(dict(check=name, column=what, cells_compared=int(both.sum()), filled_on_one_side_only=int(one.sum()),
                     largest_relative_difference=float(rel.max()) if both.any() else np.nan,
                     cells_differing_by_more_than_1e_9=int((rel > 1e-9).sum())))


# 1. round-4 test sets against the frozen orbit tables
R4 = {"m1": "m1", "m2": "m2", "m3": "m3", "T": "T", "omega_1": "omega_1", "omega_2": "omega_2", "P_R": "P_R", "P_V": "P_V",
      "rho_geo": "rho_geo", "rho_res": "rho_res", "E_perp": "E_perp", "cap": "cap", "rho_S2": "rho_S2",
      "cap_binds_R": "cap_binds_R", "cap_binds_V": "cap_binds_V", "rho50": "rho50_v2_final", "rho50_code": "rho50_code_v2_final",
      "rho50_half": "rho50_v2_half", "turns_min": "turns_min", "mu": "mu", "deciding_r4": "deciding",
      "level_shift_median_R": "level_shift_median_R", "large_displacement_R": "large_displacement_R"}
for s in ROUND4_TEST:
    ot = pd.read_csv(v1_path(test_run_dir(s) + "/orbit_table.csv")).set_index("orbit_id")
    t = d[d.set == s].set_index("orbit_id")
    assert set(ot.index) == set(t.index), s
    ot = ot.loc[t.index]
    extra = {"lab_m_in": "m_in", "lab_m_out": "m_out", "lab_eps_in": "eps_in"} if s in ("N2", "N3") else {}
    for a, b in {**R4, **extra}.items():
        cmp("set %s against %s/orbit_table.csv" % (s, test_run_dir(s)), t[a], ot[b], a)

# 2. the 855 development orbits against dev_per_orbit.csv of experiment 132
pp = pd.read_csv(v1_path("results/132_round4_rule/dev_per_orbit.csv")).set_index("key")
t = d[d.in_855 == 1].set_index("key_855")
pp = pp.loc[t.index]
for a, b in {"rho50": "rho50", "rho50_code": "code", "P_R": "P_R", "P_V": "P_V", "rho_geo": "rho_geo", "rho_res": "rho_res",
             "E_perp": "E_perp", "cap": "cap", "rho_S2": "rho_S2", "cap_binds_R": "cap_binds_R", "cap_binds_V": "cap_binds_V"}.items():
    cmp("the 855 against results/132_round4_rule/dev_per_orbit.csv", t[a], pp[b], a)

# 3. share counts of the ten test sets against the frozen share curves (2,000 periods)
c = load_curves()
c = c[(c.measurement == "main") & (c.horizon == 2000)]
for s in ROUND3_TEST + ROUND4_TEST:
    sc = pd.read_csv(v1_path(test_run_dir(s) + "/share_curves.csv"))
    sc = sc[sc.which == "final"]
    m = c[c.set == s].merge(sc, on=["orbit_id", "rho_index"], how="outer", suffixes=("", "_c1"))
    cmp("share counts of set %s against %s/share_curves.csv" % (s, test_run_dir(s)), m.n_regular, m.n_regular_v2, "n_regular")
    cmp("share counts of set %s against %s/share_curves.csv" % (s, test_run_dir(s)), m.n, m.n_c1, "n")
    cmp("share counts of set %s against %s/share_curves.csv" % (s, test_run_dir(s)), m.rho, m.rho_c1, "rho")

# 4. masses and labels of N2, N3 against the preparation rows
for s in ("N2", "N3"):
    t = d[d.set == s].set_index("orbit_id")
    g = {}
    for line in open(v1_path(test_run_dir(s) + "/prep.jsonl")):
        r = json.loads(line)
        if r["id"] in t.index:
            g[r["id"]] = dict(m1=r["masses"][0], m2=r["masses"][1], m3=r["masses"][2], m_in=r["given"]["m_in"],
                              m_out=r["given"]["m_out"], eps_in=r["given"]["eps_in"], T=r["orb"]["period"], ell=r["orb"]["ell"])
    g = pd.DataFrame(g).T.loc[t.index]
    for a, b in {"m1": "m1", "m2": "m2", "m3": "m3", "lab_m_in": "m_in", "lab_m_out": "m_out", "lab_eps_in": "eps_in", "T": "T", "ell": "ell"}.items():
        cmp("set %s against %s/prep.jsonl" % (s, test_run_dir(s)), t[a], g[b], a)

t0 = pd.DataFrame(rows)
write(t0, "T00_table_against_campaign1_files.csv")
bad = t0[(t0.cells_differing_by_more_than_1e_9 > 0) | (t0.filled_on_one_side_only > 0)]
print("checks:", len(t0), " cells compared:", int(t0.cells_compared.sum()), " largest relative difference:", t0.largest_relative_difference.max())
print("rows with a difference or a cell filled on one side only:")
print(bad.to_string() if len(bad) else "none")
