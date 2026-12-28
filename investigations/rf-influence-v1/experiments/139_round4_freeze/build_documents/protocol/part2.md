
## 5. The pilots and the gate: what was run under the lock

### 5.1 What a pilot is, and the starts

A pilot is a blind measurement of neighbours on orbits that belong to no test list. The lock (sections 8 and 9) fixed, before any pilot neighbour was run, which orbits are pilot orbits, what a pilot may compute, the gate, the ladder rule and the cost rule. A pilot may change the ladder of its family and the cost plan, and the gate may keep set N1 out of the test. A pilot changes nothing else: no bar, no set, no selection, no part of the label or of the scope.

- **Pilot orbits.** Per family, from a pilot list of its own stream (streams 21, 22, 23 for N1, N2, N3): 16 in-scope orbits (N2: not hierarchical) and the first 2 linearly unstable orbits met. Eight of the 16 are plain draws of the pilot stream. Eight are edge draws, in which one label, taken in turn, is set to the value at 5 % or at 95 % of its range. In N2 the in-scope hierarchical orbits met on the way, at most 4, are measured as well; there were 2. K and U4 have no pilot: their ladders come from round 3, and no neighbour of a K or U4 candidate is run before the freeze. The selected orbits are named in `results/131_round4_families/pilot_selection.json` and in lock section 8.1. No pilot orbit is in a test list, and no test list shares a mass triple with a pilot list (checked again by the audit, section 14).
- **What a pilot computed** (lock 8.2). The blind quantities of the orbit; the level shift of every draw; neighbour runs with every part of label v2, read at 1,000 and at 2,000 periods, on a pilot ladder of 24 rungs in quarter decades from 1e-6 to 0.562 with 16 neighbours per rung; the share per rung; rho_50; CPU time. Every neighbour whose index is a multiple of 4 was run again at integrator tolerance 1e-15.
- **What a pilot may not compute or keep.** Any candidate radius (rho_geo, rho_res, E_perp, rho_S2, form R, form V or another); any score built on the twist; any comparison of a prediction with an outcome.
- **Pilot code.** `experiments/133_round4_pilot/`, built before the lock, covered by the lock's checksum list and tested on development orbits only.

**The starts** (entries 30 and 31; each through `experiments/138_round4_pilot_runs/start.sh`, written by the coordinator after the registration for the procedures of entry 29). Before each start the 136 files of the lock's checksum list were checked (136 of 136 OK) and the SHA-256 of the lock on disk was compared with the registered one; the outputs are kept under `results/133_round4_pilot/pilot/_starts/`. The lock allows each entry point at most three counted starts and at most three starts ended from outside; a start with `--stage prep` integrates no neighbour and is not counted (entry 28, decision 2).

| Start (GMT) | Command | Counted | Ended | Exit code |
|---|---|---|---|---|
| 19:30:19 | `p4_run.py gate --stage prep --workers 8` | no | 19:30:24, by the program | 0 |
| 19:30:33 | `p4_run.py gate --workers 8` | yes, start 1 of at most 3 | 19:56:29, by the program | 0 |
| 19:56:36 | `p4_gate.py` | the one run of this part | 19:56:37 | 0 |
| 19:57:18 | `p4_run.py pilot --family N2 --stage prep --workers 8` | no | 19:57:21, by the program | 0 |
| 19:57:30 | `p4_run.py pilot --family N2 --workers 8` | yes, start 1 of at most 3 | 20:13:25, by the program | 0 |
| 20:13:32 | `p4_run.py pilot --family N3 --stage prep --workers 8` | no | 20:13:35, by the program | 0 |
| 20:13:38 | `p4_run.py pilot --family N3 --workers 8` | yes, start 1 of at most 3 | 20:31:49, by the program | 0 |
| 20:32:00 | `p4_ladder.py` | one run | 20:32:00 | 0 |
| 20:32:04 | `p4_cost.py --orbits-n1 72 --orbits-n2 84 --orbits-n3 80` | one run | 20:32:05 | 0 |
| 20:32:05 and 20:32:27 | `p4_predict_dryrun.py --family N2 --workers 4`, then `--family N3` | one run each | 20:32:27 and 20:32:45 | 0 and 0 |

These are 11 starts. No start was ended from outside. The rest of the N1 pilot, the second part of the gate and the dry run of N1 were not started, because the gate was not met. No pilot entry point was started after the ladder script.

### 5.2 The horseshoe gate

The first two in-scope pilot orbits of N1 decided whether set N1 is run. The gate has five criteria, a to e, fixed in lock section 8.3 before any pilot neighbour was run. They concern whether label v2 and the frozen run settings can be used; none reads where a radius lies, and the gate does not ask that any neighbour be regular. They were read at 2,000 periods on 768 neighbours (2 orbits, 24 rungs, 16 neighbours each) and on 192 re-check runs.

| Criterion | What is counted (lock section 8.3) | Fails from | Of |
|---|---|---|---|
| a | neighbour records that lack a field that label v2 reads | 1 | 768 |
| b | neighbours on which label A and label B differ | 16 (more than 2 %) | 768 |
| c | runs that end at the step limit | 8 | 768 |
| d | neighbours that miss the energy condition (relative energy error above 1e-9) and meet every other condition of "regular" | 8 | 768 |
| e | neighbours run again at integrator tolerance 1e-15 that change between regular and not regular | 2 | 192 |

