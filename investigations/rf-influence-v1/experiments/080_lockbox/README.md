# Experiment 080: the pipeline for opening 1 (sealed family `liliao_large/nonhier135445`)

Written 24 December 2026. Units: G = 1. **Data tier used here: development only.** Everything in
this folder was written and tested on `liliao_large/roadmap_case2` (35,895 orbits, theta =
0.0105 rad) and on one theta = 0 orbit generated here from it. No lock-box subset was loaded and
`RFI_UNSEAL_LOCKBOX` was never set; the scripts were started on the sealed subset name only to
confirm that they refuse before loading anything (section 2).

The specification is `PROTOCOL.md` version 1.0 in its state of 24 December, after the
coordinator's revision that followed experiment 071 (64 orbits per linearly unstable stratum, the
exact bound of bar (ii), the departure-bound sensitivity rows, baselines refitted in the
bootstrap). Where that text differs from the task statement that created this folder ("up to 32
per stratum"), the protocol was followed.

Wording: "regular" always means "regular for N periods at distance rho by the indicators of
`rfi.neighbourhood`". "Linearly stable" and "linearly unstable" are verdicts for perturbations
in the plane. The verdict codes `stable` / `unstable` in the files are those codes and nothing
more. No novelty claim is made. Every number in sections 5 to 8 is **computed here**; the file
that holds it is named with it. Numbers tagged [read] are quoted from another file of the
campaign.

**Status: frozen on 24 December 2026 (`LOGBOOK.md` entry 6).** The files were frozen when the
coordinator wrote the SHA-256 of `FREEZE_MANIFEST.txt` into the logbook (section 9). This
README is not in the freeze manifest. Three statements of it were corrected on 25 December
2026 (`notes/11_completeness_review.md`, finding 12): this status line, the worker count in
section 1 and the note on resuming in section 1. Everything else is the text of 24 December,
written before the opening; what was run on the sealed family is in `REPLICATION.md`
section 7.

## 1. How to run at the opening

From the investigation root, one command. The environment variable is set by the coordinator to
the token of the logbook entry of the opening; nothing in this folder sets it.

```
RFI_UNSEAL_LOCKBOX=<token of the logbook entry> \
  bash experiments/080_lockbox/run_all.sh liliao_large nonhier135445 results/080_lockbox/liliao_large__nonhier135445
```

- `run_all.sh SOURCE SUBSET OUT_DIR [CONFIG]`; the config defaults to `config_lockbox.json`.
- It first runs `verify_freeze.py`: for a subset outside the development tier the run is refused
  when any file listed in `FREEZE_MANIFEST.txt` differs from its checksum there, or when the
  manifest is missing.
- Then, in order: `run_regular_test.py` (stages A to G and the flags), `postfreeze.py` (targets,
  generate, score), `analyse_lockbox.py` (stage H). The last lines printed are the verdict table.
- **Resuming:** start the same command again. Finished jobs (one JSON line each) and finished
  stages are skipped; jobs that ended in an error are retried. Each script ends with a line
  `RESUME SUMMARY ... jobs run now N, already done and skipped M`. A run folder refuses a config
  whose SHA-256 differs from the one it was started with.
  **After Amendment 2 do not restart `run_all.sh` on the run folder of opening 1; see
  `REPLICATION.md` section 7.** The post-freeze stage "generate" has no mark for "done": it
  runs every target that is not yet in `generated.jsonl`, so a restart would continue over the
  rest of the 4,226 lattice targets (about 100 CPU hours for the whole lattice,
  `notes/07_amendment_2_postfreeze_subset.md`). The freeze check also refuses the run now,
  because `PROTOCOL.md` carries the amendments. Both statements were read in the code and not
  executed. Resuming as described here holds for stages A to G.
- A row of `results/registry.csv` and the logbook entry are the coordinator's (this folder writes
  neither).
- Workers: 10 for neighbour integrations and 6 for everything else (`workers` in
  `config_lockbox.json`; `PROTOCOL.md`, Amendment 0). The smoke test of section 5 ran on 6.
- Seeds: `seed` 20261224 (sample, mode-wise angles, re-check choice), `o3.run.base_seed`
  20261224 (32 neighbours per rung), `o3.extra.base_seed` 20261225 (the 32 extra neighbours at
  rho = 1e-4), `analysis.bootstrap_seed` 20261224. Every result is a function of (config,
  catalogue, code).

## 2. The refusal on a sealed subset (tested; nothing was loaded)

| Command (without `RFI_UNSEAL_LOCKBOX`) | Result |
|---|---|
| `run_regular_test.py --source liliao_large --subset nonhier135445 ...` | `REFUSED before loading: liliao_large/nonhier135445 has tier 'lockbox' ...`, exit code 1, no output folder created |
| `postfreeze.py --source liliao_large --subset nonhier135445 ...` | `REFUSED before loading: liliao_large/nonhier135445 has tier 'lockbox'. Post-freeze orbits are generated from a sealed family only after an authorised opening ...`, exit code 1, no output folder created |
| `run_all.sh liliao_large nonhier135445 <folder>` | `REFUSED before loading: liliao_large/nonhier135445 has tier 'lockbox'. ... Nothing was loaded, computed or written.` (from `verify_freeze.py`, the first step), exit code 1, no output folder created; the same for `spatial10059` |

