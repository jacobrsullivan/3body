"""Experiment 081: post-freeze generation on a seeded random subset of the lattice (Amendment 2,
notes/07_amendment_2_postfreeze_subset.md). Runs the FROZEN worker postfreeze.generate_work on
a slice of the shuffled order of the targets (seed 20261225) and appends to the same generated.jsonl.

    RFI_UNSEAL_LOCKBOX=<token> .env/bin/python experiments/081_postfreeze_subset/run_subset.py [[N_FIRST] N_LAST]
The targets at positions N_FIRST to N_LAST - 1 of the shuffled order are run. No number: 0 to 499.
One number is N_LAST (N_FIRST is then 0); two numbers are N_FIRST and N_LAST. Resumable. See README.md.
"""
import json, os, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "experiments" / "080_lockbox"))
from rfi import catalog, jobs  # noqa: E402
import postfreeze as PF  # noqa: E402  (frozen)
import run_regular_test as RT  # noqa: E402  (frozen)

RUN = ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445"
OUT = RUN / "postfreeze"
CFG = ROOT / "experiments" / "080_lockbox" / "config_lockbox.json"
SEED = 20261225

if __name__ == "__main__":
    if not os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit("REFUSED: needs the opening token")
    lo = int(sys.argv[1]) if len(sys.argv) > 2 else 0
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else (int(sys.argv[1]) if len(sys.argv) > 1 else 500)
    cfg = json.loads(CFG.read_text())
    tg = json.loads((OUT / "targets.json").read_text())
    ids = sorted(t["id"] for t in tg["targets"])
    order = list(np.random.default_rng(SEED).permutation(len(ids)))
    chosen = [ids[i] for i in order[lo:hi]]
    (ROOT / "results" / "081_postfreeze_subset").mkdir(parents=True, exist_ok=True)
    (ROOT / "results" / "081_postfreeze_subset" / f"subset_{lo}_{hi}.json").write_text(json.dumps(
        {"seed": SEED, "slice": [lo, hi], "n_lattice": len(ids), "target_ids": chosen}, indent=1))
    by = {r["id"]: r for r in catalog.load("liliao_large", "nonhier135445")}
    tinfo = {t["id"]: t for t in tg["targets"]}
    items = [{"id": i, "target": tinfo[i]["masses"], "seeds": [RT.slim_rec(by[s]) for s in tinfo[i]["seed_ids"]],
              "cfg": {"postfreeze": cfg["postfreeze"], "labels": cfg["labels"]}, "source": "liliao_large",
              "subset": "nonhier135445"} for i in chosen]
    info = jobs.run(PF.generate_work, items, OUT / "generated.jsonl", workers=10, log_every=25)
    print(json.dumps(info)[:400], flush=True)
