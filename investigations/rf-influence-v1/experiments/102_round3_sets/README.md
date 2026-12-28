# Experiment 102: which orbits round 3 could be tested on (DEVELOPMENT PHASE, EXPLORATORY)

Written 25 December 2026. Units: G = 1. Paths are relative to the campaign folder
`investigations/rf-influence-v1`.

**Status of everything in this folder: development-phase design work for iteration round 3 of 4.**
Nothing here is a test and nothing here is frozen. Every number was computed from orbits that
the campaign had already measured, from open catalogue fields, or from the labels of the opened
family. Every statement about what a set "would" give is an expectation from development data,
not a result. No claim of originality is made.

## 1. Purpose

Round 3 will register a yes/no rule built from the twist reach S2 and test it on orbits that no
part of the campaign has measured. This experiment proposes those orbits. It answers, for five
candidate sets, how many orbits there are, what masses and periods they have, whether the twist
calculation can be made for them, what the three stages of a test would cost, and what share of
them double precision can be expected to handle. It writes the list of candidate orbits for
candidate (A), and it ends with a recommendation and its weakest point (section 9).

## 2. Terms

- **Linearly stable / linearly unstable.** Verdict of labeller A (`src/rfi/labels.py`) for
  displacements in the plane; **undecided** when double precision cannot place the orbit. The
  words `stable` and `unstable` in a file, a key name or a column are that labeller's codes and
  nothing more. **Rung 0** is the labeller's double-precision step.
- **Margin.** The signed linear-stability margin of `PROTOCOL.md` section 2: positive for a
  linearly stable orbit.
- **Stratum.** A band of the margin, `PROTOCOL.md` section 7: st1 to st4 are linearly stable
  with margin in (0, 1e-4], (1e-4, 1e-3], (1e-3, 1e-2], above 1e-2; un1 to un5 are linearly
  unstable with margin in [-1e-4, 0), [-1e-3, -1e-4), [-1e-2, -1e-3), [-1e-1, -1e-2), below
  -1e-1; "undecided" holds the orbits undecided at rung 0.
- **Neighbour, regular, ladder, rung.** A neighbour is a motion started at a distance rho from
  the orbit in the scale-free norm of `src/rfi/neighbourhood.py` (1 is roughly the orbit's own
  size). It is "regular for N periods" when it passes the indicators of that module. The ladder
  is the list of distances; a rung is one of them.
- **Outcome labels.** "Primary": the frozen label, which also calls a neighbour not regular when
  its excursion exceeds 10 times that of its first period ("departed"). "Departure bound off":
  the same label without that condition (`REPORT.md` section 5 explains why the condition is a
  flaw around linearly stable orbits).
- **rho_50.** The distance at which the share of regular neighbours falls to one half.
- **Y.** 1 when at least 0.9 of the neighbours at rho = 1e-4 are regular for 2,000 periods.
- **S2, rho_S2.** S2 is the twist reach of `REPORT.md` section 3, an action. rho_S2 is the
  distance it corresponds to, rho_S2 = sqrt(S2 x T|H| / (2 pi kappa_tot)), with kappa_tot from
  the neighbour draws (`experiments/084_opening1_diagnosis/README.md` section 3).
- **T\*.** Scaled period T |E|^(3/2) / mbar^(5/2), with E the energy in the centre-of-mass frame
  and mbar the mean of the three masses. It equals the Sofia catalogue's T\* for unit masses and
  is the column `tstar` of `data/derived/orbit_index`. The code's `scale_free_period` is
  T\* / 15.59.
- **Sealed subset.** A lock-box subset that has not been opened: `liliao_large/spatial10059`,
  `pianotrio`, `liliao_planar/unequal1349`, `hristov/free24582`, `free_selfdual236`.
- **The 417.** The orbits of the opened family `liliao_large/nonhier135445` that opening 1
  sampled (`results/080_lockbox/liliao_large__nonhier135445/sample.json`).

## 3. What was read and what was not

- `RFI_UNSEAL_LOCKBOX` was never set; every script stops if it is set.
- Sealed subsets were loaded only through `rfi.catalog.load`, which strips their stability
  fields, and each script checks the mark `sealed` on every record. Fields used: id, masses,
  period, the catalogue's scaled period, starting positions and velocities, class and symmetry
  names, counts. No record of a sealed subset was integrated, refined or labelled. No file
  under `data/*/sealed/` and no stored validation output of a sealed subset was opened.
- For the orbits of the opened family outside the 417, only
  `results/080_lockbox/liliao_large__nonhier135445/labels.jsonl` was read (id, verdict, margin,
  step count of the label), and the masses written in the id. No neighbour run and no twist
  calculation was made for any of them.
