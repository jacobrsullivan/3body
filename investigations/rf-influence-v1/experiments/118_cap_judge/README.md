# Experiment 118: independent recomputation, the selection rule of entry 16, and the candidates that go to the test

**Status: DEVELOPMENT PHASE (iteration round 3, before the freeze). Nothing here is frozen and
nothing here is a test result.** Written 26 December 2026 by a research agent for the
coordinator. Paths are relative to the campaign folder `investigations/rf-influence-v1`. Units:
G = 1. Results folder: `results/118_cap_judge/`. The argument with every number is in
`results/118_cap_judge/verdict.md`; the definitions that go to the test are in
`results/118_cap_judge/frozen_candidates_v2.md`; this file says what was done and how to run it.

## 1. Purpose

Round 3 will test a yes/no rule: "the neighbours of a repeating planar three-body orbit at
distance rho are regular over the horizon exactly when the orbit is linearly stable and
rho <= rho_pred", with rho_pred computed from the orbit alone. The candidate `rho_geo` is too
generous on elliptic Lagrange orbits, and two caps compete as a stated limit of validity of the
truncated series behind it (`LOGBOOK.md` entry 16):

- PE = min(rho_geo, 1.41 / E_perp), the excursion cap of experiment 115;
- PN = min(rho_geo, c_N x N3), the normal-form cap that experiment 117 defined.

This experiment (1) recomputes, with its own code, the measured radii of the `hier114`
development set of experiment 116 and the radii, caps and constants of experiments 115 to 117;
(2) applies the selection rule of entry 16, decision 3, to the letter; (3) attacks the outcome;
(4) writes the definitions of the primary, the comparators and the secondary readings, with one
module of functions and tests; (5) gives the protocol writer expected values, reference
distances and advice on a filter.

## 2. Result in brief

Sources: `verdict.md`, `table.md`, `rule.json`, `attack.json`, `protocol_numbers.json`.

1. **Recomputation: no number of experiments 115, 116 or 117 is contradicted.** 60 of 60 radii
   and 1,320 of 1,320 share values of `hier114` are equal; the prediction file has its recorded
   SHA-256 and predates the neighbour file by 53 seconds; `rho_geo`, `rho_S2`,
   `rho_cov x 0.637`, E_perp, kappa_exact, h3_max and N3 of 120 orbits agree to 2.6e-12; K and m
   by a second calculation agree; c_N = 5.1153, rounded 5.12.
2. **The rule chooses PN, by its tie clause.** Neither cap is set aside by 3(a). Mean share of
   near pairs right over the seven development sets: PE 0.820, PN 0.814, `rho_geo` 0.805. PE minus
   PN: +0.006, 95 % interval -0.006 to +0.018, which contains 0; 3(b) then prefers PN.
3. **The `hier114` set cannot tell the caps apart.** PN binds on 0 of 53 orbits, PE on 3, with no
   near pair changed.
4. **N3 is a quantity of the record.** Recorded from 16 starting points, the same Lagrange orbit
   has values of N3 a median factor 13 apart (largest 30); with the bodies in another order 4.8
   (largest 10.4). The constant 5.12 belongs to the pericentre convention of the Lagrange
   generator: from other starting points it would be between 1.07 and 11.6. On `hier114` N3 is
   nearly a property of the orbit and no radius depends on the rest.
5. **`rho_geo` depends on its cloud of directions** by more than 10 % on 12 of 120 orbits
   (largest factor 1.67); no set score moves by more than 1 near pair.
6. **`rho_geo` along the period ratio X**: right in level by the registered bar (median x -0.12),
   too generous by a factor 1.7 for X from 4 to 8, and no better than one refitted radius.
7. **Delivered:** `frozen_candidates_v2.md`, `final_candidates.py` (17 tests pass), and the lists
   of `verdict.md` section 8. The decision whether to freeze the outcome of the rule was put to
   the coordinator in `verdict.md` section 7.
