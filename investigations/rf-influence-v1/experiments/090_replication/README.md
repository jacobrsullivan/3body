# Experiment 090: replication of H-graded on orbits not measured before (Amendments 1 and 3)

Written 25 December 2026. Units: G = 1. Specification:
`notes/06_amendment_1_replication_plan.md` (SHA-256 `0f89ff2b...7315c`), implemented as written;
every number of it is in `config_replication.json`. This is iteration round 2 of 4; no lock-box
opening is used.

Wording: "regular" always means "regular for N periods at distance rho by the indicators of
`rfi.neighbourhood`". "Linearly stable" is a verdict for perturbations in the plane; the word
`stable` in a file or a table column is the code of labeller A and nothing more. No novelty
claim is made. Every number in sections 5 to 8 is **computed here**; the file that holds it is
named with it. Numbers tagged [read] are quoted from another file of the campaign.

**Status.** R3 and R2 were prepared, measured and analysed in full. **R1 was only prepared as
code: it was not run**, because its orbit file lives in the folder of the sealed run, which was
still in progress. Nothing under `results/080_lockbox/` was read, listed or changed;
`RFI_UNSEAL_LOCKBOX` was never set; no lock-box subset was loaded. No file of
`FREEZE_MANIFEST.txt` was edited (`shasum -a 256 -c experiments/080_lockbox/FREEZE_MANIFEST.txt`
after the runs: every line OK).

**Amendment 3 (added later on 25 December 2026): section 11.** Sections 1 to 10 are the record
of Amendment 1 as it stood and are unchanged. Since then: R1 was declared uninformative by
Amendment 3 (too few linearly stable post-freeze orbits), the rule of section 1 was replaced
before the new measurements, and two further sets were measured: R2b (all 101 distinct Sofia
orbits with a twist value) and R4 (48 fresh orbits of the development mass family). Result by
the new rule: **S2 "replicated"; S4 "replicated on one further family set"** (S4 does not meet
condition (b) on R2b). The verdicts, what qualifies them, commands, run times, outputs and
limits are in section 11. The limits of 4 workers and niceness 10 named in section 3 hold for
`config_replication.json`; the Amendment 3 runs use `config_amendment3.json` (8 workers,
niceness 5).

## 1. Result in brief

| Set | Orbits | rho_50 inside / below / above the ladder | Spearman with rho_50: S0 | S4 | S4 - S0 [95 % interval] | S2 - S0 | S3 - S0 | Verdict of the bar |
|---|---|---|---|---|---|---|---|---|
| R1 post-freeze | not run | - | - | - | - | - | - | - |
| R2 Sofia (`hristov/stab971`, validation tier) | 40 records (25 distinct orbits, section 6) | 37 / 3 / 0 | -0.247 [-0.519, 0.076] | 0.219 [-0.112, 0.517] | 0.466 [0.109, 0.771] | 0.504 [0.014, 0.924] | 0.428 [0.105, 0.723] | **met** |
| R3 second mass family (`liliao_large/roadmap_case1`) | 48 | 15 / 0 / 33 | -0.491 [-0.677, -0.271] | 0.362 [0.115, 0.577] | 0.852 [0.493, 1.167] | 0.852 [0.493, 1.167] | 1.103 [0.714, 1.431] | **uninformative** (33 of 48 censored) |

Overall rule ("replicated when the bar is met on R1 and on at least one of R2 and R3, and no
set shows a difference whose 95 % upper bound is below 0"): **undetermined**, because R1 has no
output. The part "met on at least one of R2 and R3" holds through R2; no set has an upper bound
below 0. (`results/090_replication/analysis/summary.json`, key `overall`.)

Three things a reader of the R2 verdict needs (details in section 6):

1. The bar is met on R2 because S0 ranks the measured radius **backwards** (-0.25), not because
   S4 ranks it well: Spearman(S4, rho_50) is 0.22 and its interval contains 0.
2. The 40 records of R2 are 25 distinct orbits (15 orbits appear twice, as two starting states).
   The bar counts records, as the specification does. With one record per orbit the difference
   keeps its sign and size (0.49 [0.09, 0.92] and 0.44 [0.05, 0.86] for the two choices of
   record) but n = 25 is below the bar's minimum of 30, which would read "uninformative".
3. S3, and with it S4, is not a function of the orbit alone: within the 15 pairs S0 and S2 agree
   to 3e-5 and 3e-4 relative, while S3 differs by a factor 1.2 to 222 (median 8.9).

## 2. Files of this folder

| File | Content |
|---|---|
| `config_replication.json` | every number of the specification (sets, counts, seed 20261225, ladder, 16 neighbours, horizons, bar, bootstrap, overall rule) and the checksums of the specification and of the frozen config it reads |
| `replication_lib.py` | shared code: read-only import of the frozen pipeline, the effective config in the layout of experiment 080, the seeded walk, the R2 prep worker, horizons, cost estimate, run-folder bookkeeping |
| `prepare_sets.py SET` | step (a): the orbit list of one set with scores S0..S5, before any neighbour run |
| `run_neighbours.py SET` | step (b): the neighbourhood measurement of one set |
| `analyse_replication.py` | step (c): rho_50, rank correlations, differences with bootstrap intervals, verdicts, overall rule, tables, figures |
| `check_analysis_against_080_smoke.py` | code check: the analysis functions applied to the stored smoke-test outputs of experiment 080 reproduce the numbers of the frozen analysis |
| `check_headline_numbers.py` | second computation of the headline point values from the raw neighbour files with re-typed rules and no campaign helper |
| `config_smoke.json` | smoke-test variant (3 orbits, 60 periods; R1 pointed at a development-tier copy) |

What is imported from the frozen pipeline and called unchanged: `run_regular_test.label_work`,
`prep_work` (stage "prep"), `neighbour_work` (stage "neighbours"), `slim_rec`, `_s2_detail`;
`lockbox_lib.label_thresholds`, `summarise_orbit`, `rho50_coded`, `stable_rng`, `read_jsonl`,
`drop_error_lines`; `analyse_lockbox.boot`, `spearman`, `fmt`, `md_table`, `write_strict_json`;
`rfi.catalog`, `rfi.jobs.run`, `rfi.neighbourhood.make_jobs` / `prepare_orbit`,
`rfi.normal_form.apply_thresholds` / `scores`, `rfi.continuation`. Thresholds, stops, tolerance,
seeds of the neighbour draw, refinement and score settings are read at run time from
`experiments/080_lockbox/config_lockbox.json` (refused when its SHA-256 differs from
`ca2bcb71...2c92` or from its entry in `FREEZE_MANIFEST.txt`). `PYTHONDONTWRITEBYTECODE` is set
before those modules are imported, so no cache folder is created beside the frozen files.

## 3. How to run

From the investigation root. Every script sets its own niceness to 10 and refuses more than 4
worker processes; the commands carry `nice -n 10` as well.

```
# R3 (development tier)
nice -n 10 .env/bin/python experiments/090_replication/prepare_sets.py R3
nice -n 10 .env/bin/python experiments/090_replication/run_neighbours.py R3
# R2 (validation tier; needs the row of results/registry.csv, which is there)
nice -n 10 .env/bin/python experiments/090_replication/prepare_sets.py R2
nice -n 10 .env/bin/python experiments/090_replication/run_neighbours.py R2      # --first 20: the 20 smallest T* only
# analysis of every set that has complete outputs
nice -n 10 .env/bin/python experiments/090_replication/analyse_replication.py
# checks
nice -n 10 .env/bin/python experiments/090_replication/check_headline_numbers.py
nice -n 10 .env/bin/python experiments/090_replication/check_analysis_against_080_smoke.py
```

**R1, once the coordinator says the sealed run has finished** (one line; not run so far):

```
nice -n 10 .env/bin/python experiments/090_replication/prepare_sets.py R1 --sealed-run-finished && nice -n 10 .env/bin/python experiments/090_replication/run_neighbours.py R1 && nice -n 10 .env/bin/python experiments/090_replication/analyse_replication.py
```

- Without `--sealed-run-finished` the R1 step refuses before it creates or opens anything
  (tested: message `REFUSED before opening anything ...`, no folder created).
- It reads `results/080_lockbox/liliao_large__nonhier135445/postfreeze/orbits.jsonl` and nothing
  else of that folder. Expected cost: 48 orbits x 144 neighbours x 2,000 periods, about 3 to 4
  CPU hours if the orbits cost what R3's did (about 50 minutes on 4 workers); not known.
- `RFI_UNSEAL_LOCKBOX` is not needed and is not set by anything here. See section 4, reading 11.
- If fewer than 48 linearly stable post-freeze orbits with a computable twist exist, the set is
  what exists (the script says so and goes on); the bar's own rule (fewer than 30:
  uninformative) then applies.

Options of all three scripts: `--config FILE` (default `config_replication.json`), `--out-root
DIR` (default `results/090_replication`); `--workers N` (1 to 4). A set folder refuses a config
whose SHA-256 differs from the one it was started with.