**Criterion b failed: the count was 19 of 768, and the criterion fails from 16.** The other four criteria did not fail. By entry 33, decision 14, this text gives for set N1 the criterion that failed with its numbers and nothing more: the counts of the other four criteria and the further counts of the gate script stand in `results/133_round4_pilot/pilot/N1/GATE_RESULT.md` and in entry 30 and are not repeated here. This narrow text stands (entry 34, point 13).

Label A is label v2 as frozen, with the excursion and the linear excursion sampled 16 times per period. Label B is the same label with both sampled n times per period, n = 16 times the smallest whole number at least R, where R is the stored number of revolutions of the light bodies in one period; nothing else of the label differs. Label B is a diagnostic of the pilot and is never the label of a test. The limit of criterion b, more than 2 % of the neighbours, and its consequence were fixed in the lock before the run.

**The registered consequence** (lock section 8.3, in its words): "if a criterion fails, set N1 is not run; protocol and report say so with the criterion and its numbers; nothing is said about the horseshoe family. No part of the label, scope or bars changes". Accordingly: set N1 is not run; the slot {criterion} of the fixed sentences reads "criterion b: 19 of 768, fails from 16"; label v2 stays the label of every set that is run; and a form can reach the mark for transfer on N2 alone, with the words "on one family only" (section 9.6). `GATE_RESULT.md` has the SHA-256 `2d3a30b71657fbcf9b2b521ee2d3a3012dbed2ba5b54511682a961775c6368c3`. The gate result file `gate_result.json` has the SHA-256 `b6233551954337a996bba9ea064bc125a1b889dc5fb79d6d3da6ef34a15a00ae`.

**How the pipeline carries the gate.** The pipeline reads no gate file. The config holds `sets.N1.gate.met = false` and the criterion text; the code checks the text against the three forms of lock section 6 and against the whole numbers of the gate table, and the config check before the freeze compared it letter for letter with the text of entry 30. Every stage of N1 writes the one file `N1/not_run.json` and ends; the N1 test list is not opened.

### 5.3 The ladder rule and the test ladders of N2 and N3

**The rule** (lock section 9.1; applied by `p4_ladder.py` without judgement). Input, per family: for each of the 16 in-scope pilot orbits (N2: not hierarchical) that has a result at every planned pilot neighbour, the measured radius rho_50 and its code, read at 2,000 periods on the pilot ladder with 16 neighbours per rung.

1. Grid: g_j = 10^(-j/4) rounded to three significant digits, for j = 1 to 24: 0.562, 0.316, 0.178, 0.1, 0.0562, 0.0316, 0.0178, 0.01, 0.00562, 0.00316, 0.00178, 0.001, 0.000562, 0.000316, 0.000178, 0.0001, 5.62e-05, 3.16e-05, 1.78e-05, 1e-05, 5.62e-06, 3.16e-06, 1.78e-06, 1e-06. The pilot ladder is all 24 values.
2. Let I be the radii with code 0. If I is empty, the test ladder is the pilot ladder.
3. a is the smallest and b the largest value of I.
4. Lowest rung: 1e-06 if any pilot radius has code -1; otherwise the largest g_j with g_j <= a / 10, and 1e-06 if there is none.
5. Top rung: 0.562 if any pilot radius has code +1; otherwise the smallest g_j with g_j >= b x 10^0.75, and 0.562 if there is none.
6. The test ladder is every g_j from the lowest rung to the top rung, both included.
7. The comparisons are made in double precision on the rounded grid values. No other quantity enters: no level shift, no share at a rung, no label of an orbit, no cost.

**The outcome** (`results/133_round4_pilot/pilot/LADDER_RESULT.md`, written 20:32:00 GMT; the radii below are registered pilot outputs, printed as that file prints them).

| | N2 | N3 |
|---|---|---|
| In-scope pilot orbits; with a result at every planned neighbour; left out | 16; 16; 0 | 16; 16; 0 |
| Radii with code 0; code -1; code +1 | 16; 0; 0 | 16; 0; 0 |
| a; b | 0.0178; 0.0825237 | 0.0046386; 0.0681016 |
| a / 10; b x 10^0.75 | 0.00178; 0.464065 | 0.00046386; 0.382964 |
| Test ladder | 11 rungs, 0.00178 to 0.562 | 14 rungs, 0.000316 to 0.562 |

| Pilot orbit of N2 | rho_50 | Code | Pilot orbit of N3 | rho_50 | Code |
|---|---|---|---|---|---|
| `r4n2-E001` | 0.0316 | 0 | `r4n3-P007` | 0.0421417 | 0 |
| `r4n2-P002` | 0.0510577 | 0 | `r4n3-P008` | 0.0121192 | 0 |
| `r4n2-P003` | 0.0562 | 0 | `r4n3-E008` | 0.01 | 0 |
| `r4n2-P005` | 0.0707688 | 0 | `r4n3-P009` | 0.0681016 | 0 |
| `r4n2-P006` | 0.0421417 | 0 | `r4n3-E010` | 0.0046386 | 0 |
| `r4n2-P007` | 0.0599161 | 0 | `r4n3-E011` | 0.0296477 | 0 |
| `r4n2-E007` | 0.0510577 | 0 | `r4n3-E023` | 0.00562 | 0 |
| `r4n2-P008` | 0.0500872 | 0 | `r4n3-E024` | 0.0562 | 0 |
| `r4n2-E009` | 0.046386 | 0 | `r4n3-P025` | 0.0486658 | 0 |
| `r4n2-P010` | 0.0697566 | 0 | `r4n3-P027` | 0.0500872 | 0 |
| `r4n2-E010` | 0.0649086 | 0 | `r4n3-E027` | 0.016169 | 0 |
| `r4n2-P011` | 0.0439109 | 0 | `r4n3-E029` | 0.0316 | 0 |
| `r4n2-E013` | 0.0178 | 0 | `r4n3-P032` | 0.0205464 | 0 |
| `r4n2-E016` | 0.0354566 | 0 | `r4n3-P034` | 0.0522974 | 0 |
| `r4n2-E018` | 0.0825237 | 0 | `r4n3-P036` | 0.0316 | 0 |
| `r4n2-E019` | 0.0472848 | 0 | `r4n3-E036` | 0.0316 | 0 |

