# Round 4: the registered test of whether a predicted radius of regular motion carries to a family of repeating three-body orbits that it was not built on

*Report of the round-4 test, 28 December 2026. Compiled by Claude (an AI system) with AI research agents for the project owner. Not reviewed by a mathematician or a statistician. Nothing here is rigorous: the numerics are in double precision, with no interval arithmetic. No claim of novelty or originality is made: project policy requires an independent human literature review before any such claim, and no such review has been made. The verdicts are those printed by the frozen analysis scripts. The coordinator recorded the conclusion as final on 28 December 2026, after two passes of an independent recomputation agreed with the scripts (`LOGBOOK.md` entry 42). That was said too early: parts (c) and (d) of protocol 13.5 (a comparison of the radii of the rule with those of a second prediction program, written by another agent from the rule text, with its own cloud of directions and its own linear stability quantities, and every bar read again with the radii of that program) had been run by neither pass (entry 43). The two parts were run later on the same day, after the result was known, by an agent that wrote neither the pipeline nor the two passes; with those radii each of the 13 bars that are read for a verdict had the outcome that the five registered evaluations had given it, and no word, pattern, mark or combination changed (entry 44; section 3.8). That this step was made late stays a recorded departure from the registered order. The two passes are two halves by two agents. Round 4 was the fourth and last iteration round of the campaign (`LOGBOOK.md` entry 24). This report takes the place of `REPORT_round4_status.md` and `REPORT_round4_status_pilots.md`, the two interim statuses written before the freeze, as the account of round 4. `REPORT_round3.md` remains the report of round 3, and `REPORT.md` that of rounds 1 and 2. All paths are relative to the campaign folder `investigations/rf-influence-v1/`. "The protocol" is `PROTOCOL_ROUND4.md`; "the lock" is `PREPILOT_LOCK_ROUND4.md`; "entry n" is entry n of `LOGBOOK.md`. Every number below is copied from the file named beside it or in Appendix A. Nothing was computed for this report apart from the checksums of section 10, the counts that are marked "counted for this report", sums and roundings of numbers of the logbook and of the protocol (the 48 decisions of section 8, the CPU hours and the wall time of section 10.4, the 0.0048 dex of limit 19, the ranges quoted from the table of simulation S8), and two conversions of stored numbers in section 4: the shares of the best single radius and of the opponent as quotients of two stored counts, and the two radii given beside the stored 16 % and 84 % points of log10 rho_50. The factor of T1 is the stored one (analysis files, `forms/<X>/T1/factor`); it equals 10 to the power of the stored median x and the factor that the registered sentence prints. This report was repaired on 28 December 2026 after three checks by further AI agents, and on the same day it was brought up to date with entries 43 and 44 of the logbook, section 11 was added, and that update was repaired after two further checks (section 9, last three paragraphs).*

**How to read this report.** Section 1 is the result. Section 2 defines the terms. Section 3 says how the test was protected and how it was checked. Section 4 gives the numbers set by set, section 5 the part on longer horizons, section 6 the gate and the pilots, and section 7 the simulations that bear on reading the result. Section 8 lists the limits, section 9 what is open and what stays with the owner, and section 10 how to repeat the test and where every file is. Section 11 is the coordinator's summary of the whole campaign in one page. Appendix A names the source of every number of section 1. Appendix B reproduces the conclusion file of the frozen script unchanged.

**Two kinds of text.** A sentence in a quotation block that is marked "registered" was fixed, letter for letter, before the test, with slots for the outcomes, and was filled and printed by the frozen script; it is quoted from `results/137_round4_test/test_run/r4_conclusion.md` or from the analysis file of a set. Everything else in this report was written after the result was known. Where such text reads the result and does more than restate a number, it is marked "written after the result". Three quotation blocks of section 1 are of neither kind and say so where they stand: two lines that the script prints beside the fixed sentences to restate pattern and mark, and one sentence of protocol section 16, fixed before the test and not printed by the script.

## 1. The result

**In one paragraph** (written after the result; the registered sentences follow below). On the one family that was run and that played no part in building the rule (set N2, orbits of the quasi-satellite type), neither registered form of the predicted radius met the registered size bar: at the median the predicted radius was smaller than the measured one by a factor 1.84 (form R) and 1.90 (form V) in the first of the five evaluations, where the bar allows 1.78, and the bar was missed in each of the five, over 2,000 periods. Both forms were given the registered word "not met", neither reached the registered mark for transfer, and the campaign names no rule. Two passes of an independent recomputation agreed with the frozen scripts in every number, count and word that they compared. The two remaining parts of the registered recomputation were made late, after the result was known: the radii that a second prediction program (section 2, "The five evaluations") gave with its own cloud of directions were compared with the radii of the rule, and with them each bar that is read for a verdict had the outcome that the registered evaluations had given it (section 3.8 says what was run when, and what the recomputation does not cover). Nothing measured in any round shows "regular forever".

**What was asked.** The project owner asked for a quantity, computed from one repeating three-body orbit, that says which such orbits have regular neighbours and how far the regular motion extends; the owner's wording speaks of orbits that are "regular forever" (`CHARTER.md`). A measurement can show "regular over a finite number of periods" and no more: here 2,000 periods, and 32,000 for 48 orbits. Round 3 tested a rule with a size in it: at least half of a cloud of neighbours at distance rho from a linearly stable orbit is regular over 2,000 periods exactly when rho is at most a predicted radius. The rule met its registered bars on fresh orbits of the five sets drawn from families seen in development; the one set from a family that had taken no part was uninformative (`REPORT_round3.md`). Round 4 asked what that left open: can the rule, with a radius that a written text fixes, be carried to families that played no part in building it?

**What was tested.** Two forms of the predicted radius, each computed from the orbit alone and sealed by checksum before any neighbour of a test orbit was run: form R, the round-3 form, and form V, a form changed in hindsight on the outcomes of round 3 (section 2). The measured radius rho_50 of an orbit is the distance at which the share of its neighbours that are regular over 2,000 periods falls through one half; x = log10(rho_50 / predicted radius), and x above 0 means that the predicted radius is the smaller of the two. Every threshold ("bar") was fixed in advance and is read over five evaluations of the predicted radius; a bar is met when all five meet it and not met when none does.

**What was run and what was not.** Four sets of orbits that had never been measured before:

| Set | Family | Standing in the test | Orbits on which the bars were read |
|---|---|---|---|
| N2 | co-orbital orbits of the quasi-satellite type: one heavy and two light bodies in the 1:1 resonance | the one set that was run from a family that played no part in building the rule | 64 |
| N3 | resonant orbits (2:1, 3:1, 3:2) of one heavy and two light bodies | an extrapolation within the construction of set U of round 3; it enters no statement about families that played no part | 64 |
| K | elliptic Lagrange solutions | a seen family; a control of the pipeline | 32 |
| U4 | prograde hierarchical orbits, the family of set U of round 3 | a seen family; a control that compares form V with form R (bar C) | 32 |

A fifth set, N1, from a second family that played no part, was not run. The registered sentence, as the frozen script printed it:

> Set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16).

By the rule fixed in the lock, nothing is said about the family of set N1, and this report says nothing about it beyond the registered sentence (section 6 quotes the consequence that the lock fixed). One family that played no part was run, and not two.

**The words and the bars behind them** (`r4_conclusion.md`; the analysis files of the sets). The statistic is that of evaluation 1, with the lowest and the highest of the five evaluations in brackets.

| | N2, form R | N2, form V | N3, form R | N3, form V |
|---|---|---|---|---|
| **Word** | **not met** | **not met** | size only: order tested and missed | size only: order tested and missed |
| T1, size: abs(median x) at most 0.25 | +0.264 (+0.259 to +0.269): not met | +0.278 (+0.273 to +0.283): not met | +0.229 (+0.224 to +0.234): met | +0.244 (+0.239 to +0.249): met |
| T2, order: share of near pairs right, minus that of the best single radius of the set, at least +0.03; read only when the measured radii spread over at least 0.5 decades | could not be tested: spread 0.34 decades (printed with no verdict: -0.129) | could not be tested (printed with no verdict: -0.145) | -0.062 (-0.066 to -0.062): not met | -0.070 (-0.074 to -0.070): not met |
| T3, against a fit of the measured radii of the set on the family's own parameters: "ahead" from +0.06, "behind" to -0.06 | -0.114: behind | -0.129: behind | -0.141 (-0.145 to -0.141): behind | -0.148 (-0.152 to -0.148): behind |

| Control | Form R | Form V |
|---|---|---|
| K: median x, abs at most 0.20 | -0.097: control as expected | +0.015: control as expected |
| U4, bar C: share of near pairs right of form V minus that of form R, at least +0.03 | +0.086 (+0.078 to +0.086): bar C met (one reading for the two forms) | |
| N1 | not run (the registered sentence above) | |

A near pair is an orbit together with one measured distance within half a decade of its measured radius. The spread is the 16 % to 84 % range of log10 rho_50 over the set. Bar W, on the linearly unstable orbits, was met on K, U4 and N3 and was not testable on N2, as registered in advance (section 4).

**The registered sentences about transfer.** A pattern is the registered case, with its fixed sentence, for what the sets from families that played no part gave. A set "gave a level" for a form when it was not uninformative and its size bar was decided. Pattern F is the case in which one such set did. Registered, the pattern sentence of form R:

> Only one set of a family that played no part gave a level for form R: N2, where it was given the word 'not met'. Set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16); nothing is said about its family. A statement about one family is not a statement about families in general.

Registered, the pattern sentence of form V:

> Only one set of a family that played no part gave a level for form V: N2, where it was given the word 'not met'. Set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16); nothing is said about its family. A statement about one family is not a statement about families in general.

The mark for transfer is the registered condition under which the campaign names a form as its rule: with set N1 not run, the size bar and the order bar both met on N2. The script printed for each form a line that restates the pattern and the mark (protocol 9.3):

> Form R: pattern F, one set; mark for transfer not reached.

> Form V: pattern F, one set; mark for transfer not reached.

Registered, the combination sentence, and the sentence printed after it in every case:

> Neither registered form reached the registered mark for transfer (pattern F, one set; pattern F, one set). The campaign names no rule.

> Two forms were read against the same bars on the same orbits; this raises the chance that at least one of them reaches a word by sampling alone, at most to twice the chance of one form, and not at all where the two forms give the same radius; no correction was made.

**What this says** (written after the result; not registered sentences).

1. *On the one family tested that played no part in building the rule, neither form met the size bar.* On the 64 deciding orbits of N2 (the selected orbits on which the bars are read) the median x was +0.264 (form R) and +0.278 (form V) against a bar of 0.25, and the bar was missed in each of the five evaluations. At the median the predicted radius was smaller than the measured one by a factor 1.84 and 1.90, where the bar allows 1.78. No measured radius of the 64 lay outside the ladder (the list of distances measured for the set). The cap (the upper limit 1.41 / E_perp that both forms put on the predicted radius) was the predicted radius on 54 (form R) and 47 (form V) of the 64 orbits; the registered sentence of the set says that the size bar on this set therefore tests the cap constant 1.41 on this family. That constant was tuned on 24 elliptic Lagrange orbits, and the lock gives the status of N2 as "not seen; partial claim" (lock section 4.2; section 8, limit 2).
2. *Order: could not be tested on N2; read and not met on N3.* On N2 the order bar could not be tested, because the measured radii spread over 0.34 decades, fewer than the registered 0.5; the registered wording for such a set says that this "is not a miss of the order bar" (protocol 9.2). Printed there with no verdict, and deciding nothing: form R was right on 185 and form V on 181 of the 255 near pairs, the best single radius of the set on 218. On N3 the bar was read and not met: 185 and 183 of 256 near pairs, against 201 for the best single radius.
3. *On both sets, both forms were behind a fit on the family's own parameters.* A fit of the measured radii of the set on its parameters, made each time without the scored orbit, was right on 214 of the 255 near pairs of N2 and on 221 of the 256 of N3. The forms had none of those measured radii; the fit had all but one.
4. *Form V against form R.* On control U4, the family on which the sign rule of form V had been found (form V leaves out the resonance lines that are sign-definite; section 2), form V was right on more near pairs than form R: 213 against 192 of 244 (bar C met). On the two test sets it was right on fewer: 181 against 185 on N2 (difference -0.016) and 183 against 185 on N3 (difference -0.008). On control K it was right on two more, 106 against 104 of 128 (difference +0.016), with a median x nearer to zero. No bar is registered for this difference on N2, N3 or K, and for each of the three the 95 % interval from resampled orbits holds zero (-0.043 to +0.012; -0.039 to +0.027; -0.039 to +0.062; intervals decide nothing). The change of form met its registered bar on the family where it had been found; on neither test set did it do better than the round-3 form. (`LOGBOOK.md` entry 42 says that form V did better on control U4 alone; entry 43 corrects this with the four differences V minus R in the share of near pairs right: +0.086 on U4, +0.016 on K, -0.016 on N2 and -0.008 on N3. The analysis file of K gives the two pairs stated here, and no bar reads them.)
5. *The longer horizon.* For the 48 orbits of N2 and N3 followed with the same neighbours to 32,000 periods, the measured radius was smaller than at 2,000 periods for 31, equal for 16 and larger for 1; the median change was -0.014 dex (a factor 0.97), inside the registered limit of 0.05 dex. The net number of regular neighbours lost was 88 between 2,000 and 8,000 periods and 54 between 8,000 and 32,000 (ratio 0.61, 95 % interval 0.43 to 0.85): in the registered words, "the losses shrank over the horizons measured. They did not stop." (section 5).

**What it means for the owner's question** (written after the result). The protocol fixed before the test what the report may say for pattern F: what the one family showed, by name, and no statement about families in general. For the word "not met" its text (protocol section 16) reads:

> At the median, the predicted radius of that form did not have the registered size on the one family tested.

That is the answer of round 4 for both registered forms, on the quasi-satellite family of set N2, for in-scope orbits (linearly stable orbits about which the rule makes a statement; section 2), under label v2 (the fixed procedure that calls a neighbour regular or not regular), over 2,000 periods, in systems of one heavy and two light bodies. On the one family tested that the rule of round 3 was not built on, the rule did not meet its registered size bar, and so it is not shown to carry to such a family. The campaign names no rule. It ends without a predicted radius that met its registered bars on a family that played no part in building it; what rounds 1 to 3 reported stands as reported (section 9). Nothing measured in any round of the campaign shows "regular forever": every measurement is over a finite number of periods, and no registered sentence extrapolates. The four iteration rounds of the campaign are spent (section 9).

**What the rule and this test are silent on** (protocol 13.5 asks that the first page say so). They say nothing about the following.

- Linearly stable orbits out of scope: of the linearly stable candidates examined in stage 1, 63 of 156 (N2), 27 of 91 (N3), 0 of 32 (K) and 0 of 94 (U4) were out of scope.
- Systems without one dominant mass: in every set one body holds at least 0.9 of the mass.
- The hierarchical members of N2: 12 such in-scope orbits were measured, and they enter no verdict.
- Displacements out of the plane.
- Any time beyond 2,000 periods, and beyond 32,000 periods for the 48 orbits followed longer.
- Sealed catalogue data: none was opened in round 4; the design states that an opening could add orbits that no generator of this campaign builds, a population chosen by other authors without knowledge of the rule, and an independent check of labels, and that it cannot promise in-scope orbits and has no family labels, so that bar T3 would not exist for it; no opening is planned, and each is the owner's decision.

Any claim of originality waits for an independent human literature review.

## 2. Terms

Plain words first. The full definitions are in protocol section 2.

- **Repeating orbit; family; labels.** A repeating orbit is a planar motion of three point masses that returns to its starting state after one period, up to a rotation of the whole system. A family is a set of such orbits that depends smoothly on parameters; the labels of a family are those parameters.
- **Neighbour; rho; rung; ladder; share.** A neighbour is a motion started displaced from the orbit by the scale-free distance rho (1 is roughly the size of the orbit). A rung is one measured distance; the ladder of a set is its list of rungs. The share of a rung is the number of its regular neighbours divided by the number sampled, 32 per rung in the test.
- **Regular over N periods.** The word of the outcome label v2, unchanged since round 3, read at N periods: the neighbour reaches N periods without a close approach, an escape or the step limit; its relative energy error is at most 1e-9; its chaos indicator MEGNO is finite and at most 3; and its excursion from the shape curve of the orbit is at most 3 times its linear excursion (protocol 4.2). The label becomes stricter as the horizon grows, because the chaos indicator has more time to cross its limit.
- **Linearly stable; linearly unstable.** An orbit is linearly stable when no small displacement in the plane grows exponentially, to lowest order; it is linearly unstable when one does. The largest multiplier modulus of a linearly unstable orbit is the factor by which such a displacement grows per period. Both are decided by the frozen program `src/rfi/labels.py`.
- **Stability angles; Krein signs; twist; resonance line.** The stability angles are the two rhythms, in turns per period, at which a slightly displaced neighbour of a linearly stable orbit circles it. The Krein sign of a rhythm (+1 or -1) is the sign that the action of its mode can take. The twist says how the two rhythms change with the size of the displacement, to lowest order. A resonance line is a relation k_1 omega_1 + k_2 omega_2 = n with whole numbers between the two rhythms; its order is abs(k_1) + abs(k_2); it is sign-definite when both k are different from 0 and the product of the two Krein signs and the two k is negative.
- **Primitive orbit; K; m.** A stored orbit whose state returns, up to a rotation, already after a fraction 1 / K of its period is K circuits of a shorter (primitive) orbit; m are the whole numbers that relate its angles to those of the primitive orbit. The pipeline forms K and m and hands them to both codes.
- **In scope.** An orbit about which the rule makes a statement: linearly stable, with a twist calculation that passed its own checks, not exactly on a resonance line of order 4 or less, with both stability angles at least 0.003 away from 0 and from 1/2, and with at least 20 turns of the slower rhythm in 2,000 periods (protocol 4.1).
- **Form; predicted radius; base radius; cap.** A form is one registered definition of the predicted radius. Form R is P_R = min(rho_geo, 1.41 / E_perp) and form V is P_V = min(rho_res, 1.41 / E_perp). A slightly displaced neighbour of a linearly stable orbit circles it with two rhythms; the twist says how the rhythms shift as the displacement grows; the base radius of a form is the distance at which half of all neighbours of a text-fixed cloud of displacements have come a fixed fraction of the way to the nearest whole-number relation between the shifted rhythms (a resonance line) that the form counts. Form R counts every line of order at most 4, with the fractions 0.25, 0.25, 0.5 and 1 for the orders 1 to 4; form V leaves out the sign-definite lines and takes the fraction 0.25 for every order. The excursion E_perp measures, per unit of rho and to lowest order, how far the shape of the triangle of a neighbour moves from the shape curve of the orbit; the cap 1.41 / E_perp is the same for both forms, and its constant 1.41 was tuned in round 3 on 24 elliptic Lagrange orbits. Both base radii and the cap are empirical; no mechanism is claimed (protocol 3.2). The text that defines both forms is `experiments/132_round4_rule/RULE_TEXT_ROUND4.md`.
- **The rule.** For each form, with P its radius: "At least half of a cloud of neighbours at distance rho from the orbit is regular over 2,000 periods exactly when the orbit is linearly stable, in scope, and rho <= P." A linearly unstable orbit gets "not regular" at every distance (protocol 3.4).
- **rho_50; censored; code.** rho_50 is the measured radius: the lowest distance at which the share falls through 1/2, interpolated between two rungs. It is censored when it lies outside the ladder; its code is 0 inside the ladder, -1 when censored below, +1 when censored above.
- **x; dex; decade.** x = log10(rho_50 / predicted radius). The unit of a difference of two base-10 logarithms is the dex; 0.25 dex is a factor 1.78. A decade is a factor 10.
- **Near pair; right.** A near pair is an (orbit, rung) pair with the rung within half a decade of the rho_50 of the orbit. A rule is right on a near pair when "rung at most the predicted radius" and "share at least 1/2" are both true or both false.
- **Deciding orbits; scored.** The deciding orbits of a set are its selected in-scope orbits (for N2: those that are not hierarchical members). A deciding orbit is scored when every one of its planned neighbours has a result.
- **Hierarchical member of N2.** A member in which the two light bodies are the close pair and stay nearer to each other than the heavy body is to their centre of mass over the whole period, by a geometric rule fixed in advance (protocol 6.5). Such members were measured and enter no verdict.
- **The five evaluations.** Each bar that reads a predicted radius is evaluated five times: (1) with the sealed radii of the rule library; (2) with the sealed radii of a second program, written by another agent from the rule text alone; (3) and (4) with the library radii times 0.9889 and times 1.0111; (5) with the library radii of a second cloud of directions. A bar is met when all five meet it, not met when none does, and otherwise "not decided" (protocol 7.1).
- **Flags.** Marks on a measured orbit that leave it in every statistic: "tail" (a share above 0.1 at the top rung); "re-crossing" (a share of at least 1/2 again above the rung pair at which the share falls through 1/2); "large displacement", per form (the median level shift of the draws at the rung nearest the predicted radius is above 0.05, where the level shift is the correction, divided by rho, that moves a drawn displacement onto the energy and angular momentum of the orbit); "ill-conditioned", per form; "second code beyond T_text" (the two sealed predictions differ by more than the registered tolerance T_text of 1e-4).
- **Bar; word; class; pattern; mark.** A bar is a threshold fixed before the test. The word of a form on N2 or N3 is the entry of a fixed table, from "not met" through three words that begin "size only" to "size and order" and "met in full" (protocol 9.1). A pattern is the fixed sentence about the families that played no part. The mark for transfer is the registered condition under which the campaign names a form as its rule.
- **T1, T2, T3, W, C, the control check.** T1 is the size bar: abs(median x) at most 0.25. T2 is the order bar: the share of near pairs on which the form is right, minus that of the best single radius of the set (C0, refitted on the test sample itself), at least +0.03; it is read only when the 16 % to 84 % range of log10 rho_50 (the spread) is at least 0.5 decades. T3 compares the form with the better of two fits of the measured radii of the set on the family's labels (rule Q, a least-squares polynomial; rule N, the mean of the 6 nearest orbits in the labels), each made without the scored orbit: "ahead" from +0.06, "behind" to -0.06, "level" between. W reads the linearly unstable orbits: at most a tenth of their (orbit, rung) pairs may have at least half of the neighbours regular over 2,000 periods. C, on U4, is the share of near pairs right of form V minus that of form R, at least +0.03. The control check on K is abs(median x) at most 0.20 (protocol 8).
- **Registered.** A rule, a number or a sentence is registered when it stands in a file whose SHA-256 (a checksum: a fingerprint of the content of a file) was entered in `LOGBOOK.md` before the event that it is meant to precede. The registration is internal to the campaign; no outside registry is involved.
- **Lock; pilot; gate; freeze; manifest; seal; anchor.** The lock is the file `PREPILOT_LOCK_ROUND4.md`, registered before any pilot neighbour was run. A pilot is a measurement of neighbours, before the freeze and with no predicted radius computed, on orbits that belong to no test list. The gate is a set of five criteria on the pilot outcomes of two orbits of the family of set N1, fixed in the lock, which decided whether set N1 is run. The freeze is the moment at which the checksum of `ROUND4_FREEZE_MANIFEST.txt`, the list of every file that the test reads with its SHA-256, was entered in the logbook. A seal is the checksum that fixes the predictions of a set before any of its neighbours is run; the anchor is the file that holds all seals.
- **Not seen; blind.** A family is not seen when no neighbour of a test orbit was run, no candidate radius was computed and no prediction was compared with an outcome before the freeze. It does not mean that no outcome of the family was known: pilot neighbours of other orbits of the families of N2 and N3 were measured before the freeze (section 3). Blind means computed without any candidate radius.
- **Development orbits; sets A, D, C2, L, H, U.** Development orbits are the orbits measured in rounds 1 to 3, the six test sets of round 3 included. Sets L, H and U of round 3 are elliptic Lagrange solutions, retrograde hierarchical orbits and prograde hierarchical orbits.
- **CPU hour.** One hour of computing time of one processor core.

