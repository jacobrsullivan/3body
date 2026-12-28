# Leak audit: design (not yet run)

Purpose: before any predictor is scored, show that nothing a predictor may read tells it which
catalogue (and therefore, in this campaign, often which stability class) a record came from.
notes/04 section 4 calls this "the leak most likely to go unnoticed": the Sofia list of 971
holds only orbits flagged linearly stable, the Sofia free-fall lists hold only orbits described
as not linearly stable, `roadmap_case1` is described as linearly stable throughout, so **subset membership alone predicts the
flag**.

This file is a design. Nothing below has been run except where a script of this experiment is
named.

## 1. What reveals the source, and what the canonical form does about it

| # | Feature of a raw record | Why it reveals the source | Removed by | What remains |
|---|---|---|---|---|
| 1 | Number of digits printed (10, 15, 16, 60, 80, 100, 150, 180), exponent format, trailing zeros | One value per file | Features are double-precision numbers computed from an integration; no string reaches a feature | Accuracy of the data still shows as numerical noise: closure error, virial residual, energy drift, step count, "needs multiprecision", `fp_quality`. These must never be features. They track instability (round-off is amplified by the largest multiplier) and the source at the same time |
| 2 | Length scale: outer bodies at x = +-1 (Sofia Euler, Shanghai isosceles, spatial), base of length 1 (free-fall), r2 - r3 = (1, 0) (Shanghai mass families) | Raw T, E, speeds and distances carry the convention | `rfi.canonical.units`: lengths in mbar^2/\|E\|, times in mbar^(5/2)/\|E\|^(3/2); T*, L* | Nothing, if every feature is formed from scale-free quantities |
| 3 | Mass unit: m3 = 1 (mass families), m1 = m2 = 1 (unequal, spatial), all 1 (Sofia) | Which body has mass exactly 1 | Sorted mass fractions m_i / M; mbar in the units | The mass GRID (steps 0.001, 0.01, 0.1; seven values of m3; nine triples) identifies the table. This is a property of the family, not of the record; only a split by family protects against it |
| 4 | Starting phase: collinear with perpendicular velocities; Euler half-twist; all velocities zero; isosceles in space | Exact zeros and equalities in q0, v0; "starts at rest" | The canonical description holds no starting state: moments, Fourier amplitudes and extrema over one period are invariant under a phase shift | If a phase is needed (a Fourier table with phases, a tidal table), it must be fixed by an event of the orbit itself, for example the global minimum of the moment of inertia, never by the catalogue's t = 0 |
| 5 | Body order: which index is the middle body, which body carries the odd mass | Index conventions differ by file and even by paper | Bodies ordered by mass; ties resolved by minimising over the mass-preserving permutations (`fp_distance`) or by symmetric functions | A candidate that reads "body 3" must be given the canonical order |
| 6 | Orientation and chirality: vx, vy >= 0; rotation by +theta; free vertex in one region of the plane | Sign conventions | Distances only; the rotation over a period is stored as theta x sign(L_z) (invariant under reflection and time reversal) | Nothing |
| 7 | Time direction | As 6 | Amplitudes without phases; theta x sign(L_z) | Nothing |
| 8 | Period convention: inertial period where a shorter relative period exists (all `roadmap_case1` rows are three circuits; 957 spatial rows are k circuits up to a rotation); full period of brake orbits | `prim_mult` is 3 for every row of one table | Features taken from the primitive orbit (T*/k, harmonics k, 2k, ...) | `prim_mult` itself is a source marker and must not be a feature. Stability indices over a k-fold cover are k-th powers: a label computed over the stated period is not the label of the primitive orbit near a resonance |
| 9 | Relative rotation theta: one constant per roadmap table | Identifies the table exactly | Not removable: it is physics of the family | Treat as a family constant: usable inside a family, a pure family identifier across families |
| 10 | Record id, row number, name O_n, file order (sorted by T*) | Encodes masses, period rank, subset | Never a feature | - |
| 11 | How often an orbit is listed (`orbit_n_records`), in which subsets, twin partner present or not | Well-known orbits and orbits flagged linearly stable are re-listed; membership of `stab971` is the flag itself | Never a feature; the index keeps it only for bookkeeping | - |
| 12 | Selection ranges: T* < 70, 80, 120, 200, 800; T < 200; zero angular momentum; one symmetry class per search | Real physical differences between populations that coincide with the source | Not removable | Reported by the source classifier of section 2; handled by the split by catalogue and by comparing only inside a matched range |

