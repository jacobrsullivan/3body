"""T12, T13: revolutions per period of the orbits of N2 and N3 against the 16 samples per period
at which label v2 reads the excursion, and how the neighbours just above the measured radius end
(escape, close approach and of which pair, chaotic). Reads stored preparation rows and stored
neighbour records of the round-4 test of campaign 1; integrates nothing.
DEVELOPMENT DATA; nothing here is a test result."""
import json
import numpy as np
import pandas as pd
from ra_common import load_orbits, analysis_sample, write, v1_path, test_run_dir

d = load_orbits()
u = analysis_sample(d, hierarchical=True)

rows = []
for s in ("N2", "N3"):
    sel = d[d.set == s].set_index("orbit_id")
    with open(v1_path(test_run_dir(s) + "/prep.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            if r["id"] not in sel.index:
                continue
            b = r["given"]["build"]
            orb = r["orb"]
            t1, t23 = b.get("turns_body1_minus_theta"), b.get("turns_pair23_minus_theta")
            R = max(abs(round(t1)), abs(round(t23)))
            stride = max(1, int(orb["samples_per_period"]) // 16)
            n_exc = int(orb["samples_per_period"]) // stride
            rows.append(dict(set=s, orbit_id=r["id"], role=sel.loc[r["id"], "role"],
                             resonance=r["given"].get("resonance", "1:1"),
                             turns_body1_minus_theta=t1, turns_pair23_minus_theta=t23,
                             revolutions_of_the_faster_body_per_period=R,
                             samples_per_period_of_the_run=int(orb["samples_per_period"]),
                             excursion_samples_per_period=n_exc,
                             excursion_samples_per_fastest_revolution=n_exc / R,
                             integrator_steps_per_period=int(orb["steps_per_period"]),
                             light_bodies=str(r["given"]["light_bodies"]), heavy_body=r["given"]["heavy_body"]))
rev = pd.DataFrame(rows)
write(rev, "T12_revolutions_per_period_N2_N3.csv")
print(rev.groupby(["set", "role", "resonance"])[["revolutions_of_the_faster_body_per_period", "excursion_samples_per_period",
                                                   "excursion_samples_per_fastest_revolution"]].agg(["min", "max", "size"]).to_string())

# ---------------------------------------------------------------- how neighbours just above the radius end
rows = []
for s in ("N2", "N3"):
    ids = u[(u.set == s) & (u.role == "in_scope")].set_index("orbit_id")
    cnt = {}
    tend = {}
    with open(v1_path(test_run_dir(s) + "/neighbours.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            oid = r["orbit"]
            if oid not in ids.index:
                continue
            r50 = ids.loc[oid, "rho50"]
            lx = np.log10(r["rho"] / r50)
            band = ("within half a decade below the radius" if -0.5 <= lx < 0 else
                    "within half a decade above the radius" if 0 <= lx <= 0.5 else
                    "more than half a decade below" if lx < -0.5 else "more than half a decade above")
            st = r["status"]
            if st == "completed":
                h = r["horizons"]["2000"]
                st = "completed, MEGNO above 3" if (h["megno"] > 3.0 or not np.isfinite(h["megno"])) else "completed, MEGNO at most 3"
            elif st == "close":
                pair = r.get("event_pair")
                st = "close approach, the two light bodies" if pair == 0 else "close approach, a light body and the heavy body"
            cnt[(band, st)] = cnt.get((band, st), 0) + 1
            if r["status"] in ("escape", "close"):
                tend.setdefault((band, st), []).append(r["t_end"])
    tot = {}
    for (band, st), n in cnt.items():
        tot[band] = tot.get(band, 0) + n
    for (band, st), n in sorted(cnt.items()):
        t = tend.get((band, st))
        rows.append(dict(set=s, band=band, end=st, neighbours=n, share_of_band=n / tot[band],
                         median_periods_to_the_end=float(np.median(t)) if t else np.nan,
                         p84_periods_to_the_end=float(np.percentile(t, 84)) if t else np.nan,
                         share_ending_within_100_periods=float(np.mean(np.array(t) <= 100)) if t else np.nan))
t13 = pd.DataFrame(rows)
write(t13, "T13_how_neighbours_end_N2_N3.csv")
pd.set_option("display.width", 250)
print(t13.round(3).to_string())

# ---------------------------------------------------------------- geometry of the light pair (stored pair-distance ranges)
from ra_common import spearman_ci
geo = []
for s in ("N2", "N3"):
    with open(v1_path(test_run_dir(s) + "/prep.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            pr = r["given"]["build"]["pair_distance_range"]
            geo.append(dict(orbit_id=r["id"], d12_min=pr["12"][0], d12_max=pr["12"][1],
                            hl_min=min(pr["13"][0], pr["23"][0]), hl_max=max(pr["13"][1], pr["23"][1])))
geo = pd.DataFrame(geo).drop_duplicates("orbit_id")
m = u[(u.role == "in_scope") & u.set.isin(["N2", "N3"])].merge(geo, on="orbit_id")
m["a_mean"] = 0.5 * (m.hl_min + m.hl_max)
m["hill"] = m.a_mean * ((m.lab_m_in + m.lab_m_out) / 3.0) ** (1.0 / 3.0)   # heavy mass = 1 in these records
Q = {"smallest distance of the two light bodies, d12_min": m.d12_min,
     "d12_min / d12_max": m.d12_min / m.d12_max,
     "d12_min / ell": m.d12_min / m.ell,
     "d12_min / (ell x E_perp)": m.d12_min / (m.ell * m.E_perp),
     "d12_min / mean heavy-light distance": m.d12_min / m.a_mean,
     "d12_min / mutual Hill radius": m.d12_min / m.hill,
     "mutual Hill radius / mean heavy-light distance": m.hill / m.a_mean,
     "smallest / largest heavy-light distance": m.hl_min / m.hl_max,
     "light mass share, 1 - heavy_share": m.light_total_share}
rows = []
for s in ("N2", "N3"):
    idx = m.index[m.set == s]
    for i, (name, v) in enumerate(Q.items()):
        n, r, lo, hi = spearman_ci(m.rho50[idx].to_numpy(), v[idx].to_numpy(), tag=700 + i)
        n, rx, lox, hix = spearman_ci(m.x_R[idx].to_numpy(), v[idx].to_numpy(), tag=800 + i)
        rows.append(dict(set=s, quantity=name, n=n, median=float(v[idx].median()), sd_of_log10=float(np.log10(v[idx]).std()),
                         spearman_with_rho50=r, ci_lo=lo, ci_hi=hi, spearman_with_x_R=rx, x_R_ci_lo=lox, x_R_ci_hi=hix))
    phys = m.rho50[idx] * m.ell[idx] / np.sqrt(m.light_total_share[idx]) / m.a_mean[idx]
    rows.append(dict(set=s, quantity="rho_50 x ell / sqrt(light mass share) / mean heavy-light distance (a rough size of the displacement of a light body in units of its distance from the heavy body)",
                     n=len(idx), median=float(phys.median()), sd_of_log10=float(np.log10(phys).std())))
t14 = pd.DataFrame(rows)
write(t14, "T14_light_pair_geometry_N2_N3.csv")
print(t14.round(3).to_string())

# ---------------------------------------------------------------- margin of the "near" condition of label v2
# For neighbours that reached 2,000 periods with MEGNO at most 3: stored excursion / (3 x stored linear
# excursion). The label calls them near when this ratio is at most 1.
rows = []
for s in ("N2", "N3"):
    ids = u[(u.set == s) & (u.role == "in_scope")].set_index("orbit_id")
    ratio = {}
    with open(v1_path(test_run_dir(s) + "/neighbours.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            oid = r["orbit"]
            if oid not in ids.index or r["status"] != "completed":
                continue
            h = r["horizons"]["2000"]
            lin = (r.get("linear") or {}).get("2000")
            if lin is None or not (h["megno"] <= 3.0) or h.get("energy_err", 0.0) > 1e-9:
                continue
            lx = np.log10(r["rho"] / ids.loc[oid, "rho50"])
            band = "within half a decade of the radius" if abs(lx) <= 0.5 else ("further below" if lx < 0 else "further above")
            ratio.setdefault(band, []).append(h["excursion"] / (3.0 * lin["excursion"]))
    for band, v in ratio.items():
        v = np.array(v)
        rows.append(dict(set=s, band=band, neighbours_regular_by_megno_and_energy=len(v),
                         median_ratio=float(np.median(v)), p84_ratio=float(np.percentile(v, 84)), p99_ratio=float(np.percentile(v, 99)),
                         share_ratio_above_1_not_near=float(np.mean(v > 1.0)), share_ratio_between_0p5_and_1=float(np.mean((v > 0.5) & (v <= 1.0)))))
t20 = pd.DataFrame(rows)
write(t20, "T20_margin_of_the_near_condition_N2_N3.csv")
print(t20.round(4).to_string())