## 3. How the test was protected, and how it was checked

All times are GMT. The record of every step is `LOGBOOK.md`, entries 24 to 44.

### 3.1 The lock, registered before any pilot neighbour run

On 27 December 2026 at 19:29 the coordinator registered the pre-pilot lock `PREPILOT_LOCK_ROUND4.md` (SHA-256 `dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5`; 136 files covered by its checksum list `PREPILOT_LOCK_ROUND4.sha256`; entry 29). At that time no neighbour of an orbit of a round-4 list had been integrated, and no candidate or predicted radius had been computed on any orbit of a round-4 list (entry 29). For the seen families of the controls K and U4, neighbours and radii of round-3 orbits existed, and predicted radii of stand-in orbits of the family of K (section 8, limit 15). The lock fixed both forms (by the rule text and the rule library), the sets with their lists, quotas and selection rule, every bar value, the five evaluations, the word table, the seven patterns, the mark, the fixed sentences, the gate, the ladder rule, the cost rule and the horizon part. Five earlier builds of the lock were not registered (entries 26 to 28). No bar value moved after the lock (protocol section 8).

### 3.2 The gate and its registered consequence

The lock fixed five criteria on the pilot outcomes of two orbits of the family of set N1, and their consequence, before any pilot neighbour was run: if a criterion fails, the set is not run, protocol and report say so with the criterion and its numbers, nothing is said about its family, and no part of the label, of the scope or of a bar changes (lock section 8.3). One criterion failed (entry 30; section 6). Set N1 was not run. A form could then reach the mark for transfer on N2 alone; the protocol says, in the words of entry 33, decision 14, that the mark then rests on two readings (T1 and T2 on N2) and not on four, so that it is easier to reach by sampling alone than the mark the lock was written for.

### 3.3 The pilots

Under the lock, neighbours were measured on pilot orbits of the families of N2 and N3 (20 and 18 orbits, which belong to no test list), with no candidate or predicted radius computed (entry 31; section 6). By the registered ladder rule the pilot radii of 16 orbits per family set the test ladders of N2 (11 rungs) and N3 (14 rungs). The registered cost projection was 80.1 CPU hours against a ceiling of 240; no cut of the registered order of cuts was applied. Controls K and U4 had no pilot; their ladders come from round 3.

### 3.4 What was decided between the pilots and the freeze, and what was known then

Between the pilots and the freeze the coordinator took 19 decisions (entry 33, 27 December, 22:17), 18 (entry 34, 28 December, 00:21) and 11 (entry 35, 01:03). The 19 fix readings where the lock is silent or is departed from; entry 33 states the rule that it followed: where the lock is silent, the reading under which a favourable statement is harder to reach. The 18 close points on which the sources differed or were silent when the protocol was built. The 11 concern the procedure of the freeze and of the run and the lines of the manifest. By entries 33 and 34, none of the 19 and of the 18 changes a bar value, a set, a quota, a ladder, a predicted radius or a fixed sentence of the lock. The protocol says of the 19 that some of the readings they fix can change a word, the selection or which orbits are scored, each in a case that `ROUND4_FREEZE_NOTES.md` names, and that the knowledge of the measured pilot radii is for the reader to weigh (protocol sections 1 and 14). `ROUND4_FREEZE_NOTES.md` lists every difference between the lock and the frozen test with its reason.

What was known when these decisions were taken (protocol section 14):

- *The measured radii of 32 pilot orbits* of the families of N2 and N3 (16 each), the count of the gate criterion that failed, and the costs. The coordinator and the agents named in protocol section 14 had read them.
- *The label files of the test orbits:* the orbits themselves with their masses, periods, stability angles, Krein signs and scope flags, computed before the freeze to size the lists. They hold no neighbour outcome and no radius of any kind. At least 16 agents read them. The selection of the test orbits was therefore not blind in its length or in its membership (protocol 6.4).
- *No predicted and no candidate radius of a round-4 orbit.* An audit by an agent that wrote nothing else found none in the campaign folder, in 12 GB of scratch folders, in the transcripts of the coordinator and of 52 agents, or in the task outputs (entry 33; `notes/20_round4_audit_seen.md`). Its stated limits: it cannot see what an agent kept in mind and did not write, a number printed with fewer than 10 significant digits and without an orbit id, or files written and removed.

Three things were done with pilot outcomes known, each named in the protocol: the test ladders of N2 and N3 were set by the registered ladder rule; one reading with no verdict (a label rule, section 4) was fitted on the 32 pilot radii, with its labels and procedure fixed beforehand by a rule that reads no pilot radius; and the test pipeline, which the lock does not cover, was repaired after three adversarial reviews (31 findings; an independent check of the repair found no change of a bar, a word rule, a selection or a statistic; entry 33).

### 3.5 The freeze

On 28 December at 01:23:04 the coordinator wrote `ROUND4_FREEZE_MANIFEST.txt`: 375 checksum lines, among them the protocol, the freeze notes, the lock, the rule text, the rule library, the second code, the five test lists and their label files, the config and every module of the pipeline, the simulation outputs and every pilot file (entry 36). Immediately before, the three test files of the pipeline were run on the final files (83, 102 and 7 tests passed). Two agents that wrote none of the listed files made the pre-freeze check (375 of 375 lines OK; checks (a) to (g) of protocol 13.1 all hold; no blocker and no major point). The checksum of the manifest was entered in the logbook at 01:42 in its registering line (entry 36); it begins `7e341e61272e`. By the procedure of entry 33, decision 16, the checksums of the manifest, of the seals and of the anchor are written in full only in their registering lines of the logbook, and this report gives their first 12 digits. `LOGBOOK.md` itself is not on the manifest.

### 3.6 Seals and anchor, entered before any neighbour run

Stage 1 of every set ran from 01:43:07 to 01:58:33: the selection of the orbits, the predictions of both forms by the rule library and by the second code, and the seal of each set (entry 38). The second code gave a radius for every selected linearly stable orbit; no orbit lay beyond the tolerance T_text of 1e-4 (largest relative difference to the library 3.1e-12 on K, 1.6e-13 on U4, 3.6e-11 on N2 and 6.0e-11 on N3; analysis files, `counts/second_code`). The four seals and the checksum of the anchor file were entered in the logbook at 01:59, in their registering lines (entry 38): K `eb025852e682`, U4 `1fa0e12b1c64`, N2 `c0e9c5b35d2c`, N3 `2b25788208bd`, anchor `d864abd7162c`. The neighbour runs were started at 01:59:22. The pipeline refuses every stage from the neighbour runs on unless the seal of the set and the checksum of the anchor stand in the logbook; beyond that guard, the order of the logbook entry and the first neighbour run rests on the coordinator's record. The coordinator states that of `predictions.csv` only the label columns were looked at before the seals were logged, and that no predicted radius was read (entry 38).

### 3.7 The run: one start per stage, the manifest checked before every start, no deviation

Before every start the manifest was checked against its files with `shasum -a 256 -c`, and the output was kept: 51 checks, each with 375 of 375 lines OK (entry 42; counted again for this report from `results/137_round4_test/manifest_checks/manifest_checks.txt`: 51 checks and 19,125 lines "OK", which is 51 times 375, and no line with another result). Every stage of every set was started once and ended with exit code 0; no start was ended from outside; no job failed or was lost; the coordinator records that no deviation occurred (entries 38, 39, 41 and 42).

| Step | Time on 28 December 2026 | What ran |
|---|---|---|
| 0 | 01:43:00 | the state of every set is read; nothing is computed |
| 1 | 01:43:07 to 01:58:51 | selection, predictions by library and second code, seals, anchor |
| 2 | 01:59:22 to 05:05:57 | main neighbour runs of 2,000 periods, re-check at another tolerance, tables; then the horizon plans and the second decision point of the cost rule (projection 66.0 CPU hours against the ceiling of 240; no cut) |
| 2, long runs | 05:06:30 to 08:05:14 | the long runs of N2 and N3 to 32,000 periods, their re-check, the horizon tables |
| 3 | 08:05:50 and 08:06:04 | the analysis of every set; the conclusion |

The record files of the neighbour runs hold 131,184 main and re-check records and 8,712 long and long re-check records (entry 42). The checksums of the eight record files of the main runs and re-checks were entered in the logbook after the last of those stages had ended and before the first long run (entry 39, written 05:06); those of the four record files of the long runs after the last long stage had ended and before step 3 (entry 41, written 08:05). Each equals its line of `chain.jsonl`, which the pipeline wrote when the stage ended. The checksums of the cost file and of the two horizon plans were entered before the first long run (entry 39). Before anything else of an analysis file was read, its check of rho_50 against the table of the stages was read: consistent for all four sets, with a largest relative difference of 0 (entry 42).

### 3.8 The independent recomputation: two passes, each fixed by checksum before the analysis existed, and two parts made late, after the result was known

The verdicts of the scripts are not final before an independent recomputation (protocol 13.5), which has four parts, (a) to (d). Parts (a) and (b) were made in two passes by two AI agents that wrote neither the pipeline nor the analysis. Parts (c) and (d) were made late, after the result was known, and are described after the two passes. The programs of the two passes were built and tried on development records and made-up tables only, and their checksums were entered in the logbook before step 3 of the test, that is, before any analysis file existed (entry 40): `recompute.py` `18fc9f33fb8c58eb3094873b728cd5b4002fff33c7e967f5b23eab08a504c2e4`, `rc_compare.py` `70c56e25962498d19ba51170e10e1c5c2094b7e3ecf3762c114c2774ee2a3ad6`, `raw_pass.py` `555639f6f6de1d7b3ab7b4b8a1dfbe85b95438dd958d1bf5422d7047c03358b4`.

**The two passes are two halves by two agents. They are not two full recomputations** (entry 40; entry 42). The raw-record pass goes from the records of the neighbour runs to the stage tables and stops there; the first pass starts from the stage tables and goes to the words. Each number on the way from a record to a word was therefore formed a second time by one agent, not by two.

| | The raw-record pass (`raw_pass.py`) | The first pass (`recompute.py`, `rc_compare.py`) |
|---|---|---|
| Starts from | every record line of the neighbour runs, the re-checks and the long runs | the stage tables: shares per rung, the orbit table, the sealed predictions and selection, the horizon tables |
| Forms again | the label of every record (with the frozen `label_v2.py`, imported), the shares, the completeness of every orbit, rho_50 with its code and two flags, the re-check counts, the long runs against the horizon tables; the checksums of chain, seals, anchor, manifest lines and logbook | rho_50 from the shares, x, the five evaluations, every bar, the uninformative conditions, the words and classes, the patterns, the mark, the combination, bars W and C, the control check, and the horizon part H1 to H4, with code written from the text of the protocol |
| Does not touch | any predicted radius, any analysis file | any record of a neighbour |
| Result on the test (entry 42) | exit code 0: 152,393 cells of shares, counts and completeness, 2,144 of rho_50, codes and flags (824 radii, every one equal to the last digit), 504 of the re-check, 100,832 of the long runs and 173 checksum checks: 0 differ, nothing out of place | 72 checksum checks, 0 failed; 894 numbers, 1,299 counts and 611 words compared with the analysis files and the conclusion: 0, 0 and 0 differ |
| Report | `results/141_round4_recompute/raw_pass/test_run/RAW_PASS_REPORT.md` | `results/141_round4_recompute/test_run/comparison.md` |

**What the recomputation does not cover.**

- *No neighbour was integrated again* beyond the registered re-checks at another tolerance, and no draw of the sampler was repeated. The raw-record pass imports the frozen label program and does not write the label a second time; its checker wrote the four label conditions without that program and compared them on the development rehearsal record only (17,207 numbers agree; entry 40).
- *Readings with no verdict that rest on resampling or on strata* were not formed a second time: the intervals from resampled orbits and cells, the shuffled forms, the strata, the stratum of the cap, rho_p, the bars without the flagged orbits and the division of N2 by turning number. The comparison report lists 440 (K), 485 (U4), 646 (N2) and 514 (N3) entries of the analysis files and 14 of the conclusion that were not compared. The interval of H2, which chooses a word, was formed again and agrees.
- *The sentences.* Of the fixed sentences the first pass forms the sentences of patterns F and G, the combination sentence and the sentence printed after it, and compares them letter for letter; the set sentences and the sentences of W, C, K and of the horizon part were not formed a second time. Their numbers and words were compared as numbers and words.
- *Parts (c) and (d) of protocol 13.5 were run by neither pass* (`experiments/141_round4_recompute/README.md`, section 2). They were made late, after the result was known, and are described below. What they leave uncovered (entry 44; `PARTS_C_D_REPORT.md`, section 7): the second code's radii with its own directions come from one cloud of directions with one seed; part (d) uses the arithmetic of the first pass, so an error shared by the first pass and the pipeline would not show there (the first pass was checked against the text of the protocol with 186 hand answers; below); bar W, the horizon part and the sentences were not formed again in those parts.
- *Not recomputed by anyone:* the selection walk; the whole number m of the primitive orbit, the twist matrix, the twist status and the labeller's verdict on linear stability; scope conditions 1 and 2. Scope condition 3 was formed again only with the K and m that are handed to the second code, not with the K and m of each of the three calculations of round 3 (entry 44; `PARTS_C_D_REPORT.md`, sections 4.2 and 7). Both prediction codes share the integrator package and the preparation rows (protocol 7.3).

**Disclosures of the builders of the two passes** (entry 40; `README.md` and `RAW_PASS_README.md` of `experiments/141_round4_recompute/`).

- *First pass.* A first version was fixed by checksum before its builder opened any analysis file or analysis module of the pipeline. Before that, the builder had seen the verdict words of the pipeline for one development set and for three made-up cases, and no analysis file. Seven changes were made after the first version: two were faults of the first version and five are readings where the text of the protocol did not determine a computation. Three places of the first version are character-identical to lines of the pipeline (key names and tables that both took from the interface file and the lock). Two rules of the final version (the cut lines, and the side of T1) follow pipeline code that was read after the first version was fixed, and count as a consistency check, not as a second reading. An independent check of the first pass found no place where it departs from the text of the protocol in a bar, a word, a pattern, the mark or the combination (186 checks with hand answers, all equal). One agent built this pass, where protocol 13.5 asks for two agents blind to each other.
- *Raw-record pass.* Its builder did not read the first pass; a first version was fixed before the builder opened the table code of the pipeline. The builder ran `shasum -c` of the manifest once, which hashes pilot and family files that it had been told not to open (no content was shown), and `shasum -c` of the checksum list of the first pass. An independent check found no blocker and no major point; every one of 21 planted faults was reported.
- *Shared by both and by the pipeline:* the text of the protocol and one kind of author (AI agents of one kind), so a shared misreading of the text would not show as a difference.

**Differences between pipeline and protocol text that the recomputation found,** recorded in the logbook before any result existed (entry 40). None can change a word or a printed sentence on tables that the file formats allow, and none arose in the test: (a) the pipeline stores the factor of T1 only where a side is defined; (b) a radius cell of 0 or infinity on a deciding orbit would be scored otherwise than protocol 8.7 says (the first pass found no such cell in the test; entry 42); (c) the pipeline reads the counts of orbits on which both codes give a radius on form R; (d) the flag "same radius" is read on the deciding scored orbits where the protocol says every deciding orbit; and the horizon table counts a neighbour whose label cannot be formed as differing, where protocol 10.2 leaves it out (the raw-record pass found no neighbour without a label in the test).

**After both passes** the coordinator checked by hand that the horizon list of N2 and of N3 is the earliest 24 deciding orbits in selection order, and that the three columns of each horizon table that are copied from the predictions equal them as text (72 of 72 cells per set). After the run the round-4 manifest gave 375 of 375 OK, the lock list 136 of 136 and the round-3 manifest 93 of 93 (entry 42). With both passes in agreement the coordinator recorded the conclusion of the scripts as final, with the limit that the two passes are two halves. Entry 43 withdraws that statement as said too early.

**Parts (c) and (d) of protocol 13.5, made late, after the result was known** (entries 43 and 44). The protocol says that a conclusion is final only after the step of the recomputation, and that step has four parts. When the coordinator recorded the conclusion as final (entry 42), parts (c) and (d) had been run by neither pass: (c) the two sealed prediction files against each other, with the tolerance T_text, and the second code with its own cloud of directions and its own linear stability quantities on every selected orbit, with the tolerance T_own of 1.11 % (config value 0.0111); (d) every bar again with those radii. Stage `seal` had compared the two sealed files inside the pipeline (section 3.6); that is not the independent comparison that the protocol asks for. Entry 43 records the omission as a departure from protocol 13.5, found after the result was known. The two parts were then carried out on 28 December 2026 from 09:11 to 10:52 GMT by three further AI agents: one built the script, one checked it, and one changed it after the check and ran it on the test. The coordinator records that these parts were carried out by an agent that wrote neither the pipeline nor the two passes (entry 43). Everything in this paragraph and in the four points below was done after the result of round 4 was known.

- *The script.* `experiments/141_round4_recompute/parts_c_d.py` was written from the text of the protocol and tried on the development rehearsal record only. The sealed file `second_code.csv` of every set already holds the second code's radii with its own directions (the second code has no option to leave that cloud out, and no module of the pipeline reads those columns), so part (c) needed no new prediction run: those radii had been sealed with the predictions before any neighbour of a test orbit was run (section 3.6), and the comparison and the second reading of the bars are what was made late. Part (d) forms every bar with the functions of the first pass (`recompute.py`, unchanged, loaded as a module) after the radii are replaced in memory, under two readings: the own-direction radii alone, and the own-direction radii in the place of evaluation 2. An independent check, made before the script touched the test, had one major finding, which held: the script formed nothing of the second code for the linearly unstable selected orbits, where protocol 13.5 (c) says "on every selected orbit". The agent that was to run the script then changed it once, from the checked version 3 to version 4 (`experiments/141_round4_recompute/PARTS_C_D_README.md`, section 12). For the major finding, the largest eigenvalue modulus of the second code's own return map is now set beside the stored multiplier for each linearly unstable orbit. For minor findings of the check, five smaller changes were made: a count in the summary table, an exit code of its own for an error of the script, K left empty where its calculation ends with an error, the words printed with a finding on bar T3, and the printed status label. No tolerance is registered for the difference of the multipliers; three cases that count as a finding were fixed before the run. On the development rehearsal record version 4 gave every number that version 3 had given. The checksum of the changed script was written to a file at 10:38:42 GMT, before the script was run on the test data (`results/141_round4_recompute/parts_c_d/SCRIPT_SHA256_BEFORE_THE_TEST_RUN.txt`; the checksum is in section 10.5). By then the agent that changed and ran the script had read the first part of entry 43 and so knew the headline result: that the campaign names no rule, the median x of +0.264 against the bar of 0.25, the four differences V minus R, and that stage `seal` had found no orbit beyond T_text. It had opened no file of the test run and no output of the first pass (both are stated in that checksum file and in the return of the agent, entry "parts-cd-run" of `results/141_round4_recompute/returns_wf_1b6d0522-995_parts_c_d.json`). The lines added by the change were read by no second agent. Which of the two readings of part (d) counts for protocol 13.5 was not fixed in the logbook before the run; the script lists both, and both lists are empty.
- *The runs.* Two runs on the test, at 10:38:46 GMT and from 10:38:57 to 10:47:30 GMT. In the second, the second code was run again on the sealed inputs and gave the bytes of the sealed `second_code.csv` on all four sets. Both runs: exit code 0, no finding, no note, 19 checksum checks with none failed. The report of the first run is `results/141_round4_recompute/parts_c_d/test_run/PARTS_C_D_REPORT.md`.
- *Part (c).* Of the 244 selected orbits (K 40, U4 40, N2 84, N3 80), 204 have a prediction and 40 are linearly unstable. Both codes give a radius on 204 of 204, and these counts equal what stage `seal` recorded.

  | Set | Orbits compared | Status differs | Beyond T_text (1e-4), directions of the text; largest difference | Beyond T_own (1.11 %), own directions; largest difference |
  |---|---|---|---|---|
  | K | 32 | 0 | 0; 3.1e-12 | 0; 0.21 % |
  | U4 | 32 | 0 | 0; 1.6e-13 | 0; 0.10 % |
  | N2 | 76 (64 deciding, 12 hierarchical) | 0 | 0; 3.6e-11 | 0; 0.17 % |
  | N3 | 64 | 0 | 0; 6.0e-11 | 0; 0.27 % |

  Linear stability quantities: the second code is handed 17 values per orbit (the two stability angles, the two signs, the four entries of the twist matrix, the action unit, K, the two whole numbers m, the period, the rotation and the three masses); these 3,468 handed cells equal the columns of `predictions.csv`. They are inputs of the second code and not quantities that it forms. Of what the second code forms itself from its own return map, no sign, no K, no "on a line" count and no scope flag differs from the stored one (`PARTS_C_D_REPORT.md`, section 4.2). For the 40 linearly unstable orbits the second code's own multiplier differs from the stored one by at most 4.5e-10 in relative terms, and no orbit changes its bin of the sentence of bar W.
