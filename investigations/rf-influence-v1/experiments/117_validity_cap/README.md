# Experiment 117: the normal-form cap as a defined quantity, and its comparison with the excursion cap

**Status: DEVELOPMENT PHASE (iteration round 3, before the freeze), exploratory. Nothing here is
frozen and nothing here is a test result.** Every analysis choice was made with the development
outcomes in view, with one exception: the list of forms to be scored and the order of the criteria
for a recommendation were written down before any score was computed
(`criteria_before_scores.txt`). Written 26 December 2026 by a research agent for the coordinator.
Paths are relative to the campaign folder `investigations/rf-influence-v1`. Units: G = 1.
Results folder: `results/117_validity_cap/`. The full argument with every table is in
`results/117_validity_cap/cap_study.md`; this file says what was done and how to run it.

## 1. Purpose

Round 3 will test a yes/no rule: "the neighbours of a repeating planar three-body orbit at distance
rho are regular over the horizon exactly when the orbit is linearly stable and rho <= rho_pred",
with rho_pred computed from the orbit alone. The primary candidate rho_geo is too generous on
elliptic Lagrange orbits. Two caps compete as a stated limit of validity (LOGBOOK entry 16):

- PE = min(rho_geo, 1.41 / E_perp), the excursion cap of experiment 115;
- PN = min(rho_geo, c_N x N3), N3 = 1 / sqrt(h3_max x kappa_exact), a cap from the normal form
  itself, which the coordinator had tried once from stored tables.

This experiment (a) says exactly what N3 is, (b) checks with numbers whether it is a property of
the orbit, (c) defines a small set of forms and tunes one constant for each on the tuning half of
the Lagrange development set, (d) applies each form unchanged to the five catalogue development
sets, (e) compares it with the excursion cap, and (f) delivers the functions with tests. It does
not touch the families hier114 and hpro114, on which the choice between the caps is made later.

## 2. Result in brief

1. **What N3 is.** N3 = 1 / sqrt(h3_max x kappa_exact): the distance at which the largest
   coefficient of the cubic part of the normalising change of variables, times the mean squared
   mode amplitude, equals 1. Every cubic term is removed except the 8 that are resonant for
   every orbit; there is no threshold on the divisor. min(N2, N3) is the campaign's score S3 with
   the conversion of rho_S2. h3_max recomputed here equals the stored value on all 362 orbits
   (largest relative difference 4.4e-16).
2. **As stored it is a property of the record, not of the orbit.** Between 16 starting phases
   the stored N3 of a Lagrange development orbit changes by a median factor 22 (largest 55); with
   the bodies numbered in another order it changes by a factor of up to 10.4 on the Lagrange set
   and 1.8 on the opened family; with another unit of length or mass by up to 1.8 on catalogue
   orbits. The cause is the chart of `rfi.normal_form`: origin at body 3, section orthogonal in
   the Euclidean metric of those coordinates. The integrator tolerance (below 1e-4), the phase
   and length of the mode vectors, and records of three circuits (h3_max equal to 3e-11) are
   harmless.
3. **A form that is a property of the orbit.** In the chart of the neighbour draw h3_max does not
   depend on the numbering or the units (largest change 1 %) and varies smoothly along the orbit.
   N3_worst (largest h3_max over 16 sections) and N3_typ (typical section) are numbers of the
   orbit. On the Lagrange set they describe the measured radius better than the stored form
   (rank correlation 0.90 and 0.95 against 0.86; rho_geo 0.84; 1 / E_perp 0.57), and their tuned
   constants are 1.33 and 0.61, against 5.12 for the stored form (the principled value is 1).
4. **Scores on the Lagrange scoring half** (share of near pairs right; rho_geo 0.698, excursion
   cap 0.802): stored N3 0.760, N2 and min(N2, N3) 0.729, cloud form 0.781, N3_worst 0.792,
   N3_typ 0.865. Pilot (rho_geo 17 of 28, excursion cap 25 of 28): 25, 20, 24, 24, 24 of 28.
