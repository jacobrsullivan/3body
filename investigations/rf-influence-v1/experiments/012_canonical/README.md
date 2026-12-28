# Experiment 012: canonical forms, orbit identities, families

Date: 24 December 2026. Tiers used: all, **identity fields only** (masses, starting states,
periods, relative rotation, names, words, syzygy sequences). No stability field was read while
identities and families were built; the one script that reads source flags
(`04_flags_by_family.py`, development and validation subsets only) was run after the family
rules were frozen. No monodromy matrix, stability index, margin or verdict was computed for any
orbit, lock-box or not: the integrations here are flow plus quadratures, no variational
equations. `RFI_UNSEAL_LOCKBOX` was never set.

## Purpose

Before any split or any predictor (notes/04 section 4):

1. a description of an orbit that does not depend on scale, mass unit, body order, starting
   phase, orientation, mirror image or time direction (`src/rfi/canonical.py`);
2. a table that maps every catalogue record to an orbit identity and a family
   (`data/derived/orbit_index.csv.gz`, `.parquet`, columns in `orbit_index_schema.md`);
3. the design of a leak audit (`LEAK_AUDIT_DESIGN.md`).

## How to run

From the investigation root, in this order (`.env/bin/python <script>`). No random numbers are
used anywhere (no seed is needed); every pool has 4 workers and single-threaded linear algebra.

| step | script | what it does | wall time here (machine load average 60 to 120) |
|---|---|---|---|
| 1 | `experiments/012_canonical/01_fingerprints.py` | double-precision fingerprints of 215,730 records (all Shanghai subsets, benchmarks, six small Sofia subsets) | 31 min |
| 2 | `experiments/012_canonical/02_build_index.py` | identities, families, index, summary (first pass) | 3.5 min |
| 3 | `experiments/012_canonical/01b_candidate_fingerprints.py` | fingerprints (128-bit where double precision fails) of 76 records that share T* to 1e-5 with a record of the other source; sub-period search up to T/60 for 264 records | 27 min |
| 4 | `experiments/012_canonical/02_build_index.py` | second pass, final index | 3.5 min |
| 5 | `experiments/012_canonical/03_validate_rules.py` | evidence for tolerances, audits of the rules | 1 min |
| 6 | `experiments/012_canonical/04_flags_by_family.py` | source flags by family, development and validation subsets | 15 s |
| 7 | `experiments/012_canonical/05_twin_check_multiprecision.py` | 128-bit check of six pairs | 5 min |
| 8 | `experiments/012_canonical/06_readme_tables.py > results/012_canonical/readme_tables.md` | the tables below | 5 s |

Tests: `.env/bin/python -m pytest tests/test_canonical.py -q` (64 tests, 4 to 14 s).

## Files

| file | content |
|---|---|
| `src/rfi/canonical.py` | scale-free scalars, fingerprint integrator, comparison, T* string clustering, topological symbols, record transformations |
| `tests/test_canonical.py` | invariance under rescaling (length and mass), rotation, reflection, relabelling, phase shift, time reversal and all together, on the figure-eight, two Lagrange orbits and one orbit of each development mass family; multiple covers; twins; symbols; the whitelist |
| `FAMILY_RULES.md` | the family rules, frozen (SHA-256 below) |
| `LEAK_AUDIT_DESIGN.md` | deliverable 3 |
| `data/derived/orbit_index.csv.gz`, `.parquet` | the index, 684,909 rows, 33 columns (24 MB, 32 MB) |
| `data/derived/orbit_index_schema.md` | column definitions |
| `data/liliao_large/duplicate_groups_ids.json` | input of step 5, part F: the record ids of each documented duplicate group of `spatial10059`, and nothing else (ids-only copy of the sealed file `data/liliao_large/sealed/duplicate_check.json`, written by `data/strip_sealed_copies.py`) |
| `results/012_canonical/fp/*.jsonl` | one fingerprint per line (361 MB); `zy_*`, `zz_*` are the step-3 files and override earlier lines of the same record |
| `results/012_canonical/index_summary.json` | counts, overlap matrices, evidence for the T* rule |
| `results/012_canonical/validation_rules.json` | step 5 |
| `results/012_canonical/unresolved_cases.json` | the unresolved cases, one entry each |
| `results/012_canonical/twin_candidates_fingerprint.csv`, `sofia_near_tstar_pairs.csv`, `fingerprint_near_pairs.csv` | pairs with nearly equal T* and their fingerprint distances |
| `results/012_canonical/tstar_coincidences_rejected.json` | T* coincidences between sources that the fingerprints reject |
| `results/012_canonical/lockbox_orbits_in_open_tiers.csv` | lock-box records whose orbit is also listed in an open tier |
| `results/012_canonical/flags_by_family.csv`, `.json` | step 6 |
| `results/012_canonical/twin_check_multiprecision.json` | step 7 |
| `results/012_canonical/readme_tables.md` | step 8 |

