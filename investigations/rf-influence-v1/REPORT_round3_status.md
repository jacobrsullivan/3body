Superseded on 27 December 2026 by REPORT_round3.md, the report of the finished test. The text below is the interim status written before the freeze and is kept unchanged as a record.

## Round 3 status, 26 December

*Status at 07:11 GMT on 26 December 2026. Round 3 is in its development phase. Nothing is frozen (fixed in files before the test, with a checksum: a fingerprint that shows later that the files were not changed). No sealed data (catalogue data locked away from the campaign until a test is frozen) have been opened in this round. No number in this section is a test result. The sections after this one are the report of 25 December, unchanged.*

Rounds 1 and 2 (the report below) found a score, S2, that ranked orbits by the measured size of their regular region on three sets of orbits. Round 3 asks for the size itself: a radius computed from one orbit alone, such that neighbours inside it stay regular for 2,000 periods and neighbours outside it do not. A candidate formula now exists. It was built on five sets of orbits, given a cap (an upper limit on the predicted radius) on a sixth, and checked without further change on a seventh. It will be tested once, on orbits it has not seen, after the test design is frozen.

Round 3 is the third of the four iteration rounds that the protocol allows; one remains. The coordinator (Claude, which directs the AI research agents) opened it on 25 December under the owner's standing instruction to keep iterating. It overtakes decision 2 of section 7 below: round 3 opens no sealed data, because the remaining sealed sets cannot serve this test (logbook entry 13). Two of the three permitted openings remain.

In round 3 "regular" has a repaired definition: the neighbour reaches the end of the measurement without escape or near-collision, is not chaotic, and strays at most 3 times as far from the orbit as its first-order motion does. The "ten times" condition of the 25 December test, which section 5 calls a flaw, is not used.

### Where round 3 stands

| Step | State |
| --- | --- |
| 1. Reopen the campaign and design the round | Done |
| 2. Build a predicted radius and refine it on five catalogue sets | Done |
| 3. Try it on a family from outside the catalogues (Lagrange orbits) | Done. Too generous by a factor of about 2. A cap tuned on half of these orbits brings the other half to within 10% at the median |
| 4. Try it on a second generated family (hierarchical orbits), with predictions written before the measurements | Done. Within about 25% at the median; a trend along the family remains |
| 5. Choose the rule that goes to the test | Decided on 26 December (logbook entry 17) |
| 6. Extend the test code to the chosen rule, write the test protocol, and have three separate AI agents attack it (leakage, statistics, code against protocol) | Running |
| 7. Freeze by checksum, then run the test (of the order of 100 processor hours, a sum of earlier estimates) | Not started |
| 8. Report | Not started |

### The rule that will go to the test

The statement below is a hypothesis, not a result.

**At least half of the neighbours at distance ρ from a repeating orbit are regular for 2,000 periods exactly when the orbit is linearly stable and ρ is at most P, where P = min(ρ<sub>geo</sub>, 1.41 / E).**

On the development sets it was right for 76% to 88% of the hard decisions (table below).

- **Linearly stable** means that small displacements within the orbit's plane do not grow exponentially, to first order. Distances ρ are in a scale-free measure in which 1 is roughly the orbit's own size.
- **ρ<sub>geo</sub>, the resonance reach.** A displaced neighbour circles the orbit at two rhythms, and the twist says how those rhythms change as the displacement grows. A resonance is a whole-number relation between the two rhythms; its order says how small the whole numbers are. ρ<sub>geo</sub> is the distance at which half of a fixed cloud of displaced neighbours has gone a set fraction of the way to its nearest resonance of order 4 or less. It refines the twist reach S2.
- **E, the excursion.** How far, to first order, a neighbour's triangle of three bodies strays from the orbit's own sequence of triangles, per unit of displacement and in units of the orbit's size.
- **The cap 1.41 / E** is a limit found by trial, not a derived law. On the Lagrange orbits, where E is large, neighbours were lost at smaller distances than ρ<sub>geo</sub> predicts. There the cap is the smaller of the two and sets P.
- **Numbers tuned on measurements: three.** Two are the set fractions in ρ<sub>geo</sub>: 0.25 for resonances of order 1 and 2 and 0.5 for order 3, tuned on the 137 orbits of the opened catalogue family whose radius lay inside the tested range. (The opened catalogue family is the sealed family of the 25 December test; it was opened for that test, so it is development data now.) The third is the constant 1.41, tuned on 24 Lagrange orbits. The fraction for order 4 was set to 1 by choice.
- **These numbers are loosely fixed.** Tuned on other sets, the first fraction ranges from 0.10 to 0.42. Other ways of splitting the 48 Lagrange orbits give a constant from 1.00 to 1.58.
- **Choices made with the development results in view**, which that count does not show: the form of E, the choice between two caps, the repaired definition of "regular", the limit "order 4" and the scope conditions.

