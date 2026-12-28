# Experiment 110: the test pipeline of round 3 (DEVELOPMENT PHASE)

Written 26 December 2026; rewritten the same day after `LOGBOOK.md` entry 17 and the
coordinator's decisions U1 to U7. Units: G = 1. Iteration round 3 of 4; no lock-box opening
(openings stay at 1 of 3). Paths are relative to the campaign folder
`investigations/rf-influence-v1`. Code: `experiments/110_round3_test/` and `src/rfi_r3/`.
Results: `results/110_round3_test/`.

**Repaired on 26 December 2026 after three adversarial reviews. Section 13 lists what changed;
where an earlier section and section 13 differ, section 13 and `PROTOCOL_ROUND3.md` hold.**

**Changed once more on 26 December 2026 after the last check before the freeze. Section 14 lists
what changed; where an earlier section (section 13 included) and section 14 differ, section 14
and `PROTOCOL_ROUND3.md` hold.**

**Status of everything in this folder: development phase.** Nothing here is frozen and nothing
here is a test result. The pipeline was built and run on development orbits only: orbits that the
campaign had measured before and whose outcomes were known. No orbit of a test set (A, D, C2, L,
H, U) was prepared, predicted or measured. Nothing at all was computed, stored or printed for an
orbit of the family `hpro114` (set U). The code refuses to do more until the round-3 manifest
exists (section 4.3). No claim of originality is made, and nothing is rigorous (double precision,
no interval arithmetic).

## 1. Purpose and result in brief

Round 3 will test, on orbits never measured before, the yes/no rule "a neighbour cloud at distance
rho from a repeating planar three-body orbit is regular over the measurement horizon exactly when
the orbit is linearly stable and rho <= rho_pred", with rho_pred computed from the orbit alone.
This experiment is the machinery of that test:

1. **Predictions from one orbit** (`r3_predict.py`, `r3_candidates.py`, `r3_caps.py`): the
   primary radius P = PE = min(rho_geo, 1.41 / E_perp), the comparators, the secondary readings,
   the scope flags, the strata, and K and m of the primitive orbit by three calculations that
   must agree.
2. **The selection rules of the six sets** (`r3_sets.py`, `r3_run.py`), written so that a set is
   one entry of a config file.
3. **The run** (`r3_run.py`): stage 1 writes the predictions and their SHA-256 before any
   neighbour run of the set; stage 2 runs the neighbours with the frozen sampler, run settings and
   worker; stage 3 builds the per-orbit table (`r3_tables.py`) and hands over to the analysis
   script `r3_analyse.py`, which the statistics agent wrote.
4. **A guard** (`src/rfi_r3/catalog_round3.py`) through which every script loads catalogue data
   and generated families, and **a freeze guard** (`r3_lib.py`) that refuses every orbit of a test
   set before the freeze.

What was shown on development orbits (sections 6 and 7):

- The copies of the candidate functions return the values of experiment 118 for 415 of 415
  development orbits: rho_geo, E_perp, PE, PN and rho_S2 agree to a relative 4.4e-12 (the stored
  table holds 12 digits of rho_geo).
- The three calculations of K and m agree for 415 of 415 (K = 3 for the 48 orbits of R3, K = 1
  for the 367 others).
- The stratum "large displacement" reproduces the count of experiment 118 on the `hier114`
  development set: 26 of 53 orbits, 8 with X from 2.5 to 4 and 18 with X from 4 to 8.
- The rehearsal ran end to end on 22 development orbits in six sets. Its 9,752 neighbour records
  equal the stored records of the same draws field for field, its 416 records of 8,000 periods
  equal those of experiment 116, the measured radii of the 13 linearly stable orbits run with 32
  neighbours per rung equal the stored radii, and the predictions equal experiments 106 and 118.
- The lists: set A unchanged by a rerun of the exclusion logic; no candidate of D or C2 named in
  a result file; no candidate of L or H has the parameters of an entry of its exclusion list.

## 2. Terms