5. **No harm.** The four stored forms bind on 0 to 4 of 307 catalogue orbits and change no
   catalogue score. N3_worst binds on 132 and lowers the share on pilot2 by 0.115; N3_typ binds
   on 206 and lowers it by 0.083 (opened), 0.213 (pilot2), 0.027 (R2b). Both are set aside by the
   rule of LOGBOOK entry 16, decision 3(a). The stored form passes because its chart makes N3
   4.1 times smaller on the Lagrange set (median) and 1.00 to 1.08 times smaller on the catalogue
   sets: a factor of the coordinates, not of the orbits.
6. **A form added after the scores** (N3x: the nearest resonance line left out, because on the
   opened family, R4 and pilot2 the coefficient is set by one small divisor of a line that
   rho_geo already counts) binds on fewer catalogue orbits and is still set aside (pilot2 -0.098
   and -0.049).
7. **Head to head.** Mean share over the six sets: rho_geo 0.805, excursion cap 0.822, stored N3
   0.815, N3_worst 0.807, N3_typ 0.777. Stored N3 minus excursion cap: -0.007 [-0.021, +0.005]
   on the six sets, -0.042 [-0.125, +0.031] on the Lagrange scoring half.
8. **Recommendation.** No form of the normal-form cap is recommended as the primary. The
   normal-form cap is not better defined than the excursion cap (as stored it depends on the
   record), and made into a property of the orbit it is not better as a cap (set aside on
   catalogue sets). If PN is still entered in the comparison on hier114, the one form not set
   aside is the stored one with **c_N = 5.12**, to be called a quantity of the record.
9. **Outside the cap question** (a hypothesis): the orbit-level distance has nearly the same
   level on all six sets (medians of rho_50 / N3_typ from 0.41 to 1.75 with no tuned number);
   with the nearest line left out, 0.57 x N3x_typ alone scores 0.782 on the six sets (smallest
   set 0.736) against 0.805 (0.698) for rho_geo.

## 3. Terms