Invariance of the implemented description under items 2 to 7 is tested in
`tests/test_canonical.py` (64 tests, six orbits including two development mass families).

## 2. The audit

**A0. Declare the feature list.** Every predictor and every baseline registers the columns it
reads. The audit runs on exactly those columns. Barred outright: everything in the last column
of rows 1, 8, 10 and 11 above.

**A1. Same orbit, two catalogues (the direct test).** The index lists orbits that occur in a
Sofia subset and in a Shanghai subset in different conventions and at different precision
(counts in README.md, "Overlap"), and Sofia orbits given by two starting states or by two
parametrisations (Euler and free-fall rows of `sym4860`). For each such pair compute the
registered features from both records.
- Pass: every feature agrees within the stated tolerance of that feature for every pair.
- Report: the largest disagreement per feature, and the pairs that fail.
- A classifier trained to say which catalogue a feature vector came from, on these pairs only,
  must score at chance (area under the curve within its resampling interval of 0.5), because the
  two classes hold the same orbits.
Pairs that double precision cannot integrate need the multiprecision path; they are counted and
not silently dropped.

**A2. Random-symmetry test.** For each orbit of a test sample apply a random change of scale and
mass unit, rotation, reflection, relabelling, phase shift and time reversal
(`rfi.canonical.transform_record`, `phase_shift_record`), recompute features and predictions.
- Pass: predictions identical; features within tolerance.

**A3. Source classifier.** Train gradient-boosted trees to predict (a) the source, (b) the
subset, from the registered features, with splits by orbit identity (`orbit_id`, never two
records of one orbit on both sides). Report balanced accuracy against the majority rate, per mass
class (equal masses, planar, zero angular momentum is the only class with two sources).
- Interpretation, not pass or fail: populations differ physically (row 12). The number that
  matters is A4.

**A4. Label from source.** Predict the verdict from the subset alone, and from the source
classifier's output alone. This is the "catalogue ceiling": a candidate evaluated on a mixture of
subsets must beat it, and every headline score must also be given inside single subsets that
contain both verdicts (`roadmap_case2`, `euler12431`, `fig8sat821`, `chor462`, and the lock-box
subsets once opened).

**A5. Nuisance-only model.** Predict the verdict from the barred nuisance columns (digits,
double-precision closure error, step count, unscaled T and E, zero pattern of the starting
state). This measures how much a careless feature set would have gained. Expected to be high for
the Sofia sets, where most orbits described as not stable cannot be followed in double precision.

**A6. Split hygiene, checked from the index.**
- No `orbit_id` on both sides of any split; no `twin_group` on both sides; no `family_id` on both
  sides of a family split.
- Lock-box orbits that are also listed in an open tier (file
  `results/012_canonical/lockbox_orbits_in_open_tiers.csv`) are scored separately or removed from
  the lock-box score, and that choice is written down before the opening.
- Views (`pianotrio`, `euler_free35`, `free_selfdual236`, `euler_stable8`) are never counted as
  extra records.

**A7. Baselines that carry the same leak.** Scale-free period alone, mass fractions alone and
nearest neighbour in (mass fractions, T*, L*) are run under the same splits, so that a family
or catalogue effect is visible in the baselines as well.

## 3. Outputs the audit should leave

One table per item A1 to A5 (script, seed, feature list checksum, numbers with resampling
intervals over families), and a list of the features that failed A1 or A2 with the action taken.
