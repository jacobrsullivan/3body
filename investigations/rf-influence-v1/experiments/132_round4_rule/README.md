# Experiment 132: the two registered forms of round 4, their text and their library

*27 December 2026. Written by an AI research agent for the coordinator. Not reviewed by a mathematician or a statistician. Nothing here is frozen until a freeze manifest lists the files; nothing here is a test result. No claim of novelty is made. All orbits used are development orbits; no orbit of a round-4 test family was touched, no neighbour was integrated, no sealed file was opened, and no git command was run. Paths are relative to the campaign folder `investigations/rf-influence-v1/`.*

## 1. What this folder holds

The task (label "rule-library" of build run 1 of round 4, `LOGBOOK.md` entry 25): the final, text-fixed definition of the two registered forms of the predicted radius, and the library that computes them.

- **Form R:** P_R = min(rho_geo, 1.41 / E_perp), the form that round 3 registered, with every constant of round 3, on a cloud of directions that the text fixes.
- **Form V:** P_V = min(rho_res, 1.41 / E_perp), called PU in the design documents: the sign-definite resonance lines are left out and the fraction is 1/4 for every order.
- Both on the registered cloud (2,048 phases, 1,024 directions per phase, seed 1) and on a second cloud (seed 2). Comparator rho_S2. Flags: "the cap is the smaller radius" (per form), "a sign-definite line carries the level of rho_geo", "ill-conditioned" (per form).

Terms are defined in `RULE_TEXT_ROUND4.md`, section 1.

## 2. Files

Code and text, `experiments/132_round4_rule/` (SHA-256 of each in `SHA256.txt`):

| File | What it is |
|---|---|
| `RULE_TEXT_ROUND4.md` | **the definition** in words and formulas: inputs, steps R4-1 to R4-13, the rule, 24 ties and undefined cases, constants, tolerances measured, worked numbers for two development orbits, decisions taken, what was not checked. It contains no code and is meant to be sufficient without the library. Amended on 27 December 2026 (its section 11; section 8 here) |
| `r4_rule.py` | **the library.** Entry point `predict(orb, twist, K, m)`: one flat dict with both forms on both clouds, the flags, rho_S2 and CPU times (keys in `KEYS`). Reads no file. Version 1.1 since amendment 1 (section 8); K and m have no default |
| `test_r4_rule.py` | 30 checks of the library: 21 from the first build, 3 added with the change of section 7, 6 added with amendment 1 (section 8). Run as a program or with pytest; see section 4 |
| `r4_bases.py` | three bases of the reduced normal space, for tests only (the definition names no basis) |
| `r4_dev.py` | the 855 in-scope development orbits in one list. A copy of the scout's loader `experiments/130_round4_design/rule/r4_data.py` with its text, its output folder and its cache changed |
| `r4_stats.py` | x, half width, near pairs, the best single radius. A copy of the scout's `r4_stats.py`, byte for byte |
| `r4_dev_run.py` | the library on the 855 development orbits: registered cloud, second cloud, the cloud of the scout's tables, three bases on 130 orbits |
| `r4_dev_tolerance.py` | integrator tolerance 1e-15 and a starting state changed by a relative 1e-13, on the 855 orbits at the registered cloud |
| `r4_standins.py` | 24 stand-in orbits with light masses (elliptic Lagrange, a seen family): generation, frozen preparation, every run of the library on them |
| `r4_standin_exclusion.py` | the parameters of the stand-in draws against the candidate list of control set K (parameters only) |
| `r4_continuity.py` | forms R and V against the registered P of round 3 on the 512 in-scope round-3 orbits |
| `r4_worked.py` | the worked numbers of section 7 of the text, each formed from the formulas of the text and compared with the library |

Output, `results/132_round4_rule/`:

| File | What it is |
|---|---|
| `dev_per_orbit.csv`, `dev_tables.md`, `dev_reproduction.json` | every number of the library for the 855 development orbits; the comparison with the scout's numbers; counts of the flags; second cloud against the first; three bases; CPU time |
| `dev_tolerance_per_orbit.csv`, `dev_tolerance_tables.md` | the two changes that a second code cannot avoid |
| `standin_prep.jsonl`, `standin_parameters.json`, `standin_per_orbit.csv`, `standin_tables.md`, `standin_summary.json` | the stand-ins: their preparation rows, the parameters of every draw examined (for an exclusion list), every run |
| `standin_vs_K_list.json` | smallest distance between a stand-in draw and a candidate of control set K |
| `continuity_tables.md`, `continuity.json` | the continuity table |
| `worked_examples.md`, `worked_examples.json` | the worked numbers (the text reproduces the first file word for word; a check compares them) |