Also refused in the same way: `liliao_planar/unequal1349`, `hristov/free24582` (lock-box) and
`hristov/stab971` (validation). The tier is read from the table of `rfi.catalog` before any
catalogue file is opened. `rfi.labels.label_record` refuses lock-box records on its own as well.
Not executed, because it is reached only with the variable set: the refusal of a sealed subset
when a frozen file differs from `FREEZE_MANIFEST.txt` (the same comparison printed its warning
in development mode).

## 3. What each stage writes

Run folder `OUT_DIR/` (one family):

| Stage (task letter) | Script | Writes | Content |
|---|---|---|---|
| labels (A) | `run_regular_test.py` | `labels.jsonl`, `labels_summary.json` | labeller A at rung 0 (`rfi.labels.label_record`, `max_rung = 0`) for every orbit: verdict, margin, error estimate, `margin_rho` = min(2 - \|rho_1\|, 2 - \|rho_2\|), (a, b) of the last run and of the run before it, closure, largest multiplier |
| sample (B) | same | `ladder.jsonl`, `sample.json` | strata populations (stage A), the sample (seed 20261224; up to 32 per linearly stable stratum, 64 per linearly unstable stratum, 32 undecided), the ladder to 113 bits (`max_rung = 2`) for sampled undecided orbits and their re-assignment, the label of record and S_bin of every sampled orbit, block edges and block of each orbit |
| labeller_b (C) | same | `labeller_b.jsonl` | labeller B (`rfi_b.labeller.label_record`) on every sampled orbit |
| prep (D) | same | `prep.jsonl` | closure, refinement (every try), the refined state (the reference state of all neighbour draws), its rung-0 label, twist result with status, scores S0 to S5 (missing with a status when the twist is not computable), orbit scales, baseline features |
| neighbours (E) | same | `neighbours.jsonl` | one line per neighbour: 9 rungs x 32 (ids `...|iso|r<j>|k<k>`), plus 32 at rho = 1e-4 from the second seed stream (ids `...|isox|r2|k32` to `k63`); status, stop time, energy error, drift, MEGNO and excursion at both horizons |
| recheck (E) | same | `recheck_tol.jsonl`, `recheck_mp.jsonl` | every fourth neighbour index at tolerance 1e-15; 4 neighbours at rho = 1e-4 and 1e-3 of 2 % of the orbits (seeded draw among those with S_bin = 1) at 113 bits for 500 periods, each with a double-precision twin |
| conversion | same | `conversion.jsonl` | normal-form amplitudes of the first-stream neighbours (kept from the pilot; no bar uses it) |
| modewise (E) | same | `modewise.jsonl` | the mode-wise draw: 3 orbits per linearly stable stratum, three types, 9 rungs, 16 neighbours per rung and type |
| hcompress (F) | `stage_hcompress.py` | `hcompress.jsonl` | C1-K for K = 0, 4, 8, 16, 32, 64, clock exponent 1.5: margin, predicted verdict, overflow, table convergence |
| hboundary (G) | `stage_hboundary.py` | `hboundary.json`, `hboundary_predictions.npz` | P1 at 30, 100, 300, 1,000 anchors (anchors, skipped anchors, leave-one-out diagnostics, confusion, boundary error, margin strata) and every label-only baseline on the same anchors; P1's fitted (a, b, margin) for every orbit |
| flags | `run_regular_test.py` | `flags.json` | the catalogue's stability flags (only when the loader is unsealed); read by the flag audit and by nothing else |
| - | same | `config_used.json`, `stages.jsonl`, `stage_done/` | config and its SHA-256, checksums of the code, wall time per stage, keys of finished non-job stages |
| post-freeze | `postfreeze.py` | `postfreeze/targets.json`, `generated.jsonl`, `orbits.jsonl`, `postfreeze_scores.json`, `postfreeze_predictions.npz`, `MANIFEST.json` | the lattice with every count of the selection, one line per target (seeds tried, equations used, route, closure, fingerprint, label), the generated orbits in the campaign record layout, P1 and baseline scores on them, the manifest |
| analysis (H) | `analyse_lockbox.py` | `analysis/summary.json`, `verdicts.json`, `tables.md`, `orbit_table.csv` | every table of PROTOCOL section 7 and the verdicts |
| - | `run_all.sh` | `logs/run_all.log` | everything printed |

`analysis/verdicts.json` holds, per hypothesis, `verdict` ("met", "not met" or "uninformative"),
the reasons when uninformative, and the numbers of each condition.

## 4. Readings of the protocol that the code fixes

The protocol leaves these points open. Each reading is implemented, stated in the output, and
listed here so that the coordinator can amend the text before the freeze if another reading is
meant. None was chosen after looking at an outcome it affects.

1. **S_bin and the label of record.** S_bin = [margin > 0] with labeller A's margin for the
   catalogue record: stage A (rung 0), replaced by the ladder result of stage B for sampled
   orbits undecided at rung 0. The pilot used the margin of the refined state; that value is
   kept as `S_bin_refined`, counted where it differs, and H-regular is repeated with it in one
   row. The neighbours are drawn around the refined state (as in the pilot).