**The median level shift of the pilot draws per rung** (256 draws per rung and family; printed as the lock asks; level shifts move no rung).

| Rung | N2 | N3 | Rung | N2 | N3 |
|---|---|---|---|---|---|
| 1e-06 | 5.76e-07 | 1.2e-06 | 0.001 | 0.000593 | 0.00124 |
| 1.78e-06 | 1.05e-06 | 2.29e-06 | 0.00178 | 0.000835 | 0.00225 |
| 3.16e-06 | 1.71e-06 | 3.87e-06 | 0.00316 | 0.00182 | 0.00386 |
| 5.62e-06 | 2.96e-06 | 7.28e-06 | 0.00562 | 0.00318 | 0.00653 |
| 1e-05 | 5.93e-06 | 1.11e-05 | 0.01 | 0.00529 | 0.013 |
| 1.78e-05 | 1.02e-05 | 2.32e-05 | 0.0178 | 0.00956 | 0.0219 |
| 3.16e-05 | 1.73e-05 | 3.76e-05 | 0.0316 | 0.0162 | 0.0416 |
| 5.62e-05 | 3.04e-05 | 6.86e-05 | 0.0562 | 0.0302 | 0.0686 |
| 0.0001 | 6.34e-05 | 0.000129 | 0.1 | 0.0527 | 0.107 |
| 0.000178 | 0.000101 | 0.00022 | 0.178 | 0.099 | 0.206 |
| 0.000316 | 0.000175 | 0.000427 | 0.316 | 0.169 | 0.312 |
| 0.000562 | 0.000295 | 0.000693 | 0.562 | 0.258 | 0.436 |

The lowest rung at which the median level shift is strictly above 0.05 is 0.1 for N2 and 0.0562 for N3. At and above these rungs a neighbour is not a small displacement of the orbit in the sense of the sampler: the correction onto the energy and angular-momentum level is more than a twentieth of the distance. The flag "large displacement" of section 4.4 is read per form and per test orbit on the orbit's own 32 draws at the rung nearest its predicted radius; the pilot medians say at which rungs it is to be expected. The qualification of section 9.3 is printed for the flagged orbits.

### 5.4 The cost projection

`results/133_round4_pilot/pilot/COST_RESULT.md` (written 20:32:05 GMT; `cost_result.json` has the SHA-256 `d06d5fc6b06a07e51c28fb5c874f9d00cf743e57ab713c7824f95896a8a19cec`). The formula is that of section 12; the ceiling is 240 CPU hours.

| Family | Pilot runs on the rungs of the test ladder | Mean CPU seconds per run | Rungs | Orbits measured | Run |
|---|---|---|---|---|---|
| N1 | 0 of 0 planned | 0.000 | 0 | 72 | no: the gate is not met |
| N2 | 3,520 of 3,520 planned | 0.669 | 11 | 84 | yes |
| N3 | 4,032 of 4,032 planned | 1.066 | 14 | 80 | yes |

| Main N1 | Main N2 | Main N3 | Main K | Main U4 | Re-check | Long N1 | Long N2 | Long N3 | Stage 1 and second code | Projection (CPU hours) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 5.5 | 10.6 | 3.0 | 6.5 | 3.3 | 0.0 | 17.8 | 28.4 | 5.0 | **80.1** |

**No cut is triggered:** 80.1 CPU hours is below the ceiling of 240. The config holds an empty list of cuts made before the freeze. Wall time at the measured 8.4 CPU hours per wall hour: about 9.5 hours. The plan of the lock, 192.5 to 196.2 CPU hours, assumed that N1 is run.

### 5.5 The prediction dry run

Entry 25, decision 8, allows the prediction code to be run on pilot orbits with every radius discarded inside the worker; only the id, "ran" or "raised an error", and the CPU time leave it. N2: 18 of 20 pilot orbits "ran" and 2 were "not called" (the linearly unstable ones); no error; mean 4.26 CPU seconds per orbit. N3: 16 of 18 "ran", 2 "not called"; no error; mean 4.29 CPU seconds. The audit found that every row of the two dry-run files holds exactly the fields id, outcome, CPU seconds and one describing text; that text is the general text of the pilot ("a blind measurement of neighbours ..."), although a dry run measures no neighbour. No dry run was made for N1.

### 5.6 What the pilots show and do not show