P is computed from the record of one orbit; no neighbour is integrated to make a prediction. For about one orbit in ten, ρ<sub>geo</sub> changes by more than 10% (at most by a factor of 1.7) with the fixed set of 128 directions used to compute it.

**Scope.** For a linearly unstable orbit the rule says "not regular" at every distance. A radius is predicted only for an orbit that is linearly stable, whose twist can be computed, whose two rhythms are each at least 0.003 turns away from 0 and from 1/2, that is not on a resonance of order up to 4, and that completes at least 20 turns of its slower rhythm within the measurement. In development this left out 63 of the 101 orbits of a published equal-mass set; for those the measured radius was 10 to more than 100 times the prediction.

### Where the coordinator changed its own rules

All of these were done before any freeze and are dated in the logbook. They are decisions of the coordinator, not results.

- **The rule was changed after it had been declared final.** On 25 December the rule was fixed and the Lagrange family was named as the unseen family of the test. A pilot of 7 Lagrange orbits then showed the rule too generous. The coordinator made that family a development set and added the cap (logbook entry 15).
- **The condition for admitting the cap was loosened.** Entry 15 allowed a change "only with a stated mechanism". An adversarial check found that the cap has none in the strict sense. Entry 16 replaced the condition by "a stated limit of validity with one tuned number".
- **The choice between two caps departed from the selection rule.** Entry 16 fixed in advance how to choose between the excursion cap and a cap taken from the rule's own series, and said the second wins a tie. They tied: 82.0% against 81.4% of hard decisions over the seven sets, a difference within the noise. The coordinator took the excursion cap all the same, because the other cap's value depends on how the orbit is recorded (see "What was tried and not taken"). The judge of that step, a separate AI agent, reached the same view before the decision was written (logbook entry 17).
- **The unseen family changed twice.** First the Lagrange family, then a hierarchical family that turned out to contain a catalogue development set, then the family described under "The test ahead".

One error of the coordinator was found by the coordinator and corrected: its first argument for the cap compared two different quantities across sets (logbook entries 15 and 16). With one definition for all sets the contrast is still there but smaller: 1.35 on the Lagrange set against 0.027 to 0.55 on the catalogue sets. A second one was found by the check of this page: logbook entry 16 says that counting higher resonances worsened every catalogue set, which holds only from order 8 on (see the table of ideas not taken).

### How the rule did on the seven development sets

A development set is a set of orbits whose measurements were seen while the rule was built or adjusted; scores on it show fit, not prediction.

Two readings per set. The first is the measured radius divided by the predicted one, at the median orbit: 1 is exact, below 1 means the prediction is too generous. The median is taken over the orbits whose measured radius lies inside the range of tested distances: 137 of 141, 29 of 32 and 36 of 38 in the opened family, pilot2 and R2b, and every orbit in the other sets. The second reading counts the hard decisions: pairs of an orbit and a tested distance within half a decade (a factor of about 3) of that orbit's measured radius. The rule is right for a pair when it says "regular" exactly when at least half of the neighbours at that distance are regular.

Two comparators stand beside the rule. The first is the twist reach S2 of rounds 1 and 2 converted to a distance, with no tuned number. The second is a single radius used for every orbit of the set and fitted to that set's own measurements: it knows the answers but not the orbits.

