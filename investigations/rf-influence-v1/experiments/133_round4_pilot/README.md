# Experiment 133: the pilot code of round 4

*Written 27 December 2026 by an AI research agent (task label `pilot-code`) for the coordinator of the campaign `investigations/rf-influence-v1`. Status: DEVELOPMENT PHASE of round 4, before the round-4 freeze. Nothing here is frozen and nothing here is a test result. Not reviewed by a mathematician or a statistician. No claim of novelty is made. Paths are relative to the campaign folder. "The first lock" is `PREPILOT_LOCK_ROUND4.md` with SHA-256 `ab066f14...2bfd6fe3`, which `LOGBOOK.md` entry 26 did not accept; "entry 26" is that entry.*

*Corrected 27 December 2026 by an AI research agent (task label `lock-final`) in three sentences that had become untrue after the agent `lock-repair` corrected `p4_run.py` and added a test: the number of tests in section 4 and in section 8, and the sentence of section 8 on the files that were not changed after the rehearsal. No code of this folder was changed with it; `SHA256.txt` was written again.*

*Corrected 27 December 2026 by an AI research agent (task label `lock-final-repair`), after an adversarial check of the pre-pilot lock, in one sentence of section 6: it still said that section 8.2 of the lock allows a reading of pilot neighbours at 8,000 periods, which `LOGBOOK.md` entry 27, decision 9, ended. Section 2 says that the remaining pilots are refused before `p4_gate.py` has written its result; for gate runs that do not end within the registered number of starts, and for a pilot of N2 or N3 whose main stage does not end, section 8.3 of the lock fixes steps that this code does not take by itself (a result file of the gate written by hand; the pilot ladder as the test ladder). No code of this folder was changed with it; `SHA256.txt` was written again.*

*Changed 27 December 2026 by an AI research agent (task label `lock-g`) for two decisions of `LOGBOOK.md` entry 28. Decision 1: the cost ceiling is 240 CPU hours in place of 200. It is the constant `CEILING_CPU_HOURS` of `p4_cost.py`, which takes the place of the entry `ceiling_cpu_hours` in that script's copy of the cost numbers; the entry of `p4_lib.COST` still holds 200.0 and is read by no code, because `p4_lib.py` is one of the three files that a pilot run executes and was left as the rehearsal recorded it. The head text of `p4_cost.py` and the tests of the cost rule in `test_p4_pilot.py` name 240 (34 tests, as before). Decision 2: a start with `--stage prep` integrates no neighbour and is not a counted start; one item of section 2 says so. No other code of this folder was changed. The rehearsal on development orbits was not made again: its stored cost result names the ceiling of 200 and applied no cut at 93.7 CPU hours, which is below both ceilings. `SHA256.txt` was written again.*

Code: this folder. Rehearsal output: `results/133_round4_pilot/rehearsal_dev/`. Pilot output, once the coordinator starts the pilots: `results/133_round4_pilot/pilot/`.

## 0. In short

Entry 26, decision 6, asks for the pilot code before the lock: a pilot copy of the worker that forms the diagnostic label B, the pilot runner, the gate script, the ladder script and the cost projection, tested on development orbits only. Decision 4 replaces gate criterion d. This folder holds that code, its tests and a rehearsal on five development orbits of rounds 1 to 3.

- **No neighbour of any orbit of a round-4 family was integrated by this task, and no pilot was started.** Every neighbour run of this task belongs to a development orbit of rounds 1 to 3. No candidate radius and no predicted radius of an orbit of a round-4 family was computed, printed or stored.
- The runner refuses to start unless the SHA-256 of `PREPILOT_LOCK_ROUND4.md`, computed at that moment, stands in `LOGBOOK.md`. It also refuses the first lock by its checksum, and code that the lock does not cover (section 3).
- The pilots start with the commands of section 2. They are the coordinator's to start.

## 1. Terms

