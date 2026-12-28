# Experiment 104: the development master table (DEVELOPMENT PHASE, EXPLORATORY)

Written 25 December 2026. Units: G = 1. Iteration round 3 of 4. Paths are relative to the
campaign folder `investigations/rf-influence-v1`. Results folder: `results/104_dev_master/`.

**Status of everything in this folder: development-phase, exploratory.** Nothing here is a test
and nothing here is frozen. Every orbit in the tables was measured before, and its outcome was
known when the tables were built. The tables are a data product for the other agents of round 3.
They are not interpreted here.

## 1. Purpose

One table of the linearly stable orbits that the campaign has measured, one table of their stored
neighbour runs, and the order-3 jets of the reduced return map with the coefficients of the normal
form, so that three other agents work from the same numbers.

## 2. Terms

- **Linearly stable.** Verdict of labeller A (`src/rfi/labels.py`) for displacements in the plane.
  The string `stable` in a column (`verdict_code`, `verdict_prep_state`) is that labeller's code
  and nothing more.
- **Set.** One of seven groups of measured orbits (table in section 6).
- **Neighbour, rung, ladder.** A neighbour is a motion started at distance rho from the orbit in
  the scale-free norm of `src/rfi/neighbourhood.py`. A rung is one measured distance. A ladder is
  the list of rungs of a set.
- **Horizon N, half horizon.** The number of periods after which a neighbour's indicators are
  read (`n_final`), and the earlier stored reading (`n_half`: N/2, or the value `mid` of
  `set.json`, which is 62 for N = 125 and 71 for N = 143).
- **Stability angles omega_1 <= omega_2**, in turns per period; **Krein signs sigma_j** (+1 or
  -1); **twist matrix tau**; **U = T |H|** (period times size of the energy; the stored
  `action_unit`). All from `rfi.normal_form.analyse`.
- **Action.** The code's signed action of mode j is I_j = 2 pi sigma_j |z_j|^2, with z_j the
  complex amplitude of mode j (section 5.4). "Scale-free" or "hat" means divided by U. S2 is a
  scale-free action.
- **Resonance k = (k1, k2), k0, d_k.** k0 is the whole number nearest to k1 omega_1 + k2 omega_2
  and d_k = k0 - (k1 omega_1 + k2 omega_2). Order = |k1| + |k2|. One of each pair +k, -k is kept
  (first non-zero component positive): 20 vectors of order 1 to 4.
- **Admissible pair (k, j).** The signed single-mode action I = d_k / (tau^T k)_j has the sign
  sigma_j (or is zero) and (tau^T k)_j is not zero: the sign rule of
  `rfi.normal_form.resonance_action`. S2 = (1/U) x the smallest |I| over admissible pairs.
- **Labels of a neighbour at a horizon.** *Regular* (also "departure bound off", column family
  `off`): reached the horizon, relative energy error at most 1e-9, MEGNO finite and at most 3.0.
  *Primary* (frozen label): regular, and excursion at most 10 times the excursion of the first
  period. *v2* (candidate `c` of experiment 100, `experiments/100_label_repair/label_v2.py`,
  constants c_l = 3 and g = 3): regular, and excursion at most 3 times the linear excursion.
- **Linear excursion.** The stored excursion measurement applied to the neighbour's initial
  displacement moved by the linearised flow over the first P* periods
  (`label_v2.linear_excursion`). For every orbit here P* equals the horizon, because the largest
  multiplier modulus mu satisfies mu^N <= 3 (largest mu - 1: 1.3e-8; `checks.json`, key
  `mu_minus_1_largest`).
- **Share.** Number of neighbours of a rung with the label, divided by all sampled neighbours of
  the rung.
- **rho_50.** Read as the campaign reads it (`rfi.neighbourhood.regular_radius`, then
  `lockbox_lib.rho50_coded`): the first pair of consecutive measured rungs at which the share
  goes from at least 1/2 to below 1/2, interpolated linearly in log rho. Code 0: inside the
  ladder. Code -1: the share is below 1/2 at the smallest rung (value = smallest rung / 3). Code
  +1: the share never falls through 1/2 (value = largest rung x 3).

## 3. What was read and what was not

- Read-only: `sample.json` / `set.json`, `prep.jsonl`, `neighbours.jsonl`, `config_used.json`,
  `conversion.jsonl` of the seven run folders (section 6);
  `results/102_round3_sets/D_pilot_neighbours.jsonl`, `D_conversion.jsonl`;
  `results/071_regular_pilot_verify/long_neighbours.jsonl`, `long_y1_neighbours.jsonl`,
  `recompute_neighbours.jsonl`; `results/100_label_repair/orbits.json`, `neighbours_all.npz`,
  `linear_obs_all.npz`, `label_v2_outcomes.csv`; `results/061_twist_stab971/stab971.jsonl` (the
  records of R2 and R2b only); for checks, `results/101_predictor_dev/orbits.json`,
  `orbit_quantities.json`, `results/084_opening1_diagnosis/linear_departure.json`, the frozen
  `analysis/orbit_table.csv` of the opened family and
  `results/090_replication/analysis_amendment3/orbit_table_R*.csv`.
- `RFI_UNSEAL_LOCKBOX` was never set (`m_lib.py` stops if it is). No catalogue was loaded,
  `rfi.catalog` was not imported, no file under `data/*/sealed/` was opened, and no sealed subset
  was touched. Of the opened family only the 417 sampled orbits occur in the files read, and only
  its 141 linearly stable ones are used. `labels.jsonl` and `flags.json` of the opened family
  were not opened.
