#!/usr/bin/env python3
"""Experiment 082: check of the sample draw of opening 1.

The draw could not be reproduced from the documentation alone (080 README, CHANGES, PROTOCOL: they
give the seed 20261224 and the counts per stratum, not the construction of the random stream;
14 natural guesses in recompute.py all fail). After recompute.py had been written and run, the
rule was read in experiments/080_lockbox/run_regular_test.py (`stage_sample`) and lockbox_lib.py
(`stable_rng`):

    names = st1, st2, st3, st4, un1, un2, un3, un4, un5, undecided     (stream index i = position)
    ids   = sorted ids of the stratum (decided orbits by signed margin; undecided orbits apart)
    rng   = numpy.random.default_rng(SeedSequence([seed, crc32("<source>:<subset>"), i]))
    pick  = [ids[j] for j in rng.choice(len(ids), take, replace=False)],  take = min(n, len(ids))

This script re-implements that rule (it imports nothing from the pipeline), applies it to the
strata recomputed here from labels.jsonl, and compares ids and draw order with sample.json.

Usage: .env/bin/python experiments/082_opening1_recompute/check_sample_draw.py
Output: results/082_opening1_recompute/sample_draw_check.json
"""
import json
import sys
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import recompute as rc  # noqa: E402

members = defaultdict(list)
for d in rc.jl(rc.RUN / "labels.jsonl"):
    s = "undecided" if d["verdict"] == "undecided" else rc.stratum_of_margin(d["margin"])
    members[s].append(d["id"])
sj = json.load(open(rc.RUN / "sample.json"))
drawn = defaultdict(list)
for o in sorted(sj["sample"], key=lambda o: o["draw"]):
    drawn[o["stratum_sampling"]].append(o["id"])
out = {"seed": rc.SEED, "text": "liliao_large:nonhier135445", "strata": {}}
ok_all = True
for i, name in enumerate(rc.STRATA):
    ids = sorted(members[name])
    take = min(rc.N_PER[name], len(ids))
    rng = np.random.default_rng(np.random.SeedSequence([rc.SEED, zlib.crc32(out["text"].encode()), i]))
    pick = [ids[j] for j in rng.choice(len(ids), take, replace=False)] if take else []
    same = pick == drawn[name]
    ok_all &= same
    out["strata"][name] = {"population": len(ids), "take": take, "same_ids_and_order": same,
                           "same_set": set(pick) == set(drawn[name])}
out["sample_reproduced_exactly"] = bool(ok_all)
json.dump(out, open(rc.OUT / "sample_draw_check.json", "w"), indent=1)
print(json.dumps(out, indent=1))