- *Part (d).* 13 bars are read for a verdict (K 2, U4 1, N2 4, N3 6). With the second code's own-direction radii each of the 13 had the outcome that all five registered evaluations had given it (the report of these parts calls this "on the registered side"), and no word, pattern, mark or combination changed under either of the two readings. Every own-direction statistic lies inside the range of the five registered evaluations; the largest shift against evaluation 1 is 0.0005, on T1 of form R on N2 (+0.2633 against +0.2638; bar 0.25; not met). The list of bars on the other side, which protocol 13.5 would make deviations, is empty.

**Standing of the result** (entry 44). With parts (a) to (d) made, the coordinator records the verdicts of the scripts as the result of round 4: on N2 both forms "not met"; on N3 both "size only: order tested and missed"; pattern F for both forms; the mark for transfer reached by neither; the campaign names no rule. That parts (c) and (d) were made after the conclusion had been called final, and after the result was known, stays a recorded departure from the registered order; their outcome does not undo it. Each half of part (b) was built by one agent where the protocol asks for two agents blind to each other (stated above). Protocol 13.6 lists what counts as a deviation, and a part of the recomputation that is made late is not on that list. The coordinator's "no deviation occurred" (entry 42) therefore speaks of the listed deviations only; the late step is a departure from protocol 13.5 and is reported as one.

## 4. Set by set

Sources of this section: per set S the analysis file `results/137_round4_test/test_run/<S>/analysis/r4_analysis_<S>.json` (and the `.md` beside it, which prints the same content), `selection.json` and `tables_meta.json` in the folder of the set, and entries 38 and 39. The tables per orbit are not printed here: `orbit_table.csv` (one row per measured orbit: measured radius, code, flags, counts), `share_curves.csv` (the share of every rung) and `predictions.csv` (the sealed predicted radii of both forms and the labels) are in the folder of each set, and section 10 gives their checksums.

**The selection in every set** is a walk through a list of candidates that a fixed random seed generated, in draw order, with quotas: an orbit is taken into a role (deciding; linearly unstable; for N2 also in scope and hierarchical) while that role is not full, and the walk stops at the earliest candidate at which every quota that is waited for is full (protocol 6.2). There is no filter on labels. The lock had counted, from the stored labels, where each walk would stop; stage 1 after the freeze decided with what it computed, and every walk stopped where the lock had counted it (entry 38).

**The measurement in every set:** 32 neighbours per rung, each run for 2,000 periods and labelled by label v2; every neighbour whose index is a multiple of 8 run again at integrator tolerance 1e-15 as a re-check, which changes no label and carries no bar. A table "measured against predicted radius" gives, per form, the median x of evaluation 1, the half width of x (half of its 16 % to 84 % range; the analysis files hold the half width and not the two percentile points) and the number of deciding orbits on which the cap was the predicted radius.

### 4.1 Set N2: co-orbital orbits of the quasi-satellite type (the one family run that played no part in building the rule)

**Selection.** List of 400 candidates; 199 walked; the walk stopped at candidate 199, as the lock had counted. Of the walked candidates 93 were in scope, 53 linearly stable with fewer than 20 turns of the slower rhythm ("short horizon"), 10 linearly stable and out of scope otherwise, 8 linearly unstable, 34 not built by the generator and 1 not closed to 1e-12. Selected: 84 orbits, of them 64 deciding, 12 in scope and hierarchical (taken when met, never waited for; the quota allowed up to 16) and 8 linearly unstable, all of which are hierarchical members. 17 further in-scope orbits were met after the deciding quota was full and were not taken. Stage 1 computed 9 candidates beyond the stop because of its fixed pool size; their rows enter nothing.

**Measurement.** Ladder of 11 rungs from 0.00178 to 0.562, set by the registered ladder rule from the pilot. 29,568 main runs and 3,696 re-check runs; 84 of 84 orbits complete; re-checked labels that change between regular and not regular: 0. Radius codes of the 84 orbits: 75 inside the ladder, 9 below it (the 8 linearly unstable orbits and 1 hierarchical member). Of the 64 deciding radii: 0 below, 64 inside, 0 above the ladder. Technical failures: 0. Near pairs: 255. Flags on the deciding orbits (tail, re-crossing, large displacement, ill-conditioned, second code beyond T_text, second cloud without a value): 0 each.

**Measured against predicted radius** (deciding scored orbits; evaluation 1):

| Form | Orbits | Median x | Half width of x (dex) | Near pairs right | Share of near pairs right | Orbits on which the cap was the predicted radius |
|---|---|---|---|---|---|---|
| R | 64 | +0.264 | 0.296 | 185 of 255 | 0.725 | 54 |
| V | 64 | +0.278 | 0.247 | 181 of 255 | 0.710 | 47 |

The measured radii themselves: 16 % and 84 % points of log10 rho_50 -1.449 and -1.105 (rho_50 of 0.0356 and 0.0786); spread 0.344 decades.

**Every bar in the five evaluations** (1: the sealed library radii; 2: the sealed radii of the second code; 3 and 4: the library radii times 0.9889 and 1.0111; 5: the second cloud).

| Bar | Form | 1 | 2 | 3 | 4 | 5 | Bar value | Reading |
|---|---|---|---|---|---|---|---|---|
| T1: median x | R | +0.264 | +0.264 | +0.269 | +0.259 | +0.264 | abs at most 0.25 | not met |
| T1: median x | V | +0.278 | +0.278 | +0.283 | +0.273 | +0.279 | abs at most 0.25 | not met |
| T2: share of near pairs right minus that of C0 | R | -0.129 | -0.129 | -0.129 | -0.129 | -0.129 | at least +0.03 | could not be tested (narrow set); the differences carry no verdict |
| T2: share of near pairs right minus that of C0 | V | -0.145 | -0.145 | -0.145 | -0.145 | -0.145 | at least +0.03 | could not be tested (narrow set); the differences carry no verdict |
| T3: share of near pairs right minus that of the opponent | R | -0.114 | -0.114 | -0.114 | -0.114 | -0.114 | band 0.06 | behind |
| T3: share of near pairs right minus that of the opponent | V | -0.129 | -0.129 | -0.129 | -0.129 | -0.129 | band 0.06 | behind |
| Half width of x divided by half width of log10 rho_50 (no verdict: the second form of T2 is not registered) | R | 1.72 | 1.72 | 1.72 | 1.72 | 1.72 | none | no verdict |
| Half width of x divided by half width of log10 rho_50 (no verdict: the second form of T2 is not registered) | V | 1.43 | 1.43 | 1.43 | 1.43 | 1.43 | none | no verdict |

- *T1.* Not met in all five evaluations, for both forms: the word of both forms is "not met" (class X). The side is "too strict" (the predicted radius is the smaller one); the factor at the median is 1.84 (form R) and 1.90 (form V); the bar of 0.25 dex allows 1.78.
- *T2.* "Could not be tested", for the reason "narrow set": the spread s of log10 rho_50 over the 64 radii inside the ladder is 0.344 decades, below the registered 0.5. By the protocol this is not a miss of the order bar (protocol 8.3); a word of a form that did not have the size stops at the size in any case. The best single radius C0 of the set, refitted on the test sample, is the cut 0.0750 and is right on 218 of 255 near pairs. The differences of the forms to it are printed with no verdict.
- *T3.* "Behind" in all five evaluations, for both forms; band 0.06. The opponent is rule N (the mean of the 6 nearest orbits in the labels; right on 214 near pairs), which had more near pairs right than rule Q (a least-squares polynomial with 12 coefficients; 210). T3 does not enter the word "not met".
- *The 5 % rule and the uninformative conditions.* Neither form lacked a finite radius on any orbit in any evaluation, and no prediction failed. None of the three conditions under which a set is uninformative holds: 64 deciding orbits were scored (the limit is 40), there was no technical failure, and no evaluation 1 of T1 was split between a low and a high median.
- *The clause of the cap.* The cap was the predicted radius on 54 (form R) and 47 (form V) of the 64 deciding orbits, more than half, so the registered clause is printed for both forms.
- *W.* Not testable, known in advance: in N2 only linearly unstable orbits that are not hierarchical count, and the walk met none. Printed with no verdict: of 88 (orbit, rung) pairs of the 8 linearly unstable hierarchical orbits, 14 had at least half of the neighbours regular over 2,000 periods.

**The registered sentence of the set,** in full:

> Set N2 (co-orbital orbits of the quasi-satellite type of one heavy and two light bodies in the 1:1 resonance; members in which the two light bodies stay nearer to each other than the heavy body is to their centre of mass were left out of the deciding orbits by a geometric rule fixed in advance, because the design counted that end of the family with the construction of set H at other masses; in a part of the members left out the two light bodies swing about each other and do not revolve): on 64 in-scope orbits measured after the freeze, over 2,000 periods. Form R, the round-3 form on the text-fixed cloud, did not have the registered size: median x +0.264; at the median the predicted radius was too strict by a factor 1.84 (bar: at most 1.78). On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family. Form V, the form changed in hindsight on the outcomes of round 3, did not have the registered size: median x +0.278; at the median the predicted radius was too strict by a factor 1.90 (bar: at most 1.78). On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family.

Printed after it by the frozen analysis (texts of the pipeline that the lock names without fixing their words; they decide nothing):

> Of the 156 linearly stable candidates examined, 63 were out of scope; the rule makes no statement about them.
>
> Of the 64 deciding radii, 0 lay outside the ladder (0 below, 0 above).
>
> Flags, which leave the orbit in every statistic: tail 0; re-crossing 0; large displacement 0 (form R) and 0 (form V); ill-conditioned 0 (form R) and 0 (form V); second code beyond T_text 0; seed-2 cloud without a value 0.
>
> The 12 in-scope hierarchical members measured enter no verdict: the median x of form R on them was +0.250 and that of form V +0.254 (11 radii inside the ladder).

**Readings with no verdict** (each printed by the frozen analysis with the bars of T1 to T3 beside it; none decides a bar, a word or a sentence; evaluation 1).

| Radius | Median x | Half width of x | Near pairs right | Share | Difference to C0 | Difference to the opponent of T3 |
|---|---|---|---|---|---|---|
| Form R (for comparison; its bars are above) | +0.264 | 0.296 | 185 of 255 | 0.725 | -0.129 | -0.114 |
| Form V (for comparison; its bars are above) | +0.278 | 0.247 | 181 of 255 | 0.710 | -0.145 | -0.129 |
| rho_S2, the closed form of rounds 1 and 2: no verdict | -0.137 | 0.136 | 210 of 255 | 0.824 | -0.031 | -0.016 |
| One radius fitted on all development families (0.1539): no verdict | -0.419 | 0.172 | 168 of 255 | 0.659 | -0.196 | -0.180 |
| Label rule fitted on the 16 pilot orbits of the family: no verdict | +0.025 | 0.178 | 216 of 255 | 0.847 | -0.008 | +0.008 |

C0, the best single radius of the set, refitted on the test sample itself, is right on 218 of 255 near pairs (share 0.855). The opponent of T3 is right on 214 (share 0.839). The rank correlation rho_p between what rule Q leaves of the measured radius and what it leaves of the predicted radius, which has no bar: 0.527 (form R) and 0.649 (form V).

- *rho_S2* is the closed form of rounds 1 and 2. *One radius* is a single radius, 0.1539, fitted on all 855 in-scope development orbits before the freeze. *The label rule fitted on pilot orbits* is linear in three labels of the family and was fitted once on the 16 pilot radii of the family before the freeze (section 3.4). All three: no verdict.
- *The two forms against each other,* no verdict: share of near pairs right of form V minus that of form R -0.016; 95 % interval from resampled orbits -0.043 to +0.012.
- *The hierarchical members apart,* no verdict: 12 in-scope hierarchical members were measured; 11 of their radii lie inside the ladder and 1 below it; on those inside, the median x was +0.250 for form R and +0.254 for form V.

*Intervals* (95 % percentile intervals from 10,000 resamples of orbits, and of cells of neighbouring orbits; they are reported and decide nothing; not formed again by the recomputation):

| Resamples | Form | Median x | Share of near pairs right | Difference to C0 | Difference to the opponent |
|---|---|---|---|---|---|
| orbits resampled | R | +0.188 to +0.321 | 0.680 to 0.773 | -0.207 to -0.055 | -0.184 to -0.051 |
| orbits resampled | V | +0.222 to +0.342 | 0.664 to 0.754 | -0.223 to -0.071 | -0.199 to -0.067 |
| cells resampled (16 cells in m_in, eps_in) | R | +0.185 to +0.351 | 0.672 to 0.776 | -0.217 to -0.051 | -0.212 to -0.043 |
| cells resampled (16 cells in m_in, eps_in) | V | +0.208 to +0.357 | 0.651 to 0.769 | -0.234 to -0.063 | -0.230 to -0.055 |

With orbits resampled: form V minus form R -0.043 to +0.012; spread s 0.250 to 0.511 decades. With cells resampled (16 cells in m_in, eps_in): form V minus form R -0.047 to +0.012; spread s 0.246 to 0.484 decades.

*Strata* (written in stage 1; reported, never deciding; not formed again by the recomputation). The stratum "the cap is the smaller radius" is printed first, then the strata of the labels.

The stratum of the cap (no verdict; the best single radius is refitted on the orbits of each row; a row whose spread is below 0.5 decades is a narrow set, on which no order bar is registered):

| Form | Orbits | Number | Median x | Near pairs right | Difference to the best single radius of those orbits | Spread s (decades) |
|---|---|---|---|---|---|---|
| R | orbits on which the cap is the smaller radius | 54 | +0.295 | 152 of 216 | -0.199 | 0.27 |
| R | the other orbits | 10 | -0.113 | 33 of 39 | +0.128 | 0.55 |
| R | all orbits, with the base radius in the place of the form (the cap left out) | 64 | -0.200 | 195 of 255 | -0.090 | (that of the set) |
| V | orbits on which the cap is the smaller radius | 47 | +0.342 | 126 of 188 | -0.250 | 0.25 |
| V | the other orbits | 17 | +0.046 | 55 of 67 | +0.000 | 0.54 |
| V | all orbits, with the base radius in the place of the form (the cap left out) | 64 | +0.022 | 226 of 255 | +0.031 | (that of the set) |

These rows are printed because the frozen analysis prints them. They are readings made on the test orbits after the measurement, several to a form, and a radius picked among them would be chosen on these orbits. They are not a test of a radius without the cap: no such radius was registered as a form, no bar was read on it, and no word follows from them. On N2 the set is narrow (spread 0.344 decades, below 0.5), so no order bar is read for any radius on this set, and the difference of +0.031 in the last row carries no reading of the order bar.

| Stratum | Level | Orbits | Median x, form R | Median x, form V | Share of near pairs right, form R | Form V |
|---|---|---|---|---|---|---|
| sign of eps_in | negative | 37 | +0.258 | +0.270 | 0.728 | 0.707 |
| sign of eps_in | positive | 27 | +0.288 | +0.288 | 0.722 | 0.713 |
| abs(eps_in) | below 0.40 | 32 | +0.330 | +0.330 | 0.701 | 0.685 |
| abs(eps_in) | from 0.40 | 32 | +0.220 | +0.232 | 0.750 | 0.734 |
| which pair is closest (bodies 1 and 2 are the light bodies, body 3 the heavy body) | 12 | 14 | +0.002 | +0.217 | 0.786 | 0.714 |
| which pair is closest (bodies 1 and 2 are the light bodies, body 3 the heavy body) | 13 | 17 | +0.290 | +0.290 | 0.721 | 0.706 |
| which pair is closest (bodies 1 and 2 are the light bodies, body 3 the heavy body) | 23 | 33 | +0.286 | +0.286 | 0.702 | 0.710 |
| turns of the slower rhythm in 2,000 periods | 20 to 40 | 33 | +0.301 | +0.301 | 0.659 | 0.674 |
| turns of the slower rhythm in 2,000 periods | more than 40 | 31 | +0.059 | +0.201 | 0.797 | 0.748 |
| Krein signs | equal | 64 | +0.264 | +0.278 | 0.725 | 0.710 |
| a sign-definite line carries the level of rho_geo (1) or not (0) | 0 | 61 | +0.286 | +0.288 | 0.716 | 0.700 |
| a sign-definite line carries the level of rho_geo (1) or not (0) | 1 | 3 | -0.032 | -0.074 | 0.917 | 0.917 |
| large displacement, form R (1) or not (0) | 0 | 64 | +0.264 | +0.278 | 0.725 | 0.710 |
| large displacement, form V (1) or not (0) | 0 | 64 | +0.264 | +0.278 | 0.725 | 0.710 |

No verdict attaches to any row. A level with few orbits has a wide interval; the analysis file gives a 95 % interval of each median. The protocol registered one expectation for the strata, in hindsight from set U of round 3: where a sign-definite line carries the level, the median x of form R is positive and larger than on the other orbits of the set. By the protocol the medians are printed with no word of agreement (protocol 6.8).

*Each form with its radii shuffled among the orbits* (2,000 shuffles per form; the level of the radii is kept and their assignment to orbits is destroyed; no verdict): form R: T1 met in evaluation 1 in 0.0965 of the shuffles; mean difference to C0 -0.169 (95 % of the shuffles from -0.192 to -0.145); share of shuffles with a difference of at least +0.03: 0.0000; form V: T1 met in evaluation 1 in 0.0020 of the shuffles; mean difference to C0 -0.196 (95 % of the shuffles from -0.220 to -0.173); share of shuffles with a difference of at least +0.03: 0.0000.

### 4.2 Set N3: resonant orbits (an extrapolation within the construction of set U of round 3)

Set N3 enters no pattern, no mark and no statement about families that played no part. Its words say what the forms did on an extrapolation within the construction of set U, the set on which the sign rule of form V was found.

**Selection.** List of 1,500 candidates, in which draw i has the resonance number i modulo 3 of (2:1, 3:1, 3:2); 304 walked; the walk stopped at candidate 304, as the lock had counted. Of the walked candidates 64 were in scope, 24 short horizon, 3 linearly stable and out of scope otherwise, 138 linearly unstable (of them 122 not taken, the quota being full), 74 not built and 1 not closed. Selected: 80 orbits, of them 64 deciding and 16 linearly unstable.

**Measurement.** Ladder of 14 rungs from 0.000316 to 0.562, set by the registered ladder rule from the pilot. 35,840 main runs and 4,480 re-check runs; 80 of 80 orbits complete; re-checked labels that change between regular and not regular: 1 of 4,480. Radius codes of the 80 orbits: 64 inside the ladder, 16 below it (the linearly unstable orbits). Of the 64 deciding radii: 0 below, 64 inside, 0 above. Technical failures: 0. Near pairs: 256. Flags on the deciding orbits, which leave the orbit in every statistic: tail 18; re-crossing 1; large displacement 13 (form R) and 16 (form V); ill-conditioned 0 and 0; second code beyond T_text 0; second cloud without a value 0.

**Measured against predicted radius** (deciding scored orbits; evaluation 1):

| Form | Orbits | Median x | Half width of x (dex) | Near pairs right | Share of near pairs right | Orbits on which the cap was the predicted radius |
|---|---|---|---|---|---|---|
| R | 64 | +0.229 | 0.233 | 185 of 256 | 0.723 | 36 |
| V | 64 | +0.244 | 0.238 | 183 of 256 | 0.715 | 37 |

The measured radii themselves: 16 % and 84 % points of log10 rho_50 -1.821 and -1.192 (rho_50 of 0.0151 and 0.0643); spread 0.629 decades.

**Every bar in the five evaluations.**