## The canonical description (`rfi.canonical`)

Units: G = 1; mbar = (m1 + m2 + m3)/3; E total energy in the centre-of-mass frame; length unit
mbar^2/|E|, time unit mbar^(5/2)/|E|^(3/2).

| quantity | definition | invariant under |
|---|---|---|
| mass set | sorted m_i/(m1+m2+m3); index columns m_min/m_max, m_mid/m_max | body order, mass unit |
| `tstar` | T \|E\|^(3/2) / mbar^(5/2). For masses (1,1,1) this is the Sofia T*. The Shanghai tables print T \|E\|^(3/2) with the masses as given, kept as `tstar_source_units` | scale, mass unit, everything else |
| `lstar` | \|L\| \|E\|^(1/2) / mbar^(5/2) | the same |
| relative rotation | rotation over the primitive period, as theta x sign(L_z) in (-pi, pi] (planar, L != 0), \|theta\| otherwise | reflection and time reversal flip theta and L together |
| primitive period | state at T/k (k = 2..12; 2..60 in step 3) compared with the start up to a proper rotation, same labels; accepted below a normalised mismatch of 1e-4. `prim_mult` = largest accepted k; 0 for a relative equilibrium | - |
| fingerprint, time-averaged part | for each pair distance r(t): <r>, sqrt(<r^2>), <1/r> and the amplitudes of harmonics 1..8 of r(t), in the length unit. The integrals are extra equations of the Taylor integrator (no sampling, no aliasing) | phase, rotation, reflection, time reversal, scale; body order by minimising over mass-preserving permutations |
| fingerprint, extrema | smallest and largest value over the period of each pair distance and of the moment of inertia, from event detection | the same |

Cost: one flow integration per record, 1.5 ms (roadmap) to 70 ms (spatial) on a free core;
215,730 records took 31 minutes on 4 workers of a heavily loaded machine.

**Sofia records are not integrated** (except six small subsets used as a check): most cannot be
followed for one period in double precision. Their identity is the published T* string, by the
rule of `data/hristov/PROVENANCE.md`: rows with the same T* are starting states of one solution.

### Tolerances and how they were chosen

All numbers: computed here, `results/012_canonical/index_summary.json` and
`validation_rules.json`.

