# Experiment 061: twist of the 971 published linearly stable planar orbits (descriptive)

Validation tier (`hristov/stab971`); use logged in `results/registry.csv`. No candidate is scored.

**Purpose.** The source paper checks the order-4 non-resonance condition for these orbits and
leaves the twist condition for future work [read in `notes/03`]. This job computes the twist
matrix with the tool of experiment 060, in double precision, for every orbit whose
linear-stability verdict is decided in double precision.

**Run.** `.env/bin/python experiments/061_twist_stab971/run.py` (4 workers, 35 minutes).
Output: `results/061_twist_stab971/stab971.jsonl` (one line per orbit: label, twist data,
scores), `summary.json`, `run.log`.

**Result (computed here).** See `summary.json`. Of 971 orbits, 210 have a verdict "linearly
stable" at rung 0 of labeller A; the other 761 are undecided in double precision and were not
attempted. Of the 210, 160 have a twist with internal error below the tool's threshold. For
these 160 the smallest |det| of the scale-free twist matrix is 25.7 (the figure-eight itself is
about 26). No degenerate twist was met among them.

**Limits.** Double precision, no interval arithmetic: nothing here is a proof. 811 of the 971
orbits have no twist value from this job; most need more than double precision.
