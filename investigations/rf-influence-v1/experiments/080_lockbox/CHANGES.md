# Differences from the pilot scripts (experiments/070_regular_pilot)

Pilot files at the time of copying (SHA-256): `run_regular_test.py` `ddfa262f...`,
`pilot_lib.py` `86fc0a9d...`, `config_pilot.json` `99f03f09...`, `analyse_regular_test.py`
`f3be3c97...`. "D1" to "D15" are the defect numbers of
`experiments/071_regular_pilot_verify/README.md` section 9.

## `lockbox_lib.py` (copy of `pilot_lib.py`)

| Change | Why |
|---|---|
| `y_index(cfg)`: the rung of Y is the one rung equal to `o3.y_rho` (error if none); `summarise_orbit` reads `Y` there and `Y_next` at the next rung, and also returns `y_rho`, `y_n`, `y_share` | D1: with the nine-rung ladder the pilot would read Y at rho = 1e-5 |
| `label_thresholds(cfg, name)`: thresholds of a label named in `o3.labels` (`drift` or `amplification` set to `null` switches that test off) | D3, D4: primary label without the drift test; the label with the drift test and the departure bounds 30, 100 and off beside it (PROTOCOL sections 2 and 7) |
| Docstring | names this folder |

`thresholds`, `rho50_coded`, `stratum_of`, `stable_rng`, the symplectic helpers and the file
helpers are unchanged.

## `run_regular_test.py`

| Stage | Change | Why |
|---|---|---|
| all | imports `lockbox_lib`; stage list `labels, sample, labeller_b, prep, neighbours, recheck, conversion, modewise, hcompress, hboundary, flags`; a `RESUME SUMMARY` line with the jobs run and skipped; exit code 1 when a job failed twice; `config_used.json` records the checksums of every `src/rfi`, `src/rfi_b` and 030 file and whether the loader was unsealed | new stages of the task; resume must be visible; D13 |
| labels (A) | `slim_label` also keeps `margin_rho` = min(2 - \|rho_j\|), the coefficients (a, b) of the last run and of the run before it, the closure of the last run, rung and precision | PROTOCOL section 2 (`margin_rho`); P1 needs (a, b), the previous (a, b) and the closure for its usable-anchor rule |
| sample (B) | orbits with verdict "undecided" at rung 0 form the sampling stratum `undecided` (the margin strata hold decided orbits only); orbits per stratum from `sample.n_per_stratum` by kind (linearly stable 32, linearly unstable 64, undecided 32); sampled undecided orbits are relabelled with `max_rung = 2` (113 bits) from the full record including `ic_strings` (`ladder.jsonl`) and re-assigned to a margin stratum if decided; `sample.json` keeps `stratum_sampling`, `stratum`, the label of record and `S_bin` | D6; PROTOCOL sections 3 and 7 |
| labeller_b (C) | new: `rfi_b.labeller.label_record` on every sampled orbit (catalogue record) | PROTOCOL section 3, item 3 |
| prep (D) | `S_bin` is the sign of the margin of the label of record (stage A, or the ladder of stage B); the sign of the refined state's margin is kept as `S_bin_refined`; the twist is attempted when either is 1 or the refined verdict is undecided; refinement tries the configured equations (`half`) and then the full-period equations before giving up, and records every try | D6 (one label of record, multiprecision from the catalogue strings); 071 section 8.2 item 7 (half-period symmetry never tested at theta = 0) |
| neighbours (E) | after the 32 neighbours per rung, `o3.extra.n` = 32 more at the rung of Y, numbered k = 32 to 63, drawn with the second seed `o3.extra.base_seed` (tag `isox`) | D2; 64 neighbours at rho = 1e-4; the first 32 are the draws of a 32-neighbour run |
| recheck (E) | tolerance re-check: every neighbour index with k mod `recheck_tol.k_step` = 0 (the pilot: k < 4); the 113-bit re-check names its rungs by value (`recheck_mp.rho_values`) | PROTOCOL section 7 ("every fourth neighbour index"); the pilot's indices belonged to its five-rung ladder |
| conversion | unchanged (it covers the 32 neighbours per rung of the first seed stream; not used by any bar) | kept so that the pilot's exploratory analysis can be repeated later |
| modewise (E) | orbits are taken from the linearly stable strata only (3 per stratum by the final stratum); the ladder is the nine-rung ladder of the config | task; an orbit of the `undecided` stratum is not a linearly stable stratum |
| hcompress (F) | new, `stage_hcompress.py` | H-compress |
| hboundary (G) | new, `stage_hboundary.py`; skipped on resume when `labels.jsonl`, the config section and the 030 files are unchanged | H-boundary |
| flags | new: writes the catalogue flags to `flags.json` for the flag audit; nothing else reads them | PROTOCOL section 3, item 1 |
| assemble | removed; the analysis reads the stage files directly | one place less where numbers are copied |

Unchanged: `stage_labels` (apart from `slim_label`), `block_edges`, `block_of`, `_s2_detail`,
`slim_run`, `neighbour_work`, `conversion_work`, `modewise_work`, `modewise_scales`, the tier
check before loading, the config checksum check of a run folder.

## `run_all.sh`, `verify_freeze.py` (in place of `run_pilot.sh`)

`run_all.sh` takes (source, subset, output folder, optional config) and runs one family: a
preflight (`verify_freeze.py`: tier and `RFI_UNSEAL_LOCKBOX`, then the checksums of
`FREEZE_MANIFEST.txt`), the stages, the post-freeze part and the analysis. `run_pilot.sh` ran
two named development families and the pilot's two checks. It sets `PYTHONDONTWRITEBYTECODE=1`
(D15) and needs `bash`.