| tolerance | value | evidence |
|---|---|---|
| Sofia T* strings: two rows are one orbit if \|dT*\|/T* <= 10^-(d-4), d = nominal digits of the shorter file (60, 80, 100, 150, 180) | 1e-56 for the 60-digit file | largest difference accepted inside an orbit 4.8e-60; smallest gap between two orbits 1.8e-50 (the pair fig8sat821 607/608), next 9.1e-31. The count of printed digits of a single row must not be used: a number ending in zeros prints as few as 54 digits, which would put the tolerance at 1e-50, next to that gap. Result: 230,450 orbits from 471,427 rows; every orbit has at most two distinct Euler states and at most two distinct stop triangles. Matches the counts of `data/hristov/PROVENANCE.md` for every subset and every pairwise overlap listed there |
| `TOL_TSTAR`, relative difference of primitive T* between two fingerprinted copies | 1e-6 | published accuracy of the worst source (10 decimals, T off by up to 1e-5) |
| `TOL_FP`, fingerprint distance | 1e-5 | Sofia check, 2,604 records with a good fingerprint: 922 pairs that the strings call one orbit (different starting states) have distances from 1e-15 up, 917 below 1e-5, 5 between 1.4e-5 and 9.1e-5 (long orbits at the limit of double precision). 684 pairs of different orbits with T* within 1e-6: 683 above 1e-5, 1 at 9.8e-6 (chor462 357/358). Spatial catalogue: copies up to 1.2e-6, twins from 6.7e-5. Shanghai rows matched to a Sofia starting state: 113 pairs, largest 6.5e-6 |
| the same without the extrema | not usable | 59 of the 684 pairs of different orbits fall below 1e-5 |
| `TOL_SUB`, mismatch at T/k | 1e-4 | accepted: `roadmap_case1` up to 6.1e-5, `unequal1349` 4.8e-5, `spatial10059` 5.4e-6; rejected: from 1.8e-4 (`stab971`), 4.1e-4 (spatial), 6.7e-4 (`fig8sat821`). **The margin is a factor 3.** Columns `prim_mismatch` and `nearest_other_subperiod_mismatch` allow another threshold |
| Shanghai equal-mass row = Sofia row by starting state | distance 1e-6 in (vx, vy) or triangle shape, and T* within 1e-5 | `equal695`: 289 rows within 1e-9 of a Sofia Euler state, 322 within 1e-6, none between 1e-6 and 1e-4 |
| good fingerprint | virial residual below 1e-6 and closure below 1e-3 | virial residual = sum m_i m_j <1/r_ij> / (2\|E\|) - 1, zero for a periodic orbit; a check that does not depend on the closure |

## Results

Tables: `results/012_canonical/readme_tables.md` (step 8), copied here.

### Counts per subset

| source | subset | tier | records | distinct orbits | families | `family_alt` | good fingerprints | records with prim_mult > 1 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| benchmarks | `benchmarks21` | dev | 21 | 20 | 4 | 4 | 21 | 0 |
| liliao_large | `roadmap_case1` | dev | 29,150 | 29,065 | 1 | 1 | 29,150 | 29,150 |
| liliao_large | `roadmap_case2` | dev | 35,895 | 35,895 | 1 | 1 | 35,895 | 0 |
| liliao_large | `nonhier135445` | lockbox | 135,445 | 135,445 | 1 | 1 | 135,445 | 0 |
| liliao_large | `spatial10059` | lockbox | 10,059 | 9,681 | 1,106 | 5,502 | 10,056 | 957 |
| liliao_large | `pianotrio` (view) | lockbox | 273 | 273 | 165 | 89 | 273 | 29 |
| liliao_planar | `equal695` | dev | 695 | 695 | 19 | 19 | 679 | 1 |
| liliao_planar | `freefall316` | dev | 316 | 314 | 15 | 15 | 271 | 1 |
| liliao_planar | `unequal1349` | lockbox | 1,349 | 1,349 | 1,233 | 1,233 | 1,313 | 4 |
| hristov | `stab971` | validation | 971 | 685 | 13 | 13 | 885 | 0 |
| hristov | `sym4860_euler` | dev | 4,860 | 4,860 | 20 | 20 | 2 | 0 |
| hristov | `sym4860_free` | dev | 4,860 | 4,860 | 20 | 20 | 2 | 0 |
| hristov | `euler12431` | validation | 12,431 | 6,333 | 26 | 26 | 0 | 0 |
| hristov | `euler_add332` | validation | 332 | 332 | 11 | 11 | 0 | 0 |
| hristov | `free24582` | lockbox | 24,582 | 12,409 | 14 | 14 | 0 | 0 |
| hristov | `fig8sat821` | dev | 821 | 614 | 1 | 1 | 821 | 0 |
| hristov | `chor164_nontriv` | dev | 164 | 129 | 10 | 10 | 68 | 0 |
| hristov | `chor164_triv259` | dev | 259 | 196 | 1 | 1 | 237 | 0 |
| hristov | `chor462` | dev | 462 | 347 | 1 | 1 | 462 | 0 |
| hristov | `new123` | dev | 123 | 114 | 17 | 17 | 117 | 0 |
| hristov | `euler421562` | validation | 421,562 | 211,524 | 26 | 26 | 10 | 0 |
| hristov | `euler_stable8` (view) | validation | 8 | 7 | 5 | 5 | 0 | 0 |
| hristov | `euler_free35` (view) | validation | 35 | 35 | 11 | 11 | 0 | 0 |
| hristov | `free_selfdual236` (view) | lockbox | 236 | 236 | 14 | 14 | 0 | 0 |
| **all (views not counted)** | | | **684,357** | **442,572** | **2,374** | 6,770 | 215,434 | 30,113 |