8. **After the verdict:** `LOGBOOK.md` entry 17 (06:53 GMT) fixed the primary as PE, a stated
   departure from the tie clause. This experiment did not make that decision. The delivered
   files name both (`PRIMARY_BY_RULE = "PN"`, `PRIMARY_OF_LOGBOOK_ENTRY_17 = "PE"`), the function
   `primary` has no default, and `frozen_candidates_v2.md` section 13 and `verdict.md` section 11
   give the definitions and numbers for PE as the primary.

## 3. Terms

Exact definitions: `results/118_cap_judge/frozen_candidates_v2.md` sections 1 to 5.

- **Repeating orbit, record.** A planar three-body motion that returns to its starting state
  after one period, up to a rotation of the whole system; and that orbit as stored.
- **Linearly stable.** Verdict `stable` of labeller A (`src/rfi/labels.py`).
- **Neighbour, rho, rung, ladder.** A neighbour is a motion started at distance rho from the
  orbit in the scale-free norm of `src/rfi/neighbourhood.py`; a rung is one measured distance,
  the ladder the list of rungs.
- **Regular (label v2).** `experiments/100_label_repair/README.md` section 6: the neighbour
  reaches the horizon (2,000 periods), relative energy error at most 1e-9, MEGNO at most 3,
  excursion at most 3 times that of the linearised motion.
- **rho_50, code.** The distance at which the share of regular neighbours falls through 1/2 going
  up the ladder, interpolated in log rho; code 0 inside the ladder.
- **x, half width.** x = log10(measured rho_50 / predicted radius), x < 0: too generous. Half
  width: half of the 16 % to 84 % range of x.
- **Near pair; share of near pairs right.** An (orbit, rung) pair with the rung within half a
  decade of the measured rho_50; the rule is right for it when [rung <= predicted radius] equals
  [share >= 1/2].
- **rho_geo, rho_S2, rho_cov x 0.637.** The radii of `frozen_candidates_v2.md` sections 3, 7, 8.
- **E_perp, PE; h3_max, N3, PN; PEN.** The two caps (sections 4 and 5 there) and the smaller of
  both.
- **A cap binds** on an orbit when it is strictly below `rho_geo`.
- **C0.** One radius for every orbit of a set, refitted on that set.
- **The seven development sets.** opened (141 orbits), R4 (48), pilot2 (32), R3 on its merged
  ladder (48), R2b with at least 20 turns of the slower stability angle (38), the scoring half of
  the Lagrange development set (24), the `hier114` development set (53).
- **Tuning half, scoring half, pilot.** The 48 linearly stable Lagrange draws of experiment 113
  split by its seeded permutation into 24 and 24; the 7 linearly stable pilot orbits of
  experiment 111.
- **Starting point, order of the bodies.** The state at which a record of an orbit begins, and
  which body is called 1, 2, 3 in it.
- **Cloud.** The fixed set of unit displacements (128 directions on every second of 2,048 phases)
  from which `rho_geo` and E_perp are computed.
- **X; beta.** Nominal period ratio of a hierarchical orbit; mass parameter of a Lagrange orbit.

## 4. What was read and what was not

Read (read-only):

- `results/116_hier_dev/`: `dev_neighbours.jsonl`, `dev_prep.jsonl`, `dev_predictions.json` and
  `.sha256`, `dev_run.json`; for comparison `dev_orbit_table.csv`, `dev_share_curves.csv`; its
  README, `scores.md`, `diagnosis.md`.
- `results/114_unseen_family/pilot_neighbours.jsonl` (the retrograde pilot, a top-level file).
  Of `experiments/114_unseen_family/README.md` sections 2, 4 and 11 only.
- `results/113_lagrange_dev/` (`dev_neighbours.jsonl`, `dev_prep.jsonl`),
  `results/111_lagrange_rehearsal/` (`pilot_neighbours.jsonl`, `pilot_prep.jsonl`),
  `results/115_lagrange_verify/` (`frames.csv`; for comparison `radii.csv`, `share_curves.csv`,
  `primary.md`, `verdict.md`).