- **Runs** (entry 31). N2: 7,680 of 7,680 main runs and 1,920 of 1,920 re-check runs have a usable record (main runs: 6,004 completed, 755 ended in a close approach, 921 in an escape; 0.806 CPU seconds per main run). N3: 6,912 of 6,912 and 1,728 of 1,728 (5,639 completed, 821 close approach, 452 escape; 1.033 CPU seconds per main run). In the re-check at tolerance 1e-15, 0 of 1,920 (N2) and 0 of 1,728 (N3) neighbours change between regular and not regular.
- **They show** that label v2 and the frozen run settings give a measured radius inside the pilot ladder for every one of the 32 in-scope pilot orbits of N2 and N3 that entered the ladder rule, that the tolerance re-check changes no label there, and what the test costs.
- **They show nothing about either form of the rule.** No radius was predicted for a pilot orbit and nothing was compared.
- **The spread of the pilot radii decides nothing about bar T2.** The smallest and largest pilot radius are 0.0178 and 0.0825 for N2 (0.67 decades apart) and 0.00464 and 0.0681 for N3 (1.17 decades). The order bar T2 reads the range between the 16 % and the 84 % point of the measured radii of the test orbits, not the full span of 16 pilot orbits; entry 32 withdrew the comparison that entry 31 had drawn between the two.
- **Counted by the coordinator from the pilot shares, deciding nothing** (entry 31): of the four linearly unstable pilot orbits of N2 and N3, three have no rung with at least half of the neighbours regular over 2,000 periods, and one (`r4n2-P016`) has 5 of 24 such rungs. The two hierarchical in-scope pilot orbits of N2 have 19 and 20 of 24 such rungs. These are counts on 4 and 2 pilot orbits, on the pilot ladder of 24 rungs with 16 neighbours per rung. They are not a reading of bar W, which is read on the test ladders with 32 neighbours per rung on the orbits that the walks take. Bar W stays as registered.
- **The one further use of pilot radii** is the fixed reading "label rule fitted on pilot orbits" (section 8.9), which the lock registers and which has no verdict.

### 5.7 Calls that were refused before the registration, said for the record

Entry 33, from the audit: before the registration of the lock an agent (`lock-verify`, 14:32 to 14:33 GMT) called the pilot entry points without a rehearsal flag to try the guard: `p4_run.py gate`, `pilot --family N1 / N2 / N3 / K`, `p4_ladder.py`, `p4_cost.py` and `p4_predict_dryrun.py` (each answered "REFUSED ... Nothing was computed"), and `p4_gate.py` with and without `--part b16` (each answered "NOT READY ... No verdict"). At 16:27 GMT the agent `stages` called the driver of the test pipeline with `config_round4.json` twice; both calls were refused, because the freeze does not hold. Nothing was computed or written. By lock section 8.3 a refused call is no start; the table of section 5.1 and the rule "`p4_gate.py` once per part" stand. Lock section 13, point 6, says that the reader of the pilot selection was called once before the lock; it was called more than once, on stored fields only.

## 6. The sets

### 6.1 Streams, generators and lists

- **Streams.** `numpy.random.default_rng([20270104, k])`; row i of a stream is its i-th call `random(width)`. A longer list has the shorter list as its beginning.
- **Lists and labels are served by checksum.** The pipeline reads the stored list files and label files through `r4f_lists.served_checked`, which refuses a list file or a label file with another SHA-256 and a label row that is not of the stored record. It serves the used records in draw order and builds no record again. A record closed by the preparation is served with its stored state; a later stage takes the reference state of such an orbit from the row of its own frozen preparation (lock section 4.1; the counted walks of N2 and of N3 hold one such record each). A rebuild of all lists on this machine gave the stored bytes (`results/131_round4_families/rebuild_check.json`); on another machine this was not tried.
- **Not exercised before the test.** No test, rehearsal or trial has run the branch of the pipeline that reads a round-4 list; its first run is the first stage of the test (section 13.3 holds the hand check that answers this).