Rows in the index including views: 684,909.

| | records | distinct orbits | families |
|---|---:|---:|---:|
| source benchmarks | 21 | 20 | 4 |
| source hristov | 471,427 | 230,450 | 31 |
| source liliao_large | 210,549 | 210,086 | 1,109 |
| source liliao_planar | 2,360 | 2,358 | 1,256 |
| tier dev | 77,626 | 72,145 | 42 |
| tier lockbox | 171,435 | 158,884 | 2,350 |
| tier validation | 435,296 | 212,416 | 26 |

Orbits by the tiers that list them: validation only 211,612; lock-box only 158,815; dev only
71,300; dev and validation 776; dev and lock-box 41; all three 28.

### Families by rule (views not counted)

| rule | families | orbits | records | largest family (orbits) | median family (orbits) |
|---|---:|---:|---:|---:|---:|
| `mass_sheet` | 3 | 200,405 | 200,494 | 135,445 | 35,895 |
| `spatial_name` | 1,106 | 9,681 | 10,059 | 2,792 | 4 |
| `bench_construction` | 3 | 19 | 19 | 10 | 5 |
| `fig8_source` + `fig8_topology` | 1 (`EQ-FIG8`) | 1,058 + 143 | 2,094 + 324 | 1,201 | - |
| `euler_cell` | 24 | 217,265 | 445,176 | 27,490 | 7,061 |
| `freefall_cell` | 5 | 12,366 | 24,556 | 8,219 | 1,887 |
| `unequal_word_link` | 9 (existing equal-mass families) | 110 | 110 | 67 | 1 |
| `unequal_word` | 1,224 | 1,239 | 1,239 | 2 | 1 |
| `freefall_mass_triple` | 8 | 286 | 286 | 69 | 31 |

Rules: `FAMILY_RULES.md`, SHA-256
`7865abfb4a789fecfa1d11d596c39b3d1bb3aa4d72368ac09a78e891e50b5424`, recorded at 18:31 on
24 December 2026 (`results/012_canonical/FAMILY_RULES.sha256`), before step 6 was run.

The equal-mass, planar, zero-angular-momentum class (all of Sofia, `equal695`, 30 rows of
`freefall316`) is 230,832 orbits in 30 families: the figure-eight family (1,201 orbits) and 29
region cells. A topological class (from a word or a syzygy sequence) is known for 8,723 of them
only. Where two subsets give a class for the same orbit, the classes agree: 319 orbits, 282 of
them with one class from a free-group word and the other from a syzygy sequence, 0 conflicts
(this checks the word-to-syzygy conversion in `rfi.canonical`).

### Overlap between subsets (orbits listed in both; diagonal = distinct orbits)

Subsets with no overlap with any other are left out of the columns: `roadmap_case1`,
`roadmap_case2`, `spatial10059`, `unequal1349`.