2. **Undecided orbits.** Three ways as section 3 of the protocol says. A verdict needs one of
   them: it is taken with the undecided orbits **removed**; the two other verdicts are printed
   beside it (`by_way`, `same_under_all_three_ways`).
3. **Weights.** A sampled orbit weighs (orbits of its sampling stratum in the family by stage
   A) / (usable sampled orbits of that stratum). An orbit drawn from the `undecided` stratum and
   decided by the ladder is listed in the margin stratum of its 113-bit margin and keeps the
   weight of the undecided pool.
4. **Bar (i) of H-regular.** Lower bound = min(lower end of the two-sided 95 % bootstrap
   interval, the weighted balanced accuracy recomputed with the share of bar (ii) set to its
   exact upper bound u). The recomputation keeps the family-scaled masses of the two cells with
   S_bin = 1 and splits the mass U of the cells with S_bin = 0 into u U (Y = 1) and (1 - u) U.
5. **Bar (ii).** Strata of the exact bound = sampling strata restricted to orbits with
   S_bin = 0; weights W_i = their family-scaled mass; alpha = 0.05. The bound is the solution of
   the convex problem in `exact_weighted_upper` (checked against Clopper-Pearson for one stratum
   and against a grid search for two; for the stratum weights of `roadmap_case2` with no event
   it gives 0.0728 at n = 32 and 0.0372 at n = 64).
6. **"Populated strata on either side of zero":** margin strata with at least one usable
   sampled orbit, by the final stratum.
7. **Precedence.** A hypothesis is "uninformative" when any of its uninformative conditions
   holds, whatever the other numbers are; otherwise "met" when every condition holds; otherwise
   "not met". The conditions are stored one by one, so a reader can see, for example, that the
   catalogue part of H-boundary failed while its post-freeze part was uninformative.
8. **H-boundary, "the best label-only baseline" and "mean boundary error".** Best baseline =
   the baseline with the highest balanced accuracy on the non-anchor orbits (chosen with the
   test labels, as the protocol says); "the best baseline's" boundary error = the error of that
   same baseline; mean boundary error = `t2p_mean` of `bs_lib.boundary_error` (mean distance
   from the true boundary to the predicted one), the quantity in which experiment 030 proposed
   the bar. `sym_mean`, and the comparison with the smallest boundary error of any baseline,
   are computed beside it (`other_readings_not_used_by_the_verdict`).
9. **H-boundary, test orbits.** Non-anchor orbits with a decided rung-0 verdict. Boundary edges
   with an undecided end are left out. An anchor without a decided verdict gives the baselines
   the sign of its margin as label (counted).
10. **H-compress.** Predicted linearly stable exactly when the margin of the K-truncated problem
    is positive (020 README section 6, item 7); a table that does not converge, or an error, is
    scored as a wrong prediction (item 4). Scored on sampled orbits with a decided verdict
    (catalogue state), unweighted as the bar says; the weighted value and the three ways are
    beside it.
11. **H-graded.** Linearly stable = decided verdict "stable"; computable twist = status `ok`
    of `rfi.normal_form`; censored rho_50 placed at smallest rho / 3 or largest rho x 3 (ties,
    as in the pilot); Spearman unweighted over the sampled orbits. Bootstrap inside sampling
    strata, as section 6 of the protocol says. Because the strata are bands of S0, this
    resampling narrows the interval of a statistic that involves S0: on the pilot's data the
    interval of S4 - S0 is [0.14, 0.46] this way and [0.06, 0.59] with one resampling group
    [read, pilot]. The one-group interval is printed beside the registered one and is not used
    by the bar.
12. **Post-freeze lattice.** Section 4 of the protocol: "more than 2 grid steps outside every
    catalogue row"; the task: lattice of spacing 0.01, outside the box, within 0.2 in log mass
    of the box. Implemented: lattice points (i x 0.01, j x 0.01) outside the bounding box of the
    family's mass points (a point on its edge counts as inside), at Euclidean distance at most
    0.2 from that rectangle in (ln m1, ln m2), and farther than 2 x 0.001 from every catalogue
    row in (m1, m2). Scored: generated orbits with a decided rung-0 verdict and the fingerprint
    of their seed.
13. **Tolerance re-check.** "Every fourth neighbour index": k = 0, 4, 8, ... of every rung,
    including the extra neighbours (k = 32, 36, ...).
14. **PROTOCOL section 5** still names `experiments/070_regular_pilot/run_regular_test.py` and
    `analyse_regular_test.py` as the pipeline. Those files cannot run this protocol (071,
    section 8); the pipeline is the copy in this folder. The sentence needs the coordinator's
    edit.

## 5. Smoke test on the development family `liliao_large/roadmap_case2`

Command (from the investigation root; it was started twice, see "Resume"):

```
bash experiments/080_lockbox/run_all.sh liliao_large roadmap_case2 \
    results/080_lockbox_smoke/liliao_large__roadmap_case2 experiments/080_lockbox/config_smoke.json
```