- **Neighbour; rung; ladder; share; rho_50.** A neighbour is a motion started displaced from a repeating orbit by the scale-free distance rho. A rung is one measured distance; the ladder is the list of rungs; the share of a rung is the number of its regular neighbours divided by the number sampled; rho_50 is the lowest distance at which the share falls through 1/2, with a code 0 (inside the ladder), -1 (below it) or +1 (above it).
- **Label v2; regular over 2,000 periods.** The frozen outcome label (`experiments/100_label_repair/label_v2.py`): a neighbour is regular at 2,000 periods when it reaches them without close approach, escape or step limit, its relative energy error is at most 1e-9, its chaos indicator MEGNO is finite and at most 3, and its stored excursion is at most 3 times its linear excursion.
- **Excursion; linear excursion.** The largest distance, over the sample times, of the neighbour's shape (three pair distances divided by the scale ell) from the shape curve of the orbit; and the same measurement applied to the orbit plus the neighbour's starting displacement moved by the linearised flow.
- **Label A.** Label v2 as frozen: both excursions sampled 16 times per period, from the frozen worker unchanged.
- **Label B.** A diagnostic of the pilot of N1, never the label of a test: the same label with both excursions sampled n = 16 x ceil(R) times per period, R being the number of revolutions per period stored in the record (`given.build.revolutions_per_period`). Thresholds, P* and the reference shape curve are those of label A.
- **Frozen worker.** `experiments/110_round3_test/r3_workers.neighbour_work`, the worker of the round-3 test: the frozen `run_regular_test.neighbour_work` of experiment 080 plus the linear excursion that label v2 needs.
- **Pilot; pilot selection; gate orbits.** A pilot is a blind measurement of neighbours, before the freeze, on orbits of no test list. The pilot selection is `results/131_round4_families/pilot_selection.json` (16 in-scope orbits per family, 8 plain and 8 edge draws, and 2 linearly unstable ones; for N2 also the in-scope hierarchical orbits met). The gate orbits are the two in-scope pilot orbits of N1 that come earliest in the order of the pilot list.
- **Blind.** Computed without any candidate radius.
- **Development orbit.** An orbit measured in rounds 1 to 3.
- **Code words.** `stable` and `unstable` in file fields are the frozen labeller's codes for "linearly stable" and "linearly unstable". `regular_near` is the code of label v2 for "regular".

## 2. The commands

From the campaign folder, with `PYTHONDONTWRITEBYTECODE=1` exported. `--workers` takes 1 to 12.

**The gate (the two gate orbits of N1 only):**

    .env/bin/python -B experiments/133_round4_pilot/p4_run.py gate --workers 8
    .env/bin/python -B experiments/133_round4_pilot/p4_gate.py

**The remaining pilots** (refused until `p4_gate.py` has written its result; the rest of N1 is run only if the gate is met):

    .env/bin/python -B experiments/133_round4_pilot/p4_run.py pilot --family N1 --workers 8
    .env/bin/python -B experiments/133_round4_pilot/p4_gate.py --part b16
    .env/bin/python -B experiments/133_round4_pilot/p4_run.py pilot --family N2 --workers 8
    .env/bin/python -B experiments/133_round4_pilot/p4_run.py pilot --family N3 --workers 8

**Then the ladders, the cost projection and the prediction dry run:**

    .env/bin/python -B experiments/133_round4_pilot/p4_ladder.py
    .env/bin/python -B experiments/133_round4_pilot/p4_cost.py --orbits-n1 72 --orbits-n2 84 --orbits-n3 80
    .env/bin/python -B experiments/133_round4_pilot/p4_predict_dryrun.py --family N1 --workers 4
    .env/bin/python -B experiments/133_round4_pilot/p4_predict_dryrun.py --family N2 --workers 4
    .env/bin/python -B experiments/133_round4_pilot/p4_predict_dryrun.py --family N3 --workers 4

- The three numbers of `p4_cost.py` are the orbits that the walk of each set takes by the stored labels. 72, 84 and 80 are those of section 10 of the first lock and the defaults of the script; if the rebuilt lock states other numbers, they are given here.
- **Resume:** start the same command again. Lines cut by an interruption and records with status "error" are removed and those jobs run again; every other finished job is kept. Exit code 3 means that a planned job has no usable record; exit code 0 that every planned job has one.
- **Starts (pre-pilot lock, section 8.3; `LOGBOOK.md` entry 27, decisions 5 and 10; entry 28, decision 2).** Each entry point is started with `--stage prep` first. A start with `--stage prep` integrates no neighbour and is not a counted start. Of the other starts of an entry point at most three may end with the program's own exit code, and at most three starts of an entry point may be ended from outside, each logged with its cause. The code does not count starts and enforces none of this; `journal.jsonl` holds one line per start of a stage.
- **Rehearsal on development orbits** (no lock guard; any orbit id that begins with r4 is refused): `sh experiments/133_round4_pilot/rehearsal_dev.sh 3`.
- **Tests:** `.env/bin/python -B -m pytest experiments/133_round4_pilot/test_p4_pilot.py -p no:cacheprovider -q` (about 60 seconds of wall time on the loaded machine; the last test starts 2 worker processes).

## 3. What refuses what