| | bench | nonhier | equal695 | freefall316 | stab971 | sym4860 (either) | euler12431 | euler_add332 | free24582 | fig8sat821 | chor164_nontriv | chor164_triv259 | chor462 | new123 | euler421562 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `benchmarks21` | 20 | . | 1 | . | 1 | . | 1 | . | . | 1 | . | 1 | 1 | . | 1 |
| `nonhier135445` | . | 135,445 | 1 | . | 1 | . | 1 | . | . | . | . | . | . | . | 1 |
| `equal695` | 1 | 1 | 695 | . | 116 | . | 33 | . | . | 1 | . | 1 | 1 | . | 243 |
| `freefall316` | . | . | . | 314 | . | 3 | 2 | . | 17 | . | . | . | . | . | 3 |
| `stab971` | 1 | 1 | 116 | . | 685 | . | 7 | . | . | 64 | . | 9 | 35 | . | 47 |
| `sym4860_euler` = `sym4860_free` | . | . | . | 3 | . | 4,860 | 35 | 1 | 53 | . | . | . | . | . | 76 |
| `euler12431` | 1 | 1 | 33 | 2 | 7 | 35 | 6,333 | . | 22 | 22 | 4 | 6 | 6 | 26 | 6,333 |
| `euler_add332` | . | . | . | . | . | 1 | . | 332 | 1 | . | . | . | . | . | 78 |
| `free24582` | . | . | . | 17 | . | 53 | 22 | 1 | 12,409 | . | . | . | . | . | 27 |
| `fig8sat821` | 1 | . | 1 | . | 64 | . | 22 | . | . | 614 | . | 49 | 49 | . | 195 |
| `chor164_nontriv` | . | . | . | . | . | . | 4 | . | . | . | 129 | . | . | . | 13 |
| `chor164_triv259` | 1 | . | 1 | . | 9 | . | 6 | . | . | 49 | . | 196 | 50 | . | 21 |
| `chor462` | 1 | . | 1 | . | 35 | . | 6 | . | . | 49 | . | 50 | 347 | . | 14 |
| `new123` | . | . | . | . | . | . | 26 | . | . | . | . | . | . | 114 | 111 |
| `euler421562` | 1 | 1 | 243 | 3 | 47 | 76 | 6,333 | 78 | 27 | 195 | 13 | 21 | 14 | 111 | 211,524 |

The Sofia-internal entries equal those of `data/hristov/PROVENANCE.md`, "Overlap between
sub-sites".

### Sofia against Shanghai, equal masses

| Shanghai (or benchmark) subset | equal-mass records | distinct orbits | also listed by Sofia | by which Sofia subsets |
|---|---:|---:|---:|---|
| `equal695` | 695 | 695 | 322 | euler421562 243, stab971 116, euler12431 33, fig8sat821 / chor462 / chor164_triv259 1 (the figure-eight) |
| `freefall316` | 30 | 28 | 18 | free24582 17, sym4860 3, euler421562 3, euler12431 2 |
| `nonhier135445` | 1 | 1 | 1 | stab971 row 2 = euler12431 row 23 = euler421562 row 24 (also `equal695` I.B-1) |
| `roadmap_case1`, `roadmap_case2` | 1 each | 1 each | 0 | angular momentum not zero |
| `benchmarks21` | 6 | 5 | 1 | the figure-eight |

- `equal695`: the 322 matches are by starting state; for the 113 of them where the Sofia orbit
  has a good double-precision fingerprint, the fingerprints agree (largest distance 6.5e-6).
  The other 373 rows are not found in Sofia: 361 have T* above 211.4, the largest T* of the
  Sofia Euler searches (only `stab971` reaches further, to 800), and 12 lie between 201 and 211.4.
  Every Sofia orbit with T* within 1e-5 of one of the 373 was fingerprinted (128-bit where
  needed): 28 coincidences, all with `stab971` rows, all different orbits (distance 4.7e-4 or
  more; `tstar_coincidences_rejected.json`). One of them, `equal695` I.A-140 against `stab971`
  row 316, has equal time averages (3.5e-10) and different extrema (4.7e-4): a twin of the orbit
  that `equal695` lists as I.A-183 and `stab971` as row 316.
- `freefall316`, masses (1,1,1): 19 rows match a Sofia stop triangle (18 orbits: F12 and F13 are
  the two stop triangles of one Sofia orbit). F23 and F24 are one orbit by fingerprint and are
  not in Sofia. For the 11 unmatched rows the 15 T* coincidences with Sofia are all rejected by
  fingerprint (distance 1.1 or more). The double-precision fingerprints of F12 and F13 differ by
  6.7e-5, above the tolerance: an example of a copy the fingerprint alone would have missed.