**Resuming.** Start the same command again: finished jobs (one JSON line each) are skipped,
lines with status "error" are retried, `set.json` is rebuilt from the job files. Each script
ends with `RESUME SUMMARY ... jobs run now N, already done and skipped M`. Tested on the full
folders after the runs: prepare R3 `0 / 128`, prepare R2 `0 / 40`, neighbours R3 `0 / 6912`,
neighbours R2 `0 / 5760`; selection and scores of R3 identical before and after a rebuild.

**Seeds.** 20261225: the draw of R1 and R3 (`numpy.random.default_rng(20261225).permutation`
of the sorted ids). 20261224: the neighbour draw (`o3.run.base_seed` of the frozen config,
neighbours k = 0..15 of each rung) and the bootstrap
(`lockbox_lib.stable_rng(20261224, "090:<SET>:graded:<label>@<horizon>")`). Every result is a
function of (config, frozen config, catalogue or stored file, code).

## 4. Readings of the specification that the code fixes

None was chosen after looking at an outcome it affects, except where the text says so.

1. **The draw (R1, R3).** "48 drawn with seed 20261225 from the sorted ids of orbits with a
   computable twist": sort the ids as strings, shuffle with
   `numpy.random.default_rng(20261225).permutation`, walk the shuffled list, keep the first 48
   orbits whose twist is computable. The walk is computed in pools (64, then +16); orbits
   after the 48th kept were computed only for that reason and do not affect the selection.
2. **Computable twist** = the frozen worker `prep_work` ends with status "ok", the twist status
   of `rfi.normal_form` is "ok" under the frozen thresholds (`res_tol` 1e-4, `err_tol` 1e-3,
   with the frozen second pass from four starting points on "ill_conditioned") and S4 exists.
3. **R3 eligibility.** Every record of `liliao_large/roadmap_case1` (29,150). The specification
   does not ask for a linear-stability verdict here; the 48 drawn orbits all have the verdict
   `stable` at rung 0. The record is used as given (three traversals, rotation 0.383 rad).
4. **S0.** R1, R3: labeller A's rung-0 margin of the state used, as stage "prep" of experiment
   080 does. R2: the rung-0 margin stored by experiment 061 (labeller A, catalogue state); the
   margin of the reduced map is kept beside it (`S0_margin_reduced_map`).
5. **R2 eligibility and order.** Stored records with label verdict `stable` whose stored twist
   (stored with thresholds off) has status "ok" after `rfi.normal_form.apply_thresholds` with
   the frozen thresholds: 160, as the specification says (the script refuses another count).
   Sorted by (`given.T_star`, id); the first 40. Scores by `rfi.normal_form.scores` from the
   stored twist; they equal the `scores_raw` that experiment 061 stored (largest relative
   difference 0.0). No catalogue stability field is read.
6. **R2 horizon.** N = max(100, round(9238 / T*)) periods with Python's `round`; mid horizon
   N // 2, which is the floor for odd N (143 -> 71, 125 -> 62), because a horizon is a whole
   number of periods. N is 1000, 382, 216, 143 (2 records), 125 (3) and 100 (32).
7. **R2 reference state.** The catalogue state in double precision. Its closure in double
   precision is at most 1.0e-11 for all 40 (bound 1e-9), so **no state was refined** and the
   refinement path (`rfi.continuation.FullStateProblem`, period and angle held) was never
   exercised: whether it works at zero angular momentum was not tested.
8. **Neighbours.** `rfi.neighbourhood.make_jobs` on the stored reference orbit with the frozen
   run settings, 16 neighbours per rung, no extra neighbours at rho = 1e-4, no re-checks, no
   mode-wise draw. Ids `<orbit>|iso|r<rung>|k<k>`.
9. **Analysis.** Censored rho_50 placed at smallest rho / 3 and largest rho x 3 (ties), as in
   experiment 080. Bootstrap: percentile, 2,000 replicates, orbits of a set resampled as one
   group (a replication set has no sampling strata). The bar is read under the primary label at
   the final horizon; "uninformative" takes precedence, as in experiment 080 (reading 7 there).
10. **Overall rule.** Read on complete sets only. "No set shows a difference whose 95 % upper
    bound is below 0" is checked on every complete set, informative or not. A set without output
    leaves the rule "undetermined" unless the known part already decides it. An R1 whose bar is
    "not met" or "uninformative" gives "not replicated", meaning the rule is not satisfied; for
    an uninformative R1 that is not evidence against the hypothesis.
11. **R1 and the labeller's own guard.** `rfi.labels.label_record` refuses any record whose id
    contains `nonhier135445` unless `RFI_UNSEAL_LOCKBOX` is set, and the post-freeze ids contain
    it. `prep_work` then still computes the twist and S1..S5 (S_bin = 1 is taken from the
    label stored in the post-freeze file) but has no margin. In that case S0 is the margin
    stored in the post-freeze file (labeller A, rung 0, written by `postfreeze.py` inside the
    authorised run, for the state in that file), and `set.json` says so (`S0_sources`). If the
    coordinator starts R1 with the opening-1 token in the environment, `prep_work` labels the
    state used and that margin is S0 instead. The two differ only for an orbit whose state was
    refined (closure above 1e-12). Tested on development orbits given a sealed-family id in a
    scratch file: verdict of the state used "sealed", twist "ok", S0 from the file.
12. **R1 eligibility.** Records of the post-freeze file with stored verdict `stable`. Orbits
    whose fingerprint differs from their seed's are not removed (the specification does not
    say so); their ids are listed in `set.json` (`checks`).
13. **The bar counts records.** R2 lists 15 orbits twice (section 6). The registered verdict
    uses the 40 records; the one-record-per-orbit numbers are printed beside it and enter no
    verdict.

## 5. Smoke test (3 orbits of R3, 60 periods, scratch folder `results/090_replication/smoke/`)

`config_smoke.json`; the whole sequence was run again from an empty folder with the final code.

| Step | Command (each with `--config experiments/090_replication/config_smoke.json`) | Jobs | Wall time |
|---|---|---|---|
| prepare | `prepare_sets.py R3` | 4 labels + 4 prep (pool of 4), 3 selected | 4 s |
| neighbours | `run_neighbours.py R3` | 432, all completed | 8 s |
| resume | the same again | 0 run, 432 skipped | below 1 s |
| analysis | `analyse_replication.py` | - | 1 s |

Outcome: every neighbour regular at 60 periods, all three rho_50 above the ladder, verdict
"uninformative" (fewer than 30 orbits). It carries no weight; its purpose is that every script
ran end to end.

Also in the scratch folder, as code tests on **development** data (not R1):
`prepare_sets.py R1` and `run_neighbours.py R1` on the post-freeze file of the 080 smoke test
(`results/080_lockbox_smoke/liliao_large__roadmap_case2/postfreeze/orbits.jsonl`, 30 records,
28 with verdict `stable`): 3 selected, 432 neighbours (385 completed, 27 close approach, 20
escape). With 48 orbits asked from that file the walk ends at 28 and the script reports an
exhausted list (run in a temporary folder, not kept).

## 6. Results

Files: `results/090_replication/analysis/summary.json` (every number), `tables.md` (machine
written; per-orbit tables), `orbit_table_R2.csv`, `orbit_table_R3.csv`, `fig_R2.png`,
`fig_R3.png`.

### 6.1 R3: `liliao_large/roadmap_case1`, 48 orbits, 2,000 periods (mid 1,000)

Selection (`R3/set.json`): 29,150 eligible; the first 48 of the walk all had a computable twist
(48 walked, 48 "ok"); all 48 verdict `stable`; all 48 refined with the half-period equations and
accepted, largest closure of the states used 4.5e-14. No pair of the set is one orbit listed
twice (48 distinct orbits in the canonical index); none was sampled by the pilot (experiment
070). Scores: S0 2.9e-5 to 2.5e-2, S2 3.1e-4 to 1.1e-2, S3 6.0e-3 to 9.3e-2; S4 = S2 for all 48.

Neighbours: 6,912 runs; 6,897 reached 2,000 periods, 9 close approach, 6 escape; largest relative
energy error 1.5e-13; no neighbour labelled unreliable.

| rho | regular / chaotic / escape / close approach (of 768) | regular share: median, min, max | orbits with share at least 1/2 |
|---|---|---|---|
| 1e-5 to 1e-2 (seven rungs) | 768 / 0 / 0 / 0 at each | 1.000, 1.000, 1.000 | 48 |
| 3e-2 | 762 / 6 / 0 / 0 | 1.000, 0.750, 1.000 | 48 |
| 1e-1 | 516 / 237 / 6 / 9 | 0.750, 0.062, 1.000 | 33 |

No neighbour is labelled "departed", so the primary label and the label with the departure
bound off give the same table.