`config_smoke.json` is `config_lockbox.json` with 3 orbits per stratum, blocks by the
`family_quantile_grid` rule, the grid step of this family (0.1), P1 at 30, 100, 300 anchors with
the bar read at 300, and the 30 lattice targets (step 0.5) nearest to a catalogue row. Ladder,
neighbour counts, horizons, thresholds, re-checks, seeds and bars are those of the lock-box
config. theta = 0.0105 rad for every orbit of this family; nothing in the code holds a mass
range, a grid step or a rotation angle as a number.

**What ran** (`logs/run_all.log`, `stages.jsonl`; wall times on 6 workers with the machine shared,
load average 9 to 12):

| Stage | Jobs | Wall time (s) |
|---|---|---|
| labels | 35,895 orbits (16,739 linearly stable, 19,156 linearly unstable, 0 undecided) | 131 |
| sample | 27 orbits (3 in each of the 9 margin strata; the `undecided` stratum is empty) | 0 |
| labeller_b | 27 | 1 |
| prep | 27 (27 refined with the half-period equations and accepted; twist status `ok` for the 12 linearly stable ones) | 3 |
| neighbours | 8,640 runs of 2,000 periods = 27 x (9 x 32 + 32) | 931 |
| recheck | 2,160 runs at tolerance 1e-15; 8 runs at 113 bits and 8 double-precision twins (1 orbit) | 329 |
| conversion | 12 | 4 |
| modewise | 5,184 runs = 12 orbits x 3 types x 9 rungs x 16 | 924 |
| hcompress | 27 | 1 |
| hboundary | 3 anchor sizes, 21 label-only baselines at the largest | 38 |
| flags | 35,895 flags | 0 |
| post-freeze | 1,978 lattice candidates, 30 targets kept, 30 generated (28 linearly stable, 2 linearly unstable; half-period equations for all 30; closure after the full period at most 2.0e-13; all with the seed's fingerprint) | 38 (scoring; the 30 continuations took 9 CPU s) |
| analysis | one process | 159 |

The whole command took 43 minutes.

**Verdict table as printed** (development data, 3 orbits per stratum: it carries no weight; its
purpose is to show that every rule is evaluated):

| hypothesis | verdict | numbers of the bar | uninformative because |
|---|---|---|---|
| H-regular (primary) | uninformative | weighted balanced accuracy 0.899, bootstrap interval [0.863, 0.998], with the unstable share at its upper bound 0.603: lower bound 0.603 (needs >= 0.90); linearly unstable orbits with Y = 1: 0 of 15 sampled, weighted share 0.000, exact 95 % upper bound 0.514 (needs <= 0.05); Y = 1 / Y = 0: 8 / 19; removed / counted stable / counted unstable: uninformative / uninformative / uninformative | fewer than 20 sampled orbits in a class of Y (Y = 1: 8, Y = 0: 19) |
| H-graded | uninformative | Spearman(S4) - Spearman(S0) = 0.420 (needs >= 0.10), lower bound 0.261 (needs > 0); n = 12, censored share 0.083 | fewer than 30 linearly stable sampled orbits with a computable twist (12) |
| H-boundary | uninformative | at 300 anchors (NOT the registered 1,000): balanced accuracy P1 0.99892, best baseline 0.98475 (ls_poly6), gain 0.01417 (needs >= 0.005); boundary error (t2p_mean) P1 0.0087, that baseline 0.1399 (needs <= half); post-freeze balanced accuracy 1.000 on 28 linearly stable + 2 linearly unstable orbits (needs >= 0.95) | fewer than 30 post-freeze orbits of a verdict (linearly stable: 28, linearly unstable: 2) |
| H-compress | uninformative | K = 16: balanced accuracy 0.700 (needs >= 0.90); linearly stable / unstable sampled: 12 / 15 | fewer than 20 sampled orbits of a verdict (linearly stable: 12, linearly unstable: 15) |

Numbers behind it (`analysis/tables.md`, `analysis/summary.json`):

- H-regular, primary label: S_bin against Y = 8 / 4 / 0 / 15 (S=1,Y=1 / S=1,Y=0 / S=0,Y=1 /
  S=0,Y=0); weighted balanced accuracy 0.899, bootstrap interval [0.863, 0.998]; exact upper
  bound of the weighted share of linearly unstable orbits with Y = 1: 0.514 (0 of 15 sampled;
  the stratum below -1e-1 holds 81 % of the weight and has 3 orbits); balanced accuracy with
  that share: 0.603. With the drift test: 4 / 8 / 0 / 15, 0.886. Departure bounds 30, 100 and
  off: the same table as the primary label in this sample.
- H-graded, primary label: 12 orbits, rho_50 inside the ladder for 11; Spearman with rho_50:
  S0 0.469, S2 0.886, S3 0.862, S4 0.890; S4 - S0 = 0.420 [0.261, 0.631] (one resampling group:
  [0.064, 0.910]). Calibration slope from the mode-wise draw: 1.20 [0.96, 1.38] on 12 orbits.
- H-compress: balanced accuracy 0.500 at K = 0, 4 and 8 (every orbit predicted linearly
  unstable), 0.700 at K = 16, 0.967 at K = 32, 1.000 at K = 64 (12 linearly stable, 15 linearly
  unstable).
- H-boundary: see the next list.
- Labeller B: the same verdict as labeller A for 27 of 27 orbits; largest difference of
  min(2 - |rho|) 9.9e-10.
- Flag audit: catalogue flag equal to labeller A's verdict for 35,895 of 35,895 orbits.

**Agreement with earlier experiments of the campaign** (their numbers are [read]):

- Stage G reproduces experiment 030, table T3: P1 at 30 / 100 / 300 anchors has balanced
  accuracy 0.93419 / 0.98526 / 0.99892 with 2,357 / 514 / 37 wrong verdicts and boundary error
  (t2p) 0.270 / 0.094 / 0.009, here and there. The best baseline in P1's variables is
  `logit_poly4` (0.9801) at 100 anchors and `ls_poly6` (0.9848) at 300, as in its table T4. A
  separate run of stage G at the registered 1,000 anchors on this family
  (`results/080_lockbox_smoke/extra_checks.json`, 16 s) gives P1 16,551 / 0 / 1 / 18,343 (TP / FN
  / FP / TN), the table of 030, and best baseline `logit_poly6` 0.98798.
- Stage A reproduces logbook entry 3: verdicts equal to the catalogue flags for all 35,895 orbits.
- The count of linearly unstable orbits whose linear growth over 2,000 periods stays below a
  factor 10 (2) and 1,000 (9) equals that of experiment 071, section 7.

**Resume.** The same command was started a second time after the first had finished. It ran 3
seconds and printed `jobs run now 0, already done and skipped 51990` (stages A to G), `jobs run
now 0, already done and skipped 32` (post-freeze) and `inputs, config and code unchanged; jobs
run now 0, already done and skipped 1` (analysis). The SHA-256 of `sample.json`,
`hboundary.json`, `postfreeze/orbits.jsonl` and the four analysis files were the same before
and after it, and `config_used.json` records no code change. Every code file whose checksum the
run recorded (25 files of stages A to G, `postfreeze.py`, `analyse_lockbox.py`, the config)
equals its entry in the final `FREEZE_MANIFEST.txt`. (The manifest was rewritten three times
while the stages were running, for changes to `analyse_lockbox.py` and `verify_freeze.py` made
before the analysis step started; the first line of `logs/run_all.log` therefore names an
earlier manifest checksum.)

A first complete run of the smoke test was made before the final one, with a version of
`run_regular_test.py` that wrote the ladder's job timing into `sample.json` (which made that file
differ between identical starts). That field was removed, the folder was deleted and the test
was run again from the start with the final files. The two complete runs give the same
`sample.json` (apart from the removed field), the same verdicts, the same `orbit_table.csv` and
the same numbers in every section of `summary.json` that was compared (H-regular for six label
variants, H-graded, calibration, H-compress, H-boundary, labeller B, flag audit, O1 x O3,
horizon flips); their `postfreeze/orbits.jsonl` differ only in the timing field
`label.cpu_seconds` of each of the 30 orbits. The folder in `results/080_lockbox_smoke/` is the
second run.

