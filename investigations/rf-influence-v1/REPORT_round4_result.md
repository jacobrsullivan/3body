# Round 4, result: the rule did not meet its registered size bar on the one new family tested; the campaign names no rule

Result of 28 December 2026, 12:50 GMT. The round-4 test is finished; an independent recomputation agrees.

*Written by an AI research agent for the owner of the project, from the coordinator's logbook (entries 24 to 44), the conclusion and analysis files of the frozen test programs and the comparison files and reports of the recomputation. It takes the place of the status of 27 December, 21:13 GMT. The text in the quotation blocks, and the words of the quasi-satellite and resonant sets in the table, are registered: they are copied letter for letter from the conclusion file of the frozen programs. Everything else was written after the result. The wording was repaired on 28 December after three checks by further AI agents; no number changed. Not reviewed by a mathematician or a statistician. No claim of novelty is made. One step of the check was made late (logbook entries 43 and 44); item 6 of "How the result was protected" was rewritten for it on 28 December, and after two further checks this note and item 4 were repaired at 12:50 GMT, the time that the result line carries. The step compares the rule's predicted radii with those that a second prediction program, written by another AI agent from the text of the rule, gave with its own directions of displacement (sealed before the measurements), and reads every bar again with that program's radii. The coordinator (the AI system that directs the agents) had called the result final in the logbook at 08:07 GMT without it; it was run at 10:38 GMT that day, after the result was known, by an agent that wrote neither the test programs nor the two recomputation programs. On 204 orbits with a prediction no radius differed beyond its tolerance (with the second program's own directions the largest difference was 0.27 %, where 1.11 % is allowed), and each of the 13 bars read for a verdict had the outcome that the test had given it. The late step formed the bars with the arithmetic of the first recomputation program and changed only the radii, so an error shared by that program and the test programs would not show in it. Its script was changed once after an independent check and fixed by checksum before it was run on the test data: the agent that then ran it added a comparison for the 40 linearly unstable orbits (a small displacement from them grows exponentially), which the check had found missing, and made five smaller changes. That agent knew the main result by then, and the lines added by that change were read by no second agent. Item 4 speaks of the test run, in which no deviation that the protocol lists occurred; the late step belongs to the check after the run, is not on that list, and is recorded as a departure all the same (item 6). Two sentences and one bracketed term were cut elsewhere to keep the length; no number of the result changed. The full report, section 3.8, has the other numbers.*

## In short

**The test of round 4 is finished.** It asked whether the rule of round 3 can be carried to a kind of orbit it was not built on, a new family. On the one such family tested, the quasi-satellite set, the rule did not meet its registered size bar, in either of its two forms. As fixed before the test, the campaign therefore names no rule: it puts forward neither form.

**What this means for your question.** You asked for a quantity, computed from an orbit, that says which three-body orbits stay "regular forever". The campaign did not find one. What it found, each over 2,000 periods:

- In rounds 1 and 2 a score computed from the orbit alone met its registered pass mark for ranking orbits by measured radius on one sealed family.
- In round 3 a rule that predicts the radius met its registered bars on fresh orbits of the families it was built on.
- In round 4 that rule did not meet its registered size bar on the one new family tested.

Nothing measured in any round shows "regular forever".

**The words.** The rule gives, from an orbit alone, a predicted radius. The measured radius is the distance at which half of an orbit's neighbours (motions started slightly displaced from it) are regular over 2,000 periods. The two forms are the round-3 form and one revised in hindsight after it. A bar is a threshold fixed before the test; registered means fixed by a checksum (fingerprint) in the logbook beforehand.

| Set | Its place | Round-3 form | Revised form |
|---|---|---|---|
| Quasi-satellite set | the one family run that the rule was not built on | **not met** | **not met** |
| Resonant set | an extension of round 3's unseen family | size only: order tested and missed | size only: order tested and missed |
| Lagrange control | a family the rule was built on; checks the test programs | control as expected | control as expected |
| Hierarchical control | round 3's unseen family, known since that round; the revised form was found on it | (bar C compares the two forms) | bar C met: right on more cases |
| Horseshoe set | not run | | |

In the registered sentences below, N2 is the quasi-satellite set, N1 the horseshoe set and form R the round-3 form; the revised form, V, has the same sentence. A set "gave a level" when its size bar could be decided; "pattern F, one set" is the case of one such set. The mark for transfer is the condition for naming a form as the campaign's rule: the size bar and the order bar both met on the quasi-satellite set.

> Only one set of a family that played no part gave a level for form R: N2, where it was given the word 'not met'. Set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16); nothing is said about its family. A statement about one family is not a statement about families in general.