rho_50: inside the ladder for 15 orbits (all between 0.049 and 0.088, that is on the last
interval of the ladder), above it for 33, below it for none. **Censored share 0.688: the set is
uninformative by the bar's rule.** The nine-rung ladder still does not bracket this family: its
regular region for 2,000 periods extends beyond rho = 0.1 for two thirds of the orbits.

| Score | Spearman with rho_50 [95 %], primary = departure off | primary, mid horizon |
|---|---|---|
| S0 | -0.491 [-0.677, -0.271] | -0.489 [-0.683, -0.258] |
| S1 | -0.522 [-0.703, -0.304] | -0.521 [-0.709, -0.293] |
| S2 | 0.362 [0.115, 0.577] | 0.358 [0.094, 0.570] |
| S3 | 0.613 [0.428, 0.761] | 0.609 [0.417, 0.754] |
| S4 | 0.362 [0.115, 0.577] | 0.358 [0.094, 0.570] |
| S5 | 0.016 [-0.313, 0.354] | 0.001 [-0.320, 0.337] |
| S4 - S0 | 0.852 [0.493, 1.167] | 0.847 [0.469, 1.162] |
| S2 - S0 | 0.852 [0.493, 1.167] | 0.847 [0.469, 1.162] |
| S3 - S0 | 1.103 [0.714, 1.431] | 1.099 [0.683, 1.425] |

(The intervals of the departure-off label differ from the primary ones in the third digit only
because the two bootstraps use different random streams.) These correlations rest on 9 distinct
values of rho_50, 33 of them one tie; they say mostly whether an orbit's share at rho = 0.1 is
above or below 1/2. The sign of every difference is positive and no upper bound is below 0.

### 6.2 R2: `hristov/stab971`, 40 records, fixed scale-free time

Selection (`R2/set.json`): 971 records; 761 undecided at rung 0, 210 with verdict `stable`, of
which 160 with twist status "ok" and 50 "ill_conditioned" under the frozen thresholds. The 40
smallest T*: 9.2377 (the figure-eight) to 378.7320. The cut falls inside a tie: the first record
left out has the same T* to the digits stored as the last one taken (`hristov-stab971-0199`);
the id decides, as the specification says. Periods per run: 100 to 1,000 (reading 6).
Closure of the catalogue states 8.3e-15 to 1.0e-11; none refined. Steps per period of the
reference orbits 76 to 3,428.

Neighbours: 5,760 runs; 3,545 reached the horizon, 2,191 ended in a close approach, 24 in an
escape; largest relative energy error 7.6e-10 (threshold 1e-9; no neighbour labelled unreliable).

| rho | regular / departed / chaotic / escape / close approach (of 640) | regular share: median, min, max | records with share at least 1/2 |
|---|---|---|---|
| 1e-5 | 541 / 75 / 10 / 0 / 14 | 0.969, 0.188, 1.000 | 37 |
| 3e-5 | 501 / 92 / 20 / 0 / 27 | 0.938, 0.125, 1.000 | 34 |
| 1e-4 | 470 / 100 / 33 / 1 / 36 | 0.875, 0.000, 1.000 | 32 |
| 3e-4 | 423 / 76 / 57 / 0 / 84 | 0.688, 0.000, 1.000 | 33 |
| 1e-3 | 330 / 29 / 95 / 3 / 183 | 0.469, 0.062, 1.000 | 20 |
| 3e-3 | 277 / 1 / 66 / 2 / 294 | 0.312, 0.000, 1.000 | 17 |
| 1e-2 | 182 / 0 / 49 / 3 / 406 | 0.188, 0.000, 0.938 | 12 |
| 3e-2 | 75 / 0 / 26 / 8 / 531 | 0.062, 0.000, 0.562 | 2 |
| 1e-1 | 13 / 0 / 4 / 7 / 616 | 0.000, 0.000, 0.188 | 0 |

rho_50, primary label: inside the ladder for 37 records, below it for 3, above it for none;
censored share 0.075; 31 distinct values. With the departure bound off: 40 inside. The ladder
brackets this set.

| Quantity | primary label, final horizon (the bar) | departure bound off | primary, mid horizon |
|---|---|---|---|
| S0 | -0.247 [-0.519, 0.076] | -0.548 [-0.734, -0.301] | -0.409 [-0.631, -0.129] |
| S1 | -0.194 [-0.472, 0.125] | -0.499 [-0.689, -0.247] | -0.361 [-0.593, -0.067] |
| S2 | 0.257 [-0.086, 0.561] | 0.423 [0.096, 0.660] | 0.282 [-0.035, 0.567] |
| S3 | 0.181 [-0.153, 0.478] | 0.110 [-0.224, 0.410] | 0.087 [-0.211, 0.364] |
| S4 | 0.219 [-0.112, 0.517] | 0.180 [-0.165, 0.471] | 0.123 [-0.165, 0.407] |
| S5 | 0.544 [0.310, 0.702] | 0.353 [0.068, 0.566] | 0.571 [0.356, 0.717] |
| S4 - S0 | **0.466 [0.109, 0.771]** | 0.728 [0.410, 1.012] | 0.533 [0.226, 0.827] |
| S2 - S0 | 0.504 [0.014, 0.924] | 0.971 [0.591, 1.258] | 0.691 [0.283, 1.061] |
| S3 - S0 | 0.428 [0.105, 0.723] | 0.658 [0.360, 0.930] | 0.496 [0.212, 0.768] |

**Verdict of the bar: met** (difference at least 0.10, lower end above 0, 40 records, censored
share 0.075).

What qualifies it:

- **S4 itself ranks weakly here.** Spearman(S4, rho_50) = 0.22 with an interval that contains 0
  (S2: 0.26, S3: 0.18), against about 0.84 for S4 in the coordinator's preliminary look at
  opening 1 [read, specification]. The difference passes the bar because S0 is negatively
  related to rho_50 in this set (-0.25; -0.55 with the departure bound off). The largest
  correlation in the table is S5's (0.54), which is a reported-only score.
- **40 records, 25 orbits.** By the canonical index of experiment 012 (built without stability
  information), 15 orbits of the set are listed twice as two starting states (pairs such as
  `0006`/`0007`). With one record per orbit:

  | choice | n | S0 | S4 | S4 - S0 | the bar would read |
  |---|---|---|---|---|---|
  | first record of each orbit | 25 | -0.234 [-0.585, 0.177] | 0.256 [-0.148, 0.646] | 0.490 [0.089, 0.919] | uninformative (25 orbits, fewer than 30) |
  | last record of each orbit | 25 | -0.322 [-0.650, 0.074] | 0.119 [-0.294, 0.574] | 0.441 [0.053, 0.856] | uninformative (25 orbits, fewer than 30) |

  Whether the bar's "30 orbits" is satisfied by 40 records of 25 orbits is the coordinator's
  call; this folder reports both and uses the records for the verdict, as specified. The
  bootstrap resamples records, so its interval treats the two records of one orbit as
  independent.
- **S3 and S4 depend on the starting state.** Within the 15 pairs, S0 agrees to 3e-5 relative
  and S2 to 3e-4, but S3 differs by a factor 1.2 to 222 (median 8.9) and S4 by more than 1 % in
  10 pairs (`R2/set.json`, `checks.orbit_identity`). S3 is built from the largest coefficient of
  the normalising transformation in the chart at the starting point, which is not the same
  chart at another point of the orbit. For the mass families the starting point is fixed by the
  collinear convention, so this did not show there.
- **Repeatability of rho_50.** The two records of one orbit get independent neighbour draws
  around the same orbit. Same censoring code in 14 of 15 pairs; among the 13 pairs measured
  inside the ladder the difference of log10 rho_50 has median 0.20 and largest 3.34 (pair
  `0040`/`0041`: 1.0e-5 and 2.2e-2 under the primary label, 2.2e-2 for both with the departure
  bound off; pair `0034`/`0035`: 4.5e-4 and 2.1e-5). With 16 neighbours per rung and the rule
  "first fall through 1/2", a few neighbours labelled "departed" at a small rho decide such
  cases: the departure bound moves rho_50 for 13 of the 40 records.
- **Short runs.** 32 of the 40 records are measured for 100 periods (the floor of the horizon
  rule), where the MEGNO threshold separates less than at 1,000 to 2,000 periods. This is the
  specification's choice (equal scale-free time), stated here as a limit of the measurement.

### 6.3 Overall

`summary.json`, key `overall`: result "undetermined"; verdicts R1 none (not run), R2 "met", R3
"uninformative"; no set with a 95 % upper bound below 0. The rule is decided by R1.

## 7. Cost and run times

Machine shared with the sealed run (10 workers at nice 5) and other jobs; load average 10 to 25
during these runs. All times are for 4 workers at nice 10.

| Step | Jobs | Wall time | CPU of the jobs |
|---|---|---|---|
| prepare R3 | 64 labels + 64 prep (one pool) | 15 s | - |
| neighbours R3 | 6,912 | 3,103 s (52 min) | 3.26 h (per orbit 206 to 276 s, mean 244 s) |
| prepare R2 | 40 | 1 s | - |
| neighbours R2 | 5,760 | 1,592 s (27 min) | 1.66 h |
| analysis (R2 and R3) | one process | 23 s | - |
| `check_headline_numbers.py`, `check_analysis_against_080_smoke.py` | one process each | 1 s, 7 s | - |