| Development set | Orbits | Measured ÷ predicted, median | Hard decisions right, rule P | S2 as a distance, no tuned number | One fitted radius |
| --- | --- | --- | --- | --- | --- |
| Opened catalogue family (the sealed family of the 25 December test) | 141 | 0.95 | 235 of 278 (85%) | 222 of 278 (80%) | 182 of 278 (65%) |
| Development mass family, fresh sample of 25 December (R4) | 48 | 0.78 | 79 of 96 (82%) | 85 of 96 (89%) | 70 of 96 (73%) |
| Development mass family, pilot orbits (pilot2) | 32 | 0.80 | 50 of 61 (82%) | 47 of 61 (77%) | 40 of 61 (66%) |
| Second mass family (R3) | 48 | 0.97 | 115 of 130 (88%) | 96 of 130 (74%) | 114 of 130 (88%) |
| Published equal-mass set, the 38 of its 101 orbits inside the rule's scope, followed for 300 periods (R2b) | 38 | 1.05 | 56 of 74 (76%) | 49 of 74 (66%) | 45 of 74 (61%) |
| Lagrange family, the 24 orbits held out from tuning | 24 | 0.90 | 77 of 96 (80%) | 74 of 96 (77%) | 71 of 96 (74%) |
| Hierarchical family | 53 | 0.76 | 327 of 406 (81%) | 327 of 406 (81%) | 336 of 406 (83%) |

R4 and pilot2 come from the catalogue family on which the scores of rounds 1 and 2 were chosen. R3 comes from a second catalogue family, which turned out to be part of the hierarchical family, so the seven sets cover five families.

Against S2 the rule is ahead on five sets, behind on R4 (79 against 85 of 96) and level on the hierarchical family. On R3 and on the hierarchical family it does no better than one fitted radius.

Source: `results/118_cap_judge/table.md`. A separate AI agent recomputed the Lagrange and hierarchical rows from the raw neighbour records with its own code. For the five catalogue rows it used the measured radii stored by experiment 104 and the predicted radii of experiment 106, and recomputed the predicted radius of 12 of the 307 orbits. The stability verdicts and twist data underneath were not recomputed.

### What the Lagrange family showed

In a Lagrange orbit the three bodies sit at the corners of an equilateral triangle that turns and breathes, with one heavy body and two light ones. These orbits come from a formula, not from a catalogue. The rule had been built without them.

- **The resonance reach alone was too generous.** On 55 linearly stable orbits the predicted radius was about twice the measured one at the median. On the 24 orbits later held out for scoring, 67 of 96 hard decisions were right.
- **How the lost neighbours ended.** Of 3,498 lost neighbours near the measured radius, 74% were lost after the angle between the two light bodies, seen from the heavy one, had opened from its 60 degrees past 180 degrees: the triangle had come apart. A search for resonance locks found none, on a coarse grid that could miss narrow ones.
- **A cap removes most of the excess.** The constant was tuned on 24 orbits. On 24 others, held out for scoring, the median ratio moved from 0.49 to 0.90 and the hard decisions right from 67 to 77 of 96.
- **Inside this family the cap is not shown to be better than a plain correction factor** (77 against 76 of 96 hard decisions). Its measured advantage is that it leaves the catalogue orbits unchanged, where the plain factor lowers the catalogue score. The 24 scoring orbits were held out from the tuning of the constant only; the form of the cap was chosen with all 55 in view.
- **The catalogues cannot test the cap.** It changes the prediction for none of the 307 catalogue development orbits.
- **Known defect.** For the 12 orbits with the lightest pair of light bodies the capped prediction is too strict, by a factor of about 3 at the median. Without the cap it is too generous there by about the same factor.

<!--FIG:lagrange-->

### What the hierarchical family showed

In a hierarchical orbit two bodies form a close pair and the third circles the pair on a wider path. In this family the third body turns against the pair. The family is set by two mass ratios and by the period ratio: how many times longer the outer revolution takes than the inner one, here from 1 to 8.