Orbits of rounds 1 to 3 are named "<set>#<row>" (the row among the in-scope orbits of the set, in table order). No file of either folder holds an orbit id of a round-3 test orbit.

## 3. Results in brief

All of it is on development data; every comparison with a measured outcome is hindsight and no verdict attaches to any number. Sources: the tables named in section 2.

**The library and the scout's numbers.** On all 855 in-scope development orbits the library returns the numbers of the scout's library (`rule4.py`) to a relative 2.95e-14 at most: forms R and V at 256 directions per phase on 855 orbits, at 1,024 directions per phase on the 253 (form R) and 130 (form V) orbits for which the scout stored them, both seeds, with the flag "the cap is the smaller radius" and the carrying line equal on every orbit. rho_S2 equals the value stored by round 3 to 4.3e-12.

**The text fixes the number.**

| Change | orbits | largest relative difference of P_R or P_V | of E_perp |
|---|---|---|---|
| three bases in place of the projector | 130 development; 24 stand-ins | 4.7e-12; 2.8e-12 | same |
| integrator tolerance 1e-15 in place of 1e-18 | 855 development; 24 stand-ins | 2.6e-06; 2.9e-11 | 5.1e-06; 2.9e-11 |
| starting state changed by a relative 1e-13 | 855 development; 24 stand-ins | 1.1e-05; 4.0e-09 | 2.1e-05; 4.0e-09 |
| two calls; a call in another process | 25; 13 | 0 | 0 |
| second cloud (seed 2) against the registered cloud | 855 development; 24 stand-ins | 0.48 % (median 0.06 %, 99 % point 0.25 %); 0.22 % | 0.20 %; 0.22 % |

These support a relative 1e-4 for a code that follows the text and 1 % for a code with its own directions; the coordinator fixes the tolerance after the independent second code has run.

