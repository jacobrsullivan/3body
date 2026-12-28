# Experiment 137: interface of the round-4 test pipeline

*Written 27 December 2026 by an AI research agent (task label `interface`) for the coordinator. DEVELOPMENT PHASE of round 4. This file is not the protocol and not a result. It fixes names, files and columns so that the agents `stages` and `analysis` can build the two halves without meeting. Not reviewed. Paths are relative to the campaign folder.*

**Which text holds.** The registered `PREPILOT_LOCK_ROUND4.md` (SHA-256 `dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5`, registered by `LOGBOOK.md` entry 29; it carries the decisions of entries 27 and 28), with `LOGBOOK.md` entries 29 to 33, then `notes/19_round4_design.md`, then this file. Sections 10, 11 and 12 of this file hold where they differ from sections 1 to 9, and a later one of the three holds over an earlier one. Bars, rules and fixed sentences are those of the lock, letter for letter; this file repeats none of them and points to lock sections (L5 = lock section 5, with the design's sub-numbers, e.g. L5-4.8). Where this file and the lock differ, the lock holds and the difference is a fault to report. **What to read:** `stages` sections 1 to 5, 7, 8; `analysis` sections 1, 2, 4, 5.1, 5.2, 5.5, 5.6, 6; both section 9. The design names the folder `140_round4_test`; the task that ordered this file names `137_round4_test`, and 137 is used.

## 1. Modules and ownership

| File (all under `experiments/137_round4_test/`) | Owner | Content |
|---|---|---|
| `INTERFACE.md`, `config_round4.json`, `config_rehearsal.json` | `interface` | this contract; every number the code reads |
| `r4_lib.py` | `stages` | guards, checksums, seal, anchor, chain, config and `effective_plan`, ladders, stage logs |
| `r4_workers.py` | `stages` | label, preparation, K and m, library call, neighbour worker, long-run worker |
| `r4_run.py` | `stages` | command line and every run stage |
| `r4_tables.py` | `stages` | `orbit_table.csv`, `share_curves.csv`, horizon tables |
| `test_r4_stages.py` | `stages` | tests on development stand-ins and made-up records |
| `r4_stats.py` | `analysis` | pure functions, one per statistic; no file access, no clock, generators handed in |
| `r4_sentences.py` | `analysis` | the fixed sentences of L4.3, L5, L6, L7, L10 as templates, and slot filling |
| `r4_analyse.py` | `analysis` | analysis of one set |
| `r4_conclude.py` | `analysis` | patterns, mark, combination, named rule, horizon part |
| `test_r4_analysis.py` | `analysis` | tests on made-up tables (every row of the word and pattern tables) and on the round-3 record |

- **No import across the halves.** `stages` imports nothing from the four analysis modules; `analysis` imports nothing from `r4_lib`, `r4_workers`, `r4_run`, `r4_tables`. Both may import frozen code read-only (`rfi.neighbourhood.regular_radius`, `label_v2`). The analysis checks the seal with its own code from the recipe of section 4.
- **The only call across:** `r4_run.py --stage analyse` runs `<python> -B r4_analyse.py --config C --set S --anchor A`; `--stage conclude` runs `<python> -B r4_conclude.py --config C --anchor A`. Exit code 0 and a last line `set S: form R: <word>; form V: <word>` (or `conclusion: ...`) mean done. In a rehearsal `--anchor` is the checksum of the rehearsal anchor.
- No README is assigned by the task; each agent reports in its return.
- Config edits: only `interface` edits the two config files. An agent that needs a key asks for it in its return and reads it with a default that refuses in a test run.

## 2. Phases, roots, guards (in `r4_lib.py`; the analysis repeats guard 1 and 4)

| | Test run | Rehearsal |
|---|---|---|
| Config; `phase` | `config_round4.json`; `test` | `config_rehearsal.json`; `development_rehearsal` |
| Output root | `results/137_round4_test/test_run/<set>/` | `results/137_round4_test/rehearsal_dev/<stand-in>/` |
| Set names | `K`, `U4`, `N2`, `N3`, `N1` | `Kdev`, `U4dev`, `N2dev`, `N3dev`, `N1dev`; key `plays` names the set whose rules apply |

1. **Freeze guard.** With phase `test` every stage refuses unless `ROUND4_FREEZE_MANIFEST.txt` exists, lists every file of `r4_lib.FREEZE_FILES` (proposed by `stages`; the coordinator fixes the list at the freeze) with its present SHA-256, equals `--manifest-sha256`, and that SHA-256 stands in the text of `LOGBOOK.md`.
2. **Blind guard, whatever the config says.** No list under `results/131_round4_families/` is opened, nothing is computed for an id beginning `r4n1`, `r4n2`, `r4n3`, `r4k`, `r4u4`, and no file under `results/133_round4_pilot/pilot/` is opened, unless guard 1 holds. With guard 1, the only pilot file read is the ladder file of the config, checked against its SHA-256, and of it only `families[i].family` and `families[i].ladder`.
3. **Rehearsal guard.** With phase `development_rehearsal`: only lists with `source = development_stand_in` whose `source_run` lies under `results/110_round3_test/test_run/`; the output root must be the rehearsal root; every JSON written carries `"what_this_is": "rehearsal on development orbits"` and every Markdown file begins with that line; `reuse` and `hierarchy.stand_in` are accepted only here.
4. `RFI_UNSEAL_LOCKBOX` set: every module stops. Nothing under a `sealed/` folder is opened; no catalogue is loaded.
5. A folder started under one config, manifest or anchor refuses another (`config_used.json`, as round 3).

## 3. Stages

Command: `.env/bin/python -B experiments/137_round4_test/r4_run.py --config C --stage <stage> [--set S] [--workers n] [--manifest-sha256 M] [--anchor A]`. Sets are taken in the order `order_of_sets` (K, U4, N2, N3, N1; another order changes no result). Starts, ends, resumes and the limit of three starts that end with jobs in error are those of `PROTOCOL_ROUND3.md` 8.4; the job stages are `neighbours`, `recheck`, `long`, `recheck_long`.

| # | Stage | Per | What it does | May read | Writes |
|---|---|---|---|---|---|
| 0 | `standins` | set; rehearsal only | builds the stand-in list (section 8) | the named round-3 run folder | `_lists/<set>_records.json` |
| 1a | `predict` | set | walk in pools in draw order over the candidates block; for served records: labeller A, frozen preparation, closure after it, N2 hierarchy flag, scope, K and m, `r4_rule.predict` (seed 1 and seed 2), level shifts, strata; quotas and search limits of `effective_plan` | list through `r4f_lists.served_checked`; frozen config; rule library; ladder | `labels.jsonl`, `prep.jsonl`, `predict.jsonl`, `selection.json`, `second_input.jsonl` |
| 1b | `second_code` | set | `r4second.py` as a separate process (command in the config), text's directions | `second_input.jsonl` | `second_code.csv`, `second_code.log` |
| 1c | `seal` | set | assembles `predictions.csv`; writes the seal (section 4); a later start compares and never replaces | files of 1a, 1b | `predictions.csv`, `predictions.sha256` |
| 1d | `anchor` | run | after 1c of every set that is run | every `predictions.sha256` | `seals_anchor.json` |
| | | | **The coordinator logs the seals and the checksum of the anchor. Every later stage needs `--anchor`.** | | |
| 2 | `neighbours` | set | 32 per rung, 2,000 periods (read at 1,000 and 2,000), frozen worker plus linear excursion | sealed files, `prep.jsonl` | `neighbours.jsonl`, `timing.csv` |
| 3 | `recheck` | set | every k that is a multiple of 8, tolerance 1e-15 | as 2 | `recheck_tol.jsonl` |
| 4 | `tables` | set | shares, rho_50 | 2, 3, sealed files | `orbit_table.csv`, `share_curves.csv`, `tables_meta.json` |
| 5 | `horizon_plan` | N1, N2, N3 | rung plan of L7 for the horizon list (earliest deciding orbits in selection order) | 4 | `horizon_plan.json` |
| 6 | `cost` | run | second decision point of L10 (PL-48), after stages 2 to 4 of every set that is run and stage 5 of N1, N2, N3, and before any long run | `timing.csv`, plans | `cost_after_main.json` |
| 7 | `long` | N1, N2, N3 | one run per planned neighbour to 32,000 periods (N1: 8,000), read at each doubling | 5, 6, `prep.jsonl` | `neighbours_long.jsonl` |
| 8 | `recheck_long` | N1, N2, N3 | k multiple of 8 of the long runs, tolerance 1e-15 | as 7 | `recheck_long.jsonl` |
| 9 | `horizon_tables` | N1, N2, N3 | per-orbit and per-neighbour horizon tables | 2, 7, 8, plan | `horizon_table.csv`, `horizon_neighbours.csv`, `share_curves_long.csv` |
| 10 | `analyse` | set | section 6; after stage 4 of the set, which waits until stages 2 and 3 are over as round 3 defines it; the horizon stages need not have ended, since no horizon outcome enters a set verdict | 4, sealed files, config | `analysis/` |
| 11 | `conclude` | run, once | section 6 | every `analysis/*.json`, stage 9 files, `cost_after_main.json` | `r4_conclusion.json`, `.md` |

- **Never read:** stages 1a to 1d read no neighbour record of any set. Stages 2 to 9 read no analysis output. The analysis reads no `*.jsonl` record file; it reads tables, sealed files, `selection.json`, `tables_meta.json`, the plan and cost files and the config. No stage reads a pilot outcome (guard 2).
- **Every job stage** appends to `<root>/chain.jsonl` the SHA-256 of its record file when it ends, and the coordinator logs it.
- **A set that is not run** (N1 when `sets.N1.gate.met` is false; U4 under cut 2) gets `<set>/not_run.json` and no other file; every stage of it ends with exit code 0 and the anchor lists it.

**Where the cuts enter.** (a) Before the freeze: the one key `cost_rule.cuts_applied_before_the_freeze`, a list of `{"cut": i, "projected_cpu_hours": h}` in the registered order. `r4_lib.effective_plan(cfg)` derives from it, and from nothing else, the deciding quotas (64 or 48), the limit of condition 1 (40 or 30), the horizon lists (N1: 8 or none; N2, N3: 24 or 16) and whether U4 is run; no other key is edited for a cut. `effective_plan` is written into `selection.json`. (b) After the main runs: stage `cost` writes `cost_after_main.json`; cut 1 there means stage 7 of N1 runs nothing, cut 3 means stages 7 to 9 of N2 and N3 take the plan rows with `rank` below 16. The plan file is not rewritten. (c) The gate of N1: `sets.N1.gate`, entered by the coordinator before the freeze.

## 4. The seal of a set, the anchor

`predictions.sha256` holds nine lines `<SHA-256><two spaces><name>` in this order, then comment lines beginning `#` (the seal; time; set):

| # | Name | SHA-256 of |
|---|---|---|
| 1 | `predictions.csv` | the file bytes |
| 2 | `selection.json` | the file bytes (it holds the selection, the effective plan and the ladder) |
| 3 | `prediction_inputs_of_selected_orbits` | the digest below |
| 4 | `second_input.jsonl` | the file bytes |
| 5 | `second_code.csv` | the file bytes (written with `--no-timing`) |
| 6 | `ladder` | the bytes of `json.dumps({"set": S, "rho_ladder": [...], "n_neighbours": 32, "n_periods": 2000, "mid": 1000}, sort_keys=True) + "\n"` |
| 7 | `experiments/132_round4_rule/r4_rule.py` | the file bytes |
| 8 | `experiments/136_round4_second_code/code/r4second.py` | the file bytes |
| 9 | `experiments/132_round4_rule/RULE_TEXT_ROUND4.md` | the file bytes |

- **Digest of line 3** (entry 26, decision 9). For each selected orbit, in selection order, one line `json.dumps(obj, sort_keys=True) + "\n"`, UTF-8, with `obj = {"id": id, "orb": <field orb of its prep.jsonl row without the key cpu_per_period>, "twist": {"status": .., "omega": .., "sigma": .., "tau": .., "action_unit": ..} (the entries present in the row; for a twist that was not attempted, the status alone), "K": K or null, "m": [m_1, m_2] or null, "mu": mu}`. K, m and mu are those of `predict.jsonl`, the values handed to the two codes and to the neighbour worker. The SHA-256 of the concatenated lines is the digest. Python's `json.dumps` writes a float with the shortest text that reads back to the same double.
- **The seal** is the SHA-256 of the nine lines as text (`"".join(f"{sha}  {name}\n")`). Stage 1c prints it.
- **Checked** before every stage from 2 on, before the tables and by the analysis: lines 1, 2, 4 to 9 against the files, line 3 against `prep.jsonl` and `predict.jsonl`, and in a test run lines 7 to 9 against the manifest. The checksums of lines 7 to 9 are not in the config: a test run takes them from the manifest, which must list the three files, and a rehearsal computes them. (This sentence said "rule amendment 1 is not closed" before; the amendment was made in build run 1c, `LOGBOOK.md` entry 28. Corrected by the task `sentence-fix`.)
- **`seals_anchor.json`** (in the root): `{"manifest_sha256", "config_sha256", "seals": {set: seal}, "sets_not_run": {set: why}, "written"}`. Written once. `--anchor` is its SHA-256; a stage refuses unless the file has it and, in a test run, unless it stands in `LOGBOOK.md`.
- Covered by the seal, by line: every input of the prediction and of the neighbour runs (3); every predicted value of the five evaluations' sources, library seed 1 and seed 2 (1) and second code (1, 5); the selection (2); the ladder (2, 6); the three rule files (7 to 9).

## 5. File formats

CSV: header line, `,` separator, numbers as `%.17g` (round 3 wrote `predictions.csv` with `%.15g`), empty cell = no value, flags 0 or 1. JSONL: one object per line. Extra columns or keys may be added at the end; the other half reads only what is named here. Examples use development ids and made-up numbers.

### 5.1 `predictions.csv` (one row per selected orbit, in selection order)

| Block | Columns |
|---|---|
| identity | `set`, `orbit_id`, `draw_index` (0-based place in the candidates block), `selection_index`, `group`, `role`, `deciding`, `n_periods`, `mid`, `horizon_list`, `horizon_rank`, `n_periods_long` |
| closure, label | `closed_by_preparation`, `closure_generated`, `closure_used`, `refine_accepted`, `verdict`, `linearly_stable`, `margin_state_used`, `mu`, `twist_status` |
| scope | `in_scope`, `out_of_scope_only_turns`, `scope_linearly_stable`, `scope_twist_ok`, `scope_off_line`, `scope_angle_margin`, `scope_turns`, `angle_distance_min`, `turns_min`, `turns_band` |
| record | `m1`, `m2`, `m3`, `T`, `relative_rotation`, `steps_per_period` |
| inputs | `omega_1`, `omega_2`, `sigma_1`, `sigma_2`, `tau_11`, `tau_12`, `tau_21`, `tau_22`, `action_unit`, `K`, `m_1`, `m_2`, `km_agree`, `K_A`, `K_B`, `K_C` |
| library, seed 1 | `prediction_kind`, `abstain_reason`, `P_R`, `P_V`, `rho_geo`, `rho_res`, `E_perp`, `cap`, `rho_S2`, `cap_binds_R`, `cap_binds_V`, `rho_geo_infinite`, `rho_res_infinite`, `definite_carrier_R`, `carrier_R`, `carrier_R_order`, `carrier_R_class`, `carrier_V`, `carrier_V_order`, `carrier_V_class`, `ill_conditioned_R`, `ill_conditioned_V`, `conditioning_factor_R`, `conditioning_factor_V`, `on_a_line`, `kappa_exact`, `eig_miss`, `sigma_equals_stored`, `turning_points`, `turning_points_reported_apart`, `library`, `library_sha256` |
| library, seed 2 | `P_R_cloud2`, `P_V_cloud2`, `rho_geo_cloud2`, `rho_res_cloud2`, `E_perp_cloud2`, `cap_binds_R_cloud2`, `cap_binds_V_cloud2`, `cloud2_missing` |
| second code | `second_status`, `second_case`, `P_R_second`, `P_V_second`, `rho_geo_second`, `rho_res_second`, `E_perp_second`, `second_rel_diff`, `second_beyond_T_text`, `second_only_one_code`, `second_version`, `second_sha256` |
| flags, strata | `large_displacement_R`, `large_displacement_V`, `level_shift_median_R`, `level_shift_median_V`, `level_shift_rung_R`, `level_shift_rung_V`, `krein_signs` |
| family | N1: `mu_in`, `mu_out`, `c`, `c_band`. N2: `m_in`, `m_out`, `eps_in`, `eps_sign`, `abs_eps_band`, `closest_pair`, `hierarchical`, `h_min_outer_over_inner`, `near_threshold`, `light_pair_turns_in_rotating_frame`. N3: `resonance`, `m_in`, `m_out`, `eps_in`, `sign_out`, `side`. K: `beta`, `q`, `e`, `beta_band`. U4: `q_in`, `q_out`, `X`, `X_band` |

- `group` (from the orbit alone): `in_scope`, `short_horizon`, `out_of_scope_other`, `linearly_unstable`, `undecided`, `not_closed`, `not_built`, `prep_failed`, `predict_failed`. Only `in_scope` and `linearly_unstable` can be selected (`r4_run.role_of`); an orbit of the group `short_horizon` or `out_of_scope_other` is counted and never taken. (Corrected on 28 December 2026: this line said "Only the first four can be selected".)
- `role`, which is also the quota key: `deciding` (in scope; N2: and not hierarchical), `hierarchical_in_scope` (N2 only; measured, in no verdict), `linearly_unstable`. Column `deciding` = 1 for the first.
- `prediction_kind`: `radius`, `abstain` (both forms; reason in `abstain_reason`), `not_regular` (linearly unstable: every radius column 0, the second code is not asked, `second_status` = `not_asked`).
- A radius column holds a number, `inf` (base radii only) or is empty (no value). `cloud2_missing` = 1 when seed 1 gives a radius and seed 2 none (PL-13). `second_rel_diff` = the larger over the two forms of abs(P_second / P - 1) where both codes give a radius; `second_beyond_T_text` = 1 when it exceeds `tolerance.T_text`; `second_only_one_code` = 1 when exactly one code gives a radius.
- `large_displacement_X`, `level_shift_*_X`: L5 "Large displacement", per form, from the sampler's draws at the rung nearest P_X; no integration. `turns_band`: `20 to 40` or `more than 40` (2,000 x min(omega_j, 1 - omega_j), the smaller j). `krein_signs`: `equal` or `opposite`.
- The family columns hold the record's `given` values under the names above (`labels.given_keys` maps them); the T3 opponents read them through `sets.<S>.t3` (section 6.2). `sign_out` and `side` are +1 or -1; `resonance` is `2:1`, `3:1` or `3:2`.

Example (cut): `set=U4dev, orbit_id=hpro114-T0000, draw_index=0, selection_index=0, group=in_scope, role=deciding, deciding=1, verdict=stable, mu=1, K=1, m_1=0, m_2=0, prediction_kind=radius, P_R=0.0991, P_V=0.121, P_R_cloud2=0.0989, P_V_cloud2=0.1212, second_status=radius, P_R_second=0.09910002, P_V_second=0.12100001, second_rel_diff=2.0e-07, second_beyond_T_text=0, cap_binds_R=0, krein_signs=equal, q_in=0.536, q_out=0.207, X=7.61, X_band=7 to 9`.

### 5.2 `selection.json`

Keys of round 3 kept: `status`, `set`, `phase`, `rule`, `quota`, `search_limits`, `n_candidates`, `n_walked`, `pools`, `candidates_computed_beyond_the_stop_because_of_the_pool_size`, `n_selected`, `walked_by_group`, `quota_state`, `complete`, `exhausted`, `counted_not_measured`, `for_the_sentences`, `entries`. New: `plays`, `selected_by_role`, `effective_plan`, `ladder` (`{"rho_ladder": [...], "source", "file", "sha256"}`), `list` (file and checksums served), `horizon_list` (ids in order).

- `entries[]`, one per walked candidate in draw order: `id`, `draw_index`, `closure_state` (`closed_as_generated`, `closed_by_preparation`, `not_closed`, `not_built`), `group`, `role`, `selected`, `hierarchical`, `prep_status`, `predict_status`, `twist_status`, `km_agree`, `prediction_kind`, `abstain_reason`, `horizon_rank`.
- `for_the_sentences`: `linearly_stable_candidates_examined`, `of_them_out_of_scope`, `predict_failed_not_linearly_unstable` (the 5 % rule), `served_records_that_missed_the_closure_bound_in_stage_1`, `built_candidates_not_closed`, and for N1 `not_closed_by_band_of_c` and `not_closed_by_period` (three counts each, bands of `sets.N1.not_closed_bands`).

Example entry: `{"id": "hpro114-T0001", "draw_index": 1, "closure_state": "closed_as_generated", "group": "linearly_unstable", "role": "linearly_unstable", "selected": true, "hierarchical": null, "prep_status": "ok", "predict_status": "ok", "twist_status": "not_attempted_linearly_unstable", "km_agree": null, "prediction_kind": "not_regular", "abstain_reason": "", "horizon_rank": null}`.

### 5.3 Stage-1 record files

- `labels.jsonl`: the frozen labeller's row (round 3).
- `prep.jsonl`: the frozen preparation worker's row, unchanged (`id`, `masses`, `dim`, `refine`, `work`, `label`, `S_bin`, `S_bin_refined`, `scores`, `twist`, `cpu_twist`, `orb`, `features`, `status`, `cpu_prep`), plus `given`, `closed_by_preparation`, `closure_generated` and for N2 `hierarchy`. Example (cut): `{"id": "hpro114-T0000", "refine": {"closure_used": 1.6e-15, "meets_bound": true}, "twist": {"status": "ok", "omega": [0.133, 0.140], "sigma": [1, 1], "tau": [[-0.28, -0.30], [-0.30, -0.30]], "action_unit": 1.21}, "orb": {"masses": [..3], "state0": [..12], "period": 7.31, "relative_rotation": 0.886, "ell": 1.06, "u": 0.49}, "given": {"q_in_m3_over_m2": 0.536}, "closed_by_preparation": false, "status": "ok"}`.
- `predict.jsonl`: one row per predicted candidate: `id`, every column of 5.1 except the second-code block, the remaining keys of `r4_rule.KEYS`, `status`, `error`, `cpu_predict`.
- `second_input.jsonl`: one row per selected orbit for which the library was asked (linearly stable, twist status `ok`), in selection order, in the layout of `results/136_round4_second_code/inputs/dev_prep.jsonl`: `{"id", "orb": {"masses", "state0", "period", "relative_rotation", "ell", "u"}, "twist": {"status", "omega", "sigma", "tau", "action_unit"}, "K", "m"}`.
- `second_code.csv`: as `r4second.py` writes it. Read from it by name: `id`, `status`, `case`, `P_R_s1`, `P_V_s1`, `rho_geo_s1`, `rho_res_s1`, `E_perp_s1`.

### 5.4 Neighbour records

`neighbours.jsonl`: the round-3 record: the frozen worker's keys (`status`, `t_end`, `event_pair`, `energy_err`, `steps`, `horizons` {`"1000"`, `"2000"`: `alive`, `megno`, `excursion`, `energy_err`, ...}, `tol`, `phase`, `level_shift`, ...) plus `id` = `<orbit>|iso|r<j>|k<k>`, `orbit`, `rho`, `rho_index` (j, the rung number of the sampler seed, 0 = lowest rung), `k`, `linear` {`"1000"`, `"2000"`: `span`, `excursion`}, `cpu_linear`, `wall_seconds`, `cpu_total`; on error `status` = `error`. In a rehearsal a reused record has `reused_from`.
Example: `{"id": "hpro114-T0000|iso|r18|k4", "orbit": "hpro114-T0000", "rho": 0.1, "rho_index": 18, "k": 4, "status": "completed", "tol": 1e-18, "horizons": {"2000": {"alive": true, "megno": 1.93, "excursion": 0.29, "energy_err": 2.9e-14}}, "linear": {"2000": {"span": 2000, "excursion": 0.30}}, "level_shift": 0.028, "cpu_total": 0.61}`.

- `recheck_tol.jsonl`: the same record with `tol` 1e-15 and `id` tag `tol`.
- `neighbours_long.jsonl`: the same keys with `id` tag `long` and `horizons`, `linear` at `"2000"`, `"4000"`, `"8000"`, `"16000"`, `"32000"` (N1: to `"8000"`); the fields of the block of spectral lines are absent; every field that label v2 reads is present. `recheck_long.jsonl`: the same with `tol` 1e-15 and tag `longtol`.
- `timing.csv`: round 3 (`orbit_id`, `measurement`, `n_expected`, `n`, `cpu_integrate`, `cpu_indicators`, `cpu_linear`, `cpu_total`, `wall_seconds`, `linear_errors`, `errors`); `measurement` is `main`, `recheck`, `long` or `recheck_long`.

### 5.5 Tables of the main runs

- `orbit_table.csv`: every column of `predictions.csv`, then `n_neighbours_expected`, `n_neighbours_found`, `n_linear_errors`, `complete` (1 when every planned neighbour has a result and a linear excursion where the label needs one; 0 = technical failure, shares and radii empty), per rung JJ (two digits, index in the ladder) `share_v2_final_rJJ`, `share_v2_half_rJJ`, `n_regular_v2_final_rJJ`, `n_rJJ`, then `rho50_v2_final`, `rho50_code_v2_final` (0, -1, +1), `rho50_v2_half`, `rho50_code_v2_half`, `tail` (share above 0.1 at the top rung), `recrossing` (share at least 1/2 again above the crossing pair), `n_recheck`, `n_recheck_label_changed`. Example (cut): `orbit_id=hpro114-T0000, complete=1, n_neighbours_expected=800, n_neighbours_found=800, share_v2_final_r18=0.9375, n_r18=32, rho50_v2_final=0.1685, rho50_code_v2_final=0, tail=0, recrossing=0`.
- `share_curves.csv` (long form; round-3 columns): `set`, `orbit_id`, `which` (`final` at 2,000 periods, `half` at 1,000), `horizon`, `rho`, `rho_index`, `n`, `n_regular_v2`, `n_regular_off`, `share_v2`, `share_off`, `n_regular_near`, `n_regular_not_near`, `n_chaotic`, `n_unreliable`, `n_escape`, `n_close`, `n_steplimit`, `n_fail`, `level_shift_median`. Stage 9 writes `share_curves_long.csv` with the same columns and `which` = `long` (one row per planned rung and horizon read); it rewrites no table of stage 4. Example: `U4dev,hpro114-T0000,final,2000,0.1,18,32,30,30,0.9375,0.9375,30,0,2,0,0,0,0,0,0.0711`.
- `tables_meta.json`: `set`, `plays`, `rho_ladder`, `n_neighbours_per_rung`, `columns`, the nine checksums and the seal, the anchor, SHA-256 of the two tables.

### 5.6 Horizon files (N1, N2, N3)

- `horizon_plan.json`: `{"set", "rule", "n_periods_long", "horizons", "orbits": [{"id", "rank", "rho50_main", "code_main", "planned": true or false, "why_no_plan", "rungs": [rung numbers], "lowest_planned_rho", "top_planned_rho", "crossing_pair": [j, j+1], "cpu_main_on_planned_rungs"}]}`. An orbit censored at 2,000 periods has `planned` false and no rungs; it counts as planned and not scored in condition (a). Example orbit: `{"id": "hpro114-T0000", "rank": 0, "rho50_main": 0.1685, "code_main": 0, "planned": true, "rungs": [17, 18, 19, 20, 21, 22], "lowest_planned_rho": 0.075, "top_planned_rho": 0.316, "crossing_pair": [19, 20], "cpu_main_on_planned_rungs": 171.2}`.
- `cost_after_main.json` (root): `{"terms": {"main_N1", ..., "recheck", "long_N1", "long_N2", "long_N3", "stage1_and_second_code", "projection"}, "ceiling_cpu_hours", "steps", "cuts_applied_after_the_main_runs": [1, 3] or [], "horizon_first_n": {"N1", "N2", "N3"}}`.
- `horizon_table.csv`, one row per orbit of the horizon list in force: `set`, `orbit_id`, `rank`, `planned`, `n_long_expected`, `n_long_found`, `complete_long`, `labels_2000_compared`, `labels_2000_differ`, `lowest_planned_rho`, `top_planned_rho`, `n_rungs`, and for each horizon N read `rho50_N`, `rho50_code_N` (rho_50 by the frozen rule on the planned rungs alone: -1 below the lowest planned rung, +1 above the top planned rung), then `rho50_main`, `code_main`, `turns_band`, `P_R`, `P_V`. The analysis forms "scored", the bounds of entry 27, decision 4, and H1 from these columns. Example: `N3dev,hpro114-T0000,0,1,192,192,1,192,0,0.075,0.316,6,0.1685,0,0.1652,0,0.1611,0,0.158,0,0.1502,0,0.1685,0,more than 40,0.0991,0.121` (five horizons).
- `horizon_neighbours.csv`, one row per planned long run: `set`, `orbit_id`, `rho_index`, `rho`, `k`, `status`, `regular_main_2000`, `regular_N` for each horizon N read, `energy_err_final` (the value label v2 reads at the final horizon; the record's own `energy_err` when the run ended before it), `energy_miss_final`, `rechecked`, `regular_final_recheck`. Conditions (b), (c), (d), H2 and H3 are sums over this file. Example: `N3dev,hpro114-T0000,18,0.1,4,completed,1,1,1,1,1,0,3.1e-14,0,0,`.

### 5.7 Logs

`<set>/not_run.json`: `{"set", "why": "gate" or "cut 2", "text"}`. `stage_starts.jsonl`, `stages.jsonl` (per set; round-3 keys `script`, `stage`, `workers`, `started`, `wall_seconds`, `info`, mark `ended_with_jobs_in_error`), `config_used.json`, and `<root>/chain.jsonl`: `{"set", "stage", "file", "sha256", "n_records", "ended"}`. Example: `{"set": "Kdev", "stage": "neighbours", "file": "neighbours.jsonl", "sha256": "ab12...", "n_records": 21760, "ended": "2026-12-28 03:10:00"}`.

## 6. The analysis

### 6.1 Inputs and the five evaluations

Deciding orbits: `deciding` = 1; scored: also `complete` = 1. The quota in force and the limit of condition 1 are read from `effective_plan` in `selection.json`, the ladder from `selection.json`. Radii per evaluation, each form X: (1) `P_X`; (2) `P_X_second`; (3) `P_X` x (1 - T_own); (4) `P_X` x (1 + T_own); (5) `P_X_cloud2`, and `P_X` where `cloud2_missing` = 1. An empty radius of an in-scope orbit is an abstention in that evaluation. rho_50 and the near pairs are formed again from `share_curves.csv` and compared with the table. Percentiles and medians are formed by `r4_stats.percentile`: linear interpolation between the order statistics at position (n - 1) q / 100, in the arithmetic of the frozen round-3 script, `v_lo + (pos - lo) x (v_hi - v_lo)`. (This sentence said "Percentiles are numpy's default" before. numpy writes the same interpolation in another order of operations; on 10,000 made-up cases of `notes/21_round4_lock_vs_pipeline.md` the two differ in 437, by at most 4.4e-16. `LOGBOOK.md` entry 33, decision 11, keeps the arithmetic of the code. Corrected by the task `sentence-fix`.)

### 6.2 The T3 opponents from the config

`sets.<S>.t3.rule_Q.x` and `rule_N.x` list `[column, transform]` with the transforms `id`, `log10`, `abs`, `sign`. Designs: `quadratic` (all terms of degree at most 2 in the x columns; N1: 10 coefficients); `quadratic_plus_sign` (the same plus the sign column and sign times the third x column; N2: 12); `linear_class_signs` (intercept, the x columns, one indicator per level of `class.indicators_for`, the sign columns; N3: 9). `rule_N.within_class` with `within_class_min_fitted` is the resonance clause of N3. `t3.band` and `t3.words_ahead_and_behind_withdrawn` are set before the freeze by the rule of entry 27, decision 1; null refuses in a test run.

### 6.3 `analysis/r4_analysis_<set>.json` (and `.md`)

| Key | Content |
|---|---|
| `version`, `set`, `plays`, `inputs` | script checksums; config, manifest, anchor, seal, the nine checksums; SHA-256 of the tables read |
| `counts` | orbits by group and role; deciding scored; technical failures (ids); radii inside, below, above the ladder; near pairs; abstentions and infinite base radii per form and evaluation; every flag of L5-4.8; `selection_counts` |
| `evaluations` | names and factors of the five |
| `uninformative` | `condition_1`, `condition_2` (both forms), `condition_3` per form, with the numbers behind each; `why` (slot text) |
| `spread` | s, its two percentiles, orbits inside the ladder |
| `C0` | the cut, near pairs right, near pairs |
| `opponent` | `chosen` (Q or N), near pairs right of each, orbits where Q took the prediction of N, fitted orbits, `band`, `words_withdrawn` |
| `forms.R`, `forms.V` | `T1`: per evaluation `m_low`, `m_high`, `n_x`, censored below and above, orbits without a finite radius, `five_percent_rule`, `outcome`; then `word`, `side`, `factor`. `T2`: `read` (first form or none), per evaluation near pairs right of the form and of C0, `near_pairs`, `difference`, `outcome`; `word` (`met`, `not met`, `not decided`, `could not be tested`), `reason`, `within_0.03_of_the_bar`; `half_width_ratio` as a number with no verdict. `T3`: per evaluation near pairs right of form and opponent, `difference`, `word`; `word`. Then `word`, `class` (`out`, `X`, `O-`, `O?`, `O+`), `cap_binds_orbits`, `cap_clause`, `fragments` |
| `W` | measured and left-out linearly unstable orbits, pairs n, pairs j at 1/2 or more, `share`, `word`, smallest and largest multiplier, the four bins of `mu` |
| `C` (U4) | per evaluation the two shares and the difference; `word` |
| `control` (K) | per form and evaluation the median x and counts; `word` |
| `no_verdict` | L5-4.6 and 4.7: rho_S2 against T1 to T3; the one radius of all development families; rho_p; the label rule fitted on pilot orbits; paired difference of the forms; shuffled forms; bars without flagged orbits; the cap stratum; every stratum of L4.5; N2: hierarchical members and the division by turning number; intervals |
| `recheck` | neighbours re-checked, labels changed |
| `sentences` | `set`, `W`, `C` or `K`, `appended_clauses` (list), each as printed |

The `.md` holds the checksums, the counts, one table per bar with the five evaluations, the no-verdict readings and the sentences of `sentences`, in that order. Number format: `analysis.number_format`.

### 6.4 `r4_conclusion.json` (and `.md`), in the root

`version`, `manifest_sha256`, `anchor_sha256`, `seals`, `sets` (per set: run or not with the reason; class and word per form; uninformative reason), `control_clauses` (which K clause every set sentence of a form carries), `patterns` (`R`, `V`: `letter`, `name`, `sentence`), `mark` (per form: reached or not, sets counted, sets excused with reason), `combination` (`case`: `both`, `V only`, `R only`, `neither`; `sentence`; `always_sentence`), `named_rule` (`V`, `R` or `none`), `same_radius_on_every_deciding_orbit` (per set, for the sentence of L5-4.7), `W`, `C`, `K` (word and sentence per set), `horizon`, `cuts` (sentences of L10), `sentences_of_the_sets`, `script_sha256`.

`horizon`: `families_entering`, `left_out` (per family the letters a to d that hold, with the whole numbers behind each), `H1` (n; smaller, equal, larger; orbits entered with a bound, below and above; `M`; factor; share beyond 0.10 dex; per set and per band of turns; `sentence`), `H2` (net losses of the two steps, `q`, interval, `word`, `sentence`), `H3` (counts, `sentence`), `H4` (T1 to T3 of both forms on the horizon orbits with the radii at 2,000 and at the final horizon; no verdict), `N1` (to 8,000 periods; `sentence`), `always_sentence`. The H1 sentence is that of the registered lock as rebuilt after entry 27, decision 4.

### 6.5 Functions that `r4_stats.py` must offer (names fixed, for tests and for the recomputation)

`rho50_coded`, `near_pairs`, `x_and_bounds`, `t1_outcome`, `decide_over_five`, `spread_s`, `c0_cut`, `t2_first_form`, `t3_design`, `rule_q_predict`, `rule_n_predict`, `t3_word`, `bar_w`, `bar_c`, `control_k`, `five_percent_rule`, `uninformative`, `word_and_class`, `pattern_of`, `mark_of`, `combination_of`, `horizon_scored`, `h1`, `h2`, `h3`, `horizon_conditions`.

## 7. Ladders

| Set | Source (`sets.<S>.ladder`) |
|---|---|
| K | `rho_ladder` in the config: the 17 rungs of set L of round 3 |
| U4 | `rho_ladder` in the config: the 23 rungs of set U of round 3 from 1e-4 |
| N1, N2, N3 | `file` = `results/133_round4_pilot/pilot/ladder_result.json` (output of `p4_ladder.py`), `family`, `sha256` (null now; entered before the freeze). Read: `families[i].ladder` where `families[i].family` equals `family`: a list of rungs going up, or null (the set is then not run). For N1 a null ladder with `gate.met` true, or a ladder with `gate.met` false, refuses |
| stand-ins | `rho_ladder` in the rehearsal config: the stored ladders of the round-3 sets |

Both configured ladders were compared with L9.3 when the config was written. Rung number j of the sampler seed is the index in the ladder of the set, lowest rung 0.

## 8. Rehearsal on development stand-ins

All stand-ins come from the round-3 test record (development data since entry 24): complete records of the frozen worker, 32 per rung, 2,000 periods, read at 1,000 and 2,000.

| Stand-in | Plays | Round-3 set | Orbits stored; taken by the quotas | Labels | What it exercises |
|---|---|---|---|---|---|
| `N1dev` | N1 | D (`roadmap_case1`) | 96 in scope, 32 short-horizon; 64 deciding | m1, m2, and the period as a made-up third label | spread of radii 0.18 decades: "order could not be tested"; K = 3 on every orbit; no linearly unstable orbit: W not testable |
| `N2dev` | N2 | H (retrograde hierarchical) | 64 in scope, 1 linearly unstable; 53 deciding, 11 flagged | q_in, q_out, and X - 3 as a made-up signed label; made-up hierarchy flag X >= 6.5 | sign terms of rule Q; members measured apart; spread 0.46 |
| `N3dev` | N3 | U (prograde hierarchical) | 64 in scope, 16 linearly unstable; all | q_in, q_out, X - 6; a made-up class of three levels from X (edges 4.5, 6.5) named like the resonances; two made-up signs | class indicators and the within-class rule N; W with 16 orbits; spread 1.02 |
| `Kdev` | K | L (elliptic Lagrange) | 64 in scope, 16 linearly unstable; 32 + 8 | beta, q, e | the ladder of K itself; control check; one radius censored below among the 64 stored in-scope orbits |
| `U4dev` | U4 | U | as N3dev; 32 + 8 | q_in, q_out, X | bar C (development value +0.099 on this family) |

- **No stand-in has a resonance-like label of its own.** The class of `N3dev` and every label called made-up are formed in stage `standins` by the operations of `list.stand_in_labels` (`copy`, `minus`, `sign_minus`, `class_by_edges`). `N3dev` and `U4dev` use the same orbits. The ladders are the stored ones (U4dev: 25 rungs, not the 23 of the test).
- **Stand-in list** (stage `standins`): record = field `work` of the stored `prep.jsonl` row, in the order of the stored `selection.json`, selected orbits only; `given` = the listed columns of the stored `predictions.csv`. No catalogue and no generator is called.
- **Reuse.** Stage 1 runs fully (frozen preparation, both codes). A stored neighbour or re-check record stands for a job only under the four conditions of `rehearsal.reuse_rule` (equal `orb` digest, equal rung number and rho, equal run settings, equal mu); otherwise the job is run fresh, up to `rehearsal.max_fresh_main_jobs`. For the earliest selected orbit of each stand-in the neighbours k = 0, 8, 16, 24 of every rung are also run fresh and compared with the stored records outside the timing fields.
- **Long runs are fresh** (2 orbits per stand-in in the config; about 5 CPU hours in all with the re-check; `first_n` may be lowered to 1).
- Checked by this agent on 9 development orbits (3 of D, 2 each of H, U, L): the frozen preparation of the stored `work` state gave the stored `orb` (equal JSON text without `cpu_per_period`) and equal `twist.omega`, `sigma`, `tau`, `action_unit`, also for the 3 orbits of D whose stored state was a refined one. Not checked: the other orbits; any neighbour run.

## 9. Where the lock did not fix a format (choices made here; each waits for the coordinator)

1. **Seeds, streams and cell coordinates of the intervals** (L5 leaves them to the protocol): proposed in `analysis` and `sets.<S>.cell_coords`.
2. **Number format of the sentence slots:** that of round 3 (three decimals, signs on medians and differences).
3. **Who fills the slot {criterion} of the gate:** the coordinator, as text in `sets.N1.gate.criterion_text`; the pipeline reads no gate file.
4. **The band of T3 and the withdrawal of its words** enter as config values per set; the pipeline does not run S3.
5. **Figures that fixed sentences carry from simulations S1, S2, S5** and the two fixed readings of L5-4.6: keys `simulation_figures` and `fixed_readings`, null now; a clause whose figure is null is not printed and its absence is listed in the `.md`.
6. **Second code on a linearly unstable orbit:** not asked; radius columns 0, as for the library.
7. **Evaluation 2 where the second code gives no radius and the library does:** an abstention in that evaluation, counted (`second_only_one_code`); the design calls a missing second-code prediction a deviation.
8. **Energy condition of horizon condition (b) for a run that ended before the final horizon:** the record's own energy error.
9. **`horizon_first_n` under cut 3** is applied by `rank` after the plan was written for 24 orbits; condition (a) then counts 16 planned orbits.
10. **The seal's third line** covers `orb` without its one timing key, the five twist entries, K, m and mu, not the other fields of the preparation row (diagnostics and CPU times, which no later step reads).
11. **T_own** stands in the config as 0.0111 and T_text as 1e-4. Both were read again after rule amendment 1 and stand as before (`LOGBOOK.md` entry 28, decision 5). (This point said that the reading was still to come; corrected by the task `sentence-fix`.)

## 10. Added when the two halves were joined (task `rehearsal`, 27 December 2026)

Written after `LOGBOOK.md` entry 28 and against the lock file as rebuilt after that entry; that file is the registered lock (SHA-256 `dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5`, `LOGBOOK.md` entry 29). *(This sentence named an unregistered build before; corrected by the task `pipeline-repair`.)* Sections 1 to 9 are as the interface agent wrote them; where this section differs, this section holds. `README.md` section 7 gives the reason for each point.

1. **`cost_after_main.json`, the key `steps`.** A list with one entry per state of the plan at the second decision point: `steps[0]` before any cut made there, then one entry after each cut. Each entry is `{"cuts_applied_after_the_main_runs": [the cuts so far], "horizon_first_n": {"N1", "N2", "N3"}, "terms": {...}}`. The top-level `terms` are those of the last step. The slot {h} of the cut sentence of a cut made at the second decision point is `terms.projection` of the step before that cut, the projection that was above the ceiling. `horizon_first_n` is keyed by the set that is played (N1, N2, N3), also in a rehearsal, where the folders have the names of the stand-ins.
2. **The ceiling** is `cost_rule.ceiling_cpu_hours` of the config, 240 CPU hours by `LOGBOOK.md` entry 28, decision 1. Stage `cost` reads it there and writes it into the cost file; the conclusion prints it in the cut sentence and stops when the cost file names another ceiling than the config.
3. **Status of the two codes.** The analysis lists, per set, the selected orbits on which `prediction_kind` (library) and `second_status` (second code) differ, with `abstain_reason` and `second_case`, under `counts.second_code.library_and_second_code_differ_in_status` (`LOGBOOK.md` entry 28, decision 4). The treatment of the orbit follows the library, as before; point 7 of section 9 stands.
4. **A set whose T3 words are withdrawn** has the T3 word `not read`, the slot {t} `not read` and the fragment of lock section 6 (PL-62). **A horizon median** carries `M_words`: null, `at most`, `at least` or `neither side` (lock section 7, reading vi as widened by PL-61).
5. **Made-up tables** (phase `made_up_tables` of the analysis) may lie under `results/137_round4_test/rehearsal_tables/`, under `results/137_round4_test/rehearsal_dev/made_up_outcomes/`, or outside the campaign folder.
6. **A pilot of N2 or N3 whose main stage did not end** (lock sections 8.3 and 9.1, PL-59; entry 28, decision 3) gives the pilot ladder of 24 rungs as the test ladder. The config then holds that ladder itself: `sets.<S>.ladder = {"source": "config", "rho_ladder": [the 24 grid values of lock section 9.1, going up]}`. `r4_lib.ladder_of` accepts this source in a test run for any set.
7. **Two modules are named `r4_stats.py`:** the one of this folder and a helper of `experiments/132_round4_rule/`, whose folder the run stages put on the import path. The pipeline never imports both halves in one process. A script that does (`rehearse_made_up.py`, `test_r4_join.py`) imports the analysis first; `r4_analyse.py` stops if its statistics module comes from another folder.
8. **Files added:** `rehearse_guards.py`, `rehearse_made_up.py`, `test_r4_join.py`, `README.md`, `SHA256.txt`. None of them is imported by a stage or by the analysis.

## 11. Changed in the repair after the three adversarial reviews (task `pipeline-repair`, 27 December 2026)

Written against the registered lock and `LOGBOOK.md` entries 29 and 30. Where this section differs from sections 1 to 10, this section holds. `README.md` section 7 gives the finding behind each point.

1. **One config per test run.** `r4_lib.TEST_CONFIG` and `r4_analyse.TEST_CONFIG` are `experiments/137_round4_test/config_round4.json`. `r4_lib.check_freeze(cfg, manifest_sha256, cfg_path, cfg_sha)` takes the path and the SHA-256 that `load_config` returned and, in phase `test`, refuses unless the path is that file and its SHA-256 is the one that the manifest lists for it. The analysis and the conclusion refuse every other config of phase `test`, listed on the manifest or not.
2. **The manifest holds checksum lines only** (`<SHA-256><two spaces><path>`); any other non-empty line makes every stage refuse. The reasons that the lock asks for stand in `ROUND4_FREEZE_NOTES.md`, which is a line of the manifest. `r4_lib.FREEZE_FILES` = `ROUND4_FILES` (now with the four analysis modules and the files of simulation S3) + `REQUIRED_AT_THE_FREEZE` (`PROTOCOL_ROUND4.md`, `ROUND4_FREEZE_NOTES.md`) + the files of the first freeze without `PROTOCOL.md`.
3. **Entries that a test config must hold** (checked by `r4_lib.check_test_config`, which opens no file, and again by the analysis): besides the T3 bands and the gate, for the sets that the plan in force runs (the ladder checksums are needed too and are **not** checked by `check_test_config`; see the last paragraph of this point):
   - `simulation_figures.S1 = {"by_quota": {"64": {"sd": number, "p_lo": number or null, "p_hi": number or null}, "48": {...}}}`: the entry of the deciding quota in force of each of N1, N2, N3 that is run; `p_lo` and `p_hi` both numbers, or both null when S1 holds no stand-in family in the clause window;
   - `simulation_figures.S2 = {"clause": text}`;
   - `simulation_figures.S5 = {"clause_K": text or null, "clause_C": text or null, "no_figure_by_the_rule_of_row_S5": {"K": number, "C": number}}`: for K, and for C when U4 is run, a clause or the entry under `no_figure_by_the_rule_of_row_S5` (the figure that S5 gave when, by the rule of row S5, the sentence carries none; the analysis then prints the text `OWN["S5_no_figure"]` among the appended clauses and lists nothing as absent);
   - `fixed_readings.one_radius_from_all_development_families` (a number) and `fixed_readings.label_rule_fitted_on_pilot_orbits.<S> = {"x": [[column, transform], ...], "intercept": number, "coefficients": [numbers]}` for each of N1, N2, N3 that is run.
   Outside a test run a missing entry is listed under `absent_clauses`, as before.
   *Corrected by the task `sentence-fix` (the check of the repair, major findings 1 and 3; `LOGBOOK.md` entry 33): this point listed the ladder checksums among the entries that `check_test_config` checks. It does not look at `sets.N1/N2/N3.ladder.sha256`; a missing or wrong one is refused by `r4_lib.ladder_of` at the first stage of the set concerned and at no earlier stage. `check_test_config` checks the entries above for presence and not for use: a band outside the allowed list, a label rule that names a column the table lacks, or an unknown transform shows only at stage `analyse`. The pre-freeze check of the filled config that covers these is `experiments/139_round4_freeze/prefreeze_config_check.py` (`README.md` step 3.1.2).*
4. **`sets.N1.gate.criterion_text`** must have one of the three forms of lock section 6 when `met` is false, with the whole numbers of the gate table of lock section 8.3 (`r4_lib.gate_criterion_text_problem`, `r4_sentences.criterion_text_problem`): `criterion {letter}: {count} of {768 or 192}, fails from {limit}` for each failed criterion in the order a to e, joined by `; `; or `criterion b on the 16 in-scope pilot orbits: {count} of 6,144, fails from 123`; or `the gate runs did not end within the registered number of starts`.
5. **The horizon stages read the sealed file.** `r4_tables.horizon_plan` and `horizon_tables` take `mu`, `P_R`, `P_V` and `turns_band` from `predictions.csv` (line 1 of the seal), not from `predict.jsonl`.
6. **No selection and no seal beside neighbour records.** Stage `predict` and stage `seal` refuse to write when the folder holds one of `neighbours.jsonl`, `recheck_tol.jsonl`, `neighbours_long.jsonl`, `recheck_long.jsonl` and no `predictions.sha256`.
7. **Rehearsal lists.** `sets.<S>.list.file` of a rehearsal config must lie under the rehearsal root; every path-like text of a set is resolved before it is compared with the blind folders; the rehearsal branch of `served_list` calls the blind guard before it opens the file.
8. **The driver** notes a job stage as done without starting it when the stage has ended three times with jobs in error (the stage is over by the rule; a fourth start is refused in a test run). One line of `_drive/runlog.tsv` says so.
9. **Sentences.** `sentences.every_set` of an analysis file and `every_set_sentence` of the conclusion hold the text "Every set: ..." of lock section 4.3. `horizon.left_out_sentence` names a family that is left out of H1 to H4 while the other enters. `horizon.H2.cut_3_applied` and `horizon.H2.sentence_of_cut_3`: the sentence that follows the H2 sentence when cut 3 was applied. `opponent.rule_Q_took_rule_N_on_every_scored_orbit` is true when rule Q took the prediction of rule N on every scored orbit. The slot {d3} of the labels fragment is the difference of evaluation 1 for every T3 word.
10. **Number formats** (section 9.2 stands with two additions): a bar statistic is printed with three decimals (two for a spread) and with as many more as show on which side of its bar it lies (`r4_sentences.num_side`); {h} of the cut sentence has one decimal, and more where one decimal would print a projection above the ceiling as the ceiling.
11. **The opponents of T3** are refused when the class column of rule Q holds a value that `rule_Q.class.levels` does not list, or when a sign column holds a value other than +1 or -1.
12. **A rehearsal marks every sentence.** In phase `development_rehearsal` every sentence of an analysis file and of the conclusion, in the JSON and in the Markdown, begins with a mark in square brackets, for example `[rehearsal on development orbits; stand-in for N1: round-3 set D]`, and the words "measured after the freeze" read "of the round-3 record". `sentences.rehearsal_mark` and `rehearsal_mark` hold the mark. No sentence of a test run is changed.
13. **Files added:** `rehearse_test_path.py` (the whole path of a test run with the gate not met, in a scratch tree, on development orbits). `rehearse_guards.py` and `rehearse_test_path.py` refuse once `ROUND4_FREEZE_MANIFEST.txt` exists in the campaign folder.

## 12. Changed after `LOGBOOK.md` entry 33 (task `sentence-fix`, 27 December 2026)

Written against the registered lock and `LOGBOOK.md` entries 29 to 33. Where this section differs from sections 1 to 11, this section holds. `README.md` section 7.3 gives the reason for each point.

1. **The order fragment of a T2 that is "not decided"** carries the texts of simulation S1, as the fragments "met" and "did not meet" do (lock section 11, row S1; entry 33, decision 2). They follow the values of the slot {values}, inside the brackets, joined with "; ": the clause "within 0.03 of the bar; ..." when `T2.within_0.03_of_the_bar` is true (read on evaluation 1), in its second text when `p_lo` and `p_hi` of the quota in force are null; then the standard deviation of S1. `r4_sentences.s1_texts(T2, s1)` forms the texts for the three fragments (`r4_sentences 1.3`). No key of an analysis file or of the conclusion changed: `forms.<X>.fragments`, `sentences.set_parts`, `sentences.set` and `sentences_of_the_sets` hold the longer text in that case. The lock does not say where the texts stand in this fragment; the place is a reading for the protocol and the freeze notes.
2. **Percentiles and medians** are formed by `r4_stats.percentile` (section 6.1, as corrected).
3. **What `check_test_config` checks** (section 11, point 3, as corrected): not the ladder checksums; presence and not use.
4. **Statements of state corrected in place:** "Which text holds" (entries 29 to 33); section 4 (rule amendment 1); section 9, point 11 (the tolerances).
5. **Procedure of the test** (entry 33, decision 16; `README.md` section 3.2; no code enforces it): the state of every set is read as the first command after the freeze; the manifest is checked with `shasum -a 256 -c` before each start, and the output is kept; the label columns of `predictions.csv` are checked by hand after step 1 and before the seals are logged; the registering lines have the forms `ROUND4 FREEZE MANIFEST SHA-256: ...`, `ROUND4 SEAL <set>: ...` and `ROUND4 ANCHOR SHA-256: ...`, and every other mention of the checksum of a manifest, a seal or an anchor has 12 digits; step 2 is started by hand.