- The test orbits of the coming frozen test were not computed on.
  `results/102_round3_sets/A_candidates.json` and `D_candidates.json` were searched as text for
  id strings only (2,990 ids); every step asserts that none of them is among the orbits it works
  on (0 of 441; `checks.json`, key `development_orbits_that_are_test_candidates`).
- New calculations, all on orbits that were development data already: the twist calculation
  again with the jets kept (416 distinct records), one period of the first-order variational
  equations per orbit (441), the stored neighbours drawn again with the frozen sampler (91,920
  distinct draws behind 92,504 rows; nothing integrated for long), and 4,209 linear excursions of
  single neighbours.
- No frozen file was edited. `src/rfi`, `experiments/080_lockbox/lockbox_lib.py` and
  `experiments/100_label_repair/label_v2.py` were imported with bytecode writing switched off.

## 4. How to run

From the campaign folder, with `PY=.env/bin/python` and `E=experiments/104_dev_master`. Every
script sets one thread per process and writes no bytecode into other folders. At most 5 worker
processes. The machine was shared (14 cores; load average 1.4 at the start, up to 6.5 during
step 1).

| Order | Command | Workers | Wall time here | CPU | Reads | Writes (in `results/104_dev_master/`) |
|---|---|---|---|---|---|---|
| 1 | `nice -n 5 $PY $E/m01_twist_jets.py --workers 5` | 5 | 687 s for 412 records (the other 4 in a 2 s trial with `--limit 4`) | 3,423 s | `prep.jsonl`, list files | `parts/twist/<id>.npz` (416 files), `m01_console.log` |
| 2 | `nice -n 5 $PY $E/m02_linear.py --workers 5` | 5 | 221 s | 1,099 s | `prep.jsonl`, list files, `neighbours.jsonl`, the files of experiments 102 and 071 | `parts/linear/<set>__<id>.npz` and `.json` (441 pairs), `m02_console.log` |
| 3 | `$PY $E/m03_build.py` | 1 | 6 s | 6 s | everything of section 3, steps 1 and 2 | the tables of section 5, `jets/`, `checks.json`, `m03_console.log` |

Steps 1 and 2 skip an orbit whose part file exists, so they can be resumed; to repeat them from
nothing, delete `results/104_dev_master/parts/`. Step 3 is deterministic: run twice, it wrote
byte-identical tables and jets (SHA-256 of the 13 files compared, 25 December 2026);
`checks.json` differs only in `build_seconds`. Random numbers: step 2 uses the fixed design of
512 directions of experiment 101 (seed sequence [20261227, 1]) and the fresh draws of experiment
084 (seed sequence [20261226, index of the orbit in the full list of its set]); the neighbours
are drawn again from the seeds stored in each run's `config_used.json`.
Delete `$E/__pycache__` after a run.

## 5. Outputs and data dictionary

| File | Rows | One row per |
|---|---|---|
| `dev_orbits.parquet`, `dev_orbits.csv` | 441 (374 columns) | (set, linearly stable orbit) |
| `dev_neighbours.parquet` | 92,984 (49 columns) | stored neighbour run of those orbits |
| `dev_share_curves.parquet` | 3,849 | (set, orbit, measured rung): the share curves in long form |
| `dev_resonances.parquet` | 8,820 | (set, orbit, resonance k of order 1 to 4): the 120 `res_*` columns in long form |
| `dev_nf_terms.parquet` | 52,920 | (set, orbit, monomial of the map in eigen-coordinates) |
| `jets/<set>.npz` | 7 files | arrays stacked over the orbits of the set, in the order of `orbit_id` |
| `checks.json` | | the checks of section 7 |

A row of `dev_orbits` is a (set, orbit) pair, not a distinct orbit: the 25 distinct orbits of R2
are all in R2b too (column `also_in_sets`), and R2 lists 40 records of those 25 orbits
(`orbit_id_index` of `set.json` names the orbit). 441 rows hold 416 distinct record ids. Join the
tables on (`set`, `orbit_id`).

**Global rungs.** `rung` 0 to 12 stands for rho = 1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2,
3e-2, 1e-1, 0.178, 0.3, 0.56, 1.0 (`m_lib.RUNGS`). The opened family, R2, R2b, R3 and R4 were
measured on rungs 0 to 8; the pilot on rungs 2 to 6; the extended-ladder pilot adds rungs 9 to 12
for 33 orbits of R3.

### 5.1 `dev_orbits`: identity, orbit, verdict