| Refusal | Where |
|---|---|
| No pilot stage, no gate verdict, no ladder, no cost projection and no prediction dry run starts unless the SHA-256 of `PREPILOT_LOCK_ROUND4.md` as it is at that moment stands in the text of `LOGBOOK.md` | `p4_lib.lock_guard`, called first by every entry point |
| The first lock is refused by its checksum, although that checksum stands in entry 26 | `p4_lib.FIRST_LOCK_SHA256` |
| The code that would run must be covered by the lock: the SHA-256 of each executed file of this folder stands in the lock or in `PREPILOT_LOCK_ROUND4.sha256`, or the SHA-256 of `SHA256.txt` of this folder stands there and `SHA256.txt` states the file's checksum | `p4_lib.lock_guard` |
| An orbit id that is not in the pilot selection; a family without a pilot (K, U4); an id that is not of the pilot list of the family | `p4_lib.pilot_family`, `refuse_unselected` |
| A selection group that the runner does not know | `p4_lib.pilot_family` |
| The remaining pilots before the gate result exists; the rest of N1 when the gate is not met | `p4_run.main` |
| A family folder that was started under another lock, another selection or list, another plan or other code | `p4_run.open_folder` |
| With `--rehearsal-dev`: any orbit id that begins with r4; any family other than the development stand-in family; a pilot output folder | `p4_lib.refuse_r4_in_rehearsal`, `Mode` |
| `RFI_UNSEAL_LOCKBOX` set | `p4_lib`, at import |

The second and third rows go beyond what the task asked (it asked for the first). They are there because entry 26 itself carries the checksum of a lock that is not the registered one, and because decision 6 puts the checksums of this code into the lock.

## 4. Files

| File | What it does |
|---|---|
| `p4_lib.py` | Paths, the numbers of the pilot, the lock guard, the two modes (pilot, rehearsal), reading of the pilot selection and of the records at run time, label A and label B read from a record, the fields that label v2 reads, share per rung, rho_50, journal and stage log |
| `p4_worker.py` | The pilot worker: `prep_pilot` (blind quantities of one orbit); `neighbour_pilot` (the frozen worker, then label A, label B, the block for gate criterion d); `second_run`, `linear_excursion_n` (label B); `frozen_only` (the frozen worker alone, for the identity check) |
| `p4_run.py` | The pilot runner: entry points `gate` and `pilot`; stages prep, main, recheck; journal, stage log, resume |
| `p4_gate.py` | The gate: criteria a, b, c, d (as entry 26, decision 4, replaced it), e; and criterion b on all 16 in-scope pilot orbits (`--part b16`) |
| `p4_ladder.py` | The ladder rule in the seven steps of section 9.1 of the first lock |
| `p4_cost.py` | The cost projection and the order of cuts of section 10 of the first lock |
| `p4_predict_dryrun.py` | The prediction code on pilot orbits inside a worker that discards every radius |
| `p4_identity_check.py` | The two identity checks on the rehearsal records (rehearsal only) |
| `p4_rehearsal_setup.py`, `rehearsal_dev_selection.json`, `rehearsal_dev.sh` | The five development orbits of the rehearsal and the commands of the rehearsal |
| `test_p4_pilot.py` | 34 tests (33 as first written; one added by the agent `lock-repair` with the correction of `p4_run.usable_orbits`), development orbits and made-up records only |
| `write_sha256.py`, `SHA256.txt` | The checksums of this folder and of the frozen files it imports |

Output of a pilot, per family, in `results/133_round4_pilot/pilot/<N1|N2|N3>/`: `config_used.json`, `plan.json`, `prep.jsonl`, `neighbours.jsonl`, `recheck_tol.jsonl`, `journal.jsonl`, `stage_log.jsonl`, `prediction_dryrun.jsonl`, `prediction_dryrun_summary.json`; for N1 also `gate_result.json`, `GATE_RESULT.md`, `gate_b16_result.json`, `GATE_B16_RESULT.md`. In `results/133_round4_pilot/pilot/`: `ladder_result.json`, `LADDER_RESULT.md`, `cost_result.json`, `COST_RESULT.md`. In a rehearsal the family is `DEV`, the folder is `results/133_round4_pilot/rehearsal_dev/`, every file name begins with `rehearsal_on_development_orbits__`, and every record carries `"what_this_is": "rehearsal on development orbits"`.

## 5. The pilot worker and label B