| Bar | Form | 1 | 2 | 3 | 4 | 5 | Bar value | Reading |
|---|---|---|---|---|---|---|---|---|
| T1: median x | R | +0.229 | +0.229 | +0.234 | +0.224 | +0.229 | abs at most 0.25 | met |
| T1: median x | V | +0.244 | +0.244 | +0.249 | +0.239 | +0.244 | abs at most 0.25 | met |
| T2: share of near pairs right minus that of C0 | R | -0.062 | -0.062 | -0.062 | -0.066 | -0.062 | at least +0.03 | not met |
| T2: share of near pairs right minus that of C0 | V | -0.070 | -0.070 | -0.074 | -0.070 | -0.070 | at least +0.03 | not met |
| T3: share of near pairs right minus that of the opponent | R | -0.141 | -0.141 | -0.141 | -0.145 | -0.141 | band 0.06 | behind |
| T3: share of near pairs right minus that of the opponent | V | -0.148 | -0.148 | -0.152 | -0.148 | -0.148 | band 0.06 | behind |
| Half width of x divided by half width of log10 rho_50 (no verdict: the second form of T2 is not registered) | R | 0.74 | 0.74 | 0.74 | 0.74 | 0.74 | none | no verdict |
| Half width of x divided by half width of log10 rho_50 (no verdict: the second form of T2 is not registered) | V | 0.76 | 0.76 | 0.76 | 0.76 | 0.76 | none | no verdict |

- *T1.* Met in all five evaluations, for both forms. The side is "too strict" (the predicted radius is the smaller one); the stored factor at the median is 1.69 (form R) and 1.75 (form V), inside the 1.78 that the bar of 0.25 dex allows (analysis file, `forms/<X>/T1/factor`; the registered sentence of the set prints the median x and no factor).
- *T2.* Read, because the spread s is 0.629 decades, and not met in any evaluation, for both forms: the word of both forms is "size only: order tested and missed" (class O-). C0 is the cut 0.0421, right on 201 of 256 near pairs. The difference of evaluation 1 does not lie within 0.03 of the bar, so the registered sentence carries the standard deviation of simulation S1 and not its further clause (section 7).
- *T3.* "Behind" in all five evaluations, for both forms; band 0.06. The opponent is rule N (right on 221 near pairs; rule Q, with 9 coefficients, on 215). T3 does not enter the word of a form whose order bar is not met.
- *The 5 % rule and the uninformative conditions.* No orbit without a finite radius in any evaluation; no failed prediction; none of the three conditions holds.
- *The clause of the cap.* The cap was the predicted radius on 36 (form R) and 37 (form V) of the 64 deciding orbits, more than half.
- *W.* Met: of 224 (orbit, rung) pairs of 16 linearly unstable orbits, 2 had at least half of the neighbours regular over 2,000 periods (share 0.009; bar: at most 0.10).

**The registered sentence of the set,** in full:

> Set N3 (resonant orbits of one heavy and two light bodies; an extrapolation within the construction of set U: for two of its three resonances the recipe is, as far as the campaign knows without a literature review, the recipe of set U at much smaller masses and smaller period ratios; set U took no part in fixing form R; the sign rule of form V was found on set U; the outcomes of set U were known when this test was designed): on 64 in-scope orbits measured after the freeze, over 2,000 periods. Form R, the round-3 form on the text-fixed cloud, had the registered size (median x +0.229; bar: abs at most 0.25) and did not meet the order bar (difference to the best single radius in the share of near pairs right -0.062; bar: at least +0.03; standard deviation of the difference in simulation S1 at this size 0.046). On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family. Form V, the form changed in hindsight on the outcomes of round 3, had the registered size (median x +0.244; bar: abs at most 0.25) and did not meet the order bar (difference to the best single radius in the share of near pairs right -0.070; bar: at least +0.03; standard deviation of the difference in simulation S1 at this size 0.046). On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family. This set is an extrapolation within the construction of set U; it enters no statement about families that played no part in building the rule.

**The registered sentence of W:**

> Set N3, linearly unstable orbits: of 224 (orbit, rung) pairs of 16 linearly unstable orbits measured over 2,000 periods, 2 had at least half of the neighbours regular (share 0.009; bar: at most 0.10): bar W met. Their multipliers ran from 1.0301 to 905; weakly linearly unstable orbits can have regular neighbours over 2,000 periods.
>
> By largest multiplier modulus (orbits; pairs; pairs at 1/2 or more), deciding nothing: below 1.01: 0; 0; 0; 1.01 to 1.1: 4; 56; 0; 1.1 to 2: 9; 126; 2; above 2: 3; 42; 0. Development figures of simulation S9 (rounds 1 to 3): below 1.01: 16 orbits, 125 pairs, 10; 1.01 to 1.1: 144, 1,327, 58; 1.1 or more: 286, 2,981, 0.

Printed by the frozen analysis after these (texts of the pipeline; they decide nothing):

> Of the 91 linearly stable candidates examined, 27 were out of scope; the rule makes no statement about them.
>
> Of the 64 deciding radii, 0 lay outside the ladder (0 below, 0 above).
>
> Flags, which leave the orbit in every statistic: tail 18; re-crossing 1; large displacement 13 (form R) and 16 (form V); ill-conditioned 0 (form R) and 0 (form V); second code beyond T_text 0; seed-2 cloud without a value 0.
>
> Qualification, registered in advance: for 13 of the 64 orbits the predicted radius of form R lies where the median level shift of a draw exceeds 0.05, so that the neighbours are not small displacements of the orbit; there the measurement describes the cloud as sampled. On the other 51 orbits the median x of form R is +0.303; on the 13 it is +0.063.
>
> Qualification, registered in advance: for 16 of the 64 orbits the predicted radius of form V lies where the median level shift of a draw exceeds 0.05, so that the neighbours are not small displacements of the orbit; there the measurement describes the cloud as sampled. On the other 48 orbits the median x of form V is +0.369; on the 16 it is +0.047.

**Readings with no verdict** (evaluation 1; none decides a bar, a word or a sentence).

| Radius | Median x | Half width of x | Near pairs right | Share | Difference to C0 | Difference to the opponent of T3 |
|---|---|---|---|---|---|---|
| Form R (for comparison; its bars are above) | +0.229 | 0.233 | 185 of 256 | 0.723 | -0.062 | -0.141 |
| Form V (for comparison; its bars are above) | +0.244 | 0.238 | 183 of 256 | 0.715 | -0.070 | -0.148 |
| rho_S2, the closed form of rounds 1 and 2: no verdict | -0.004 | 0.291 | 197 of 256 | 0.770 | -0.016 | -0.094 |
| One radius fitted on all development families (0.1539): no verdict | -0.621 | 0.314 | 150 of 256 | 0.586 | -0.199 | -0.277 |
| Label rule fitted on the 16 pilot orbits of the family: no verdict | +0.135 | 0.336 | 187 of 256 | 0.730 | -0.055 | -0.133 |

C0, the best single radius of the set, refitted on the test sample itself, is right on 201 of 256 near pairs (share 0.785). The opponent of T3 is right on 221 (share 0.863). The rank correlation rho_p between what rule Q leaves of the measured radius and what it leaves of the predicted radius, which has no bar: 0.544 (form R) and 0.541 (form V).

- *The two forms against each other,* no verdict: form V minus form R -0.008; 95 % interval from resampled orbits -0.039 to +0.027.

*Intervals* (reported; they decide nothing; not formed again by the recomputation):

| Resamples | Form | Median x | Share of near pairs right | Difference to C0 | Difference to the opponent |
|---|---|---|---|---|---|
| orbits resampled | R | +0.121 to +0.316 | 0.676 to 0.770 | -0.125 to +0.000 | -0.195 to -0.090 |
| orbits resampled | V | +0.173 to +0.366 | 0.672 to 0.762 | -0.129 to -0.012 | -0.199 to -0.098 |
| cells resampled (16 cells in m_in, eps_in) | R | +0.106 to +0.366 | 0.652 to 0.789 | -0.148 to +0.016 | -0.215 to -0.074 |
| cells resampled (16 cells in m_in, eps_in) | V | +0.154 to +0.374 | 0.652 to 0.777 | -0.145 to +0.000 | -0.211 to -0.090 |

With orbits resampled: form V minus form R -0.039 to +0.027; spread s 0.437 to 0.697 decades; share of bar W 0.000 to 0.027. With cells resampled (16 cells in m_in, eps_in): form V minus form R -0.047 to +0.027; spread s 0.425 to 0.718 decades.

*Strata* (reported, never deciding; not formed again by the recomputation):

The stratum of the cap (no verdict; the best single radius is refitted on the orbits of each row; a row whose spread is below 0.5 decades is a narrow set, on which no order bar is registered):

| Form | Orbits | Number | Median x | Near pairs right | Difference to the best single radius of those orbits | Spread s (decades) |
|---|---|---|---|---|---|---|
| R | orbits on which the cap is the smaller radius | 36 | +0.331 | 97 of 144 | -0.083 | 0.61 |
| R | the other orbits | 28 | +0.106 | 88 of 112 | -0.036 | 0.56 |
| R | all orbits, with the base radius in the place of the form (the cap left out) | 64 | -0.024 | 196 of 256 | -0.020 | (that of the set) |
| V | orbits on which the cap is the smaller radius | 37 | +0.316 | 103 of 148 | -0.101 | 0.51 |
| V | the other orbits | 27 | +0.173 | 80 of 108 | -0.028 | 0.64 |
| V | all orbits, with the base radius in the place of the form (the cap left out) | 64 | +0.006 | 194 of 256 | -0.027 | (that of the set) |

These rows are printed because the frozen analysis prints them. They are readings made on the test orbits after the measurement, several to a form, and a radius picked among them would be chosen on these orbits. They are not a test of a radius without the cap: no such radius was registered as a form, no bar was read on it, and no word follows from them.

| Stratum | Level | Orbits | Median x, form R | Median x, form V | Share of near pairs right, form R | Form V |
|---|---|---|---|---|---|---|
| the resonance | 2:1 | 29 | +0.101 | +0.134 | 0.802 | 0.776 |
| the resonance | 3:1 | 15 | +0.294 | +0.278 | 0.683 | 0.700 |
| the resonance | 3:2 | 20 | +0.397 | +0.399 | 0.637 | 0.637 |
| turns of the slower rhythm in 2,000 periods | 20 to 40 | 20 | +0.381 | +0.388 | 0.637 | 0.650 |
| turns of the slower rhythm in 2,000 periods | more than 40 | 44 | +0.135 | +0.197 | 0.761 | 0.744 |
| Krein signs | equal | 64 | +0.229 | +0.244 | 0.723 | 0.715 |
| a sign-definite line carries the level of rho_geo (1) or not (0) | 0 | 33 | +0.223 | +0.372 | 0.727 | 0.674 |
| a sign-definite line carries the level of rho_geo (1) or not (0) | 1 | 31 | +0.235 | +0.134 | 0.718 | 0.758 |
| large displacement, form R (1) or not (0) | 0 | 51 | +0.303 | +0.347 | 0.691 | 0.681 |
| large displacement, form R (1) or not (0) | 1 | 13 | +0.063 | +0.030 | 0.846 | 0.846 |
| large displacement, form V (1) or not (0) | 0 | 48 | +0.309 | +0.369 | 0.693 | 0.672 |
| large displacement, form V (1) or not (0) | 1 | 16 | +0.084 | +0.047 | 0.812 | 0.844 |

No verdict attaches to any row. A level with few orbits has a wide interval; the analysis file gives a 95 % interval of each median. The protocol registered one expectation for the strata, in hindsight from set U of round 3: where a sign-definite line carries the level, the median x of form R is positive and larger than on the other orbits of the set. By the protocol the medians are printed with no word of agreement (protocol 6.8).

*Each form with its radii shuffled among the orbits* (no verdict): form R: T1 met in evaluation 1 in 0.5310 of the shuffles; mean difference to C0 -0.112 (95 % of the shuffles from -0.148 to -0.074); share of shuffles with a difference of at least +0.03: 0.0000; form V: T1 met in evaluation 1 in 0.3985 of the shuffles; mean difference to C0 -0.118 (95 % of the shuffles from -0.152 to -0.082); share of shuffles with a difference of at least +0.03: 0.0000.

### 4.3 Control K: elliptic Lagrange solutions (a seen family; a control of the pipeline)

The cap constant 1.41 was tuned on 24 orbits of this family in round 3. The control asks whether the round-4 pipeline gives, on fresh orbits of a seen family, the size found on development data; it is not a statement about transfer.

**Selection.** List of 300 candidates; 195 walked; the walk stopped at candidate 195, as the lock had counted. Of the walked candidates 32 were in scope and 163 linearly unstable. Selected: 40 orbits, 32 deciding and 8 linearly unstable.

**Measurement.** Ladder of 17 rungs from 1e-5 to 0.1, that of set L of round 3. 21,760 main runs and 2,720 re-check runs; 40 of 40 orbits complete; re-checked labels that change: 0. Radius codes: 32 inside the ladder, 8 below it (the linearly unstable orbits). All 32 deciding radii lie inside the ladder. Near pairs: 128. Flags on the deciding orbits: 0 each.

**Measured against predicted radius** (deciding scored orbits; evaluation 1):

| Form | Orbits | Median x | Half width of x (dex) | Near pairs right | Share of near pairs right | Orbits on which the cap was the predicted radius |
|---|---|---|---|---|---|---|
| R | 32 | -0.097 | 0.248 | 104 of 128 | 0.812 | 18 |
| V | 32 | +0.015 | 0.206 | 106 of 128 | 0.828 | 14 |

The measured radii themselves: 16 % and 84 % points of log10 rho_50 -3.057 and -2.083 (rho_50 of 0.0009 and 0.0083); spread 0.974 decades.

**The control check in the five evaluations** (median x over the deciding orbits with a radius inside the ladder; bar: abs at most 0.20):

| Form | 1 | 2 | 3 | 4 | 5 | Reading |
|---|---|---|---|---|---|---|
| R | -0.097 | -0.097 | -0.092 | -0.101 | -0.097 | met in all five: control as expected |
| V | +0.015 | +0.015 | +0.020 | +0.011 | +0.016 | met in all five: control as expected |

"Control as expected" for both forms. **Bar W:** met: 0 of 136 pairs of 8 linearly unstable orbits had at least half of the neighbours regular over 2,000 periods.

**The registered sentences:**

> Control K (elliptic Lagrange solutions, a seen family on which the cap constant was tuned; a control of the pipeline, not a statement about transfer): on 32 in-scope orbits, over 2,000 periods, the median x was -0.097 for form R and +0.015 for form V (bar: abs at most 0.20): control as expected for form R, as expected for form V.

> Set K, linearly unstable orbits: of 136 (orbit, rung) pairs of 8 linearly unstable orbits measured over 2,000 periods, 0 had at least half of the neighbours regular (share 0.000; bar: at most 0.10): bar W met. Their multipliers ran from 1.31 to 15.1; weakly linearly unstable orbits can have regular neighbours over 2,000 periods.
>
> By largest multiplier modulus (orbits; pairs; pairs at 1/2 or more), deciding nothing: below 1.01: 0; 0; 0; 1.01 to 1.1: 0; 0; 0; 1.1 to 2: 2; 34; 0; above 2: 6; 102; 0. Development figures of simulation S9 (rounds 1 to 3): below 1.01: 16 orbits, 125 pairs, 10; 1.01 to 1.1: 144, 1,327, 58; 1.1 or more: 286, 2,981, 0.

Printed by the frozen analysis after these (texts of the pipeline; they decide nothing):

> Of the 32 linearly stable candidates examined, 0 were out of scope; the rule makes no statement about them.
>
> Of the 32 deciding radii, 0 lay outside the ladder (0 below, 0 above).
>
> Flags, which leave the orbit in every statistic: tail 0; re-crossing 0; large displacement 0 (form R) and 0 (form V); ill-conditioned 0 (form R) and 0 (form V); second code beyond T_text 0; seed-2 cloud without a value 0.

**Readings with no verdict** (T1 and T2 of both forms are printed for the controls with no verdict; evaluation 1):

| Radius | Median x | Half width of x | Near pairs right | Share | Difference to C0 |
|---|---|---|---|---|---|
| Form R: no verdict on a control beyond the bar above | -0.097 | 0.248 | 104 of 128 | 0.812 | +0.078 |
| Form V: no verdict on a control beyond the bar above | +0.015 | 0.206 | 106 of 128 | 0.828 | +0.094 |
| rho_S2, the closed form of rounds 1 and 2: no verdict | -0.094 | 0.343 | 98 of 128 | 0.766 | +0.031 |
| One radius fitted on all development families (0.1539): no verdict | -1.558 | 0.487 | 66 of 128 | 0.516 | -0.219 |

C0, the best single radius of the set, refitted on the test sample itself, is right on 94 of 128 near pairs (share 0.734).

- *The two forms against each other,* no verdict: form V minus form R +0.016 (106 against 104 of 128 near pairs); 95 % interval from resampled orbits -0.039 to +0.062.
- *The cap* was the smaller radius on 18 (form R) and 14 (form V) of the 32 deciding orbits.

| Stratum | Level | Orbits | Median x, form R | Median x, form V | Share of near pairs right, form R | Form V |
|---|---|---|---|---|---|---|
| beta | 0.08 to 0.12 | 7 | +0.160 | +0.160 | 0.679 | 0.679 |
| beta | the rest | 25 | -0.100 | +0.005 | 0.850 | 0.870 |
| turns of the slower rhythm in 2,000 periods | 20 to 40 | 10 | +0.192 | +0.192 | 0.725 | 0.725 |
| turns of the slower rhythm in 2,000 periods | more than 40 | 22 | -0.170 | -0.023 | 0.852 | 0.875 |
| Krein signs | equal | 28 | -0.108 | +0.015 | 0.795 | 0.839 |
| Krein signs | opposite | 4 | -0.033 | -0.150 | 0.938 | 0.750 |
| a sign-definite line carries the level of rho_geo (1) or not (0) | 0 | 22 | -0.174 | -0.009 | 0.841 | 0.875 |
| a sign-definite line carries the level of rho_geo (1) or not (0) | 1 | 10 | +0.244 | +0.244 | 0.750 | 0.725 |
| large displacement, form R (1) or not (0) | 0 | 32 | -0.097 | +0.015 | 0.812 | 0.828 |
| large displacement, form V (1) or not (0) | 0 | 32 | -0.097 | +0.015 | 0.812 | 0.828 |

No verdict attaches to any row. A level with few orbits has a wide interval; the analysis file gives a 95 % interval of each median. The protocol registered one expectation for the strata, in hindsight from set U of round 3: where a sign-definite line carries the level, the median x of form R is positive and larger than on the other orbits of the set. By the protocol the medians are printed with no word of agreement (protocol 6.8).

### 4.4 Control U4: prograde hierarchical orbits (a seen family; the family on which the sign rule of form V was found)

Bar C is an in-family reading of the change of form on fresh orbits. It is not a statement about transfer, and it enters no word of a form and no pattern.

**Selection.** List of 200 candidates; 102 walked; the walk stopped at candidate 102, as the lock had counted. Of the walked candidates 94 were in scope and 8 linearly unstable. Selected: 40 orbits, 32 deciding and 8 linearly unstable.

**Measurement.** Ladder of 23 rungs from 1e-4 to 0.562, that of set U of round 3 from 1e-4. 29,440 main runs and 3,680 re-check runs; 40 of 40 orbits complete; re-checked labels that change: 0. Radius codes: 32 inside the ladder, 8 below it (the linearly unstable orbits). All 32 deciding radii lie inside the ladder. Near pairs: 244. Flags on the deciding orbits, which leave the orbit in every statistic: tail 3; re-crossing 0; large displacement 21 (form R) and 19 (form V); ill-conditioned 0 and 0; second code beyond T_text 0; second cloud without a value 0.

**Measured against predicted radius** (deciding scored orbits; evaluation 1):

| Form | Orbits | Median x | Half width of x (dex) | Near pairs right | Share of near pairs right | Orbits on which the cap was the predicted radius |
|---|---|---|---|---|---|---|
| R | 32 | +0.139 | 0.199 | 192 of 244 | 0.787 | 0 |
| V | 32 | +0.018 | 0.159 | 213 of 244 | 0.873 | 0 |

The measured radii themselves: 16 % and 84 % points of log10 rho_50 -1.846 and -0.775 (rho_50 of 0.0143 and 0.1679); spread 1.071 decades.

**Bar C in the five evaluations** (share of near pairs on which form V is right, minus that of form R; bar: at least +0.03):

| | 1 | 2 | 3 | 4 | 5 | Reading |
|---|---|---|---|---|---|---|
| Near pairs right, form V | 213 | 213 | 213 | 212 | 213 | of 244 |
| Near pairs right, form R | 192 | 192 | 193 | 193 | 192 | of 244 |
| Difference of the shares | +0.086 | +0.086 | +0.082 | +0.078 | +0.086 | met in all five |

Bar C met. **Bar W:** met: 0 of 184 pairs of 8 linearly unstable orbits had at least half of the neighbours regular over 2,000 periods.

**The registered sentences:**

> Control U4 (fresh orbits of the prograde hierarchical family, development data since round 3 and the family on which the sign rule of form V was found; an in-family reading of the change of form, not a statement about transfer): on 32 fresh in-scope orbits, over 2,000 periods, the share of near pairs on which form V was right, minus that of form R, was +0.086 (bar: at least +0.03): bar C met.