## 6. Second check of the analysis: the pilot's stored outputs

`results/070_regular_pilot/liliao_large__roadmap_case2` (72 orbits, five rungs, 32 neighbours at
rho = 1e-4, made by the pilot's scripts) was read by `analyse_lockbox.py` with
`config_lockbox.json`; output in `results/080_lockbox_smoke/pilot_reanalysis/`
(`pilot_comparison.md` by `compare_with_pilot.py`). The pilot's own numbers are [read] from
`results/070_regular_pilot/analysis/summary.json`. The pilot's primary label has the drift test
on; its row "drift test off" is the label that the protocol makes primary.

H-regular (table = S=1,Y=1 / S=1,Y=0 / S=0,Y=1 / S=0,Y=0):

| Label | Table, pilot | Table, here | Balanced accuracy on the sample, pilot | here | Weighted to the family, pilot | here | Exact upper bound of bar (ii) | Lower bound of bar (i) | Verdict by the bar |
|---|---|---|---|---|---|---|---|---|---|
| with the drift test (the pilot's primary) | 19 / 13 / 0 / 40 | 19 / 13 / 0 / 40 | 0.877 | 0.877 | 0.966 [0.93, 0.99] | 0.966 [0.93, 0.99] | 0.254 | 0.835 | uninformative (19 orbits with Y = 1) |
| without the drift test (PROTOCOL primary) | 24 / 8 / 0 / 40 | 24 / 8 / 0 / 40 | 0.917 | 0.917 | not computed | 0.971 [0.93, 1.00] | 0.254 | 0.843 | not met |

With 8 orbits per linearly unstable stratum and no orbit with Y = 1 among 40, the exact bound is
0.254, far above 0.05: at pilot size bar (ii) cannot be met, which is why the protocol now
samples 64 per linearly unstable stratum (bound 0.037 with the weights of this family and no
event).

H-graded (Spearman rank correlation with rho_50, 32 linearly stable orbits with a twist):

| Label | Quantity | Pilot | Here | Interval, pilot | Interval, here (inside strata) | Here, one resampling group |
|---|---|---|---|---|---|---|
| with the drift test | S0 | 0.831 | 0.831 | [0.69, 0.91] | [0.75, 0.91] | - |
| with the drift test | S4 | 0.928 | 0.928 | [0.86, 0.96] | [0.87, 0.95] | - |
| with the drift test | S4 - S0 | 0.097 | 0.097 | [0.00, 0.23] | [0.01, 0.17] | [-0.01, 0.23] |
| with the drift test | rho_50 inside / below / above the ladder | 19 / 13 / 0 | 19 / 13 / 0 | - | - | - |
| with the drift test | verdict by the bar | - | uninformative (13 of 32 censored) | - | - | - |
| without the drift test | S0 | 0.563 | 0.563 | [0.24, 0.78] | [0.37, 0.73] | - |
| without the drift test | S2 | 0.909 | 0.909 | [0.79, 0.96] | [0.81, 0.96] | - |
| without the drift test | S4 | 0.866 | 0.866 | [0.73, 0.93] | [0.77, 0.93] | - |
| without the drift test | S4 - S0 | 0.303 | 0.303 | [0.06, 0.59] | [0.14, 0.46] | [0.05, 0.59] |
| without the drift test | rho_50 inside / below / above the ladder | - | 28 / 2 / 2 | - | - | - |
| without the drift test | verdict by the bar | - | met | - | - | - |

Further rows that have a counterpart elsewhere in the campaign [read]:

| Quantity (pilot data) | Here | Elsewhere |
|---|---|---|
| table without the drift test at departure bound 30 and 100; with the bound off | 26 / 6 / 0 / 40; 26 / 6 / 1 / 39 | the same, experiment 071 section 7 |
| leave-one-block-out baselines, with the drift test: balanced accuracy on the sample; weighted | logistic 0.864; 0.872. Nearest neighbours 0.735; 0.761 | the same, pilot README section 6.3 |
| S_bin minus the logistic baseline on the sample, with the drift test, baseline refitted in every replicate | 0.013 [-0.08, 0.24] | 0.013 [-0.08, 0.23], experiment 071, D9 |
| calibration slope of log A_50 on log S4, mode-wise draw, with the drift test | 1.69 [0.57, 2.34], 8 orbits | 1.69 [0.60, 2.33], 8 orbits, pilot |
| the same under the primary label (no counterpart) | 0.27 [0.17, 0.89], 11 orbits | - |

The calibration slope depends on the label: 1.69 with the drift test and 0.27 without it on the
pilot's 12 mode-wise orbits (five rungs); 1.20 [0.96, 1.38] in the smoke test (12 other orbits,
nine rungs, primary label). It has no bar.

Every point value equals the pilot's to the digits printed. The intervals differ in the
resampling: the pilot resampled the 32 orbits as one group; the protocol's "inside strata"
keeps 8 orbits per band of S0 in every replicate, which narrows intervals of statistics that
involve S0 (reading 11 of section 4). "Met" for H-graded on this development family, under the
label and the bar that were chosen with this family's data in view, is not evidence.

## 7. Check on an orbit with theta = 0 (`check_theta0.py`)

The sealed family is periodic in the inertial frame; the development families of this
convention are not. Without touching a lock-box subset, a theta = 0 orbit of the collinear
convention was made from the development orbit `roadmap_case2` (10.0, 5.0) (masses far outside
the sealed box) by Newton refinement at eight decreasing values of theta down to 0
(`rfi.continuation.CollinearProblem`; every step converged, residual at most 2.0e-13). Output:
`results/080_lockbox_smoke/theta0_check.json`.

| Check on that orbit (T = 4.7795, theta = 0) | Result |
|---|---|
| half-period equations, then closure after the full period | 3.9e-14 |
| full-period equations started from the half-period solution | converged, solution moved by 0.0 |
| `prep_work` on the state rounded to 10 decimals | closure 1.5e-10 before, 1.1e-13 after refinement (half-period equations, accepted); verdict linearly stable, margin 1.7161602e-3; twist status `ok`; S4 = 5.5e-8 |
| labeller B | linearly stable, margin 1.7161602e-3 (difference from labeller A 7e-13) |
| C1-K | table converged; predicted linearly stable at K = 32 and 64, linearly unstable at K <= 16 |
| two neighbours, 40 periods | completed, energy error below 1e-14 |
| post-freeze generator from this orbit to (10.05, 5.0) and (10.0, 5.05) | both generated with the half-period equations, closure after the full period 9.5e-15 and 7.8e-14, the full-period equations leave the solution unchanged, `relative_rotation` 0.0, same fingerprint, labelled linearly stable |

So the code paths run at theta = 0 and the half-period equations hold there, as the symmetry
argument in the docstring of `postfreeze.py` says they must for any start on the x axis with
velocities along y. One orbit; it says nothing about the sealed family's numerics.

## 8. Expected cost for the sealed family

Per-orbit costs. The pilot's model [read, 070 README sections 6.7 and 7.1]: 160 neighbours of
2,000 periods cost 230 to 290 CPU s for a linearly stable orbit whose neighbours all survive,
and 163, 129, 54, 58, 14 CPU s in the five linearly unstable strata. This pipeline has 320
neighbours per orbit. Measured in the smoke test (3 orbits per stratum, `roadmap_case2`, shared
machine): 283, 363, 348, 359 CPU s in the four linearly stable strata and 289, 141, 171, 109, 24
in the five linearly unstable ones.

| Item | Basis | CPU hours |
|---|---|---|
| labels, 135,445 orbits | 18 to 25 ms per orbit [read]; 21 to 23 ms here | 0.7 to 0.9 |
| O3, 128 linearly stable orbits | pilot model x 2 (460 to 580 s per orbit); smoke: 283 to 363 s | 12 to 21 |
| O3, 320 linearly unstable orbits | pilot model x 2: 64 x 836 s; smoke: 64 x 734 s | 13 to 15 |
| O3, up to 32 undecided orbits | at most the cost of a linearly stable orbit | 0 to 5 |
| tolerance re-check | one quarter of the neighbours (smoke: 21 % of the O3 CPU time) | 5 to 10 |
| 113-bit re-check | 2 % of at most 480 orbits = 10 orbits x 8 neighbours; 72 s per neighbour (smoke), 83 s [read] | 1.6 to 1.9 |
| mode-wise draw | 12 orbits x 432 runs; 459 s per orbit (smoke); pilot model 368 s x 432 / 240 | 1.5 to 2.2 |
| prep, ladder, labeller B, C1-K | seconds per orbit in every test here; labeller B's multiprecision rung is capped at 900 s per orbit | below 0.5 expected |
| H-boundary | one process; P1 orders all mass points once per anchor size (estimated 2 minutes each at this size, not measured); 16 s for 1,000 anchors on 35,895 orbits | 0.3 to 0.5 |
| post-freeze | 4,226 lattice targets if the family fills the edges of its box (computed from the box of PROTOCOL section 4; no data read); 0.35 CPU s per target on development orbits; scoring refits stage G | 0.7 to 5 |
| analysis | one process; 2.7 minutes for 27 orbits; the bootstraps with refitted baselines (five labels) dominate | 0.3 to 0.5 |
| **total** | | **about 35 to 62** |

With 6 workers and the machine otherwise free: about 6 to 11 hours of wall time; stages G, the
post-freeze scoring and the analysis run in one process. The sealed family's own costs (period
5 to 9, its close approaches, the survival of its neighbours) are not known.