**R2 cost estimate, made before its neighbours were run** (`R2/cost_estimate.json`, printed by
`prepare_sets.py`): 2.9 CPU hours for the 40 orbits, from each orbit's own steps per period and
samples per period with the constants of experiment 050, section 10 [read]: 6.0 microseconds
per step, 4.9 microseconds per stored sample and horizon, neighbour steps 1.15 times the
reference orbit's, every neighbour alive to the end. That is below the 30 CPU hours at which
the run would have been split, so all 40 orbits were run in one go. Measured: 1.66 CPU hours
(38 % of the neighbours ended early in a close approach). The same model gave 3.8 CPU hours for
R3; measured 3.26.

## 8. Checks made

| Check | Result |
|---|---|
| Analysis functions against the frozen analysis (`check_analysis_against_080_smoke.py`; development data, 12 linearly stable orbits of the 080 smoke test with all 320 neighbours) | n, censored share and the six rank correlations equal the stored ones (largest difference 0.0); S4 - S0 = 0.420 here and there. The one-group interval is [0.044, 0.940] here and [0.064, 0.910] there: another random stream. With only the 16 first neighbours per rung on the same orbits: S0 0.322, S4 0.839 (descriptive) |
| Headline point values from the raw files with re-typed rules (`check_headline_numbers.py`) | R2: n 40, censored 0.075, S0 -0.2467, S2 0.2573, S3 0.1815, S4 0.2189; R3: n 48, censored 0.6875, S0 -0.4906, S2 = S4 0.3616, S3 0.6128; all equal to `summary.json` to 1e-12. (A first version of this check counted an interpolated value of exactly 1e-5 as censored and reported 0.1 for R2; that was a defect of the check, fixed in it.) |
| Stored R2 scores | equal to the `scores_raw` of experiment 061 (largest relative difference 0.0); T* recomputed from the orbit equals the catalogue's to 5e-16 relative |
| Resume | section 3 |
| Refusals (each executed; nothing was created or computed by the refused start) | R1 without `--sealed-run-finished`; `--workers 5`; a config that differs from the one a folder was started with; a replication config that names another checksum for the frozen config; a replication config with another ladder. Not executed: the refusal of R2 when `results/registry.csv` has no row for it (the row was written first) |
| Frozen files | all 36 lines of `FREEZE_MANIFEST.txt` verify after the runs |

Registry: one row appended to `results/registry.csv` for the validation-tier use (R2), before
`hristov/stab971` was loaded.

## 9. Output files (`results/090_replication/`)

| Path | Content |
|---|---|
| `<SET>/config_used.json` | replication config, its SHA-256, the effective config in the layout of experiment 080, checksums of the code, files changed since the folder was started |
| `<SET>/labels.jsonl` (R3) | labeller A at rung 0 for every walked orbit (64) |
| `<SET>/prep.jsonl` | one line per prepared orbit, layout of stage "prep" of experiment 080: closure, refinement, state used (`work`), label, twist, scores, orbit scales (`orb`), features |
| `<SET>/set.json` | the orbit list in order with scores, source of S0, horizons, closure, orbit identity; every count of the selection; the walk; descriptive checks |
| `<SET>/cost_estimate.json` | the planning estimate |
| `<SET>/neighbours.jsonl` | one line per neighbour (status, stop time, energy error, MEGNO, drift and excursion at both horizons), layout of experiment 080 |
| `<SET>/stages.jsonl` | wall time, load average and job counts of every start of a script |
| `analysis/summary.json`, `tables.md`, `orbit_table_<SET>.csv`, `fig_<SET>.png`, `check_headline.json` | section 6 and 8 |
| `logs/neighbours_R2.log`, `logs/neighbours_R3.log` | console output of the two long runs |
| `smoke/` | section 5 (`R3`, `R1` = development-data code test, `analysis`, `check_080`) |

## 10. Limits and things not verified

- **R1 was not run.** Its code path was exercised only on development data (section 5 and
  reading 11). The real file's size, the number of linearly stable orbits in it, their closure
  and the cost of their neighbours are unknown. The overall rule cannot be evaluated without it.
- **R3 is uninformative again**, for the same reason as in the pilot: the family's regular
  region for 2,000 periods mostly exceeds the largest rung. Its correlations are close to a
  two-class comparison at rho = 0.1.
- **R2's verdict rests on 40 records of 25 orbits**, on a negative S0 correlation rather than a
  strong S4 correlation, and on a measurement whose repeatability between two records of one
  orbit is poor for some pairs (section 6.2). S4 is not a function of the orbit alone there.