> Set U4, linearly unstable orbits: of 184 (orbit, rung) pairs of 8 linearly unstable orbits measured over 2,000 periods, 0 had at least half of the neighbours regular (share 0.000; bar: at most 0.10): bar W met. Their multipliers ran from 1.1 to 2.36; weakly linearly unstable orbits can have regular neighbours over 2,000 periods.
>
> By largest multiplier modulus (orbits; pairs; pairs at 1/2 or more), deciding nothing: below 1.01: 0; 0; 0; 1.01 to 1.1: 0; 0; 0; 1.1 to 2: 6; 138; 0; above 2: 2; 46; 0. Development figures of simulation S9 (rounds 1 to 3): below 1.01: 16 orbits, 125 pairs, 10; 1.01 to 1.1: 144, 1,327, 58; 1.1 or more: 286, 2,981, 0.

Printed by the frozen analysis after these (texts of the pipeline; they decide nothing):

> Of the 94 linearly stable candidates examined, 0 were out of scope; the rule makes no statement about them.
>
> Of the 32 deciding radii, 0 lay outside the ladder (0 below, 0 above).
>
> Flags, which leave the orbit in every statistic: tail 3; re-crossing 0; large displacement 21 (form R) and 19 (form V); ill-conditioned 0 (form R) and 0 (form V); second code beyond T_text 0; seed-2 cloud without a value 0.
>
> Qualification, registered in advance: for 21 of the 32 orbits the predicted radius of form R lies where the median level shift of a draw exceeds 0.05, so that the neighbours are not small displacements of the orbit; there the measurement describes the cloud as sampled. On the other 11 orbits the median x of form R is -0.107; on the 21 it is +0.187.
>
> Qualification, registered in advance: for 19 of the 32 orbits the predicted radius of form V lies where the median level shift of a draw exceeds 0.05, so that the neighbours are not small displacements of the orbit; there the measurement describes the cloud as sampled. On the other 13 orbits the median x of form V is +0.180; on the 19 it is -0.049.

**Readings with no verdict** (evaluation 1):

| Radius | Median x | Half width of x | Near pairs right | Share | Difference to C0 |
|---|---|---|---|---|---|
| Form R: no verdict on a control beyond the bar above | +0.139 | 0.199 | 192 of 244 | 0.787 | +0.012 |
| Form V: no verdict on a control beyond the bar above | +0.018 | 0.159 | 213 of 244 | 0.873 | +0.098 |
| rho_S2, the closed form of rounds 1 and 2: no verdict | +0.005 | 0.143 | 212 of 244 | 0.869 | +0.094 |
| One radius fitted on all development families (0.1539): no verdict | -0.098 | 0.536 | 189 of 244 | 0.775 | +0.000 |

C0, the best single radius of the set, refitted on the test sample itself, is right on 189 of 244 near pairs (share 0.775).

- *The two forms against each other* is bar C itself here; its 95 % interval from resampled orbits, which decides nothing, is +0.025 to +0.143.
- *The cap* was the smaller radius on 0 deciding orbits for form R and 0 for form V: on this set both forms are their base radii.

| Stratum | Level | Orbits | Median x, form R | Median x, form V | Share of near pairs right, form R | Form V |
|---|---|---|---|---|---|---|
| X | 3 to 4 | 7 | -0.121 | +0.078 | 0.851 | 0.915 |
| X | 4 to 5.5 | 7 | -0.023 | +0.210 | 0.839 | 0.696 |
| X | 5.5 to 7 | 13 | +0.145 | -0.067 | 0.798 | 0.962 |
| X | 7 to 9 | 5 | +0.320 | +0.066 | 0.595 | 0.838 |
| turns of the slower rhythm in 2,000 periods | more than 40 | 32 | +0.139 | +0.018 | 0.787 | 0.873 |
| Krein signs | equal | 28 | +0.144 | -0.015 | 0.774 | 0.873 |
| Krein signs | opposite | 4 | -0.108 | +0.166 | 0.913 | 0.870 |
| a sign-definite line carries the level of rho_geo (1) or not (0) | 0 | 13 | -0.096 | +0.180 | 0.832 | 0.800 |
| a sign-definite line carries the level of rho_geo (1) or not (0) | 1 | 19 | +0.198 | -0.049 | 0.758 | 0.919 |
| large displacement, form R (1) or not (0) | 0 | 11 | -0.107 | +0.152 | 0.823 | 0.810 |
| large displacement, form R (1) or not (0) | 1 | 21 | +0.187 | -0.048 | 0.770 | 0.903 |
| large displacement, form V (1) or not (0) | 0 | 13 | -0.096 | +0.180 | 0.832 | 0.800 |
| large displacement, form V (1) or not (0) | 1 | 19 | +0.198 | -0.049 | 0.758 | 0.919 |

No verdict attaches to any row. A level with few orbits has a wide interval; the analysis file gives a 95 % interval of each median. The protocol registered one expectation for the strata, in hindsight from set U of round 3: where a sign-definite line carries the level, the median x of form R is positive and larger than on the other orbits of the set. By the protocol the medians are printed with no word of agreement (protocol 6.8).

### 4.5 The sentence printed with every set

Registered (lock section 4.3), printed by the pipeline after the sentences of every analysis and once in the conclusion:

> Every set: one body holds at least 0.9 of the mass; one solver, one pipeline, one kind of agent; regions chosen with linear stability data in view. A result reaches systems of one heavy and two light bodies and no further.

## 5. The horizon part

No horizon outcome enters a set verdict, a word of a form, a pattern or the mark (protocol section 10). Sources: `r4_conclusion.json`, key `horizon`; per family `horizon_plan.json`, `horizon_table.csv`, `horizon_neighbours.csv` and `share_curves_long.csv`; entries 39 and 41.

**Lists and runs.** The earliest 24 deciding orbits of N2 and of N3, in the order of the sealed selection, were followed to 32,000 periods, 16 times the registered horizon. Each long run has the seed, the rung and the draw of its main run, so the same neighbours are followed, and it is read at 2,000, 4,000, 8,000, 16,000 and 32,000 periods. For each orbit the rungs within -0.75 to +0.5 decades of its measured radius at 2,000 periods were planned, at most the six nearest, and always both rungs of the pair between which the share falls through one half. The plans were written after the main runs and before any long run, and their checksums were logged before the first long run (entry 39). N2: 3,904 long runs and 488 re-check runs at tolerance 1e-15; N3: 3,840 and 480 (entry 41). There is no horizon list for K or U4, and none for N1, which was not run.

**The conditions per family.** A family is left out of the horizon statistics when one of four registered conditions holds (protocol 10.2). None holds for either family:

| | N2 | N3 | Condition |
|---|---|---|---|
| Orbits planned; scored | 24; 24 | 24; 24 | (a) holds when fewer than three quarters of the planned orbits are scored |
| L: neighbours on planned rungs regular at 2,000 and not regular at 32,000 periods; E: those of them that miss the energy condition | 37; 0 | 109; 0 | (b) holds when 20 x E > L |
| R: long runs re-checked; C: those whose label at 32,000 periods changes | 488; 0 | 480; 0 | (c) holds when 50 x C > R |
| d: neighbours of a long run whose label at 2,000 periods differs from that of the main run | 0 | 0 | (d) holds when there is one |

**H1, the size of the change** (the one horizon reading with a bar: the median change of log10 rho_50 from 2,000 to 32,000 periods is at least -0.05 dex). Over the 48 scored orbits the median change was -0.014 dex (a factor 0.97): inside the registered limit. The radius at 32,000 periods was smaller than at 2,000 periods for 31 orbits, equal for 16 and larger for 1; 2 of the 48 changed by more than 0.10 dex. No orbit left its planned rungs, so no orbit entered as a bound (0 below, 0 above). Median per set: N2 +0.000 dex (24 orbits), N3 -0.027 dex (24 orbits); per band of turns of the slower rhythm: 20 to 40 turns -0.011 dex (20 orbits), more than 40 turns -0.015 dex (28 orbits). The registered sentence:

> Horizon, size: for 48 in-scope orbits of N2 and N3, followed with the same neighbours for 32,000 periods (16 times the registered horizon), the measured radius at 32,000 periods was smaller than at 2,000 periods for 31, equal for 16 and larger for 1; no orbit left its planned rungs. The median change was -0.014 dex (a factor 0.97), inside the registered limit of 0.05 dex. 2 of 48 of the orbits changed by more than 0.10 dex. Median per set: N2 +0.000 dex (24 orbits), N3 -0.027 dex (24 orbits); per band of turns of the slower rhythm: 20 to 40 turns -0.011 dex (20 orbits), more than 40 turns -0.015 dex (28 orbits). Label v2 becomes stricter as the horizon grows, because its chaos indicator has more time to cross its limit; a smaller radius at a longer horizon mixes a change of the motion with a change of what the indicator can detect.

**H2, the trend** (no bar; the reading is made when the first net loss is at least 30, here 88, and a 95 % interval then chooses one of three registered words). The net number of regular neighbours lost, summed over the planned rungs of the 48 orbits, was 88 between 2,000 and 8,000 periods and 54 between 8,000 and 32,000 periods: ratio 0.61, with a 95 % interval from 10,000 resamples of the orbits of 0.43 to 0.85. The upper end is below 1, so the word is "shrinking". Each of the two steps is a fourfold increase of the horizon. The registered sentence:

> Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was 54, against 88 between 2,000 and 8,000 (ratio 0.61, 95 % interval [0.43, 0.85]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the losses shrank over the horizons measured. They did not stop.

**H3, the inner region** (no bar). The registered sentence:

> Horizon, inner region: of 2739 neighbours at no more than half of the measured radius that were regular at 2,000 periods, 8 were not regular at 32,000 periods.

**H4, the bars at the two horizons side by side** (no verdict; evaluation 1; the 24 orbits of each horizon list; near pairs among the planned rungs of each orbit; the best single radius and the opponent refitted at each horizon):

| Family | Horizon (periods) | Median x, form R | Form V | Near pairs right of 96: form R | Form V | Best single radius | Opponent of T3 |
|---|---|---|---|---|---|---|---|
| N2 | 2,000 | +0.264 | +0.264 | 71 | 68 | 82 | 85 |
| N2 | 32,000 | +0.256 | +0.256 | 73 | 70 | 81 | 85 |
| N3 | 2,000 | +0.219 | +0.231 | 68 | 69 | 80 | 73 |
| N3 | 32,000 | +0.190 | +0.204 | 73 | 74 | 79 | 74 |

**What simulation S8 said in advance about these readings** (protocol 10.5; development data: 16 in-scope orbits of the six round-3 sets that had been followed to 32,000 periods, none of the family of N2 or of N3). H1 is a guard and not a test with two live outcomes: on simulated lists of 48 orbits it was inside its limit in 0.988 to 1.000 of the lists. For H2 at 48 orbits the word "shrinking" came out in 0.569, 0.487 and 0.4175 of the simulated lists under the three models of the simulation, "not decided" in 0.4015, 0.4695 and 0.516, and "not shrinking" in 0.0285, 0.043 and 0.006. The protocol says of this in advance that "shrinking" is the favourable word and that a reader should weigh a "shrinking" outcome with these chances in view. The simulated chances are those of seen families and give no chance for N2 or N3.

**What the horizon part does not show.** The registered sentence, printed in every case:

> Nothing was measured beyond 32,000 periods. No measurement of this campaign bears on all time.

Label v2 becomes stricter as the horizon grows, so a smaller radius at a longer horizon mixes a change of the motion with a change of what the chaos indicator can detect (the registered H1 sentence says so). The losses of regular neighbours shrank over the horizons measured and did not stop: between 8,000 and 32,000 periods 54 more regular neighbours were lost than gained. No registered sentence extrapolates to unlimited time, and this report makes no such extrapolation.

## 6. The gate and the pilots

**What a pilot is.** A blind measurement of neighbours on orbits that belong to no test list, made under the lock and before the freeze. The lock fixed which orbits are pilot orbits, what a pilot may compute (neighbour runs with every part of label v2 on a pilot ladder of 24 rungs with 16 neighbours per rung, the share per rung, rho_50, CPU time) and what it may not compute or keep: any candidate or predicted radius, and any comparison of a prediction with an outcome (protocol 5.1). A pilot may change the ladder of its family and the cost plan, and the gate may keep set N1 out of the test. A pilot changes nothing else.

**The gate.** The first two in-scope pilot orbits of the family of set N1 decided whether set N1 is run. The five criteria were fixed in lock section 8.3 before any pilot neighbour was run. They ask whether label v2 and the frozen run settings can be used; none reads where a radius lies. They were read at 2,000 periods on 768 neighbours and on 192 re-check runs (`results/133_round4_pilot/pilot/N1/GATE_RESULT.md`; entry 30).

| Criterion | What is counted (lock section 8.3) | Fails from | Of |
|---|---|---|---|
| a | neighbour records that lack a field that label v2 reads | 1 | 768 |
| b | neighbours on which label A and label B differ | 16 (more than 2 %) | 768 |
| c | runs that end at the step limit | 8 | 768 |
| d | neighbours that miss the energy condition and meet every other condition of "regular" | 8 | 768 |
| e | neighbours run again at integrator tolerance 1e-15 that change between regular and not regular | 2 | 192 |

Label A is label v2 as frozen; label B is the same label with its excursion and its linear excursion sampled more densely, a diagnostic of the pilot that is never the label of a test (protocol 5.2). Criterion b failed: the count was 19 of 768, and the criterion fails from 16. The other four criteria did not fail (protocol 5.2).

**The registered consequence** (lock section 8.3, in its words): "if a criterion fails, set N1 is not run; protocol and report say so with the criterion and its numbers; nothing is said about the horseshoe family. No part of the label, scope or bars changes". The registered sentence that says so is quoted in section 1. This report adds nothing to it about that family. Label v2 stayed the label of every set that was run. The paragraphs of the lock that concern set N1 alone (its expectation, its horizon list, two cuts of the cost rule, its T3 band) are without an object in the test.

**The pilots of N2 and N3** (entry 31; `results/133_round4_pilot/pilot/LADDER_RESULT.md` and `COST_RESULT.md`). N2: 20 pilot orbits (16 in scope and not hierarchical, 2 in scope and hierarchical, 2 linearly unstable), 7,680 main runs and 1,920 re-check runs. N3: 18 pilot orbits (16 in scope, 2 linearly unstable), 6,912 and 1,728. No re-checked neighbour changed between regular and not regular. Every one of the 32 in-scope pilot orbits that entered the ladder rule had a measured radius inside the pilot ladder. The registered ladder rule gave the test ladders:

| Family | Pilot radii inside the ladder | Smallest and largest pilot rho_50 | Test ladder |
|---|---|---|---|
| N2 | 16 of 16 | 0.0178 and 0.0825 | 11 rungs, 0.00178 to 0.562 |
| N3 | 16 of 16 | 0.00464 and 0.0681 | 14 rungs, 0.000316 to 0.562 |

**Cost.** The registered projection from the pilot timings was 80.1 CPU hours against the ceiling of 240; no cut was triggered. At the second decision point, after the main runs, the projection was 66.0 CPU hours; no cut was applied (`cost_after_main.json`; entry 39).

**What the pilots show and do not show.** They show that label v2 and the frozen run settings gave a measured radius inside the ladder for the 32 in-scope pilot orbits of N2 and N3, that the tolerance re-check changed no label there, and what the test costs. They show nothing about either form of the rule: no radius was predicted and nothing was compared (entry 31). The 32 pilot radii were known to the coordinator and to the agents named in protocol section 14 before the freeze (section 3.4).

## 7. Simulations that bear on reading the result

Simulations S1 to S9 were run before the lock was registered, on development data of rounds 1 to 3 and on made-up tables only, never on a pilot outcome or a test orbit (protocol section 11). One figure below was formed later: the chance of bar W for the mix of multipliers that each walk takes was formed on 27 December at 22:26, after the lock and the pilots and before the freeze, from development orbits and the stored multipliers of the test candidates (label rows; no neighbour, no radius; protocol 8.5 and section 14). Each was written by one AI agent; no statistician read the scripts. Their stand-ins are seen families, so no figure below is a chance for the family of N2 or of N3.

- **S1: the order bar near its value.** Samples of 64 orbits were drawn in two stages from development sets. The registered T2 sentences of N3 carry its standard deviation of the T2 difference at this size, 0.046 (the median over 16 stand-in cases; range 0.037 to 0.069), against a bar of +0.03. The further clause of S1 ("within 0.03 of the bar ...") is printed only when the difference of evaluation 1 lies between 0 and +0.06; the differences of N3 were -0.062 and -0.070, so no T2 sentence of this result carries it. In S1 a form whose radii were shuffled among the orbits of a development set met the order bar in at most 0.022 of the samples.
- **S2: what "size and order" can be reached by.** In S2 rules that read only the labels of a development family met the size bar and the order bar in up to 0.93 of the samples of 64 orbits when fitted on another sample of the family. Its clause is carried by every sentence with the word "size and order". No form had that word in this test, so the clause is printed nowhere in the result.
- **S3: the band of T3.** The band is the smallest of five registered values at which every null of S3 read "level" in at least 16,000 of 20,000 samples on both stand-in families: 0.06 at 64 orbits. At that band a form with no true advantage read "ahead" in 0.004 to 0.062 of the samples. The opponent of T3 is chosen on the pairs that it is scored on, which favours the opponent: "behind" is easier to reach than against either rule alone, and "ahead" harder (protocol 8.4). The band was set with a 10-coefficient opponent on two seen families; the opponents of N2 and N3 have 12 and 9 coefficients and were simulated nowhere. The differences of this result, -0.114 and -0.129 on N2 and -0.141 and -0.148 on N3, each lie beyond the band of 0.06 on the side "behind", in all five evaluations.
- **S5: the controls.** In 20,000 two-stage samples of 32 orbits the control check on K was missed by sampling alone in 9 samples (0.00045), and bar C was met in 18,624 (0.9312; an upper figure, because the development difference of C was read on the orbits on which form V was chosen). By the registered rule no control sentence carries a figure. Both controls came out as the simulation made likely: K as expected, C met.
- **S9 and the mix of multipliers for bar W.** In the record of rounds 1 to 3, 446 linearly unstable orbits were measured; (orbit, rung) pairs with at least half of the neighbours regular over 2,000 periods were 10 of 125 for multipliers below 1.01, 58 of 1,327 from 1.01 to 1.1, and 0 of 2,981 from 1.1 on. For the mix of multipliers that each walk takes, sets of development orbits met bar W in 1.000 of 100,000 draws for N3, K and U4. No development orbit is of the family of N2 or of N3, so this is no chance for N3. In the test the counts were 0 of 136 (K), 0 of 184 (U4) and 2 of 224 (N3); the registered W sentences print the counts by bin of the multiplier beside the development figures.
- **S8** is given with the horizon part (section 5).

## 8. Limits

The protocol listed its limits before the test (protocol section 15). Those that bear on this outcome follow, restated for the result, with the numbers of the test where there are any.

1. **One family, one set.** The statement about transfer rests on one set of 64 orbits of one family, the quasi-satellite family of N2, in the sampled region of its labels. The registered pattern sentence ends: "A statement about one family is not a statement about families in general." A second family that played no part was planned and was not run (section 6).
2. **The family of N2 is not unrelated to seen families.** Its members are in the 1:1 resonance of one heavy and two light bodies; the elliptic Lagrange solutions of control K, on 24 of which the cap constant was tuned, are a configuration of the same resonance when one body is heavy (the protocol states this relation from memory, unchecked against a source). The lock gives the status of N2 as "not seen; partial claim" (lock section 4.2). The members of N2 in which the two light bodies form a close pair were left out of the deciding orbits by a geometric rule fixed in advance, a threshold on a quantity that varies smoothly across the family (protocol section 15, point 6).
3. **A "not met" does not say why.** Label, sampler and scope were all fixed on other families before these families were measured (protocol section 15, point 16). The registered sentence of N2 names one fact: on more than half of the deciding orbits the predicted radius was the cap, so that the size bar on this set tests the cap constant 1.41 on this family. The strata of section 4.1 are readings with no verdict; they do not change the word.
4. **Two forms.** Two forms were read against the same bars on the same orbits. This raises the chance that at least one of them reaches a word by sampling alone, at most to twice the chance of one form; no correction was made (the registered sentence of section 1). In this result neither form reached the mark, and both have the same word on every set.
5. **The mark would have rested on two readings on one family.** With set N1 not run, the mark of a form rested on T1 and T2 on N2 alone and was easier to reach by sampling alone than the mark the lock was written for (entry 33, decision 14). Neither form reached it.
6. **The order bar could not be read on N2.** Whether it is read depends on the spread of the measured radii of the sample (0.344 decades; needed 0.5; the 95 % interval of the spread from resampled orbits is given in section 4.1 and decides nothing). The round therefore answers the question of size only for N2 (protocol 8.3); the differences to the best single radius printed for N2 carry no verdict.
7. **T3 and its opponent.** The opponent of T3 is chosen on the pairs that it is scored on, which favours the opponent; the band of 0.06 was set on two seen families with a 10-coefficient opponent, and the opponents of N2 and N3 were simulated nowhere (section 7). The fit had all but one of the measured radii of the set, and the forms had none. The protocol says of T3 that a miss of it is not a failure of transfer (protocol 8.4): in this result T3 enters no word, because no form met the order bar.
8. **N3 is an extrapolation** within the construction of set U of round 3, the set on which the sign rule of form V was found. Its words say nothing about families that played no part (protocol section 15, point 7).
9. **T1 shows the level and no more.** The size bar reads the median of x and does not ask whether the orbits with the larger measured radii have the larger predicted radii. With the radii of a form shuffled among the orbits of a set (2,000 shuffles per form; no verdict; section 4), T1 was met in evaluation 1 in these shares of the shuffles: N2 0.0965 (form R) and 0.0020 (form V); N3 0.5310 (form R) and 0.3985 (form V); K 1.0000 (form R) and 0.9985 (form V); U4 0.9965 (form R) and 1.0000 (form V).
10. **The selection was not blind in its length or in its membership.** Labels and scope flags of every candidate were computed before the freeze to size the lists; anyone who read the label files knew the test orbits, with their masses, periods and stability angles, before the freeze. The label files hold no neighbour outcome and no radius. The sets are selections by numerical closure to 1e-12 after the frozen preparation, and their regions were chosen with linear stability data in view (protocol 6.3, 6.4).
11. **What was known when the test was fixed.** The 32 pilot radii set the ladders of N2 and N3; one reading with no verdict was fitted on them; the pipeline was repaired and 48 decisions were taken with the pilot summary known; the label files were read by many agents (section 3.4). No predicted or candidate radius of a round-4 orbit was found by the audit, within its limits.
12. **Scope.** The rule is silent on linearly stable orbits out of scope: 63 of the 156 linearly stable candidates examined in N2 and 27 of the 91 in N3. Many deciding orbits lie near the scope limit of 20 turns of the slower rhythm in 2,000 periods: 33 of the 64 deciding orbits of N2 and 20 of the 64 of N3 have at most 40 turns (strata of section 4). Nothing is said about displacements out of the plane, or about systems without one dominant mass.
13. **2,000 periods, and 32,000 for 48 orbits.** The label reads a finite horizon and becomes stricter as the horizon grows. Nothing measured bears on all time, and no registered sentence extrapolates. In the horizon part H1 is a guard, and for H2 the word "shrinking" came out in 0.42 to 0.57 of the lists that simulation S8 drew from seen families (section 5).
14. **Bar W** was not testable on N2. On a set of 8 orbits it can rest on two orbits, and it depends on which rungs the ladder holds (protocol 8.5). Its development figures say nothing about the families of N2 and N3.
15. **The controls.** K is a seen family; predicted radii existed before the freeze for stand-in orbits of its family and region, though for none of its candidates (protocol 6.6). The development difference of bar C was read on the orbits on which form V was chosen. A control that came out as expected does not show that the pipeline is free of faults; it shows that the round-4 pipeline gave, on fresh orbits of two seen families, readings of the registered size.
16. **One solver package, one machine, one kind of agent.** The rule library and the second code use the same Taylor integrator package and read the same preparation rows, so an error in the frozen preparation, or in the whole numbers that describe the primitive orbit, is shared (protocol 7.3). Everything was run on one machine. Every design, code, review, check and report of round 4, this report included, was made by AI agents of one kind under an AI coordinator.
17. **No review by a mathematician or a statistician.** Nobody of either profession has read the design, the rule text, the simulations, the protocol or this report.
18. **No literature review.** Statements about how the families relate to known constructions are made without one, and some are from memory. No claim of novelty or originality is made.
19. **The tolerance rule and the second code.** Evaluations 3 and 4 move every radius by one factor (0.0048 dex in a median x). On N2 the lowest of the five medians was +0.259 for form R and +0.273 for form V, each above the bar of 0.25. The comparison report of the second code on development orbits carries the verdict "agreement_reached: false" for a reason that concerns altered and made-up rows (protocol 7.3); on the test orbits both codes gave a radius for every selected linearly stable orbit, with a largest relative difference of 6.0e-11 with the directions of the text and of 0.27 % with the second code's own directions (tolerance 1.11 %; the second figure was read late, after the result was known; section 3.8).
20. **The recomputation: what was made late, and what it did not cover** (section 3.8). Parts (c) and (d) of protocol 13.5 (the second code with its own directions and its own linear stability quantities, and every bar again with those radii) were made after the conclusion had been called final and after the result was known; this stays a recorded departure from the registered order. Their script was changed once after an independent check, by the agent that then ran it and that knew the headline result by then; it was fixed by checksum before it was run on the test data, and the lines added by that change were read by no second agent. Not covered by the recomputation as a whole: no neighbour integrated again beyond the registered re-checks; the readings with no verdict that rest on resampling or on strata; the selection walk; m, the twist matrix, the twist status and the labeller's verdict on linear stability; scope conditions 1 and 2, with condition 3 formed again only with the K and m handed to the second code (`PARTS_C_D_REPORT.md`, sections 4.2 and 7). The two passes are two halves by two agents and not two full recomputations. Part (d) uses the arithmetic of the first pass, so an error shared by the first pass and the pipeline would not show there. Both codes use the same integrator package and the same preparation rows. The own-direction radii are one cloud with one seed.
21. **The record of the test.** `LOGBOOK.md`, which holds the registering lines of the manifest, of the seals and of the anchor, is not on the manifest. The guards of the pipeline look for a checksum anywhere in the text of the logbook; the line forms are procedure (protocol section 15, point 21).
22. **Numerics.** Planar orbits, displacements in the plane only, double precision, no interval arithmetic, 32 neighbours per rung. Nothing here is rigorous.

## 9. What is open, and what stays with the owner

**The budget.** The campaign allowed four iteration rounds and three openings of sealed data (`PROTOCOL.md`, section 8). Round 4 was the fourth and last iteration round (entry 24) and used no opening. No iteration round remains; two openings remain, and each is the owner's decision. `PROTOCOL.md`, section 8, says that when the budget is spent the campaign reports "not supported within this budget", and calls that a complete result. The round-4 protocol registers no sentence that carries those words to the outcome on one family (protocol section 16), and the budget is spent in its rounds and not in its openings. This report therefore does not apply those words to the outcome; it states what was found. Written after the result: in round 4 the campaign did not find a predicted radius, computed from one orbit, that met its registered bars on a family that played no part in building it; on the one such family tested, both registered forms were given the word "not met". No iteration round is left in which to test another. That no such quantity exists is not shown, and the test says nothing about other families. What rounds 1 to 3 reported stands as reported (`REPORT.md`; `REPORT_round3.md`): in rounds 1 and 2 a score that ranks orbits by the measured size of their regular region met its registered pass mark on one catalogue family that had been sealed until that test (rank correlation with the measured radius 0.84 on 141 sampled orbits; `REPORT.md`, section 2), and in round 3 the predicted radius met its registered bars on fresh orbits of the five sets drawn from families seen in development; each of these is a statement over 2,000 periods. The coordinator reports what was found, whatever it is (entry 24); what follows is the owner's to decide.

**What stays with the owner.**

1. **An independent human literature review.** Project policy requires it before any claim of novelty or originality. None has been made, and this report makes no such claim. Statements about how the families of this round relate to known constructions are made without one.
2. **Any opening of sealed catalogue data.** Two openings remain; none is planned. Section 1 says what an opening could add and what it could not.
3. **Commit and push of the campaign folder to the public repository.** No git command was run for this report. `REPORT.md`, section 7, describes what a commit would and would not carry.
4. **Whether a family that was not run is studied separately.** That would be new work outside this campaign. It has not been started. It is the owner's to ask for.
5. **Whether any further work is wanted at all.** Round 4 was the last round by entry 24. By the rule that entry 24 set for the orbits of rounds 1 to 3, the orbits measured in this test would count as development data for any later test; such a test would need new orbits and a new freeze (entry 43 records the decision: the orbits of the round-4 test sets and of the pilots are measured data, and any later use of them is development and not a test on fresh orbits).

**Questions that the test leaves open** (none of them is answered by a reading with no verdict).

- Whether either form, or another quantity computed from the orbit alone, gives the size of the regular region on a family that played no part in building it. On N2 the two registered forms did not.
- Why the forms missed the size bar on N2. The test was not built to say.
- The family of set N1, about which nothing is said.
- Longer horizons than 32,000 periods, and any statement about all time.
- Linearly stable orbits out of scope, systems without one dominant mass, and displacements out of the plane.

**What lies beside this report.** `results/registry.csv` holds 25 rows dated 2026-12-28: one for each of the 20 registered readings of round 4 with its outcome, and one each for bar W on N2 (not testable), for H3 and H4 (no bar), for set N1 (not run), for the conclusion and for the independent recomputation. `REPORT.md` has a short section on round 4 at its head. `REPLICATION.md`, section 10, has the commands. `REPORT_round4_result.md` is a short statement of the result for the owner, written by another AI agent on 28 December 2026; this report was written without it. The owner page under `experiments/099_report_page/` is built from that file; this report does not record its state.

**Repair of 28 December 2026.** Three further AI agents checked this report, the new section of `REPORT.md`, section 10 of `REPLICATION.md`, the registry rows, the owner text and the owner page (a check of facts against the record, a check of the owner text and page, and a check for statements that say more or less than was measured). The check of facts found no number, count, checksum or registered sentence of this report wrong, and one statement of time wrong (section 3.7, now corrected). One agent then repaired the wording of the texts where a check had found a statement wrong, misleading or unclear, and compared by script the numbers that this report and the owner text share. No number of a result changed in the repair.

**Update of 28 December 2026, after entries 43 and 44 of the logbook.** One further AI agent brought this report, the round-4 section of `REPORT.md`, section 10 of `REPLICATION.md`, the round-4 rows of the registry and the owner text up to date with the two entries. In this report the statements that parts (c) and (d) of protocol 13.5 had not been run were replaced by what entry 44 records (the header; section 1, first paragraph; section 3.8; limits 19 and 20; sections 10.1, 10.3 and 10.5); the sentence of section 1 on the words of entry 42 about form V now names the correction of entry 43; item 5 of the list above names the decision of entry 43; one sentence of section 10.4 about a second run was shortened; and section 11 was added. No number of a result changed. The numbers of parts (c) and (d) are those of entry 44 and of `PARTS_C_D_REPORT.md`. The agent compared the counts 204, 40, 3,468 and 13, the largest differences of part (c) and the conclusion under both readings with the JSON files beside that report, formed the four checksums that section 10.5 adds, and did not run the script of parts (c) and (d) again.

**Repair of the update, 28 December 2026.** Two further AI agents then checked the update: one the facts against the record, one the wording and what a reader would take from it. They returned 31 findings (3 "wrong", 10 "misleading", 8 "unclear", 10 minor). One more agent read each finding against the logbook, the report of parts (c) and (d), its README and the returns of its agents, found none that did not hold, and repaired the texts. In this report: the 3,468 cells of part (c) are now described as the values handed to the second code and not as quantities that it forms (section 3.8); the account of the late step names who changed its script, what was changed and what that agent knew (section 3.8; limit 20); the words "on the registered side" are replaced by what they mean (the header; section 1) or explained (section 3.8); the sentence on protocol 13.6 was rewritten (section 3.8); scope conditions 1 to 3 were added to what was not formed again (section 3.8; limit 20); the place of the 19 checksum checks in section 10.3 was corrected; one sentence of section 1 and section 11 no longer attach the factors 1.84 and 1.90, or the medians +0.264 and +0.278, to each of the five evaluations (they are those of evaluation 1; the bar was missed in all five); and section 11 was rewritten so that it states outcomes against registered bars, with the "Not met" of the primary statement of rounds 1 and 2 as plainly as the "Met". No number of a result changed. The script of parts (c) and (d) was not run again. When this paragraph was written, no further agent had checked the repair.

## 10. How to repeat it, and where everything is

### 10.1 Rules for a repetition

- **Never start `experiments/137_round4_test/r4_run.py`, `r4_analyse.py` or `r4_conclude.py` in the original campaign folder.** The test was run once, and `results/137_round4_test/test_run/` is its record; a start there writes into the record. Do not run a builder of `experiments/139_round4_freeze/` or write the manifest again. Everything in 10.2 reads and writes nothing. The commands of 10.3 read the record and write only into the folder given with `--out`, which must lie outside `results/137_round4_test/` and `results/141_round4_recompute/`; they may be run in the original folder. The steps of 10.4 are made in a copy of the campaign folder.
- `RFI_UNSEAL_LOCKBOX` is never set, and nothing under a `sealed/` folder is opened. Every command exports `PYTHONDONTWRITEBYTECODE=1` and calls `.env/bin/python -B`.
- The commands of 10.2 were run for this report on 28 December 2026 and gave the results stated. The commands of 10.3 and 10.4 are those of the README files named there, with the differences that step 1 of 10.4 states; the third command of 10.3, added with the update of 28 December 2026, is the first of the two commands of 28 December 2026 (`results/141_round4_recompute/parts_c_d/SCRIPT_SHA256_BEFORE_THE_TEST_RUN.txt`; `experiments/141_round4_recompute/PARTS_C_D_README.md`, sections 5 and 13), with another folder for `--out` and without the redirection of the console text. The writer of this report did not run them, and the third command was not run again for the update. The agent that checked the facts of this report states that it ran the two commands of 10.3 as written, with `--out` in a scratch folder: exit code 0 from both, the counts stated in 10.3, and no file under `results/` changed (its return; not repeated for the repair). A second run of the whole test in a copy has not been tried for round 4.

### 10.2 Verify the freeze, the seals and the record (read-only; from the campaign folder)

```
T=results/137_round4_test/test_run
shasum -a 256 -c ROUND4_FREEZE_MANIFEST.txt | grep -c ': OK$'        # 375
shasum -a 256 -c ROUND4_FREEZE_MANIFEST.txt | grep -vc ': OK$'       # 0
shasum -a 256 ROUND4_FREEZE_MANIFEST.txt; grep '^ROUND4 FREEZE MANIFEST SHA-256:' LOGBOOK.md      # equal; begins 7e341e61272e
shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256 | grep -c ': OK$'       # 136
shasum -a 256 PREPILOT_LOCK_ROUND4.md                                # dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5 (entry 29)
for s in K U4 N2 N3; do echo "$s $(head -9 $T/$s/predictions.sha256 | shasum -a 256 | cut -d' ' -f1)"; done
grep '^ROUND4 SEAL' LOGBOOK.md                                       # the four values above, in the same order: K, U4, N2, N3
shasum -a 256 $T/seals_anchor.json; grep '^ROUND4 ANCHOR SHA-256:' LOGBOOK.md                     # equal; begins d864abd7162c
shasum -a 256 $T/r4_conclusion.md $T/r4_conclusion.json $T/*/analysis/r4_analysis_*.json          # the values of 10.5 and of entry 42
.env/bin/python -B -c "
import json,hashlib
T='results/137_round4_test/test_run'
n=sum(hashlib.sha256(open(T+'/'+r['set']+'/'+r['file'],'rb').read()).hexdigest()==r['sha256'] for r in map(json.loads,open(T+'/chain.jsonl')))
print(n,'of 12 record files equal their line of chain.jsonl')"       # 12 of 12; the 12 checksums stand in entries 39 and 41
grep -c 'ROUND4_FREEZE_MANIFEST.txt, SHA-256 beginning' results/137_round4_test/manifest_checks/manifest_checks.txt   # 51
```

### 10.3 The independent recomputation again

Both programs read the record of the test and write into the folder given with `--out`. Give a new, empty folder outside `results/137_round4_test/`, so that the kept outputs of 28 December are not overwritten; `<OUT1>` and `<OUT2>` stand for two such folders. Before each run, `shasum -a 256` of the three programs must give the checksums of section 3.8. The third command below repeats parts (c) and (d) of protocol 13.5, which were first run late, after the result was known (section 3.8); `<OUT3>` is a third new, empty folder, which the script refuses when it lies inside the run folder, under `results/137_round4_test/` or under `experiments/`, and `shasum -a 256` of `parts_c_d.py` must give `5ca295b9583e5c642e41361895b588b075010b1082ae9b1043434a4b307c0444` (entry 44).

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
shasum -a 256 experiments/141_round4_recompute/recompute.py experiments/141_round4_recompute/rc_compare.py experiments/141_round4_recompute/raw_pass.py
.env/bin/python -B experiments/141_round4_recompute/raw_pass.py --run-folder results/137_round4_test/test_run --config experiments/137_round4_test/config_round4.json --manifest ROUND4_FREEZE_MANIFEST.txt --logbook LOGBOOK.md --out <OUT1>; echo "exit code $?"
.env/bin/python -B experiments/141_round4_recompute/recompute.py --run-folder results/137_round4_test/test_run --config experiments/137_round4_test/config_round4.json --manifest ROUND4_FREEZE_MANIFEST.txt --logbook LOGBOOK.md --out <OUT2> --compare; echo "exit code $?"
shasum -a 256 experiments/141_round4_recompute/parts_c_d.py
.env/bin/python -B experiments/141_round4_recompute/parts_c_d.py --run-folder results/137_round4_test/test_run --config experiments/137_round4_test/config_round4.json --out <OUT3> --workers 3; echo "exit code $?"
```

Expected: exit code 0 from all three. `<OUT1>/RAW_PASS_REPORT.md`, section 1: no cell differing and none out of place (152,393, 2,144, 504, 100,832 and 173 cells compared in its parts 2 to 6). `<OUT2>/comparison.md`: 894 numbers, 1,299 counts and 611 words compared, 0 differing. The reports carry the time of the run or the path of the run folder, so their checksums can differ from those of 10.5 while every number is equal. `<OUT3>/PARTS_C_D_REPORT.md`, section 1: for K, U4, N2 and N3 no status that differs, no orbit beyond T_text or T_own (largest differences 3.1e-12, 1.56e-13, 3.55e-11 and 6.04e-11 with the directions of the text; 0.2124 %, 0.1048 %, 0.1740 % and 0.2685 % with the second code's own directions), no decided bar on the other side and no changed word; findings 0, notes 0. Its section 2 has 19 checksum checks, each equal (the console prints "checksum checks: 19 made, 0 failed"). The kept report of 28 December 2026 has the SHA-256 `b38b1d9e8971490815c1afb37a0eadda4889a498275801bbc5994b0faa05f084` (entry 44). With the option `--rerun-second-code` the command also runs the second code again on the sealed inputs, which took about 8.5 minutes on 28 December 2026 (10:38:57 to 10:47:30 GMT). The three README files of `experiments/141_round4_recompute/` say what to read first in the outputs.

### 10.4 The whole test a second time, in a copy

The order of the test, each step with the file that gives its commands:

1. **The lists** (`experiments/131_round4_families/README.md`, section 10). The five test lists are generated from fixed seeds; `rebuild_check.py` builds every list again and compares it with the stored file byte for byte. On the campaign's machine the rebuild gave the stored bytes; on another machine this was not tried (protocol 6.1).
   ```
   .env/bin/python -B experiments/131_round4_families/rebuild_check.py --workers 2
   ```
   The command builds all eight lists again (five test lists and three pilot lists): about 2.5 CPU hours by the building times of the table of that README (8,963 CPU seconds in all), of which the N3 test list takes 2.0. It rewrites `results/131_round4_families/rebuild_check.json`, which stores the wall time and the number of workers and is one of the 136 files of the lock's checksum list: after it, `shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256` gives 135 of 136 in the copy, with that file as the one that differs. The manifest of the freeze does not list the file. The README gives `--workers 5`; the number of workers changes no list. This command was not run for this report; what it writes is stated from its code.
2. **The rule** (`experiments/132_round4_rule/README.md`, section 4; `experiments/136_round4_second_code/code/README.md`). The rule text `RULE_TEXT_ROUND4.md` defines both forms; the library `r4_rule.py` computes them; its tests are `test_r4_rule.py`. The second code `r4second.py` was written from the text alone.
   ```
   cd experiments/132_round4_rule && ../../.env/bin/python -B -m pytest -p no:cacheprovider -q test_r4_rule.py
   ```
3. **The test, stage by stage** (`experiments/137_round4_test/README.md`, section 3.2, which holds the whole block with its two helper functions `chk` and `r4`; `chk` checks the manifest before every start). In the copy, remove `results/137_round4_test/test_run/` and `results/137_round4_test/manifest_checks/` first. `M` is the checksum of the manifest from its registering line in the logbook, and `A` the checksum of `seals_anchor.json` of the new run.
   ```
   # step 0: the state of every set (expected: K, U4, N2, N3 run; N1 not run, 'gate')
   # step 1, for s in K U4 N2 N3 N1:
   r4 --set $s --stage predict --workers 4 && r4 --set $s --stage second_code --workers 3 && r4 --set $s --stage seal
   r4 --stage anchor
   # the hand check of the label columns; the seals and the anchor are entered in LOGBOOK.md before any neighbour run
   # step 2, for s in K U4 N2 N3 N1:
   r4 --set $s --stage neighbours --workers 8 --anchor $A && r4 --set $s --stage recheck --workers 8 --anchor $A && r4 --set $s --stage tables --anchor $A
   # for s in N2 N3 N1:
   r4 --set $s --stage horizon_plan --anchor $A
   r4 --stage cost --anchor $A
   # the checksums of the cost file and of the plan files are entered in LOGBOOK.md before the first long run
   # for s in N2 N3 N1:
   r4 --set $s --stage long --workers 8 --anchor $A && r4 --set $s --stage recheck_long --workers 8 --anchor $A && r4 --set $s --stage horizon_tables --anchor $A
   # step 3, for s in K U4 N2 N3 N1:
   r4 --set $s --stage analyse --anchor $A
   r4 --stage conclude --anchor $A
   ```
   The stages refuse unless the seal of the set and the checksum of the anchor stand in the `LOGBOOK.md` of the folder in which they run. If a second run on the campaign's machine and environment gives the seals of 28 December, they stand there already. On another machine the last digits of a predicted radius and the neighbour draws can differ; the seals then differ, the new seals and anchor must be entered in the logbook of the copy, and the run is a new sample of the neighbours: a replication of the test and not a repetition of its bytes, in which a statistic can fall on the other side of its bar. The analysis files record the absolute path of the config, so in a copy at another path their checksums differ from those of 10.5 even when every number is equal. The test took about 6.4 hours of wall time (01:43 to 08:06 GMT), with 8 worker processes in the job stages of step 2 and with 4 and 3 in stage 1; its main runs took 22.3 CPU hours and its long runs 20.4, without the re-checks (entries 39 and 41).
4. **The task texts of the agents.** `notes/workflow_tasks/` holds the orchestration script of every multi-agent run of round 4, with the task text that each agent received (the files whose names begin `rf-influence-round4-`).

### 10.5 Where everything is

| What | Where |
|---|---|
| The aims and rules of the round; every decision; the record of the run; the result; three corrections to the entry of the result; the late parts of the recomputation | `LOGBOOK.md`, entries 24 to 44 |
| What was fixed before the test | `PROTOCOL_ROUND4.md` (section 1 in short; 8 the bars; 9 words and patterns; 10 the horizon part; 14 what was seen before the freeze; 15 limits; 16 what each pattern means); `ROUND4_FREEZE_NOTES.md` (every difference from the lock); `PREPILOT_LOCK_ROUND4.md` |
| The rule | `experiments/132_round4_rule/RULE_TEXT_ROUND4.md`, `r4_rule.py`; the second code `experiments/136_round4_second_code/code/r4second.py` |
| The families and their lists | `experiments/131_round4_families/`; `results/131_round4_families/lists/` and `labels/` |
| The pipeline | `experiments/137_round4_test/` (`README.md`, `INTERFACE.md`, `config_round4.json`) |
| The result | `results/137_round4_test/test_run/r4_conclusion.md` and `.json`; per set `<S>/analysis/r4_analysis_<S>.md` and `.json` |
| The tables per orbit | `results/137_round4_test/test_run/<S>/orbit_table.csv`, `share_curves.csv`, `predictions.csv`, `selection.json`; for N2 and N3 also `horizon_table.csv`, `horizon_neighbours.csv`, `share_curves_long.csv`, `horizon_plan.json` |
| The raw records | `results/137_round4_test/test_run/<S>/neighbours.jsonl`, `recheck_tol.jsonl`; for N2 and N3 `neighbours_long.jsonl`, `recheck_long.jsonl`; their checksums in `chain.jsonl` and in entries 39 and 41 |
| The kept manifest checks and console output of every start | `results/137_round4_test/manifest_checks/` |
| The independent recomputation | `experiments/141_round4_recompute/` (three README files: `README.md`, `RAW_PASS_README.md`, `PARTS_C_D_README.md`); `results/141_round4_recompute/test_run/` and `raw_pass/test_run/`; for parts (c) and (d), made late, `parts_c_d/test_run/`, with the returns of the three agents in `results/141_round4_recompute/returns_wf_1b6d0522-995_parts_c_d.json` |
| The gate and the pilots | `results/133_round4_pilot/pilot/` |
| The simulations | `results/134_round4_sims/` |
| One row per registered reading | `results/registry.csv`, the 25 rows dated 2026-12-28 |

**Checksums** (SHA-256, formed for this report on 28 December 2026 with `shasum -a 256`; the values of the conclusion and of the four analysis files equal those of entry 42, and those of `parts_c_d.py` and of `PARTS_C_D_REPORT.md` equal those of entry 44; the checksums of the manifest, of the seals and of the anchor are given with their first 12 digits, and stand in full in their registering lines of entries 36 and 38):

| Group | File | SHA-256 |
|---|---|---|
| The conclusion | `results/137_round4_test/test_run/r4_conclusion.md` | `4b2e1ca802719108751a87839525b437c23f195b4d9167e927b8a513b6a56fd5` |
| The conclusion | `results/137_round4_test/test_run/r4_conclusion.json` | `aad4cd18e62116f5a52798aabacb22fca732c6163f12527215a0b2d13aa34504` |
| The analysis files | `results/137_round4_test/test_run/N2/analysis/r4_analysis_N2.json` | `191ca5f6424fa29c50cf459148642cc12d3e263513d8d295fc420597323d469a` |
| The analysis files | `results/137_round4_test/test_run/N2/analysis/r4_analysis_N2.md` | `bfbf314d707873e689fa426097af2f9846bb7a659f5496d035d13d5548885aba` |
| The analysis files | `results/137_round4_test/test_run/N3/analysis/r4_analysis_N3.json` | `d6f5771c112ccb94e3aa677b05305735de07a95d8f54aa9941d69ff21a49f60e` |
| The analysis files | `results/137_round4_test/test_run/N3/analysis/r4_analysis_N3.md` | `278824b6663c9e497c3b8a8f6ec4301927b24bff51e309d1bd61c2d857672b19` |
| The analysis files | `results/137_round4_test/test_run/K/analysis/r4_analysis_K.json` | `51bff7943054f41ba3f492fa95c44b545adb05552e0e4cd61b16f767d333cab3` |
| The analysis files | `results/137_round4_test/test_run/K/analysis/r4_analysis_K.md` | `9d48eb94c529e3b2b61391b0560cc71ac34b0b0428d065241222ce6262b94622` |
| The analysis files | `results/137_round4_test/test_run/U4/analysis/r4_analysis_U4.json` | `041d3f8df6cc83f4f4d9040a08f9d303e0624efb9e6b05d1d31a2ac7c1f5fbfc` |
| The analysis files | `results/137_round4_test/test_run/U4/analysis/r4_analysis_U4.md` | `b8a62185b9516b3383592d8fcbbfa4f95fa57f9ee5413dfe3b60e27632355a7b` |
| Tables per orbit | `results/137_round4_test/test_run/N2/orbit_table.csv` | `7d558406ba9aad0cf4e7c4a3c3e273a8e2f0ea10ba7e025e26219bb0b7fb3267` |
| Tables per orbit | `results/137_round4_test/test_run/N2/share_curves.csv` | `2e6fd6f31dca04e4d064cae9d5b96d4afe2c44f4eeed7e7a5ac378ae96144a91` |
| Tables per orbit | `results/137_round4_test/test_run/N2/predictions.csv` | `5c675f72df591d35daf2afe0010c6db98a6b5feb7d69228daad8551fde4e3bfc` |
| Tables per orbit | `results/137_round4_test/test_run/N2/selection.json` | `3cb7d37b3d4db2fa1757cdb7002f3108a0d6bade54a02c00429381cb6a53e22a` |
| Tables per orbit | `results/137_round4_test/test_run/N3/orbit_table.csv` | `708729aaa37fa6178fb7ee64a74294fd1cd99c66de91c8e53c2e3cb4875adbe6` |
| Tables per orbit | `results/137_round4_test/test_run/N3/share_curves.csv` | `98a785d09d49e5563766e248b1b0866eeb0ea42839d81414f5d595c0e9dd4ba8` |
| Tables per orbit | `results/137_round4_test/test_run/N3/predictions.csv` | `181b3deb75568ef8540d9ebe8f37ec9aa90788a11c632b3e9cffcdec584da77e` |
| Tables per orbit | `results/137_round4_test/test_run/N3/selection.json` | `6792100316bbc4172c9a55adf522d5e6079efb7d0fb37ae443308d4084ddb15b` |
| Tables per orbit | `results/137_round4_test/test_run/K/orbit_table.csv` | `b8573d274feda41f662baa466d0023a246199eac2246ac0f860863e6495ae360` |
| Tables per orbit | `results/137_round4_test/test_run/K/share_curves.csv` | `eb06928cc8fc7cc29339dca7a4410289d7d9e2013211a537a7af3e28794413a7` |
| Tables per orbit | `results/137_round4_test/test_run/K/predictions.csv` | `28b4ddbde39506954ee187af0d1ff34d3524eacbbbabc4e888715f81066c151b` |
| Tables per orbit | `results/137_round4_test/test_run/K/selection.json` | `e9f0ab805ed78c3628fc555964f74bb817ec45fa2fb911be029453a9f5c65384` |
| Tables per orbit | `results/137_round4_test/test_run/U4/orbit_table.csv` | `a725c5d935598c6472cf9e7ef327fa0b9835defe7a0c394fc74c0e60ba723884` |
| Tables per orbit | `results/137_round4_test/test_run/U4/share_curves.csv` | `5ce477e921adad978584d552977bdf923c0478c747a48f062187da50f3f7f53a` |
| Tables per orbit | `results/137_round4_test/test_run/U4/predictions.csv` | `9962df4033b4582eedc80da376f96117ca19b8736e0fbd5baad837c2b6585fc2` |
| Tables per orbit | `results/137_round4_test/test_run/U4/selection.json` | `ecb07c04f996b91fe5a82180524fd32665cea3742fdbd265ff2d511bb660217b` |
| Horizon tables and plans | `results/137_round4_test/test_run/N2/horizon_table.csv` | `387df73cbe937967793628abbc22b634d08d00e7e846d4e07cfc1441ee89870e` |
| Horizon tables and plans | `results/137_round4_test/test_run/N2/horizon_neighbours.csv` | `743141036af8ec140de5971bdc74d35d3ea3f042b8ce9e4ea76c0a630da2e38e` |
| Horizon tables and plans | `results/137_round4_test/test_run/N2/share_curves_long.csv` | `b76cf8dbf8ebb153fa3e3fbf91afd91c1c0836d20dcd11aa8361a867166153ac` |
| Horizon tables and plans | `results/137_round4_test/test_run/N2/horizon_plan.json` | `756e380021322e032a1d9ad7a22a41ec075b8d231af9b64eb53619987a11cb83` |
| Horizon tables and plans | `results/137_round4_test/test_run/N3/horizon_table.csv` | `241bbad9a6f82ff5257d8a2547be87f6ff5c026d66769a8b08cce489a7908318` |
| Horizon tables and plans | `results/137_round4_test/test_run/N3/horizon_neighbours.csv` | `83bd0c4b2230a83936ea847764a1dec71f8525bf0d9515b98c39e569dd19773e` |
| Horizon tables and plans | `results/137_round4_test/test_run/N3/share_curves_long.csv` | `ba82845183632e1d31617a6e1ecc8a432f2de109f1b67f9199bf954baaf8230a` |
| Horizon tables and plans | `results/137_round4_test/test_run/N3/horizon_plan.json` | `56f5c57b7306c79b85cf0c1e361edff4ac0b2106b92e328de878efd3551b4176` |
| Run record | `results/137_round4_test/test_run/chain.jsonl` | `1c74a79eb8a04a60280183806d7ae545c2a88ec4f4ecca799cbb4de4e0d8c98d` |
| Run record | `results/137_round4_test/test_run/cost_after_main.json` | `1ff786e5b076860bf447667531aad311a5d0f5bf7942bf99760173ffc4ccba9b` |
| Run record | `results/137_round4_test/test_run/N1/not_run.json` | `49b2e6d2b52a0fc6151a673b04c6682fbfc24fd930abf567e5f1c3db85ce0b14` |
| Run record | `results/137_round4_test/manifest_checks/manifest_checks.txt` | `e39ff5127abb93b0695c6e6a2a29d92f411a92141546489a1540eda9f878b2d8` |
| Run record | `results/137_round4_test/manifest_checks/console_output.txt` | `fd87a237c30b126a9b86ef1a5b696c2c88b528354edb8c7e1ca5b2f1ba2ff5b4` |
| Registered documents | `PROTOCOL_ROUND4.md` | `56f21a4c6ca73918b43298ed95924c74d0fff1319dc2a26a775c297ea834c5e5` |
| Registered documents | `ROUND4_FREEZE_NOTES.md` | `78b6927b369509659f49df7b448d32399cd51aaeb819ebd1631f35db2554fd12` |
| Registered documents | `PREPILOT_LOCK_ROUND4.md` | `dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5` |
| Registered documents | `PREPILOT_LOCK_ROUND4.sha256` | `3d83c96bccc58ed83c59fa2287bf910ff6334d7743163b7e2ae7959c7c32a9b8` |
| Registered documents | `experiments/137_round4_test/config_round4.json` | `8907d2e53e57484e45518a88d3c3120cc47d09367e9fa0fcabc29bae02d54268` |
| Registered documents | `experiments/132_round4_rule/RULE_TEXT_ROUND4.md` | `6b08080058233e169f294f9169b7283d13c2f8249d03df922f0bcf37069a1125` |
| Registered documents | `experiments/132_round4_rule/r4_rule.py` | `6f0c8e87d1cdefdc9433aa9da198635800ad6ca29846c3d73cdf66237e72e360` |
| Registered documents | `experiments/136_round4_second_code/code/r4second.py` | `94ed0627492536f66c2e7391ce90b5dfcc9becd6bff4cc60473b365f0a7143c1` |
| The recomputation | `experiments/141_round4_recompute/recompute.py` | `18fc9f33fb8c58eb3094873b728cd5b4002fff33c7e967f5b23eab08a504c2e4` |
| The recomputation | `experiments/141_round4_recompute/rc_compare.py` | `70c56e25962498d19ba51170e10e1c5c2094b7e3ecf3762c114c2774ee2a3ad6` |
| The recomputation | `experiments/141_round4_recompute/raw_pass.py` | `555639f6f6de1d7b3ab7b4b8a1dfbe85b95438dd958d1bf5422d7047c03358b4` |
| The recomputation | `results/141_round4_recompute/test_run/comparison.md` | `203ff01763905bef92b8fb3d8788a90c6abac82e9f831837e958fc2523efe82f` |
| The recomputation | `results/141_round4_recompute/test_run/comparison.json` | `3b855343e9c2acc467bf5ccf70003de4fb721f5e11ccc308c8497f301bdb8c83` |
| The recomputation | `results/141_round4_recompute/test_run/recompute_conclusion.json` | `611e41c2b6aa83fea15fa669deaa4cd977d3af0b4468b32398946d21e985a33b` |
| The recomputation | `results/141_round4_recompute/raw_pass/test_run/RAW_PASS_REPORT.md` | `1d0997fccf4ccd207a50e9cf3e115241ea2ad7cb50dd3076a57febc18ff6b12a` |
| The recomputation | `results/141_round4_recompute/raw_pass/test_run/raw_pass_run.json` | `6355f94d3f7f59c2eeecef3c0323c3efc151717b30eb17c5479c4620aca47e23` |
| The recomputation, parts (c) and (d), made late | `experiments/141_round4_recompute/parts_c_d.py` | `5ca295b9583e5c642e41361895b588b075010b1082ae9b1043434a4b307c0444` |
| The recomputation, parts (c) and (d), made late | `results/141_round4_recompute/parts_c_d/test_run/PARTS_C_D_REPORT.md` | `b38b1d9e8971490815c1afb37a0eadda4889a498275801bbc5994b0faa05f084` |
| The recomputation, parts (c) and (d), made late | `results/141_round4_recompute/parts_c_d/test_run/parts_c_d_conclusion.json` | `904b70a1361fe7a26be01519dd34358f9f2c00c79928506fabcc39d8dac39097` |
| The recomputation, parts (c) and (d), made late | `results/141_round4_recompute/parts_c_d/SCRIPT_SHA256_BEFORE_THE_TEST_RUN.txt` | `7b5220092a2665168cc2d41f93d21526c6d9ff26e95812985dbc18294956024d` |
| Gate and pilots | `results/133_round4_pilot/pilot/N1/GATE_RESULT.md` | `2d3a30b71657fbcf9b2b521ee2d3a3012dbed2ba5b54511682a961775c6368c3` |
| Gate and pilots | `results/133_round4_pilot/pilot/N1/gate_result.json` | `b6233551954337a996bba9ea064bc125a1b889dc5fb79d6d3da6ef34a15a00ae` |
| Gate and pilots | `results/133_round4_pilot/pilot/LADDER_RESULT.md` | `f3a1a6401a5e0db5a5e708a6d3b09d4eb70252cee3f18f83b25303dee5f6f82f` |
| Gate and pilots | `results/133_round4_pilot/pilot/ladder_result.json` | `19187c76ad20de42ad5b93f4fdf57f2d6b06d4f159562c2df3c5fa26cd59facb` |
| Gate and pilots | `results/133_round4_pilot/pilot/COST_RESULT.md` | `40cea8305083e3ee012eb351fc8165eb2accd867661b69b244566ab230f1c4d8` |
| Gate and pilots | `results/133_round4_pilot/pilot/cost_result.json` | `d06d5fc6b06a07e51c28fb5c874f9d00cf743e57ab713c7824f95896a8a19cec` |
| Freeze | `ROUND4_FREEZE_MANIFEST.txt` (375 lines) | begins `7e341e61272e`; in full in the registering line of entry 36 |
| Seals | seal of set K (the SHA-256 of the first nine lines of `results/137_round4_test/test_run/K/predictions.sha256`) | begins `eb025852e682`; in full in the registering line of entry 38 |
| Seals | seal of set U4 (the SHA-256 of the first nine lines of `results/137_round4_test/test_run/U4/predictions.sha256`) | begins `1fa0e12b1c64`; in full in the registering line of entry 38 |
| Seals | seal of set N2 (the SHA-256 of the first nine lines of `results/137_round4_test/test_run/N2/predictions.sha256`) | begins `c0e9c5b35d2c`; in full in the registering line of entry 38 |
| Seals | seal of set N3 (the SHA-256 of the first nine lines of `results/137_round4_test/test_run/N3/predictions.sha256`) | begins `2b25788208bd`; in full in the registering line of entry 38 |
| Seals | `results/137_round4_test/test_run/seals_anchor.json` (the anchor) | begins `d864abd7162c`; in full in the registering line of entry 38 |

## 11. The campaign in one page

*The coordinator's summary of the whole campaign, written after the result of round 4 was known. Registered sentences stand in quotation marks after the words "Registered outcome" or "the registered sentences read"; the verdict words of rounds 1 and 2 ("Met", "Not met", "Uninformative") are those of `REPORT.md`, section 2. Everything else was written after the result.*

**The question.** The owner asked for a quantity that can be written symbolically, is computed from one repeating three-body orbit, and predicts which such orbits stay "regular forever" (`CHARTER.md`; `REPORT.md`, section 1). A measurement can show only "regular over a stated number of periods". The campaign therefore tested statements of that kind, each against thresholds ("bars") fixed before its test.

**What was done.**

- *Rounds 1 and 2* (`REPORT.md`, sections 1 to 3). Four statements that can fail were tested on a catalogue family whose data on linear stability had been locked away until the test. The primary statement, that linear stability as a yes/no score predicts whether an orbit's neighbours are regular, had the verdict "Not met". The statement that a score computed from one orbit alone ranks orbits by the measured radius of their regular region better than the linear stability margin does had the verdict "Met" (registered score S4: rank correlation 0.84, against -0.05 for the margin, on 141 sampled linearly stable orbits). Of the other two statements one was "Not met" and one was "Uninformative".
- *Round 3* (`REPORT_round3.md`, section 1). One rule that predicts the radius itself, from the orbit alone, was tested on six sets of fresh orbits. Registered outcome: on the five sets from families seen in development the rule "met every registered bar"; the one set from a family not seen in development was uninformative, "so that nothing is said about transfer".
- *Round 4* (this report). Two forms of that rule, the round-3 form (form R) and a form changed in hindsight on the outcomes of round 3 (form V), were tested on four sets of fresh orbits; one set, N2, came from a family that played no part in building the rule. A fifth set, N1, was not run; the registered sentence of section 1 says why. Registered outcome: "Neither registered form reached the registered mark for transfer (pattern F, one set; pattern F, one set). The campaign names no rule." The mark for transfer is the registered condition under which the campaign names a form as its rule; "pattern F, one set" is the registered name of the case in which one set from a family that played no part gave a result (section 2).

**What met its registered bars.** In round 3 the rule met its registered bars on fresh orbits of the families it was built on; the one set from a family not seen in development was uninformative. The rule gives, from one orbit alone, a predicted size of the region around the orbit in which at least half of the neighbours (motions started slightly displaced from it) are regular over 2,000 periods. In rounds 1 and 2 a score met its registered pass mark for ranking orbits by that size on one family; the primary statement of that test was not met.

**What did not, and what was not found.** In round 4, on the one family tested that the rule was not built on, the rule did not meet its registered size bar. At the median the predicted radius was smaller than the measured one by a factor 1.84 (form R) and 1.90 (form V) in the first of the five registered evaluations, where the bar allows 1.78, and the bar was missed in all five (section 1). The campaign therefore names no rule. No quantity that predicts "regular forever" was found. For the 48 orbits followed to 32,000 periods the registered sentences read: "the losses shrank over the horizons measured. They did not stop." and "Nothing was measured beyond 32,000 periods. No measurement of this campaign bears on all time." (section 5).

**What this does not show.** It does not show that no such quantity exists. It says nothing about families that were not tested. A "not met" does not say why (section 8). The negative result is about one family, at one horizon, against the registered bars.

**What a reader can reuse.**

- The design of a registered test (`PROTOCOL_ROUND4.md`; terms in section 2): a lock and a freeze (files fixed by checksum before the pilots and before the test), seals (checksums that fix the predictions before any neighbour is run), and bars, patterns and sentences fixed in advance.
- The lists of orbits and the programs that generate them (`experiments/131_round4_families/`; `results/131_round4_families/lists/`). The orbits of the round-4 test sets and of the pilots are measured data from now on: a later use of them is development, not a test on fresh orbits (entry 43).
- The pipeline (`experiments/137_round4_test/`), the two prediction programs (`experiments/132_round4_rule/`; `experiments/136_round4_second_code/code/`) and the recomputation programs (`experiments/141_round4_recompute/`).
- The label that calls a neighbour regular or not regular (label v2; section 2; `experiments/100_label_repair/label_v2.py`).
- The records: `LOGBOOK.md`, `results/registry.csv`, the raw records of every neighbour run (section 10.5) and `REPLICATION.md`.

**What stays the owner's decision** (section 9). Whether any further work is wanted; the independent human literature review, without which no claim of novelty is made; any opening of sealed catalogue data (two remain; none is planned); commit and push of the campaign folder.

The campaign was designed, run, checked and reported by AI agents, and no mathematician or statistician has reviewed it. One registered step of the round-4 recomputation was made late, after the result was known; with it no bar changed its outcome, and the lateness stays a recorded departure from the registered order (section 3.8).

## Appendix A. Where every number of section 1 comes from

Every number that section 1 gives from the result files, with its file and its key. A key is written with "/" between its parts; a number between two "/" is a position in a list, counted from 0; "min:" and "max:" mean the lowest and the highest value over the positions marked "*"; The values are printed with the number of digits that the text uses. The same sources hold for the round-4 section of `REPORT.md`. Aliases of the files: A_<S> is `results/137_round4_test/test_run/<S>/analysis/r4_analysis_<S>.json`; CON is `results/137_round4_test/test_run/r4_conclusion.json`.

| Number | File | Key |
|---|---|---|
| 64 | A_N2 | `counts/deciding_scored` |
| 64 | A_N3 | `counts/deciding_scored` |
| 32 | A_K | `counts/deciding_scored` |
| 32 | A_U4 | `counts/deciding_scored` |
| not met | A_N2 | `forms/R/word` |
| not met | A_N2 | `forms/V/word` |
| size only: order tested and missed | A_N3 | `forms/R/word` |
| size only: order tested and missed | A_N3 | `forms/V/word` |
| +0.264 | A_N2 | `forms/R/T1/evaluations/0/m_low` |
| +0.259 | A_N2 | `min:forms/R/T1/evaluations/*/m_low` |
| +0.269 | A_N2 | `max:forms/R/T1/evaluations/*/m_low` |
| +0.278 | A_N2 | `forms/V/T1/evaluations/0/m_low` |
| +0.273 | A_N2 | `min:forms/V/T1/evaluations/*/m_low` |
| +0.283 | A_N2 | `max:forms/V/T1/evaluations/*/m_low` |
| +0.229 | A_N3 | `forms/R/T1/evaluations/0/m_low` |
| +0.224 | A_N3 | `min:forms/R/T1/evaluations/*/m_low` |
| +0.234 | A_N3 | `max:forms/R/T1/evaluations/*/m_low` |
| +0.244 | A_N3 | `forms/V/T1/evaluations/0/m_low` |
| +0.239 | A_N3 | `min:forms/V/T1/evaluations/*/m_low` |
| +0.249 | A_N3 | `max:forms/V/T1/evaluations/*/m_low` |
| 0.34 | A_N2 | `spread/s` |
| -0.129 | A_N2 | `forms/R/T2/evaluations/0/difference` |
| -0.145 | A_N2 | `forms/V/T2/evaluations/0/difference` |
| -0.062 | A_N3 | `forms/R/T2/evaluations/0/difference` |
| -0.066 | A_N3 | `forms/R/T2/lowest` |
| -0.062 | A_N3 | `forms/R/T2/highest` |
| -0.070 | A_N3 | `forms/V/T2/evaluations/0/difference` |
| -0.074 | A_N3 | `forms/V/T2/lowest` |
| -0.070 | A_N3 | `forms/V/T2/highest` |
| -0.114 | A_N2 | `forms/R/T3/evaluations/0/difference` |
| -0.129 | A_N2 | `forms/V/T3/evaluations/0/difference` |
| -0.141 | A_N3 | `forms/R/T3/evaluations/0/difference` |
| -0.145 | A_N3 | `forms/R/T3/lowest` |
| -0.141 | A_N3 | `forms/R/T3/highest` |
| -0.148 | A_N3 | `forms/V/T3/evaluations/0/difference` |
| -0.152 | A_N3 | `forms/V/T3/lowest` |
| -0.148 | A_N3 | `forms/V/T3/highest` |
| -0.097 | A_K | `control/R/evaluations/0/median_x` |
| +0.015 | A_K | `control/V/evaluations/0/median_x` |
| +0.086 | A_U4 | `C/evaluations/0/difference` |
| +0.078 | A_U4 | `C/lowest` |
| +0.086 | A_U4 | `C/highest` |
| 1.84 | A_N2 | `forms/R/T1/factor` |
| 1.90 | A_N2 | `forms/V/T1/factor` |
| 54 | A_N2 | `forms/R/cap_binds_orbits` |
| 47 | A_N2 | `forms/V/cap_binds_orbits` |
| 185 | A_N2 | `no_verdict/forms_evaluation_1/R/right` |
| 181 | A_N2 | `no_verdict/forms_evaluation_1/V/right` |
| 255 | A_N2 | `counts/near_pairs` |
| 218 | A_N2 | `C0/near_pairs_right` |
| 185 | A_N3 | `no_verdict/forms_evaluation_1/R/right` |
| 183 | A_N3 | `no_verdict/forms_evaluation_1/V/right` |
| 256 | A_N3 | `counts/near_pairs` |
| 201 | A_N3 | `C0/near_pairs_right` |
| 214 | A_N2 | `opponent/right` |
| 221 | A_N3 | `opponent/right` |
| 213 | A_U4 | `no_verdict/forms_evaluation_1/V/right` |
| 192 | A_U4 | `no_verdict/forms_evaluation_1/R/right` |
| 244 | A_U4 | `counts/near_pairs` |
| -0.016 | A_N2 | `no_verdict/paired_difference_V_minus_R/difference` |
| -0.008 | A_N3 | `no_verdict/paired_difference_V_minus_R/difference` |
| 106 | A_K | `no_verdict/forms_evaluation_1/V/right` |
| 104 | A_K | `no_verdict/forms_evaluation_1/R/right` |
| 128 | A_K | `counts/near_pairs` |
| +0.016 | A_K | `no_verdict/paired_difference_V_minus_R/difference` |
| -0.043 | A_N2 | `no_verdict/intervals/orbits/paired_difference_V_minus_R/0` |
| +0.012 | A_N2 | `no_verdict/intervals/orbits/paired_difference_V_minus_R/1` |
| -0.039 | A_N3 | `no_verdict/intervals/orbits/paired_difference_V_minus_R/0` |
| +0.027 | A_N3 | `no_verdict/intervals/orbits/paired_difference_V_minus_R/1` |
| -0.039 | A_K | `no_verdict/intervals/orbits/paired_difference_V_minus_R/0` |
| +0.062 | A_K | `no_verdict/intervals/orbits/paired_difference_V_minus_R/1` |
| 48 | CON | `horizon/H1/n` |
| 31 | CON | `horizon/H1/smaller` |
| 16 | CON | `horizon/H1/equal` |
| 1 | CON | `horizon/H1/larger` |
| -0.014 | CON | `horizon/H1/M` |
| 88 | CON | `horizon/H2/N1` |
| 54 | CON | `horizon/H2/N2` |
| 0.61 | CON | `horizon/H2/q` |
| 0.43 | CON | `horizon/H2/interval/0` |
| 0.85 | CON | `horizon/H2/interval/1` |
| 63 | A_N2 | `counts/selection_counts/of_them_out_of_scope` |
| 156 | A_N2 | `counts/selection_counts/linearly_stable_candidates_examined` |
| 27 | A_N3 | `counts/selection_counts/of_them_out_of_scope` |
| 91 | A_N3 | `counts/selection_counts/linearly_stable_candidates_examined` |
| 0 | A_K | `counts/selection_counts/of_them_out_of_scope` |
| 32 | A_K | `counts/selection_counts/linearly_stable_candidates_examined` |
| 0 | A_U4 | `counts/selection_counts/of_them_out_of_scope` |
| 94 | A_U4 | `counts/selection_counts/linearly_stable_candidates_examined` |
| 12 | A_N2 | `no_verdict/hierarchical_members/measured` |
| 0.97 | CON | `horizon/H1/factor` |

**Numbers of section 1 that are registered values and not results** (each stands in the protocol at the place named):

| Number | What | Where it is registered |
|---|---|---|
| 2,000 periods | the registered horizon of every bar | protocol 4.3 |
| 32,000 periods; 48 orbits (24 of N2 and 24 of N3); 8,000 periods | the horizon part | protocol 10.1, 10.4 |
| 0.25; factor 1.78 | bar T1 | protocol 8.1, 2 |
| +0.03; 0.5 decades | bar T2 | protocol 8.1 |
| +0.06; -0.06; band 0.06 | bar T3 | protocol 8.1, 8.4 |
| 0.20 | the control check on K | protocol 8.6 |
| +0.03 | bar C | protocol 8.6 |
| a tenth (0.10) | bar W | protocol 8.5 |
| 0.05 dex | the limit of H1 | protocol 10.3 |
| 1.41 | the cap constant | protocol 3.3 |
| 0.9 of the mass | every set | protocol 6.7 |
| five evaluations | every bar that reads a predicted radius | protocol 7.1 |
| 2:1, 3:1, 3:2; 1:1 | the resonances of N3 and of N2 | protocol 1, 6.1 |
| four iteration rounds | the budget | `PROTOCOL.md` section 8 |
| 19 of 768, fails from 16 | the gate, in the registered sentence | protocol 5.2; `gate_result.json` |

## Appendix B. The conclusion file of the frozen script, reproduced unchanged

`results/137_round4_test/test_run/r4_conclusion.md`, SHA-256 `4b2e1ca802719108751a87839525b437c23f195b4d9167e927b8a513b6a56fd5` (entry 42), copied by script between the two lines of four tildes below, byte for byte. The long lines in backticks are the whole numbers of the horizon conditions and the reading H4 as the script prints them.

~~~~
# Round 4: the conclusion of the test

Script r4_conclude 1.2 (27 December 2026); statistics r4_stats 1.1 (27 December 2026); sentences r4_sentences 1.3 (27 December 2026). The verdicts are those of the script; a conclusion is final only after the independent recomputation.

## Sets

| Set | Run | Form R: word (class) | Form V: word (class) |
|---|---|---|---|
| K | yes | - | - |
| U4 | yes | - | - |
| N2 | yes | not met (X) | not met (X) |
| N3 | yes | size only: order tested and missed (O-) | size only: order tested and missed (O-) |
| N1 | no: gate | - | - |

## Patterns over the not-seen sets N1 and N2

Form R: pattern F, one set; mark for transfer not reached.

Only one set of a family that played no part gave a level for form R: N2, where it was given the word 'not met'. Set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16); nothing is said about its family. A statement about one family is not a statement about families in general.

Form V: pattern F, one set; mark for transfer not reached.

Only one set of a family that played no part gave a level for form V: N2, where it was given the word 'not met'. Set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16); nothing is said about its family. A statement about one family is not a statement about families in general.

## Combination

Case: neither; rule that the campaign names: none.

Neither registered form reached the registered mark for transfer (pattern F, one set; pattern F, one set). The campaign names no rule.

Two forms were read against the same bars on the same orbits; this raises the chance that at least one of them reaches a word by sampling alone, at most to twice the chance of one form, and not at all where the two forms give the same radius; no correction was made.

## Sentences of the sets

Set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16).

Set N2 (co-orbital orbits of the quasi-satellite type of one heavy and two light bodies in the 1:1 resonance; members in which the two light bodies stay nearer to each other than the heavy body is to their centre of mass were left out of the deciding orbits by a geometric rule fixed in advance, because the design counted that end of the family with the construction of set H at other masses; in a part of the members left out the two light bodies swing about each other and do not revolve): on 64 in-scope orbits measured after the freeze, over 2,000 periods. Form R, the round-3 form on the text-fixed cloud, did not have the registered size: median x +0.264; at the median the predicted radius was too strict by a factor 1.84 (bar: at most 1.78). On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family. Form V, the form changed in hindsight on the outcomes of round 3, did not have the registered size: median x +0.278; at the median the predicted radius was too strict by a factor 1.90 (bar: at most 1.78). On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family.

Set N3 (resonant orbits of one heavy and two light bodies; an extrapolation within the construction of set U: for two of its three resonances the recipe is, as far as the campaign knows without a literature review, the recipe of set U at much smaller masses and smaller period ratios; set U took no part in fixing form R; the sign rule of form V was found on set U; the outcomes of set U were known when this test was designed): on 64 in-scope orbits measured after the freeze, over 2,000 periods. Form R, the round-3 form on the text-fixed cloud, had the registered size (median x +0.229; bar: abs at most 0.25) and did not meet the order bar (difference to the best single radius in the share of near pairs right -0.062; bar: at least +0.03; standard deviation of the difference in simulation S1 at this size 0.046). On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family. Form V, the form changed in hindsight on the outcomes of round 3, had the registered size (median x +0.244; bar: abs at most 0.25) and did not meet the order bar (difference to the best single radius in the share of near pairs right -0.070; bar: at least +0.03; standard deviation of the difference in simulation S1 at this size 0.046). On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family. This set is an extrapolation within the construction of set U; it enters no statement about families that played no part in building the rule.

Every set: one body holds at least 0.9 of the mass; one solver, one pipeline, one kind of agent; regions chosen with linear stability data in view. A result reaches systems of one heavy and two light bodies and no further.

## W, C, K

Set K, linearly unstable orbits: of 136 (orbit, rung) pairs of 8 linearly unstable orbits measured over 2,000 periods, 0 had at least half of the neighbours regular (share 0.000; bar: at most 0.10): bar W met. Their multipliers ran from 1.31 to 15.1; weakly linearly unstable orbits can have regular neighbours over 2,000 periods.

By largest multiplier modulus (orbits; pairs; pairs at 1/2 or more), deciding nothing: below 1.01: 0; 0; 0; 1.01 to 1.1: 0; 0; 0; 1.1 to 2: 2; 34; 0; above 2: 6; 102; 0. Development figures of simulation S9 (rounds 1 to 3): below 1.01: 16 orbits, 125 pairs, 10; 1.01 to 1.1: 144, 1,327, 58; 1.1 or more: 286, 2,981, 0.

Set U4, linearly unstable orbits: of 184 (orbit, rung) pairs of 8 linearly unstable orbits measured over 2,000 periods, 0 had at least half of the neighbours regular (share 0.000; bar: at most 0.10): bar W met. Their multipliers ran from 1.1 to 2.36; weakly linearly unstable orbits can have regular neighbours over 2,000 periods.

By largest multiplier modulus (orbits; pairs; pairs at 1/2 or more), deciding nothing: below 1.01: 0; 0; 0; 1.01 to 1.1: 0; 0; 0; 1.1 to 2: 6; 138; 0; above 2: 2; 46; 0. Development figures of simulation S9 (rounds 1 to 3): below 1.01: 16 orbits, 125 pairs, 10; 1.01 to 1.1: 144, 1,327, 58; 1.1 or more: 286, 2,981, 0.

Set N2, linearly unstable orbits: bar W not testable: every linearly unstable orbit met in the list is a hierarchical member, and hierarchical members enter no verdict. Of 88 (orbit, rung) pairs of the 8 linearly unstable hierarchical orbits measured over 2,000 periods, 14 had at least half of the neighbours regular; this count enters no verdict.

By largest multiplier modulus (orbits; pairs; pairs at 1/2 or more), deciding nothing: below 1.01: 0; 0; 0; 1.01 to 1.1: 2; 22; 10; 1.1 to 2: 2; 22; 4; above 2: 4; 44; 0. Development figures of simulation S9 (rounds 1 to 3): below 1.01: 16 orbits, 125 pairs, 10; 1.01 to 1.1: 144, 1,327, 58; 1.1 or more: 286, 2,981, 0.

Set N3, linearly unstable orbits: of 224 (orbit, rung) pairs of 16 linearly unstable orbits measured over 2,000 periods, 2 had at least half of the neighbours regular (share 0.009; bar: at most 0.10): bar W met. Their multipliers ran from 1.0301 to 905; weakly linearly unstable orbits can have regular neighbours over 2,000 periods.

By largest multiplier modulus (orbits; pairs; pairs at 1/2 or more), deciding nothing: below 1.01: 0; 0; 0; 1.01 to 1.1: 4; 56; 0; 1.1 to 2: 9; 126; 2; above 2: 3; 42; 0. Development figures of simulation S9 (rounds 1 to 3): below 1.01: 16 orbits, 125 pairs, 10; 1.01 to 1.1: 144, 1,327, 58; 1.1 or more: 286, 2,981, 0.

Control U4 (fresh orbits of the prograde hierarchical family, development data since round 3 and the family on which the sign rule of form V was found; an in-family reading of the change of form, not a statement about transfer): on 32 fresh in-scope orbits, over 2,000 periods, the share of near pairs on which form V was right, minus that of form R, was +0.086 (bar: at least +0.03): bar C met.

Control K (elliptic Lagrange solutions, a seen family on which the cap constant was tuned; a control of the pipeline, not a statement about transfer): on 32 in-scope orbits, over 2,000 periods, the median x was -0.097 for form R and +0.015 for form V (bar: abs at most 0.20): control as expected for form R, as expected for form V.

## Horizon part (no horizon outcome enters a set verdict)

Families that enter: ['N2', 'N3']; left out: none; whole numbers of the conditions: `{"N1": {"set": "N1", "planned": 0, "letters": "", "not_run": true}, "N2": {"set": "N2", "planned": 24, "scored": 24, "L": 37, "E": 0, "R": 488, "C": 0, "d": 0, "files_present": true, "letters": "", "final_horizon": 32000}, "N3": {"set": "N3", "planned": 24, "scored": 24, "L": 109, "E": 0, "R": 480, "C": 0, "d": 0, "files_present": true, "letters": "", "final_horizon": 32000}}`

H1 sentence: PREPILOT_LOCK_ROUND4.md section 7 as built after LOGBOOK.md entry 27 (PL-52), with reading (vi) as widened by PL-61

Horizon, size: for 48 in-scope orbits of N2 and N3, followed with the same neighbours for 32,000 periods (16 times the registered horizon), the measured radius at 32,000 periods was smaller than at 2,000 periods for 31, equal for 16 and larger for 1; no orbit left its planned rungs. The median change was -0.014 dex (a factor 0.97), inside the registered limit of 0.05 dex. 2 of 48 of the orbits changed by more than 0.10 dex. Median per set: N2 +0.000 dex (24 orbits), N3 -0.027 dex (24 orbits); per band of turns of the slower rhythm: 20 to 40 turns -0.011 dex (20 orbits), more than 40 turns -0.015 dex (28 orbits). Label v2 becomes stricter as the horizon grows, because its chaos indicator has more time to cross its limit; a smaller radius at a longer horizon mixes a change of the motion with a change of what the indicator can detect.

Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was 54, against 88 between 2,000 and 8,000 (ratio 0.61, 95 % interval [0.43, 0.85]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the losses shrank over the horizons measured. They did not stop.

Horizon, inner region: of 2739 neighbours at no more than half of the measured radius that were regular at 2,000 periods, 8 were not regular at 32,000 periods.

Nothing was measured beyond 32,000 periods. No measurement of this campaign bears on all time.

H4 (no verdict): `{"N2": {"orbits": 24, "note": "no verdict; evaluation 1; near pairs among the planned rungs of each orbit", "2000": {"near_pairs": 96, "right_C0": 82, "opponent": "N", "right_opponent": 85, "radii_inside_the_planned_rungs": 24, "R": {"m_low": 0.2638467088594051, "m_high": 0.2638467088594051, "right": 71, "difference_to_C0": -0.11458333333333333, "difference_to_the_opponent": -0.14583333333333334}, "V": {"m_low": 0.2638467088594051, "m_high": 0.2638467088594051, "right": 68, "difference_to_C0": -0.14583333333333334, "difference_to_the_opponent": -0.17708333333333334}}, "32000": {"near_pairs": 96, "right_C0": 81, "opponent": "N", "right_opponent": 85, "radii_inside_the_planned_rungs": 24, "R": {"m_low": 0.256492319654974, "m_high": 0.256492319654974, "right": 73, "difference_to_C0": -0.08333333333333333, "difference_to_the_opponent": -0.125}, "V": {"m_low": 0.256492319654974, "m_high": 0.256492319654974, "right": 70, "difference_to_C0": -0.11458333333333333, "difference_to_the_opponent": -0.15625}}}, "N3": {"orbits": 24, "note": "no verdict; evaluation 1; near pairs among the planned rungs of each orbit", "2000": {"near_pairs": 96, "right_C0": 80, "opponent": "N", "right_opponent": 73, "radii_inside_the_planned_rungs": 24, "R": {"m_low": 0.21912091590803223, "m_high": 0.21912091590803223, "right": 68, "difference_to_C0": -0.125, "difference_to_the_opponent": -0.052083333333333336}, "V": {"m_low": 0.23140301173249156, "m_high": 0.23140301173249156, "right": 69, "difference_to_C0": -0.11458333333333333, "difference_to_the_opponent": -0.041666666666666664}}, "32000": {"near_pairs": 96, "right_C0": 79, "opponent": "N", "right_opponent": 74, "radii_inside_the_planned_rungs": 24, "R": {"m_low": 0.19012178649629533, "m_high": 0.19012178649629533, "right": 73, "difference_to_C0": -0.0625, "difference_to_the_opponent": -0.010416666666666666}, "V": {"m_low": 0.2035607094466501, "m_high": 0.2035607094466501, "right": 74, "difference_to_C0": -0.052083333333333336, "difference_to_the_opponent": 0.0}}}}`

~~~~