| | N2 | N3 | K | U4 |
|---|---|---|---|---|
| Family | co-orbital orbits of the quasi-satellite type of one heavy and two light bodies | planetary-type prograde resonant orbits 2:1, 3:1, 3:2 of one heavy and two light bodies | elliptic Lagrange solutions | prograde hierarchical orbits (the family of set U of round 3) |
| Status (entry 25, decision 3) | not seen; "partial claim" in the words of the lock's table, which the lock does not explain (the hierarchical members of the family are in no verdict, section 6.5) | extrapolation within the construction of set U; in no pattern | seen; control of the pipeline | seen; control for bar C |
| Labels | m_in, m_out (the two light masses), eps_in (the signed eccentricity of the starting ellipse of the inner light body) | the resonance, m_in, m_out, signed eps_in, and two more signs (`sign_out`, `side`) | beta, q, e | q_in, q_out, X |
| Region | m_in, m_out log-uniform in [0.005, 0.05]; abs(eps_in) uniform in [0.25, 0.60]; sign at random | light masses log-uniform in [0.003, 0.03] (2:1 and 3:1) or [0.001, 0.006] (3:2); abs(eps_in) uniform in [0.02, 0.45]; three signs at random; draw i has the resonance number i modulo 3 of (2:1, 3:1, 3:2) | that of set L of round 3: beta uniform in [0.08, 1.25]; log10 q uniform in [-1.5, 0]; e uniform in [0.10, 0.60] | that of set U of round 3: q_in uniform in [0.20, 0.60]; q_out uniform in [0.20, 0.80]; X log-uniform in [3, 9] |
| Stream k; numbers per row | 12; 4 | 13; 6 | 14; 3 | 15; 3 |
| Candidates listed; ids | 400; `r4n2-T0000` to `-T0399` | 1,500; `r4n3-T0000` to `-T1499` | 300; `r4k-T0000` to `-T0299` | 200; `r4u4-T0000` to `-T0199` |
| Generator under `experiments/131_round4_families/` | `fam_n2_quasisatellite.py` | `fam_n3_resonant.py` | `fam_k_lagrange.py` (imports the frozen `lagrange_family.record`) | `fam_u4_prograde.py` (imports the frozen `unseen_family_pro.try_record`) |
| SHA-256 of the generator | `331314992f41578071707ec4e05b052e0d09862a08036ba8e361480243cb9965` | `b1dae8965c7ebe73f7caa693baabf505fcb00612ce25f2d2df1034b89877777f` | `f76350210785c544c6af14f2359273e32fc0489b032f896e184e3fe62e9c37c6` | `55c47d44fd4359b3fa4b2bf143ff9b958146155eee93af9a824a6f59556657c3` |
| List file under `results/131_round4_families/lists/` | `N2_test_records.json` | `N3_test_records.json` | `K_test_records.json` | `U4_test_records.json` |
| SHA-256 of the list | `76e4dd826cba2147a85e4a54312d3c84eb9edc3bad664a32d1efe60365023aa0` | `fbf318f3c191c27360a0d755a76da8796fd7d315e194db8d8a235d734f855c1b` | `dc8692f8849b47c030c7b36a90468a699eeac87bb7a39cd3058151bbdf80153e` | `51c4511812659a7ecf2cce129e2326c25cec627336f26292192658eeb888dab6` |
| SHA-256 of the label file under `labels/` | `853569cf201cdf8bea49da1ead40a5e55324c38e89914e4ae362fd356d33ce34` | `70a4e6478adc0d051f7991b71db9fedb06b369913ca1a91e0bd62df2070d53d4` | `72a7d222b3b8b8c3404ca070f6ead62d5c4ee897ae2517932b02bf784ab0f242` | `9633362e0a5c85aa2a6915c5d9bbf808f5895bd48e8be98aeebf5253e2f2083f` |
| Deciding quota | 64 in scope and not hierarchical | 64 in scope | 32 in scope | 32 in scope |
| Linearly unstable: quota; search limit | 8; 400 | 16; 100 | 8; 40 | 8; 160 |
| Also measured | up to 16 in scope and hierarchical, taken when met before the walk stops, never waited for | | | |
| Ladder (section 4.5) | 11 rungs | 14 rungs | 17 rungs | 23 rungs |
| Horizon list (section 10) | earliest 24 deciding orbits, to 32,000 periods | earliest 24, to 32,000 | none | none |

The generators of N2 and N3 are those of the design scout with no change of arithmetic; on the scout's seeds they give the scout's stored probe orbits bit for bit (`scout_reproduction.json`). `experiments/131_round4_families/README.md`, section 2, describes how a member of each family is built. The shared code is `r4f_lib.py`, `r4f_kepler.py`, `r4f_shoot.py` and `r4f_lists.py`. No list file and no generator module has changed since the first build of the lock.

**Set N1 is not run** (section 5.2). Its list, label file, quotas and other entries stand in lock section 4.2 and in the config, because the pipeline's config check asks for them; no stage opens its list.

**Every set that is run is run through every stage, whatever the others gave.**

### 6.2 The selection: a walk in draw order with quotas

- **Groups.** Stage 1 after the freeze puts every walked candidate in one group, from the orbit alone: in scope; short horizon; linearly stable and out of scope otherwise; linearly unstable; undecided; not closed; not built; preparation failed; prediction failed. Only orbits of the groups "in scope" and "linearly unstable" can be selected; an orbit of the group "short horizon" or "linearly stable and out of scope otherwise" is counted and is never taken. The roles that have a quota are "deciding" (in scope; N2: and not hierarchical), "hierarchical in scope" (N2 only) and "linearly unstable".
- **The walk** (as `PROTOCOL_ROUND3.md` 6.1). An orbit is taken into a role that has a quota while that role is not full. The walk stops at the earliest candidate at which every quota that is waited for is full. A role with a search limit L is waited for only among the earliest L candidates of the list, the candidates that are not built included; its orbits met before the walk stops are still taken. The role "hierarchical in scope" of N2 has the search limit 0: it is never waited for, and its orbits met before the walk stops are taken, up to 16. If the list ends first, the set consists of the orbits taken. There is no filter on labels.
- **Stage 1 decides with what it computes** (entry 33, decision 13). Stage 1 puts every served record through its own frozen preparation. A served record whose state then misses the closure bound goes to the group "not closed", and the walk takes the next candidate; the number of such records is printed. A built candidate that the stored label rows do not serve is counted as "not closed" from the list and is not prepared again.
- **Pools.** The walk is computed in pools of 32 candidates, then 16 more at a time; the pool sizes are fixed numbers, so that the selection does not depend on the number of worker processes. Stage 1 may therefore prepare and predict a few candidates beyond the stop of a walk; their rows enter nothing, are counted in `selection.json`, and stand in no file that the seal covers as a selection. The library is called for every walked linearly stable orbit whose twist status is "ok", also for one out of scope, on which the rule makes no statement.

**The walks as counted from the stored labels** (lock section 4.2; `results/131_round4_families/COUNTS.md`; counted again for the lock by other code). The positions hold if stage 1 after the freeze gives the labels and the closure outcomes that are stored now. The stored scope flags were formed with one calculation of K and m, and stage 1 forms them with the three calculations of round 3; an orbit on which the calculations disagree can leave the scope in stage 1, and the walk then goes further than counted. No computation on a test orbit was made before the freeze to compare the two (entry 33, decision 13). A reviewer of the pipeline counted, on the five stored test label files, 0 of 2,166 labelled rows on which the verdict of the stored record and that of the state used differ (recorded in `experiments/137_round4_test/README.md`, section 10, point 3; no kept script); nobody repeated that count.

