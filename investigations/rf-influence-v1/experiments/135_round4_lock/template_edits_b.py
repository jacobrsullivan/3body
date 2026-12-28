"""Round 4, experiment 135: how lock_template.md of the rebuilt pre-pilot lock was formed from the
template of the first lock, part b: sections 7 to 11. Agent `lock-rebuild`, 27 December 2026.
Applied by make_template.py."""


def add(E):
    # ------------------------------------------------------------------ section 7, in clear
    E.line("  - shrinking:",
           '''  - shrinking: "Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the losses shrank over the horizons measured. They did not stop." If N2 is 0 the last sentence reads "None was lost in the last step."''')
    E.line("  - not shrinking:",
           '''  - not shrinking: "Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the losses did not shrink over the horizons measured. The measurements give no ground for a statement about horizons longer than 32,000 periods."''')
    E.line("  - not decided:",
           '''  - not decided: "Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the interval holds 1, and whether the losses shrink was not decided."
  - not read (fewer than 30 net losses in the first step; ST-10): "Horizon, trend: the net number of regular neighbours lost between 2,000 and 8,000 periods was [N1], fewer than the 30 that the registered reading needs; no trend was read."''')

    # ------------------------------------------------------------------ section 8.1
    E.between("### 8.1 Pilot lists", "### 8.2 Pilot orbits and what a pilot may compute", r'''### 8.1 Pilot lists and the pilot orbits

| Family | List file under `results/131_round4_families/lists/` | SHA-256 | Stream k | Candidates (plain + edge) | Used (closed as generated + closed by the preparation); in scope; linearly unstable |
|---|---|---|---|---|---|
| N1 | `N1_pilot_records.json` | `@@SHA:results/131_round4_families/lists/N1_pilot_records.json@@` | 21 | 56 + 56 | 65 (58 + 7); 45; 10 |
| N2 | `N2_pilot_records.json` | `@@SHA:results/131_round4_families/lists/N2_pilot_records.json@@` | 22 | 40 + 40 | 65 (65 + 0); 40 (36 not hierarchical); 8 |
| N3 | `N3_pilot_records.json` | `@@SHA:results/131_round4_families/lists/N3_pilot_records.json@@` | 23 | 120 + 120 | 179 (179 + 0); 56; 113 |

K and U4 have no pilot: their ladders come from round 3, and no neighbour of a K or U4 candidate is run before the freeze.

**The pilot orbits by rule** (`results/131_round4_families/pilot_selection.json`, SHA-256 `@@SHA:results/131_round4_families/pilot_selection.json@@`, formed again with closure after the frozen preparation; formed once more for this lock from the label files by other code, with the same result). The walk is in the order of the list file (plain draw 0, edge draw 0, plain draw 1, ...). It takes the first 8 deciding orbits from plain draws, the first 8 from edge draws and the first 2 linearly unstable orbits, and stops at the earliest candidate at which all three groups are full: after 41 candidates in N1, 40 in N2 and 74 in N3 (the first lock: 51, 40, 74). In N2 the in-scope hierarchical orbits met before the stop, at most 4, are measured as well; there are 2.

| | Plain draws (8) | Edge draws (8) | Linearly unstable (2) | Also measured |
|---|---|---|---|---|
| N1 | `r4n1-P001`, `-P002`, `-P005`, `-P006`, `-P010`, `-P013`, `-P015`, `-P020` | `r4n1-E000`, `-E005`, `-E007`, `-E008`, `-E011`, `-E013`, `-E015`, `-E017` | `r4n1-E001`, `-E003` | |
| N2 | `r4n2-P002`, `-P003`, `-P005`, `-P006`, `-P007`, `-P008`, `-P010`, `-P011` | `r4n2-E001`, `-E007`, `-E009`, `-E010`, `-E013`, `-E016`, `-E018`, `-E019` | `r4n2-E000`, `-P016` | in scope and hierarchical: `r4n2-P009`, `-E015` |
| N3 | `r4n3-P007`, `-P008`, `-P009`, `-P025`, `-P027`, `-P032`, `-P034`, `-P036` | `r4n3-E008`, `-E010`, `-E011`, `-E023`, `-E024`, `-E027`, `-E029`, `-E036` | `r4n3-P001`, `-E001` | |

- **The two gate orbits of N1** are the two in-scope pilot orbits taken earliest in walk order: `r4n1-E000` (an edge draw; 33.28 revolutions per period, so n = 544 for label B) and `r4n1-P001` (a plain draw; 47.34 revolutions per period, n = 768). Both are closed as generated. They are the two gate orbits that the first lock named; the first candidate of the pilot list, `r4n1-P000`, is still not closed after the preparation.
- **Records closed by the preparation among the pilot orbits:** `r4n1-P010`, `r4n1-E005`, `r4n1-E015`. Against the first lock these three enter the N1 pilot and `r4n1-P025`, `r4n1-E018`, `r4n1-E020` leave. The pilot orbits of N2 and N3 are those of the first lock. Of the 41 candidates that the N1 pilot walk covers, 21 are closed as generated, 3 closed by the preparation, 15 still not closed and 2 not built.
- **In the selection file** the groups `plain` and `edge` of `taken` are the in-scope pilot orbits, `unstable` the linearly unstable ones, and `hierarchical_in_scope` (N2) the two orbits that are measured and enter no rule; `gate_orbits` names the two gate orbits. The pilot runner forms the gate orbits again from the order of the list file and stops if they are not those of the file (PC-19).
- Pilot orbits are seen afterwards and belong to no test list; no test list shares a mass triple with a pilot list. The N1 pilot list keeps its 56 + 56 draws (its first 32 + 32 would hold 10 deciding plain and 13 deciding edge orbits).''')

    # ------------------------------------------------------------------ section 8.3 in clear, 8.4
    E.between("**The agreement test of the excursion sampling, in clear", "## 9. The ladder rule", r'''**The gate in whole numbers, as the gate script holds them** (`experiments/133_round4_pilot/p4_lib.py`, `GATE_LIMITS`; the script asserts at import that they follow from the percentages).

| Criterion | The gate fails from | Of |
|---|---|---|
| a, a record lacks a field that label v2 reads | 1 or more | 768 |
| b, label A and label B differ | 16 or more (more than 2 %) | 768 |
| c, runs that end at the step limit | 8 or more (1 % or more) | 768 |
| d, neighbours that miss the energy condition of the label and meet every other condition of "regular" (as replaced by entry 26, decision 4) | 8 or more (1 % or more) | 768 |
| e, re-checked neighbours that change between regular and not regular | 2 or more (1 % or more) | 192 |
| b again, on the 16 in-scope pilot orbits of N1 | 123 or more (more than 2 %) | 6,144 |

**The agreement test of the excursion sampling, in clear (criterion b; E25-6; PL-7; PL-23).** For every neighbour of the gate orbits two labels are formed, from two runs of the same neighbour (same seed, rung number and index). Label A is label v2 as frozen, from the frozen worker unchanged: the excursion of the neighbour and its linear excursion are taken over 16 sample times per period. Label B is the same label with one change: both excursions are taken over n sample times per period, equally spaced, n = 16 x ceil(R), where R is the number of revolutions of the light bodies about the heavy body in one period, the entry `given.build.revolutions_per_period` of the stored record (33.28 and 47.34 for the two gate orbits, so n = 544 and 768; n runs from 400 to 880 over the 18 pilot orbits of N1). The sample times of label A are among those of label B. The thresholds, P* and the reference shape curve are those of label A. The frozen run keeps its samples inside the frozen function and cannot be asked for other sample times, so label B is formed from a second run: a copy of the frozen integration loop, the neighbour drawn again by the frozen sampler, with output at the union of the frozen sample times and the n-per-period times. The second run must equal the frozen record exactly (status, end time, number of steps, energy error, and the excursion at 16 samples per period at every horizon); where it does not, no label B is formed and the neighbour counts as differing. A second run is made only where conditions 1 to 3 of the label hold at some horizon; elsewhere the label word reads no excursion and label B is label A. The test counts the neighbours for which the two label words differ at 2,000 periods. **Limit: 2 %.** On the two gate orbits (768 neighbours) the gate fails with 16 or more; on the 16 in-scope pilot orbits (6,144 neighbours) the set fails with 123 or more. **Consequence, fixed now:** set N1 is not run; the protocol and the report say so with the count; nothing is said about the horseshoe family; no part of the label, the scope or a bar changes. Label B is a diagnostic of the pilot and is never the label of a test.

**Criterion d, in clear (E26-4).** A gate neighbour counts when all of these hold at 2,000 periods: it reached the horizon; the relative energy error that the label reads (the field `energy_err` of the horizon block) is above 1e-9; its MEGNO is finite and at most 3; its excursion is at most 3 times its linear excursion over P*. The frozen worker stores no linear excursion for such a neighbour, so the pilot worker computes it with the frozen function `label_v2.neighbour_linear` into a block of its own; if that fails, the neighbour counts against the gate. With 8 or more such neighbours of 768 the gate fails. The criterion of the first lock (a largest relative energy error of 1e-10 or more among the neighbours labelled regular) is gone; the largest energy error of a neighbour that label A calls regular is printed and decides nothing.

**What a failure of the gate would and would not mean.** Each criterion concerns whether label v2 and the frozen run settings can be used on horseshoe orbits; none reads where a radius lies. Missing and unusable records count against the gate, and so does a neighbour whose second run does not reproduce the first. A gate that fails for such a reason removes set N1 from the test as a failure of the label would, and the report states the criterion and its numbers. A form can then reach the mark for transfer on N2 alone, and the sentence says "on one family only" (section 6).

### 8.4 The pilot code (E26-6)

Built before this lock and run on development orbits of rounds 1 to 3 only. No neighbour of a round-4 family orbit has been integrated.

| File under `experiments/133_round4_pilot/` | What it does | SHA-256 |
|---|---|---|
| `p4_lib.py` | paths, the numbers of the pilot, the lock guard, reading of the selection and of the records, label A and label B read from a record, share per rung, rho_50 | `@@SHA:experiments/133_round4_pilot/p4_lib.py@@` |
| `p4_worker.py` | the pilot worker: the blind preparation of one orbit; the frozen worker, then label A, label B and the block for criterion d | `@@SHA:experiments/133_round4_pilot/p4_worker.py@@` |
| `p4_run.py` | the pilot runner: entry points `gate` and `pilot`; stages preparation, main, re-check; journal and resume | `@@SHA:experiments/133_round4_pilot/p4_run.py@@` |
| `p4_gate.py` | the gate: criteria a to e, and criterion b on the 16 in-scope orbits | `@@SHA:experiments/133_round4_pilot/p4_gate.py@@` |
| `p4_ladder.py` | the ladder rule of section 9.1 | `@@SHA:experiments/133_round4_pilot/p4_ladder.py@@` |
| `p4_cost.py` | the cost projection and the order of cuts of section 10 | `@@SHA:experiments/133_round4_pilot/p4_cost.py@@` |
| `p4_predict_dryrun.py` | the prediction code on pilot orbits inside a worker that discards every radius | `@@SHA:experiments/133_round4_pilot/p4_predict_dryrun.py@@` |
| `SHA256.txt` | the checksums of the folder and of the frozen files it imports | `@@SHA:experiments/133_round4_pilot/SHA256.txt@@` |

- **What refuses what.** Every entry point stops unless the SHA-256 of `PREPILOT_LOCK_ROUND4.md`, computed at that moment, stands in the text of `LOGBOOK.md`; it stops for the first lock by its checksum, although entry 26 quotes that checksum; and it stops unless this lock or `PREPILOT_LOCK_ROUND4.sha256` states the checksum of each file that would run, or the checksum of the folder's `SHA256.txt`, which then must state them. It refuses an orbit that is not in the pilot selection, a family without a pilot, the other pilots before the gate result exists, the other pilot orbits of N1 when the gate is not met, and a family folder that was begun under another lock, selection, list or code. The files of experiment 131 must therefore not change between the gate and the other pilots.
- **Order of the runs, which the coordinator starts after the checksum of this file stands in `LOGBOOK.md`:** the gate (the two gate orbits: preparation, 768 main runs, 192 re-check runs), then the gate script; the other pilot orbits of N1 if the gate is met, then criterion b on the 16 orbits; the pilots of N2 and N3 whatever the gate says; then the ladder script, the cost script and the prediction dry run. The commands are in section 2 of `experiments/133_round4_pilot/README.md`.
- **What was tested, on development orbits.** A rehearsal on five development orbits with the registered plan of 24 rungs, 16 neighbours and 2,000 periods (1,920 main runs, 480 re-check runs): the pilot path against the frozen worker alone gave 240 of 240 records equal field by field apart from the run-time fields; label B with n = 16 was label A on 1,152 of 1,152 neighbours; all 1,106 second runs (n = 16, 32, 48) equalled their frozen record; label A and label B differed on 0 of 1,920 neighbours. The 33 tests of the folder ran without a failure, again for this lock.
- **What was not tested.** Nothing was run on a horseshoe orbit: cost, memory and the behaviour of the frozen worker and of the second run at n = 400 to 880 are unknown until the gate runs. No development orbit has more than three revolutions per period; the largest table of label B that was formed had n = 1,456, set by hand. That the integrator's steps do not depend on the output times was observed on this installation and not checked against its source. The lock guard was tested on stand-in files; section 14.4 says what it gives for this file. There is no time limit on a single neighbour run. The reading of the same neighbours at 8,000 periods for 4 pilot orbits per family, which section 8.2 allows, is not built.
- **Measured on development orbits:** the frozen worker cost 0.86 CPU seconds per run on average over the 1,920 rehearsal runs; the second runs for label B cost 69 % of the frozen worker's time over all runs. With label B at n = 544 to 768, set by hand on two development orbits, a neighbour cost about one more integration and 1.5 to 5 CPU seconds.''')

    # ------------------------------------------------------------------ section 9.1
    E.between("### 9.1 In a form that a script applies to the pilot outcomes", "### 9.2 As the design words it", r'''### 9.1 In a form that a script applies to the pilot outcomes

Input, per family F of N1, N2, N3: for each of the 16 in-scope pilot orbits (the groups of plain and of edge draws; N2: not hierarchical) that has a result at every one of its planned pilot neighbours, the measured radius rho_50 and its code (0, -1, +1) by section 3.4, read at 2,000 periods on the pilot ladder with 16 neighbours per rung. "A result" is a record with a status other than "error", without an error of the linear excursion and with every field that label v2 reads. A pilot orbit with a planned neighbour without a result is left out and counted. If either part of the horseshoe gate is not met, N1 gets no ladder.

1. **Grid.** g_j = 10^(-j/4) rounded to three significant digits, for j = 1 to 24: 0.562, 0.316, 0.178, 0.1, 0.0562, 0.0316, 0.0178, 0.01, 0.00562, 0.00316, 0.00178, 0.001, 0.000562, 0.000316, 0.000178, 0.0001, 5.62e-05, 3.16e-05, 1.78e-05, 1e-05, 5.62e-06, 3.16e-06, 1.78e-06, 1e-06. The pilot ladder is all 24 values.
2. Let I be the radii with code 0. If I is empty, the test ladder of F is the pilot ladder, and the rule ends.
3. a = the smallest and b = the largest value of I.
4. **Lowest rung.** If any pilot radius has code -1: 1e-06. Otherwise the largest g_j with g_j <= a / 10; if there is none, 1e-06.
5. **Top rung.** If any pilot radius has code +1: 0.562. Otherwise the smallest g_j with g_j >= b x 10^0.75; if there is none, 0.562.
6. **The test ladder of F** is every g_j from the lowest rung to the top rung, both included.
7. Comparisons are in double precision on the rounded grid values, as `g <= a / 10.0` and `g >= b * 10.0 ** 0.75`. A rounded grid value can lie below the exact power of ten: for b = 0.001 the product is 0.0056234, above the grid value 0.00562, so the top rung is 0.01. No other quantity enters: no level shift, no share at a rung, no label of an orbit, no cost.

The script prints, and the protocol's ladder table carries, with no effect on the ladder: the radii and codes; per rung the median level shift of the draws of the pilot orbits that enter the rule, and the lowest rung at which it is strictly above 0.05 (MD-5).''')

    # ------------------------------------------------------------------ section 10
    E.between("**The projection as a formula (CPU hours).**", "## 11. Simulations still to be run", r'''**The projection as a formula (CPU hours).** With c_F the mean CPU seconds of a pilot run of family F at 2,000 periods on the rungs of its test ladder, R_F the number of rungs of its test ladder, and n_F the orbits that the walk takes by the stored labels (72 for N1: 64 deciding, 8 linearly unstable; 84 for N2: 64 deciding, 12 hierarchical, 8 linearly unstable; 80 for N3: 64 deciding, 16 linearly unstable; or fewer after a cut):

- main_F = n_F x R_F x 32 x c_F / 3,600 for N1, N2, N3; main_K = 3; main_U4 = 6.5;
- re-check = 0.13 x (the sum of the five main terms);
- long_F = (orbits of the horizon list of F) x 6 x 32 x c_F x 16 x 1.3 / 3,600 for N2 and N3, and x 4 x 1.3 in place of x 16 x 1.3 for N1;
- stage 1 and second code = 5;
- projection = the sum of all terms.

c_F is the mean of the frozen worker's CPU seconds (its field `cpu_total`) over the main runs of every pilot orbit of the family that was measured (in scope, linearly unstable, and for N2 hierarchical) on the rungs of the test ladder, runs that end early included and records with the status "error" left out. The second runs for label B and the re-check runs are not in c_F.

If the projection is above 200, cut 1 is applied and the projection formed again, then cut 2, and so on, until it is at or below 200 or the five cuts are spent. A cut changes the term it concerns and nothing else: cut 1 removes long_N1; cut 2 removes main_U4 and its share of the re-check; cut 3 sets the horizon lists of N2 and of N3 to 16 orbits; cut 4 lowers n of N1 from 72 to 56; cut 5 lowers n of N3 from 80 to 64. If the horseshoe gate is not met, every term of N1 is 0 from the start; cuts 1 and 4 are still taken in their order when the projection is above the ceiling, and change nothing. The second decision point, after the main runs and before any long run, uses the measured CPU time of the main runs in place of the projected main terms and the plan files in place of the long terms; only cuts 1 and 3 can still be applied there.

The plan before the pilots, from step counts and not from measured runs (design 8.1, not formed again): 158,720 main runs, 19,840 re-check runs, 10,752 long runs, 1,344 long re-check runs; about 166 CPU hours, of which N1 main is about 57; wall time at the measured 8.4 CPU hours per hour, 20 to 24 hours. Since the first lock the estimate from step counts for the earliest 64 deciding orbits of N1 has become 7.2 CPU seconds per run (it was 6.9), because 11 of those orbits are others. The pilots themselves are not in the projection: by the same estimate the 6,912 main runs of the N1 pilot take about 14 CPU hours for the frozen worker and up to about as much again for label B.''')

    # ------------------------------------------------------------------ section 11
    E.between("## 11. Simulations still to be run", "@@EMBED:## 7. Simulations required before the freeze", r'''## 11. The simulations, and the rule under which one may change a band or a word

S9 was done before this lock (entry 26, decision 10); its figures stand in section 5 (4.5). None of S1 to S8 has been run. They use development data and made-up tables only, never a pilot outcome and never a test orbit.''')
    E.line("**Every change made under this rule is listed in the freeze manifest",
           '''**Every change made under this rule is listed in the freeze manifest with its reason and the checksum of the simulation output.** The only registered things that a simulation can move are the band of T3, per set and at the quota that is run (0.03, 0.04, 0.05, 0.06 or 0.08, or the withdrawal of the words "ahead" and "behind" for that set), and whether the second form of T2 is registered. The second form is not registered as this file stands, because the rule that registers it can be read to give either answer (ST-C2, section 14.3). The bar values 0.25, +0.03 (T2), 0.80, 0.10, +0.03 (C), 0.20 and -0.05 do not move after this lock.

**The worked cases of the statistical reading are no registered simulation.** `results/134_round4_sims/stat_review/cases.md` uses round-3 sets with their own ladders as stand-ins; its figures are quoted in this file as stated limits and settle no rule. They were computed by one agent and recomputed by nobody.''')
    E.line("**Also still to be done before the freeze, none of it reading a pilot radius:**",
           "**Also still to be done before the freeze, none of it reading a pilot radius:** the independent second code, written from the rule text alone in a run of its own that began beside the rebuilding of this lock and may end after it (E26-14; `experiments/136_round4_second_code/`, which this lock does not cover), run on the 855 development orbits and the 24 stand-in orbits with the text's directions and with its own, which fixes the tolerances T_text and T_own by the rule of section 5 (4.8); simulations S1 to S8; the pipeline with its rehearsal on development stand-in sets and made-up tables for every row of the word and pattern tables; the fixed readings of section 5 (4.6); the protocol; three adversarial reviews and their repair; the audit of entry 25, decision 11.")
