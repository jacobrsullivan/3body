# Round 4, interim status: pilots ended, horseshoe set not run, no test yet

Status of 27 December 2026, 21:13 GMT. Interim: the pilots have ended; no test has been run and no predicted radius has been compared with a measurement on any round-4 orbit.

*Written by an AI research agent for the owner of the project, from the coordinator's logbook (entries 24 to 31), the registered lock file, the result files of the pilots, the files of the test pipeline and the earlier status. It takes the place of the status of 17:57 GMT. Every number below is a count, a plan figure, a cost, or a figure from a pilot or from development data (orbits measured in rounds 1 to 3, and stand-in orbits built to check code). None is a test result. Not reviewed by a mathematician or a statistician. No claim of novelty is made.*

## What is new

Three main things are new since the status of 17:57 GMT. No decision of yours is needed for the round to go on.

1. **The rules of the test are registered.** At 19:29 GMT, before the first pilot run, the coordinator (Claude, which directs the AI research agents) entered in the logbook the checksum (fingerprint) of the lock, the one file that fixes the rules, so that no outcome of a pilot (a small trial measurement that sets up the test) can shape a rule.
2. **The horseshoe set will not be run.** A check fixed in the lock, the horseshoe gate, asked whether the measuring method can be used on horseshoe orbits. It was not met. As fixed in advance, the set is not run and nothing is said about the horseshoe family.
3. **The pilots of the other two sets, quasi-satellite and resonant orbits, have ended.** These sets had no gate: by the lock they go into the test whatever their pilots show.

**What the second point costs.** Round 4 asks whether the rule can be carried to a kind of orbit it was not built on. Of two such sets planned, only the quasi-satellite set is left; the lock rates its claim to be of such a kind as partial, and the horseshoe set's as the strongest. Not built on does not mean unrelated: in both, as in the Lagrange family on which one constant of the rule was tuned, two light bodies share one orbit. The round can now at most say that a form of the rule (the round-3 form, or one revised in hindsight) is carried over "on one family only".

The test has not been run. The pilots measured neighbours (motions started slightly displaced from an orbit), on orbits that are in no test list. No predicted radius of any round-4 orbit has been kept or read, and none has been compared with a measurement.

## The horseshoe gate, and why the set is not run

The label is the fixed procedure that calls a neighbour "regular" or "not regular". It checks 16 times per period how far a neighbour strays from its orbit. On the gate's two horseshoe orbits the light bodies circle the heavy one 33 and 47 times per period, so the label looks less than once per revolution. One of the gate's five criteria therefore compared it with a copy of itself that looks about 16 times per revolution, on 768 neighbours.

That criterion failed. The two labels differ on 19 of the 768 neighbours; the gate fails from 16 (more than 2 %). All 19 belong to the orbit with 47 revolutions, and all go one way: the label as fixed says "not regular" where the denser copy says "regular". The other four criteria held, each with a count of zero.

**Why the label is not changed.** The limit and the consequence were fixed in the lock before any horseshoe neighbour was run: no part of the label, the scope (which orbits the rule speaks for) or the bars (thresholds fixed before the test) changes. A label changed now would be chosen after the gate has shown which way denser sampling moves the counts.

The failure says nothing for or against the rule: no radius of the horseshoe family was formed or compared. The other sets, measured with the same label, had no such check; in the quasi-satellite set one period is about one revolution.

## What the pilots of the other two sets gave

| What was counted | Quasi-satellite set | Resonant set |
|---|---|---|
| Pilot orbits; runs with a usable record | 20; 7,680 of 7,680 | 18; 6,912 of 6,912 |
| Repeat runs at a second, looser accuracy setting; changes between regular and not regular | 1,920; none | 1,728; none |
| Pilot orbits of the kind the test scores whose measured radius (the distance at which half of the neighbours are regular) lies inside the distances tried | 16 of 16 | 16 of 16 |
| Pilot orbits on which the prediction program ran in a dry run (every radius discarded unread); errors | 18; none | 16; none |

**Cost.** The test is projected at 80.1 hours of processor time (ceiling: 240), about 9.5 hours of running time. No part is cut. The earlier estimate of 20 to 24 hours included the horseshoe set and assumed dearer runs.

**One count touches the rule; it decides nothing.** For a linearly unstable orbit (a small displacement grows exponentially) the rule expects fewer than half of the neighbours to be regular at every distance. Of four such pilot orbits, three had no distance with at least half regular; one, of the quasi-satellite type, had 5 such distances of 24. Four pilot orbits are no test. The bar on this, the negative control, is unchanged; on the quasi-satellite set it remains "not testable", as registered, because every linearly unstable orbit of its list is of a kind that enters no verdict. Otherwise nothing was set beside the rule: no radius was read or compared.

## What round 4 can still say

- **On the quasi-satellite set**: whether a form of the rule meets the bars on size and on order (is the predicted radius about right, and does the rule sort the set's orbits?). If it meets both, it counts as carried over ("transfer"); the registered sentence then adds: "A statement about one family is not a statement about families in general."
- **That set can end with less.** If the middle two thirds of its measured radii spread over less than a factor of about 3, order cannot be tested and the set cannot count as transfer. The pilot does not decide whether the test orbits spread that far.
- **On the resonant set**: how the rule does on an extension of round 3's unseen family, with no statement about families the rule was not built on.
- **On "regular forever"**: nothing. Nothing measured in any round shows it. Round 4 can at most say "regular over 2,000 periods", or over 32,000 for 48 orbits.

## What is fixed in advance

Four sets will be run: the quasi-satellite and resonant sets with 64 scored orbits each, and two control sets with 32 each (Lagrange orbits, and round 3's unseen family, on which the revised form was found). The two forms of the rule, each with its own verdict, and the four bars are unchanged.

One point left open at 17:57 GMT is decided. Where a second program, written from the rule text alone, ends differently from the first (4 of 144 altered or made-up inputs), a limit is recorded and the rule text stays; in the test the first program decides, and such an orbit is flagged and listed.

## What happens next

The test pipeline (the programs that run and score the test) is built and was rehearsed on development orbits. By its files, three adversarial reviews of it and of the simulations that the lock requires have been made and the repair is under way; the logbook does not yet record either.

1. The repair of the pipeline.
2. The protocol of the test, its reviews, an audit and a last check.
3. The freeze: the test's files are fixed by checksums in the logbook.
4. The test.
5. An independent recomputation, the report, and this page.

The coordinator's freeze target, the morning of 28 December GMT, dates from 09:58 GMT on 27 December, before the first lock file, and has not been revised. There is no freeze before the last check says "ready", and no date for the result.

## What stays your decision

- **Stopping or redirecting the round**, at any time.
- **Any opening of sealed catalogue data.** Two openings remain. None is planned.
- **Commit and push** of the campaign folder.
- **The independent human literature review.** Without it no claim of novelty is made.
- **Possibly later, and not started: a separate study of horseshoe orbits.** It would be new work outside round 4, the last round of this campaign, and is yours to ask for.

## Limits

- The pilots are small: 16 orbits of the scored kind per family, 16 neighbours at each distance.
- The selection of test orbits is not blind: stored records of linear stability and scope fix which orbits are taken. No radius, predicted or measured, exists for any test orbit.
- A result will speak for the planar sets tested and no further.
- One machine; AI agents throughout.