## 9. Freeze

`FREEZE_MANIFEST.txt` lists the SHA-256 of every file the frozen run depends on: the scripts and
configs of this folder, `src/rfi/*.py`, `src/rfi_b/*.py`, the four files of experiment 030 that
are imported, `PROTOCOL.md`, and also `data/liliao_large/loader.py`, `data/liliao_large/MANIFEST.json`
(checksums of the raw catalogue files) and the two environment lock files.
`experiments/070_regular_pilot/pilot_lib.py` is not imported. Rewrite the manifest with
`.env/bin/python experiments/080_lockbox/verify_freeze.py --write` after any change to one of
these files (PROTOCOL.md included), then record the SHA-256 it prints in the logbook.
`CHANGES.md` lists every difference from the pilot scripts.

## 10. Defects of experiment 071 (its section 9)

| # | Applies here | State |
|---|---|---|
| D1 Y read at ladder index 0 | yes | fixed: `o3.y_rho`, `lockbox_lib.y_index`; every table reads that rung |
| D2 one neighbour count for all rungs | yes | fixed as the task prescribes: 32 extra neighbours at the rung of Y from a second seed stream; expected count per orbit = 9 x 32 + 32. The conversion stage covers the first stream only (no bar uses it) |
| D3 primary label without the drift test | yes | fixed: `o3.labels`, `lockbox_lib.label_thresholds` |
| D4 the departure bound decides labels once the drift test is off | yes | every H-regular table is also given at bounds 30, 100 and off and with the drift test (PROTOCOL section 7 now fixes the bound 10 and states the sensitivity) |
| D5 bar (ii) not computed; zero-count blindness | yes | fixed: exact stratified bound; bar (i) with the unstable share at that bound; 64 orbits per linearly unstable stratum |
| D6 undecided orbits sampled and scored as decided | yes | fixed: stratum `undecided`, ladder to 113 bits from the full record, labeller B stage, three ways with the verdict taken with them removed |
| D9 baseline predictions fixed inside the bootstrap | yes | fixed: refitted in every replicate, weighted and equal-strata |
| D11 the neighbour draw is not a continuous function of the reference state | yes | **not fixed**: needs a change of `src/rfi/neighbourhood.py` (`normal_basis`), which this task may not edit and which would change every draw. The reference states are stored in `prep.jsonl` and every later stage draws from them, as PROTOCOL section 7 now requires |
| D12 a run can end with exit 0 and nothing usable | yes | fixed in the analysis: usability shares with warnings (printed, in `tables.md` and in `verdicts.json`); no leave-one-block-out baseline with fewer than two populated blocks; the run script exits with code 1 when a job failed twice |
| D13 code changes after a folder was started | yes | fixed: the analysis compares the run's checksums with the files on disk and with `FREEZE_MANIFEST.txt` and prints the differences; `run_all.sh` refuses a non-development subset when a frozen file differs |
| D15 `__pycache__` in the experiment folder | yes | `run_all.sh` sets `PYTHONDONTWRITEBYTECODE=1` |
| D7, D8, D10, D14 | no | wording of the pilot's README, not a file of this folder. D10: S2 and S3 are reported beside S4 |