- No frozen file was edited. After the runs, 35 of the 36 files of
  `experiments/080_lockbox/FREEZE_MANIFEST.txt` equal their checksums; the 36th is
  `PROTOCOL.md`, which carries the amendments (the state recorded in `LOGBOOK.md` entry 11).
  `experiments/080_lockbox/lockbox_lib.py` and `run_regular_test.py` were imported read-only by
  `s04` and `s05`, with bytecode writing switched off.
- New calculations, all on development-tier orbits: the conversion of S2 to a distance for the
  48 orbits of replication set R3 (`s04`); 2,112 neighbour runs at four larger distances for 33
  of those orbits (`s05`, 0.21 CPU hours); one period of plain integration for 180 records of
  `hristov/sym4860_free` and `liliao_planar/freefall316` (`s03`).

## 4. How to run

From the campaign folder, with the variable unset and bytecode writing off:

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
E=experiments/102_round3_sets; PY=.env/bin/python
```

| Order | Command | Workers | Run time here | Reads | Writes (in `results/102_round3_sets/`) |
|---|---|---|---|---|---|
| 1 | `nice -n 5 $PY $E/s01_A_sampling.py` | 1 | 3 s | `labels.jsonl`, `sample.json`, `neighbours.jsonl`, `prep.jsonl`, `config_used.json` of the run folder of opening 1; every file under `results/` (text search for ids); `results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv` | `A_exclusions.json`, `A_candidates.json`, `A_cost_basis.json` |
| 2 | `nice -n 5 $PY $E/s04_D_ladder.py` | 6 | 6 s | `results/090_replication/R3/`, `analysis_amendment3/orbit_table_R3.csv` | `D_conversion.jsonl`, `D_ladder.json`, `D_orbits.csv` |
| 3 | `nice -n 5 $PY $E/s05_D_pilot.py` | 6 | 155 s (0.21 CPU hours) | `results/090_replication/R3/`, `D_orbits.csv` | `D_pilot_neighbours.jsonl`, `D_pilot.json`, `D_pilot_orbits.csv` (console copy: `D_pilot_console.log`) |
| 4 | `nice -n 5 $PY $E/s02_profiles.py` | 1 | 24 s | every subset through `rfi.catalog.load`; stored neighbour and twist files (list in the output) | `profiles.json`, `profiles.md` |
| 5 | `nice -n 5 $PY $E/s03_cost_models.py` | 6 | under 10 s | stored outputs of experiments 010, 050, 060, 061, 071, 080, 090 | `steps_free_fall_dev.jsonl`, `cost_models.json`, `cost_models.md` |
| 6 | `nice -n 5 $PY $E/s06_design.py` | 1 | 5 s | the outputs above; `results/084_opening1_diagnosis/orbits.json`; `data/derived/orbit_index.parquet` (identity columns) | `design.json`, `D_candidates.json`, `tables.md` |

`r3lib.py` holds paths, the proposed numbers for (A) and two functions copied from the frozen
`lockbox_lib.py` (`stratum_of`, `stable_rng`). Steps 2, 3 and 5 resume: a job whose id is
already in the output file is skipped, so a second start of step 3 runs nothing and rewrites
`D_pilot.json` with a run time of a few seconds. To repeat the measurement, move
`D_pilot_neighbours.jsonl` away first. Seeds: 20261227 for the draw of (A), of (D) and of the
step-count samples; 20261227 for the simulation of class counts in step 6.

Check built into step 1: with the frozen seed and the stored labels, the copied functions
reproduce the frozen draw of the 417 orbits exactly, stratum by stratum and in order
(`A_candidates.json`, key `checks`).

## 5. The candidate sets

Counts, masses and T\* of every subset: `results/102_round3_sets/profiles.md` (all 24 subsets
of `rfi.catalog.TIERS`), numbers in `profiles.json`.

| | Subset | Tier | Records | Masses | T\* (5%, median, 95%) | Linearly stable orbits | Twist code applies |
|---|---|---|---|---|---|---|---|
| A | `liliao_large/nonhier135445` | lock-box, opened | 135,445 (417 sampled) | m1 0.8 to 1.1, m2 0.7 to 1.2, m3 = 1 | 22.9, 24.0, 24.6 | 13,315 at rung 0 (`labels_summary.json` of the run folder) | yes: twist status ok for all 141 sampled linearly stable orbits (`A_cost_basis.json`) |
| B | `liliao_planar/unequal1349` | lock-box, sealed | 1,349 (1,349 distinct orbits) | (1, 1, m3) with m3 = 0.5 (565), 0.75 (401), 2 (237), 4 (85), 5 (35), 8 (17), 10 (9) | 42.5, 228, 521 (7.2 to 766) | **unknown, sealed** | planar, zero angular momentum: the code applies in principle. On the open sister set `liliao_planar/equal695` it gave no usable twist (section 7) |
| C | `hristov/free24582` | lock-box, sealed | 24,582 (12,409 distinct orbits; every starting state at rest) | all (1, 1, 1) | 48.6, 71.8, 79.6 (14.4 to 80.0) | **unknown, sealed** | planar: the code applies in principle. It was never run on an orbit that starts at rest |
| D | `liliao_large/roadmap_case1` | development | 29,150 (29,065 distinct orbits) | m1 0.1 to 1.19, m2 0.23 to 3.87, m3 = 1 | 5.95, 8.68, 9.96 | 29,150 by the source's open flag | yes: 64 of 64 in R3 (`results/090_replication/R3/stages.jsonl`) |

Distinct orbits and the overlap of (C) with open tiers are read in
`experiments/012_canonical/README.md`: 78 records of `free24582` (68 orbits) are also records of
an open tier and could not count as unseen.

**(E) Planar subsets that are not sealed** (`profiles.md` gives all of them). None offers a
set of unmeasured linearly stable orbits that is both large and outside the families already
used:

| Subset | Tier | Records | Open flags (linearly stable / linearly unstable / none) | Orbits with stored neighbour runs | Remark |
|---|---|---|---|---|---|
| `liliao_large/roadmap_case2` | development | 35,895 | 16,739 / 19,156 / 0 | 123 | the family on which the scores were chosen; R4 already was a fresh sample of it |
| `hristov/stab971` | validation | 971 | 971 / 0 / 0 | 116 records (101 distinct orbits) | all 101 distinct orbits with a twist in double precision are measured (R2b) |
| `hristov/fig8sat821`, `chor462` | development | 821, 462 | 82 / 739 / 0 and 150 / 312 / 0 | 0 | 35 distinct orbits have a decided verdict and a stored twist and no neighbour runs; all have T\* from 812 to 1,672, and they are satellites of the figure-eight like R2b (`design.json`, key `E_equal_mass_with_stored_twist`; 33.5 CPU hours if every neighbour lived, 14.1 at the ratio seen in R2b) |
| `liliao_planar/equal695` | development | 695 | none given | 18 | not usable in double precision (section 7) |
| `liliao_planar/freefall316` | development | 316 | none given | 0 | 9 mass triples; 24 of 60 sampled records close to 1e-6 after one period (`cost_models.md`, table a2) |
| `hristov/sym4860_euler`, `sym4860_free` | development | 4,860 each (the same orbits) | 0 / 4,860 / 0 | 0 | no linearly stable orbit by the open flags |
| `hristov/euler12431`, `euler421562`, `euler_add332` | validation | 12,431; 421,562; 332 | 8 / 12,423 / 0; none given; none given | 0 | 8 flagged linearly stable among 12,431; 247 of 390 audited records with T\* from 40 to 80 are undecided at rung 0 |
| `hristov/chor164_*`, `new123`, `benchmarks` | development | 164, 259, 123, 21 | 13 linearly stable in `chor164_triv259` | 14 of `benchmarks` | too few |

## 6. Candidate (A): the fresh sample of the opened family

**Exclusion list** (`A_exclusions.json`). Every id of the family found by a text search in any
file under `results/` (this experiment's own folder left out), plus the 417. Files that hold a
row for every orbit of the family are not counted as a use (labels, flags, predictions and
fingerprints of all 135,445 orbits; they are listed in the file). Result: 1,172 orbits
excluded, the 417 and 755 more. Of the 755, 754 are continuation seeds named in
`results/080_lockbox/liliao_large__nonhier135445/postfreeze/targets.json` (558 of them were
actually tried, `generated.jsonl`) and 1 is the equal-mass member (1.000, 1.000), which also
occurs in open tiers. Experiments 081 to 084, 100, 101 and 103 name no orbit outside the 417.

**Strata and what is left.** Strata as in the frozen run, from the rung-0 margin in
`labels.jsonl`. The three bands nearest zero margin are used up.

| Stratum | Family | Excluded | Eligible | At least 3 grid steps from every orbit of the 417 | Proposed | CPU hours of neighbour runs |
|---|---|---|---|---|---|---|
| st1 | 13 | 13 | 0 | 0 | 0 | 0 |
| st2 | 48 | 33 | 15 | 4 | 15 (all) | 3.17 |
| st3 | 381 | 33 | 348 | 59 | 32 | 7.66 |
| st4 | 12,873 | 75 | 12,798 | 10,678 | 96 | 21.16 |
| un1 | 7 | 7 | 0 | 0 | 0 | 0 |
| un2 | 45 | 45 | 0 | 0 | 0 | 0 |
| un3 | 386 | 64 | 322 | 49 | 16 | 1.30 |
| un4 | 2,695 | 65 | 2,630 | 1,253 | 32 | 0.30 |
| un5 | 118,080 | 736 | 117,344 | 115,540 | 32 | 0.16 |
| undecided | 917 | 101 | 816 | 392 | 0 | 0 |
| **all** | 135,445 | 1,172 | 134,273 | | **223** | **33.8** |

(`tables.md` section A1; `A_candidates.json`.)

**Draw rule** (exact text in `A_candidates.json`, keys `order_rule` and `proposal`). Seed
20261227, stream text `liliao_large:nonhier135445:round3`. For stratum number i in the list
st1, st2, st3, st4, un1, ..., un5, undecided (i from 0): sort the eligible ids as strings;
`rng = numpy.random.default_rng(numpy.random.SeedSequence([seed, zlib.crc32(stream_text), i]))`;
the order is `ids[rng.permutation(len(ids))]`. Then walk the strata in that list order and,
inside a stratum, the draw order, and take an orbit when (i) its distance to the nearest of the
417 is at least 3 grid steps and (ii) its distance to every orbit already taken, of any stratum,
is at least 3 grid steps, until the proposed number is reached. A grid step is 0.001 in m1 or
m2; the distance is the larger of the two differences. In st2 neither condition is applied,
because only 15 orbits are left: all are taken, and 11 of them lie within 2 grid steps of an
orbit of the 417.

**Why a guard distance.** Among the linearly stable orbits of the 417, two orbits one grid step
apart have nearly the same measured radius: median difference of log10 rho_50 0.08 (22 pairs),
against 0.21 at two steps (40 pairs), 0.37 at three to five steps (178 pairs) and 0.56 for
orbits of the same stratum more than 20 steps apart (`design.json`, key
`A_neighbouring_grid_points_dev`; departure bound off). An orbit next to a development orbit is
close to a repeat of it.

**The file `A_candidates.json`** holds, per stratum: the counts above; `candidates_in_draw_order`
(the first 512 of the order, or all; each with id, margin, rung-0 verdict, step count of the
label and distance to the nearest of the 417); `proposed_sample` (the ids taken by the rule) and
their draw positions. It holds no outcome of any listed orbit. The file is the same byte for
byte on every run as long as the exclusion list does not change; its SHA-256 on 25 December
2026 at 21:05 GMT was `10db76bfb220966028bfd4faa89eeb5d19126fdd0dacb934edea0670300cc8cb`
(1,172 orbits excluded).

**Cost** (`A_cost_basis.json`, `tables.md` section A2). Measured on the 417: a neighbour of a
linearly stable orbit that lives for 2,000 periods costs about 5 CPU seconds (st4: 5.36 s at
1e-5, 2.92 s at 1e-3, 0.27 s at 1e-2, the mean falling as more neighbours end early); the 417
orbits cost 52.6 CPU hours for 133,440 runs.

| Neighbours per orbit | CPU seconds per orbit: st2 | st3 | st4 | un3 | un4 | un5 | CPU hours for the proposed 223 orbits | Largest st4 count under 40 CPU hours |
|---|---|---|---|---|---|---|---|---|
| frozen design: 32 per rung, 64 at 1e-4 (320) | 892 | 1,018 | 957 | 338 | 39 | 21 | 40.3 | 94 |
| **P: 32 on each of the nine rungs (288)** | 762 | 862 | 794 | 293 | 34 | 18 | **33.8** | 124 |
| 16 per rung, 64 at 1e-4 (192) | 577 | 665 | 642 | 215 | 25 | 14 | 26.7 | 170 |
| 16 on each of the nine rungs (144) | 381 | 431 | 397 | 146 | 17 | 9 | 16.9 | 305 |

The proposal is design P with N = 2,000 periods and horizons 1,000 and 2,000, as in the frozen
run but without the 32 extra neighbours at 1e-4. It leaves 6.2 CPU hours (15%) under the limit
of 40.

**Which distance can carry a yes/no test** (`tables.md` section A3; `design.json`, keys
`dev_class_balance_by_rung`, `A_expected_class_counts_linearly_stable_proposed_sample`,
`A_probability_both_classes_at_least_20`). In the development sample, with the departure bound
off, the number of linearly stable orbits with at least half of their neighbours regular is:

| Stratum | n | 1e-5 | 3e-5 | 1e-4 | 3e-4 | 1e-3 | 3e-3 | 1e-2 | Y = 1 |
|---|---|---|---|---|---|---|---|---|---|
| st1 | 13 | 10 | 6 | 6 | 5 | 5 | 4 | 0 | 5 |
| st2 | 32 | 31 | 28 | 26 | 24 | 18 | 11 | 1 | 24 |
| st3 | 32 | 32 | 32 | 32 | 31 | 26 | 19 | 1 | 32 |
| st4 | 64 | 64 | 63 | 62 | 53 | 33 | 10 | 0 | 54 |

Carried over to the proposed 143 linearly stable orbits (development rates times the proposed
counts; the last column lets the rates vary within their sampling uncertainty):

| Outcome at | Expected yes | Expected no | Chance that both classes hold at least 20 orbits |
|---|---|---|---|
| 1e-4, at least half regular | 137.2 | 5.8 | 0.004 |
| 1e-4, Y (at least 0.9 regular) | 124.2 | 18.8 | 0.50 |
| 3e-4, at least half regular | 121.8 | 21.2 | 0.65 |
| **1e-3, at least half regular** | **83.9** | **59.1** | **1.00** |
| 3e-3, at least half regular | 39.2 | 103.8 | 1.00 |

So with the repaired label a yes/no outcome at 1e-4, the distance of the frozen Y, is expected
to be uninformative on a fresh sample of this family: almost every remaining linearly stable
orbit is regular there. The distance 1e-3 splits the sample. (Under the primary label the
expected split at 1e-4 is 115 to 28; that label is the flawed one.)

**Linearly unstable orbits in the development sample**, departure bound off, orbits with Y = 1:
un1 4 of 7, un2 18 of 45, un3 4 of 64, un4 1 of 64, un5 0 of 96 (`tables.md` section A3). The
two bands where most of these lie are used up; a fresh sample can test "linearly unstable means
not regular nearby" only from un3 outward.

## 7. Candidates (B) and (C): cost and what double precision can be expected to do

All of this is estimated from open sets; nothing was computed on (B) or (C).
Tables: `results/102_round3_sets/cost_models.md`; numbers: `cost_models.json`.

**Measured unit costs.**

| Quantity | Value | From |
|---|---|---|
| Label at rung 0 | 137 CPU microseconds per integrator step of the label (opening 1, 135,445 orbits: 0.077 CPU seconds per orbit, 2.9 CPU hours in all); 170 to 179 on the Sofia sets | `cost_models.md` table b |
| Twist, one pass | 0.0040 CPU seconds per step of its own integration (opening 1: 2.6 s per orbit at the median); an ill-conditioned first pass is repeated from four starting points | table c |
| Neighbour run | 4.7 to 6.0 CPU microseconds per step, 2.8 to 3.4 per stored sample; a neighbour takes 1.11 to 1.16 times the steps of its reference orbit | table d |
| Steps per period | proportional to T\* within a set: 8.8 per unit T\* for the linearly stable Sofia orbits of R2b, 17.6 for the opened family, 23.3 for a sample of `liliao_planar/equal695` | table a |
| Share of the horizon a neighbour lives | 0.28 (opening 1, all strata), 0.57 (R2b), 1.00 (R3), 0.68 (R4) | table d |

**Predicted cost** (`cost_models.md` table f; planning constants of experiment 090: 6.0
microseconds per step, 4.9 per sample, factor 1.15; 144 neighbours per orbit; every neighbour
alive to the end, which R2b overstated by a factor 2.4). "Low" takes 8.8 steps per unit T\*,
"high" 23.3.

| | (B) `unequal1349` | (C) `free24582` |
|---|---|---|
| (i) Label at rung 0, all records | 0.36 CPU hours (0.9 s per record at the median) | 2.1 CPU hours (0.31 s per record) |
| (ii) Twist, one pass, per 100 orbits | 0.36 (low) to 0.95 (high) CPU hours | 0.10 to 0.27 CPU hours |
| (iii) Neighbours, per orbit, N = 2,000 periods | 1.4 (low) to 3.2 (high) CPU hours at the median T\* | 0.50 to 1.2 CPU hours |
| (iii) Neighbours, per orbit, N = max(300, 9238 / T\*) periods, the rule of R2b | 0.21 to 0.48 CPU hours at the median; 100 orbits at random 22 to 52 CPU hours | 0.075 to 0.18 CPU hours; 100 orbits at random 7.2 to 17.8 CPU hours |

A horizon of 2,000 periods is out of reach for either set (100 orbits: 146 to 344 CPU hours for
(B), 48 to 119 for (C)). With the horizon rule of R2b the neighbour runs are affordable, and
the result would be at 300 periods for almost every orbit, the horizon at which the measured
radius of R2b had not settled (`REPORT.md` section 5).

**Share that double precision can be expected to label and to give a twist for.**

| Evidence (open sets) | Numbers | File |
|---|---|---|
| `hristov/stab971` (all 971 published as linearly stable), experiment 061 | T\* below 80: 12 records, 8 decided linearly stable, 8 with a twist. T\* 80 to 160: 30, 10, 7. T\* 160 to 320: 97, 19, 14. Above 320: 832, 173, 131. In all 971, 210, 160 | `cost_models.md` table e2 |
| R2b | the 160 records with a twist are 101 distinct orbits; all 101 could be followed in double precision | `results/090_replication/R2b/set.json` |
| `hristov/euler12431` (generic orbits of the Sofia searches), 408 audited | T\* 40 to 80: 143 of 390 decided at rung 0 (3 linearly stable, 140 linearly unstable), 247 undecided | table e |
| `hristov/sym4860_euler`, 200 audited | 0 of 200 decided at rung 0 | table e |
| `hristov/sym4860_free`, the open free-fall set of the same group, new sample here | of 60 records with T\* below 80, 1 closes to 1e-6 after one period in double precision and 57 miss by more than 1e-3; of 60 drawn from all T\*, none closes to 1e-6 | table a2 |
| `liliao_planar/equal695`, the open sister set of (B): same source, same 10-digit starting states | rung 0 decides 136 of 695 (2 linearly stable, 134 linearly unstable); by T\*: 0.53 decided at 40 to 80, 0.17 at 160 to 320, 0.02 above 320. Of 18 sampled orbits the refinement diverged for 18 and the twist failed for 18 (10 not elliptic, 8 ill-conditioned) | table e; `experiments/071_regular_pilot_verify/README.md` section 8 |

Reading, as expectations only:

- **(C), T\* from 14 to 80.** A linearly stable orbit in this range can be expected to be
  labelled and to give a twist in double precision in about two cases of three (8 of 12; a
  small base). A generic, strongly linearly unstable orbit of the same catalogue type mostly
  cannot even be followed for one period in double precision, so most of the 24,582 records
  would come out "undecided" at rung 0 unless the labeller's higher rungs are used on the
  catalogue's long starting strings.
- **(B), T\* median 228.** On the sister set the pipeline as it stands produced nothing usable:
  rung 0 decided 2 linearly stable orbits of 695, refinement and twist failed for every sampled
  orbit. (B) has the same 10-digit starting states, so the labeller's higher rungs have nothing
  to start from; a refinement step that works on this kind of orbit would have to be written
  and rehearsed on `equal695` first.

**The number of linearly stable orbits in (B) and in (C) is unknown and cannot be estimated
without breaking the seal.** The open sister sets say nothing reliable about it, and the overlap
table of experiment 012 must not be used for it.

**Minimum for an informative test.** The frozen protocol's own limits are: at least 30 linearly
stable orbits with a computable twist (H-graded) and at least 20 sampled orbits in each outcome
class (H-regular). For a yes/no rule the second is the binding one: with 20 orbits in a class a
one-sided exact 95% lower bound of 0.8 on the share predicted correctly needs all 20 to agree
(the bound is then 0.86); with 30 it needs 28; with 60 it needs 54 (`design.json`, key
`class_size_and_exact_lower_bounds`). With the yields above, (C) would need at least about 45
distinct linearly stable orbits that are not also in an open tier to deliver 30 with a twist,
and, as a rough judgement, 60 to 90 to fill both outcome classes. Whether it has them cannot be known
before the opening. An opening spent on a set that then yields fewer is an opening lost.

## 8. Candidate (D): how far the ladder must extend

Stored outputs of R3 (48 orbits of `liliao_large/roadmap_case1`, ladder 1e-5 to 1e-1, 16
neighbours per rung, 2,000 periods; `D_ladder.json`, `D_orbits.csv`):

- At rho = 0.03 every orbit has at least 0.75 of its neighbours regular. At rho = 0.1 the share
  runs from 0.06 to 1.00 (median 0.75): 15 orbits are below one half, 33 at or above it, 4 at
  1.00. The 15 measured radii lie between 0.049 and 0.087.
- So the whole set changes from regular to not regular inside one decade, and the old ladder
  stops in the middle of it.

Pilot on the 33 orbits above the old ladder (`s05`, four more distances, 16 neighbours each;
`D_pilot.json`, `D_pilot_orbits.csv`):

| Distance | 0.03 | 0.1 | 0.178 | 0.3 | 0.56 | 1.0 |
|---|---|---|---|---|---|---|
| Mean share regular (33 orbits) | 1.00 | 0.84 | 0.22 | 0.015 | 0 | 0 |
| Orbits with at least half regular | 33 | 33 | 1 | 0 | 0 | 0 |
| Mean CPU seconds per neighbour (0.03 and 0.1: all 48 orbits of R3) | 1.77 | 1.90 | 1.21 | 0.21 | 0.014 | 0.018 |
| Mean share of 2,000 periods integrated (0.03 and 0.1: all 48 orbits) | 1.00 | 0.99 | 0.61 | 0.11 | 0.007 | 0.006 |

**Answer: the ladder must reach 0.3.** One more half decade is enough: all 33 radii then lie
inside the ladder, between 0.107 and 0.178, and the radii of all 48 orbits between 0.049 and
0.178. Rungs at 0.56 and 1.0 add nothing (no regular neighbour except 1 of 528 runs at 1.0
under the label with the bound off). A neighbour at those distances is cheap, because it ends
early in a close approach or an escape: 1.2 CPU seconds at 0.178, 0.2 at 0.3, against 1.7 to 1.9
where every neighbour lives. The 2,112 pilot runs cost 0.21 CPU hours.

Two things follow for a test on (D).

1. The radii of this family span a factor 3.7. A ladder in half decades puts two rungs across
   that range, so a measured radius is an interpolation between two shares of 16 neighbours.
   A usable ladder needs quarter decades from 0.01 to 0.56 (0.01, 0.018, 0.03, 0.056, 0.1,
   0.178, 0.3, 0.56) and 32 neighbours per rung.
2. At rho = 1e-4 every orbit of (D) is regular. A yes/no outcome at a fixed small distance is
   one class only; the informative distance for this family is 0.1 (33 yes, 15 no in R3).

**What S2 says on these 48 orbits (exploratory, development data, computed here).** With the
conversion of experiment 084 and no fitted number, rho_S2 runs from 0.021 to 0.109 (median
0.058). For the 15 orbits inside the old ladder rho_50 / rho_S2 has median 1.27, the value seen
on the opened family (1.26). For all 48, with the pilot radii, the ratio runs from 0.94 to 6.5
(5% 1.15, median 1.90, 95% 4.4), and the rank correlation of rho_S2 with rho_50 is 0.32 (S2:
0.40; linear margin: -0.43). A rule "regular at rho when rho is below c times rho_S2" gives at
rho = 0.1: c = 1.26, 13 predicted yes against 33 measured, 28 of 48 right; c = 2.0, 32 against
33, 31 of 48 right. At rho = 0.03: 46 and 48 of 48 right (`tables.md` section D; `design.json`,
key `D_all_48`). The pilot radii rest on two rungs of 16 neighbours and are coarse. On this
family the conversion constant that fits the opened family predicts radii that are too small,
and the ranking is weak. That is a development finding the rule's designer should see before
the freeze. One possible cause, not examined: every record of this family is three circuits of
a shorter orbit (`experiments/012_canonical/README.md`), so S2 is computed on the tripled
period and its resonance orders refer to that.

**A fresh set of (D)** (`D_candidates.json`): seed 20261227, stream text
`liliao_large/roadmap_case1:round3`; excluded are the 2,571 records named in any earlier result
file and every record with the same orbit as one of them; 26,579 are eligible; the first 256 of
the draw order are listed, one record per orbit. As in R3, an orbit enters the set only if its
preparation and its twist status are ok. Proposed: 96 orbits, the eight rungs above, 32
neighbours per rung, 2,000 periods: 24,576 runs, 9.0 CPU hours (`design.json`, key
`D_proposed`; the costs at 0.018 and 0.056 are taken from the next larger measured rung).

## 9. Recommendation, with cost and wall time

**Use (A) as the primary set and (D) as the out-of-family set. Do not spend an opening on (B)
or (C) in round 3.**

| Role | Set | Orbits | Design | Uninformative when |
|---|---|---|---|---|
| Primary | (A): the `proposed_sample` lists of `A_candidates.json` | 223: st2 15, st3 32, st4 96, un3 16, un4 32, un5 32 | nine rungs 1e-5 to 1e-1, 32 neighbours per rung, 2,000 periods; outcome with the departure bound off; yes/no outcome registered at rho = 1e-3 ("at least half of the 32 neighbours regular"), with 3e-4 and 3e-3 reported | fewer than 20 linearly stable orbits in either outcome class at 1e-3; or fewer than 30 linearly stable orbits with a computable twist; or, for a statement about the linearly unstable orbits, fewer than 20 sampled |
| Out of family | (D): the first 96 orbits of `D_candidates.json` that pass preparation and twist | 96 | eight rungs 0.01 to 0.56 in quarter decades, 32 neighbours per rung, 2,000 periods; yes/no outcome registered at rho = 0.1 | fewer than 20 orbits in either outcome class at 0.1; or more than one third of the radii outside the ladder |
| Not used | (B), (C), the open sets of (E) | | | |

| Set | Item | CPU hours |
|---|---|---|
| A | labels at rung 0 | 0 (stored for the whole family) |
| A | preparation with twist, 223 orbits | 0.18 |
| A | conversion of S2 to a distance, 143 orbits | 0.20 |
| A | neighbour runs, 64,224 | 33.8 |
| A | re-check of every fourth neighbour at tolerance 1e-15, if kept (0.215 of the neighbour cost in opening 1) | 7.3 |
| A | re-check at 113 bits, if kept (opening 1: 144 runs of 500 periods) | 4.9 |
| D | labels, preparation and twist | 0.06 |
| D | neighbour runs, 24,576 | 9.0 |
| D | re-check of every fourth neighbour | 2.2 |
| | **Total** | **57.6**, or 43.2 without the re-checks |

(`tables.md`, last section; `design.json`, key `cost_table`.) **Wall time on 8 workers: 7.3
hours, or 5.5 hours without the re-checks**, at 0.98 CPU hours per worker hour (the ratio
measured in opening 1 on 10 workers and in R2b on 8), on a machine that is otherwise idle.

**Weakest point of the recommendation.** Neither set is sealed data, and both are families the
campaign has already seen from the inside. (A) is the family whose 141 sampled linearly stable
orbits are now the data on which the rule and its constant are being chosen; its fresh orbits
lie on the same mass grid, at least 3 steps (0.003 in mass) from a development orbit, where the
radius is still correlated with that of its neighbours; and its three bands of smallest margin,
where linear stability and regularity part most often, are used up or nearly so (st1 none left,
st2 15, un1 and un2 none). A pass on (A) therefore shows that the rule holds for unseen orbits
of one family, mostly of healthy margin, not that it carries to another family. (D) is the
only affordable check of that, and development data already show the rule with the constant of
the opened family failing there at rho = 0.1 (28 of 48). If the rule is frozen with that
constant, the out-of-family result is predictable in advance; if the constant is refitted with
R3 in view, (D) stops being independent of it.

## 10. Limits

- Every expectation for a fresh sample of (A) assumes that the unsampled orbits behave like the
  sampled ones of their stratum. The strata st2 and st3 are thin bands in the mass plane, and
  the proposed st3 and un3 orbits come from the 59 and 49 that pass the guard, not from the
  whole band.
- The exclusion list is a text search. Compressed binary files (`.npz`) cannot be searched
  that way; those under `results/084`, `100` and `101` are built from the 417 according to
  their scripts, which was not checked byte by byte. Experiments 100, 101 and 103 were still
  running when this was written; step 1 should be run again before the lists are frozen.
- The 1,000 anchor orbits of the boundary fit of opening 1 are not excluded: that fit used
  their labels only, and labels exist for every orbit.
- The cost of (A) is the mean of the 417 by stratum. The per-orbit cost varies (st4: median
  1,007 s, largest 1,149 s in the frozen design). The run times of opening 1 were measured under load
  averages up to 17 (`stages.jsonl` of the run folder).
- For (B) and (C) every number is an analogy from open sets: steps per unit T\* between 8.8 and
  23.3, costs with every neighbour alive, yields from sets with a different mix of linearly
  stable and linearly unstable orbits. The free-fall sample (`sym4860_free`) has no linearly
  stable orbit by its open flags, so it says how generic orbits behave in double precision, not
  how linearly stable ones do.
- The twist code was never run on an orbit that starts at rest, and it failed on all 18 sampled
  orbits of the sister set of (B). Both would need a rehearsal on open orbits before an opening.
- The pilot of section 8 measured only the 33 orbits above the old ladder, with 16 neighbours
  per rung, and its new rungs are quarter decades. The radii it gives are coarse. The 33 orbits
  are no longer unmeasured at those distances, which does not matter for a test: R3's orbits
  were development data already.
- The conversion of S2 to a distance for R3 uses the mean of kappa over the neighbour draws,
  one choice among several (`experiments/084_opening1_diagnosis/README.md` section 3).
- `data/SEALED_FILES.md` section 7 stands: for (C) and for 40 records of (B) it can no longer
  be shown from the folder that nobody saw stability data. This experiment adds nothing to
  that, and nothing here repairs it.

## 11. Files

| File | Content |
|---|---|
| `r3lib.py` | paths, the seal check, the proposed numbers for (A), copies of two frozen functions |
| `s01_A_sampling.py` | exclusion list, strata, seeded order, proposed sample, measured cost per rung, outcome shares by stratum |
| `s02_profiles.py` | counts, masses and T\* of all 24 subsets; stored neighbour and twist data per subset |
| `s03_cost_models.py` | unit costs, steps per period against T\*, yields by band of T\*, predictions for (B) and (C) |
| `s04_D_ladder.py` | R3 share curves, conversion of S2 to a distance, measured cost per rung |
| `s05_D_pilot.py` | four further rungs for the 33 orbits of R3 above the ladder |
| `s06_design.py` | design tables for (A), pooled numbers and candidate list for (D), the open equal-mass orbits, the cost table |
| `results/102_round3_sets/A_candidates.json` | **the deliverable for (A)**: per stratum, counts, the draw order with margins, the proposed sample |
| `results/102_round3_sets/A_exclusions.json` | the 1,172 excluded ids and the files that name them |
| `results/102_round3_sets/A_cost_basis.json` | cost per neighbour by stratum and rung, and outcome shares, from the 417 |
| `results/102_round3_sets/D_candidates.json` | the draw order for a fresh set of (D) |
| `results/102_round3_sets/D_ladder.json`, `D_orbits.csv`, `D_conversion.jsonl` | R3 with rho_S2 |
| `results/102_round3_sets/D_pilot.json`, `D_pilot_orbits.csv`, `D_pilot_neighbours.jsonl`, `D_pilot_console.log` | the pilot |
| `results/102_round3_sets/profiles.json`, `profiles.md` | all subsets |
| `results/102_round3_sets/cost_models.json`, `cost_models.md`, `steps_free_fall_dev.jsonl` | costs and yields |
| `results/102_round3_sets/design.json`, `tables.md` | design numbers and the cost table |
