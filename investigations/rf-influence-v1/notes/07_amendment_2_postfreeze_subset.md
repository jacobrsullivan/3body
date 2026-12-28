# Amendment 2: post-freeze targets limited to a seeded random subset

Written 25 December 2026, 08:22 GMT (file time). Copied into `PROTOCOL.md` when the opening-1 analysis has
been written (the frozen files are not changed before that).

**What happened.** Stage "generate" of `experiments/080_lockbox/postfreeze.py` was to follow the
sealed family by continuation to 4,226 lattice points outside the catalogue's mass box. The
cost model taken from the development family predicted 0.7 to 5 CPU hours. After 35 minutes 38
targets were done (22 not reached, 16 generated) at a mean of 89 CPU seconds per target, which
puts the whole lattice at about 100 CPU hours. The stage was stopped by the coordinator.

**What had been seen.** Only the status and cost of those 38 targets. No label, margin or score
of any post-freeze orbit had been read, and the frozen analysis had not run.

**Change.** The targets are a random subset of the lattice: the 4,226 target ids are sorted,
shuffled with numpy's default generator seeded with 20261225, and the first 500 are taken. The
frozen worker `postfreeze.generate_work` is run unchanged on them
(`experiments/081_postfreeze_subset/run_subset.py`), writing to the same `generated.jsonl`.
The 38 targets finished before the stop stay in the file (they are the first in lattice order,
a far corner of the lattice) and are scored with the rest; counts are reported for both groups.
The frozen script is then run with `--stages score`, and the frozen analysis after it.

**Rule for set R1 of Amendment 1.** If the subset yields fewer than 48 linearly stable orbits
with a computable twist, further batches of 250 targets are taken in the same shuffled order
until there are 48 or until 1,500 targets have been tried. R1 is uninformative below 30.

Nothing else changes. The bar of H-boundary and its "uninformative" rule are as frozen.