**One JSON line per neighbour** (`neighbours.jsonl`): the record of the frozen worker as it comes (status, end time, steps, energy error, per horizon the fields `alive`, `megno`, `energy_err`, `excursion` and the others, the level shift of the draw, the linear excursion, CPU seconds), and added under names of their own: `label_a` and `base_label` per horizon; `label_b` (N1 only) with n; `energy_only` (for gate criterion d); `end_reason`, `relative_energy_error` and `cpu_seconds` (copies under plain names); `family`, `role`, `mu`, `what_this_is`. The worker stops if an added name would overwrite a frozen field.

**How label B is formed: from a second run of the same neighbour.**

- Label A must come from the frozen worker unchanged, and the frozen run keeps its samples inside the frozen function at s samples per period (s a power of two from 32 to 512), of which n is in general no divisor. The first run can therefore not be asked for the sample times of label B.
- `second_run` is a copy of the integration loop of the frozen `rfi.neighbourhood.run_state` (state, tangent vector, close-approach events, escape test on the frozen grid, step limit, energy error and renormalisation of the tangent vector at every chunk end). It draws the neighbour again with the frozen sampler from (base seed 20261224, orbit id, rung number, neighbour index) and asks the integrator for output at the union of the frozen grid and the n-per-period grid. The integrator's steps do not depend on the output times, so the second run is the first run again.
- **This is checked for every neighbour and stored:** status, end time, number of steps, largest energy error, and at every horizon the excursion at 16 samples per period and the energy error must equal those of the frozen record exactly (`label_b.second_run_equals_first`). If they do not, no label B is formed, and the gate counts the neighbour as differing.
- A second run is made only where conditions 1 to 3 of the label hold at some horizon. Elsewhere the label word reads no excursion and label B is label A by definition (`label_b.second_run` is false).
- The linear excursion of label B is `linear_excursion_n`, a copy of the frozen `label_v2.linear_excursion` with the sample fractions i / n in place of j / 16.
- The sample times of label A (j T / 16) are among those of label B (i T / n with i = j ceil(R)).

**Gate criterion d needs one thing the frozen worker does not store.** For a neighbour that reaches the horizon with a relative energy error above 1e-9 the frozen worker computes no linear excursion. The pilot worker computes it with the frozen `label_v2.neighbour_linear` and stores, in the block `energy_only`, whether the neighbour meets the other conditions of "regular". The frozen field `linear` is left as it came.

## 6. What the code may and may not compute on a pilot orbit

First lock, section 8.2.