| Column | Meaning | Source |
|---|---|---|
| `set` | `opened`, `R2`, `R2b`, `R3`, `R4`, `pilot1`, `pilot2` | |
| `orbit_id`, `source`, `subset` | record id and catalogue subset | list file |
| `index_in_set` | position in the full list of the set (`sample.json` or `set.json`, linearly unstable orbits counted); it seeds the fresh draws of L | list file |
| `orbit_id_index`, `also_in_sets` | orbit identity of `set.json` (R sets only); other sets that hold the same record id | |
| `m1`, `m2`, `m3` | masses | `prep.jsonl` |
| `T`, `relative_rotation`, `H`, `U` | period, rotation angle per period (orbit periodic up to a rotation), energy in the centre-of-mass frame, U = T\|H\| (stored `action_unit`; equals T x \|H\| to 4.2e-13) | `prep.jsonl`, fields `orb`, `twist` |
| `Tstar_scale_free`, `Tstar_catalogue_convention` | scaled period T \|H\|^1.5 / (m1+m2+m3)^2.5 (the code's `scale_free_period`), and the same times 3^2.5 (the catalogues' T* for unit masses) | `orb` |
| `ell`, `u`, `d_min_over_r_max`, `steps_per_period`, `samples_per_period`, `closure_used`, `refine_accepted` | scales and bookkeeping of the reference orbit | `orb`, `refine` |
| `n_final`, `n_half` | horizon N and half horizon, in periods | list file |
| `verdict`, `verdict_code`, `verdict_prep_state`, `margin`, `margin_prep_state`, `margin_err` | "linearly stable" for every row; the labeller's code in the list file and for the state used; the signed linear-stability margin of the list file (for the pilot: of the state used) and of the state used | list file, `label` |
| `stratum`, `stratum_sampling`, `sampling_weight` | margin band st1 to st4 of `PROTOCOL.md` section 7; the sampling band and family orbits per sampled orbit (opened family and pilot) | `sample.json` |

### 5.2 `dev_orbits`: linear data, twist, scores