- The equal-mass member of the lock-box family `nonhier135445` is a Sofia orbit
  (fingerprint distance 6e-14 to `euler12431` row 23).

### Lock-box records whose orbit is also listed in an open tier

79 records, 69 orbits: 78 rows of `free24582` (68 orbits: 53 also in `sym4860`, 27 in
`euler421562`, 22 in `euler12431`, 17 in `freefall316`, 1 in `euler_add332`, with overlaps) and
`nonhier135445` (1.000, 1.000). Their
source flags and published multipliers sit in development or validation subsets. List:
`results/012_canonical/lockbox_orbits_in_open_tiers.csv`. In addition 19 families hold both
lock-box and open-tier orbits (`readme_tables.md`): the 17 region cells and `EQ-FIG8` that
`free24582` and the word-linked `unequal1349` orbits fall into, and `LL-NH`.

### Things found about single catalogues

1. **`roadmap_case1` lists 85 orbits twice.** The mass points (m1, m2, 1) and (m1/m2, 1/m2, 1) are
   the same physical system with bodies 2 and 3 exchanged and the mass unit changed; where both
   are in the table the two rows are the same orbit (fingerprint distance at most 8.8e-8, for
   example (0.10, 0.50) and (0.20, 2.00)). 29,150 rows, 29,065 orbits. No such pair in
   `roadmap_case2` or `nonhier135445`.
2. **Every `roadmap_case1` row is three circuits of a shorter relative periodic orbit** at the
   1e-4 threshold (mismatch at T/3: 325 rows above 1e-7, 5 above 1e-6, largest 6.1e-5; closure
   at T about 6e-11). `data/liliao_large/PROVENANCE.md` caveat 6 left open whether these are
   exact triple covers; the index cannot decide that either, it records `prim_mult = 3` and the
   mismatch. A label computed over the stated period sees the cube of the multipliers of the
   shorter orbit.
3. **`spatial10059`: 957 rows are k circuits of a shorter relative periodic orbit** (k from 2 to
   51; 68 rows above 12), far more than the 101 rows that return in the inertial frame
   (PROVENANCE caveat 7), because most return only after a rotation about the angular momentum.
4. **`spatial10059`: 378 orbits are listed twice** (756 records), and **54 pairs are twins, not
   copies.** `data/liliao_large/PROVENANCE.md` counts 381 groups of copies from time-averaged
   invariants. 364 of these groups are one orbit here; 17 are split because the extrema differ.
   The three pairs that PROVENANCE names as copies with conflicting source flags (O221/O191 and
   O287/O314 at m3 = 0.4, O45/O61 at 1.8) are among the 17, and the fourth pair it names
   (O401/O35 at 0.9, "a multiple cover and its once-traversed orbit") is a twin pair here as
   well: O401 is two circuits of a relative periodic orbit that is the twin of O35. In 128-bit
   arithmetic (step 7) all eight orbits close to 7.2e-13 or better, their time averages agree to
   2e-8 ... 3e-6 and their extrema differ by 4.2e-4 ... 5.4e-3, the same numbers as in double
   precision. So these pairs are two different orbits each, and conflicting flags are
   what one expects of a pair born together; the statement in PROVENANCE that "at least 4 flags
   of the 3-D table are wrong or tolerance-dependent" does not follow. (The flags themselves
   were not read here.)
5. **Twins in general.** 93 twin groups, 187 orbits (column `twin_group`): 59 pairs from
   fingerprints (54 in `spatial10059`, 3 involving `equal695`, 2 in `unequal1349`;
   `twin_candidates_fingerprint.csv`) and 38 Sofia pairs whose T* agree to better than 1e-12. Time averages cannot tell the members apart; for the Sofia pair
   607/608 they agree to 2.6e-16 in 128-bit arithmetic while the extrema differ by 1.2e-4.
