# Experiment 115: adversarial check of the Lagrange diagnosis (experiment 113)

**Status: DEVELOPMENT PHASE (iteration round 3 of 4, before the freeze), exploratory. Nothing here
is frozen and nothing here is a test result.** Every analysis choice was made with the
development outcomes in view. Written 26 December 2026 by a research agent for the coordinator.
Paths are relative to the campaign folder `investigations/rf-influence-v1`. Units: G = 1.
Results folder: `results/115_lagrange_verify/`. The full argument with every number is in
`results/115_lagrange_verify/verdict.md`; this file says what was done and how to run it.

## 1. Purpose

Round 3 will test a yes/no rule: "the neighbours of a repeating planar three-body orbit at
distance rho are regular over the horizon exactly when the orbit is linearly stable and
rho <= rho_pred", with rho_pred computed from the orbit alone. On elliptic Lagrange orbits the
primary candidate rho_geo was too generous. Experiment 113 measured a Lagrange development set and
proposed min(rho_geo, c_e / E_lin), a cap from the excursion of the linearised motion, with
c_e = 1.585. Before the coordinator changes the rule, this experiment

1. recomputes the measured radii, the combined radius and the headline scores of experiment 113
   with separate code and lists every disagreement;
2. attacks the mechanism behind the cap;
3. checks the outcome label on this family;
4. says what it would register, with the exact formula, tie rules and undefined cases as a
   function with tests.

## 2. Result in brief

- The numbers of experiment 113 are reproduced: 64 radii, 876 share values and 117 compared
  scores are equal; one wording difference (499 of 500 splits, not every split).
- **E_lin as coded in experiment 113 depends on rounding.** At a phase where the reference shape
  curve turns back (pericentre and apocentre of a Lagrange orbit) its tangent vanishes, and the
  code removes a direction made of rounding error. For 26 of 55 Lagrange orbits the value is up to
  23 % above the value without those phases; the same pilot orbit recorded from apocentre gives a
  value 21 % higher. With a definition that leaves those phases out (E_perp) the scores are the
  same within 2 near pairs and the tuned constant is 1.41, not 1.585.
- The mechanism "lost when the linearised excursion reaches the size of the orbit" is refuted as
  a law (rho_50 x E_lin runs from 0.38 to 2.27 between its 16 % and 84 % points, largest 7.4).
  This agrees with experiment 113's own conclusion.
- The excursion term is not a stand-in for the mass ratio, the eccentricity, the slow angle or
  kappa_exact (rank correlation of rho_50 with 1 / E_lin after removing each: +0.39 to +0.72).
- Inside the Lagrange family, rules with one tuned number and no mechanism (one factor for the
  family; a cap from the smallest mass) do as well on the held-out half within the noise. Applied
  unchanged to the catalogue sets they lower the pooled share of near pairs right from 0.837 to
  between 0.55 and 0.80; the cap c / E_lin changes none of the 307 catalogue orbits.
- The catalogue data cannot test the cap (it binds on 0 of 307 orbits); they bound its constant
  from below (about 0.96) and exclude the simpler rules.
- The horizon does not undo the result (at most -0.082 decades between 1,000 and 2,000 periods,
  -0.026 between 2,000 and 8,000).
- Label v2: the condition "near" removes 3 of 11,412 regular neighbours and decides no radius;
  there is no resolution floor on this family.
- Recommended for registration: primary min(rho_geo, 1.41 / E_lin), described as an empirical
  limit of validity with one number tuned on 24 Lagrange orbits and not as a mechanism;
  comparators rho_geo unchanged, rho_S2 and one refitted radius (`verdict.md` section 7).

## 3. Terms

- **Repeating orbit, neighbour, rung, ladder, rho.** A neighbour is a motion started at distance
  rho from the orbit in the scale-free norm of `src/rfi/neighbourhood.py`; a rung is one measured
  distance, the ladder the list of rungs.
- **Linearly stable.** Verdict "stable" of labeller A (`src/rfi/labels.py`) for displacements in
  the plane. The tables store the labeller's words `stable` and `unstable` in the column `verdict`.
- **Elliptic Lagrange orbit; beta, q, e.** Three masses on a rotating, pulsing equilateral
  triangle; beta = 27 (m1 m2 + m2 m3 + m3 m1) / (m1 + m2 + m3)^2, q = m3 / m2, e the eccentricity.
- **Regular and near (label v2); lost.** `experiments/100_label_repair/README.md` section 6:
  reaches the horizon, relative energy error at most 1e-9, MEGNO at most 3, and stored excursion at
  most 3 times the excursion of the linearised motion. Lost: any other neighbour.
- **rho_50, code.** The distance at which the share of regular-and-near neighbours falls through
  1/2 going up the ladder, interpolated in log rho; code 0 inside the ladder.