- **Computes and stores:** the blind quantities of the orbit that a neighbour run needs (closure, the frozen labeller's verdict and margin, the twist status, the reference orbit with its scales, mu), by the blind chain of experiments 114 and 131 (`u_lib.prepare_blind`: the frozen workers in a process in which the two functions that turn the twist into scores are replaced by stubs); the level shift of every draw; neighbour runs with every part of label v2; share per rung; rho_50 with its code; CPU time; for N1 the labels a second time with the excursion sampled n times per period.
- **Prediction dry run** (entry 25, decision 8): the frozen preparation, not blinded, and `r4_rule.predict` run inside a worker; the worker returns `id`, `outcome` ("ran", "not called: ...", "error: ...") and `cpu_seconds`, and nothing else. Whether the library abstained is not returned.
- **Never computes, prints or stores:** a candidate radius (rho_geo, rho_res, E_perp, rho_S2, form R, form V or another); a score built on the twist; a comparison of a prediction with an outcome. The ladder script reads rho_50 and its code and nothing else of an orbit; the cost script reads CPU seconds and counts.
- **Not built:** the reading of the same neighbours at 8,000 periods for 4 orbits per family, which section 8.2 of the first lock allowed and which the lock no longer allows (`LOGBOOK.md` entry 27, decision 9). Every run is read at 1,000 and at 2,000 periods.

## 7. Readings taken where the first lock's text was not enough for a script

Each is a decision of this task and may be overruled before the lock is rebuilt.

1. **Rung number of the sampler seed.** The pilot ladder is written going up, as the round-3 ladders are: 1e-06 is rung number 0 and 0.562 is rung number 23. Neighbour k of rung number j is fixed by (20261224, orbit id, j, k). Job ids are `<orbit id>|pilot|r<j>|k<k>` and, for the re-check, `<orbit id>|tol|r<j>|k<k>`.
2. **Horizons read.** Every run is read at 1,000 and at 2,000 periods (the construction of round 3). The gate, the ladder and the cost read 2,000.
3. **The pilot re-check** is made for every pilot orbit of every family, not only for the gate orbits: every neighbour whose index is a multiple of 4, at integrator tolerance 1e-15.
4. **Label B from a second run,** made only where conditions 1 to 3 hold at some horizon; elsewhere label B is label A by definition (section 5).
5. **Criterion a, "every field that label v2 reads":** `status`; the block of the horizon with `alive`; when the neighbour reached the horizon, `energy_err` and `megno` of that block; when conditions 1 to 3 hold, `excursion` of that block and the linear excursion with its span. A planned neighbour without a record, with status "error", or for which the frozen worker reported an error of the linear excursion, counts as a record that lacks a field.
6. **Criterion b, "the labels differ":** the two label words at 2,000 periods are not the same word. A neighbour for which label B could not be formed (an error, or a second run that did not reproduce the first) counts as differing. A planned neighbour without a record counts as differing.
7. **Criterion c:** records whose status is "steplimit".
8. **Criterion d (entry 26, decision 4):** the neighbour reached 2,000 periods, the relative energy error that the label reads (field `energy_err` of the horizon block) is above 1e-9, MEGNO is finite and at most 3, and the excursion is at most 3 times the linear excursion over P*. If the linear excursion of such a neighbour cannot be computed, the neighbour is counted against the gate. Printed and deciding nothing: the largest `energy_err` of the horizon block among the neighbours that label A calls regular.
9. **Criterion e, "change label":** the neighbour is regular in one of the two runs and not in the other, as section 5.5 of `PROTOCOL_ROUND3.md` and the frozen `r3_tables.recheck_summary` count it. A change between two words that are both "not regular" (for example chaotic and escape) is printed and decides nothing. A planned re-check without a usable record counts as a change. The label of the re-check run uses its own linear excursion.
10. **When the gate is evaluated.** After the stages main and recheck of the entry point `gate` have ended. Whatever is missing then counts against the gate (readings 5, 6, 9); starting the runner again first fills what can be filled.
11. **Criterion b on 16 orbits:** the orbits of the groups "plain" and "edge" of the pilot selection of N1; 6,144 planned neighbours; the two linearly unstable pilot orbits are counted apart and decide nothing.
12. **Order of the pilots.** The remaining pilots are refused until the gate result exists. The rest of N1 is run only if the gate is met. N2 and N3 are run whatever the gate says.
13. **Ladder, "a result at every planned neighbour":** a record with a status other than "error", without an error of the linear excursion and with every field that label v2 reads. The orbits that enter are those of the groups "plain" and "edge" (N2: the hierarchical group enters no rule).
14. **Ladder, step 7:** the comparisons are `g <= a / 10.0` and `g >= b * 10.0 ** 0.75` in double precision on the rounded grid values. A rounded grid value can lie below the exact power of ten: for b = 0.001 the product is 0.0056234, above the grid value 0.00562, and the top rung is 0.01.
15. **Ladder, level shift:** the median per rung is over the draws of the in-scope pilot orbits that enter the rule; "exceeds" is "strictly above 0.05". If the gate is not met (either part), N1 gets no ladder.
16. **Cost, "CPU seconds of a pilot run":** the field `cpu_total` of the frozen worker (integration, indicators, linear excursion of label A). The second run for label B and the re-check runs are not in c_F. "All pilot runs of the family" are the main runs of every pilot orbit measured (in scope, linearly unstable, and for N2 hierarchical) on the rungs of the test ladder; a record with status "error" is left out.
17. **Cost, the cuts:** cut 3 sets the horizon lists of N2 and N3 to 16 orbits; a quota cut from 64 to 48 makes n_F smaller by 16 (N1: 72 to 56; N3: 80 to 64); the re-check is 0.13 times the sum of the main terms as they stand after each cut. If the gate is not met, the terms of N1 are 0 from the start, and cuts 1 and 4 are still taken in their order when the projection is above the ceiling, changing nothing.
18. **Cost, n_F:** given on the command line; the defaults are the 72, 84 and 80 of the first lock.
19. **The selection file.** The groups "plain" and "edge" of `taken` are the in-scope pilot orbits; "unstable" the linearly unstable ones; a group whose name contains "hier" is measured and enters no rule; any other group stops the runner. The gate orbits are formed by the rule from the order of the list file and must equal `gate_orbits` of the selection file.
20. **Preparation of a pilot orbit.** Experiment 131 stores no reference orbit, so the runner puts the served record through the blind chain again (the frozen preparation refines a record that experiment 131 flags "closed by preparation"). An orbit whose state does not meet the closure bound, or whose verdict is not that of its selection group, is left out and reported; the runner does not change the selection.

## 8. What was tested, and on which orbits

Every orbit below is a development orbit of rounds 1 to 3. The five orbits of the rehearsal (`rehearsal_dev_selection.json`):

| Orbit | Kind | Group in the rehearsal | Revolutions per period | n of label B |
|---|---|---|---|---|
| `liliao_large:roadmap_case2:12.5000_7.9000` | catalogue orbit of the roadmap family (replication set R4 of round 2); hierarchical, the inner pair makes three revolutions per period | plain; gate orbit | 2.998 | 48 |
| `lag113-D033` | elliptic Lagrange orbit (experiment 113) | edge; gate orbit | 1.000 | 16 |
| `liliao_large:roadmap_case1:0.6200_1.9100` | catalogue orbit of the roadmap family (replication set R3 of round 2) | plain | 1.939 | 32 |
| `hier116-D000` | retrograde hierarchical orbit (experiment 116) | edge | 0.725 | 16 |
| `lag113-D000` | elliptic Lagrange orbit, linearly unstable (experiment 113) | linearly unstable | 1.000 | 16 |

No development orbit has more than three revolutions per period. Label B at n = 544, 768 and 1,456 was run on development orbits with n set by hand in the tests and in a timing run (section 9); the n of the N1 pilot orbits is 400 to 880.

**The rehearsal** (`rehearsal_dev.sh`; registered plan: 24 rungs, 16 neighbours per rung, 2,000 periods; 3 worker processes):

- **Runs.** 5 orbits; 1,920 main runs (768 of the two gate orbits, then 1,152 of the other three) and 480 re-check runs (192, then 288). Every planned job has a usable record. Ends of the main runs: 1,134 reached 2,000 periods, 470 ended at a close approach, 316 at an escape, none at the step limit. Label A at 2,000 periods: 1,102 regular; 31 with MEGNO above 3; 1 with a relative energy error above 1e-9; 786 ended early.
- **Stage log.** Gate: preparation 3 s, main 526 s, re-check 82 s of wall time. Remaining orbits: preparation 5 s, main 929 s, re-check 132 s. Three worker processes; the load average of the machine was 16 to 109 on 14 cores.
- **Gate on the 768 gate neighbours** (`p4_gate.py --rehearsal-dev`): a 0 (fails from 1); b 0 (fails from 16); c 0 (fails from 8); d 0 (fails from 8); e 0 of 192 (fails from 2). Every criterion holds on the development stand-in family, which decides nothing for any set. Printed: largest relative energy error of a neighbour labelled regular 5.5e-13 (421 such neighbours); 14 re-checked neighbours change their label word between two words that are both "not regular"; 424 second runs, each equal to its frozen record.
- **Criterion b on the four in-scope orbits:** 0 of 1,536 neighbours differ (limit by the percentage rule 31; not a registered number, since a pilot has 16 in-scope orbits); on the linearly unstable orbit 0 of 384.
- **Block `energy_only`:** formed for the 1 neighbour with an energy error above 1e-9 (5.7e-9 at 2,000 periods; MEGNO below 3; it does not meet the excursion condition, so criterion d does not count it).
- **Ladder rule:** four radii with code 0 (0.000501, 0.00348, 0.144, 0.150); a / 10 = 5.01e-05 gives the lowest rung 3.16e-05; b x 10^0.75 = 0.842 is above every grid value, so the top rung is 0.562; 18 rungs. Lowest rung at which the median level shift exceeds 0.05: 0.178.
- **Cost script:** c = 0.795 CPU seconds over the 1,440 pilot runs on those 18 rungs; with the one development family in the place of N1, N2 and N3 the formula gives 93.7 CPU hours; no cut. The number says nothing about the test.
- **Prediction dry run:** "ran" for the 4 linearly stable orbits, "not called" for the linearly unstable one; 6.9 CPU seconds per orbit that ran (8.0 at most), the frozen preparation included. The output file holds `id`, `outcome`, `cpu_seconds` and the words of the mode, and no other field.
- Of the three files that a pilot run executes, `p4_lib.py` and `p4_worker.py` have, in `SHA256.txt`, the checksums that the rehearsal recorded in its `config_used.json`: they were not changed after the rehearsal. `p4_run.py` was changed after the rehearsal, by the agent `lock-repair`: its function `usable_orbits` now leaves out of the stages main and re-check a selected orbit whose verdict of the frozen labeller is not that of its selection group (the rehearsal recorded SHA-256 `281c8b79bbbfa010f1ff7920ce3a51d625c5cc76b2e0ca484a0801594359cb4f`; the file now has the checksum that `SHA256.txt` states). The rehearsal was not made again with the changed file; in it every one of the five orbits had the verdict of its group. `p4_gate.py` (one sentence of its rehearsal text) and `p4_identity_check.py` (the lines of its output file now say what the file is) were changed after their first rehearsal run and were run again on the rehearsal records. `p4_cost.py` was changed after its rehearsal run, by the agent `lock-g`: its ceiling is 240 CPU hours in place of 200 (`LOGBOOK.md` entry 28, decision 1). It was not run again on the rehearsal records; the stored rehearsal result names the ceiling of 200, and its projection of 93.7 CPU hours applies no cut under either ceiling.

**The two identities** (`p4_identity_check.py` on the rehearsal records; `rehearsal_on_development_orbits__IDENTITY_CHECK.md`):

- **(i) The pilot path gives the record of the frozen worker, field by field.** 240 rehearsal neighbours (indices 1 and 9 of every rung of every orbit) were run again by the frozen worker alone, in fresh processes that make no second run. 240 of 240 records are equal in every field of the frozen record (the five fields that hold a run time are left out); label A formed from the frozen-only record equals the stored label A for 240 of 240; no pilot record holds a field of unknown origin. This comparison was made twice, with two separate sets of fresh processes, with the same outcome.
- **(ii) Label B with n = 16 is label A.** 1,152 rehearsal neighbours belong to orbits with n = 16. For the 531 with a second run, at all 1,058 horizons the excursion of label B equals the frozen excursion, its linear excursion equals the frozen linear excursion, and span and label word are equal. For the 621 without a second run label B is label A by definition. Identical: 1,152 of 1,152.
- **The second run is the first run again:** 1,106 second runs in the rehearsal (531 at n = 16, 339 at n = 32, 236 at n = 48); each equals its frozen record in status, end time, steps, energy error and excursion at 16 samples per period. In the tests the same holds for n = 48, 272 and 544 and for runs that end by completion, close approach, escape and step limit (the last forced by a small step allowance).
- **Label A against label B on the development orbits:** the two label words differ on 0 of 1,920 neighbours at 2,000 periods and on 0 at 1,000 periods.

**The tests** (`test_p4_pilot.py`, 34 tests since the agent `lock-repair` added one on made-up preparation rows for `p4_run.usable_orbits`; of the 33 as first written, 32 ran without a failure in the run made before `SHA256.txt` was written, in which the checksum test skips itself; the outcomes of later runs are in the pre-pilot lock, section 14.4, and in the returns of the tasks, not here):

- the grid, the pilot ladder and the whole-number limits against the numbers of the lock (16, 8, 8 and 2 of 768 and 192; 123 of 6,144);
- the lock guard on stand-in files: a checksum that is not in the logbook; code that the lock does not cover; code changed after the lock; the first lock; and that the guard refuses the lock as it stands now;
- the refusals of a rehearsal (an id that begins with r4; a round-4 family; an orbit outside the selection) and of a pilot (K, U4);
- the union grid for eight pairs (s, n): the frozen grid is in it bit for bit and the 16-per-period times of label A are among the times of label B as the same numbers;
- identity (i) and (ii) on 30 neighbours of three development orbits at 200 periods, with the frozen worker called again in the same process after second runs were made; the second run with n = 48 and n = 544;
- `linear_excursion_n` with 16 samples against the frozen `label_v2.linear_excursion` (equal numbers);
- the fields that label v2 reads, on made-up records;
- every gate criterion at its limit on made-up records (15 and 16; 7 and 8; 7 and 8; 1 and 2; 122 and 123), and that an energy error of 5e-10 on every regular neighbour, which the criterion of the first lock would have failed, decides nothing;
- the ladder rule on made-up radii: every branch of steps 2, 4 and 5;
- the cost formula against a calculation by hand; the cuts taken one at a time in the registered order, each changing only its own term;
- the prediction dry run on two development orbits and a broken record: only `id`, `outcome`, `cpu_seconds` and the words of the mode leave the worker;
- a reduced rehearsal end to end in a temporary folder, with an interrupted file and a record in error, which the resumed run repairs while every finished record is kept.

No test starts an entry point in pilot mode.

## 9. Measured costs (development orbits; one machine, other jobs running beside)

CPU seconds are process times of the worker. "Frozen worker" is the field `cpu_total` (integration, indicators, linear excursion of label A): what a test run costs. "Label B" is the second run with its two excursion tables.

| Orbit | Steps per period | n | Frozen worker, mean over all 384 runs | over the runs that reached 2,000 periods | Second runs | Label B per second run | Label B in all / frozen worker in all |
|---|---|---|---|---|---|---|---|
| `lag113-D033` | 20 | 16 | 0.43 | 0.83 | 188 | 0.51 | 0.58 |
| `liliao_large:roadmap_case2:12.5000_7.9000` | 112 | 48 | 1.30 | 2.03 | 236 | 1.74 | 0.82 |
| `liliao_large:roadmap_case1:0.6200_1.9100` | 83 | 32 | 1.76 | 1.95 | 339 | 1.35 | 0.68 |
| `hier116-D000` | 23 | 16 | 0.75 | 0.82 | 341 | 0.49 | 0.58 |
| `lag113-D000` (linearly unstable) | 34 | 16 | 0.07 | 1.32 | 2 | 2.71 | 0.21 |
| all five | | | 0.863 | | 1,106 | 1.03 | 0.69 |

- **Per neighbour run (frozen worker):** 0.86 CPU seconds on average over the 1,920 rehearsal runs (1,657 CPU seconds in all); 0.8 to 2.0 for a run that reaches 2,000 periods, by orbit.
- **Overhead of label B:** 1,138 CPU seconds in all, 69 % of the frozen worker's time over all runs. On a neighbour with a second run: 1.03 CPU seconds against 1.41 for its frozen run (73 %).
- **Re-check:** 480 runs, 369 CPU seconds (0.77 per run). **Preparation:** 0.1 to 2.1 CPU seconds per orbit.
- **Label B at the n of a horseshoe orbit, on development orbits** (n set by hand; two regular neighbours per n; 2,000 periods). On `lag113-D033` (frozen worker 0.74 to 0.86 s): label B 0.4 to 0.5 s at n = 16, 2.0 to 3.9 s at n = 544, 2.6 to 5.3 s at n = 768, 4.5 to 9.2 s at n = 1,456. On the roadmap_case2 orbit (frozen worker 1.9 to 2.0 s): 1.65 s at n = 16, 3.0 to 3.1 s at n = 544, 3.6 s at n = 768, 5.4 to 5.6 s at n = 1,456. Label B therefore costs about one more integration plus a part that grows with n: about 1.5 to 3.5 s at n = 544 and 2 to 5 s at n = 768.
- **Not measured: a horseshoe orbit.** Experiment 131 estimates 6.9 CPU seconds for one neighbour run of N1 from step counts. If that holds, label B about doubles the cost of a neighbour for which a second run is made; the 6,912 main runs of the N1 pilot would take about 13 CPU hours for the frozen worker and up to about as much again for label B. This is an estimate from step counts, not a measurement.

## 10. What was not checked

- **Nothing was run on a horseshoe orbit or on any orbit of a round-4 family.** Whether the frozen worker and the second run can be used on a horseshoe orbit, what a run costs there, and how much memory label B takes at n up to 880 with 512 frozen samples per period, is not known. The largest table of label B was formed at n = 1,456 on a development orbit.
- **The second run equals the first on every development neighbour tried.** That the integrator's steps do not depend on the output times is an observed property of this installation of heyoka, not a documented guarantee that I checked against its source. The worker checks it for every neighbour and forms no label B where it does not hold.
- The reader of the pilot selection was called once on the files of experiment 131 as re-formed at 12:50 GMT, to see that it parses them (16 in-scope and 2 linearly unstable orbits per family, 2 more hierarchical ones for N2, two gate orbits). Nothing was computed on those orbits. Whether the selection changes again before the lock is not known to this task; the runner reads it at run time.
- The lock guard was tested on stand-in files. It was not tested against a rebuilt lock, which does not exist yet.
- The prediction dry run was run on development orbits only. `r4_rule.py` was being repaired by another task while this one ran; the dry run was made with the file as it stood at that time.
- The reading at 8,000 periods for 4 pilot orbits per family is not built.
- Label B was compared with label A on development orbits with at most three revolutions per period; the rehearsal says nothing about how the two labels compare on a horseshoe orbit.
- The cost projection in the rehearsal puts one development family in the place of N1, N2 and N3; the cuts were exercised with made-up numbers only.
- The tests and the rehearsal were run on this machine and environment only. The machine was loaded by other jobs (load average 18 to 36 on 14 cores), so wall times are longer than on a free machine; CPU seconds are process times.
- No git command was run. `RFI_UNSEAL_LOCKBOX` was never set; nothing under a `sealed/` folder was opened; no loader file was run. No file on `ROUND3_FREEZE_MANIFEST.txt` or on the manifest of experiment 080 was edited; `r3_run.py`, `r3_analyse.py` and the round-3 pytest files were not run. `LOGBOOK.md` and the folders of other agents were not edited.