| | N2 | N3 | K | U4 |
|---|---|---|---|---|
| Built; closed as generated; closed by the preparation; still not closed; not built | 325; 320; 4; 1; 75 | 1,143; 1,135; 3; 5; 357 | 300; 300; 0; 0; 0 | 200; 200; 0; 0; 0 |
| Used (closed after the frozen preparation) | 324 | 1,138 | 300 | 200 |
| Linearly stable; in scope | 302; 186 | 433; 328 | 55; 55 | 182; 182 |
| Deciding orbits in the list; ratio to the quota | 164; 2.56 | 328; 5.12 | 55; 1.72 | 182; 5.69 |
| Linearly stable and out of scope (the rule is silent on them) | 116 | 105 | 0 | 0 |
| Linearly unstable in the list | 22 (all hierarchical) | 705 | 245 | 18 |
| Candidate at which the deciding quota is full | 150 | 304 | 195 | 34 |
| Candidate at which the linearly unstable quota is full | 199 | 26 | 10 | 102 |
| Candidate at which the walk stops | 199 | 304 | 195 | 102 |
| Orbits that the walk takes: deciding + linearly unstable (+ in scope and hierarchical) | 64 + 8 + 12 | 64 + 16 | 32 + 8 | 32 + 8 |
| Of them records closed by the preparation | 1 | 1 | 0 | 0 |
| Largest multiplier modulus of the linearly unstable orbits that the walk takes | 1.030 to 2.67 | 1.030 to 905 | 1.31 to 15.1 | 1.10 to 2.36 |
| Candidates that stage 1 computes beyond the stop because of the pool size (a reviewer's dry count on the stored labels; return of the review, no kept file) | 9 | 0 | 13 | 10 |

In N3 the 328 in-scope candidates of the list are 155 at 2:1, 73 at 3:1 and 100 at 3:2.

### 6.3 Closure, and the change of membership after the closure rework

A record is used if it closes to 1e-12 after the frozen preparation (section 2). No polishing step was added to a generator, and the bound is not relative to the period (entry 26, decision 1). The first build of the lists had left out every record whose generated state missed the closure bound. The designs had not registered that selection. Entry 26 decided, before any pilot neighbour run and on no measured radius, to follow the designs; all 155 records of the eight lists above the bound went through the frozen preparation, which closed 53 of them (entry 27). No list file changed. The membership of the sets changed once by this rework, on no measured radius: in N2 and in N3, 1 of the 64 deciding orbits is another orbit than under the first build, and the linearly unstable and the hierarchical orbits are the same; K and U4 are unchanged. The figures for set N1 stand in lock section 4.1 and concern a set that is not run. In the sets that are run, the records that stay not closed are few: 1 of 325 built candidates in N2 and 5 of 1,143 in N3. The sets N2 and N3 are selections by numerical closure to that extent; which records the preparation closes can rest on the last digits of an integration (lock section 4.2 gives the largest closure errors observed).

### 6.4 The selection is not blind in its length or in its membership

Entry 25, decision 8, allowed the in-scope candidates of every test list to be counted before the freeze, to size the lists. Labels and scope flags of every used candidate were computed and stored for this (`results/131_round4_families/labels/`; `SELECTION_NOT_BLIND.md`). They fix which candidates each walk takes. Anyone who reads the label files knows the test orbits before the freeze, with their masses, periods, stability angles, Krein signs, multipliers, K and m. The label files hold no neighbour outcome, no twist matrix and no radius of any kind. All test lists met the rule "at least 1.5 times the quota of deciding orbits" at their first length; no test list was lengthened or shortened after its count was seen. The regions are those of the design scout and of round 3; the scout had set them with linear stability data of 259 other orbits in view. Section 14 names who read the label files.

### 6.5 The hierarchical members of N2

**The criterion** (`experiments/131_round4_families/N2_HIERARCHY_RULE.md`, SHA-256 `00a851db69207867f9616c65ae64e72028d53e228d4a6023d2b4981d7c0318ea`; code `n2_hierarchy.py`, SHA-256 `abe5f06fb767b144a48b74040cfdee75b75ad7d510f11fc93feea617042247cd`). Bodies 1 and 2 are the two light bodies and body 3 is the heavy body. The orbit is integrated over one period T at tolerance 1e-18 and sampled at the 4,097 times t_k = k T / 4,096. d_in(t) is the distance of the two light bodies; d_out(t) is the distance of the heavy body from the centre of mass of the two light bodies; h is the smallest sampled value of d_out / d_in. **The member is hierarchical when both hold:** (a) the two light bodies are the close pair, that is, of the three pairs the pair (1, 2) has the smallest value of its largest sampled separation; (b) h > 1, a strict inequality.

The rule reads the masses, the starting state and the period, and nothing else. It was fixed and tested on the scout's probe orbits before the labels of the N2 candidates were computed, and was not changed afterwards. The threshold 1 was not tuned; it is the inequality by which the round-3 generators of sets H and U accept a member. The design left such members out of the deciding orbits because it counted that end of the family with the construction of set H of round 3 at other masses. In stage 1 the flag is formed on the stored record, also for a record closed by the preparation.

**What the count on the stored labels showed.** Of the 324 used candidates of the list, 45 are hierarchical: 22 in scope, 1 linearly stable and out of scope, and 22 linearly unstable. Of the 22 in scope, 14 have a light pair that swings and does not revolve, and 8 a pair that revolves. The deciding candidates have h from 0.343 to 0.939. All 22 linearly unstable candidates of the list are hierarchical, and all 279 used candidates that are not hierarchical are linearly stable. By the counted walk, 12 in-scope hierarchical orbits are met before the walk stops, and all 12 are taken.

**What is measured and what is printed.** Hierarchical in-scope members are measured on the ladder of N2 like every selected orbit, are reported apart, and enter no verdict, no bar, no word and no horizon list. Printed for them: the appended clause of section 9.3 with the median x of each form on them, read with evaluation 1, and the number of their radii inside the ladder. The report shows the division by the turning number of the light pair beside the registered geometric division, with no verdict (entry 26, decision 8). The 8 linearly unstable orbits of the walk, all hierarchical, are measured and printed apart; bar W is "not testable" on N2 for that reason, known in advance, with its own fixed sentence (section 8.5).

### 6.6 Exclusions

Each to a relative 1e-9, checked for the lock and formed again in part by the audit: no candidate of any list has the three masses of one of the 259 orbits on which the design scout computed a stability quantity; no two of the eight lists (five test lists, three pilot lists) share a mass triple; N1, N2 and N3 share no single light mass (the nearest pair, one light mass of an N2 and of an N3 test candidate, agrees to a relative 1.1e-8, which is above the tolerance); K shares no (beta, q, e) with the 480 candidates of the round-3 list of set L, its 8 pilot orbits, 227 development entries or 912 grid points; U4 shares no (q_in, q_out, X) with the 600 candidates of the round-3 list of set U, its 6 pilot orbits or 684 grid and edge points; no list shares a mass triple with one of the 136 stand-in draws of the next paragraph (lock section 4.1). Not compared with K: the benchmark Lagrange records under `data/` and the circular Lagrange orbit of experiment 050 (K has e of at least 0.10).

**The Lagrange stand-ins of the rule library.** To show what the rule library does at light masses, experiment 132 drew 136 elliptic Lagrange orbits with light masses, development orbits of a seen family whose ids begin `r4standin-`. For 24 of them both forms, rho_S2 and the flags were computed, three times (for the first build of the lock, after the library repair of entry 26, and with library version 1.1), and the second code predicted the same 24. Of the 136 draws, 66 lie inside the region of control K; of the 24 with predicted radii, 6 are in-scope orbits inside that region (`r4standin-medium-08`, `-38`, `-51`, `-52`, `-109`, `-121`). None of the 136 is a candidate of K: the nearest draw lies at a relative 0.0207 from a K candidate and at 0.0196 in the unit box of the region. All 136 are on the formal exclusion list (entry 26, decision 11). No neighbour of a stand-in was run. Control K is therefore a seen family in this sense as well: predicted radii exist for orbits of its family and region, though for none of its candidates.

### 6.7 Status clauses

Each set sentence carries the status clause of its set, fixed in lock section 4.3 and printed in Appendix C under the keys `STATUS_CLAUSE.N2`, `.N3`, `.K` and `.U4`. The text that lock section 4.3 fixes for every set is printed by the pipeline as a sentence of its own, "Every set: one body holds at least 0.9 of the mass; one solver, one pipeline, one kind of agent; regions chosen with linear stability data in view. A result reaches systems of one heavy and two light bodies and no further.", after the set sentence, the C sentence or the K sentence of every analysis and once in the conclusion. The lock does not say where this text stands; the place is the pipeline's choice, accepted by entry 33, decision 10.

N3 has its own bars and its own sentence for both forms. It is never called a family that played no part, and it enters no pattern, no mark and no combination sentence.

### 6.8 Strata (written in stage 1; reported, never deciding)

- **All sets:** turns of the slower rhythm in 2,000 periods (20 to 40; more than 40; exactly 40 turns belongs to "20 to 40"); "large displacement" and "the cap is the smaller radius", each per form; Krein signs equal or opposite; "a sign-definite line carries the level of rho_geo".
- **N2:** sign of eps_in; abs(eps_in) below 0.40 or from 0.40; which pair is closest. **N3:** the resonance. **K:** beta from 0.08 to 0.12 against the rest. **U4:** X in 3 to 4, 4 to 5.5, 5.5 to 7, 7 to 9. A label equal to an open band edge goes to the band above it; the band of K, beta from 0.08 to 0.12, includes both of its ends.
- **Registered expectation, hindsight from set U of round 3:** where a sign-definite line carries the level, the median x of form R is positive and larger than on the other orbits of the set; printed with intervals and with no word of agreement. Equal Krein signs hold on 516 of 855 development orbits and do not by themselves predict the misfit of set U; which form the new families favour is not known.

## 7. The five evaluations, the tolerances, the second code

### 7.1 The five evaluations (entry 25, decision 5; lock 5, 4.8)

Every bar that reads a predicted radius is evaluated five times:

| # | Radii |
|---|---|
| 1 | the sealed library radii of the registered cloud (seed 1) |
| 2 | the sealed radii of the second code, which follows the text with seed 1 |
| 3 | the library radii of evaluation 1 times 1 - T_own, that is, times 0.9889 |
| 4 | the library radii of evaluation 1 times 1 + T_own, that is, times 1.0111 |
| 5 | the sealed library radii of the seed-2 cloud |

A bar is **met** when all five evaluations meet it, **not met** when none does, and otherwise **not decided within the recomputation tolerance**. Each T3 word needs all five evaluations. The sentences print the statistic of evaluation 1 with the lowest and the highest of the five. A level stops below an undecided bar and names it; an undecided bar never voids a set.

- **Evaluation 5 without a value.** If the seed-2 cloud gives no value for an orbit while the registered cloud does (case 22 of the rule text; not observed on 879 orbits), evaluation 5 uses the seed-1 radius of that orbit, and the orbit is flagged and counted.
- **Evaluation 2 without a value** (entry 33, decision 9; as built). A form that gives no radius for an orbit in an evaluation abstains there in that evaluation, in either direction: where the second code gives no radius and the library does, the orbit has no radius in evaluation 2, counts as wrong on each of its near pairs there, and is counted in the 5 % rule of that evaluation. A bar can become "not decided" in this way. For membership the library's status decides (entry 28, decision 4): the orbit stays in its set. Such an orbit is flagged, listed and counted, and a second-code prediction that is missing for a selected linearly stable orbit is recorded as a deviation (section 13.6). The pipeline prints no text for this case: it counts such orbits (`second_only_one_code`), stage `seal` prints the count before any neighbour run, and the coordinator records the deviation from that count. If the row of an orbit is absent from the file of the second code, stage `seal` refuses. The second code is not asked for a linearly unstable orbit.
- **Stated limit.** Evaluations 3 and 4 move every radius by one factor. They shift a median x by log10(1 + T_own), 0.0048 dex. A change that differs from orbit to orbit is not among the five evaluations, apart from what evaluations 2 and 5 bring.

### 7.2 The tolerances (entry 27, decision 8; entry 28, decision 5)

The difference of an orbit between two codes is abs(P of the second code / P of the library - 1), the larger of the two forms, over the orbits on which both codes give a radius. The writer of the lock's sentence fixed this definition before reading the comparison.

- **T_text = 1e-4,** for a code that follows the text. Rule: the larger of 1e-4 and the largest difference between library and second code, run with the text's directions, on the 855 development orbits and the 24 stand-in orbits. The largest measured difference is 3.5e-06 for a form (development orbit A#025) and 6.9e-06 for any quantity of the cloud.
- **T_own = 1.11 %,** for a code with its own directions. Rule: the larger of 1 % and the largest such difference, rounded up to the next 0.01 %. The largest measured difference is 1.1009 %, on the development orbit H#039, which both codes flag ill-conditioned; one orbit sets T_own, and on every other orbit the difference was below 0.65 %.

Both were read again after rule amendment 1 by the same rule and are unchanged. The rule reads development orbits and stand-ins only and leaves no choice of a value. Source: `results/136_round4_second_code/compare/REPORT_round3.md` (SHA-256 beginning `09a990836aab`).

**In the test.** For every selected orbit for which the second code was asked, the relative difference between the two sealed predictions is formed. One orbit beyond T_text is a flag ("second code beyond T_text"), not a deviation. If library and second code are further apart than T_text on more than 5 % of the selected orbits of a set, read on whole numbers as 20 x (orbits beyond) > (selected orbits for which the second code was asked), that is a deviation: the set is reported with both radii and with the words "the text did not fix the prediction within the registered tolerance", and no bar changes. The analysis prints the sentence in full as "Deviation (design 6.4): library and second code are further apart than T_text on {b} of the {a} selected orbits for which the second code was asked; the text did not fix the prediction within the registered tolerance."; its last eleven words are the text `OWN.text_not_fixed` of Appendix C, and the words before them stand in `r4_analyse.py`.

### 7.3 The second code and its limits

`experiments/136_round4_second_code/code/r4second.py`, version string "r4second 1.2 (27 December 2026)", SHA-256 beginning `94ed06274925`. It was written from the rule text alone, by an agent that had read neither the library nor the design scout's code, and was brought to the amended text by an agent that read the text alone. The lock does not cover it; the freeze manifest fixes it and its comparison report. In the test it runs as a separate process, with the text's directions and seed 1, on the selected linearly stable orbits whose twist status is "ok", and its predictions are under the seal before any neighbour run.

**What the comparison after amendment 1 showed** (development orbits, stand-ins and made-up rows only). Both codes give a radius on 879 of 879 orbits. With the text's directions the largest difference is 3.5e-06, and every status, case, flag and carrier line is equal on 879 of 879. With the second code's own directions the largest difference is 1.1009 %.

**The comparison report's own verdict is "agreement_reached: false", by its stated definition.** The reason is its second condition alone: status and case do not agree on every row that was run. They differ on 4 of 144 altered or made-up rows, all of one kind (a row whose stored rotation was replaced by 0, so that its stored angles are not eigenvalue angles of its record; rounding then decides between "prediction failed" and "abstain, case 4", in either code), and on 5 of 19 exploratory rows whose scales were multiplied by powers of ten beyond the range of double precision. Every orbit is within the stated tolerances, and the report found no difference that is a fault of either code. Entry 28, decision 4, records the 4 rows as a limit and does not change the rule text (section 3.5); entry 29, point 6, asks that protocol and freeze notes name both groups of rows beside the recorded limit, which this paragraph does. Whether a row of a test family has an eigenvalue miss above 1e-4 is not known before stage 1.

**Limits of the second code as an independent check.** Both codes use the same Taylor integrator package; another integrator was tried on 12 orbits only (difference 1.2e-06). Both read the same preparation rows, so an error in the frozen preparation or in K and m is shared. Both were written by AI agents of one kind on one machine. The second code has not predicted an orbit of a test family before the freeze.