- **x, half width, near pair.** x = log10(measured rho_50 / predicted radius), x < 0: too generous.
  Half width: half of the 16 % to 84 % range of x. Near pair: an (orbit, rung) pair within half a
  decade of the measured rho_50; the rule is right for it when [rung <= predicted] equals
  [share >= 1/2].
- **rho_geo, rho_S2, rho_cov x 0.637.** The candidate radii of
  `results/106_refine_judge/frozen_candidates.md`.
- **E_lin and its versions.** The excursion of the linearised motion per unit rho, in units of
  the orbit's mass-weighted size ell, reached by half of the cloud of rays of rho_geo. Columns of
  `frames.csv`: `E_perp_all` (the rule of experiment 113: every phase kept), `E_perp` (phases where
  the tangent of the shape curve vanishes left out; the version proposed here), `E_turn` (the
  whole change of shape at those phases), `E_full` (the whole change of shape at every phase),
  `E_noise_min`, `E_noise_max` (smallest and largest value over 8 random tangent directions at
  those phases).
- **Cap, binds.** min(R, c_e / E_lin); the cap binds when c_e / E_lin is smaller than R.
- **Tuning half, scoring half, pilot.** The 48 linearly stable draws of experiment 113 split by
  its seeded permutation into 24 and 24; the 7 linearly stable pilot orbits of experiment 111.
- **Catalogue development sets.** opened (141), R4 (48), pilot2 (32), R3 (48), R2b with at least
  20 turns of the slower stability angle (38): 307 orbits of the master table of experiment 104.

## 4. What was read and what was not

Read (read-only):

- `results/113_lagrange_dev/`: `dev_neighbours.jsonl`, `dev_horizon_neighbours.jsonl`,
  `dev_prep.jsonl`; and for comparison `dev_orbit_table.csv`, `dev_share_curves.csv`,
  `catalogue_linear.csv`, `repair.json`, `split_check.json`, `dev_horizon.json`, the README,
  `diagnosis.md`, `repair.md`.
- `results/111_lagrange_rehearsal/`: `pilot_neighbours.jsonl`, `pilot_prep.jsonl`,
  `pilot_orbits.csv`, `pilot_tables.md`.
- `results/104_dev_master/` (`dev_orbits.parquet`, `dev_share_curves.parquet`),
  `results/106_refine_judge/predictions.csv`, and the `prep.jsonl` rows of the 307 catalogue
  development orbits in `results/080_lockbox/liliao_large__nonhier135445` (only the 141 sampled
  linearly stable orbits), `results/090_replication/{R3,R4,R2b}` and
  `results/070_regular_pilot/liliao_large__roadmap_case2`.
- Code imported read-only with bytecode writing switched off: `src/rfi` (dynamics,
  neighbourhood), `experiments/106_refine_judge/candidates.py`,
  `experiments/111_lagrange_rehearsal/lagrange_family.py`, and in `v05_checks.py` part (a) only
  `experiments/113_lagrange_dev/d_linear.py`.

Computed: one period of the linearised equations for each of the 55 linearly stable Lagrange
development orbits and the 307 catalogue development orbits (several grids), and for three pilot
orbits recorded from other starting phases. No neighbour was run.

Not read, not done:

- `RFI_UNSEAL_LOCKBOX` was never set (`v_lib.py` refuses to run if it is). No file under
  `data/*/sealed/` was opened. No catalogue was loaded. `data/liliao_large/loader.py` was not run.
- Nothing was computed on a reserved test orbit. `results/102_round3_sets/A_candidates.json`,
  `D_candidates.json` and the `*candidates*.json` files of `results/110_round3_test/sets/` were
  searched as text for id strings only, to refuse such orbits; no id was printed. Of
  `lagrange_family.test_params()` only the parameter triples were compared; `test_list()` was
  never called.
- No file of experiments 080, 110, 111, 112, 113 or of `src/rfi` was edited.
- No paper was opened.

## 5. How to run

From the campaign folder. `-B` keeps Python from writing bytecode folders. At most 3 worker
processes. Run times on an Apple M4 Pro that other agents were using at the same time.

| Step | Command | Run time |
|---|---|---|
| 1. Radii and label check from the stored records | `.env/bin/python -B experiments/115_lagrange_verify/v01_radii.py` | 1 s |
| 2. Linear frames, E_lin and candidate radii of 362 orbits | `nice -n 5 .env/bin/python -B experiments/115_lagrange_verify/v02_frames.py --workers 3` | 622 s wall, 1,849 s CPU |
| 3. Scores and list of disagreements | `.env/bin/python -B experiments/115_lagrange_verify/v03_scores.py` | 1 s |
| 4. Attacks on the mechanism | `.env/bin/python -B experiments/115_lagrange_verify/v04_attack.py` | 9 s |
| 5. Rounding-level tangent, resolution floor, grid, starting phase | `.env/bin/python -B experiments/115_lagrange_verify/v05_checks.py` | 76 s |
| 6. Six sets, six candidates, rules without mechanism | `.env/bin/python -B experiments/115_lagrange_verify/v06_primary.py` | 1 s |
| 7. Coarser grids on catalogue orbits | `nice -n 5 .env/bin/python -B experiments/115_lagrange_verify/v07_convergence.py --workers 3` | 37 s |
| Tests (13 pass) | `.env/bin/python -B -m pytest experiments/115_lagrange_verify/test_capped_radius.py -q -p no:cacheprovider` | 9 s |