- **Repeating orbit, neighbour, rung, ladder.** A repeating orbit returns to its starting state
  after one period, up to a rotation. A neighbour is a motion started at distance rho from the
  orbit in the scale-free norm of `src/rfi/neighbourhood.py` (1 is roughly the orbit's own size).
  A rung is one measured distance; the ladder is the list of rungs of a set.
- **Linearly stable / linearly unstable.** Verdict of labeller A (`src/rfi/labels.py`) for
  displacements in the plane; **undecided** when double precision cannot place the orbit. The
  words `stable`, `unstable`, `undecided` in a file, a key or a column are that labeller's codes
  and nothing more.
- **Horizon N.** The number of periods after which a neighbour is read (2,000; half horizon
  1,000). A **second measurement** follows the same neighbours for 8,000 periods.
- **Label v2.** Candidate "c" of `experiments/100_label_repair/label_v2.py`, unchanged (c_l = 3,
  g = 3): a neighbour is regular at horizon N when it reaches N periods, its relative energy
  error is at most 1e-9, its MEGNO (a chaos indicator) is finite and at most 3, and its stored
  excursion is at most 3 times the excursion of the linearised motion of the same starting
  displacement. **Bound off**: the same without the last condition; reported, never deciding.
- **Share; rho_50; censoring code.** The share of a rung is the number of its regular neighbours
  divided by all its sampled neighbours. rho_50 is read by `rfi.neighbourhood.regular_radius`:
  the lowest pair of consecutive rungs at which the share goes from at least 1/2 to below 1/2,
  interpolated linearly in log rho. Code 0: inside the ladder. Code -1: the share is below 1/2
  at the smallest rung (value = smallest rung / 3). Code +1: the share never falls through 1/2
  (value = largest rung x 3).
- **Stability angles omega_1 <= omega_2** (turns per period), **Krein signs**, **twist matrix
  tau**, **U = T |H|**, **h3_max**: from `rfi.normal_form.analyse`, stored by the frozen
  preparation; "twist status ok" is that function's status. **Mode projections c_j(phi), weights
  w, kappa_exact**: `results/118_cap_judge/frozen_candidates_v2.md` section 2.4.
- **Primitive orbit, K, m.** A record whose state returns, up to a rotation, already after T / K
  is K circuits of a shorter (primitive) orbit; omega_j = K omega'_j - m_j with whole numbers m_j.
- **rho_geo.** The distance at which half of a fixed cloud of displacements (128 directions on
  every second of 2,048 phases) has reached a set fraction of the way, in action, to a resonance
  line of order 4 or less (`frozen_candidates_v2.md` section 3). Comparator **C2**.
- **E_perp.** The lowest-order excursion of the shape (the three pair distances divided by the
  orbit's size) per unit displacement, measured orthogonally to the curve that the shape of the
  orbit traces, reached by half of the same cloud (section 5 there).
- **P = PE = min(rho_geo, 1.41 / E_perp): the primary** (`LOGBOOK.md` entry 17). **The cap
  binds** on an orbit when 1.41 / E_perp is strictly below rho_geo.
- **Comparators.** C1 = `rho_S2` (no tuned number). C2 = `rho_geo`. C3 = one radius per set,
  fixed from development data before the freeze (section 3.3). C0 = one radius per set refitted
  on the test sample (computed by the analysis; no column here).
- **Secondary readings, no bar.** PN = min(rho_geo, 5.12 x N3) with N3 = 1 / sqrt(h3_max x
  kappa_exact), a quantity of the record; PEN, the smaller of both caps; `rho_cov_c` (rho_cov x
  0.637) and `rho_cov_c_PE` (the same with the cap); `rho_self`; `aLb`; `rho_geo_dense` and
  `P_dense` (512 directions of seed [20261227, 1] on all phases); `rho_geo_K1`; `rho_first_prim`.
- **Scope.** An orbit is in scope when it is linearly stable, its twist status is ok, it does not
  sit on a line of order <= 4, both stability angles as stored are at least 0.003 from 0 and from
  1/2, and N x min(omega_j, 1 - omega_j) >= 20 for both j. **Short-horizon orbit**: all of these
  hold except the last.
- **Level shift.** After drawing a displacement the frozen sampler moves the neighbour onto the
  energy and angular-momentum level of the orbit; the level shift is the size of that correction
  divided by rho. **Large displacement**: the median level shift of the 32 draws at the rung
  nearest P is above 0.05.
- **X; beta.** Nominal period ratio of a hierarchical orbit (outer over inner revolution time in
  the generator's starting guess); mass parameter 27 (m1 m2 + m2 m3 + m3 m1) / M^2 of a Lagrange
  orbit.
- **The freeze of protocol 1.0.** The 36 files of `experiments/080_lockbox/FREEZE_MANIFEST.txt`.
  **Round-3 manifest**: the file `ROUND3_FREEZE_MANIFEST.txt` in the campaign folder, which does
  not exist yet and which the coordinator writes.
- **Development orbit.** A row of `results/104_dev_master/dev_orbits.parquet`, one of the 276
  linearly unstable orbits that opening 1 sampled, or a kept orbit of the development sets of
  experiments 113 (Lagrange) and 116 (`hier114`).

## 3. What was read and what was not

- `RFI_UNSEAL_LOCKBOX` was never set. Every module of the pipeline stops if it is set.
- No file under `data/*/sealed/` was opened. No sealed subset was loaded. `data/liliao_large/loader.py`
  was never run as a program.
- **Test orbits of A, D, C2.** Only ids were read, with one addition: for set A the rerun of the
  exclusion logic reads the stored rung-0 label of every orbit of the opened family
  (`results/080_lockbox/liliao_large__nonhier135445/labels.jsonl`), because the strata of set A
  are bands of that margin. Loading a catalogue subset through the guard brings masses and
  starting states into memory; none was used for a calculation.
- **Test lists of L and H.** `lagrange_family.test_list()` and `unseen_family.test_list()` were
  called; ids, record keys and the three family parameters of each candidate were read and
  compared with the exclusion lists. Nothing was computed on a candidate.
- **Set U (family `hpro114`).** `unseen_family_pro.test_list()` was called through the
  generator's own check of its stored list; the 600 records were counted and the form of their
  ids was checked. No parameter was tabulated, no band counted, nothing computed. No file under
  `results/114_unseen_family/prograde/` was opened except `test_list_records.json`, by that check
  and by `r3_lib.freeze_lines()`, which hashes it (tests `test_freeze_file_list`,
  `test_manifest_that_holds_opens_the_door`). The pilot radii of `hpro114` were read in the
  README of experiment 114 and used for nothing; the ladder and the cost numbers of set U are
  those that README recommends.
- No id of a candidate file or of a generated test list was printed. Tests compare counts and
  checksums, and the refusal messages name no id.
- Development data read: the stored `prep.jsonl`, `neighbours.jsonl` and config files of opening
  1, R2b, R3, R4 and the pilot; the master table of experiment 104; stored files of experiments
  105, 106, 113, 116 (preparation rows, neighbour records, hashed predictions, exclusion lists,
  the 8,000-period runs) and 118 (`orbit_radii.csv`, `hier_share_curves.csv`); cost files of
  experiment 102.
- New calculations, all on development orbits: predictions for the 415 rows of
  `results/118_cap_judge/orbit_radii.csv` and again for the 401 orbits of the earlier check; 32
  sampler draws for each of 53 `hier114` orbits; the rehearsal (27 orbits prepared, 22 of them measured:
  9,752 neighbour runs of 2,000 periods, 452 of 8,000 periods, 1,246 re-check runs); single runs
  inside the tests.
- No file of the freeze of protocol 1.0 was edited: 35 of its 36 files equal their checksums, and
  the 36th is `PROTOCOL.md`, which carries the amendments. No file of experiments 100 to 109, 111
  or 113 to 118, or of their results folders, was edited. `r3_analyse.py`,
  `experiments/112_round3_stats/` and `notes/13_round3_statistics.md` belong to the statistics
  agent and were not edited.
- Written outside this experiment's two folders: `src/rfi_r3/catalog_round3.py` (one function
  extended), a note appended to section 9 of `data/SEALED_FILES.md`, one appended row of
  `results/registry.csv`.

### 3.3 Comparator C3 (`results/110_round3_test/sets/C3_radii.json`)

Written by `r3_dev_checks.py c3` from development outcomes only: per test set, the median measured
rho_50 (a radius outside the ladder at its coded value) of all linearly stable development orbits
of the same family, as `results/118_cap_judge/orbit_radii.csv` lists them. SHA-256 of the file:
`00a34856...37f2e0` (in both configs).

| Set | Development orbits | Orbits | C3 | For information: median over those in scope |
|---|---|---|---|---|
| A | opened family, the 141 linearly stable orbits of opening 1 | 141 | 0.001316 | 0.001410 (117) |
| D | `roadmap_case1`, R3 | 48 | 0.1334 | 0.1143 (26) |
| C2 | `roadmap_case2`, R4 and pilot2 | 80 | 0.002408 | 0.002788 (55) |
| L | Lagrange development set | 55 | 0.003896 | the same |
| H | `hier114` development set | 53 | 0.1283 | the same |
| U | no development orbit: `hier114` and Lagrange together | 108 | 0.01506 | the same |

`r3_analyse.py` holds the same six numbers to every digit and compares the column `C3` with them
(test `test_C3_file`). For A, D and C2 the median over the in-scope development orbits differs
(the deciding statistics use in-scope orbits); on the ladders of those sets both medians lie
between the same two rungs, so the yes/no answers of C3 at the rungs are the same.

## 4. The pipeline

### 4.1 Stages (`r3_run.py`)

| Stage | What it does | Writes (in `<out_root>/<set>/`) |
|---|---|---|
| `sets` | Before the freeze. Rebuilds the list of set A and compares it with its SHA-256; writes or compares the draw of C2; checks the list of D; counts the lists of L, H, U and compares L and H with their exclusion lists. | `results/110_round3_test/sets/sets_check.json` |
| `predict` (stage 1) | Labeller A at rung 0 for every walked candidate; closure, refinement, label of the state used, twist and scales (frozen workers `label_work`, `prep_work` of experiment 080); `r3_predict.predict_orbit`; the selection rule of the set. | `labels.jsonl`, `prep.jsonl`, `predict.jsonl`, `selection.json`, `predictions.csv`, `predictions.sha256`; prints the SHA-256 of `predictions.csv` |
| `neighbours` (stage 2) | Refuses to start unless `predictions.sha256` exists and equals the two files. Jobs from `rfi.neighbourhood.make_jobs` with `o3.run` of the frozen config (tolerance 1e-18, base seed 20261224, phase uniform); worker `run_regular_test.neighbour_work`. Ids `<orbit>\|iso\|r<rung>\|k<k>`. | `neighbours.jsonl`, `timing.csv` |
| `second` | The same neighbours for 8,000 periods. Set D: every rung of the 32 short-horizon orbits (horizons 4,000 and 8,000). Set U: the rungs around the fall of the earliest 12 selected in-scope orbits (horizons 2,000, 4,000 and 8,000). Ids `<orbit>\|long\|r<rung>\|k<k>`. | `second_plan.json`, `neighbours_long.jsonl` |
| `recheck` | Every neighbour whose index is a multiple of 8 again at tolerance 1e-15. Reported; never used to change a label. | `recheck_tol.jsonl` |
| `tables` (stage 3a) | `r3_tables.write_tables`. | `orbit_table.csv`, `share_curves.csv`, `tables_meta.json` |
| `analyse` (stage 3b) | Calls `python r3_analyse.py --config <config> --set <set>`. | `analysis/` |

Every stage appends a line to `stages.jsonl`. `config_used.json` holds the config and the SHA-256
of every code file of the freeze list. A folder started with one config refuses another. Stages 1
and 2 resume. If stage 1 is started again after neighbour runs exist, it computes the predictions
again and compares them with the file byte for byte; it rewrites nothing.

### 4.2 Predictions for one orbit (`r3_predict.py`)

Columns of `predictions.csv`, one row per selected orbit (also the columns of `orbit_table.csv`):

| Columns | Meaning |
|---|---|
| `set`, `orbit_id`, `group`, `lin_seed_index`, `n_periods`, `mid`, `second_measurement`, `n_periods_long` | identity; group of the selection rule |
| `verdict`, `verdict_source`, `linearly_stable`, `margin_state_used`, `verdict_stored`, `verdict_equals_stored`, `margin_stored` | labeller A at rung 0 on the state that is used; for set A also the label stored by opening 1, for comparison |
| `twist_status`, `omega_1`, `omega_2`, `sigma_1`, `sigma_2`, `tau_..`, `U`, `h3_max`, `twist_shifted_start` | from the twist record of the frozen preparation |
| `kappa_1`, `kappa_2`, `kappa_exact`, `L`, `L_half`, `mu` | from one period of the variational equations |
| `K_A`, `m1_A`, `m2_A`, `K_B`, .., `K_C`, .., `km_agree`, `K`, `m_1`, `m_2` | the three calculations of K and m |
| `scope_linearly_stable`, `scope_twist_ok`, `scope_off_line`, `scope_angle_margin`, `scope_turns`, `in_scope`, `out_of_scope_only_turns` | the five conditions of the scope |
| **`P`**, `primary_name` | the primary; `primary_name` = `PE` |
| `PE`, `E_perp`, `cap_E`, `PE_binds`, `E_perp_turning_points`, `E_perp_report_apart`, `E_perp_reason` | the excursion cap (`P` = `PE`) |
| `rho_geo` (C2), `rho_S2` (C1), `C3` | comparators |
| `PN`, `N3`, `cap_N`, `PN_binds`, `PEN`, `rho_cov_c`, `rho_cov_c_PE`, `rho_cov_c_PN`, `rho_cov`, `rho_self`, `aLb`, `rho_geo_dense`, `E_perp_dense`, `P_dense`, `rho_geo_K1`, `rho_first_prim` | secondary readings |
| `beta`, `q`, `e` or `q_in`, `q_out`, `X`; `beta_band`, `X_band`; `large_displacement`, `level_shift_median_at_rung_nearest_P`, `level_shift_rung` | family parameters of a generated orbit and the strata |
| `prediction_kind`, `abstain_reason`, `P_abstains`, `P_infinite` | `radius`; `not_regular` (linearly unstable: every radius column is 0); `abstain` (verdict undecided, or twist status not ok) |

**K and m, three calculations.** A: the state at T / K against the starting state, m from the
record's mode vectors (copy of `experiments/105_refine_geometry/g06_primitive.py`). B: Fourier
content of the orbit in the inertial frame for K, spectrum of the map of T / K for m. C: the map
of T / K diagonalised and matched to the record's mode through the eigenvector (copy of
`final_candidates.cover_of_record` of experiment 118). The three must give the same K and the same
m modulo K. If they do not, P and every radius built on rho_geo are NaN, `km_agree` = 0 and
`P_abstains` = 1. The orbit stays in scope when it sits on a line under none of the three
readings; it is then measured, and the abstention is counted (decision U5, section 8).

**Abstentions of P** (`P_abstains` = 1): K and m disagree; the orbit sits on a line of order <= 4;
an input of rho_geo is not finite; E_perp is undefined (relative equilibrium, or the stored angles
are not eigenvalue angles of the record). `rho_geo` = infinity (`P_infinite` = 1): no limit found
by rho_geo; P is then the cap; counted apart.

**The dense reading** uses the vertices of the upper convex hull of the shape points instead of
all points (`r3_caps.hull_vertices`), because a million rays times several thousand points cost
about 20 CPU seconds per orbit. The maximum over all points is attained at a vertex, so the value
is the same up to rounding; on one development orbit the two agree exactly. The primary uses all
points, as experiment 118 does.

### 4.3 The freeze guard

Two locks, both in `r3_lib.py`.

1. A config says `"phase": "test"` or `"phase": "development_rehearsal"`. With phase `test` every
   stage except `sets` stops unless `ROUND3_FREEZE_MANIFEST.txt` exists in the campaign folder,
   lists every file of `r3_lib.FREEZE_FILES`, and every listed file has the listed SHA-256
   (`check_freeze`; called in `main`, in `stage_predict`, in `stage_neighbours` and in
   `r3_sets.build_set`). The rehearsal config may hold development sets only, and a config of
   phase `test` may hold none.
2. Whatever a config says, no label, preparation, prediction or neighbour job starts for an id
   that is a candidate of A, D or C2, begins with `lag111-T` or `hier114-T` (the test lists of L
   and H) or begins with `hpro114` (every orbit of the blind family, pilot orbits included),
   unless the manifest holds (`refuse_unfrozen`). A rehearsal list that names such an id is
   refused before a file is opened.

The manifest is the coordinator's act: nothing here writes it. `r3_lib.freeze_lines()` returns
the lines a manifest would hold for the files of `FREEZE_FILES` (section 11). Tests show the
refusal for each of the six sets at every stage, at both locks, and show with a made-up manifest
under another name that a manifest which holds opens the door and one wrong checksum closes it.

### 4.4 The guard module (`src/rfi_r3/catalog_round3.py`)

`load(source, subset)` serves development-tier and validation-tier subsets and the opened family
with its stability fields stripped; it refuses every other lock-box subset. `load_generated`
returns the records of a generator module; with `require_snapshot` the generator must serve its
stored copy of the list and its checksum must be the one of the config, so that the records of
`hier114` and `hpro114` are never built again by a Newton refinement inside the test.

### 4.5 Sets as config entries, and the selection rules

Groups assigned in stage 1, from the orbit alone: `in_scope`, `short_horizon`,
`out_of_scope_other`, `linearly_unstable`, `undecided`, `prep_failed`, `predict_failed`.

- **Fixed list (set A).** Every listed orbit is labelled, prepared and predicted. Orbits of the
  groups named in `measure_groups` are measured (in scope; linearly unstable); the others are
  counted.
- **Walk (D, C2, L, H, U).** Candidates are walked in draw order. An orbit is taken into a group
  named in `quota` while that group is not full. The walk stops at the earliest candidate at
  which every quota is full. A group named in `search_limits` is pursued only among the earliest
  N candidates: once N candidates are walked the walk no longer waits for it; its orbits met
  before the walk stops are still taken. Orbits not taken are counted in `selection.json`
  (`counted_not_measured`). The walk is computed in pools; the candidates walked, the orbits
  selected and every count are those up to the stop and do not depend on the pool sizes
  (`r3_run.walk_stop`).
- **Generated sets.** The candidates are the generator's list in draw order, minus every
  candidate whose three parameters equal those of an entry of the exclusion list (each within a
  relative 1e-9). Dropping an entry renumbers nothing.
- No selection step reads a stored outcome or a stored label of a test orbit.

### 4.6 Strata (decision U3)

Computed in stage 1 and written into `predictions.csv` before any neighbour run of the set. No
orbit is filtered by a family parameter.

| Set | Column | Rule |
|---|---|---|
| H | `X_band` | 1 to 1.5, 1.5 to 2.5, 2.5 to 4, 4 to 8 (lower edge included; the last band holds its upper edge) |
| U | `X_band` | 3 to 4, 4 to 5.5, 5.5 to 7, 7 to 9 |
| H, U | `large_displacement` | 1 when the median level shift of the 32 draws of the frozen sampler at the rung nearest P (log distance; the lower rung on a tie) is above 0.05. The draws are those of the neighbour runs of that rung (same base seed, orbit id, rung index, draw index); only the orbit is integrated |
| L | `beta_band` | `0.08 to 0.12` (both ends included) against `rest` |

### 4.7 The second measurement of set U

For the earliest 12 selected in-scope orbits. When stage `second` starts, the share curve of each
at 2,000 periods is read from `neighbours.jsonl` and the rungs are fixed by a rule (copy of
`experiments/116_hier_dev/h04_horizon.py`): from one rung below the last rung with a share of at
least 0.9 to one rung above the nearest later rung with a share of at most 0.1; without such a
fall, the rungs within half a decade of rho_50. The plan is written to `second_plan.json` before
the long runs. Table columns: `rungs_long`, `rho50_v2_long` (8,000 periods), `rho50_v2_long_half`
(4,000), `rho50_v2_final_on_long_rungs` (the 2,000-period measurement read on the same rungs),
and how many labels of the long runs at 2,000 periods equal those of the main runs.

### 4.8 The per-orbit table and the hand-over to `r3_analyse.py`

`orbit_table.csv`: every column of `predictions.csv`, then `n_neighbours_expected`,
`n_neighbours_found`, `complete`, the share per rung (`share_v2_final_rJJ`, `share_v2_half_rJJ`,
`share_off_final_rJJ`, `n_rJJ`; JJ = index of the rung in the ladder of the config),
`rho50_v2_final`, `rho50_code_v2_final`, the same at the half horizon and with the bound off, and
the columns of a second measurement. `share_curves.csv` holds the curves in long form (`which` =
`final`, `half`, `long`, `long_half`), with `level_shift_median` per rung. `r3_analyse.py` is
called as `python r3_analyse.py --config <config> --set <set>`; a rehearsal set names its design
with the key `analyse_as`. It ran on the six rehearsal sets and reported "uninformative", as it
must with a handful of orbits.

## 5. How to run

From the campaign folder, with the variable unset and bytecode writing off:

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/110_round3_test
```

Machine: 14 cores (10 performance, 4 efficiency), shared with other agents; one thread per
process; at most 6 worker processes were used.

| Order | Command | Workers | Wall time here | Writes |
|---|---|---|---|---|
| 1 | `$PY $E/r3_run.py --config $E/config_round3.json --stage sets` | 1 | about 10 s | `results/110_round3_test/sets/sets_check.json` and, when absent, the draw of C2 |
| 2 | `nice -n 5 $PY $E/r3_dev_checks.py caps --workers 6` | 6 | 194 s (1,115 CPU s) | `dev_checks/caps_check.*` |
| 3 | `$PY $E/r3_dev_checks.py c3` (after 2; then put the printed SHA-256 into both configs) | 1 | 1 s | `sets/C3_radii.json` |
| 4 | `$PY $E/r3_dev_checks.py levelshift --workers 6` | 6 | 3 s | `dev_checks/levelshift_check.*` |
| 5 | `nice -n 5 $PY $E/r3_dev_checks.py predict --workers 5` | 5 | 213 s (962 CPU s) | `dev_checks/predict_check.*` |
| 6 | `nice -n 5 $PY $E/r3_dev_checks.py tables --workers 5` | 5 | 126 s at 3 workers on 25 December; 4 s when the stored linear excursions are reused | `dev_checks/linear_R4.jsonl`, `linear_R3.jsonl`, `tables_check_*` |
| 7 | `for s in dev_opened dev_R4 dev_R3 dev_L dev_H dev_U; do nice -n 5 $PY $E/r3_run.py --config $E/config_rehearsal.json --set $s --stage all --workers 5; done` | 5 | 52 s, 26 s, 92 s, 188 s, 437 s, 465 s (203, 103, 350, 854, 2,072, 2,125 CPU s) | `rehearsal_dev_v2/<set>/` |
| 8 | `$PY $E/r3_dev_checks.py rehearsal` | 1 | 6 s | `rehearsal_dev_v2/rehearsal_check.json` |
| 9 | `$PY $E/r3_cost.py` | 1 | 3 s | `cost/cost_table.json`, `cost_table.md` |
| test | `$PY -m pytest $E/test_r3_pipeline.py $E/test_r3_ext.py tests/test_catalog_round3.py -q -p no:cacheprovider` | 1 | 44 s (101 tests pass: 41 + 44 + 16) | nothing (one test writes and removes `dev_checks/made_up_manifest_of_a_test.txt`) |

Steps 2, 5, 6 and 7 resume: finished lines are skipped. To repeat one from nothing, delete its
output file or folder. The rehearsal on record was made from empty folders
(`rehearsal_dev_v2/console.log`). The three small sets `dev_opened`, `dev_R4` and `dev_R3` were then run once more from empty folders, because two keys of `selection.json` had been renamed in `r3_run.py` while that run was under way; their folders and `console_catalogue_sets.log` are the runs on record, and the `config_used.json` of all six sets holds the checksums of the present code and config, with no change of code during a run. Delete `$E/__pycache__` after a
run (none is written with the variable above).

The test run, after the freeze (not run; the commands are refused until the manifest exists).
`--stage all` is refused in a test run. `M` is the SHA-256 of the manifest as written into
`LOGBOOK.md`; each `SEAL_<set>` is the seal that stage 1 printed for the set and that was written
into `LOGBOOK.md` before any neighbour run:

```
C=$E/config_round3.json
for s in A D C2 L H U; do nice -n 5 $PY -B $E/r3_run.py --config $C --set $s --stage predict --workers 8 --manifest-sha256 $M; done
# write the six seals into LOGBOOK.md; then, set by set in the order A, D, C2, L, H, U:
nice -n 5 $PY -B $E/r3_run.py --config $C --set A --stage neighbours --workers 8 --seal $SEAL_A
nice -n 5 $PY -B $E/r3_run.py --config $C --set A --stage second     --workers 8 --seal $SEAL_A    # sets D and U only
nice -n 5 $PY -B $E/r3_run.py --config $C --set A --stage recheck    --workers 8 --seal $SEAL_A
$PY -B $E/r3_run.py --config $C --set A --stage tables  --seal $SEAL_A
$PY -B $E/r3_run.py --config $C --set A --stage analyse --seal $SEAL_A
# after the six sets:
$PY -B $E/r3_analyse.py --conclude --config $C
```

Immediately before the freeze: run step 1 again and check that set A is unchanged.

Seeds. Neighbour draws: base seed 20261224 of the frozen config. Set A: 20261227, stream text
`liliao_large:nonhier135445:round3`. Set D: 20261227, `liliao_large/roadmap_case1:round3`. Set
C2: 20261229, `liliao_large/roadmap_case2:round3`. Set L: 20261230 (`lagrange_family.py`). Sets H
and U: 20270101 (`unseen_family.py`, `unseen_family_pro.py`). Cloud of P and of rho_geo:
[20261228, 1]; dense cloud and `rho_cov_c`: [20261227, 1]. L of `aLb`: [20261226, seed index of
the orbit].

## 6. Results: checks on development orbits (`results/110_round3_test/dev_checks/`)

Everything in this section is development-phase.

### 6.1 The copies of experiment 118 against its stored table (`caps_check_summary.json`)

All 415 rows of `results/118_cap_judge/orbit_radii.csv` could be prepared from stored
development rows. For each, the stored prep row was given to `r3_predict.predict_orbit`.

| Quantity | Compared | Largest relative difference |
|---|---|---|
| rho_geo | 415 | 4.4e-12 |
| E_perp | 415 | 9.2e-13 |
| PE | 415 | 4.4e-12 |
| PN | 415 | 4.4e-12 |
| rho_S2 | 415 | 4.3e-12 |
| rho_cov x 0.637, with and without each cap; the smaller of both caps | 415 | 4.4e-12 |
| cap_E, cap_N, N3, kappa_exact | 415 | 9.2e-13 |
| h3_max | 415 | 0 |

The stored table holds 12 digits of rho_geo, rho_S2 and rho_cov_c; on the two generated families,
whose radii it holds in full, the largest difference of the five is 7.8e-15.

| Set | Orbits | K and m: three calculations agree | In scope | PE binds | PN binds | P abstains |
|---|---|---|---|---|---|---|
| opened | 141 | 141 (K = 1) | 117 | 0 | 4 | 0 |
| R4 | 48 | 48 (K = 1) | 42 | 0 | 0 | 0 |
| pilot2 | 32 | 32 (K = 1) | 13 | 0 | 0 | 0 |
| R3 | 48 | 48 (K = 3) | 26 | 0 | 0 | 0 |
| R2b, at least 20 turns | 38 | 38 (K = 1) | 37 | 0 | 0 | 0 |
| Lagrange | 55 | 55 (K = 1) | 55 | 35 | 40 | 0 |
| hier114 | 53 | 53 (K = 1) | 53 | 3 | 0 | 0 |

The counts of binding orbits on the Lagrange set are over all 55 orbits; the table of experiment
118 gives 16 and 17 for its scoring half of 24. No orbit has more than 2 turning points of the
shape curve, none has its twist from a shifted starting point, none has an infinite rho_geo. The
dense reading `P_dense` differs from P by more than 10 % on 4 of 415 orbits (largest factor 1.24).

This check was run on 26 December before the last edits of the day, which changed no arithmetic
(a column renamed, two keys of `selection.json` renamed, text of two docstrings); the 19 linearly
stable orbits of the final rehearsal reproduce the same table to 3.7e-12 with the code as it
stands (section 7.2).

The functions of `r3_caps.py` return exactly the values of
`experiments/118_cap_judge/final_candidates.py` on the same inputs (tests
`test_caps_pure_functions_equal_the_original`, `test_shape_points_and_E_perp_equal_the_original_live`,
`test_cover_of_record_equals_the_original_live`).

### 6.2 The earlier check on 401 orbits, run again (`predict_check_summary.json`)

The check of 25 December on the 401 development orbits of the sets opened (141), R2b (101), R3
(48), R4 (48), pilot1 (31) and pilot2 (32) was run again from nothing with the present code: mode
projections and weights equal those of experiment 105 bit for bit; kappa_1, kappa_2, L and mu
equal the master table of experiment 104 (kappa_exact to 4.7e-16); the candidate radii of
experiment 106 are reproduced to 4.9e-12 relative. K and m: the three calculations agree for 401
of 401 (K = 3, m = (2, 1) for the 79 orbits of `roadmap_case1`; K = 1 for the 322 others). The
margins of the thresholds are those of 25 December: a rejected K has a state mismatch of at least
1.9e-4 (threshold 1e-4; one orbit of R2b) and an off-class amplitude of at least 9.0e-4.

### 6.3 The stratum "large displacement" (`levelshift_check_summary.json`)

On the 53 linearly stable `hier114` development orbits, with the radii of the hashed prediction
file of experiment 116 (SHA-256 `ae1df90d...4fe77e`) and the 22-rung ladder:

| | Above 0.05 | X 1 to 1.5 | 1.5 to 2.5 | 2.5 to 4 | 4 to 8 |
|---|---|---|---|---|---|
| (a) pipeline: 32 sampler draws at the rung nearest the radius, no neighbour run | 26 | 0 | 0 | 8 | 18 |
| (b) stored neighbour records, median of `level_shift` at the same rung | 26 | | | | |
| (c) as `results/118_cap_judge/verdict.md` section 8.3: stored medians interpolated at the radius | 26 | 0 | 0 | 8 | 18 |

The same with rho_geo and with PE as the radius (they differ on 3 orbits). (a) and (c) mark the
same 26 orbits. On the 48 draws of experiment 116 the median of (a) equals (b) exactly; the 5
pilot orbits have other stored draws on some rungs.

### 6.4 The per-orbit table against the master table (`tables_check_summary.json`)

Unchanged from 25 December and run again with the present code: for R4 and R3, 1,296 and 1,692
shares compared with the master table of experiment 104, 0 differ; rho_50 and its code equal for
48 of 48 orbits in each set, also at the half horizon, with the bound off and on the set's own
ladder.

## 7. Results: the lists and the rehearsal

### 7.1 The lists (`results/110_round3_test/sets/sets_check.json`, run of 26 December)

| Set | Result |
|---|---|
| A | 1,172 orbits excluded (the 417 and 755 more). The rebuilt candidate file has SHA-256 `10db76bf...0cc8cb`, the registered one: **unchanged.** 223 entries: st2 15, st3 32, st4 96, un3 16, un4 32, un5 32 |
| D | `results/102_round3_sets/D_candidates.json` has the SHA-256 of the config (`7ee11db2...f72c0`); 256 candidates; 0 named in a result file |
| C2 | the draw computed again equals `sets/C2_candidates.json` (SHA-256 `bc7e6ff4...d81a`); 1,024 listed; 4,627 ids named in result files; 31,268 eligible |
| L | 480 records; exclusion list of 227 entries (SHA-256 `0f63c97f...5de3`); 0 candidates dropped; smallest relative distance of a parameter triple to an entry 0.0087 |
| H | 1,200 records from the stored copy (SHA-256 `11838e61...7aec`); exclusion list of 82 entries (SHA-256 `bbfc93ff...3eb1`); 0 dropped; smallest relative distance 0.023 |
| U | 600 records from the stored copy (SHA-256 `6a14214c...1dc0`), ids unique; no exclusion list (no development orbit exists) |

### 7.2 The rehearsal (`results/110_round3_test/rehearsal_dev_v2/`, `rehearsal_check.json`)

Ladders of the development sets, so that every neighbour is a draw that an earlier run stored.

| Set | Rule rehearsed | Walked / measured | Neighbour runs | Equal to the stored record of the same draw |
|---|---|---|---|---|
| `dev_opened` | fixed list of set A; verdict by `label_direct` | 2 / 2 in scope; computed verdict = stored verdict, 2 of 2 | 72 (4 per rung) | 72 of 72 (opening 1) |
| `dev_R4` | fixed list on `roadmap_case2` | 2 / 2 in scope | 72 (4 per rung) | 72 of 72 (R4) |
| `dev_R3` | walk of set D, quota 1 in scope and 1 short horizon | 4 / 2; 2 linearly stable out of scope counted | 72 (4 per rung), and 36 of 8,000 periods | 72 of 72 (R3) |
| `dev_L` | walk of set L on 8 Lagrange development draws: quota 5 in scope, 1 linearly unstable (limit 2) | 7 / 6: 5 in scope, 1 linearly unstable; 1 linearly unstable beyond the quota counted | 2,496 (13 rungs x 32) | 2,496 of 2,496 (experiment 113) |
| `dev_H` | walk of set H on 7 `hier114` development draws: quota 5 in scope; linearly unstable orbits met on the way (limit 0) | 6 / 6: 5 in scope, 1 linearly unstable | 4,224 (22 rungs x 32) | 4,224 of 4,224 (experiment 116) |
| `dev_U` | code path of set U with `hier114` development orbits standing in: quota 3 in scope and 2 linearly unstable, search limit 5; second measurement of the earliest 2 in-scope orbits | 5 / 4: 3 in scope, 1 linearly unstable; the limit ends the walk with 1 of 2; 1 in-scope orbit beyond the quota counted | 2,816, and 416 of 8,000 periods | 2,816 of 2,816; 416 of 416 (experiment 116, 8,000 periods) |

Totals: 9,752 records of 2,000 periods compared, 9,752 equal; 416 records of 8,000 periods
compared, 416 equal (the 36 of `dev_R3` have no stored twin). "Equal" means every field of the
record except the timing fields, the id (the stored runs of experiment 116 carry another tag) and
the linear excursion. The linear excursion is compared apart: the pipeline stores one only at the
horizons where label v2 needs it, and each of those 10,850 values equals the stored value of the
same horizon.

Further outcomes (all in `rehearsal_check.json`):

- Reference state and twist equal the stored prep rows for 22 of 22 orbits.
- Predictions against experiment 118 for the 19 linearly stable orbits: largest relative
  difference 3.7e-12 over 14 columns; `P` equals the stored `PE`. Against experiment 106 for the 6
  catalogue orbits: 3.8e-12.
- With 32 neighbours per rung the measured rho_50 and its code equal the stored values of
  experiment 118 for 13 of 13 linearly stable orbits (`dev_L` 5, `dev_H` 5, `dev_U` 3).
- Strata: `dev_L` one orbit in the band beta 0.08 to 0.12, four in the rest; the cap binds on 2.
  `dev_H` X bands 2.5 to 4 (1), 4 to 8 (3), 1.5 to 2.5 (1); large displacement 4 of 5. `dev_U`,
  with the band edges of U: 4 to 5.5 (1), outside (2); the cap binds on 1.
- Second measurement of `dev_U`: the rule picks the rungs that experiment 116 stored (2 of 2
  orbits: 6 and 7 rungs); rho_50 at 8,000, 4,000 and 2,000 periods on those rungs equals
  `results/116_hier_dev/dev_horizon.json`; 416 of 416 labels of the long runs at 2,000 periods
  equal those of the main runs.
- Re-check at tolerance 1e-15: 1,246 runs (18 + 18 + 18 + 312 + 528 + 352), 0 changes between
  regular and not regular.
- The linearly unstable orbits got the prediction "not regular" (every radius column 0).

## 8. Config files, and what was done for each open question (decision U5)

`config_round3.json` (phase `test`, a draft) holds every number of the design: candidates, label,
rho_50 rule, scope, strata, re-check, and per set the list, the ladder, the neighbours, the
horizon and the selection. `r3_run.check_numbers` stops if a number of the config differs from
the number the code uses. `config_rehearsal.json` (phase `development_rehearsal`) holds the same
registered blocks (a test asserts it) and six development sets.

| Set | Orbits measured | Ladder | Neighbours | Periods |
|---|---|---|---|---|
| A | of 223 listed: those in scope and the 80 linearly unstable | nine rungs 1e-5 to 1e-1 in half decades | 32 | 2,000 |
| D | walk: 96 in scope and 32 short horizon | eight rungs 0.01 to 0.56 | 32 | 2,000; the 32 again at 8,000 |
| C2 | walk: 96 in scope | nine rungs 1e-5 to 1e-1 in half decades | 32 | 2,000 |
| L | walk of 480: 64 in scope, 16 linearly unstable | 17 quarter-decade rungs 1e-5 to 0.1 | 32 | 2,000 |
| H | walk of 1,200: 64 in scope, linearly unstable orbits met on the way (at most 16) | the 22 rungs of experiment 114 for `hier114` | 32 | 2,000 |
| U | walk of 600: 64 in scope, 16 linearly unstable searched among the earliest 208 candidates | the 25 rungs of experiment 114 for `hpro114` | 32 | 2,000; 12 orbits again at 8,000 on the rungs around the fall |

**The fixed candidate counts for the linearly unstable quota** (`search_limits`):

- U: 208. On the feasibility grid of experiment 114, 32 of the 416 points with X below 9 are
  linearly unstable (0.077), so 16 are expected among 208 candidates. The 64th in-scope orbit is
  expected near candidate 70 (in-scope share 0.918); the walk then goes on to candidate 208 at
  most, measuring linearly unstable orbits only.
- L: 21. On the grid of experiment 111, 561 of 720 points with e >= 0.10 are linearly unstable
  (0.779), and 171 of the 219 development draws of experiment 113: 16 are expected among 21
  candidates. The limit will not bind: the walk for 64 in-scope orbits is expected to be about
  290 candidates long (in-scope share 0.221).
- H: 0, "those met on the way". 12 of 640 grid points are linearly unstable (0.019); about 1 is
  expected among the roughly 66 candidates of the walk.

**What was done for each point of decision U5.**

| Point | Done |
|---|---|
| C2 ladder | nine half-decade rungs 1e-5 to 1e-1, 32 neighbours; the marks "proposed" are gone |
| Re-check | `recheck_tol`: every 8th neighbour index at tolerance 1e-15, every set; `r3_tables.recheck_summary` reports the count of changes; no label is taken from it |
| K and m | three calculations (A, B and C of section 4.2); P abstains where they differ; counted in `selection.json` (`counted_among_the_walked_orbits`) and in the columns `km_agree`, `P_abstains`. Such an orbit is no longer put out of scope for that reason alone |
| Out-of-scope linearly stable orbits | measured only as the 32 short-horizon orbits of D; counted everywhere else, also in set A (`measure_groups`) |
| No stored outcome in a selection step | the prefilter of C2 on the stored label file is removed and a config that names one is refused; every candidate is labelled by labeller A in stage 1; for set A see below |
| The 0.003 angle condition | unchanged |
| Lagrange region | as `lagrange_family.py` draws it (e from 0.10); no filter |
| Interval level, resamples, horizon hypothesis | belong to `r3_analyse.py` (not edited here) |
| Who writes the manifest | the coordinator; `r3_lib.MANIFEST` now points to the campaign folder |

**The verdict of set A.** `rfi.labels.label_record` refuses a record of the opened family while
`RFI_UNSEAL_LOCKBOX` is unset (it recognises the family by the record id), and the variable is
never set. To compute the verdict after the freeze, as the decision asks, the pipeline calls the
labeller's own rung-0 functions one by one (`r3_workers.label_direct`: `ulp_perturbed`,
`analyse_double`, `redecide`, in the order and with the arguments of `label_record`). On a record
that `label_record` accepts the result is equal field for field; on two development orbits of the
opened family it gives the stored verdict. The stored label stays beside it (`verdict_stored`,
`verdict_equals_stored`). This passes by the id test of a frozen file for one opened family. **It
is this agent's reading of the decision and needs the coordinator's word.** The earlier rule is
one word of the config away (`label_source = stored_opened_family`).

## 9. Cost (`results/110_round3_test/cost/cost_table.md`, `cost_table.json`)

CPU hours of one core, from stored timings of development runs. Wall time = CPU hours /
(workers x 0.98), on a machine that is otherwise idle (0.98: experiment 102, measured with 8 and
10 workers). Where each number comes from: `cost_table.json`, key `basis` of each set.

| Set | Stage 1: labels, preparation, predictions with E_perp and strata | Neighbour runs with linear excursions | Second measurement at 8,000 periods | Re-check, every 8th neighbour | CPU hours | Wall hours, 8 workers | Wall hours, 12 workers |
|---|---|---|---|---|---|---|---|
| A, about 218 of 223 orbits measured (62,739 runs) | 0.21 | 33.03 | | 3.77 | 37.0 | 4.7 | 3.1 |
| D, 96 + 32 orbits (32,768 runs; 8,192 at 8,000 periods) | 0.32 | 12.29 | 10.59 to 11.78 | 1.40 | 24.6 to 25.8 | 3.1 to 3.3 | 2.1 to 2.2 |
| C2, 96 orbits (27,648 runs) | 0.11 | 9.10 | | 1.04 | 10.2 | 1.3 | 0.9 |
| L, 64 + 16 orbits (43,520 runs) | 0.06 | 4.69 | | 0.54 | 5.3 | 0.7 | 0.4 |
| H, 64 orbits and about 1 linearly unstable (45,760 runs) | 0.07 | 7.91 | | 0.90 | 8.9 | 1.1 | 0.8 |
| U, 64 + 16 orbits (64,000 runs; about 2,800 at 8,000 periods) | 0.30 | 11.4 to 14.5 | 2.56 | 1.30 to 1.66 | 15.6 to 19.0 | 2.0 to 2.4 | 1.3 to 1.6 |
| all six | 1.1 | 78.4 to 81.5 | 13.2 to 14.3 | 9.0 to 9.3 | 101.6 to 106.2 | 13.0 to 13.6 | 8.6 to 9.0 |

- **A.** Per-neighbour costs by stratum and rung of the 417 orbits of opening 1 (experiment 102).
  About 5 of the 15 orbits of stratum st2 are expected out of scope and are then not measured
  (21 of 32 development orbits of that stratum are in scope).
- **D.** Experiment 102 (R3 and its extended-ladder pilot). The range: at 8,000 periods the rungs
  0.178 and 0.3, where neighbours end early, cost between what they cost at 2,000 periods and
  3.95 times that (the factor measured in the rehearsal on 36 neighbours of one orbit).
- **C2.** Stored timings of R4. Stage 1 now labels about 235 candidates, of which about 0.47 are
  linearly stable and go through the twist and the predictions.
- **L.** Stored timings of experiment 113 on its 13 rungs: 258 CPU s per in-scope orbit and 25
  per linearly unstable orbit on the 17 rungs (each of the four rungs below 1e-4 is costed like
  the rung 1e-4).
- **H.** Stored timings of experiment 116 on the same ladder: 444 CPU s per in-scope orbit (48
  orbits), 76 per linearly unstable orbit (6 orbits).
- **U.** The numbers printed in the README of experiment 114 (11.4 CPU hours from its pilot
  means; 14.5 if every neighbour reaches 2,000 periods); the result files of the blind family
  were not opened. Second measurement: 12 orbits x 7.25 rungs (mean of the 8 orbits of
  experiment 116) x 32 neighbours x 2.8 CPU s per run (experiment 116) x 1.17 (ratio of the two
  families' costs per neighbour that reaches 2,000 periods, 0.74 / 0.63).
- **Re-check.** One eighth of the neighbour runs, each at 0.91 of the cost of the main run of the
  same neighbour (1,246 neighbours of the rehearsal).
- **Stage 1** per linearly stable orbit, CPU seconds, preparation + predictions, in the
  rehearsal: 3.4 + 1.6 (opened), 1.5 + 1.8 (R4), 1.4 + 5.1 (R3, with L at 8,000 periods), 0.8 +
  2.1 (Lagrange), 0.9 + 2.9 (`hier114`), 0.8 + 4.4 (`hier114` with L at 8,000 periods). On the
  415 development orbits the predictions took 1,115 CPU s (median 2.0 s; largest 8.9 s).
- **Twelve workers.** The machine has 10 performance and 4 efficiency cores. The factor 0.98 was
  measured with 8 and 10 workers; with 12, two workers run on efficiency cores, so the wall times
  for 12 workers are lower bounds. Not measured. The rehearsal used 5 workers on a shared machine.

## 10. Limits

- **Development phase.** Every check here is on orbits whose outcomes were known. The pipeline
  has still not met, on real data, an orbit that fails preparation, an undecided verdict, an
  orbit on a resonance line, a disagreement of the calculations of K and m, an infinite rho_geo
  or an undefined E_perp: 0 of 415 development orbits and 0 of 22 rehearsal orbits. Those
  branches are covered by tests with made-up or altered inputs only.
- **The code path of set U was rehearsed on `hier114` orbits, on the ladder of `hier114`.** The
  25-rung ladder of U, a Krein-sign pattern (+1, +1) and members that the generator reaches by
  following in X were never run through the pipeline, by design. The search limit, the strata and
  the second measurement were exercised with small numbers (3 in scope, limit 5, 2 orbits).
- **The verdict of set A** rests on rung-0 functions called outside `label_record` (section 8).
  If the coordinator prefers the stored label, one word of the config changes; the code path of
  the stored label was rehearsed on 25 December and is kept.
- **Set A has little slack.** A file under `results/` (outside `102_round3_sets` and
  `110_round3_test`) that names an orbit of the opened family before the freeze can change its
  list; stage `sets` must be run again immediately before the freeze.
- **The exclusion lists are matched by parameters** (relative 1e-9). An orbit of a development
  set whose parameters differ in the tenth digit would not be dropped; none is nearer than 0.0087
  (L) and 0.023 (H).
- **The three calculations of K and m are not independent.** They share the equations of motion,
  the integrator, the stored angles and (A and C) the same state-return test with the same
  threshold 1e-4.
- **The stratum "large displacement" depends on P through the rung nearest P.** An orbit whose P
  lies near the middle between two rungs can change its flag with a small change of P. On the
  development set the pipeline's rule and the interpolated rule of experiment 118 mark the same
  26 orbits.
- **The second measurement of U picks its rungs from the 2,000-period outcome**, by a fixed rule.
  It is a registered rule on a measured quantity, not a choice; but rho_50 at 8,000 periods is
  then read on a short ladder and can be censored where the full ladder would not be.
- **The dense reading uses hull vertices** (section 4.2); checked for exact equality on one orbit
  and to 1e-13 on random inputs.
- **C3** is held twice: in `sets/C3_radii.json` (read by the pipeline, on the freeze list) and
  as six constants in `r3_analyse.py`, which uses its own constant and warns if the column
  differs. The two agree today; a change of one must be made in the other.
- **Cost.** Section 9 says where each number comes from; the numbers of U are those printed by
  experiment 114 and were not recomputed; wall times on 12 workers are lower bounds.
- **Not done.** No re-check in multiprecision. `r3_analyse.py` was not reviewed here; only the
  hand-over was run. The protocol text and the list file of the freeze are another agent's task.
- Planar orbits, in-plane displacements, double precision.

## 11. Files

| File | Content | On the freeze list |
|---|---|---|
| `r3_lib.py` | paths, seal guard, configs, frozen config with checksum, freeze list, the two locks, run folders | yes |
| `r3_candidates.py` | copy of `experiments/106_refine_judge/candidates.py`: rho_geo, rho_S2, rho_cov, rho_self, a L^b | yes |
| `r3_caps.py` | copy of the functions of `experiments/118_cap_judge/final_candidates.py` that the test needs: E_perp, the caps, PE, PN, PEN, the shape points, the third calculation of K and m | yes |
| `r3_predict.py` | predictions for one orbit: mode projections, L, K and m, scope, every radius, the level shift | yes |
| `r3_sets.py` | the lists: rerun of set A, draw of C2, candidate files, generated lists with exclusion lists, strata from parameters, development lists | yes |
| `r3_workers.py` | worker calls: frozen label, prep and neighbour workers; `label_direct`; linear excursion and timing of a neighbour record | yes |
| `r3_run.py` | the stages and the selection rules | yes |
| `r3_tables.py` | per-orbit table, share curves, rungs around the fall, re-check summary | yes |
| `r3_analyse.py` | statistics and bars (written by the statistics agent) | yes |
| `config_round3.json` | the numbers of the design (a draft until the freeze) | yes |
| `config_rehearsal.json` | the rehearsal on development orbits | no |
| `r3_dev_checks.py` | the checks of sections 6 and 7.2; writes the C3 file | no |
| `r3_cost.py` | the cost table | no |
| `test_r3_pipeline.py`, `test_r3_ext.py` | 41 and 44 tests of the pipeline | no |
| `src/rfi_r3/__init__.py`, `catalog_round3.py` | the guard | yes |
| `tests/test_catalog_round3.py` | 16 tests of the guard | no |

**Files that the freeze must hash and that this experiment is responsible for**
(`r3_lib.ROUND3_FILES`, 27 files; `r3_lib.FREEZE_FILES` adds the 35 files of the freeze of
protocol 1.0 other than `PROTOCOL.md`, 62 in all):

- code and config: `experiments/110_round3_test/r3_lib.py`, `r3_candidates.py`, `r3_caps.py`,
  `r3_predict.py`, `r3_sets.py`, `r3_run.py`, `r3_workers.py`, `r3_tables.py`, `r3_analyse.py`
  (the statistics agent's), `config_round3.json`; `src/rfi_r3/__init__.py`,
  `src/rfi_r3/catalog_round3.py`; `experiments/100_label_repair/label_v2.py`;
  `experiments/080_lockbox/FREEZE_MANIFEST.txt`;
- lists of the catalogue sets: `results/102_round3_sets/A_candidates.json`,
  `results/102_round3_sets/D_candidates.json`, `results/110_round3_test/sets/C2_candidates.json`,
  `results/080_lockbox/liliao_large__nonhier135445/labels.jsonl`, `data/derived/orbit_index.parquet`;
- generator modules: `experiments/111_lagrange_rehearsal/lagrange_family.py`,
  `experiments/114_unseen_family/unseen_family.py`, `experiments/114_unseen_family/unseen_family_pro.py`;
- stored list snapshots: `results/114_unseen_family/test_list_records.json`,
  `results/114_unseen_family/prograde/test_list_records.json`;
- exclusion lists: `results/113_lagrange_dev/dev_exclusion_list.json`,
  `results/116_hier_dev/dev_exclusion_list.json`;
- the C3 radii: `results/110_round3_test/sets/C3_radii.json`.

Not on the list and for the coordinator to decide: the protocol text of round 3,
`notes/13_round3_statistics.md`, `results/labels_rung0/liliao_large__roadmap_case2.jsonl` (no
longer read by the pipeline).

| Results folder | Content |
|---|---|
| `results/110_round3_test/sets/` | `A_candidates_rerun.json`, `A_exclusions_rerun.json`, `C2_candidates.json`, `C2_exclusions.json`, `C3_radii.json`, `sets_check.json` |
| `results/110_round3_test/dev_checks/` | section 6: `caps_check.*`, `levelshift_check.*`, `predict_check.*`, `tables_check_*`, `linear_R4.jsonl`, `linear_R3.jsonl` |
| `results/110_round3_test/rehearsal_dev_v2/` | section 7.2: per set `config_used.json`, `labels.jsonl`, `prep.jsonl`, `predict.jsonl`, `selection.json`, `predictions.csv`, `predictions.sha256`, `neighbours.jsonl`, `neighbours_long.jsonl`, `second_plan.json`, `recheck_tol.jsonl`, `timing.csv`, `orbit_table.csv`, `share_curves.csv`, `tables_meta.json`, `stages.jsonl`, `analysis/`; `console.log`, `rehearsal_check.json`, `rehearsal_check_console.log` |
| `results/110_round3_test/rehearsal_dev/` | the rehearsal of 25 December with the pipeline as it then was (three sets, rho_geo as primary); kept as a record, superseded by `rehearsal_dev_v2/` |
| `results/110_round3_test/cost/` | section 9 |

The folder `results/110_round3_test/test_run/` does not exist: the code creates the run folder of
a test set when its stage 1 starts, after the freeze.

Two rows of `results/registry.csv` record this experiment (25 and 26 December).

## 12. Addendum of the protocol agent (26 December 2026, development phase)

Nothing is frozen and nothing here is a test result. The protocol of round 3 is
`PROTOCOL_ROUND3.md` in the campaign folder. Where this README and the protocol differ, the
protocol holds. What the protocol agent changed or added in this folder:

| File | Change | Why |
|---|---|---|
| `FREEZE_FILES.txt` (added) | the list of files that the freeze must hash: Part 1, 68 files that the pipeline requires in the manifest; Part 2, 16 files pinned so that the checks made before the freeze can be repeated (tests, the originals of the copies, the rehearsal config, `r3_dev_checks.py`) | protocol section 8.3 |
| `r3_lib.py` | six entries added to `ROUND3_FILES` (now 33; `FREEZE_FILES` 68): `PROTOCOL_ROUND3.md`, `FREEZE_FILES.txt`, `notes/13_round3_statistics.md`, the two reference documents of the candidates, `env/environment.yml` | no test run starts unless the manifest pins the protocol text as well; this settles the open point at the end of section 11 |
| `r3_workers.py` | `label_direct` returns the frozen labeller's refusal (verdict code `sealed`, no run) for a lock-box record that is not of the opened family | section 8 above left the verdict of set A open; the protocol (section 8.5) keeps the verdict computed after the freeze and closes the function to every subset that is still sealed |
| `config_round3.json` | `config_name` is `round3_test_v1`; the `status` text no longer calls the file a draft and stays true after the freeze. No number changed. New SHA-256 `11c92708...7ac173` | a frozen file must not say that it is not frozen |
| `test_r3_protocol.py` (added) | 7 tests: Part 1 of the list file equals `r3_lib.FREEZE_FILES`; every line of Appendix A of the protocol is rebuilt from the config, from `r3_analyse.REGISTERED` and from the C3 file; wording rules; the refusal of `label_direct`; the config carries no draft mark | the protocol and the code must agree |

Checks after these changes, all with one process: `test_r3_pipeline.py`, `test_r3_ext.py`,
`test_r3_protocol.py` and `tests/test_catalog_round3.py`, 108 tests pass in 43 s (41 + 44 + 7 +
16); `experiments/112_round3_stats/test_r3_analyse.py`, 35 pass. The list stage was run again
with the changed config at 09:17 on 26 December 2026: set A unchanged, the lists of D and C2
equal to their files, no candidate of L or H dropped (`results/110_round3_test/sets/sets_check.json`).

Not changed and now out of date: the six `config_used.json` of `results/110_round3_test/rehearsal_dev_v2/`
record the checksums of `r3_lib.py`, `r3_workers.py` and `config_round3.json` as they were
before these edits. The edits touch no arithmetic of a prediction, a selection, a neighbour run
or a table; the rehearsal was not run again. In both config files the text of the key
`candidates.comparator_C2_rho_geo.lines` still says "two calculations" of K and m where the code
and the key `primitive_orbit` say three; it was left, because a test requires that block to be
equal in both configs and the rehearsal folders are tied to the checksum of the rehearsal config.

Decisions on the open points of section 8 and of the build reports: protocol, Appendix B.

## 13. Repair after the three adversarial reviews (26 December 2026, development phase)

Nothing is frozen and nothing here is a test result. No orbit of a test set was labelled,
prepared, predicted or measured, and nothing of the family `hpro114` was read. The reviews are
`notes/14_round3_redteam_leakage.md`, `notes/14_round3_redteam_statistics.md` and
`notes/14_round3_redteam_code.md`; `notes/15_round3_review_response.md` lists every finding with
the decision. This section says what changed in this folder.

### 13.1 What changed, file by file

| File | Change |
|---|---|
| `r3_lib.py` | `ROUND3_FILES` holds six more files (the five raw catalogue files behind the records of A, D and C2, and `results/110_round3_test/sets/NN_reference.json`); `FREEZE_FILES` now has 74 entries. New: `prep_digest`, `seal_of`, `read_sealed`, `check_predictions_fixed` (three checksums and the seal), `check_all_sets_predicted`, `log_start`. `drop_error_lines` writes beside and renames. `open_run_folder` refuses a folder that was started under another manifest |
| `r3_run.py` | Stage 1 stops when a job is lost; never replaces fixed predictions; writes three checksum lines and prints the seal; writes the columns `NN`, `NN_grid_steps`, `NN_band` (sets A, D, C2) and `named_under_data` (set C2); counts the linearly stable candidates examined and those out of scope. Stage 2 checks the seal and, in a test run, the predictions of all sets. The second measurement leaves out and names an orbit with incomplete main runs. The tables stage checks the fixed predictions. New options `--seal` and `--manifest-sha256`; `rules_of_a_test_run` refuses `--stage all`, a later stage without `--seal`, and stage 1 without the manifest checksum; an `out_root` outside the campaign folder is refused |
| `r3_predict.py` | `verdict_of` takes a stored label as the verdict only under `label_source = stored_opened_family`; column `twist_after_the_label_of_the_state_used`; `NN` is 0 for a linearly unstable orbit |
| `r3_workers.py` | `prep_work` calls the frozen preparation a second time when only the label of the state used says linearly stable (`needs_second_twist_pass`) |
| `r3_sets.py` | `development_entries` accepts, for the opened family and with the key `also_sampled_by_opening_1`, an orbit that opening 1 sampled and the master table leaves out; `nn_reference`, `nearest_development_orbit` (comparator NN) |
| `r3_tables.py` | `write_tables` verifies the fixed predictions and writes their checksums, the seal and the counts of stage 1 into `tables_meta.json` |
| `r3_analyse.py` (version 2.1) | Bar D3 (thirteen bars); statistic `ratio_half_width_x_P_to_radii`; technical failure = any planned neighbour missing (32 per rung, from the config); a failed prediction counts in the 5 % rule; reported with no bar: every orbit weighted alike, comparator NN, a power law in X and one radius per band of X, the bars without band st2, orbits listed apart with the bars computed without them; new texts of the sentences, clauses and patterns; `conclude` never counts an uninformative set as a miss; with a config of phase "test" the options `--design`, `--boot`, `--out`, `--horizon`, `--orbits`, `--shares`, `--development` are refused and `--seal` is needed; the analysis verifies the fixed predictions and compares the orbit table with `predictions.csv`; `--conclude` asks for one manifest checksum |
| `r3_dev_checks.py` | new check `nn`: writes `results/110_round3_test/sets/NN_reference.json` from development data |
| `config_round3.json` | `candidates.reported_no_bar.NN` (file and SHA-256); `NN_key` for A, D, C2; `candidates_named_in_files_under_data` for C2 (draw positions 435 and 765); the sentence on K and m says three calculations; `order_of_operations` and `status` rewritten. No ladder, quota, seed or scope number changed |
| `config_rehearsal.json` | version 3: `out_root` is `results/110_round3_test/rehearsal_dev_v3`; `dev_opened` holds one linearly unstable orbit that opening 1 sampled (key `also_sampled_by_opening_1`); `NN_key` for the three catalogue sets; 3 worker processes |
| `FREEZE_FILES.txt` | Part 1: 74 files (six added, group 1h); Part 2: 17 files (`test_r3_repair.py` added) |
| `test_r3_repair.py` (added) | 29 tests of the repairs |
| `test_r3_pipeline.py`, `test_r3_ext.py`, `test_r3_protocol.py` | the cases that assert the absence of the manifest skip themselves once it exists; the checksum file has three lines; the rehearsal on record is `rehearsal_dev_v3`; Appendix A of the protocol has more lines and Appendix C (the fixed sentences) is compared with the script |
| `src/rfi_r3/catalog_round3.py` | `load_generated` executes, inside the campaign folder, only the three generator modules, and never a module under a folder named `data` or `sealed` |

### 13.2 The rehearsal after the repair (`results/110_round3_test/rehearsal_dev_v3/`)

The rehearsal was run from empty folders with the repaired code and 3 worker processes
(`console.log`), and checked with `r3_dev_checks.py rehearsal` (`rehearsal_check.json`). It is the
run on record; the six `config_used.json` hold the checksums of the code as it is now, with no
change of code during a run (a test compares them).

| Set | Rule rehearsed | Walked / measured | Neighbour runs of 2,000 periods | Equal to the stored record of the same draw | Wall time, 3 workers |
|---|---|---|---|---|---|
| `dev_opened` | fixed list of set A; verdict by `label_direct`; **one linearly unstable orbit (negative control)** | 3 / 3: 2 in scope, 1 linearly unstable; computed verdict = stored verdict, 3 of 3 | 108 (4 per rung) | 108 of 108 (opening 1) | 74 s |
| `dev_R4` | fixed list on `roadmap_case2` | 2 / 2 in scope | 72 | 72 of 72 | 37 s |
| `dev_R3` | walk of set D | 4 / 2; 2 linearly stable out of scope counted | 72, and 36 of 8,000 periods | 72 of 72 | 124 s |
| `dev_L` | walk of set L | 7 / 6: 5 in scope, 1 linearly unstable | 2,496 | 2,496 of 2,496 | 292 s |
| `dev_H` | walk of set H | 6 / 6: 5 in scope, 1 linearly unstable | 4,224 | 4,224 of 4,224 | 720 s |
| `dev_U` | code path of set U on `hier114` development orbits | 5 / 4: 3 in scope, 1 linearly unstable | 2,816, and 416 of 8,000 periods | 2,816 of 2,816; 416 of 416 | 749 s |

Totals: 9,788 records of 2,000 periods compared with the stored record of the same draw, 9,788
equal; 416 records of 8,000 periods, 416 equal; 10,850 linear excursions, 10,850 equal; re-check at
tolerance 1e-15: 1,255 runs, 0 changes between regular and not regular. Predictions against
experiment 118: largest relative difference 3.7e-12; against experiment 106: 3.8e-12. Wall time of
the six sets: 1,996 s (33 minutes).

Three further comparisons:

- **Against the rehearsal on record before the repair** (`rehearsal_dev_v2/`, 5 workers): for the 22
  orbits that both hold, every column that both prediction files and both orbit tables share is
  equal, and 9,752 + 452 + 1,246 neighbour records are equal outside the timing fields. The repair
  changed no number of a prediction, a selection or a neighbour run.
- **Two runs of the repaired code from empty folders** (`rehearsal_dev_v3_run1/` and
  `rehearsal_dev_v3/`): `predictions.csv`, `selection.json`, `second_plan.json`, `orbit_table.csv`
  and `share_curves.csv` are byte-identical for all six sets, the 11,495 neighbour records are
  equal outside the timing fields, and the checksum of the preparation rows is the same, so the
  seal of a set comes out the same when stage 1 is run again from nothing. The earlier of the two
  runs used a checksum of the preparation rows that still held one run-time field
  (`cpu_per_period`); that field was taken out of the checksum (`r3_lib.ORB_TIMING_KEYS`) and the
  rehearsal was run once more. The folder of the earlier run is kept for this comparison; its
  `predictions.sha256` files do not hold under the present rule.
- **The negative control of the opened family**: label refused by the frozen worker, verdict
  "linearly unstable" by `label_direct` (equal to the stored one), no twist, every radius column 0,
  36 neighbour runs equal to those of opening 1, radius below the ladder, one negative control in
  the analysis.

The seals of the six rehearsal sets are in the `predictions.sha256` files and in the console log.
The analysis reports are marked as development rehearsals; every set is "uninformative" by its
size, as intended.

### 13.3 Tests

One process each, from the campaign folder:

- `$PY -B -m pytest $E/test_r3_pipeline.py $E/test_r3_ext.py $E/test_r3_protocol.py $E/test_r3_repair.py tests/test_catalog_round3.py -q -p no:cacheprovider`:
  139 tests pass in 52 s (41 + 44 + 9 + 29 + 16), none skipped.
- `$PY -B -m pytest experiments/112_round3_stats/test_r3_analyse.py -q -p no:cacheprovider`: 39 pass in 2 s.

Before the repair: 108 and 35. Once `ROUND3_FREEZE_MANIFEST.txt` exists, 14 cases skip themselves
(`test_test_phase_is_refused_without_a_manifest`, the six cases of
`test_every_stage_that_computes_is_refused_before_the_freeze`, the six of
`test_second_lock_refuses_an_id_of_a_test_list_whatever_the_config_says`, and
`test_second_lock_details`); that state could not be tried, because only the coordinator writes the
manifest. The list stage was run again after the repair at 12:05 on 26 December 2026: set A
unchanged (SHA-256 `10db76bf...0cc8cb`), the lists of D and C2 equal to their files, no candidate
of D or C2 named in a result file, no candidate of L or H dropped
(`results/110_round3_test/sets/sets_check.json`). Checksums after the repair:
`config_round3.json` `a15989c8...a534fd`, `config_rehearsal.json` `d448d9d4...e35f5b`,
`results/110_round3_test/sets/NN_reference.json` `dbc97567...df10e`.

### 13.4 Commands of this section, in the order run

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/110_round3_test
$PY -B $E/r3_dev_checks.py nn                                   # 2 s; then the printed SHA-256 into both configs
for s in dev_opened dev_R4 dev_R3 dev_L dev_H dev_U; do nice -n 5 $PY -B $E/r3_run.py --config $E/config_rehearsal.json --set $s --stage all --workers 3; done
$PY -B $E/r3_dev_checks.py rehearsal                            # 6 s
$PY -B $E/r3_run.py --config $E/config_round3.json --stage sets # about 10 s; ids only
$PY -B experiments/112_round3_stats/st07_repair_passmarks.py    # 15 s, one process
$PY -B -m pytest $E/test_r3_pipeline.py $E/test_r3_ext.py $E/test_r3_protocol.py $E/test_r3_repair.py tests/test_catalog_round3.py -q -p no:cacheprovider
$PY -B -m pytest experiments/112_round3_stats/test_r3_analyse.py -q -p no:cacheprovider
```

### 13.5 Limits of the repair

- The refusals that need a manifest (`--stage all`, a missing seal, a missing manifest checksum, the
  check of the predictions of all six sets) were tested as functions with made-up folders and
  configs. No stage of a test run can be started before the freeze, so the path through `main`
  with a real manifest was not run.
- The second pass of the twist for set A was tested on one linearly stable development orbit that
  was handed to the worker with a wrong label of the catalogue state. No orbit is known whose catalogue state
  and state used fall on different sides of the change of linear stability.
- The two rules in X, the share with every orbit weighted alike, the bars without band st2 and the
  lists of orbits reported apart were run on the full-size development stand-ins of experiment 112
  (its steps 2 and 6, run again with version 2.1 of the analysis script). The comparator NN was
  scored by the analysis on made-up tables in the tests and on rehearsal folders of 2 or 3 orbits
  only, because the stand-in tables hold no such column.
- The cost table of section 9 was not computed again: no number of runs changed. The timings of
  the rehearsal after the repair are in section 13.2.


## 14. After the last check before the freeze (26 December 2026, development phase)

Nothing is frozen and nothing here is a test result. No orbit of a test set was labelled,
prepared, predicted or measured, and nothing was computed, stored or printed for an orbit of the
family `hpro114`. Three checks by agents that had not made the repair are
`notes/16_prefreeze_testpath.md` (a trial of the path of a test run in scratch copies of the
campaign folder), `notes/16_prefreeze_repairs.md` (is every repair in the code) and
`notes/16_prefreeze_coldread.md` (a cold read of the protocol). `notes/17_prefreeze_response.md`
lists their 70 findings with what was done. This section says what changed in this folder.

Terms used below. A *job stage* is one of the stages `neighbours`, `second`, `recheck`. A start
of a job stage *ends with jobs in error* when a job was lost, a record has the status "error", or
a record lacks its linear excursion. A job stage is *over* when one start ended without a job in
error, or when three starts ended with jobs in error.

### 14.1 What changed, file by file

| File | Change |
|---|---|
| `r3_lib.py` | `ROUND3_FILES` holds two more files (`config_used.json` and `sample.json` of `results/080_lockbox/liliao_large__nonhier135445/`, which stage 1 of set A reads); `FREEZE_FILES` has 76 entries. New: `manifest_entries` (a manifest line that is not `<SHA-256><two spaces><path>` is a refusal, where it was a Python error), `job_stage_state` and `MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR` = 3. `log_start` and `log_stage` write the number of worker processes |
| `r3_run.py` | New `run_lost_jobs_apart`: jobs that the frozen job runner hands back as lost are run again in pieces within the same start, so that a job which ends its worker process loses only itself. `_run_jobs` reads an empty `timing.csv` without an error, and writes the end of a start that ended with jobs in error into `stages.jsonl` with the mark `ended_with_jobs_in_error`. New `require_stages_over`: in a test run `second` is refused until `neighbours` is over, `recheck` until both are, `tables` until every job stage of the set is, and a job stage is not started again after three starts that ended with jobs in error. `stage_analyse` ends with exit code 1 when `r3_analyse.py` did. The part of the module text that is written into `selection.json` (from "Selection rules (stage 1)" on) is unchanged, so no seal changed |
| `r3_analyse.py` (version 2.2) | With a config of phase "test" the script asks whether the manifest holds before it reads or writes anything, for one set and for `--conclude`; `--conclude` stops unless the reports carry the checksum of the manifest that holds, and writes its own SHA-256 into `r3_conclusion.json`. `conclude`: the pattern "catalogue families only" needs "not met" on L, H and U. `diff_P_C0` is one quotient of whole numbers (an exact tie of a bar counts as met). Texts: the rule is printed as "at least half of a cloud of neighbours ..."; new sentence of the pattern "catalogue families only"; the pattern "all sets" names the tuned numbers; the sentences of H give the factor 1.78; the sentence "met" of U says with what in view its region and ladder were set; the clause on comparator NN names its reference table; the clause on sampling of set L is attached only where L1 was met and L2 was not. `VERSION` no longer carries words on the phase. No bar, threshold, seed or number of resamples changed |
| `config_round3.json`, `config_rehearsal.json` | the key `candidates.rule` says "at least half of a cloud of neighbours ..."; the status line of the test config names this step; the rehearsal config is version 4 (`out_root` = `results/110_round3_test/rehearsal_dev_v4`). No number changed |
| `FREEZE_FILES.txt` | Part 1: 76 files (group 1i, the two files above); Part 2: 17 files; 93 lines in all. One word of a comment changed ("show") |
| `test_r3_protocol.py` | Appendix A prints "1/3", "an orbit with a rung that holds fewer than all of its 32 planned neighbours (a share below 1)" and "worker processes: 8 by default, any number from 1 to 12 allowed"; the protocol must name the notes of the last check |
| `test_r3_repair.py` | 6 tests added (35 in the file); the rehearsal on record is `rehearsal_dev_v4`, and the two-run comparison is made against `rehearsal_dev_v3` |
| `test_r3_ext.py`, `test_r3_pipeline.py` | the rehearsal on record is `rehearsal_dev_v4`; the made-up manifest of one test carries the process number in its name; malformed manifest lines are tried |
| `experiments/112_round3_stats/test_r3_analyse.py` | 2 tests added (41 in the file); the cases of `test_conclusion_patterns` follow the narrowed pattern |

Not changed: `r3_candidates.py`, `r3_caps.py`, `r3_predict.py`, `r3_sets.py`, `r3_tables.py`,
`r3_workers.py`, `r3_dev_checks.py`, `r3_cost.py`, `src/rfi_r3/`, and every file of the freeze of
protocol 1.0 (`src/rfi/jobs.py` among them).

### 14.2 The rehearsal after the last fixes (`results/110_round3_test/rehearsal_dev_v4/`)

Run from empty folders with the code as it stands, with the command of section 13.4 and 3
worker processes, 13:51 to 14:26 GMT (`console.log`), then checked with
`r3_dev_checks.py rehearsal` (`rehearsal_check.json`, `rehearsal_check_console.log`). It is the
run on record: the six `config_used.json` hold the checksums of the code as it is now, with no
change of code during the run (a test compares them).

| Set | Walked / measured | Neighbour runs of 2,000 periods | Equal to the stored record of the same draw | Wall time, 3 workers |
|---|---|---|---|---|
| `dev_opened` | 3 / 3 | 108 | 108 of 108 | 77 s |
| `dev_R4` | 2 / 2 | 72 | 72 of 72 | 40 s |
| `dev_R3` | 4 / 2 | 72, and 36 of 8,000 periods | 72 of 72 | 139 s |
| `dev_L` | 7 / 6 | 2,496 | 2,496 of 2,496 | 298 s |
| `dev_H` | 6 / 6 | 4,224 | 4,224 of 4,224 | 753 s |
| `dev_U` | 5 / 4 | 2,816, and 416 of 8,000 periods | 2,816 of 2,816; 416 of 416 | 792 s |

Totals: 9,788 records of 2,000 periods compared with the stored record of the same draw, 9,788
equal; 416 records of 8,000 periods, 416 equal; 10,850 linear excursions, 10,850 equal; re-check
at tolerance 1e-15: 1,255 runs, 0 changes between regular and not regular. Predictions against
experiment 118: largest relative difference 3.7e-12; against experiment 106: 3.8e-12. Wall time
of the six sets: 2,099 s (35 minutes; a trial of 5 worker processes ran beside it).

Against the rehearsal before it (`rehearsal_dev_v3/`, made by the code before the last fixes):
for all six sets `predictions.csv`, `selection.json`, `second_plan.json`, `orbit_table.csv` and
`share_curves.csv` are byte-identical, the three checksum lines and the seal are the same, and
9,788 + 452 + 1,255 neighbour records are equal outside the timing fields. The last fixes changed
no number of a prediction, a selection, a neighbour run or a table. Every set is
"uninformative" by its size, as before; the reports name version 2.2 of the analysis script.

### 14.3 Tests, the list stage, the manifest

One process each, from the campaign folder, after the last edit of a file of the freeze list:

- `$PY -B -m pytest $E/test_r3_pipeline.py $E/test_r3_ext.py $E/test_r3_protocol.py $E/test_r3_repair.py tests/test_catalog_round3.py -q -p no:cacheprovider`:
  145 tests pass in about 60 s (41 + 44 + 9 + 35 + 16), none skipped. Before this step: 139.
- `$PY -B -m pytest experiments/112_round3_stats/test_r3_analyse.py -q -p no:cacheprovider`: 41 pass in 2 s. Before: 39.

Once `ROUND3_FREEZE_MANIFEST.txt` exists the same 14 cases as before skip themselves (section
13.3); none of the added tests does. The list stage (`$PY -B $E/r3_run.py --config
$E/config_round3.json --stage sets`) was run again: set A unchanged (SHA-256
`10db76bf...0cc8cb`), the draw of C2 equal to its file, no candidate of D or C2 named in a result
file, no candidate of L or H dropped by an exclusion list
(`results/110_round3_test/sets/sets_check.json`). The command of protocol section 8.3, written
into a scratch file, gives 93 lines, and the pipeline's own check accepts that file
(`notes/17_prefreeze_response.md`, section 9).

### 14.4 The trial of the test path with the fixed code

In scratch copies of the campaign folder, with a manifest written there by the command of
protocol section 8.3, a config of phase "test" whose six sets are the six development sets of
the rehearsal under the names of the test sets, and the wrappers of
`notes/16_support_testpath/` (they pass the one refusal of a development set in a config of
phase "test"). `notes/17_prefreeze_response.md` sections 3 and 6 give the commands and outputs;
the logs are in `notes/17_support/logs/`. In brief: the six seals are those of the trial before
the fixes; all six sets ran through `neighbours`, `second` (two sets), `recheck`, `tables`,
`analyse` and `--conclude` with exit code 0; records and tables equal the rehearsal on record; a
neighbour stage killed after 30 s resumed to the same records; a job that ends its worker
process, a job that raises and a job that returns an error each lost its own orbit and no other.

### 14.5 Commands of this section, in the order run

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/110_round3_test
for s in dev_opened dev_R4 dev_R3 dev_L dev_H dev_U; do nice -n 5 $PY -B $E/r3_run.py --config $E/config_rehearsal.json --set $s --stage all --workers 3; done
$PY -B $E/r3_dev_checks.py rehearsal                            # 6 s
$PY -B $E/r3_run.py --config $E/config_round3.json --stage sets # about 10 s; ids only
$PY -B -m pytest $E/test_r3_pipeline.py $E/test_r3_ext.py $E/test_r3_protocol.py $E/test_r3_repair.py tests/test_catalog_round3.py -q -p no:cacheprovider
$PY -B -m pytest experiments/112_round3_stats/test_r3_analyse.py -q -p no:cacheprovider
```

Not run again: `r3_dev_checks.py nn` (the reference table of NN did not change) and
`experiments/112_round3_stats/st07_repair_passmarks.py` (its stored output is kept; a rerun into a
scratch folder with version 2.2 is `notes/17_support/passmarks_v3_rerun_with_version_2.2.md`).

### 14.6 Limits of this step

- The fixes of this step were tested by the agent that made them and were reviewed by no one
  else before the freeze.
- Stage 1 on the lists of the six test sets was never run; the trial passed that door through a
  wrapper, on development sets.
- The faults of a job stage were made by hand (a wrapper around the worker function). No such
  fault was met in any rehearsal or trial.
- Running lost jobs again in pieces (`run_lost_jobs_apart`) starts a pool of worker processes for
  every piece. With one or a few jobs that end their worker process this costs seconds. If very
  many jobs did so at every attempt, it would cost about two pool starts per job and print nothing
  for a long time (`PROTOCOL_ROUND3.md` section 10.11 says what is done then).
- The order of the stages and the count of starts are enforced in a test run only, so the
  rehearsal on record does not pass through those refusals; they were run in the trial and in
  tests on made-up folders.
- The sentences "met", "level only" and "not met" were printed by tests on made-up tables, not
  by the pipeline on a set of full size.
- The commands of section 5 for the test run are superseded by `PROTOCOL_ROUND3.md` section 8.4
  (the number of worker processes is free between 1 and 12).
