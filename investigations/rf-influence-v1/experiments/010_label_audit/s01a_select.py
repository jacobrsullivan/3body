"""Choose which records undecided in double precision are taken up the multiprecision ladder.

    .env/bin/python experiments/010_label_audit/s01a_select.py [wave1 | wave2]

Why a sample: on this machine the full ladder for every audited record would cost several
hundred CPU hours (see README, cost model). The selection is fixed here, before any
multiprecision run, by a rule that does not look at multiprecision results:

  universe  records left "undecided" by rung 0
  strata    sign and size of the PUBLISHED margin (five size groups) where the source publishes
            multipliers or angles; otherwise one stratum per source flag
  order     fixed-seed random permutation inside each stratum
  filter    number of integration steps of the double-precision run <= PLAN[subset]["max_steps"]
            (the cost of a multiprecision run is proportional to it)
  quota     the first PLAN[subset]["quota"] records of each stratum that pass the filter

Two plans. wave1 was fixed first (machine heavily loaded). wave2 enlarges the quotas of the same
rule; because the order inside a stratum is the same permutation, wave2 contains wave1. It was
fixed when the machine became free, before any of its additional runs.

Output: results/010_label_audit/selection/<subset>.ids (one id per line), all.ids (their union)
and selection.json (strata sizes, how many pass the filter, how many are taken, estimated cost)
for wave1; selection/wave2.ids and selection_wave2.json for wave2.
"""
import json
import math

import numpy as np

import audit_lib as A

PLAN2 = {
    "fig8sat821": {"quota": 10 ** 6, "max_steps": 10 ** 9},        # every undecided record
    "stab971": {"quota": 16, "max_steps": 9000},
    "chor462": {"quota": 8, "max_steps": 9000},
    "chor164_triv259": {"quota": 12, "max_steps": 6000},
    "chor164_nontriv": {"quota": 20, "max_steps": 6000},
    "euler12431": {"quota": 10 ** 6, "max_steps": 4000},
    "sym4860_euler": {"quota": 10, "max_steps": 6000},
}
PLAN = {
    "fig8sat821": {"quota": 12, "max_steps": 6000},
    "stab971": {"quota": 8, "max_steps": 9000},
    "chor462": {"quota": 5, "max_steps": 9000},
    "chor164_triv259": {"quota": 5, "max_steps": 6000},
    "chor164_nontriv": {"quota": 8, "max_steps": 6000},
    "euler12431": {"quota": 10, "max_steps": 4000},
    "sym4860_euler": {"quota": 6, "max_steps": 6000},
}
GROUPS = [(1e-6, math.inf, ">= 1e-6"), (1e-12, 1e-6, "1e-12 .. 1e-6"), (1e-18, 1e-12, "1e-18 .. 1e-12"),
          (1e-24, 1e-18, "1e-24 .. 1e-18"), (0.0, 1e-24, "< 1e-24")]
#: unloaded CPU milliseconds per integration step of the reduced multiprecision system (measured
#: on the figure-eight, see README); used only for the cost estimate printed here
MS_PER_STEP = {80: 3.3, 113: 6.5, 160: 13.5, 224: 37.0, 320: 100.0}


def stratum(rec, ref):
    if ref is None:
        return f'flag only: {"stable" if rec["given"].get("linearly_stable") else "not stable"}'
    size = next(name for lo, hi, name in GROUPS if lo <= abs(ref["margin"]) < hi)
    if ref["margin"] < 0 and abs(ref["margin"]) >= 1e-6:
        lam = ref["lam_max"]
        size = ">= 1e-6, largest multiplier " + ("< 1e8" if lam < 1e8 else "1e8 .. 1e16" if lam < 1e16 else ">= 1e16")
    return f'published {"stable" if ref["stable"] else "unstable"}, |margin| {size}'


if __name__ == "__main__":
    import sys
    wave = sys.argv[1] if len(sys.argv) > 1 else "wave1"
    assert wave in ("wave1", "wave2")
    if wave == "wave2":
        PLAN = PLAN2
    (A.OUT / "selection").mkdir(parents=True, exist_ok=True)
    report = {}
    every = []
    for subset, plan in PLAN.items():
        state = A.latest_state(subset, upto=0)
        recs = A.audit_records(subset)
        rng = np.random.default_rng(A.SEED + sum(map(ord, subset)))
        order = rng.permutation(len(recs))
        steps_per_tstar = np.median([A.double_runs(st)[-1]["nsteps"] / st["tstar"] for st in state.values()
                                     if st.get("runs") and A.double_runs(st)[-1].get("nsteps")])
        strata, taken = {}, []
        for i in order:
            rec = recs[int(i)]
            st = state.get(rec["id"])
            if st is None or st["verdict"] != "undecided":
                continue
            run = A.double_runs(st)[-1]
            steps = run.get("nsteps") or int(steps_per_tstar * st["tstar"])
            # (the special-pair values were added to the reference after this selection was
            # fixed; they are left out here so that the selection stays what it was)
            key = stratum(rec, A.published_reference(rec, use_special_pairs=False))
            s = strata.setdefault(key, {"undecided": 0, "pass_filter": 0, "taken": 0, "steps_taken": 0})
            s["undecided"] += 1
            if steps > plan["max_steps"]:
                continue
            s["pass_filter"] += 1
            if s["taken"] < plan["quota"]:
                s["taken"] += 1
                s["steps_taken"] += int(steps)
                taken.append(rec["id"])
        every += taken
        if wave == "wave1":
            (A.OUT / "selection" / f"{subset}.ids").write_text("\n".join(sorted(taken)) + "\n")
        total_steps = sum(s["steps_taken"] for s in strata.values())
        report[subset] = {"plan": plan, "records": len(recs),
                          "undecided_at_rung0": sum(s["undecided"] for s in strata.values()),
                          "taken": len(taken), "steps_taken": total_steps,
                          "estimated_cpu_s_rungs_1_2": total_steps * (MS_PER_STEP[80] + MS_PER_STEP[113]) / 1e3,
                          "strata": dict(sorted(strata.items()))}
        print(f'{subset}: undecided {report[subset]["undecided_at_rung0"]}, taken {len(taken)}, '
              f'steps {total_steps}, est. CPU for 80 + 113 bits {report[subset]["estimated_cpu_s_rungs_1_2"]:.0f} s')
        for k, s in sorted(strata.items()):
            print(f"    {k:70s} undecided {s['undecided']:4d}  pass {s['pass_filter']:4d}  taken {s['taken']:3d}")
    name = {"wave1": ("selection.json", "all.ids"), "wave2": ("selection_wave2.json", "wave2.ids")}[wave]
    (A.OUT / "selection" / name[0]).write_text(json.dumps(report, indent=1))
    every = sorted(every)
    (A.OUT / "selection" / name[1]).write_text("\n".join(every) + "\n")
    print("total taken", len(every), "steps", sum(r["steps_taken"] for r in report.values()))