Order: 1 and 2 before 3; 3 before 4; 4 before 6; 1 and 2 before 5 and 7. Seeds of the random
steps: [20270101, k] (`v_lib.SEED`). A different build of heyoka or NumPy can change the
rounding-level quantities of step 5 part (a) and, through them, the column `E_perp_all`.

## 6. Results

Tables and every number: `results/115_lagrange_verify/verdict.md`. Summary of the scores of the
recommended radius (`primary.md`): near pairs right on the five catalogue sets 0.845, 0.823,
0.820, 0.885, 0.757, the same as rho_geo (the cap binds on 0 of 307 orbits); on the scoring half
of the Lagrange development set 77 of 96 (0.802) against 67 of 96 (0.698) for rho_geo, median x
-0.04 against -0.31; on the 7 pilot orbits 25 of 28 against 17 of 28; mean of the six shares
0.822 against 0.805; sd of the six set medians of x 0.051 against 0.121.

The radius as it would be frozen: `capped_radius.py` (`E_lin_of_orbit`, `rho_capped`, `cap_binds`,
`predict_regular`), with C_E = 1.41 and the definition, ties and undefined cases in its module
text and in `verdict.md` section 7.2.

## 7. Limits

- The recommendation rests on one family; no orbit outside the Lagrange family has been measured
  where the cap binds. The separation of the cap from simpler one-number rules rests largely on
  one catalogue set (R3).
- The choice of E_perp among four versions was made with the scores of all versions in view; only
  the constant 1.41 follows a rule set beforehand (median x = 0 on the tuning half).
- Intervals over splits and resamples treat the orbits as independent; they come from a smooth
  three-parameter family.
- Not recomputed: the catalogue radii and share curves (master table), L of experiment 101 for
  the Lagrange orbits, and of experiment 113 the higher order caps, the size of the neglected
  normal-form terms, the libration rhythm curves, the other limits, the single-neighbour ROC
  areas and the re-integrated trajectories.
- The frozen functions of `src/rfi` and the judge's candidate functions are shared with
  experiment 113.
- For the long orbits of R2b, E_lin still rises between every 4th phase and every phase; no finer
  grid exists in the definition. No product rho_geo x E_lin there exceeds 0.21.
- An error of mine, corrected before any computation: the guard against reserved orbits initially
  read every JSON file of `results/110_round3_test/sets/`, the exclusion lists among them
  (which name development orbits), and refused all work. It now reads the candidate files only.
- A second change of mine during the work: the shape functional was initially evaluated on every
  4th phase; after `v07_convergence.py` showed that this is not converged for R2b, every table was
  computed again on every phase. No Lagrange score changed.

## 8. Files

`experiments/115_lagrange_verify/`

| File | Content |
|---|---|
| `v_lib.py` | guards, label v2 and rho_50 written again, scoring, rank correlations, the linear frame of one orbit, E_lin |
| `v_data.py` | assembled tables of the Lagrange and catalogue development orbits |
| `v01_radii.py` to `v07_convergence.py` | the steps of section 5 |
| `capped_radius.py` | the capped radius as it would be frozen |
| `test_capped_radius.py` | 13 tests |

`results/115_lagrange_verify/`

| File | Content |
|---|---|
| `verdict.md` | the verdict, with the argument and every number |
| `radii.csv`, `share_curves.csv`, `radii_check.json` | measured radii and share curves from the raw records; comparison with experiment 113; horizon and sampling noise |
| `horizon_8000.csv` | radii of 12 orbits at 2,000, 4,000 and 8,000 periods |
| `label_check.json`, `neighbour_ratios.parquet`, `stored_linear_excursion_by_orbit.csv` | label v2 on this family, per neighbour |
| `frames.csv` | per orbit (362): E_lin in every version, kappa_exact, candidate radii, ray-by-ray radii |
| `scores.json`, `scores.md` | recomputed scores; agreements and disagreements with experiment 113 |
| `attack.json` | proxies, rules without mechanism, the constant, where the cap binds, transfer |
| `checks.json` | rounding-level tangent in experiment 113's code; resolution floor; grid; starting phase |
| `convergence_catalogue.csv`, `convergence_catalogue.json` | coarser grids against the registered grid on 110 catalogue orbits |
| `primary.json`, `primary.md` | six sets, six candidates; the rules without mechanism on the catalogue sets |