| Column | Meaning |
|---|---|
| `omega_1`, `omega_2`, `sigma_1`, `sigma_2` | stability angles (turns per period) and Krein signs, stored |
| `tau_11`, `tau_12`, `tau_21`, `tau_22` | stored twist matrix tau (symmetric), raw units |
| `tau_hat_11`, `tau_hat_12`, `tau_hat_22` | tau x U (the code's scale-free `tau_hat`) |
| `det_tau`, `det_tau_hat`, `tau_eig_ratio_S5` | determinants; smaller over larger eigenvalue modulus of tau (= S5) |
| `tau_err_abs`, `tau_err_rel`, `det_err_est`, `tau_tol_diff`, `tau_asym`, `re_d_max`, `sympl_defect_rel_max` | the code's error estimates: the largest of (difference between the two integrator tolerances, asymmetry of tau, largest real part of d / 4 pi^2), the same relative to the largest entry, the estimate for the determinant, the three ingredients, and the largest relative symplecticity defect of the jet |
| `cond_V` | condition number of the eigenvector matrix V of the normalising transformation |
| `twist_status`, `twist_first_pass_status`, `twist_fields_from` | "ok" for every row; status of the first pass (not stored for R2, R2b); where `det_tau`, `tau_err_abs`, `det_err_est`, `cond_V` and the divisor fields come from (`prep.jsonl`, or for R2 and R2b the stored raw record of experiment 061) |
| `h2_max`, `h3_max` | the normal-form sizes behind S3: largest modulus of a quadratic coefficient of the normalising transformation, and largest modulus of (cubic coefficient after the quadratic step / its divisor), resonant terms left out |
| `min_divisor_quadratic_*`, `min_divisor_cubic_*` | resonance vector, value and largest h of the smallest divisor met at degree 2 and 3 |
| `delta4`, `margin_reduced_map` | distance to the nearest resonance of order at most 4; margin from the reduced map |
| `S0` to `S5` | scores as stored (`prep.jsonl`, field `scores`): margin, order-weighted resonance distance, twist reach, normal-form radius 2 pi min(1/h2^2, 1/h3) / U, min(S2, S3), eigenvalue ratio of tau |
| `S3_recomputed`, `S3_limited_by` | S3 from the stored h2, h3, and which of the two gives it |
| `S2_recomputed`, `n_admissible_pairs`, `S2_n_tied` | S2 from the stored tau, omega, sigma, U (the plain minimum); number of admissible pairs (of 40); number of pairs whose action is within 1e-9 (relative) of S2 |

### 5.3 `dev_orbits`: resonances

For each of the 20 vectors k, with tag `k<k1>_<k2>` and `m` for a minus sign (`res_k1_m2_*` is
k = (1, -2)): `res_<tag>_k0`, `res_<tag>_d` (d_k), `res_<tag>_I1hat`, `res_<tag>_I2hat` (the
signed single-mode action d_k / (tau^T k)_j divided by U, so that S2 is the smallest modulus among
admissible ones), `res_<tag>_adm1`, `res_<tag>_adm2` (whether the sign rule admits the pair).
`dev_resonances.parquet` holds the same per row, with the raw actions `I1`, `I2` and
(tau^T k)_j as `tauk1`, `tauk2`.

Ranked admissible pairs: `adm1_*`, `adm2_*`, `adm3_*` are the three admissible pairs of smallest
|I_hat| (`_action_hat`, `_k1`, `_k2`, `_k0`, `_mode` 1 or 2, `_order`, `_d`). k, 2k, 3k of one
resonance line give the same action up to rounding, so pairs whose actions agree to 1e-9 are
ordered by resonance order: `adm1_*` is the pair of lowest order that gives S2. `line1_*`,
`line2_*`, `line3_*` are the same list with repeats of a resonance line removed (a line is
(k1, k2, k0) divided by its greatest common divisor): `line2_action_hat` is the next-smallest
admissible action that belongs to another resonance. `S2_stored_k1`, `_k2`, `_k0`, `_order`,
`_mode` repeat the stored `s2_detail`, which takes the first strict minimum in order of
distance and so can name a multiple of the line (section 7, item 2).

### 5.4 `dev_orbits`: kappa, L, measured curves

Mode vectors v_j = a_j + i b_j: eigenvector of M = R(-theta) Phi(T) whose eigenvalue is nearest to
exp(2 pi i omega_j), normalised to Omega(a_j, b_j) = sigma_j / 2,
Omega(a, b) = sum_i m_i (a_q,i . b_v,i - a_v,i . b_q,i) = a^T Jhat b. Phi(t) is the linearised
flow from phase 0, B(phi) the frozen basis of the reduced normal space at phase phi (12 x 4,
orthonormal in the norm of the draw), c_j(phi) = B(phi)^T Jhat Phi(phi T) v_j. A displacement
d = rho B xi with a unit vector xi has |z_j|^2 = rho^2 |xi . c_j|^2. This is the definition of
`experiments/101_predictor_dev/README.md` section 3.1, and step 2 repeats that experiment's
script line by line (2,048 phases equally spaced in a stretched time, with weights).

| Column | Meaning |
|---|---|
| `kappa_1`, `kappa_2`, `kappa_exact` | phase average of \|c_1\|^2 / 4, of \|c_2\|^2 / 4, and their sum (kappa_exact of experiment 101) |
| `kappa_1_q10`, `_q50`, `_q90`; `kappa_2_q10`, ...; `kappa_tot_q10`, ... | 10 / 50 / 90 % points of \|xi . c_1\|^2, of \|xi . c_2\|^2 and of their sum, over the 2,048 phases (with their weights) and the fixed design of 512 directions |
| `kappa_exact_half_grid_rel_diff` | relative change of kappa_exact on every second phase (quadrature check) |
| `rho_S2` | sqrt(S2 U / (2 pi kappa_exact)) |
| `kappa_tot_084_draw` | kappa_tot of the stored conversion (mean over the first seed stream, all rungs): `conversion.jsonl` of the opened family and the pilot, `results/102_round3_sets/D_conversion.jsonl` for R3; empty for R2, R2b, R4 |
| `kappa_draw_full_all_rungs`, `kappa_draw_first_order_rho_le_1e-3` | mean of (\|z_1\|^2 + \|z_2\|^2) / rho^2 over the first seed stream from this experiment's per-neighbour actions: with the displacement the run started from, all rungs; and with the first-order displacement, rungs up to 1e-3 |
| `mu` | largest modulus of the eigenvalues of the reduced monodromy matrix (`label_v2.orbit_context`) |
| `L`, `L_half_horizon`, `L_share_above_10`, `L_q05` to `L_q95` | the linearised quantity of experiment 084 at the orbit's horizon, at the half horizon, the share of draws above 10 and five percentiles. Exactly: one integration of the first-order variational equations over one period on 32 equally spaced phases; 512 fresh draws from `numpy.random.default_rng([20261226, index_in_set])` (phase index, then direction uniform in the frozen normal basis at that phase); each displacement is carried back to phase 0 and moved with Phi(t_i) M^n; its first-order shape excursion is the norm of the component of S Phi w orthogonal to the tangent of the reference shape curve, S = d(r12, r13, r23) / d(state) / ell; the amplification is the largest excursion from the start of the run to N periods divided by the largest in the first period; L is the median over the 512 draws. This is `d01_linear_departure.py` of experiment 084 as re-implemented in `p01_orbit_quantities.py` of experiment 101, with M = R(-theta) Phi(T) |
| `sigma_from_monodromy_equals_stored`, `jet_tau_rel_diff_from_stored` | two per-orbit checks |
| `ladder_min`, `ladder_max`, `n_rungs`, `ladder_max_own` | smallest and largest measured rung and number of rungs (merged ladder for R3), and the largest rung of the set's own ladder |
| `n_r00` to `n_r12` | neighbours per global rung (0 where not measured) |
| `share_v2_final_r00` to `_r12`, `share_v2_half_*`, `share_off_final_*`, `share_primary_final_*` | share per global rung under label v2 at N and at the half horizon, and at N with the departure bound off and under the frozen primary label; empty where not measured. `dev_share_curves.parquet` has all three labels at both horizons |
| `rho50_<label>_<final or half>`, `rho50_code_...` | rho_50 and its censoring code for label `v2`, `off`, `primary` on the measured rungs (merged ladder for R3) |
| `rho50_<label>_final_own_ladder`, `rho50_primary_half_own_ladder`, with codes | the same on the set's own ladder; differs from the column above only for the 33 orbits of R3 with extended rungs. The frozen tables are compared with these |
| `y_share_<label>`, `Y_<label>` | share at rho = 1e-4 at N, and 1 when it is at least 0.9 |
| `ratio_rho50_v2_over_rho_S2` | `rho50_v2_final` / `rho_S2` where the code is 0, else empty |
| `turns_slow_angle`, `turns_fast_angle` | omega_1 x N and omega_2 x N |

**How the rungs of R3 and of the extended-ladder pilot are merged.** R3 measured 48 orbits on
rungs 0 to 8 with 16 neighbours each (stream tag `iso`). Experiment 102 measured the 33 orbits
whose radius lay above that ladder on rungs 9 to 12 (0.178, 0.3, 0.56, 1.0; 16 neighbours each;
stream tag `isoD`, same base seed, ladder indices 9 to 12, so no draw repeats). The share curve
of an orbit is the union of its measured rungs; no rung is measured twice. The 15 other orbits
have rungs 0 to 8 only, and their rho_50 lies inside those. The step from rung 8 to rung 9 is a
quarter decade; every other step is a half decade.

### 5.5 `dev_neighbours`

| Column | Meaning |
|---|---|
| `set`, `orbit_id`, `neighbour_id` | the orbit and the stored id of the run |
| `run_source` | `main`: the set's own `neighbours.jsonl`. `R3_extended_ladder`: `D_pilot_neighbours.jsonl`. `071_long`, `071_long_y1`: the pilot's own neighbours at rho = 1e-4 followed for 8,000 periods. `071_recompute`: the re-measurement of 5 pilot orbits at rho = 1e-4 and 1e-3 |
| `in_share_curve` | true for `main` and `R3_extended_ladder`: the rows behind the share curves |
| `stream_tag`, `base_seed` | seed stream: `iso` (20261224), `isox` (20261225: the 32 extra neighbours at 1e-4 of the opened family), `isoD` (20261224), `long`, `longy1` (20261224: the same draws as the pilot's `iso` rows), `R` and `C` (71000001), `P` (20261224: the pilot's draws k = 0 to 3 again) |
| `reference_state` | `prep` (the stored reference state), or for tag `C` the catalogue state, which was not recomputed here |
| `rho`, `rho_index_own`, `rung`, `k`, `phase` | distance, index in the run's own ladder, global rung, draw index, phase of the base point (fraction of the period) |
| `I1_hat`, `I2_hat` | scale-free signed mode actions 2 pi sigma_j \|z_j\|^2 / U of the first-order displacement d_lin = rho B(phi) xi, the draw before the sampler's level-set correction: z_j = d_lin^T Jhat Phi(phi T) v_j, i.e. rho xi . c_j(phi). Same normalisation as S2. The sign is sigma_j |
| `I1_hat_full`, `I2_hat_full` | the same with the displacement d = x - x_b that the run started from. d differs from d_lin at second order in rho (`level_shift` is \|d - d_lin\| / rho) and is not tangent to the level set, so this version also depends on the components of v_j along the flow and the rotation |
| `norm`, `level_shift` | stored norm of the displacement and stored size of the level-set correction |
| `status`, `t_end` | stored status of the integration (`completed`, `escape`, `close`, `steplimit`) and its end, in periods |
| `n_final`, `n_half` | the two horizons of the row (8,000 and 4,000 for the `071_long` rows) |
| `alive_<h>`, `megno_<h>`, `excursion_<h>`, `energy_err_<h>`, `drift_<h>` | stored indicators at `<h>` = `final` or `half`; empty when the neighbour did not reach the horizon |
| `excursion_first_period`, `r_min_over_dmin`, `r_max_over_rmax` | stored |
| `lin_excursion_final`, `lin_excursion_half`, `lin_excursion_source` | linear excursion over N and over the half horizon; taken from `results/100_label_repair/linear_obs_all.npz` for `main` rows, computed here with `label_v2.linear_excursion` for the other sources |
| `base_label_<h>` | `regular`, `chaotic`, `unreliable`, `escape`, `close`, `steplimit`, `fail` (`label_v2.base_label`) |
| `label_v2_<h>`, `regnear_v2_<h>` | `label_v2.label` (`regular_near`, `regular_not_near`, or the base label) and whether it is `regular_near`; empty for the regular rows of tag `C` |
| `regular_off_<h>`, `regular_primary_<h>` | `rfi.neighbourhood.classify` equal to "regular" with the departure bound off and with the bound 10 |

### 5.6 `jets/<set>.npz` and `dev_nf_terms.parquet`

No stage file stores the jets. Step 1 runs `rfi.normal_form.analyse(state, masses, T, theta,
res_tol=0, err_tol=inf, keep_jet=True)` on the reference state of `prep.jsonl` (field `work`), with
the default tolerances (1e-15, 1e-18) and order 8, the values every stored twist was computed
with. The recomputed tau, omega and sigma equal the stored ones bit for bit (section 7).

Arrays of `jets/<set>.npz` (first axis: orbit, in the order of `orbit_id`):

| Array | Shape per orbit | Object |
|---|---|---|
| `P1`, `P2`, `P3` | 4x4, 4x4x4, 4x4x4x4 | Taylor tensors of the reduced return map, P(s) = P1 s + P2 ss + P3 sss (`reduced_map_jet`), symmetric in the lower indices; s are the section coordinates of `rfi.normal_form.Frame` |
| `JS`, `x0`, `W`, `N` | 4x4, 8, 8x4, 8x2 | symplectic form of the chart (the standard matrix), base point in the reduced canonical coordinates (Q1, Q2, P1, P2), and the frame: x - x0 = W s + N c(s) |
| `V`, `lam` | 4x4 complex, 4 complex | eigenvector matrix (columns v1, conj v1, v2, conj v2; Omega(Re v_j, Im v_j) = sigma_j / 2 in the form JS) and the multipliers (mu_1, conj mu_1, mu_2, conj mu_2), mu_j = exp(2 pi i omega_j) |
| `B`, `C` | 4x4x4, 4x4x4x4 complex | the map in eigen-coordinates u = V^-1 s = (z_1, conj z_1, z_2, conj z_2), s = 2 Re(v_1 z_1 + v_2 z_2): u_c -> lam_c u_c + sum B[c,i,k] u_i u_k + sum C[c,i,j,k] u_i u_j u_k, symmetric tensors, sums over all index values |
| `den2`, `H2` | 4x4x4 complex | den2[c,i,k] = lam_i lam_k - lam_c; H2 = B / den2, the quadratic coefficients of the normalising transformation u = w + H2 ww (the code removes every quadratic term, resonant or not) |
| `R`, `den3` | 4x4x4x4 complex | R = C + 2 sym(B . H2): the cubic coefficients of the map after the quadratic step; den3[c,i,j,k] = lam_i lam_j lam_k - lam_c |
| `d` | 2x2 complex | resonant coefficients, z_j -> mu_j z_j (1 + sum_l d_jl \|z_l\|^2); tau_jl = sigma_l Im d_jl / (4 pi^2), symmetrised |
| `omega`, `sigma`, `tau`, `action_unit`, `period`, `relative_rotation`, `energy`, `cond_V` | | as recomputed |

`B`, `C`, `den2`, `H2`, `R` are the local variables of the same names of
`rfi.normal_form.birkhoff`, computed again from the kept jet with the same lines. Normalisation:
the section chart is symplectic for the standard form in the physical units of the reduced
coordinates (G = 1); the signed action is I_j = 2 pi sigma_j |z_j|^2; divide by U for the
scale-free action of S2.

`dev_nf_terms.parquet` lists every monomial: `degree` 2 or 3, `component` c (0: z_1, 1: conj
z_1, 2: z_2, 3: conj z_2), indices `i1 <= i2 (<= i3)` (`i3` = -1 at degree 2), `multiplicity`
(number of distinct index orders). Its resonance vector (`k1_raw`, `k2_raw`) is +e_m for each
index z_m, -e_m for each conj z_m, minus e_m when the component is z_m and plus e_m when it is
conj z_m, so that lam^index / lam_c = exp(2 pi i k . omega); (`k1`, `k2`) is the same with the
first non-zero component positive (`k_sign_flipped`), `order` = |k1| + |k2|. `coef_*` is
multiplicity x B at degree 2 and multiplicity x R at degree 3 (the coefficient of the monomial in
the map; at degree 3 after the quadratic step); `coef_map_*` is multiplicity x C at degree 3 (the
raw map); `divisor_*` is lam^index - lam_c, of modulus 2 |sin(pi k . omega)| (to 2.5e-8 with the stored
omega); `h_*` is
`coef` / `divisor`, the coefficient of the normalising transformation (empty for the 8 resonant
terms of order 0). Per orbit: 20 quadratic monomials of order 1 and 20 of order 3; 8 cubic of
order 0, 44 of order 2 and 28 of order 4. For a resonance of order 3 the resonant monomials are
the rows with `degree` = 2 and that (`k1`, `k2`); for order 4, `degree` = 3. The largest `h_abs`
at degree 2 equals the stored `h2_max`, and at degree 3 (order above 0) the stored `h3_max`.

## 6. Tables (descriptive; `checks.json` and the output files)

Sets and counts (`checks.json`, keys `counts_per_set`, `neighbour_rows_by_set_and_source`):

| Set | Run folder | Orbits | Horizon N | Rungs | Neighbours per rung | Rows `main` | Other rows |
|---|---|---|---|---|---|---|---|
| `opened` | `results/080_lockbox/liliao_large__nonhier135445/` | 141 | 2,000 | 0 to 8 | 32 (64 at 1e-4) | 45,120 | |
| `R2` | `results/090_replication/R2/` | 40 records, 25 orbits | 100 (32), 125 (3), 143 (2), 216, 382, 1,000 | 0 to 8 | 16 | 5,760 | |
| `R2b` | `results/090_replication/R2b/` | 101 | 300 (99), 382, 1,000 | 0 to 8 | 16 | 14,544 | |
| `R3` | `results/090_replication/R3/` | 48 | 2,000 | 0 to 8; 9 to 12 for 33 orbits | 16 | 6,912 | 2,112 `R3_extended_ladder` |
| `R4` | `results/090_replication/R4/` | 48 | 2,000 | 0 to 8 | 16 | 6,912 | |
| `pilot1` | `results/070_regular_pilot/liliao_large__roadmap_case1/` | 31 | 2,000 | 2 to 6 | 32 | 4,960 | 32 `071_long_y1`, 200 `071_recompute` |
| `pilot2` | `results/070_regular_pilot/liliao_large__roadmap_case2/` | 32 | 2,000 | 2 to 6 | 32 | 5,120 | 416 `071_long`, 96 `071_long_y1`, 800 `071_recompute` |
| all | | 441 rows, 416 distinct ids | | | | 89,328 | 3,656 |

Left out: the pilot orbit of `pilot1` with verdict "undecided", the 40 linearly unstable orbits
of `pilot2` and the 276 linearly unstable sampled orbits of the opened family; with them 32 rows
of `long_neighbours.jsonl` and 1,000 rows of `recompute_neighbours.jsonl` of experiment 071.

Censoring of rho_50 at the final horizon, orbits below / inside / above the measured rungs
(`dev_orbits`, columns `rho50_code_*`):

| Set | label v2 | departure bound off | frozen primary | v2 at the half horizon | orbits whose rho_50 differs between v2 and bound off |
|---|---|---|---|---|---|
| `opened` | 4 / 137 / 0 | 4 / 137 / 0 | 28 / 113 / 0 | 4 / 137 / 0 | 0 |
| `R2` | 0 / 40 / 0 | 0 / 40 / 0 | 3 / 37 / 0 | 0 / 40 / 0 | 1 |
| `R2b` | 6 / 95 / 0 | 6 / 95 / 0 | 8 / 93 / 0 | 3 / 98 / 0 | 3 |
| `R3` (merged ladder) | 0 / 48 / 0 | 0 / 48 / 0 | 0 / 48 / 0 | 0 / 48 / 0 | 0 |
| `R4` | 0 / 48 / 0 | 0 / 48 / 0 | 0 / 48 / 0 | 0 / 48 / 0 | 2 |
| `pilot1` | 0 / 0 / 31 | 0 / 0 / 31 | 0 / 0 / 31 | 0 / 0 / 31 | 0 |
| `pilot2` | 1 / 29 / 2 | 1 / 29 / 2 | 2 / 28 / 2 | 1 / 28 / 3 | 3 |

On R3's own ladder 33 of the 48 orbits have code +1 under each label.

Orbits with Y = 1 (v2 / bound off / primary; `checks.json`, key `Y_counts_by_set`): opened
115 / 115 / 78; R2 32 / 32 / 17; R2b 51 / 51 / 32; R3 48 / 48 / 48; R4 47 / 48 / 48; pilot1
31 / 31 / 31; pilot2 26 / 26 / 24. These equal the counts of
`experiments/100_label_repair/README.md` sections 5.1 and 5.2.

Medians per set (`dev_orbits`):

| Set | T | S2 | kappa_exact | rho_S2 | rho50_v2_final | L | omega_1 x N | orbits with omega_1 x N below 20 |
|---|---|---|---|---|---|---|---|---|
| `opened` | 7.52 | 8.6e-6 | 24.0 | 9.9e-4 | 1.3e-3 | 4.19 | 318 | 7 |
| `R2` | 164 | 7.4e-8 | 119 | 1.8e-4 | 1.2e-3 | 6.03 | 3.2 | 34 |
| `R2b` | 333 | 2.7e-9 | 161 | 3.6e-5 | 4.3e-4 | 5.58 | 9.9 | 63 |
| `R3` | 7.10 | 3.3e-3 | 1.56 | 0.059 | 0.133 | 1.12 | 21.0 | 22 |
| `R4` | 4.51 | 2.8e-5 | 92.9 | 2.4e-3 | 2.5e-3 | 1.65 | 35.3 | 6 |
| `pilot1` | 7.27 | 2.4e-3 | 1.53 | 0.048 | 0.03 (all censored above) | 1.09 | 14.4 | 19 |
| `pilot2` | 4.81 | 1.4e-5 | 87.7 | 1.8e-3 | 2.0e-3 | 1.72 | 10.5 | 19 |

Lowest order of the resonance that gives S2 (`adm1_order`; `checks.json`, key `S2_ties`), orbits
with order 1 / 2 / 3 / 4: opened 13 / 20 / 66 / 42; R2 17 / 1 / 11 / 11; R2b 34 / 3 / 27 / 37;
R3 26 / 0 / 0 / 22; R4 0 / 0 / 2 / 46; pilot1 21 / 0 / 0 / 10; pilot2 12 / 0 / 1 / 19.

Krein signs (sigma_1, sigma_2), orbits: opened (-1, +1) 94 and (-1, -1) 47; R2 26, 9, and (+1, -1)
4, (+1, +1) 1; R2b 59, 31, 8, 3 in the same order; R3, R4, pilot1, pilot2 all (-1, -1).

## 7. Checks (`results/104_dev_master/checks.json`)

1. **S2 from the stored tau, omega, sigma, U equals the stored S2**: 441 of 441 orbits, largest
   relative difference 0 (key `S2_recomputed_vs_stored`). S3 from the stored h2, h3: largest
   relative difference 0; S4 = min(S2, S3) for every orbit.
2. **Ties in S2.** For 147 of 441 orbits more than one admissible pair gives S2 to 1e-9 (24
   orbits with 2 pairs, 123 with 4), because k, 2k, 3k, 4k of one line give the same action. For
   23 orbits the stored `s2_detail` names (3, 0) = 0 (order 3) where the lowest order on the
   same line is (1, 0) = 0 (order 1): 1 in the opened family, 4 in R2, 7 in R2b, 7 in R3, 2 in
   pilot1, 2 in pilot2 (key `S2_ties`; the pair of `adm1_*` equals the stored one for the other
   418). A count of orbits by "order of the resonance that gives S2" made from `s2_detail`, or
   from a loop that keeps the first strict minimum, is off by these orbits.
3. **rho_50 under the frozen primary label equals the frozen tables**, on each set's own ladder
   (key `rho50_vs_frozen_tables_own_ladder`): opened family 141 orbits, largest relative
   difference 0, 0 codes differ, shares equal on all nine rungs
   (`results/080_lockbox/liliao_large__nonhier135445/analysis/orbit_table.csv`); R2 (40), R2b
   (101), R3 (48), R4 (48): primary at N, departure bound off at N and primary at the half
   horizon all with largest relative difference 0 and 0 codes that differ
   (`results/090_replication/analysis_amendment3/orbit_table_R*.csv`). Against the development
   table of experiment 101 (opened, R2b, R4, pilot1, pilot2): 0.
4. **Label v2 against experiment 100** (`label_v2_outcomes.csv`): Y differs for 0 of 441 orbits;
   shares equal to the 3 decimals of that file. Linear excursions computed here for two
   neighbours per orbit equal the stored ones of experiment 100: 1,760 values, largest relative
   difference 0. Same construction and same frozen functions, so this checks the bookkeeping.
5. **Neighbours drawn again**: 92,504 rows; phase, norm and level shift equal the stored values
   for every one (0 differences each). The 480 rows of tag `C` were not drawn again.
6. **Twist recomputed with the jets kept**: tau, omega, sigma, h2, h3 equal the stored values for
   441 of 441 (largest difference 0); d rebuilt from the stored tensor `R` equals the code's d
   (0); the largest `h_abs` of `dev_nf_terms` equals the stored h2 (0) and h3 (4.4e-16). The
   same code on the same input: this shows the jets belong to the stored twist, not that the
   twist is right.
7. **kappa_exact, kappa_1, the median kappa and L against experiment 101**: 353 orbits (opened,
   R2b, R4, pilot1, pilot2), largest relative difference 4.4e-16. **L against experiment 084**:
   141 orbits, 0. For the 88 orbits of R2 and R3 no stored value of kappa_exact or L exists to
   compare with.
8. **Quadrature of kappa_exact** (change on every second phase, largest per set): opened 9.1e-6,
   R2 8.6e-5, R2b 0.013, R3 1.2e-11, R4 3.0e-9, pilot1 1.2e-11, pilot2 2.7e-9.
9. **Total action per neighbour against the stored conversion** (frozen stage `conversion`,
   which uses the mode vectors of the normal-form code; opened family, pilot, R3; key
   `total_action_of_step_2_over_stored_conversion_by_rung`): the median ratio per rung lies
   between 0.9997 and 1.015 at every rung up to 1e-2, for both versions. The largest deviation
   of a single neighbour grows with rho. Full displacement: opened family a factor 1.013 at
   1e-5, 1.33 at 1e-3, 32 at 1e-2; pilot2 1.12 at 1e-4, 2.6 at 1e-3, 777 at 3e-3; R3 1.004 at
   1e-3, 1.6 at 1e-1. First-order displacement: opened family 1.013, 1.34, 48; pilot2 1.011,
   1.05, 1.18; R3 1.007, 2.5 at the same rungs.
10. U equals T x |H| to 4.2e-13. Sigma from the monodromy eigenvectors equals the stored sigma
    for 441 of 441. mu differs from the value stored by experiment 100 by at most 8.7e-7 (that
    value is taken at the neighbours' base points); the span P* is the horizon either way.

## 8. Limits

- Development phase. The tables hold no orbit that was not measured before; nothing in them can
  count as a test.
- **Rows are not independent orbits.** R2 is 40 records of 25 orbits, all 25 also in R2b; 97 of
  the 101 orbits of R2b belong to one family (`REPORT.md` section 5); the orbits of the opened
  family, R3, R4 and the pilot lie on mass grids.
- **Tag `C` of experiment 071** (480 rows: the catalogue state as reference orbit) has no mode
  actions and no linear excursion; label v2 is empty for its 417 regular rows at N and 415 at the
  half horizon. The 40 rows of tag `P` copy the linear excursion of the `main` row of the same
  draw.
- **Mode actions are first order.** `I1_hat`, `I2_hat` ignore the sampler's level-set
  correction. The stored `level_shift` reaches 1.14 in the opened family, 0.55 in R4 and 0.24 in
  R2 and R2b (at the largest rungs); there a first-order action says little, and the `_full`
  version depends on a choice of mode vectors (check 9).
- **kappa of R2b** is converged to about 1 % only (check 8).
- **Linear excursions of `main` rows are those stored by experiment 100**; two per orbit were
  recomputed.
- **R3 with extended rungs.** Rungs 9 to 12 exist for 33 of 48 orbits, with 16 neighbours per
  rung; a radius read between rung 8 and rung 9 rests on two shares of 16 neighbours a quarter
  decade apart.
- **The pilot's ladder** starts at 1e-4 and ends at 1e-2: all 31 orbits of `pilot1` are censored
  above, and "below the ladder" means below 1e-4 there.
- **Jets are of order 3.** They give the resonant monomials of orders 3 (quadratic) and 4 (cubic
  after the quadratic step). The code removes every quadratic term, also a nearly resonant one,
  so `R` and `d` contain the small divisors of order 3 through `H2`. Nothing of order 5 or
  higher is available. The jets depend on where along the orbit the section is placed (the
  stored reference state); tau, omega and sigma do not.
- Planar orbits, double precision, no interval arithmetic. The error estimates are the code's
  own (`tau_err_rel` at most 9.7e-4, `cond_V` up to 6.0e4, both largest in R2b).
- The 8,000-period rows and the re-measurement rows of experiment 071 are not part of any share
  curve here.
- No figure was made.

## 9. Files

| File | Content |
|---|---|
| `m_lib.py` | paths, sets, global rungs, list of resonance vectors, rho_50 reader, admissible actions; refuses to run with `RFI_UNSEAL_LOCKBOX` set |
| `m01_twist_jets.py` | step 1: jets and normal-form tensors |
| `m02_linear.py` | step 2: mode vectors, kappa, L, mu, per-neighbour actions, linear excursions |
| `m03_build.py` | step 3: tables, jets per set, checks |
| `results/104_dev_master/dev_orbits.parquet`, `.csv` | section 5.1 to 5.4 |
| `results/104_dev_master/dev_neighbours.parquet` | section 5.5 |
| `results/104_dev_master/dev_share_curves.parquet`, `dev_resonances.parquet` | long forms |
| `results/104_dev_master/dev_nf_terms.parquet`, `jets/<set>.npz` | section 5.6 |
| `results/104_dev_master/checks.json` | section 7 |
| `results/104_dev_master/parts/` | per-orbit outputs of steps 1 and 2 (input of step 3) |
| `results/104_dev_master/m0*_console.log` | run logs |
