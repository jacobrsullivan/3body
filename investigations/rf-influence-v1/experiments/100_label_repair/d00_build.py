"""DEVELOPMENT, exploratory. Step 0: one table of orbits and one of neighbour runs, all measured sets.

Reads (read-only) prep.jsonl, neighbours.jsonl, config_used.json and, where present, sample.json /
set.json of the seven run folders named in lr_lib.SETS. For the opened family only the 417 sampled
orbits occur in those files. Writes results/100_label_repair/orbits.json and neighbours_all.npz and
checks the frozen counts of the opened family (78/63/0/276 primary; 115/26/27/249 bound off).

Per neighbour two horizons are kept: the final one (N) and the earlier stored one (N/2 for every
set, see config_used.json). Run:  .env/bin/python experiments/100_label_repair/d00_build.py
"""
import collections
import json
import time

import numpy as np

import lr_lib as L
from rfi import neighbourhood as nb          # frozen, read-only

STATUS = {"completed": 0, "escape": 1, "close": 2, "steplimit": 3, "fail": 4, "error": 4}
SEED_TAG = {"iso": 0, "isox": 1}


def orbit_rows(name):
    """Per-orbit facts that do not depend on the neighbours' outcome."""
    run = L.SETS[name]
    cfg = L.set_cfg(name)
    prep = {r["id"]: r for r in L.read_jsonl(run / "prep.jsonl") if r.get("status") == "ok"}
    frozen = L.frozen_cfg()
    sel, horizons, seeds = None, {}, {}
    if name == "open":
        samp = json.loads((run / "sample.json").read_text())["sample"]
        sel = [s["id"] for s in samp]
        extra = {s["id"]: {"stratum": s["stratum"], "verdict": s["verdict"], "margin": s["margin"]} for s in samp}
        seeds = {0: int(cfg["o3"]["run"]["base_seed"]), 1: int(cfg["o3"]["extra"]["base_seed"])}
        ladder = cfg["o3"]["rho_ladder"]
    elif name.startswith("pilot"):
        samp = json.loads((run / "sample.json").read_text())["sample"]
        sel = [s["id"] for s in samp]
        extra = {}
        seeds = {0: int(cfg["o3"]["run"]["base_seed"])}
        ladder = cfg["o3"]["rho_ladder"]
    else:
        st = json.loads((run / "set.json").read_text())
        sel = [s["id"] for s in st["selected"]]
        extra = {s["id"]: {"verdict": s["verdict"], "margin": s["margin"], "n_periods": s["n_periods"], "mid": s["mid"]}
                 for s in st["selected"]}
        seeds = {0: int(frozen["o3"]["run"]["base_seed"])}
        ladder = cfg["o3"]["rho_ladder"]
    rows = []
    for oid in sel:
        p = prep[oid]
        lab, orb = p["label"], p["orb"]
        e = extra.get(oid, {})
        verdict = e.get("verdict", lab["verdict"])
        margin = e.get("margin", lab["margin"])
        n_final = int(e.get("n_periods", 2000))
        n_mid = int(e.get("mid", n_final // 2))
        sc = p.get("scores") or {}
        rows.append({"set": name, "id": oid, "verdict": verdict, "margin": float(margin),
                     "stratum": e.get("stratum") or L.stratum_of(float(margin), verdict),
                     "lam_max_label": lab.get("lam_max"), "angles_turns": lab.get("angles_turns"),
                     "stab_index": lab.get("rho"),
                     "period": orb["period"], "ell": orb["ell"], "u": orb["u"],
                     "relative_rotation": orb["relative_rotation"], "samples_per_period": orb["samples_per_period"],
                     "n_final": n_final, "n_mid": n_mid, "ladder": ladder, "seeds": seeds,
                     "S2": sc.get("S2_twist_reach"), "S4": sc.get("S4_combined"),
                     "twist_status": (p.get("twist") or {}).get("status")})
    return rows


def main():
    L.OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    orbits, cols = [], collections.defaultdict(list)
    index = {}
    for name in L.SETS:
        rows = orbit_rows(name)
        for r in rows:
            r["index"] = len(orbits)
            index[(name, r["id"])] = r["index"]
            orbits.append(r)
        n = 0
        with open(L.SETS[name] / "neighbours.jsonl") as fh:
            for line in fh:
                r = json.loads(line)
                io = index[(name, r["orbit"])]
                o = orbits[io]
                hf, hm = r["horizons"].get(str(o["n_final"])) or {}, r["horizons"].get(str(o["n_mid"])) or {}
                assert set(r["horizons"]) <= {str(o["n_final"]), str(o["n_mid"])}, (r["id"], list(r["horizons"]))
                tag = r["id"].split("|")[1]
                cols["orbit"].append(io)
                cols["rho_index"].append(r["rho_index"])
                cols["k"].append(r["k"])
                cols["seed_tag"].append(SEED_TAG[tag])
                cols["rho"].append(r["rho"])
                cols["norm"].append(r.get("norm", np.nan))
                cols["phase"].append(r.get("phase", np.nan))
                cols["status"].append(STATUS[r["status"]])
                cols["t_end"].append(r.get("t_end", np.nan))
                cols["exc_first"].append(r.get("excursion_first_period", np.nan))
                cols["r_max_over_rmax"].append(r.get("r_max_over_rmax", np.nan))
                for tagh, h in (("f", hf), ("m", hm)):
                    alive = bool(h.get("alive"))
                    cols["alive_" + tagh].append(alive)
                    for key in ("megno", "megno_half", "excursion", "energy_err", "drift"):
                        cols[f"{key}_{tagh}"].append(float(h[key]) if alive else np.nan)
                n += 1
        print(name, len(rows), "orbits", n, "neighbour runs", round(time.time() - t0, 1), "s", flush=True)
    arr = {k: np.asarray(v) for k, v in cols.items()}
    np.savez_compressed(L.OUT / "neighbours_all.npz", **arr)
    L.write_json(L.OUT / "orbits.json", orbits)

    # check against the frozen analysis of the opened family
    import labels_lib as LL
    T = LL.Table()
    chk = {}
    for variant, want in (("frozen10", [78, 63, 0, 276]), ("frozen30", [113, 28, 1, 275]),
                          ("frozen100", [115, 26, 9, 267]), ("a_off", [115, 26, 27, 249])):
        Y = T.Y(T.regular("f") & T.near(variant, "f"))
        t = collections.Counter((o["verdict"] == "stable", int(Y[o["index"]])) for o in orbits if o["set"] == "open")
        got = [t[(True, 1)], t[(True, 0)], t[(False, 1)], t[(False, 0)]]
        chk[variant] = {"got": got, "frozen": want, "equal": got == want}
    L.write_json(L.OUT / "d00_check.json", chk)
    print(json.dumps(chk))
    assert all(v["equal"] for v in chk.values())


if __name__ == "__main__":
    main()