6. **No Sofia row is a multiple cover of another Sofia row**: 46 T* lie within 1e-9 of an integer
   multiple of another T*, none closer than 4.5e-14 (exact multiples would agree to the printed
   digits).

### Source flags by family (development and validation subsets only)

Step 6, `results/012_canonical/flags_by_family.csv`. The flags are the catalogues' own
statements, not the campaign's labels. 91,360 records, 79,170 orbits: 46,568 flagged linearly
stable, 31,318 flagged not, 1,282 without a flag, 2 with conflicting flags (the two starting
states that `stab971` flags and `fig8sat821` does not; both in `EQ-FIG8`).

| family | orbits flagged linearly stable | flagged not | no flag |
|---|---:|---:|---:|
| `LL-RM1` | 29,065 | 0 | 0 |
| `LL-RM2` | 16,739 | 19,156 | 0 |
| `LL-NH` (one orbit, through its validation-tier copies) | 1 | 0 | 0 |
| `EQ-FIG8` | 271 | 928 | 0 (2 conflicts) |
| 24 Euler cells together | 484 | 11,223 | 971 |
| 4 free-fall cells, 8 free-fall mass triples | 0 | 0 | 311 |
| `BENCH-lagrange` / `BENCH-euler` / `BENCH-hierarchical_circular` | 4 / 0 / 4 | 6 / 5 / 0 | 0 |

Per Euler cell (rho band i, sector j; flagged linearly stable / flagged not):

| | p0 | p1 | p2 | p3 | p4 | p5 |
|---|---|---|---|---|---|---|
| r0 | 8 / 71 | 48 / 32 | 35 / 27 | 7 / 38 | 0 / 85 | 0 / 2,338 |
| r1 | 7 / 183 | 33 / 34 | 206 / 5 | 56 / 5 | 31 / 46 | 52 / 759 |
| r2 | 0 / 234 | 0 / 2,428 | 1 / 520 | 0 / 155 | 0 / 570 | 0 / 709 |
| r3 | 0 / 1 | 0 / 1,269 | 0 / 1,057 | 0 / 93 | 0 / 222 | 0 / 342 |

- Of the 31 families with any flag, 3 hold only orbits flagged linearly stable (`LL-RM1`,
  `LL-NH` with its single open-tier orbit, `BENCH-hierarchical_circular`), 14 only orbits flagged
  not, 14 both.
- All 484 flagged-stable orbits of the cells lie in 11 of the 24 cells, 483 of them in the two
  bands with rho below 0.5. **These are not rates.** The flagged orbits of a cell come from searches with
  different selection: `stab971` lists only orbits flagged linearly stable (T* < 800), `sym4860`
  only orbits described as not stable, and only `euler12431` (T* < 70) flags both, with 7 orbits
  flagged linearly stable among 6,333.
- Subfamilies (cell plus topological root) among flagged orbits: 5,274, of which 448 hold an
  orbit flagged linearly stable and 6 hold both kinds.
- For the two development mass families the family is the whole table, so a family split gives
  one family with both flags (`LL-RM2`) and one with a single flag (`LL-RM1`).

## Unresolved cases

`results/012_canonical/unresolved_cases.json` and the items below.

1. **The spatial family rule.** The rule of the task (one family per name `O_n` across m3) is
   implemented in `family_id`, but n is the rank by period inside one m3 (checked: names run
   1..N without gaps and T increases with n for each of the 20 values of m3), so it does not
   follow a continuation. After merging names that share an orbit or a twin pair, 1,504 names
   become 1,106 families, one of which holds 2,792 of the 9,681 orbits. `family_alt` groups by
   the canonical topological sequence instead: 5,502 families, 5,169 of them single orbits, 200
   spanning more than one m3 (4,166 orbits). For 366 of the 378 orbits listed twice the two rows
   give the same canonical sequence; for 12 they do not, so the sequence is not a perfect
   invariant either. Neither grouping is a verified lineage. Decision needed in the protocol.