- **Measured quantities are finite-time, finite-sample**: 16 neighbours per rung (a share of
  1/2 is 8 of 16), half-decade rungs, double precision at tolerance 1e-18, no re-check at
  another tolerance or precision in this experiment, no drift test in the label (as the
  protocol's primary label). R2's largest energy error (7.6e-10) is close to the 1e-9 threshold.
- **Intervals** are percentile bootstrap intervals over the records of one set; orbits of one
  family, and two records of one orbit, are not independent.
- **Never executed:** the refinement of an R2 state; the enlargement of the walk's pool on real
  data (the first 64 orbits of R3 sufficed); the retry of a failed job (none failed); the
  overall rule's branches "replicated" and "not replicated" on real data.
- **Code changed after the R2 and R3 folders were started** (recorded in each
  `config_used.json`): `prepare_sets.py` gained the descriptive orbit-identity check and the
  handling of an exhausted list; `analyse_replication.py` gained the one-record-per-orbit rows,
  the repeatability table, number formats and the figure layout. `run_neighbours.py` and the
  workers did not change after the first full run started. The set files were rebuilt with the
  final code; selection, scores and every number of the analysis are unchanged by the rebuild.
- **Worker rule.** The runs used 4 workers at nice 10. Once, for 22 seconds, a 2-worker code
  test ran beside the 4 workers of the R3 run (6 processes); the short single-process analysis
  and rebuild steps also ran beside a neighbour run.
- **Independent recomputation** in the sense of PROTOCOL section 8 (by an agent that did not
  write the pipeline) has not been done; `check_headline_numbers.py` is by the same author.
- The specification is a plan that the coordinator copies into `PROTOCOL.md` as Amendment 1
  later; this folder cites the plan file and its checksum.

## 11. Amendment 3: sets R2b and R4, S2 registered beside S4

Written 25 December 2026. Specification: `notes/08_amendment_3_replication_extension.md`,
implemented as written; every number of it is in `config_amendment3.json` (SHA-256
`4eebaa36...d1ce`). Still iteration round 2 of 4; no lock-box opening is used; nothing under
`results/080_lockbox/` was read, listed or changed; `RFI_UNSEAL_LOCKBOX` was never set; no
lock-box subset was loaded. Wording as in the head of this file: "regular" means "regular for N
periods at distance rho by the indicators of `rfi.neighbourhood`"; `stable` in a file or column
is the code of labeller A (linearly stable for perturbations in the plane). No novelty claim is
made. Every number below is **computed here** unless tagged [read].

**The specification file changed while this section's runs were going on.** The file read and
implemented (before any measurement) has SHA-256 `21b21309...483d`, which is the value in the
config. At 09:44:43 GMT (file time; the same second as `PROTOCOL.md`, into which the amendments
were entered, logbook entry 8) its date line was changed, not by this experiment: "10:05 GMT"
became "09:26 GMT (file time)". The file now has SHA-256 `11e985a1...ebd5`. Putting the old date line back reproduces
`21b21309...483d` exactly, so no number, set or rule differs between the two versions.

### 11.1 Result in brief

Conditions for each of S2 and S4, per set, primary label, final horizon: (a) Spearman(score,
rho_50) - Spearman(S0, rho_50) at least 0.10 with its 95 % bootstrap lower bound above 0; (b)
the 95 % bootstrap lower bound of Spearman(score, rho_50) above 0. A set is uninformative with
fewer than 30 orbits or more than one third censored. Source of every number:
`results/090_replication/analysis_amendment3/summary.json` (`tables.md` is the machine-written
form).

| Set | Score | n | rho_50 inside / below / above | Censored share | Spearman(S0, rho_50) | Spearman(score, rho_50) | score - S0 | (a) | (b) | Verdict of the set |
|---|---|---|---|---|---|---|---|---|---|---|
| R2b Sofia, distinct orbits | S2 | 101 | 93 / 8 / 0 | 0.079 | -0.281 [-0.448, -0.107] | 0.425 [0.227, 0.593] | 0.706 [0.453, 0.940] | holds | holds | **met** |
| R2b | S4 | 101 | 93 / 8 / 0 | 0.079 | -0.281 [-0.448, -0.107] | 0.114 [-0.097, 0.309] | 0.395 [0.205, 0.583] | holds | does not hold | **not met** |
| R4 development mass family | S2 | 48 | 48 / 0 / 0 | 0.000 | -0.209 [-0.541, 0.101] | 0.940 [0.879, 0.965] | 1.148 [0.832, 1.454] | holds | holds | **met** |
| R4 | S4 | 48 | 48 / 0 / 0 | 0.000 | -0.209 [-0.541, 0.101] | 0.932 [0.864, 0.962] | 1.141 [0.830, 1.444] | holds | holds | **met** |

Overall, by the rule of the specification ("replicated for a score when (a) and (b) hold for
that score on both R2b and R4; on one of the two: replicated on one further family set;
otherwise not replicated"):

- **S2: replicated** (met on R2b and on R4).
- **S4: replicated on one further family set** (met on R4; not met on R2b, where condition (b)
  does not hold).
- Under the rule of Amendment 1: "not replicated under the rule of Amendment 1 (R1
  uninformative)" [read, specification; nothing is computed for it].

The same conditions with the departure bound off (reported beside the verdicts; enters no rule):

| Set | Score | rho_50 inside / below / above | Spearman(S0, rho_50) | Spearman(score, rho_50) | score - S0 | (a) | (b) | Reading |
|---|---|---|---|---|---|---|---|---|
| R2b | S2 | 95 / 6 / 0 | -0.384 [-0.527, -0.215] | 0.573 [0.404, 0.692] | 0.957 [0.768, 1.113] | holds | holds | met |
| R2b | S4 | 95 / 6 / 0 | -0.384 [-0.527, -0.215] | 0.154 [-0.051, 0.345] | 0.538 [0.366, 0.700] | holds | does not hold | not met |
| R4 | S2 | 48 / 0 / 0 | -0.209 [-0.526, 0.116] | 0.940 [0.880, 0.965] | 1.148 [0.822, 1.444] | holds | holds | met |
| R4 | S4 | 48 / 0 / 0 | -0.209 [-0.526, 0.116] | 0.932 [0.867, 0.964] | 1.141 [0.830, 1.437] | holds | holds | met |

The earlier sets under the same two conditions, from their stored outputs (**for reference; not
part of the new rule**; the 174 numbers of the stored analysis of R2 and R3 that are recomputed
for this table equal the stored ones, largest difference 0.0):

| Set | Label | Score | n | Censored share | Spearman(S0, rho_50) | Spearman(score, rho_50) | score - S0 | (a) | (b) | Reading |
|---|---|---|---|---|---|---|---|---|---|---|
| R2 (40 records, 25 orbits) | primary | S2 | 40 | 0.075 | -0.247 [-0.519, 0.076] | 0.257 [-0.086, 0.561] | 0.504 [0.014, 0.924] | holds | does not hold | not met |
| R2 | primary | S4 | 40 | 0.075 | -0.247 [-0.519, 0.076] | 0.219 [-0.112, 0.517] | 0.466 [0.109, 0.771] | holds | does not hold | not met |
| R2 | departure off | S2 | 40 | 0.000 | -0.548 [-0.734, -0.301] | 0.423 [0.096, 0.660] | 0.971 [0.591, 1.258] | holds | holds | met |
| R2 | departure off | S4 | 40 | 0.000 | -0.548 [-0.734, -0.301] | 0.180 [-0.165, 0.471] | 0.728 [0.410, 1.012] | holds | does not hold | not met |
| R3 | primary | S2 = S4 | 48 | 0.688 | -0.491 [-0.677, -0.271] | 0.362 [0.115, 0.577] | 0.852 [0.493, 1.167] | holds | holds | uninformative (33 of 48 censored) |
| R3 | departure off | S2 = S4 | 48 | 0.688 | -0.491 [-0.673, -0.253] | 0.362 [0.099, 0.580] | 0.852 [0.468, 1.169] | holds | holds | uninformative (33 of 48 censored) |

So the verdict "met" that R2 had under Amendment 1's bar (difference only) would read "not met"
for both scores under Amendment 3's conditions with the primary label.

### 11.2 What a reader of these verdicts needs

1. **R4 is a fresh sample of the family on which the scores were developed**, not a new family.
   `liliao_large/roadmap_case2` is the family of the pilot (experiment 070), where S4 was chosen;
   the 48 orbits here were not measured before (section 11.6), but masses, topology and the
   rotation angle are those of the pilot's family. The pilot's rank correlations under the
   primary label were 0.91 for S2, 0.87 for S4 and 0.56 for S0 [read, PROTOCOL section 5]; here
   0.94, 0.93 and -0.21. The 48 orbits lie on one smooth surface of a mass grid of step 0.1 and
   are not independent; the bootstrap treats them as if they were.
2. **On R2b the rank correlation of S2 is moderate**: 0.43 [0.23, 0.59], against 0.94 on R4 and
   0.89 on the opened family [read, specification]. Condition (a) is large there (0.71) in part
   because S0 ranks the measured radius backwards (-0.28 [-0.45, -0.11]). Condition (b) is the
   one that carries weight: it holds for S2 and not for S4.
3. **R2b is close to one family.** 97 of its 101 orbits have the family `EQ-FIG8` in the orbit
   index (equal masses, zero angular momentum: the figure-eight and its satellites); 3 are in
   `EQ-E-*` families and 1 (`hristov-stab971-0002`) is the equal-mass orbit of the opened family
   `LL-NH` (the index lists it also as `liliao_large:nonhier135445:1.000_1.000`; whether opening
   1 sampled that record was not looked up). The interval is a bootstrap over orbits that
   treats them as independent.
4. **25 of the 101 orbits of R2b had been measured in R2**, and R2's result was known when the
   amendment was written (the specification says so). On the 76 orbits with no earlier
   measurement: S2 0.512 [0.316, 0.662], S2 - S0 0.879 [0.640, 1.064] (both conditions hold);
   S4 0.018 [-0.223, 0.254] (condition (b) does not hold). On the 25 others n is below 30.
   Descriptive; enters no verdict.
5. **S4 is not a function of the orbit on R2b.** 59 of the 101 orbits are listed twice among
   the 160 eligible records (two starting states). Within those pairs S0 agrees to 3.3e-4
   relative and S2 to 8.9e-4, while S3 differs by a factor up to 264 (median 4.3) and S4 by
   more than 1 % in 40 pairs (factor up to 222, median 3.0). S4 equals S3 (not S2) for 67 of the
   101 registered records. The registered record is the first by id, as specified. With the
   scores of the other record instead (same rho_50): S4 0.125 [-0.088, 0.325], S4 - S0 0.405
   [0.219, 0.595], reading again "not met"; S2 unchanged (0.425).
6. **Short horizon on R2b, and rho_50 still moves with it.** 99 of the 101 orbits are followed
   for the floor of 300 periods (1 for 382, the figure-eight for 1,000). Of the 23 records that
   R2 followed for 100 periods and R2b for 300 with the same reference state and the same
   neighbour draws, 19 have rho_50 inside the ladder at both horizons; of these 13 have a
   smaller rho_50 at 300 periods, 5 the same and 1 a larger one. Three of the 23 moved by more
   than half a decade (`0199`: 1.4e-2 to 5.5e-5; `0123`: 4.7e-4 to below the ladder; `0034`:
   4.5e-4 to 3.8e-5). Inside R2b, between the mid horizon (150 periods) and the final one,
   rho_50 is smaller for 46 orbits, equal for 53, larger for 2, and 4 moved by more than half a
   decade. The readings of (a) and (b) are the same at the mid horizon (S2 0.375 [0.177,
   0.549]; S4 0.073 [-0.136, 0.273]). A measured rho_50 here is "for 300 periods", not a limit.
7. **Dependence on the label.** R2b: the departure bound changes rho_50 for 20 of 101 orbits
   and the censored count from 8 to 6; S2 goes from 0.425 to 0.573 and the readings stay. R4: 4
   neighbours of 6,912 are labelled "departed" and no rho_50 changes. The label with the drift
   test (PROTOCOL section 2: "reported beside every result") is not computed in this
   experiment; the specification asks for the primary label and the departure-off label.
8. **Censoring.** R2b: 8 orbits have a regular share below 1/2 already at rho = 1e-5 (primary
   label) and enter the rank correlation as one tie at 3.3e-6; 4 of them are orbits that R2
   had measured. R4: none; all 48 values lie between 2.7e-4 and 1.2e-2 (1.6 decades, 35
   distinct values).
9. **Duplicates.** R2b has one record per `orbit_id` of the index (101 distinct ids; no two
   consecutive orbits with equal T*). The identity of Sofia records in the index rests on their
   T* strings (`identity_basis = sofia_tstar_string`, experiment 012). R4: 48 distinct
   `orbit_id`.
10. **The scale-free period as a third variable** (descriptive; the specification names no such
    baseline). R2b: Spearman(T*, rho_50) = 0.016 [-0.182, 0.212]; partial rank correlation of
    S2 with rho_50 given T* 0.481 [0.297, 0.619]; of S4 0.127 [-0.088, 0.328]. R4:
    Spearman(T*, rho_50) = -0.624 [-0.821, -0.363]; partial rank correlation given T*: S2 0.904
    [0.755, 0.951], S4 0.910 [0.784, 0.954], S0 0.179 [-0.131, 0.417].
11. **Finite sample per orbit.** 16 neighbours per rung (a share of 1/2 is 8 of 16), half-decade
    rungs, double precision at tolerance 1e-18, no re-check at another tolerance or precision.

### 11.3 Files added or changed for Amendment 3

| File | What |
|---|---|
| `config_amendment3.json` (new) | every number of the specification and of the task: the two sets, seed 20261226, horizons, the closure bound 1e-6, the CPU budget 60 h, 8 workers at niceness 5, conditions (a) and (b), the rule, the bootstrap. `config_replication.json` is unchanged (the folders of R2 and R3 refuse another config) |
| `replication_lib.py` (extended) | set names `R2b`, `R4`; the worker ceiling is read from the config (`max_workers`, at most 8; 4 without the key, as before); `r2_prep_work` accepts `closure_refine_above: null` (never refine) and `closure_exclude_above` (the "followable" flag); `neighbour_cpu_seconds`, `next_batch` (the budget-limited run); `default_config` |
| `prepare_sets.py` (extended) | `prepare_r2b`, `prepare_r4`, the descriptive check `earlier_neighbour_orbits`; R1, R2, R3 code paths unchanged |
| `run_neighbours.py` (extended) | the two sets; the run in batches under the CPU budget and `budget.json`; `--budget-cpu-hours` for code tests in another output root |
| `analyse_amendment3.py` (new) | the analysis of this section; imports `load_set`, `rung_table`, `write_csv` from `analyse_replication.py`, which is unchanged |
| `check_headline_amendment3.py` (new) | second computation of the point values with re-typed rules, and the bootstrap repeated with another random stream |

`analyse_replication.py`, `check_headline_numbers.py`, `check_analysis_against_080_smoke.py`,
`config_replication.json` and `config_smoke.json` have the checksums they had before this
extension. The three extended scripts differ from the versions that produced R2 and R3; the R2
and R3 folders and `results/090_replication/analysis/` were not reopened or rewritten (22 files
with the two logs of those runs, SHA-256 equal before and after), and `analyse_amendment3.py` recomputes 174 numbers of the
stored R2 and R3 analysis from their stage outputs with largest difference 0.0 (section 11.10).

### 11.4 How to run

From the investigation root. The scripts set their own niceness to 5 (config) and refuse more
than 8 worker processes; the commands carry `nice -n 5` as well. `config_amendment3.json` is the
default config of the sets R2b and R4 and of `analyse_amendment3.py`.

```
# R4 (development tier)
nice -n 5 .env/bin/python experiments/090_replication/prepare_sets.py R4
nice -n 5 .env/bin/python experiments/090_replication/run_neighbours.py R4
# R2b (validation tier; needs its row of results/registry.csv, which is there)
nice -n 5 .env/bin/python experiments/090_replication/prepare_sets.py R2b
nice -n 5 .env/bin/python experiments/090_replication/run_neighbours.py R2b
# analysis (R2b and R4; R2 and R3 from their stored outputs for reference)
nice -n 5 .env/bin/python experiments/090_replication/analyse_amendment3.py
nice -n 5 .env/bin/python experiments/090_replication/check_headline_amendment3.py
```

**Resuming.** As in section 3: start the same command again. Finished jobs are skipped, lines
with status "error" are retried, `set.json` and `budget.json` are rebuilt from the job files.

**Seeds.** 20261226: the shuffle of the R4 candidates
(`numpy.random.default_rng(20261226).permutation` of the sorted ids). 20261224: the neighbour
draw (`o3.run.base_seed` of the frozen config, neighbours k = 0..15 of each rung) and the
bootstrap (`lockbox_lib.stable_rng(20261224, "090:<SET>:graded:<label>@<horizon>")`, 2,000
replicates). R2b uses no random selection.

**The CPU budget of R2b.** `prepare_sets.py R2b` prints the cost estimate (model of experiment
050, section 10, every neighbour alive to the end). `run_neighbours.py R2b` runs the orbits in
the order of the set (increasing T*, ties by id) in batches of consecutive orbits (at most 8;
fewer when the estimate of the batch exceeds what is left of the budget) and starts no batch
once the CPU seconds that the workers measured (integration + indicators, summed over
`neighbours.jsonl`) reach 60 CPU hours. The specification arms this stop when the estimate
exceeds 60 CPU hours; the code arms it always, as a ceiling. `budget.json` lists the measured
and the unmeasured orbits; the analysis uses the measured ones and says so.

### 11.5 Readings of the specification that the code fixes

None was chosen after looking at an outcome it affects.

1. **R2b, eligible records.** As R2 (reading 5 of section 4): stored records with label verdict
   `stable` whose stored twist has status "ok" after `rfi.normal_form.apply_thresholds` with the
   frozen thresholds: 160 (the script refuses another count).
2. **R2b, distinct orbits.** `orbit_id` of each of the 160 records from
   `data/derived/orbit_index.parquet` (checksum in the config; the script refuses when a record
   is missing); the record with the smallest id (string order; the ids are zero-padded) of each
   `orbit_id`. Set order: (`given.T_star`, id).
3. **R2b, reference state.** The catalogue state in double precision, never refined
   (`closure_refine_above: null`). R2's code would have refined above 1e-9; no R2b state
   exceeds 1e-9 (largest 3.1e-10), so both readings give the same states. The closure after one
   period (`rfi.dynamics.closure_error`) is stored; above 1e-6 an orbit is listed in `set.json`
   as "not followable in double precision" and gets no neighbour. Count: **0**.
4. **R2b, horizon.** N = max(300, round(9238 / T*)) with Python's `round`; mid horizon N // 2.
   N is 1,000 (the figure-eight; mid 500), 382 (1 orbit; mid 191) and 300 (99 orbits; mid 150).
5. **R2b, scores.** `rfi.normal_form.scores` on the stored twist with thresholds applied; S0 is
   the rung-0 margin stored by experiment 061 (labeller A, catalogue state), as in R2. Equal to
   the `scores_raw` stored by experiment 061 (largest relative difference 0.0). Computed by
   `prepare_sets.py R2b` at 09:33 GMT; the first R2b neighbour ran at 09:35 (a code test, see
   section 11.10) and the run of the set started at 09:52.
6. **R2b, budget.** The estimate (43.4 CPU hours) is below 60, so the specification's stop did
   not apply and all 101 orbits were run, in order of increasing T*. The stop was armed all the
   same as a ceiling (section 11.4) and was not reached (18.30 CPU hours).
7. **R4, candidates.** Ids with verdict `stable` in
   `results/labels_rung0/liliao_large__roadmap_case2.jsonl` (checksum in the config; its ids
   must equal the ids of the catalogue subset) that occur in neither `sample.json`: every orbit
   of the two samples is excluded, whatever its stratum.
8. **R4, the draw.** Sorted ids (as strings) shuffled with
   `numpy.random.default_rng(20261226).permutation` of the indices; the shuffled list is walked.
   The same order results from `shuffle` of the list and from `permutation` of the id array
   (checked, `set.json`, `checks.shuffle_forms_agree`).
9. **R4, preparation.** The code of R3 (`walk_set`): frozen `label_work` (labeller A, rung 0)
   and frozen `prep_work` for the walked orbits; the record goes to the workers through
   `slim_rec`, which passes its own `relative_rotation` on. "Computable twist" as reading 2 of
   section 4. S0 is the rung-0 margin of the state used (the refined state), as in R3.
10. **Verdict of a set for a score.** "Uninformative" takes precedence (as in experiment 080);
    otherwise "met" when (a) and (b) hold, else "not met". Read under the primary label at the
    final horizon. In (a) both parts are required: the point difference at least 0.10 and the
    lower bound above 0.
11. **Overall rule.** A set counts for a score when its verdict is "met". An uninformative set
    would count as "the conditions do not hold on it" and the output would say that it was
    uninformative; this case did not occur.
12. **Bootstrap.** Percentile intervals, 2,000 replicates, orbits of a set resampled as one
    group, random stream `stable_rng(20261224, "090:<SET>:graded:<label>@<horizon>")`: the
    stream of `analyse_replication.py`, so the reference numbers of R2 and R3 are the stored
    ones. One replicate gives all rank correlations and all differences of a set.
13. **Censored values** at smallest rho / 3 and largest rho x 3, as before.

### 11.6 Selection

**R4** (`R4/set.json`). 35,895 records; 16,739 with verdict `stable` in the label file. Pilot
sample: 72 orbits, 32 of them linearly stable; smoke-test sample: 27 orbits, 12 linearly stable;
together 94 distinct orbits, 40 linearly stable. Candidates: 16,699. The first 48 orbits of the
walk all have twist status "ok" (64 were computed, as one pool). All 48: verdict `stable` from
the frozen worker here, margin equal to the stored one (largest relative difference 0.0);
refined with the half-period equations and accepted, largest closure of the states used
2.7e-13; relative rotation 0.0105056462558377 in every record and in every state used; 48
distinct `orbit_id`; none in a sample of the pilot or the smoke test; none among the orbits
with neighbour results in `results/050_o3_dev/runs*.jsonl` or
`results/071_regular_pilot_verify/*neighbours.jsonl`. Masses m1 2.5 to 26.2, m2 1.8 to 35.9,
m3 = 1. Scores: S0 3.0e-4 to 2.8e-2, S2 1.0e-7 to 3.0e-4, S3 2.7e-7 to 1.1e-4; S4 = S2 for 12
orbits and S4 = S3 for 36.

**R2b** (`R2b/set.json`). 971 records: 761 undecided at rung 0, 210 with verdict `stable`, of
which 160 with twist status "ok" and 50 "ill_conditioned". The 160 records are **101 distinct
orbits** (59 listed twice, 42 once). T* 9.2377 to 794.4080. Closure of the catalogue states
after one period 8.3e-15 to 3.1e-10 (median 2.8e-12; 78 above 1e-12, none above 1e-9); **0
orbits not followable in double precision**; none refined. Steps per period of the reference
orbits 76 to 7,698. Scores: S0 1.9e-6 to 1.17, S2 6.1e-15 to 3.5e-4, S3 6.0e-17 to 1.1e-3;
S4 = S2 for 34 orbits and S4 = S3 for 67. 25 of the 101 are the orbits of R2 (the registered
record is in each case one that R2 measured); 76 have no measurement in R2. Other listings of
the same orbits (identity columns of the index only; `checks.same_orbit_in_other_subsets`): 55
of the 101 orbits occur in a development-tier subset, 10 in another validation subset, 1 in the
lock-box family (item 3 of section 11.2); the only one with earlier neighbour results in the
files checked is the figure-eight (`bench-figure8-refined` in `results/050_o3_dev/runs.jsonl`).

### 11.7 Measurement of R4: 48 orbits, 2,000 periods (mid 1,000)

6,912 neighbour runs: 4,492 reached 2,000 periods, 1,397 ended in an escape, 1,023 in a close
approach. Largest relative energy error 1.6e-9, for one neighbour that ended in an escape;
among the neighbours that reached the horizon 5.9e-10 (threshold 1e-9); none labelled
unreliable.

| rho | regular / departed / chaotic / escape / close approach (of 768), primary label | regular share: median, min, max | orbits with share at least 1/2 |
|---|---|---|---|
| 1e-5 | 766 / 2 / 0 / 0 / 0 | 1.000, 0.875, 1.000 | 48 |
| 3e-5 | 767 / 1 / 0 / 0 / 0 | 1.000, 0.938, 1.000 | 48 |
| 1e-4 | 768 / 0 / 0 / 0 / 0 | 1.000, 1.000, 1.000 | 48 |
| 3e-4 | 744 / 0 / 13 / 5 / 6 | 1.000, 0.438, 1.000 | 47 |
| 1e-3 | 657 / 0 / 32 / 48 / 31 | 1.000, 0.125, 1.000 | 43 |
| 3e-3 | 401 / 0 / 63 / 206 / 98 | 0.406, 0.000, 1.000 | 22 |
| 1e-2 | 96 / 0 / 88 / 333 / 251 | 0.031, 0.000, 0.562 | 2 |
| 3e-2 | 24 / 1 / 26 / 389 / 328 | 0.000, 0.000, 0.312 | 0 |
| 1e-1 | 18 / 0 / 25 / 416 / 309 | 0.000, 0.000, 0.188 | 0 |

rho_50 is inside the ladder for all 48 orbits under both labels (2.7e-4 to 1.2e-2; 35 distinct
values); the ladder brackets this set. Between the mid and the final horizon rho_50 is smaller
for 25 orbits, equal for 22, larger for 1; the largest change is 0.20 decade.

| Quantity | primary label, final horizon (the verdicts) | departure bound off | primary, mid horizon |
|---|---|---|---|
| S0 | -0.209 [-0.541, 0.101] | -0.209 [-0.526, 0.116] | -0.208 [-0.541, 0.125] |
| S1 | -0.100 [-0.430, 0.204] | -0.100 [-0.435, 0.224] | -0.108 [-0.437, 0.210] |
| S2 | 0.940 [0.879, 0.965] | 0.940 [0.880, 0.965] | 0.939 [0.879, 0.967] |
| S3 | 0.871 [0.771, 0.923] | 0.871 [0.767, 0.923] | 0.873 [0.773, 0.926] |
| S4 | 0.932 [0.864, 0.962] | 0.932 [0.867, 0.964] | 0.930 [0.858, 0.961] |
| S5 | -0.632 [-0.801, -0.379] | -0.632 [-0.800, -0.383] | -0.627 [-0.794, -0.372] |
| S2 - S0 | **1.148 [0.832, 1.454]** | 1.148 [0.822, 1.444] | 1.148 [0.812, 1.454] |
| S4 - S0 | **1.141 [0.830, 1.444]** | 1.141 [0.830, 1.437] | 1.138 [0.806, 1.445] |
| S3 - S0 | 1.080 [0.780, 1.373] | 1.080 [0.771, 1.367] | 1.081 [0.758, 1.379] |

(The two final-horizon columns hold the same point values; their intervals differ in the third
digit because the two bootstraps use different random streams.)

### 11.8 Measurement of R2b: 101 orbits, fixed scale-free time with a floor of 300 periods

14,544 neighbour runs: 7,871 reached the horizon, 6,575 ended in a close approach (45 %), 98 in
an escape. Largest relative energy error 7.6e-10; among the neighbours that reached the horizon
1.5e-11; none labelled unreliable.

| rho | regular / departed / chaotic / escape / close approach (of 1,616), primary label | regular share: median, min, max | orbits with share at least 1/2 | regular with the departure bound off |
|---|---|---|---|---|
| 1e-5 | 1408 / 85 / 57 / 5 / 61 | 1.000, 0.000, 1.000 | 93 | 1493 |
| 3e-5 | 1268 / 108 / 93 / 3 / 144 | 0.875, 0.000, 1.000 | 87 | 1376 |
| 1e-4 | 1038 / 109 / 143 / 3 / 323 | 0.750, 0.000, 1.000 | 68 | 1147 |
| 3e-4 | 876 / 66 / 176 / 5 / 493 | 0.625, 0.000, 1.000 | 60 | 942 |
| 1e-3 | 661 / 17 / 232 / 8 / 698 | 0.375, 0.000, 1.000 | 43 | 678 |
| 3e-3 | 518 / 1 / 184 / 14 / 899 | 0.188, 0.000, 1.000 | 30 | 519 |
| 1e-2 | 395 / 0 / 122 / 15 / 1084 | 0.188, 0.000, 0.875 | 19 | 395 |
| 3e-2 | 208 / 0 / 56 / 18 / 1334 | 0.062, 0.000, 0.562 | 2 | 208 |
| 1e-1 | 41 / 0 / 9 / 27 / 1539 | 0.000, 0.000, 0.188 | 0 | 41 |

rho_50, primary label: inside the ladder for 93 orbits (1.2e-5 to 3.4e-2), below it for 8,
above it for none; censored share 0.079; 70 distinct values. With the departure bound off: 95
inside, 6 below. The ladder brackets this set.

| Quantity | primary label, final horizon (the verdicts) | departure bound off | primary, mid horizon |
|---|---|---|---|
| S0 | -0.281 [-0.448, -0.107] | -0.384 [-0.527, -0.215] | -0.340 [-0.499, -0.167] |
| S1 | -0.168 [-0.344, 0.008] | -0.253 [-0.415, -0.076] | -0.229 [-0.397, -0.048] |
| S2 | **0.425 [0.227, 0.593]** | 0.573 [0.404, 0.692] | 0.375 [0.177, 0.549] |
| S3 | 0.084 [-0.121, 0.278] | 0.105 [-0.100, 0.295] | 0.040 [-0.161, 0.240] |
| S4 | **0.114 [-0.097, 0.309]** | 0.154 [-0.051, 0.345] | 0.073 [-0.136, 0.273] |
| S5 | 0.204 [0.021, 0.383] | 0.163 [-0.025, 0.344] | 0.196 [0.014, 0.368] |
| S2 - S0 | **0.706 [0.453, 0.940]** | 0.957 [0.768, 1.113] | 0.715 [0.453, 0.959] |
| S4 - S0 | **0.395 [0.205, 0.583]** | 0.538 [0.366, 0.700] | 0.413 [0.237, 0.605] |
| S3 - S0 | 0.365 [0.188, 0.540] | 0.489 [0.324, 0.646] | 0.380 [0.214, 0.560] |

Beside the registered analysis (`summary.json`, `sets.R2b.extras`; none enters a verdict):
the subsets by whether R2 had measured the orbit, the scores of the other record of an orbit,
and the comparison with R2 on the 25 common records are items 4, 5 and 6 of section 11.2. The
two common records with the same horizon in R2 and R2b (`0001`, 1,000 periods; `0002`, 382)
give the same 288 neighbour results in both folders, field by field.

### 11.9 Cost and run times

Machine shared with other jobs (load average 8 to 15 during these runs). 8 workers at niceness 5.

| Step | Jobs | Wall time | CPU of the jobs |
|---|---|---|---|
| prepare R4 | 64 labels + 64 prep (one pool) | 13 s | - |
| prepare R2b | 101 | 2 s | - |
| neighbours R4 | 6,912 (288 in a first start with `--first 2`, then 6,624) | 43 s + 992 s (17 min) | 2.24 h (per orbit 123 to 202 s) |
| neighbours R2b | 14,544 in 13 batches | 8,411 s (2 h 20 min) | 18.30 h (per orbit 29 to 1,293 s, median 635 s) |
| analysis (R2b, R4, and R2, R3 for reference) | one process | 49 to 54 s | - |
| `check_headline_amendment3.py` | one process | 3 s | - |

**Cost estimates, made before the neighbours were run** (`<SET>/cost_estimate.json`, printed by
`prepare_sets.py`; model of experiment 050, section 10 [read], every neighbour alive to the
end): R2b **43.4 CPU hours** for the 101 orbits, which is below the 60 CPU hours of the budget,
so no orbit was left out; measured 18.30 CPU hours (42 % of the estimate; 45 % of the
neighbours ended early). R4: 3.9 CPU hours estimated, 2.24 measured.

### 11.10 Checks made

| Check | Result |
|---|---|
| Stored analysis of R2 and R3 against the extended code (`analysis_amendment3/check_against_stored_R2_R3.json`) | 174 numbers (counts, censored shares, six rank correlations and three differences with both interval ends, three labels, two sets) recomputed from the stage outputs: largest absolute difference from `analysis/summary.json` 0.0 |
| Files of `R2/`, `R3/`, `analysis/` and the two logs of those runs | 22 files, SHA-256 equal before the extension and after the runs |
| Point values from the raw files with re-typed rules (`check_headline_amendment3.py`, `analysis_amendment3/check_headline.json`) | R2b and R4, primary label and departure bound off: n, censored share, Spearman of S0, S2, S4 and both differences equal to `summary.json` to 1e-12 |
| The bootstrap with another random stream (same script; `numpy.random.default_rng(20261224)` used directly) | (a) and (b) read the same for S2 and S4 on both sets under both labels. R2b, primary: S2 [0.232, 0.591] against [0.227, 0.593]; S4 [-0.087, 0.330] against [-0.097, 0.309] |
| Resume | all four stage commands started again after the runs: prepare R4 `0 / 128`, prepare R2b `0 / 101`, neighbours R4 `0 / 6912`, neighbours R2b `0 / 14544` (jobs run now / skipped); `set.json`, `prep.jsonl`, `neighbours.jsonl`, `cost_estimate.json` of both sets byte-identical before and after; the analysis run again gives the same `summary.json` apart from two time stamps |
| Budget stop (code test in `results/090_replication/smoke_amendment3/`, `--budget-cpu-hours 0.05`) | three batches of one orbit each, then "the budget is spent (0.08 of 0.05 CPU hours)"; `budget.json` lists the 3 measured and the 98 unmeasured orbits. This test measured the R2b orbits `0001`, `0002`, `0004` at 09:35, before the run of the set; its 432 neighbour results are identical to those of the run |
| Determinism across folders | the two records that R2 and R2b ran with the same horizon: 288 neighbour results identical |
| Scores before neighbours | `prepare_sets.py` wrote the scores of R4 at 09:32:50 and of R2b at 09:33:11; the first neighbour of R4 started at 09:34:11, of R2b at 09:35:08 (code test) |
| Frozen files | `shasum -a 256 -c experiments/080_lockbox/FREEZE_MANIFEST.txt` after the runs: 35 lines OK; `PROTOCOL.md` differs, because the coordinator entered the amendments in it at 09:44 (logbook entry 8). No file of the manifest was written by this experiment; no `__pycache__` was created beside the frozen files |
| Registry | one row appended to `results/registry.csv` for R2b before `hristov/stab971` was loaded for it; the seven earlier lines are unchanged |

### 11.11 Output files (`results/090_replication/`)

| Path | Content |
|---|---|
| `R4/`, `R2b/` | as section 9: `config_used.json`, `labels.jsonl` (R4: 64 walked orbits), `prep.jsonl`, `set.json`, `cost_estimate.json`, `neighbours.jsonl`, `stages.jsonl`; `R2b/budget.json` (budget, CPU spent, orbits measured and not measured, why the run ended) |
| `analysis_amendment3/summary.json` | every number of this section: per set and label the rho_50 codes, rank correlations, differences, conditions, verdicts; `overall`; per orbit the shares and rho_50; `sets.R2b.extras`; `period_check` |
| `analysis_amendment3/tables.md` | the machine-written tables, with the per-orbit tables |
| `analysis_amendment3/orbit_table_<SET>.csv` | one line per orbit: scores, rho_50 and code under the three label and horizon variants, shares per rung (R2b, R4, and R2, R3 again) |
| `analysis_amendment3/fig_<SET>.png` | S2, S4 and S0 against rho_50 on log axes, primary label (R2b, R4; R2, R3 for reference) |
| `analysis_amendment3/check_against_stored_R2_R3.json`, `check_headline.json` | section 11.10 |
| `logs/prepare_R4.log`, `prepare_R2b.log`, `neighbours_R4.log`, `neighbours_R2b.log`, `analysis_amendment3.log`, `check_headline_amendment3.log` | console output |
| `smoke_amendment3/` | the budget code test (`R2b`) and a provisional analysis made while R4 was running (`analysis_provisional`) |

`results/090_replication/analysis/` (Amendment 1) was not written to.

### 11.12 Limits and things not verified

- **What "replicated" rests on.** For S2: one fresh sample of the development family (R4, where
  the scores were designed) and one set that is almost one family (R2b, 97 of 101 orbits),
  where the rank correlation is 0.43 and a quarter of the orbits had been measured before the
  rule was written. For S4: R4 only. The words are those of the specification's rule; they
  describe measured rank correlations of finite-time quantities on these sets and nothing
  beyond them.
- **Measured quantities are finite-time and finite-sample**: 300 periods for 99 of the 101
  orbits of R2b, 2,000 for R4; 16 neighbours per rung; half-decade rungs; double precision; no
  re-check at another tolerance or at 113 bits; no drift test in the label. Section 11.2, item
  6, shows that rho_50 of the Sofia orbits still falls between 100, 150 and 300 periods.
- **Intervals** are percentile bootstrap intervals over orbits treated as independent. They do
  not cover the dependence inside a family, the choice of record (S3, S4 on R2b) or the
  neighbour draw.
- **Both labels come from the same neighbour runs**; a set measured again with other neighbour
  seeds was not made.
- **Things seen before the runs ended.** A provisional analysis of the first 9 orbits of R4 was
  made at 09:38 while the R4 run was going on (to test the analysis script; kept in
  `smoke_amendment3/analysis_provisional`). No selection, score, threshold or rule was changed
  after it. After the first complete analysis two things were added to the analysis script:
  the descriptive period check (section 11.2, item 10) and table labels; the verdict code did
  not change after the data were complete.
- **Code changed after folders were started** (recorded in each `config_used.json`):
  `run_neighbours.py` received the budget code after both sets had been prepared and before any
  neighbour ran (file time 09:34:10); `analyse_amendment3.py` and
  `check_headline_amendment3.py` were written during the runs. `prepare_sets.py`,
  `replication_lib.py` and `run_neighbours.py` did not change after the first neighbour run.
- **Worker rule.** 8 workers at niceness 5. Once, for 29 seconds, the provisional analysis (one
  process) ran beside the 8 workers of the R4 run. Short single-process inspections (checksums,
  reading JSON files, log tails) also ran beside the neighbour runs.
- **Never executed on real data:** the stop by the budget (only the code test); the listing of
  an orbit as not followable (none exceeded the bound); the refinement of a Sofia state; the
  rule's branches "not replicated" and "undetermined", and an uninformative set of the new
  rule; the enlargement of the R4 walk's pool (the first 48 walked orbits sufficed).
- **Not checked:** whether the lock-box record that is the same orbit as `hristov-stab971-0002`
  was among the orbits sampled in opening 1 (that folder was not read). The result folders of
  experiments 082 to 084 hold no id of `roadmap_case2` and no id of `hristov-stab971` (text
  search of the file contents only; nothing of them was loaded or used).
- **Independent recomputation** in the sense of PROTOCOL section 8 (by an agent that did not
  write the pipeline) has not been done; `check_headline_amendment3.py` is by the same author.