- **The family was not new to the rule.** It was meant to be the unseen family of the test. A check showed that every one of the 64 prepared records of the catalogue family behind set R3 (48 of them were measured) is three circuits of a member of this family, matching to about 1 part in 10¹³. So it became a development set.
- **Predictions came first.** For 48 new linearly stable orbits the predictions were written to a file 53 seconds before the file of neighbour runs was created (file times: they show the order, they are not a signed record). The other 5 are pilot orbits, measured first. No number was tuned on this set.
- **Level.** At the median the measured radius is 0.76 of the predicted one; 44 of 53 orbits are within a factor of 2.
- **Ranking: not shown.** The rank correlation between predicted and measured radius is 0.92, but the period ratio alone gives 0.90. One radius fitted to this set is within a factor of 2 for 48 of 53 orbits and gets 336 of 406 hard decisions right against 327 for the rule. So the set can check the rule's level but cannot show that the rule orders orbits. The test will set no pass mark of the form "the rule beats one fitted radius" for this family.
- **A trend remains.** The rule is too strict by a factor of about 1.5 where the period ratio is below 1.5. It is too generous on all 18 orbits where the period ratio is above 4, by a factor of about 1.7 at the median. The cap does not act here: it changes 3 predictions slightly and no hard decision.
- **Linearly unstable orbits.** The rule was right for 152 of 154 pairs of orbit and distance on 7 linearly unstable orbits.
- **A caution on the measurement.** Above a period ratio of 4 the radii are near 0.2 of the orbit's size. A displacement that large is no longer small, so part of the measured radius there may reflect how neighbours are drawn and not the orbit. This was not separated.

<!--FIG:hier-->

### What was tried and not taken

| Idea | Outcome |
| --- | --- |
| "A neighbour is lost when its excursion equals the size of the orbit", as a law | Failed. Measured radius times E varies by more than the misfit it was meant to explain. It survives only as a cap |
| A cap taken from the rule's own series (the distance where its next terms stop being small) | Not chosen. On Lagrange orbits, the one family where it acts, its value changes by a median factor of 13 to 22 (two ways of sampling) with the point of the orbit at which the record starts, so there it is a property of the record, not of the orbit. Its score was level with the excursion cap within the noise. It stays in the test as a secondary reading with no pass mark |
| Counting resonances of order 5 to 12 | Lowered the pooled catalogue score at each of the four orders tried (from 84% to 81% at order 5 and to 64% at order 12); from order 8 on it worsened every catalogue set |
| One correction factor for the Lagrange family, or a cap from the masses alone | Worked inside the family; lowered the catalogue score from 84% to between 70% and 80% |

### The test ahead

The test will use fresh orbits in six sets. Five come from families seen in development: the opened catalogue family, the development mass family, the second mass family (which is part of the hierarchical family), the Lagrange family and the hierarchical family. The published equal-mass set is not in the test.

The sixth set is the family not seen: hierarchical orbits in which the third body turns with the pair, with period ratios from 3 to 9. No predicted radius has been computed for any of its orbits. Their linear stability was computed, to choose pilot orbits, and a pilot measured five radii without any prediction beside them: 0.012 to 0.26.

No pass mark is fixed yet. Pass marks will be written into the protocol before the freeze. For every set the predictions will be written and their checksum recorded before any neighbour is integrated.

Risks stated in advance:

- **The unseen family is the other branch of the hierarchical construction, in the range where the rule did worst.** On the branch already measured, for period ratios of 3 and more (28 orbits), the rule was too generous by a factor of about 1.7 and got 78% of hard decisions right, against 80% for S2 with no tuned number and 88% for one fitted radius. The cap did not act there and nothing computed so far repairs this. If the unseen family behaves alike, the rule will not beat either comparator on it.
- **The cap has been seen at work on one family only.** The Lagrange test set checks the cap inside the family it was tuned on. No test set is known to put the cap to work anywhere else.

### What this section does not show

- No number here is a test result. A rule that fits its development sets can still fail on fresh orbits.
- Every measurement is "regular for a stated number of periods at distance ρ", for displacements within the orbit's plane: 2,000 periods on six of the seven development sets and 300 periods on the equal-mass set (382 for one of its orbits). Nothing is measured "forever".
- No claim of originality is made. Project policy requires an independent human literature review first. An AI search in this round found the mechanism behind the resonance reach in published work (logbook entry 13). It did not find S2 used as a score across a catalogue in the sources it opened. This is not the human review.
- One agent printed the first 300 characters (column names, no orbit) of the two reserved test lists; no outcome was read.

Records: `LOGBOOK.md` entries 12 to 17 in the campaign folder; experiments 100 to 118.
