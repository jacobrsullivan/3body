# Round 4, interim status: nothing measured yet

Status of 27 December 2026, 17:57 GMT. Interim: nothing has been measured on a round-4 test family.

*Written by an AI research agent for the owner of the project, from the coordinator's logbook (entries 24 to 27), the design files of round 4, and two files that the logbook does not yet hold: the lock file as it stands (for its fourth and fifth versions) and the repeated comparison of the two programs. Every number below is a count, a plan figure, or a figure from development data (orbits measured in rounds 1 to 3, and stand-in orbits built to check code). None is a test result. Not reviewed by a mathematician or a statistician. No claim of novelty is made.*

## Where things stand

Round 4 is the fourth and last round. The coordinator (Claude, which directs the AI research agents) opened it on 27 December. Nothing has been measured, and no result will exist before the test is frozen (fixed by checksums, the fingerprints of its files). No decision of yours is needed for the round to go on.

The round is held at the lock: one file that fixes the rules of the test before any pilot (a small trial measurement that sets up the test), so that no pilot outcome can shape a rule. It binds once the coordinator enters its checksum in the logbook. Four versions were not registered: each time a check or a decision of the coordinator left points open. A fifth (file last changed 17:55 GMT) is not registered. No pilot has run.

## What round 4 tests

The rule predicts a radius from one repeating orbit alone. Of the motions started at a distance up to this radius, at least half are expected to be regular over 2,000 periods; at a larger distance, fewer than half.

In round 3 the rule met its registered bars (thresholds fixed before the test), over 2,000 periods, on fresh orbits of the five sets from families seen while it was built. The one set from a family that played no part in building it was uninformative: a condition fixed in advance left it without a verdict. So one part of your question stayed open: can the rule be carried to a kind of orbit it was not built on?

Round 4 is built to ask that. The other part, "regular forever", is out of reach: nothing measured shows it, and round 4 can at most say "regular over 2,000 periods", or over 32,000 for 48 orbits.

## What is fixed in advance

**Five sets of orbits**, each of one heavy body and two light ones.

| Set | Role | Orbits to be scored |
|---|---|---|
| Horseshoe orbits (N1) | not seen | 64 |
| Quasi-satellite orbits (N2) | not seen | 64 |
| Resonant orbits (N3) | extrapolates round 3's unseen family; not counted as "not seen" | 64 |
| Lagrange control (K) | the rule was tuned on it; checks the pipeline | 32 |
| Prograde hierarchical control (U4) | round 3's unseen family, on which the revised form was found; compares the two forms there | 32 |

"Not seen" means that the family took no part in building the rule. It does not mean unrelated: in both such sets, as in the Lagrange family on which one constant of the rule was tuned, two light bodies share one orbit.

A set's scored orbits are the first 64 (or 32) in-scope candidates of its list. In scope means linearly stable (a small displacement does not grow exponentially) and inside the conditions under which the rule makes a prediction. Quasi-satellite candidates whose light bodies stay nearer to each other than the heavy body is to the pair enter no verdict; any that are measured are reported apart. Every linearly unstable candidate of that set is of this kind, so the negative control cannot be tested on it.

**Two forms of the rule, each with its own verdict.** One is the round-3 form. The revised form leaves out one class of resonances (whole-number relations between the orbit's two rhythms) and simplifies one setting. It was chosen in hindsight from round 3's unseen set, where the round-3 form predicted too small a radius, and has no result on fresh orbits. Two forms have up to twice the chance of one to earn a word by chance. On the horseshoe set the two may give one number, as they did on 12 stand-in orbits of like masses.

**Four bars:**

- *Size.* At the median, the predicted radius lies within a factor 1.78 of the measured one.
- *Order.* The rule sorts the orbits of a set better than one best radius for the whole set.
- *Against the family's own parameters.* Compared with a fit of the measured radii on the family's masses and other parameters, the rule is "ahead", "level" or "behind".
- *Negative control.* For a linearly unstable orbit the rule predicts that fewer than half of the neighbours are regular at every distance; at most a tenth of the measured pairs of orbit and distance may break this.

A form counts as carried over ("transfer") when it meets the size and order bars on both not-seen sets, or on one if the other was not run or had too few usable orbits; the statement then says "on one family only".

**Sets without a verdict.** The condition that removed round 3's unseen set is not in the plan. Three others are; one concerns radii outside the measured distances.

**Longer runs, planned.** 48 orbits to 32,000 periods and 8 horseshoe orbits to 8,000. If the projected cost passes its ceiling, the horseshoe long runs are cut first, and the 48 can fall to 32.

## What the preparation found (no test result)

- **A second program, written from the rule text alone, gives the same radii on development orbits; one point is open.** On 879 development and stand-in orbits the two differ by at most 3.5 parts in a million with the same sampling directions, and by at most 1.1 % when the second draws its own. Both use the same integrator package. These figures stand in a repeat after the text was amended (17:25 GMT); there 4 of 144 made-up inputs end differently in the two programs, so by the report's own definition agreement was not reached. The coordinator has not decided.
- **The horseshoe list is a selection.** 63 of its 267 built candidates do not close on themselves to the required accuracy and are left out, unevenly across the family.
- **The negative control can be missed.** Of 446 linearly unstable orbits measured in rounds 1 to 3 (no horseshoe or resonant orbit among them), 34 had a distance with half or more of the neighbours regular, all among the 160 whose displacement grows by less than a factor of 1.1 per period. With 8 such orbits in a set, two can decide the bar.
- **The measured radius was smaller in longer runs.** Of 16 development orbits followed to 32,000 periods, 13 had a smaller radius than at 2,000 and none a larger one: median change about 4 %, largest about 21 %. Sixteen orbits do not decide whether the shrinking slows.

## What changed since the plan, and why

Entries 26 and 27 of the logbook hold 24 decisions, each taken before any pilot measurement. Among them:

1. **The order test for narrow sets was dropped**: its use would have been settled after pilots had shown the spread. A set whose measured radii span less than a factor of about 3 reads "order could not be tested" and cannot count as transfer; if both not-seen sets are narrow, the round answers on size only.
2. **The horseshoe gate was eased.** Two horseshoe pilot orbits are to run first; if the measuring method cannot be used on them, the set is not run. The gate's energy limit was stricter than the one the measurement itself uses to call a motion regular, and now equals it.

## What happens next

1. The fifth lock is checked; the coordinator registers it or has it rebuilt.
2. The horseshoe gate, then the pilots: 16 in-scope orbits each of the horseshoe, quasi-satellite and resonant families.
3. The protocol, adversarial reviews, an audit, and the freeze.
4. The test: 20 to 24 hours of running time by the plan's estimate. The cost of horseshoe orbits has not been measured.
5. An independent recomputation, the report, and this page.

The freeze target, the morning of 28 December GMT, dates from 09:58 GMT on 27 December, before the first lock, and has not been revised. No date is set for the result.

## What stays your decision

- **Stopping or redirecting the round**, at any time.
- **Any opening of sealed catalogue data.** Two openings remain. None is planned.
- **Commit and push** of the campaign folder.
- **The independent human literature review.** Without it no claim of novelty is made.

## Limits

- Nothing measured in any round shows "regular forever".
- The selection of test orbits is not blind: stored records of linear stability and scope fix which orbits are taken. No radius, predicted or measured, exists for any test orbit.
- A result will speak for the sets tested, all of them planar, and no further.
- One machine, and AI agents throughout.