Also from 071 section 8.2: the half-period refinement (item 7) now falls back to the full-period
equations and records every try, and was run at theta = 0 (section 7); `labels.compare_file`,
the re-check rungs and the mode-wise ladder (item 9) no longer hold values of the pilot's
families. Items 6 (mass ratios to body 3) and 8 (planar only) remain: the sealed family is
planar with m3 = 1.

## 11. Library changes that would help (none made)

1. `src/rfi/neighbourhood.py`, `normal_basis`: a canonical basis (071, D11). Not before a
   freeze unless every draw is to change.
2. `experiments/030_boundary_surrogate/bs_run.py`: `table()` reads one fixed development file
   into a module cache. Worked around by filling `bs_run._T` with the family's table
   (`stage_hboundary.evaluate`). A function argument would be cleaner; patch: give
   `baseline_rows` and `surrogate_rows` optional arguments `t=None, grid=None` and use
   `table()` only when they are `None`.
3. `experiments/030_boundary_surrogate/p1_procedure.py`, `run`: it orders all N mass points
   (`anchor_order(masses, nmax=len(masses))`) although about n are needed; for N = 135,445 that
   is an estimated 2 minutes per anchor size (not measured on that size). Left as it is because
   P1 is frozen.
4. `rfi.labels.label_record` returns non-finite floats in failed runs; `json.dumps` then writes
   the tokens `NaN` / `Infinity` into the stage files (Python reads them back). The analysis
   output is strict JSON.