**The stand-in orbits with light masses** (24 elliptic Lagrange solutions, built with the frozen generator's `record`, whose parameter box applies to its seeded lists only; no copy with an extended region was needed).

- Light masses 3e-5 to 3e-4: 14 draws walked, all linearly stable, 2 with twist status "failed" in the frozen preparation, 12 kept. Light masses 0.005 to 0.05: 122 draws walked, 12 linearly stable (all with twist status "ok"), 110 linearly unstable, 12 kept.
- The library ran on all 24 without an error and without an abstention; K = 1 and m = (0, 0) by the three calculations of the round-3 pipeline on all 24; the Krein signs of the return map equal the stored ones on all 24.
- The 12 lighter stand-ins are **out of scope** (slower angle 0.0005 to 0.0012 turns per period; fewer than 20 turns in 2,000 periods). They exercised the arithmetic and not the rule. The 12 others are in scope.
- **On the 12 lighter stand-ins the cap is the smaller radius for both forms, by a factor 20 to 40, so that P_R = P_V = 1.41 / E_perp.** Whether the cap has the right size there is not known: no neighbour was integrated. On the 12 others the cap is the smaller radius on 7 (form R) and 5 (form V).
- With 64 or 32 phases in place of 2,048 (a Lagrange orbit given as few phases per revolution as a horseshoe record of 32 or 64 revolutions has) the radii move by 0.7 % and 0.4 % at most; with 1,024 or 4,096 phases at the same number of rays by 0.2 % at most.
- No stand-in draw coincides with a candidate of control set K; the smallest distance in the unit box of that set's region is 0.020 (136 draws against 300 candidates; 66 of the draws lie inside the region). The parameters are in `standin_parameters.json` for an exclusion list.

**Continuity with round 3** (`continuity_tables.md`; the 512 in-scope orbits of the six round-3 sets).

| Set | orbits | registered P: median x, half width, share of near pairs right | form R | form V |
|---|---|---|---|---|
| A | 128 | -0.076, 0.172, 0.832 | -0.079, 0.173, 0.828 | +0.029, 0.196, 0.816 |
| D | 96 | -0.055, 0.049, 0.969 | -0.046, 0.047, 0.971 | -0.066, 0.059, 0.961 |
| C2 | 96 | -0.142, 0.128, 0.859 | -0.137, 0.128, 0.859 | -0.024, 0.187, 0.896 |
| L | 64 | -0.048, 0.233, 0.826 | -0.057, 0.233, 0.834 | +0.027, 0.154, 0.862 |
| H | 64 | -0.167, 0.218, 0.804 | -0.170, 0.217, 0.804 | -0.008, 0.159, 0.872 |
| U | 64 | +0.184, 0.266, 0.746 | +0.178, 0.264, 0.746 | +0.064, 0.156, 0.845 |

- Form R against the registered P: no set statistic moves by more than 0.010 in the median x, 0.002 in the half width or 0.008 in the share. Orbit by orbit the two radii differ by more than 5 % on 13 of 512 orbits and by more than 10 % on 3 (largest +23.7 %, set H).
- The statistic of each of the eleven round-3 bars of sets A, D, C2, L and H lies on the met side of its bar value with form R, and keeps that side with all radii times 0.99, times 1.01 and with the second cloud. The same holds for form V (its value behind bar A3 is 0.887 against the bar value 0.88). With the registered P the script reproduces the eleven values of the frozen reports to the three digits printed.
- Set U (uninformative in round 3 whatever the radius): the statistic behind bar U2 is +0.016 with form R (bar value +0.03) and +0.115 with form V; form V was formed with these outcomes in view.
- In what sense round 3 speaks for form R: it is the same form with the same constants, its set statistics on the round-3 orbits are those of the registered P within 0.010, and every round-3 bar statistic stays on its side. It is not the same number orbit by orbit, and the verdicts of round 3 remain those of the frozen script with the registered P.

**Flags on the 855 development orbits** (registered cloud): the cap is the smaller radius on 78 orbits for form R (36 of L, 35 of devL, 4 of H, 3 of devH) and on 58 for form V (29 of L, 29 of devL); a sign-definite line carries the level of rho_geo on 276; ill-conditioned: 8 for form R, 6 for form V; no infinite radius, no abstention, no orbit with more than 8 turning points.

**CPU time per orbit** (one process, other jobs running): both forms on the registered cloud with all flags and rho_S2, median 1.9 s and 2.4 s at most; with the second cloud in the same call, median 3.6 s and 4.5 s at most (855 development orbits; an earlier run under heavier load gave 2.1 and 4.0 s, 2.7 and 4.9 s at most); 3.4 s on the stand-ins. The frozen preparation is not included.

**The checks.** `test_r4_rule.py`: 30 checks, none with a failed assertion, with the files of `SHA256.txt` (21 checks before the change of section 7 and 24 before amendment 1 of section 8, none with a failed assertion with the files of those times).

## 4. How to repeat it

```
cd <campaign folder>/experiments/132_round4_rule; export PYTHONDONTWRITEBYTECODE=1
PY=../../.env/bin/python
$PY -B r4_standins.py --workers 4          # about 3 minutes
$PY -B r4_dev_run.py --workers 4           # about 21 minutes
$PY -B r4_dev_tolerance.py --workers 4     # about 15 minutes
$PY -B r4_worked.py                        # under a minute; then copy worked_examples.md into section 7 of the text if a number changed
$PY -B r4_continuity.py                    # seconds
$PY -B r4_standin_exclusion.py             # seconds; needs the K list of experiment 131
$PY -B test_r4_rule.py                     # about 3 minutes; or: $PY -B -m pytest -p no:cacheprovider -q test_r4_rule.py
```

At no time did more than 4 processes of this task compute at once. Every output table was written with `r4_rule.py` as it stood before the change of section 7 (SHA-256 `8ea50edb83583ab2c49b16a8fe6e087acefab3379d3ef41f66c6762bd3f5c793`); section 7 says which tables were computed again with the file of that change and compared, and section 8 says the same for the present file (version 1.1). One output file was written again with the present file: `worked_examples.json`, whose entry `library` holds the version string (section 8). Two lines were added to the opening text of `r4_standins.py` after its run (a note on the labeller's code words); no instruction of it changed.

## 5. Rules kept

- No git command. No file of `ROUND3_FREEZE_MANIFEST.txt` or of `experiments/080_lockbox/FREEZE_MANIFEST.txt` edited, moved or deleted; nothing under `results/110_round3_test/`, `results/130_round4_design/` or `experiments/130_round4_design/` changed (two files were copied from the last). `LOGBOOK.md`, the protocols and the reports untouched.
- `r3_run.py` and `r3_analyse.py` not run. Frozen modules were imported as libraries, read-only and without bytecode: `rfi.dynamics`, `rfi.neighbourhood`, `experiments/111_lagrange_rehearsal/lagrange_family.py` and `l_lib.py` (with them the frozen workers of experiment 080), `experiments/110_round3_test/r3_predict.py` and `r3_candidates.py`, and, through the copied loader, `experiments/112_round3_stats/st_lib.py`. pytest was run on `test_r4_rule.py` only.
- `RFI_UNSEAL_LOCKBOX` never set; nothing under `data/` opened; no loader file run.
- Blind rule: nothing was computed on an orbit of a round-4 test family. `r4_standin_exclusion.py` reads three parameters per candidate of set K and computes nothing on a candidate.

## 6. What was not checked

See `RULE_TEXT_ROUND4.md`, section 10. In addition:

- The stand-ins with light masses of 3e-5 to 3e-4 are out of scope (their slower angle is too close to 0), so they exercised the arithmetic of the library and not the rule.
- No measured radius exists for any stand-in; whether the cap has the right size at light masses is not known.
- The branches of the undefined cases 10, 15 and 17 of the text were not run through the whole prediction. Case 6 has been reached since the change of section 7 (through `predict` with an altered rotation), and the cases 9, 22, 23 and 24 since amendment 1 of section 8 (the cases 9 and 22 with the function that forms the rays replaced by one that returns a ray without a direction). Section 4.2 of the text says the same since its amendment.
- The pipeline that will call the library, the seal and the second code are other tasks; nothing of them was looked at.

## 7. Change of 27 December 2026, 12:27 GMT: a missing rotation is not read as 0

*Made by an AI research agent (task label `rule-strict`, build run 1b of round 4) to carry out decision 2 of `LOGBOOK.md` entry 26. Development orbits and the stored stand-in rows only; no orbit of a round-4 test family was touched; no git command was run.*

**What changed and why.** Case 1 of section 4.2 of `RULE_TEXT_ROUND4.md` says that a missing entry of the preparation row makes both forms abstain. `r4_rule.py` read a missing or empty `orb.relative_rotation` as 0 in two places, `check_inputs` and `phase_data` (`float(orb.get("relative_rotation") or 0.0)`); the agent of the pre-pilot lock found the difference, and the coordinator decided that the text governs. Both places now read `float(orb["relative_rotation"])`. Nothing else of the library changed, and its version string is the same. A row without the entry, or with `None`, an empty text or an empty list in its place, now gets the abstention "an input of the prediction is missing or not a number" for both forms before anything is integrated; a stored rotation of exactly 0 is read as the number 0, as before. **SHA-256 of `r4_rule.py`: before `8ea50edb83583ab2c49b16a8fe6e087acefab3379d3ef41f66c6762bd3f5c793`, after `52fc9363a9b28b1fb09b9caf454e3c99a16af40be70256bd165c4eea74f0b7b6`.** `RULE_TEXT_ROUND4.md` was not changed (`448a44e3b669532e757c1d23b96d60b304f2f7cbdace0fc14c471c2362281b60`). `test_r4_rule.py` has three more checks, 24 in all (SHA-256 before `8c1415cd0a87ef93e9f20393ba9b3770ebc20d65511df69de47f2a91730a4f03`, after `a4aa1b4cbcc243761ecbe5330ab659ce7583228ee4bdc0270b7d062a606b6f5a`): every entry of section 2.1 of the text taken out of the row in turn, and an empty rotation, give that abstention; a stored 0 is read as a number; 0 in place of a stored rotation that is not 0 gives no radius. Run as a program (87 s) and under pytest (98 s), 24 of 24 checks ended without a failed assertion. **No prediction changed.** With the present library, `r4_dev_run.py` on the 855 development orbits and the function `measure` of `r4_standins.py` on the 24 stored rows of `standin_prep.jsonl` (the preparation was not run again) were run into a scratch folder. In `dev_per_orbit.csv` all 105 of the 111 columns that are not a CPU time, and in `standin_per_orbit.csv` all 141 of the 147, are equal to the stored table in every cell, compared as the text written in the file (SHA-256 of those cells: `9e04131901bf82310bef6ed2fb4d4667717c1b08910d98ee0f452bf9654e6d63` and `7cbd5b6418fc046e32f5115fc7c3466393eddf0a37b3a7e03b44a6d101fe23e8`, stored and new alike). The six other columns of each table hold the CPU seconds of the run and differ in every row. `dev_tables.md` differs in its CPU table and its wall time only, `dev_reproduction.json` in its wall time and number of processes only. `r4_worked.py`, run the same way, wrote both worked-example files byte for byte. The stored tables were not written again: they are those of the library before the change. All 855 development rows and all 24 stand-in rows hold the rotation as a number (exactly 0 in 401 and in 24 of them), which is why no number could move. What the earlier reading would have given for a row without the entry, had one occurred: with 0 in place of the stored rotation, none of the 454 development orbits whose rotation is not 0 gets a radius (250 abstain by case 4 of the text, 204 fail by case 6). **Not run again:** `r4_dev_tolerance.py`, `r4_continuity.py`, `r4_standin_exclusion.py`, and the generation and preparation of the stand-ins. **Found, not changed, and reported to the coordinator:** `predict` has the defaults K = 1 and m = (0, 0) for a caller that hands over no K and m (every call of `r4_rule.predict` found under `experiments/` on 27 December 2026, 13:25 GMT, hands them over: experiments 132, 133 and 136); the loader `r4_dev.py` gives K = 1 and m = (0, 0) to the 55 orbits of devL and the 53 of devH without the three calculations of the pipeline (run now through `r3_predict.primitive`, imported read-only, the three calculations agree on that value for all 108); a K or an m that is not a number, or an m that is not a pair, makes `predict` raise an error where case 3 of the text says that both forms abstain; an entry given as a text that reads as a number, or as a truth value, is read as a number. Scripts and outputs of this change: `/private/tmp/claude-501/s/728465154207/scratchpad/r4build1b/rule-strict/` (a scratch folder, which a restart of the machine can clear; `before/` holds the four files as they were).

## 8. Amendment 1 of 27 December 2026, 15:35 to about 16:10 GMT: clarifying sentences in the text; the library repaired (version 1.1)

*Made by an AI research agent (task label `rule-amend`, build run 1c of round 4) to carry out decision 7 of `LOGBOOK.md` entry 27, before the lock is rebuilt. Development orbits and the 24 stand-in orbits only; no orbit of a round-4 test family was read or computed on; no neighbour was integrated; no git command was run; `LOGBOOK.md`, frozen files and sealed data were not touched. Not reviewed by a mathematician or a statistician.*

**What changed and why.** The comparison of the independent second code with the library (experiment 136) found places where `RULE_TEXT_ROUND4.md` was silent or could be read two ways, and six made-up rows on which the library departed from the text. The coordinator decided: the clarifying sentences go into the text, and the library is repaired where it departs from the text on inputs that are not numbers and where it supplies a default for an input. **The text** has 31 marked places ([A1.1] to [A1.31]): 27 additions and 4 replacements of wording that was untrue or had become untrue; its new section 11 lists every one with its reason, the earlier wording of the four replacements, the repairs of the library, the points that were not settled by a sentence, what was shown and what was not checked. Sections 7.1 and 7.2 (the worked numbers) and every step and constant are as they were. **The library** `r4_rule.py` has the version string "r4_rule 1.1 (27 December 2026)". Changed, and nothing else: (1) no text and no truth value is read as a number: an entry of section 2.1 of the text that is not a number makes both forms abstain under case 1 (a Krein sign: case 2) before anything is integrated; (2) a K or an m that is not a number, an m that is not a list of two, and a K or an m_j that is not finite make both forms abstain under case 3, with rho_S2 and kappa_exact returned (version 1.0 raised an error for a K given as a text that does not read as a number, for a K or an m_j that is not finite, and for an m that is not a list of two); (3) K given as the truth value true abstains under case 3, where version 1.0 read K = 1; (4) `predict`, `primitive_lines` and `sits_on_a_line` have no default for K and m (a call without them is an error of the call); (5) a second cloud with a ray without a direction returns no radius of that cloud (case 22 of the text; version 1.0, by its source, returned its two base radii); and, following from these on rows that the frozen preparation cannot write: the entries K, m_1 and m_2 of the result have no value when case 3 applies (version 1.0 wrote the whole part of what it was handed), `twist.tau` is read as two rows of two numbers or as one list of four and in no other shape, a Krein sign that is null or NaN is counted under case 2 (version 1.0: case 1; an error for an infinite sign), and a whole number too large for a double in the place of an entry is counted under case 1 (version 1.0: an error). **`test_r4_rule.py`** has six more checks, 30 in all: entries that are not numbers (cases 1 and 2); a K or an m that is not a whole number (case 3); no default for K and m; the two shapes of `twist.tau`; a cloud with a ray without a direction (cases 9 and 22) and a second cloud without E_perp; cases 23 and 24 through the whole prediction. One assertion of an earlier check was changed with the library (the count of the places that read `orb["relative_rotation"]`), and one assertion was added to each of two earlier checks (the text holds section 11 and the version string; case 8 returns neither rho_S2 nor kappa_exact).

**SHA-256 before the amendment -> after it.**

| File | before | after |
|---|---|---|
| `experiments/132_round4_rule/r4_rule.py` | `52fc9363a9b28b1fb09b9caf454e3c99a16af40be70256bd165c4eea74f0b7b6` | `6f0c8e87d1cdefdc9433aa9da198635800ad6ca29846c3d73cdf66237e72e360` |
| `experiments/132_round4_rule/RULE_TEXT_ROUND4.md` | `448a44e3b669532e757c1d23b96d60b304f2f7cbdace0fc14c471c2362281b60` | `6b08080058233e169f294f9169b7283d13c2f8249d03df922f0bcf37069a1125` |
| `experiments/132_round4_rule/test_r4_rule.py` | `a4aa1b4cbcc243761ecbe5330ab659ce7583228ee4bdc0270b7d062a606b6f5a` | `92e4a7ca160b9bd63d7550969291a2c758be6e818112ccef53f193ff549119ed` |
| `results/132_round4_rule/worked_examples.json` | `caad9137009d9a55aa92d62e47b2b87b0f6a5397616e0e654960fe5452b00d9e` | `7cb2b20ab59fc04d8df770517441a2bdb4973312f390f010ff10db9ca0743121` |
| `experiments/132_round4_rule/README.md` (this file) | `364f485288e6474b39cdaab98621f1e585772b845e9df1de41cef91822d6a5f4` | the line of `SHA256.txt` |
| `experiments/132_round4_rule/SHA256.txt` | `e22045805e03e4bd8f8d23ccc3fe66df2e9070ecf1ea54f239d99fc5c0a36a00` | reported to the coordinator (a file cannot hold its own checksum) |

Every other file of `SHA256.txt` has the checksum it had. Every change of a file was made in one rename: one for each of the six files, and a second one for two of them before `SHA256.txt` was written. The text stood for about five minutes with the checksum `9e180e253beabf057258ab5ebbb2dd13a9345374829452390a704a162ec853e4`; then sentence [A1.13], its line in the table of section 11.1 and item 2 of section 11.5 were corrected (the sentence had described the division of the ray weights loosely), and both runs of the checks were made again with the text of the table above. In this file four sentences of this section were corrected.

**No stored value changed.** With version 1.1 (the file of the table above, the same before and after each run), `r4_dev_run.py`, unchanged, was run on the 855 development orbits into a scratch folder (4 workers, 1,103 s wall), and the function `measure` of `r4_standins.py`, unchanged, on the 24 stored rows of `standin_prep.jsonl` (the preparation was not run again). Both runs hold the registered cloud and the second cloud (seed 1 and seed 2). Compared with the stored tables cell by cell, a number as a double and any other cell as the text written: **`dev_per_orbit.csv`: 0 cells differ of 89,775** (855 rows, the 105 of 111 columns that are not CPU times; 65,610 cells as doubles, 24,165 as text); **`standin_per_orbit.csv`: 0 cells differ of 3,384** (24 rows, 141 of 147 columns; 3,168 as doubles, 216 as text). The SHA-256 of the written cells without the CPU-time columns are those of section 7 (`9e04131901bf82310bef6ed2fb4d4667717c1b08910d98ee0f452bf9654e6d63` and `7cbd5b6418fc046e32f5115fc7c3466393eddf0a37b3a7e03b44a6d101fe23e8`), stored and new alike. The 6 columns of CPU seconds of each table differ in every row. Neither table holds a version string, so neither was written again. `dev_tables.md` of the new run differs from the stored one in the version string of its opening line, the 14 rows of its CPU table and its wall time, and in no other line; `dev_reproduction.json` in the version string and the wall time; both stored files are the records of the run of version 1.0 and were not written again. `r4_worked.py`, unchanged, wrote `worked_examples.md` byte for byte; `worked_examples.json` differs in one line, the entry "library" (the version string), which a check of `test_r4_rule.py` compares with the library; **that one file was written again, and it is the only stored result file that changed.** A row straight from the frozen preparation, not read back from a file (two stand-ins prepared again with the function `prepare` of `r4_standins.py`), holds lists of floating-point numbers and whole numbers and passes the stricter input check; the 63 returned values of each equal the stored table.

**The six departures are closed.** The 51 altered rows of round 2 of the comparison were run again from a scratch script that calls the functions of `experiments/136_round4_second_code/compare/altered_inputs_round2.py` and `altered_inputs.py` unchanged (that folder was not edited, and nothing was written into it or into `results/136_round4_second_code/`), library version 1.1 beside second code version 1.1 (`e0820152b82b9205ca419e74cd8a801b5b21d9be1c0c9a1496a344b904e2e51e`): **the same outcome on 51 of 51 rows** (45 of 51 with version 1.0). The outcome of the library changed on the rows 10, 11, 15, 23, 24 and 25 and on no other: rows 10 and 11 abstain under case 1, row 15 under case 2, rows 23, 24 and 25 under case 3 with rho_S2 returned. On the 45 other rows every number of the library equals the stored run of round 2 to the last digit; the lists of lines of step R4-7 of the two codes are equal in 4,315 of 4,315 made-up cases. Version 1.0 and version 1.1 were also run side by side, with 64 directions per phase, on the row devH#008 and on 24 made-up alterations of it (the six rows and 18 further ones), and on a call without K and m; every outcome is as section 11.2 of the text says, and on the unaltered row, with whole numbers given as floating-point numbers and with `twist.tau` as one list of four numbers the two versions return the same radii.

**The checks.** With the files of the table above: `test_r4_rule.py` run as a program, 30 of 30 checks without a failed assertion (80 s, exit 0); under pytest (`-p no:cacheprovider`), "30 passed in 77.99s". No cache folder was written. The order of the three terms that sentence [A1.8] of the text states for the library was checked apart, against explicit arithmetic on 200,000 made-up positions: the written order gives the bits of the library in every one.

**What became of the points of section 7 ("found, not changed").** The defaults K = 1 and m = (0, 0) of `predict`: removed. The error raised for a K or an m that is not a number, or an m that is not a pair: repaired (case 3). An entry given as a text that reads as a number, or as a truth value: no longer read as a number. The loader `r4_dev.py`, which gives K = 1 and m = (0, 0) to the 108 orbits of devL and devH: **not changed**; it is no part of the library, the stored tables rest on it, and section 7 records that the three calculations agree on that value for all 108 (that statement was not checked again here).

**Not done, and left as it is.** `r4_dev_tolerance.py`, `r4_continuity.py`, `r4_standin_exclusion.py` and the generation and preparation of the stand-ins were not run again. The opening text of the function `uniforms` in `r4_rule.py` still says "u in (0, 1)" where sentence [A1.11] of the text says "at most 1"; the comment was left so that the file that computed the tables above is the file of `SHA256.txt`. The branch "a non-finite state or flow along the orbit" of the library (sentence [A1.23] of the text) and the cases 10, 15 and 17 were not run through the whole prediction. Files of other folders that name the earlier library were not touched and are not mine to change: `experiments/135_round4_lock/consistency_checks.py` expects the version string "r4_rule 1.0 (27 December 2026)", the lock files quote earlier checksums, and the comparison of experiment 136 was made with the library `52fc9363...` and the text `448a44e3...`. The second code has not been brought to the amended text.

**Processes, and where the evidence lies.** At most 8 Python processes of this task ran at once (the run on the 855 orbits with 4 workers and a parent, beside the stand-in run and later the run of the altered rows, each with 2 workers and a parent); short shell commands (copying, listing and reading files, a waiting loop) ran beside them. Scripts, logs and the recomputed tables: `/private/tmp/claude-501/s/728465154207/scratchpad/r4build1c/rule-amend/` (a scratch folder, which a restart of the machine can clear; `before/` holds the five files as they were, `dev_out/`, `standin_out/`, `worked_out/` and `altered_out/` the recomputed tables, `compare_dev.txt` and `compare_standins.txt` the comparisons, `before_after.txt` the two versions side by side).