> Neither registered form reached the registered mark for transfer (pattern F, one set; pattern F, one set). The campaign names no rule.

## The quasi-satellite set: what "not met" means in numbers

**Size.** The size bar asks that, at the median of the set's 64 orbits, the predicted and the measured radius differ by a factor of at most 1.78. The predicted radius was too small by a factor of 1.84 (round-3 form) and 1.90 (revised form). Every bar that uses the prediction is read on five evaluations of it, which differ in program, sampling and tolerance. The size bar was missed in all five, for both forms (in log10: +0.259 to +0.269 and +0.273 to +0.283; bar 0.25).

**Order.** The order bar asks whether the rule sorts the orbits of a set better than one best radius for the whole set. It counts cases (an orbit and a distance around its measured radius) on which the rule says correctly whether at least half of the neighbours are regular. Here it could not be tested: the measured radii lay too close together. Their middle two thirds spread over 0.34 in log10 (a factor of about 2.2); the registered minimum is 0.5 (about 3). This is not a miss; "not met" rests on the size bar.

**Against the family's own parameters.** Compared with a fit of the set's measured radii on those parameters, both forms were "behind", by 0.114 and 0.129 of the cases ("behind" starts at 0.06).

## The resonant set

Both forms had the registered size in all five evaluations: at the median the predicted radius was too small by a factor of 1.69 and 1.75 (bar 1.78). Both missed the order bar: they were right on fewer cases than the one best radius, by 0.062 and 0.070 of the cases; the bar asks for at least 0.03 more. Against the fit on the family's own parameters both were "behind" (0.141 and 0.148). This set enters no statement about families the rule was not built on.

## The controls

- **Lagrange control.** Both forms were as expected: at the median, measured and predicted radius differed by -0.097 and +0.015 in log10 (bar 0.20).
- **Hierarchical control.** On fresh orbits of the family where it was found, the revised form was right on more cases than the round-3 form, by 0.086 of the cases (bar C, 0.03: met). No bar reads this difference on the other sets; it was -0.016 (quasi-satellite), -0.008 (resonant) and +0.016 (Lagrange).
- **Linearly unstable orbits** (a small displacement grows exponentially). The rule expects fewer than half of their neighbours to be regular at every distance; the bar allows exceptions on at most a tenth of the pairs of orbit and distance. It was met on the Lagrange, hierarchical and resonant sets (0 of 136, 0 of 184 and 2 of 224). On the quasi-satellite set it was not testable, as registered: all 8 such orbits are of a kind left out of every verdict in advance (printed there with no verdict: 14 of 88).

## The longer runs

48 orbits of the two test sets were followed, with the same neighbours, to 32,000 periods. The median change of the measured radius was -0.014 in log10 (about 3 % smaller), inside the registered limit of 0.05. The net loss of regular neighbours was 88 between 2,000 and 8,000 periods and 54 between 8,000 and 32,000. Registered:

> the losses shrank over the horizons measured. They did not stop.

> Nothing was measured beyond 32,000 periods. No measurement of this campaign bears on all time.

## How the result was protected

1. The forms, bars and sentences were registered on 27 December, before the first pilot run.
2. On 28 December 375 files were fixed by checksum before any test run and checked before every stage.
3. The predictions were sealed by checksum before any neighbour of a test orbit was run.
4. Every stage was started once; the test run had no deviation.
5. Two further AI agents each wrote a recomputation program, fixed by checksum before the analysis existed. One formed the statistics and words again (894 numbers, 1,299 counts and 611 words compared: none differs), the other the measured radii from every raw record (no cell differs).
6. These are two halves, not two full recomputations. One registered part of the check was run late, after the result was known: the second prediction program with its own directions, and every bar again with its radii. No bar changed side. This stays a recorded departure from the registered order (see note above).

## What stays your decision

- **Any further work.** Round 4 was the last round (logbook entry 24).
- **The independent human literature review.** Without it no claim of novelty is made.
- **Any opening of sealed catalogue data.** Two openings remain. None is planned.
- **Commit and push** of the campaign folder.

## Limits

- The result speaks for one family, in systems of one heavy and two light bodies, over 2,000 periods. It does not show that no such quantity exists.
- A "not met" does not say why.
- Where the predicted radius was the rule's built-in upper limit (more than half of the orbits of both test sets), the size bar tests that limit's constant, tuned on 24 Lagrange orbits.
- The selection of test orbits was not blind. One machine; AI agents throughout.

## Where to read more

The full report is `REPORT_round4.md`; the record is `LOGBOOK.md`, entries 42 to 44.
