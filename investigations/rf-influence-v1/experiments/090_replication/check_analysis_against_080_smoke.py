"""Experiment 090, code check (development data only; no result of the replication).

The functions of analyse_replication.py (per-orbit summaries, rho_50 coding, rank correlations,
bootstrap, figure) are applied to the stored outputs of the smoke test of experiment 080 on the
development family liliao_large/roadmap_case2 (its 12 linearly stable orbits with a computable
twist, 2,000 periods), and the point values are compared with those the frozen analysis wrote
for the same data (results/080_lockbox_smoke/.../analysis/summary.json, h_graded, primary).

  A  all 320 neighbour results per orbit (as the frozen analysis used them): the rank
     correlations and the censoring counts must equal the stored ones.
  B  only the neighbours this experiment would have run (k < 16 of each rung): shows what the
     16-neighbour design gives on the same orbits. Descriptive.

    nice -n 10 .env/bin/python experiments/090_replication/check_analysis_against_080_smoke.py

Writes results/090_replication/smoke/check_080/check.json and fig_check_080_smoke.png.
"""
import collections
import json
import sys

sys.dont_write_bytecode = True
import replication_lib as rl  # noqa: E402
from replication_lib import ROOT, pl  # noqa: E402
import analyse_replication as ar  # noqa: E402
import analyse_lockbox as al  # noqa: E402

RUN = ROOT / "results" / "080_lockbox_smoke" / "liliao_large__roadmap_case2"
OUT = ROOT / "results" / "090_replication" / "smoke" / "check_080"


def build(cfg, sample, prep, neigh, expect, keep):
    orbs = []
    for s in sample:
        p = prep.get(s["id"]) or {}
        if s.get("verdict") != "stable" or not rl.twist_ok(p):
            continue
        rs = [r for r in neigh[s["id"]] if keep(r)]
        o = {"id": s["id"], "scores": p["scores"], "n_periods": 2000, "mid": 1000, "usable": len(rs) == expect, "o3": {}}
        for v in ar.VARIANTS:
            summ = pl.summarise_orbit(rs, 2000 if v[1] == "final" else 1000, pl.label_thresholds(cfg, v[0]), cfg)
            summ["rho50_value"], summ["rho50_code"] = pl.rho50_coded(summ, cfg)
            o["o3"][ar.vkey(v)] = summ
        orbs.append(o)
    return orbs


def main():
    rcfg, _, _ = rl.load_config(rl.HERE / "config_replication.json")
    rl.be_nice(int(rcfg["nice"]))
    cfg = rl.effective_config(rcfg, rl.frozen_config(rcfg))
    OUT.mkdir(parents=True, exist_ok=True)
    sample = json.loads((RUN / "sample.json").read_text())["sample"]
    prep = {r["id"]: r for r in pl.read_jsonl(RUN / "prep.jsonl")}
    neigh = collections.defaultdict(list)
    for r in pl.read_jsonl(RUN / "neighbours.jsonl"):
        neigh[r["orbit"]].append(r)
    stored = json.loads((RUN / "analysis" / "summary.json").read_text())["h_graded"]["primary"]
    res = {"data": str(RUN), "tier": "dev", "stored": {"n": stored["n"], "censored_share": stored["censored_share"],
                                                       "spearman": {k: v["rho"] for k, v in stored["spearman"].items()},
                                                       "S4-S0": stored["difference"]["S4-S0"]}}
    a = build(cfg, sample, prep, neigh, 320, lambda r: True)
    ga = ar.graded("check080A", a, ("primary", "final"), rcfg)
    diff = {k: abs(ga["spearman"][k]["rho"] - stored["spearman"][k]["rho"]) for k in stored["spearman"]}
    res["A_all_320_neighbours"] = {"n": ga["n"], "censored_share": ga["censored_share"], "spearman": ga["spearman"],
                                   "difference": ga["difference"], "max_abs_difference_from_stored_spearman": max(diff.values()),
                                   "S4-S0_difference_from_stored": abs(ga["difference"]["S4-S0"]["value"] - stored["difference"]["S4-S0"]["value"]),
                                   "stored_one_group_interval": stored["difference"]["S4-S0"]["ci_one_group_not_used_by_the_bar"]}
    b = build(cfg, sample, prep, neigh, 144, lambda r: "|iso|" in r["id"] and r["k"] < 16)
    gb = ar.graded("check080B", b, ("primary", "final"), rcfg)
    res["B_first_16_neighbours_per_rung"] = {"n": gb["n"], "censored_share": gb["censored_share"], "spearman": gb["spearman"],
                                             "difference": gb["difference"], "verdict": gb["verdict"]}
    ar.figure("check on 080 smoke data (development), 16 per rung", b, gb, cfg, OUT / "fig_check_080_smoke.png", False)
    ok = (ga["n"] == stored["n"] and abs(ga["censored_share"] - stored["censored_share"]) < 1e-12
          and res["A_all_320_neighbours"]["max_abs_difference_from_stored_spearman"] < 1e-12)
    res["A_equals_stored"] = bool(ok)
    al.write_strict_json(OUT / "check.json", res)
    print("A (all 320): n", ga["n"], "censored", al.fmt(ga["censored_share"]), "Spearman",
          {k: round(v["rho"], 4) for k, v in ga["spearman"].items()}, "| largest difference from the stored values",
          res["A_all_320_neighbours"]["max_abs_difference_from_stored_spearman"])
    print("A S4-S0", al.fmt(ga["difference"]["S4-S0"]["value"]), al.ci(ga["difference"]["S4-S0"]["ci"]),
          "| stored one-group interval", al.ci(stored["difference"]["S4-S0"]["ci_one_group_not_used_by_the_bar"]))
    print("B (16 per rung): n", gb["n"], "censored", al.fmt(gb["censored_share"]), "Spearman",
          {k: round(v["rho"], 4) for k, v in gb["spearman"].items()}, "S4-S0", al.fmt(gb["difference"]["S4-S0"]["value"]),
          al.ci(gb["difference"]["S4-S0"]["ci"]))
    print("CHECK A", "PASSED" if ok else "FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