- **Repeating orbit, neighbour, rho, rung, ladder.** A neighbour is a motion started at distance
  rho from the orbit in the scale-free norm of `src/rfi/neighbourhood.py` (positions in units of
  the orbit's size ell, velocities in units of its mean speed u, mass-weighted); a rung is one
  measured distance, the ladder the list of rungs.
- **Linearly stable.** Verdict "stable" of labeller A (`src/rfi/labels.py`) for displacements in
  the plane.
- **Regular (label v2), rho_50.** `experiments/100_label_repair/README.md` section 6. rho_50 is
  the distance at which the share of regular neighbours falls through 1/2 going up the ladder,
  interpolated in log rho.
- **x, half width, near pair, share of near pairs right.** x = log10(measured rho_50 / predicted
  radius), x < 0: too generous. Half width: half of the 16 % to 84 % range of x. Near pair: an
  (orbit, rung) pair within half a decade of the measured rho_50; the rule is right for it when
  [rung <= predicted] equals [share >= 1/2] (`results/106_refine_judge/frozen_candidates.md`).
- **rho_geo, kappa_exact, stability angles omega_1 <= omega_2, Krein signs, twist matrix.** As in
  `frozen_candidates.md` sections 1 and 2.
- **Return map, section, chart.** The return map follows a displaced motion once round the orbit
  and records where it comes back on a 4-dimensional surface through a point of the orbit (the
  section). A chart is a choice of coordinates on the section.
- **Normalising change of variables; h2_max, h3_max; resonance vector; divisor.** The change of
  variables that turns the return map into a pure twist up to third order; h2_max and h3_max are
  the largest coefficients of its quadratic and cubic parts (`rfi.normal_form.birkhoff`); each
  coefficient is a coefficient of the map divided by a divisor 2 |sin(pi k . omega)|, k the
  resonance vector of the term. Exact text: `validity_cap.py`, section 1 of the module text.
- **N3, N2, N23, N3c** (record-level forms) and **N3_worst, N3_typ** (orbit-level forms).
  `validity_cap.py`, sections 2 and 3 of the module text; `cap_study.md` section 4.
- **Default chart.** The chart of `rfi.normal_form.Frame`: positions relative to body 3, section
  orthogonal to the flow and rotation directions in the plain Euclidean metric of those
  coordinates. The stored h2_max and h3_max belong to it, at the record's starting state.
- **Chart of the neighbour draw.** The same construction with orthogonality in the scale-free
  norm: the section is the space in which the campaign draws its neighbours
  (`c_lib.make_norm_frame`).
- **Reliable section.** A section at which the computed twist matrix equals the stored one to
  1e-3 and the angles to 1e-6 turns (the twist does not depend on the section, so a larger
  difference means the third-order expansion was computed badly there).
- **E_perp, PE.** Experiment 115 (`experiments/115_lagrange_verify/capped_radius.py`).
- **Tuning half, scoring half, pilot.** The 48 linearly stable Lagrange draws of experiment 113
  split by its seeded permutation (`numpy.random.default_rng([20261231, 2])`) into 24 and 24; the
  7 linearly stable pilot orbits of experiment 111.
- **Catalogue development sets.** opened (141), R4 (48), pilot2 (32), R3 (48), R2b with at least
  20 turns of the slower stability angle (38): 307 orbits of the master table of experiment 104.
- **A cap binds** on an orbit when it is smaller than rho_geo there. **Set aside**: the rule of
  LOGBOOK entry 16, decision 3(a): a cap that lowers the share of near pairs right by more than
  0.02 on a catalogue set.

## 4. What was read and what was not

Read (read-only):

- `results/113_lagrange_dev/` (`dev_prep.jsonl`, `dev_orbit_table.csv`, the stored mode
  projections in `linear_frames/` and `catalogue_frames/`), `results/111_lagrange_rehearsal/`
  (`pilot_prep.jsonl`), `results/115_lagrange_verify/` (`frames.csv`, `radii.csv`,
  `share_curves.csv`, through `v_data.py`), `results/104_dev_master/` (`dev_orbits.parquet`,
  `dev_share_curves.parquet`), `results/106_refine_judge/predictions.csv`,
  `results/105_refine_geometry/primitive.csv`, and the `prep.jsonl` rows of the 307 catalogue
  development orbits (`results/080_lockbox/liliao_large__nonhier135445`: only the 141 sampled
  linearly stable orbits; `results/090_replication/{R3,R4,R2b}`;
  `results/070_regular_pilot/liliao_large__roadmap_case2`) and of the 31 orbits of pilot1
  (`results/070_regular_pilot/liliao_large__roadmap_case1`, for the check of records of several
  circuits only). Each `prep.jsonl` is parsed whole; only the rows of the orbits named are used.
- `results/registry.csv` (its header and, as a model, the row of experiment 115; see the two
  breaches below) and `LOGBOOK.md` entries 14 to 16.
- Code imported read-only with bytecode writing switched off: `src/rfi` (normal_form, dynamics,
  neighbourhood), `experiments/115_lagrange_verify` (`v_lib.py`: guards, scoring, rank
  correlations; `v_data.py`: assembled tables) and through it
  `experiments/106_refine_judge/candidates.py` and
  `experiments/111_lagrange_rehearsal/lagrange_family.py`.
- One function of `rfi.normal_form` (`flow_jet`) is wrapped in memory, in the running process
  only, so that two charts at one base point share one integration (`c_lib.cached_flow_jet`). No
  file of `src/rfi` is changed.

Computed: third-order expansions of the reduced return map of the 362 development orbits at 16
points of each orbit, of 79 of them at 64 points, and 192 single checks (six orbits from five
phases at two tolerances; numbering and units on 107 orbits; record against one circuit on 79).
No neighbour was run.

Not read, not done:

- `RFI_UNSEAL_LOCKBOX` was never set (`c_lib.py` refuses to run if it is). No file under
  `data/*/sealed/` was opened. No catalogue was loaded. `data/liliao_large/loader.py` was not run.
- Nothing was computed on a reserved test orbit. The candidate files of the coming test are
  searched as text for id strings only, through the guard of experiment 115
  (`v_lib.assert_not_reserved`), to refuse such orbits; no id was printed. Of
  `lagrange_family.test_params()` only the parameter triples are compared
  (`v_lib.assert_lagrange_allowed`); `test_list()` was never called.
- **Families hier114 and hpro114**: no file of `experiments/114_unseen_family`,
  `results/114_unseen_family`, `experiments/116_hier_dev` or `results/116_hier_dev` was opened or
  imported; no orbit of either family was generated or computed on. (The task text listed the
  README of experiment 114 as background and also forbade reading that folder; it was not read.
  What was known here of those families during the work is LOGBOOK entry 16, which gives the
  range of the pilot radii of both families.)
- **Two breaches of that rule, both through `results/registry.csv`, the shared file to which
  this experiment appends a row.** (i) At about 04:05 GMT, while its format was being checked,
  the end of the file was shown on the console and with it the row of experiment 114; that row
  holds no radius and no score. (ii) At 05:58 GMT, when the row of experiment 115 was printed as
  a model, a filter on the text "115_lagrange_verify" also matched the row of experiment 116,
  and its summary of the hier114 development set was shown: scores of rho_geo there, and the
  statements that the excursion cap binds on 3 of 53 orbits and that the stored normal-form cap
  binds on none for the constants tried. This happened after `orbit_table.csv`, `definition.json`,
  `scores.json`, `validity_cap.py`, the tests and every table and sentence of `cap_study.md` and
  of this README's sections 2, 6 and 7 were final (file times 05:52 to 05:58; SHA-256 at that
  moment: `scores.json` 2b06c6df...a9c0e14, `definition.json` b1dd2456...1fa2b6, `orbit_table.csv`
  2e870423...13c1506, `validity_cap.py` 15c6b4e9...6fb9390). Nothing of it was used. Changed
  afterwards: this paragraph, one sentence at the head of `cap_study.md`, the registry row of
  this experiment, and the removal of scratch files.