## `postfreeze.py` (new; after `experiments/040_continuation/e_generate_postfreeze.py`)

Taken over: the three routes (straight, two L-shaped), the turn-back stop, the continuation
settings (ds 0.05, ds_max 0.25, turn-back limit 0.1), the record layout, the manifest. Different:
the targets come from a lattice rule on the family's mass points instead of a file; the seed of
a target is the nearest catalogue row (five candidates) instead of one seed for all; the seed
is refined first, with the half-period equations accepted only if the full-period closure
confirms them, else the full-period equations; no stability quantity on the path
(`with_stability=False` always); the label is labeller A's `label_record` (three runs) instead
of the script's own two-tolerance rule with its spectral-radius shortcut; a generated orbit
must close after the full period to 1e-6 and its fingerprint is compared with the seed's; P1
and the baselines are scored on the generated orbits.

## `config_lockbox.json` (from `config_pilot.json`)

| Key | Pilot | Here | Why |
|---|---|---|---|
| `workers` | 9 and 4 | 6 and 6 | limit of this task |
| `labels.compare_file` | development file | empty | no earlier labels of the sealed family exist |
| `sample.n_per_stratum` | 8 | 32 linearly stable, 64 linearly unstable, 32 undecided | PROTOCOL section 7 |
| `sample.undecided_max_rung` | - | 2 (113 bits) | PROTOCOL section 3 |
| `labeller_b` | - | `max_rung` 1, 900 s for multiprecision per orbit | stage C |
| `o3.rho_ladder` | 1e-4 to 1e-2, 5 rungs | 1e-5 to 1e-1, 9 rungs | PROTOCOL section 7 |
| `o3.y_rho`, `o3.extra` | - | 1e-4; 32 extra neighbours, seed 20261225 | D1, D2 |
| `o3.labels` | - | primary, with_drift, departure_30, departure_100, departure_off | D3, D4 |
| `recheck_tol` | `k_below` 4 | `k_step` 4 | PROTOCOL section 7 |
| `recheck_mp.rho_values` | indices 0 and 2 | 1e-4 and 1e-3 (the same distances) | ladder changed |
| `modewise.rho_ladder` | 5 rungs | the 9 rungs | task |
| `hcompress`, `hboundary`, `postfreeze` | - | new sections | stages F, G and the post-freeze part |
| `analysis.blocks` | `family_quantile_grid` | explicit edges m1 = 0.9, 1.0; m2 = 0.95 | PROTOCOL section 6 |
| `analysis.drift_variants`, `pooled_logistic_ridge`, `figure_orbits_per_stratum` | present | removed | not used by the new analysis |
| `analysis.bars`, `exact_bound_alpha`, `baselines.refit_in_bootstrap`, `health_min_share`, `slow_instability_growth_factors`, `calibration_score`, `graded_differences` | - | new | PROTOCOL section 7; D5, D9, D12 |

Unchanged: seeds, `refine`, `scores`, `o3.run`, `o3.thresholds`, `amplification_primary`,
horizons, `y_share_level`, `regular_radius_level`, strata edges, baselines' features.

`config_smoke.json` differs from `config_lockbox.json` only in: 3 orbits per stratum, blocks by
`family_quantile_grid`, `hboundary.grid_step` 0.1, anchor sizes 30, 100, 300 with the bar read
at 300, post-freeze lattice step 0.5 with the 30 targets nearest to a catalogue row.

## `analyse_lockbox.py` (new; replaces `analyse_regular_test.py`)

Written new because the pilot's analysis is built around two families, five rungs, the drift
label and figures. Taken over unchanged in content: `bal_acc`, `confusion`, `spearman`,
`md_table`, the leave-one-block-out baselines (features standardised on the training folds,
unweighted fit), `modewise_summary`, the treatment of a censored rho_50 (`rho50_coded`), the
flip rates. Different from the pilot:

- reads the stage files, not `orbits.jsonl`; reads a pilot run folder as well;
- labels from `o3.labels`: primary without the drift test, and every H-regular table also with
  the drift test and at departure bounds 30, 100 and off (D3, D4);
- weights by sampling stratum; bootstrap inside sampling strata (the pilot: inside families for
  H-graded);
- bar (ii) with the exact stratified upper bound and bar (i) with the smaller of the bootstrap
  lower bound and the value with the unstable share at that upper bound (D5; PROTOCOL section 7);
- baselines refitted in every bootstrap replicate (D9; PROTOCOL section 6); no baseline with
  fewer than two populated blocks (D12);
- undecided orbits three ways, verdict taken with them removed (D6);
- H-compress, H-boundary, post-freeze, labeller B, flag audit, verdicts;
- usability shares with warnings, checksum comparison with the run and with
  `FREEZE_MANIFEST.txt`, count of linearly unstable orbits too slow for the horizon (D12, D13,
  071 section 7);
- strict JSON output (no `NaN` or `Infinity` tokens);
- no figures, no conversion estimates I1 and I2, no exploratory rule S_reg, no rule-based
  readings of disagreements.

## Defects of 071 not fixed here

- D11 (the basis of the normal space is not a continuous function of the reference state):
  a change of `src/rfi/neighbourhood.py`, which this task may not edit; PROTOCOL section 7 now
  states that neighbours are reproducible from the stored reference states. `prep.jsonl` stores
  them (`orb.state0`), and every later stage draws from that stored state.
- D7, D8, D10, D14: wording of the pilot's README (not a file of this folder).
- D15: `run_all.sh` sets `PYTHONDONTWRITEBYTECODE=1`.