## 12. Limits and things not verified

- **Nothing was run on the sealed family.** Its closure quality in double precision, how many
  of its orbits are undecided at rung 0, how its neighbours behave, whether it reaches the edges
  of its mass box and whether continuation beyond them converges are unknown. The number of
  post-freeze targets (4,226) assumes that it fills the edges of the box stated in PROTOCOL
  section 4.
- **The smoke test has 3 orbits per stratum.** It shows that every stage and every rule runs;
  its verdicts are all "uninformative" and carry no weight.
- **The `undecided` stratum** does not occur in `roadmap_case2`. Its code path (stratum,
  ladder, re-assignment, weights of the pool, the three ways in the analysis) was exercised in a
  scratch folder on development orbits whose rung-0 verdict was overwritten by hand; nothing of
  that test is kept as a result. The multiprecision rungs of labeller A from the record kept by
  `full_rec` were run on one development orbit forced to 113 bits (`extra_checks.json`: the
  catalogue's full-precision strings were used; margins 1.5289602e-5 at rung 0, 1.5289605e-5 at
  80 and at 113 bits). Labeller B's multiprecision rung was not triggered in any test here.
- **Fallbacks that never fired:** the full-period equations after a rejected half-period
  refinement (prep and post-freeze), the second to fifth seed of a post-freeze target, the
  L-shaped routes, a table that does not converge in C1-K, a failed job.
- **theta = 0:** one orbit made from a development orbit (section 7).
- **The exact bound of bar (ii)** was checked against the one-stratum Clopper-Pearson bound and
  against a grid search for two strata (six random cases, agreement to 2e-4, the grid's
  resolution), not for more strata.
- **Intervals** are bootstrap intervals over orbits of one family; neighbouring orbits of a
  family are not independent.
- **Baselines of H-boundary** are in the variables of P1 only, as experiment 030 recommends. On
  the development family at 1,000 anchors the best label-only model of 030 used mass ratios
  instead (0.9884 against 0.9880 here) [read]; over the sealed box the two variable sets are
  nearly affine images of each other [read, 030].
- **Post-freeze labels** are rung 0; undecided ones are left out of the score (and counted three
  ways for P1). `generated.jsonl` is written in order of completion with CPU times, and
  `orbits.jsonl` (sorted) carries one timing field per orbit (`label.cpu_seconds`), so their
  checksums differ between runs; states, margins and verdicts were identical in the two
  complete smoke runs. `labels.jsonl`, `prep.jsonl` and the neighbour files carry CPU times in
  the same way.
- **Timings** were taken on a shared machine and overstate the cost.
- The full-size analysis (480 orbits) and stage G on 135,445 mass points were not timed.
- `run_all.sh` needs `bash` (it uses `pipefail`).

## 13. Files of this folder

| File | Content |
|---|---|
| `run_all.sh` | the driver: (source, subset, output folder, optional config) |
| `verify_freeze.py`, `FREEZE_MANIFEST.txt` | checksums of the frozen files; check before a run; `--write` |
| `config_lockbox.json`, `config_smoke.json` | every numeric choice; the smoke variant |
| `run_regular_test.py`, `lockbox_lib.py` | stages A to G and the flags (copies of the pilot scripts, `CHANGES.md`) |
| `stage_hcompress.py`, `stage_hboundary.py` | workers of stages F and G |
| `postfreeze.py` | post-freeze orbits: lattice, continuation, labels, scores, manifest |
| `analyse_lockbox.py` | stage H |
| `check_theta0.py`, `compare_with_pilot.py` | the two development checks of sections 6 and 7 (not part of the frozen run) |
| `CHANGES.md` | every difference from the pilot scripts, and why |