- No file of experiments 080 or 100 to 115, of their results folders or of `src/rfi` was edited.
- No paper was opened.

## 5. How to run

From the campaign folder. `-B` keeps Python from writing bytecode folders. At most 3 worker
processes. Run times on an Apple M4 Pro that another agent was using at the same time (8 of its
14 cores).

| Step | Command | Run time |
|---|---|---|
| 1. Normal forms at 16 sections, two charts, 362 orbits | `nice -n 5 .env/bin/python -B experiments/117_validity_cap/c01_sections.py --workers 3` | 15,552 CPU seconds in all (about 1.5 hours wall on 3 workers). As run: Lagrange and four catalogue sets 1,736 s wall on 3 workers; R2b (38 long orbits, 10,400 CPU seconds) on 2 workers, stopped by the agent after 14 orbits and continued on 3 workers (1,659 s wall for the other 24) |
| 1b. 64 sections for 79 orbits | the same with `--conv` | 1,569 s wall on 1 worker |
| 2. Direct checks (192 single tasks) | `nice -n 5 .env/bin/python -B experiments/117_validity_cap/c02_checks.py --workers 3` | 368 s wall on 1 worker |
| 3. One table of the 362 orbits | `.env/bin/python -B experiments/117_validity_cap/c03_table.py` | 7 s |
| 4. Definitional checks (a) to (e) | `.env/bin/python -B experiments/117_validity_cap/c04_definition.py` | 25 s |
| 5. Constants, scores, no harm, head to head | `.env/bin/python -B experiments/117_validity_cap/c05_scores.py` | 5 s |
| 6. Report | `.env/bin/python -B experiments/117_validity_cap/c06_report.py` | 1 s |
| Tests (18 pass) | `.env/bin/python -B -m pytest experiments/117_validity_cap/test_validity_cap.py -q -p no:cacheprovider` | 3 s |