- `results/104_dev_master/` (`dev_orbits.parquet`, `dev_share_curves.parquet`),
  `results/106_refine_judge/` (`predictions.csv`, `frozen_candidates.md`),
  `results/105_refine_geometry/primitive.csv`, and the `prep.jsonl` files of the five catalogue
  development sets (each parsed whole; only the rows of the 307 orbits named in
  `results/115_lagrange_verify/frames.csv` are used).
- `results/117_validity_cap/orbit_table.csv` (comparison), its README and module text.
- `LOGBOOK.md` entries 14 to 16, and entry 17 after it appeared at 06:53 GMT (it was written
  from this experiment's verdict; section 2, item 8); `REPLICATION.md` section 1;
  `results/registry.csv` (its header and the row of experiment 117 as a model; the opening 600
  characters of the rows of experiments 115 and 116 were shown on the console with it).
- Code read to learn conventions, never imported: experiments 100, 105, 106, 111, 113, 115, 116,
  117. Code imported, read-only, with bytecode writing switched off: `src/rfi` only (`dynamics`,
  `neighbourhood`, `normal_form`).

Computed: one period of the linearised equations of 120 development orbits (53 `hier114`, 55
Lagrange, 12 catalogue), again from three other starting points and one other order of the bodies
for 36 of them; order-3 expansions of the return map of 120 orbits from 16 starting points and in
6 orders of the bodies. No neighbour was run.

Not read, not done:

- `RFI_UNSEAL_LOCKBOX` was never set (`j_lib.py` refuses to run if it is). No file under
  `data/*/sealed/` was opened. No catalogue was loaded. `data/liliao_large/loader.py` was not run.
- Nothing was computed on a reserved test orbit. `results/102_round3_sets/` and the candidate
  files of `results/110_round3_test/sets/` were not opened. `lagrange_family.py` was read as text
  for the starting-state convention of its records and not imported; `unseen_family.py` was
  neither opened nor imported; no `test_list()` or `test_params()` was called. The guard of this experiment (`j_lib.guard`) admits
  only the 362 development orbits of `results/115_lagrange_verify/frames.csv` and the 60 kept
  orbits of `results/116_hier_dev/dev_prep.jsonl`.
- **The family `hpro114` is blind.** `unseen_family_pro.py` was not imported, no file under
  `results/114_unseen_family/prograde/` was opened, no prograde orbit was generated, and nothing
  was computed, stored or printed for any orbit of that family. Qualification: `LOGBOOK.md`
  entry 16, which the task names as background, states the range of the measured radii of its
  five pilot orbits; it was read there and used for nothing. Section 13 of the README of
  experiment 114, which holds those radii, was not read.
- No file of experiments 080 or 100 to 117, of their results folders or of `src/rfi` was edited.
- No paper was opened.

## 5. How to run

From the campaign folder. `-B` keeps Python from writing bytecode folders. At most 4 worker
processes. Run times on an Apple M4 Pro (14 cores) with little other load.

| Step | Command | Run time |
|---|---|---|
| 1. Measured radii from the raw records; hash check | `.env/bin/python -B experiments/118_cap_judge/j01_radii.py` | 15 s |
| 2. Radii, caps, K and m, h3_max of 120 orbits with own code | `nice -n 5 .env/bin/python -B experiments/118_cap_judge/j02_recompute.py --workers 4` | 479 s wall; 1,868 CPU seconds |
| 3. Starting points, orders of the bodies, records of several circuits | `nice -n 5 .env/bin/python -B experiments/118_cap_judge/j03_record.py --workers 4` | 496 s wall; 1,601 CPU seconds |
| 4. Constants, table of the seven sets, the rule | `.env/bin/python -B experiments/118_cap_judge/j04_rule.py` | 2 s |
| 5. Attack and numbers for the protocol writer | `.env/bin/python -B experiments/118_cap_judge/j05_attack.py` | 3 s |
| Tests (17 pass) | `.env/bin/python -B -m pytest experiments/118_cap_judge/test_final_candidates.py -q -p no:cacheprovider` | 13 s |

Order: 1 before 4; 2 and 3 before 5, in either order; 4 before 5. Step 4 runs without step 2
and then leaves out the check with own values. Steps 2 and 3
accept `--limit n` for a trial on n orbits per group, which writes nothing. Seeds of the random
steps: [20270118, k] (`j_lib.SEED`). Steps 1, 4 and 5 give the same files when run again. A
different build of heyoka or NumPy can change the last digits of steps 2 and 3.

`verdict.md` and `frozen_candidates_v2.md` are written by hand from `rule.json`, `attack.json`,
`protocol_numbers.json` and `table.md`; no script writes them.

## 6. Results

The table of the seven sets (`results/118_cap_judge/table.md`; each cell: median x / half width /
near pairs right; in square brackets the number of orbits on which a cap binds):

| radius | opened | R4 | pilot2 | R3 | R2b | Lagrange, scoring half | hier114 | mean of the seven shares |
|---|---|---|---|---|---|---|---|---|
| rho_geo | -0.02 / 0.19 / 235 of 278 | -0.11 / 0.13 / 79 of 96 | -0.10 / 0.21 / 50 of 61 | -0.01 / 0.12 / 115 of 130 | +0.02 / 0.31 / 56 of 74 | -0.31 / 0.23 / 67 of 96 | -0.12 / 0.24 / 327 of 406 | 0.805 |
| PE | as rho_geo [0] | as rho_geo [0] | as rho_geo [0] | as rho_geo [0] | as rho_geo [0] | -0.04 / 0.23 / 77 of 96 [16] | -0.12 / 0.23 / 327 of 406 [3] | 0.820 |
| PN, c_N = 5.12 | as rho_geo [4] | as rho_geo [0] | as rho_geo [0] | as rho_geo [0] | as rho_geo [0] | +0.02 / 0.29 / 73 of 96 [17] | -0.12 / 0.24 / 327 of 406 [0] | 0.814 |
| min of both caps | as rho_geo [4] | as rho_geo [0] | as rho_geo [0] | as rho_geo [0] | as rho_geo [0] | +0.10 / 0.31 / 73 of 96 [21] | -0.12 / 0.23 / 327 of 406 [3] | 0.814 |
| rho_S2 | +0.09 / 0.23 / 222 of 278 | +0.01 / 0.16 / 85 of 96 | -0.01 / 0.33 / 47 of 61 | +0.27 / 0.20 / 96 of 130 | +0.32 / 0.42 / 49 of 74 | -0.12 / 0.33 / 74 of 96 | -0.04 / 0.27 / 327 of 406 | 0.776 |
| rho_cov x 0.637 | -0.00 / 0.21 / 229 of 278 | -0.05 / 0.13 / 85 of 96 | -0.06 / 0.28 / 48 of 61 | +0.12 / 0.12 / 104 of 130 | +0.14 / 0.33 / 53 of 74 | -0.15 / 0.30 / 73 of 96 | -0.07 / 0.25 / 334 of 406 | 0.799 |
| one refitted radius | 182 of 278 | 70 of 96 | 40 of 61 | 114 of 130 | 45 of 74 | 71 of 96 | 336 of 406 | 0.727 |

Where PN binds on the opened family the median x of the set does not change at two decimals; the
four orbits are in `verdict.md` section 6.2.

The rule (`rule.json`, key `rule`): 3(a) sets aside neither cap (change of the share 0.000 on
every catalogue set and on `hier114`); 3(b) PE minus PN = +0.0060, 95 % interval -0.0060 to
+0.0179 (10,000 resamples of orbits inside sets); the interval contains 0, so PN; 3(c) and 3(d)
do not apply. The outcome is the same for every c_N from 3 to 12.

What the deliverable holds (`final_candidates.py`): the inputs from a record (`linear_frame`,
`cover_of_record`, `normalising_map`, `h3_max_of_record`), the radii (`rho_geo`, `rho_S2`,
`rho_cov`, `E_perp`, `E_perp_of_orbit`, `N3`, `cap_E`, `cap_N`, `capped`, `cap_binds`,
`radii_of_orbit`, `primary`), the scope condition and the rule (`scope`, `predict_regular`), the
scoring (`measured_radius`, `x_value`, `near_pairs`, `score_set`, `refit_one_radius`), the
constants `C_E = 1.41`, `C_N = 5.12`, and the names `PRIMARY_BY_RULE = "PN"` and
`PRIMARY_OF_LOGBOOK_ENTRY_17 = "PE"`.

## 7. Limits

- **The outcome rests on a tie clause.** The data do not separate the caps, and on `hier114`
  neither acts. Everything known about either cap as a cap comes from the Lagrange family.
- **Not independent of the code of the freeze of 24 December.** The verdicts, stability angles,
  Krein signs, twist matrices and U are the stored ones; the order-3 return map, its chart and
  the basis of the reduced normal space are those of `src/rfi`. The twist matrix was read again
  from this experiment's own normal form on two orbits and on synthetic maps only.
- **The record scan** uses 16 starting points equally spaced in time and the 6 orders of the
  bodies; units were not varied.
- **Resampling intervals treat orbits as independent**; the generated sets are smooth
  three-parameter families. The sample sizes assumed for the test sets L and H (48) are a guess.
- **The scans of the cap constants on `hier114`** use the outcomes of that set; they are shown as
  evidence that the tuned constants do not transfer, and no number in any file comes from them.
- **Nothing of the blind family was looked at**; the statements about it in `verdict.md` section
  6.6 are conditional on its resembling the upper part of `hier114`.
- **A choice of mine:** all 53 `hier114` and all 55 Lagrange orbits were recomputed where the
  task asks for 12 of each, because c_N rests on 24 of the Lagrange orbits and the rule on all 53.
- No neighbour was run, so no measured radius here is new.

## 8. Files

`experiments/118_cap_judge/`

| File | Content |
|---|---|
| `README.md` | this file |
| `final_candidates.py` | the deliverable: inputs from a record, radii, "the cap binds", scope, rule, scoring; definitions in the module text |
| `test_final_candidates.py` | 17 tests; test 13 reproduces the development scores of the table |
| `j_lib.py` | guards, label v2 and share curves written again, scored sets, rank correlation |
| `j_data.py` | the seven sets assembled from stored tables; the rule for tuning a constant |
| `j01_radii.py` to `j05_attack.py` | the steps of section 5 |

`results/118_cap_judge/`

| File | Content |
|---|---|
| `verdict.md` | the verdict, with the argument and every number |
| `frozen_candidates_v2.md` | definitions of the primary, the comparators and the secondary readings |
| `table.md`, `rule.json` | the seven sets and every radius; the constants; the rule; sensitivity to c_N |
| `attack.json` | can `hier114` tell the caps apart; where a cap binds wrongly; `rho_geo` along X; record or orbit; tuned numbers |
| `protocol_numbers.json` | expected values on fresh orbits, the orbit-level reading, the level shift of the draws |
| `radii_check.json`, `hier_radii.csv`, `hier_share_curves.csv`, `lagrange_radii.csv`, `lagrange_share_curves.csv` | measured radii and share curves from the raw records; comparison with experiments 115 and 116; the hash check |
| `recompute.csv` | 120 orbits: every quantity recomputed with own code, beside the stored h3_max |
| `record_scan.csv`, `record_summary.csv` | h3_max and N3 from 16 starting points and 6 orders of the bodies, 120 orbits |
| `record_full.csv` | the linear frame from other starting points and another order, 36 orbits |
| `orbit_radii.csv` | every radius of every orbit of the seven sets |