2. **`roadmap_case1`: triple covers or satellites** (item 2 above).
3. **Two pairs with a fingerprint distance between 1e-5 and 1e-3**, kept as different orbits:
   `freefall316` F11/F16 (masses 1, 0.8, 0.6; 5.7e-5) and `spatial10059` O243/O305 at m3 = 0.6
   (1.0e-3 with extrema, 1.3e-5 without). The free-fall data have 10 decimals and double
   precision is at its limit there; a third pair of this kind, F12/F13 with masses (1, 1, 1) at
   6.7e-5, is one orbit by the Sofia rule, so F11/F16 may well be one orbit too.
4. **One pair with equal fingerprints and different words**, kept as different orbits and marked
   as a twin group: `equal695` II.C-185 and II.C-248 (distance 4.8e-6, T* equal to 1.4e-10).
5. **Five twin pairs whose members fall into different families** (two in `unequal1349` with
   different words, three in neighbouring Euler cells): `index_summary.json`,
   `twin_pairs_in_different_families`.
6. **95 records without a usable fingerprint** are their own orbit by default: 12 of `equal695`
   (not matched by starting state either), 44 of `freefall316`, 36 of `unequal1349`, 3 of
   `spatial10059` (close approaches in double precision). A copy among them would not be seen.
7. **Sofia rows that only the 60-digit file lists** cannot be checked beyond their digits: two
   different orbits whose T* agree to more than 56 digits would be merged. None is known; the
   closest known pair differs at 1.8e-50.

## Limits

- Identity means: same primitive orbit up to scale, mass unit, relabelling of bodies (equal
  masses only can be exchanged), phase, rotation, reflection and time reversal. A mirror image
  and a time-reversed copy are the same orbit here by design.
- The fingerprint rule has measured error rates on the Sofia check: 5 of 922 copies not
  recognised, 1 of 684 near-T* pairs of different orbits not separated. The Sofia identities do
  not depend on it; the Shanghai ones do.
- The sub-period search stops at T/12 (T/60 for 264 flagged records). A multiplicity above that
  is not seen.
- No Newton refinement was done. `equal695` and `unequal1349` are converged to about 1e-8 by
  their source, which is the noise floor of their fingerprints.
- The region cells are a fixed grid on the starting-state plane, not a dynamical classification;
  splits by region need a gap between cells.
- A topological class is known only where a source gives a word or a syzygy sequence (8,723 of
  230,832 equal-mass orbits); `subfamily_id` is therefore not a safe split unit.
- The explanation of twins in the module docstring (two orbits near one invariant torus) is an
  interpretation; it was not tested.
- The flags table uses source flags of development and validation subsets. Reading the
  validation tier should be entered in `results/registry.csv` by the coordinator (one look, no
  candidate involved).
- Wall times were measured on a machine with load average 60 to 120; they overstate the cost.

## Seal weaknesses noticed (not used, reported for repair)

- `rfi.catalog.load` strips stability keys from `given` only. Sofia records also carry
  `derived.stability_class`, `derived.linearly_stable` and `derived.max_abs_multiplier`, and these
  stay in lock-box records of `free24582`. This experiment reads records only through
  `rfi.canonical.identity_view`, a whitelist, so the values were never read here.
- `data/liliao_large/sealed/duplicate_check.json` holds source flags of lock-box records under
  the key `flags`. (The file lay at `data/liliao_large/duplicate_check.json` when this experiment
  ran; it was moved into `sealed/` on 24 December 2026 at 20:49, `LOGBOOK.md` entry 5.) This
  experiment needs only the key `ids` of each group. Since 25 December 2026 step 5
  (`03_validate_rules.py`, part F) reads `data/liliao_large/duplicate_groups_ids.json`, a copy
  that holds the record ids of each group and nothing else, written by
  `data/strip_sealed_copies.py`; the sealed file is not opened
  (`notes/11_completeness_review.md`, finding 4; `data/SEALED_FILES.md`).
  `data/liliao_large/PROVENANCE.md` prints the flags of eight named lock-box records.
- The name of the view `euler_stable8` is itself a flag; its membership is not used.