`--sets lagrange,opened` restricts step 1 to some sets; `--partial` lets steps 3 to 5 run on an
unfinished step 1 (trial runs; step 5 then writes nothing).

Order: 1 before 3; 2 and 3 before 4; 3 before 5; 4 and 5 before 6. Steps 1 and 1b are resumable
(an orbit whose file exists is skipped). Seeds of the random steps: [20270117, k] (`c_lib.SEED`).
A different build of heyoka or NumPy can change which sections near a close approach are reliable
and, through them, N3_worst of orbits of the opened family and R2b.

## 6. Results

Tables and every number: `results/117_validity_cap/cap_study.md`.

The constants (median x = 0 on the 24 orbits of the tuning half; `scores.json`, key `constants`;
table `C_N` of `validity_cap.py`):

| form | c_N | 95 % of 500 other splits | Lagrange scoring half: median x / half width / near pairs right | pilot | catalogue orbits where it binds | set aside on |
|---|---|---|---|---|---|---|
| rho_geo alone | - | - | -0.31 / 0.23 / 67 of 96 (0.698) | 17 of 28 | - | - |
| excursion cap PE | 1.41 | 0.98 to 1.60 | -0.04 / 0.23 / 77 of 96 (0.802) | 25 of 28 | 0 of 307 | no |
| N3 (stored) | 5.12 | 3.80 to 7.53 | +0.02 / 0.29 / 73 of 96 (0.760) | 25 of 28 | 4 of 307 | no |
| N2 (stored); min(N2, N3) | 52.8 | 33.1 to 77.5 | -0.08 / 0.47 / 70 of 96 (0.729) | 20 of 28 | 0 of 307 | no |
| N3 cloud (stored chart) | 2.90 | 2.12 to 3.69 | -0.00 / 0.26 / 75 of 96 (0.781) | 24 of 28 | 2 of 307 | no |
| N3_worst (orbit level) | 1.33 | 0.98 to 1.68 | -0.07 / 0.28 / 76 of 96 (0.792) | 24 of 28 | 132 of 307 | pilot2 (-0.115) |
| N3_typ (orbit level) | 0.610 | 0.56 to 0.68 | +0.03 / 0.10 / 83 of 96 (0.865) | 24 of 28 | 206 of 307 | opened (-0.083), pilot2 (-0.213), R2b (-0.027) |
| N3x_worst (added after the scores) | 1.33 | 0.93 to 1.68 | -0.07 / 0.28 / 76 of 96 (0.792) | 24 of 28 | 58 of 307 | pilot2 (-0.098) |
| N3x_typ (added after the scores) | 0.571 | 0.45 to 0.66 | +0.04 / 0.16 / 80 of 96 (0.833) | 24 of 28 | 140 of 307 | pilot2 (-0.049), R2b (-0.027) |

The stored form would start to harm a catalogue set only at c = 1.75 or below, 0.34 of its tuned
value. In the band of beta from 0.08 to 0.12 (12 orbits) every cap is too strict: median x +0.47
for the excursion cap, +0.29 for the stored N3, +0.26 for N3_worst, +0.13 for N3_typ.

What the deliverable holds (`validity_cap.py`): `normalising_map` (the coefficients from the
order-3 expansion of the return map), `N3`, `N2`, `N23`, `N3_cloud`, `N_from_record` (stored
fields), `N3_orbit_from_sections` and `N3_orbit_of_record` (the orbit-level forms),
`h3_off_nearest_line`, `rho_capped`, `cap_binds`, `predict_regular`, the table `C_N`,
`RECOMMENDED = None`. Ties and undefined cases follow
`experiments/115_lagrange_verify/capped_radius.py` and are listed in section 4 of the module text.

## 7. Limits

- **The chart of the neighbour draw is one covariant choice, not the only one.** The orbit-level
  numbers are properties of the orbit given that chart. It was chosen because it is the chart in
  which the distance rho itself is defined; no other covariant chart was tried.
- **Sections near close approaches cannot be computed in double precision.** On the opened family
  a median of 14 of 16 sections is reliable (5 orbits have 4 to 7); one orbit of R2b has 2 and
  the orbit-level forms are undefined there. For those sets the largest h3_max over the orbit is
  not known, and with 64 sections N3_typ moved by more than 10 % on 2 of 6 orbits of the opened
  family when the grid was moved along the orbit. R2b was not checked with 64 sections.
- **One family.** Every constant comes from 24 Lagrange orbits and every Lagrange score from 24
  more and 7 pilot orbits of the same smooth three-parameter family. Intervals over splits and
  resamples treat the orbits as independent.
- **Eight forms were scored on 24 orbits**, six listed before the scores and two added after.
  Differences of 0.02 to 0.06 in the share of near pairs right are inside the resampling
  intervals.
- **N3x was defined after the scores were seen.** It has no tuned number, and it is one of
  several ways a double-counted line could have been left out. The quadratic step stays inside
  h3_max, so the divisors of the lines of order 1 and 3 are not removed by it.
- **The cloud form** uses the largest single term, not the sum of the terms; no other cloud form
  was tried.
- Not recomputed: rho_geo, E_perp, kappa_exact, the measured radii and the share curves (taken
  from experiments 104, 113 and 115), and K, m of the records of several circuits (experiment
  105). The scoring functions are those of experiment 115 (`v_lib.Scored`); the excursion cap
  and rho_geo alone reproduce `results/115_lagrange_verify/primary.md` (mean of six shares 0.822
  and 0.805).
- **hier114 and hpro114 were not touched.** How much the stored N3 of those families depends on
  the numbering of their bodies and on where their records start is not known here.
- A change made during the work: the orbit-level forms were at the start defined over all 16
  sections; the scan showed sections with a wrong twist matrix near close approaches, and the
  rule of reliable sections (twist within 1e-3 of the stored one, the error bound of the
  pipeline) was added. No score of any form had been computed at that time; rank correlations on
  the Lagrange set, where every section is reliable, had been looked at.
- An error of mine, corrected: the check of records of several circuits at first compared
  resonance vectors without matching the modes (the slow mode of the record is the complex
  conjugate of the circuit's) and reported that no orbit kept its vector; with the modes matched
  all 79 do.

## 8. Files

`experiments/117_validity_cap/`

| File | Content |
|---|---|
| `README.md` | this file |
| `criteria_before_scores.txt` | forms to be scored and order of the criteria, written before any score |
| `c_lib.py` | guards; the 362 orbits; phases in the stretched time; the chart of the neighbour draw (`make_norm_frame`); order-3 jets in two charts |
| `validity_cap.py` | the deliverable: the normalising change of variables, the six forms of N, the capped radius, "the cap binds", the yes/no rule, the tuned constants; ties and undefined cases in the module text |
| `test_validity_cap.py` | 18 tests |
| `c01_sections.py` to `c06_report.py` | the steps of section 5 |

`results/117_validity_cap/`

| File | Content |
|---|---|
| `cap_study.md` | the report |
| `sections/<set>__<id>.npz` | per orbit: 16 sections, both charts: h2_max, h3_max, per-vector tables, twist, angles; complex coefficient tensors at the record's start; tolerance 1e-15 at the start |
| `sections64/` | 64 sections for 79 orbits |
| `sections_run.json` | run log of step 1 |
| `checks_raw.json` | step 2 |
| `orbit_table.csv`, `table_checks.json` | one row per orbit with every form of N; equality checks against stored values |
| `definition.json` | the definitional checks (a) to (e) |
| `scores.json`, `disagreements.csv` | constants, Lagrange scores, no harm, head to head |
