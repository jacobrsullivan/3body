# Round 3: the registered test of a predicted radius of regular motion around repeating three-body orbits

*Report of the round-3 test (step 6 of section 8.4 of `PROTOCOL_ROUND3.md`), 27 December 2026. Compiled by Claude with AI research agents for the project owner. Not reviewed by a mathematician or a statistician. Nothing here is a proof. No claim of novelty or originality is made: no independent human literature review has been made. The verdicts are those printed by the frozen analysis script; the conclusion became final on 27 December 2026 after an independent recomputation (`LOGBOOK.md` entry 22). This report replaces `REPORT_round3_status.md`, the interim status written before the freeze, as the account of round 3; `REPORT.md` remains the report of rounds 1 and 2. All paths are relative to the campaign folder `investigations/rf-influence-v1/`. "The protocol" is `PROTOCOL_ROUND3.md`. Every number below is copied from the file named beside it; nothing was computed for this report, apart from one count that is marked where it stands (section 3.1).*

**How to read this report.** Section 1 is the result. Sections 5 and 6 say what limits it and what is open. Sections 2 and 4 say how the test was protected and how it was checked. Section 3 and Appendix B are the numbers, for reference: Appendix B reproduces the six frozen reports, and section 3 shows their main tables with a short account of each set. Section 7 says how to repeat the test. The terms are defined after section 1.

## 1. The result

**What was asked.** The owner asked for a quantity, computable from one repeating three-body orbit, that predicts whether, and how far around it, motion is regular "forever" (`CHARTER.md`). A measurement can only show "regular over a finite number of periods": in this test, 2,000. Rounds 1 and 2 found a score that ranks orbits by the size of their regular region (`REPORT.md`); round 3 tests a prediction of the size itself.

**What was tested.** One rule, fixed by checksum before any test orbit was touched: 'at least half of a cloud of neighbours at distance rho is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P'. A neighbour is a motion started slightly displaced from the orbit; rho is the size of the displacement (1 is roughly the orbit's own size). A neighbour is regular when it reaches the end of the measurement without escape or near-collision, is not chaotic, and strays at most 3 times as far from the orbit as its first-order motion does; an orbit is linearly stable when small displacements in its plane do not grow exponentially, to lowest order. P is a radius predicted from the one orbit alone, with no neighbour integrated. It is the smaller of rho_geo, a distance set by the orbit's nearest low-order resonances, and a cap, 1.41 / E_perp, where E_perp measures how far a neighbour's triangle of bodies strays from the orbit's own ("Terms" below). The cap is the smaller of the two on 37 of the 64 in-scope orbits of set L and on 4 of the 64 of set H, and on no in-scope orbit of the other four sets: there P is rho_geo (section 3, table of counts). The rule was tested on six sets of orbits never measured before, against thirteen thresholds fixed in advance ("bars"): the eleven of the table below, and two on set U, to which no verdict attaches because that set was uninformative (section 3.6). Each set has its own verdict: "met", "not met", or "uninformative" (a condition registered in advance says that the set cannot decide).

**The result, in the fixed sentence of the frozen script** (pattern "seen families only"; `results/110_round3_test/test_run/r3_conclusion.md`):

> On fresh orbits of the five sets drawn from families seen in development (A, D, C2, L and H; the family of D is a slice of the family of H), measured after the freeze, the rule 'at least half of a cloud of neighbours at distance rho is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P', with P = min(rho_geo, 1.41 / E_perp), met every registered bar. On the family not seen in development (set U) the set was uninformative, so that nothing is said about transfer. The numbers of the rule were tuned on two of the seen families and its form was chosen with all of them in view, so the result shows that the fitted rule met its registered bars on fresh orbits of those families over 2,000 periods; on set H the bar tests the size of the radius at the median and nothing more, and on set D the size and the spread of its error; it does not show that the rule transfers to a family that played no part in building it. Set A holds no orbit of the margin bands next to the change of linear stability.

**Words of this sentence.** The *freeze* is the moment (26 December 2026, 15:21 GMT) at which the code, the lists of orbits and the protocol were fixed by checksum; nothing had been computed on a test orbit before it. A family is *seen in development* when orbits of it were measured and looked at while the rule was built. The two families on which numbers of the rule were tuned are that of set A (two fractions inside rho_geo) and that of set L (the constant 1.41 of the cap). *A slice*: every development record of the family of D that was examined is three circuits of a shorter orbit, and that shorter orbit is a member of the family of H at one value of its period ratio (protocol 6.3). The *margin bands next to the change of linear stability* are the orbits of the family of set A that lie closest to the change between linearly stable and linearly unstable; they were used up in development, so set A holds none of them. The family of set A is called the *opened family* in this report: it is the one catalogue family whose locked-away stability data were released for the frozen test of 25 December 2026 (`REPORT.md` calls it the sealed family).

**How to read the table.** The orbits counted are those *in scope*: linearly stable, and inside the conditions under which the rule makes a prediction ("Terms"). Bar A3 alone also counts the 80 linearly unstable orbits of set A. rho_50 is the measured radius of an orbit: the distance at which the share of its regular neighbours falls through one half. x = log10(rho_50 / P); x below 0 means that the predicted radius is the larger of the two; 0.10 in x is a factor 1.26, 0.25 a factor 1.78. The half width of x is half of its 16 % to 84 % range. A decade is a factor 10. A near pair is an orbit together with one measured distance that lies within half a decade of its rho_50: a hard decision. "One refitted radius" is the single radius, the same for every orbit of a set, that is right on the most near pairs of that set. Bar A3 looks at one distance, 0.001: an orbit is "measured yes" when at least half of its 32 neighbours there are regular, and "predicted yes" when it is linearly stable and 0.001 is at most its P. The balanced accuracy is the mean of two shares: the share of the measured-yes orbits that are predicted yes, and the share of the measured-no orbits that are predicted no.

| Set | Verdict | Bar, with its registered value | Observed |
|---|---|---|---|
| A: 128 in-scope orbits of the opened catalogue family | met | A1: share of near pairs on which the rule with P is right, minus the same share for one refitted radius, at least +0.10 | +0.160 |
| | | A2: abs(median x) of P, at most 0.10 | 0.076 |
| A, orbit-level: the 128 in-scope orbits and the 80 linearly unstable orbits of set A | met | A3: balanced accuracy at rho = 1e-3, linearly unstable orbits counted as predicted "not regular", at least 0.88 | 0.919 (on the 128 in-scope orbits alone: 0.874, reported with no bar) |
| D: 96 in-scope orbits of the catalogue family `roadmap_case1` | met | D1: abs(median x) of P, at most 0.15 | 0.055 |
| | | D2: half width of x of P, at most 0.14 | 0.049 |
| | | D3: half width of x of P divided by the half width of log10 rho_50 of the same orbits, at most 0.80 | ratio 0.555 |
| Set C2: 96 in-scope orbits of the catalogue family `roadmap_case2` | met | C2-1: abs(median x) of P, at most 0.20 | 0.142 |
| | | C2-2: share of near pairs on which the rule with P is right, minus the same share for one refitted radius, at least +0.03 | +0.115 |
| L: 64 in-scope elliptic Lagrange solutions | met | L1: abs(median x) of P, at most 0.20 | 0.048 |
| | | L2: share of near pairs on which the rule with P is right, minus the same share for one refitted radius, at least +0.03 | +0.115 |
| H: 64 in-scope retrograde hierarchical orbits | met | H1: abs(median x) of P, at most 0.25 | 0.167 |
| U: 64 in-scope prograde hierarchical orbits | uninformative | registered condition: the set is uninformative when, for more than 10 % of its in-scope orbits, more than a tenth of the 32 neighbours are still regular at the largest distance measured (rho = 0.562, more than half the orbit's own size); the reason given when the condition was proposed is that the label then no longer describes a neighbourhood of the orbit (section 3.6) | 11 of 64 orbits (0.172 of them) |

Sources: `r3_conclusion.md`; the six files `results/110_round3_test/test_run/<set>/analysis/r3_analysis_<set>.md`.

**Three things the table does not show.**

- *The direction of the error.* In each of the sets A, D, C2, L and H the median x of P was below 0 (-0.076, -0.055, -0.142, -0.048, -0.167; frozen reports): at the median the predicted radius was larger than the measured one.
- *Other candidate radii.* No bar was registered on a comparison of P with the estimate of rounds 1 and 2 (C1), or with any other candidate except the one refitted radius of bars A1, C2-2 and L2. The frozen reports print the share of near pairs right of C1 beside that of P: 0.801 and 0.832 on set A, 0.831 and 0.969 on D, 0.885 and 0.859 on set C2, 0.735 and 0.826 on L, 0.832 and 0.804 on H; on set H the one refitted radius has 0.826. No verdict attaches to any of these comparisons (protocol 7.10); the tables are in section 3.
- *Linearly unstable orbits.* For them the rule predicts "not regular" at every distance, and only counts may be given. Linearly unstable orbits were measured as controls in four sets: 80 in A, 16 in L, 1 in H, 16 in U. The (orbit, distance) pairs with at least half of the neighbours regular were 0 of 720, 0 of 272, 2 of 22 and 0 of 400 (frozen reports).

**What this shows.** What the fixed sentence above says, and nothing beyond it: on fresh orbits of the five sets drawn from families seen in development (A, D, C2, L and H; the family of D is a slice of the family of H), the fitted rule met its registered bars over 2,000 periods, for in-scope orbits. On set H the bar tests the size of the radius at the median and nothing more; on set D the bars test its size and the spread of its error.

**What this does not show.**

- *Not "forever".* Nothing measured shows "regular forever": the horizon is 2,000 periods (8,000 for two secondary measurements).
- *Not transfer.* The one set from a family not seen in development (set U; the second branch of a construction whose other branch was seen in development) was uninformative, so the test says nothing about transfer to a family that played no part in building the rule. An uninformative set is counted neither with the sets that met their bars nor with sets that missed them.
- *Not the form of the rule.* The numbers of the rule were tuned on two of the seen families and its form was chosen with all of them in view, so this is not a test of the form (section 5, limits 1 and 2).
- *Not the margin bands.* Set A holds no orbit of the margin bands next to the change of linear stability.
- *Not orbits out of scope.* The rule makes no statement about a linearly stable orbit out of scope. Of the linearly stable candidates examined, those out of scope were 15 of 143 (A), 113 of 209 (D), 22 of 118 (set C2), 0 of 64 (L) and 0 of 64 (H) (fixed sentences of the sets; section 3).
- *Not a number that the text alone fixes.* P as tested is a number of the frozen code. Computed from the protocol text with another, equally valid choice inside the calculation (the basis; section 4, point 1), it differed by more than 5 % on 48 of the 512 in-scope orbits and by up to 41.5 % on one orbit of set H. An exploratory check, which decides nothing, found every bar of A, D, set C2, L and H on the same side of its bar value with those other values (section 4; section 5, limit 11).

**What it means for the owner's question.** The protocol fixed this paragraph for this pattern before the test (section 11), quoted unchanged:

> *Meaning:* the campaign has a rule that met its registered bars on new orbits of the families it studied. Whether it is the quantity the owner asked for, one that can be carried to other repeating orbits, stays open, or, if U is "not met", is answered in the negative for the registered form.

Set U was uninformative, not "not met", so the first branch applies: the question stays open. Whether the rule can be carried to a family that played no part in building it was not decided, and no measurement of this campaign addresses all time. What is open, and who decides what comes next, is in section 6.

## Terms used in this report

Definitions follow protocol section 2; the section named in brackets has the full text.

- **Repeating orbit; record; family.** A planar motion of three point masses that returns to its starting state after a time T (the period), up to a rotation of the whole system. A record is one such orbit as stored (masses, positions, velocities, T). A family is a set of repeating orbits of one kind that depends smoothly on parameters. A *catalogue family* comes from the published catalogue `data/liliao_large`; a *generated family* is built by a generator module of this campaign.
- **Neighbour; distance rho; cloud.** A neighbour is a motion started at distance rho from a point of the orbit, with the energy and the angular momentum of the orbit. rho is scale-free: a distance of 1 is roughly the orbit's own size. The cloud is the set of neighbours of one orbit at one distance (32 in this test).
- **Rung; ladder; share.** A rung is one measured distance; the ladder is the list of rungs of a set. The share of a rung is the number of its regular neighbours divided by 32.
- **Regular (label v2)** (5.2). A neighbour is regular over N periods when it reaches N periods without a close approach, an escape or a step limit; conserves energy to a relative 1e-9; has a MEGNO of at most 3 (MEGNO is a chaos indicator that tends to 2 for orderly motion and grows for chaotic motion); and strays at most 3 times as far from the orbit as its linearised motion does. Every measured statement of this report reads "regular over 2,000 periods" (8,000 in two secondary measurements).
- **Horizon.** The number of periods after which a neighbour is read.
- **Linearly stable; linearly unstable; undecided** (2). Linearly stable: the frozen program "labeller A" finds, in double precision, that no small displacement in the plane grows exponentially, to lowest order. Linearly unstable: one does. Undecided: double precision cannot place the orbit. Displacements out of the plane are not examined anywhere in this campaign. The *margin* says by how much an orbit is on one side.
- **rho_50, the measured radius; censored radius** (5.4). The lowest distance at which the share falls through 1/2, interpolated between the two rungs around the fall. If the share is below 1/2 already at the smallest rung, or never falls through 1/2, the radius lies outside the ladder; it is then "censored", gets a coded value, and has no x.
- **The rule; P; rho_geo; E_perp; the cap** (3.3 to 3.5). The rule: at least half of a cloud of neighbours at distance rho is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P. For a linearly unstable orbit the rule says "not regular" at every distance. P = min(rho_geo, 1.41 / E_perp) is computed from one period of the orbit and the derivatives of its return map up to order 3. A slightly displaced neighbour circles a linearly stable orbit at two rhythms (the stability angles); the twist says how those rhythms change as the displacement grows; a resonance is a whole-number relation between the two rhythms, and its order says how small the whole numbers are. rho_geo is the distance at which half of a fixed cloud of 128 displacement directions has gone a set fraction of the way to its nearest resonance of order 4 or less (the fractions: 0.25 for orders 1 and 2, 0.5 for order 3, 1 for order 4). E_perp is the excursion: how far, to lowest order and per unit of rho, the shape of a neighbour (its three pair distances) strays from the shape curve of the orbit. The cap 1.41 / E_perp is an empirical limit with one tuned constant; no mechanism is claimed for it. The cap *binds* on an orbit when it is strictly below rho_geo.
- **x; half width; dex** (2). x = log10(measured rho_50 / predicted radius), for an orbit with a radius inside the ladder. x above 0: the prediction is too strict; x below 0: too generous. The half width is half of the 16 % to 84 % range of x over a set. One dex is one unit of log10: 0.1 dex is a factor 1.26, 0.2 dex a factor 1.58, 0.3 dex a factor 2. A decade is a factor 10, the same as one dex.
- **Near pair; right** (2). A near pair is an (orbit, rung) pair with the rung within half a decade of the orbit's rho_50. The rule is right for the pair when "rung at most the predicted radius" and "share at least 1/2" are both true or both false. Pairs far from the radius are right for any reasonable rule.
- **Orbit-level outcome; measured yes / no; sensitivity; specificity; balanced accuracy** (7.2). The outcome of an orbit at one fixed distance. The orbit is "measured yes" when at least half of its 32 neighbours at that distance are regular, and "measured no" otherwise; it is "predicted yes" when it is linearly stable and the distance is at most its predicted radius. Sensitivity is the share of the measured-yes orbits that are predicted yes; specificity is the share of the measured-no orbits that are predicted no; the balanced accuracy is the mean of the two. The orbits counted are the in-scope orbits and the negative controls (predicted "no"). The *all-pairs* balanced accuracy of the candidate tables is the same quantity over every measured (orbit, rung) pair.
- **In scope; short-horizon orbit** (4). An orbit is in scope when it is linearly stable, its twist could be computed and its error checks hold, it does not sit on a resonance line of order 4 or less, both stability angles are at least 0.003 away from 0 and from 1/2, and its slower rhythm makes at least 20 turns within 2,000 periods. A short-horizon orbit meets the first four conditions and not the fifth. Deciding statistics use in-scope orbits only. About a linearly stable orbit out of scope the rule makes no statement.
- **Negative control.** A linearly unstable orbit that is measured like the others; the rule predicts "not regular" for it at every rung.
- **Candidate; draw order; walk** (6.1). Each set has a fixed list of candidate orbits in a fixed order (the draw order). For set A every listed orbit is examined. For the other sets the pipeline goes through the list in that order (the walk), takes orbits into the planned groups until each group is full, and stops there; "walked" counts the candidates it went through, which can be fewer than the length of the list.
- **Circuits** (3.2). A stored record may trace its orbit more than once; the number of circuits says how often. The pipeline computes it by three calculations, which must agree.
- **Parameters of the generated families** (6.5, 6.6). Set L: *beta* = 27 (m1 m2 + m2 m3 + m3 m1) / M^2 is the mass parameter of the family (M the total mass; beta is small when one mass dominates), and *e* is the eccentricity of the ellipses. Sets H and U: *X* is the nominal period ratio (outer over inner revolution time), *q_in* the mass ratio of the inner pair, *q_out* the mass of the outer body divided by that of the inner pair.
- **Bar; verdict** (7.3, 7.10). A bar is a threshold on one statistic, fixed before the test. There are thirteen. A set's verdict is "met" when the set is informative and every one of its bars is met; set A has a second, separate verdict for its orbit-level bar A3. This report says "met its registered bars" and nothing stronger.
- **Uninformative** (7.6). A set is uninformative when one of the conditions registered in advance holds (too few in-scope orbits, too many radii outside the ladder, too many technical failures, and further conditions specific to set U). It then has no verdict "met" or "not met", is not measured again, and is not counted with the sets that met or missed their bars.
- **Development orbit; test orbit; seen in development; in-family; not seen** (2). A development orbit is one whose measurements existed before the freeze. A test orbit is an orbit of one of the six test lists, on which nothing was computed before the freeze. A family is *seen in development* when development orbits of it were measured and looked at while the rule was built; *in-family* when, in addition, numbers of the rule were tuned on it; *not seen* when no candidate radius and no comparison of a prediction with an outcome existed for any of its orbits before the freeze.
- **Comparators** (3.6, 3.7). *C1* (rho_S2): the estimate of rounds 1 and 2 converted to a distance; no tuned number. *Comparator C2*: rho_geo without the cap (the name C2 also belongs to a test set; this report always writes "comparator C2" or "set C2"). *C0*: one radius for every orbit of the set, refitted on the test outcomes it is scored on. *C3*: one radius for every orbit of the set, fixed from development data before the freeze. *NN* (sets A, D and set C2): the measured radius of the nearest development orbit on the mass grid; it uses the two masses of the orbit and nothing else. No verdict attaches to any comparator.
- **Secondary readings** (3.7). Further candidate radii that the frozen reports score with the same statistics as P, with no bar. *PN* = min(rho_geo, 5.12 x N3) is the cap that was not chosen; N3 is a length from the normal form of the orbit (N3 = 1 / sqrt(h3_max x kappa_exact) in the protocol's symbols). *The smaller of both caps* takes the smaller of the two caps. *rho_cov x 0.637* is the simplest member of the same family of estimates as P, without and with the excursion cap. *rho_self* is a variant of C1 with no tuned number. *a L^b* is an estimate from the linearised flow alone, fitted on the opened family. The two *dense cloud* rows use 512 directions in place of the registered 128. *Every record one circuit* and *no fraction* change one choice inside rho_geo each. No verdict attaches to any of them.
- **Stratum; level shift; large displacement** (6.8). A stratum is a group of in-scope orbits defined before any neighbour run. After a displacement is drawn, the sampler moves the neighbour onto the energy and angular-momentum level of the orbit; the level shift is the size of that correction divided by rho. An orbit is flagged "large displacement" when the median level shift of the draws at the rung nearest P exceeds 0.05: there a draw is not a small displacement of the orbit.
- **Intervals; cells** (7.5). 95 % percentile intervals from 10,000 bootstrap resamples (resampling the orbits of a set with replacement). Two are given: with orbits resampled, and with cells of orbits with neighbouring parameters resampled. Two kinds of interval are made otherwise: the interval of a stratum table ("median x of P [95 % interval]") is from 2,000 resamples of the orbits of the group, and one interval is given there; the interval of the horizon outcome of set D resamples the short-horizon and the in-scope orbits separately (10,000 resamples). All intervals are reported and decide nothing.
- **Shuffles; "95 % point"** (7.9). The predictions of P are permuted among the in-scope orbits of a set 2,000 times: what a rule scores that has the right size for the set as a whole and no knowledge of the single orbit. The "95 % point" is the share of near pairs right that 95 % of the shuffles stay below.
- **Freeze; manifest; checksum** (8.2). The freeze is the act of writing `ROUND3_FREEZE_MANIFEST.txt`, the list of the files of the test with the SHA-256 of each (a checksum: a fingerprint of a file's content). From that moment no listed file changes, and the pipeline refuses to touch a test orbit unless every listed file still has its checksum.
- **Seal** (8.4). The SHA-256 of the three checksums that fix the predictions of one set before its neighbour runs: of `predictions.csv`, of `selection.json`, and of the preparation rows of the selected orbits.
- **Sealed data; opening; lock-box.** Catalogue subsets whose stability data are locked away from the campaign are sealed (the lock-box). An opening lifts the seal of one subset for one frozen test. Opening 1 (25 December 2026) opened the family `liliao_large/nonhier135445`, here "the opened family". Round 3 opened nothing.
- **Coordinator.** Claude, which directs the AI research agents and keeps `LOGBOOK.md`.
- **First pass** (section 4). The first complete run of a recomputing agent's own code. Its output files were fixed by checksum before the agent opened any number that the frozen script had printed.
- **Exploratory.** Anything computed outside the registered analysis. It is headed by that word and decides nothing.

## 2. How the test was protected

**The two anchors of the test are `LOGBOOK.md` entry 19 (the freeze) and `LOGBOOK.md` entry 20 (the six seals).** `LOGBOOK.md` is not on the manifest, by decision (protocol 8.3): no checksum protects it. What stands beside it is said at the end of this section.

**The freeze** (`LOGBOOK.md` entry 19). On 26 December 2026 at 15:21:44 GMT the coordinator wrote `ROUND3_FREEZE_MANIFEST.txt` with the command of protocol 8.3. It has 93 lines, one per file; `shasum -a 256 -c` reported 93 OK. Its SHA-256 is

    d388f8ac7f0cc9db6387a89bd208d27f954ffbad6b743522338d4f98ad9930eb

The 93 files are (protocol 8.3): 76 that the pipeline requires (the protocol itself; the code and the config of the test; the label code; the candidate lists, generators, stored lists and exclusion lists of the six sets; the fixed radii C3; the reference table of NN; the environment files; the frozen code and config of rounds 1 and 2; the raw catalogue files of sets A, D and set C2) and 17 pinned so that the checks made before the freeze can be repeated (tests, the rehearsal config, the original modules behind the copies). The frozen analysis script `experiments/110_round3_test/r3_analyse.py` holds every bar and every sentence; its manifest line is `e100284472e52a751efe41c1e90ba0fe419f35dbb29b38d5c77c2e28faf4f856`, and `r3_conclusion.json` carries the same value as the checksum of the script that wrote it (`LOGBOOK.md` entry 21). Before the freeze nothing had been computed on a test orbit (entry 19). The freeze followed three adversarial reviews, a repair, and a last check by five agents (70 points: 2 graded blocker, 22 major, 46 minor; 66 repaired, 2 repaired in part, 2 accepted as limits; no bar weakened) (entry 19).

**Four sentences that nobody reviewed.** After the last agent of that check had reported, the coordinator changed four sentences of the protocol by hand, and nobody reviewed those four changes (entry 19, item 7; protocol 10.21). They are: the review paragraph 10.21 itself, which now names the last check and these four changes; the list of notes in section 8.2; a wrong count struck from the "Meaning" paragraph of the pattern "catalogue families only" in section 11 (not the pattern that occurred); and one row of Appendix B, on a second freeze. None of the four is a bar, a threshold or a fixed sentence of the script; both registered test commands passed after the changes (entry 19).

The pipeline enforces the freeze with two locks (protocol 8.2): every stage of a test run stops unless the manifest exists and every listed file has its listed checksum, and nothing is computed for the id of a test orbit unless the manifest holds. The reports of the six sets and the overall conclusion each print the checksum of the manifest under which they were made; all print the value above (`r3_conclusion.md`).

**The six seals** (`LOGBOOK.md` entry 20). Step 1 of the test computed the predictions of all six sets before any neighbour of any set was integrated: 26 December, 15:22:34 to 15:32:27 GMT, 10 worker processes, each stage started once and ended with exit code 0. The six seals were then written into the logbook. In the table, "candidates walked" is the number of candidates of the set's fixed list that the pipeline went through, in the fixed order of the list, before the planned numbers of orbits were reached ("Terms": walk).

| Set | Candidates walked | Selected | Seal |
|---|---|---|---|
| A | 223 of 223 | 128 in scope, 80 linearly unstable | `13573e0a570ae723589b8ebae42c04feb02ed9b79b46cffa3f6c3580bf979da5` |
| D | 209 of 256 | 96 in scope, 32 short-horizon | `437ef564a579d43ed4b86716b4524f9b511ea14f3f65530ec72f9bead69099d9` |
| Set C2 | 222 of 1,024 | 96 in scope | `1cbd735cf0df4e77dfb8b69d062fab5c7574bedf8a253e8cd4858678a247d13e` |
| L | 328 of 480 | 64 in scope, 16 linearly unstable | `f51371313452026bfc251371f717f885a38177927d1706dbf772709cf5c2bfd2` |
| H | 65 of 1,200 | 64 in scope, 1 linearly unstable | `cfc8da49ffc5951b3d782c4e5bbeb85f9b4a360f57882c813e2a67deb8dbfd02` |
| U | 176 of 600 | 64 in scope, 16 linearly unstable | `9110bf70baf2cc9d979170af0a92b7316d6e5dd152d99e3770e0ce668244ec66` |

The same six values are printed by `r3_conclusion.md` and by the report of each set. A neighbour stage of the pipeline stops unless it is given the seal of its set and unless the fixed predictions of every one of the six sets still carry their checksums (protocol 8.4, step 2). "Stage 1" in the protocol and the logbook is step 1, the prediction stage of the pipeline. What stage 1 printed held no outcome (entry 20): no preparation or prediction failed, P gave a finite number for every in-scope orbit, the three calculations of the number of circuits of a record agreed for every orbit, and no verdict of set A differed from the label stored by opening 1.

**Order of operations** (`LOGBOOK.md` entries 19 to 22). The steps carry the numbers of protocol 8.4, which the rest of this report uses.

- The freeze (entry 19).
- Step 1: predictions of all six sets; the six seals logged (entry 20).
- Step 2: neighbour runs set by set in the planned order A, D, C2, L, H, U; for D and U the second measurement at 8,000 periods; for every set the re-check at another integrator tolerance (entry 21).
- Step 3: tables and analysis per set, by the frozen script (entry 21).
- Step 4: the overall conclusion, run once, after the sixth report existed (entry 21).
- Step 5: the independent recomputation; the conclusion called final (entry 22; section 4 below).
- Step 6: this report and the rows of `results/registry.csv`.

**Who ran what.** Everything was run by AI agents. The coordinator wrote the manifest, ran step 1 through `notes/18_test_run_commands/step1_predict.sh` and steps 2 to 4 through `notes/18_test_run_commands/step2to4_run.sh`, and wrote the logbook entries. The recomputation was made by five further AI agents that wrote neither the pipeline nor the analysis script (section 4). No mathematician or statistician reviewed any of it (protocol 10.21).

**The run record** (`LOGBOOK.md` entry 21, with two times corrected in entry 22). The driver of steps 2 to 4 was started once, on 26 December at 15:33:05 GMT, and ended by itself with exit code 0 on 27 December at 04:16:43 GMT. It was never stopped, resumed or started again. No stage ended with a job in error: every job stage of every set has exactly one start and one end, with 0 failed jobs, 0 lost jobs and 0 retried errors. Every job stage used 10 worker processes; the stages that build tables and run the analysis integrate nothing, and the pipeline recorded its default of 8 for them (the number of worker processes is free between 1 and 12 and is no part of the registered design; protocol 8.4). No deviation in the sense of protocol 8.6 was noticed, and no file `DEVIATIONS.md` exists.

| Set | Stage | Start (GMT) | End (GMT) | Jobs | Failed |
|---|---|---|---|---|---|
| A | neighbour runs | 26 Dec 15:33:05 | 18:53:22 | 59,904 | 0 |
| A | re-check | 18:53:22 | 19:29:09 | 7,488 | 0 |
| D | neighbour runs | 19:29:09 | 21:03:49 | 32,768 | 0 |
| D | second measurement | 21:03:49 | 22:49:10 | 8,192 | 0 |
| D | re-check | 22:49:10 | 22:59:56 | 4,096 | 0 |
| Set C2 | neighbour runs | 22:59:57 | 27 Dec 00:13:16 | 27,648 | 0 |
| Set C2 | re-check | 00:13:16 | 00:21:19 | 3,456 | 0 |
| L | neighbour runs | 00:21:19 | 01:01:35 | 43,520 | 0 |
| L | re-check | 01:01:35 | 01:06:14 | 5,440 | 0 |
| H | neighbour runs | 01:06:14 | 02:00:48 | 45,760 | 0 |
| H | re-check | 02:00:48 | 02:06:37 | 5,720 | 0 |
| U | neighbour runs | 02:06:37 | 03:36:05 | 64,000 | 0 |
| U | second measurement | 03:36:05 | 04:05:37 | 2,880 | 0 |
| U | re-check | 04:05:37 | 04:16:16 | 8,000 | 0 |

Totals (entry 21): 273,600 neighbour runs at 2,000 periods, 11,072 runs of the second measurement (8,000 periods), 34,200 re-check runs; no job failed.

**The re-check** (protocol 5.5; it carries no bar and never changes a label or a statistic). Every neighbour whose index is a multiple of 8 was run again at integrator tolerance 1e-15 in place of 1e-18. Result: 0 changes between "regular" and "not regular" in 34,200 matched neighbours, 0 in each set (entry 21; per set in `tables_meta.json` of each run folder: 7,488, 4,096, 3,456, 5,440, 5,720 and 8,000 neighbours matched for A, D, set C2, L, H and U).

**Checks after the run** (entry 21, 27 December, in the minutes after the run ended). The manifest verified 93 of 93, with the checksum of entry 19. The six seals recomputed from the files equalled those of entry 20. No file under `results/` outside `results/110_round3_test/` was newer than the manifest. Entry 21 records the SHA-256 of every record file, orbit table, report and conclusion file (34 checksums); the recomputation found all 34 unchanged (section 4). After the recomputation the manifest again verified 93 of 93 (entry 22, 05:30 GMT).

**What the anchors rest on.** No checksum protects `LOGBOOK.md`. The six seals also stand in `notes/18_test_run_commands/seals.txt`, in the console logs of stage 1 and of every job stage, and in the stage logs that the pipeline wrote. Whether entry 20 was in the logbook before the first neighbour run started cannot be read from the files; the coordinator's statement on it is in section 4. No checksum inside the pipeline covers the neighbour records after the runs (protocol 10.11); the checksums logged in entry 21 and the recomputation, which read the same files, are the check.

## 3. Set by set

**Common to the six sets** (protocol 6.1): 32 neighbours per rung, 2,000 periods, label v2. The lists were fixed by files and seeds on the manifest. The deciding statistics use in-scope orbits only.

**How to read the tables of this section.** The rows of each table are copied unchanged from the frozen report of the set, `results/110_round3_test/test_run/<set>/analysis/r3_analysis_<set>.md`, with one exception that is marked where it stands: the table of the two bar statistics of set U (section 3.6) leaves out two columns. Where a table of this section shows a selection of the rows of the frozen table, the text says so; Appendix B has every table whole. The sentences in quotation blocks are the fixed sentences of `r3_conclusion.md`, which the report of the set prints in the same words.

The word "level" has three uses in the frozen reports. In the bar tables the role "level" marks a bar on the size of the radius at the median (the protocol calls it a "size" bar), "second" a further bar, and "orbit-level" the bar of set A on the outcome at one distance; the bars A1, D3, C2-2 and L2 cannot be met by any single radius used for every orbit, D2 can (protocol 7.3, 7.4). In the stratum tables the first column, also headed "level", names the group of orbits inside the stratum. The "level shift" is a third, unrelated quantity ("Terms"). In the candidate tables:

- *share of near pairs right*, followed by its 95 % interval with orbits resampled and its 95 % interval with cells resampled, and the count behind it;
- *median x* with the same two intervals, the *half width of x*, the number of *orbits in x* (those with a radius inside the ladder) and the number of them *within a factor 2* of the prediction;
- *rank correlation* of predicted with measured radius (Spearman's). The frozen report prints two values, "all / inside": over all in-scope orbits, with a radius outside the ladder entered at its coded value, and over the orbits with a radius inside the ladder (the two differ only in set L, the one set with a radius outside its ladder);
- *all-pairs balanced accuracy* over every measured (orbit, rung) pair, without and with the negative controls (no bar: most pairs lie far from any radius);
- *abstentions*: orbits for which the candidate gave no number.

In the tables of paired differences, the last column, "share of orbit resamples above 0", is the fraction of the 10,000 resamples of the orbits in which the difference is above 0.

Only P carries bars. The rows shown in this section are the same for every set, set U included: P, the comparators C1, comparator C2, C0, C3 and (where it exists) NN, P computed with a dense cloud of 512 directions in place of the registered 128 (protocol 3.7: rho_geo depends on its fixed cloud), and for set L the cap that was not chosen, PN ("Terms": secondary readings). The frozen reports hold further secondary readings (among them PN on every set, and rho_geo with other choices inside it), the full paired differences, the table of every candidate against the bars of the primary, the orbit-level tables of every candidate and the list of orbits reported apart. All of that is reproduced unchanged in Appendix B. Several secondary readings score close to P, and on some sets some of them score higher; no verdict attaches to any of them. No bar statistic of the test lies within 1e-9 of its bar (section 4). **No verdict attaches to any comparison with C1 or with comparator C2** (protocol 7.10): the numbers and their intervals are given and nothing more.

**Counts of the six sets** (tables "Counts" of the six frozen reports, side by side). "km agree equal to 0" counts the orbits on which the three calculations of the number of circuits disagree; "PE" is the column of P.

| item | A | D | set C2 | L | H | U |
|---|---|---|---|---|---|---|
| orbits in table | 208 | 128 | 96 | 80 | 65 | 80 |
| linearly stable | 128 | 128 | 96 | 64 | 64 | 64 |
| linearly unstable | 80 | 0 | 0 | 16 | 1 | 16 |
| undecided | 0 | 0 | 0 | 0 | 0 | 0 |
| in scope | 128 | 96 | 96 | 64 | 64 | 64 |
| short horizon only | 0 | 32 | 0 | 0 | 0 | 0 |
| other out of scope linearly stable | 0 | 0 | 0 | 0 | 0 | 0 |
| out of scope linearly stable not measured | 0 | 0 | 0 | 0 | 0 | 0 |
| technical failures in scope | 0 | 0 | 0 | 0 | 0 | 0 |
| in scope scored | 128 | 96 | 96 | 64 | 64 | 64 |
| negative controls scored | 80 | 0 | 0 | 16 | 1 | 16 |
| in scope radius below ladder | 0 | 0 | 0 | 1 | 0 | 0 |
| in scope radius inside ladder | 128 | 96 | 96 | 63 | 64 | 64 |
| in scope radius above ladder | 0 | 0 | 0 | 0 | 0 | 0 |
| near pairs in scope | 256 | 384 | 192 | 253 | 499 | 496 |
| cap binds in scope | 0 | 0 | 0 | 37 | 4 | 0 |
| abstentions PE | 0 | 0 | 0 | 0 | 0 | 0 |
| infinite PE | 0 | 0 | 0 | 0 | 0 | 0 |
| abstentions rho S2 | 0 | 0 | 0 | 0 | 0 | 0 |
| abstentions rho geo | 0 | 0 | 0 | 0 | 0 | 0 |
| in scope with km agree equal to 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| in scope with P abstains equal to 1 | 0 | 0 | 0 | 0 | 0 | 0 |

**Counts of stage 1 and of the neighbour runs** (frozen reports, sections "Counts" and "Counts of stage 1"; last row: key `candidates_computed_beyond_the_stop_because_of_the_pool_size` of `results/110_round3_test/test_run/<set>/selection.json`). The candidates that the pipeline went through fall into four groups: in scope; short-horizon; linearly stable and out of scope for another reason; linearly unstable.

| item | A | D | set C2 | L | H | U |
|---|---|---|---|---|---|---|
| candidates in the list | 223 | 256 | 1,024 | 480 | 1,200 | 600 |
| candidates walked | 223 | 209 | 222 | 328 | 65 | 176 |
| of the walked: in scope | 128 | 96 | 96 | 64 | 64 | 159 |
| of the walked: short-horizon | 9 | 73 | 22 | 0 | 0 | 0 |
| of the walked: linearly stable, out of scope for another reason | 6 | 40 | 0 | 0 | 0 | 1 |
| of the walked: linearly unstable | 80 | 0 | 104 | 264 | 1 | 16 |
| linearly stable candidates examined | 143 | 209 | 118 | 64 | 64 | 160 |
| of them out of scope | 15 | 113 | 22 | 0 | 0 | 1 |
| of those out of scope: measured | 0 | 32 | 0 | 0 | 0 | 0 |
| predictions that failed on a candidate not found linearly unstable | 0 | 0 | 0 | 0 | 0 | 0 |
| neighbours of in-scope orbits (2,000 periods) | 36,864 | 24,576 | 27,648 | 34,816 | 45,056 | 51,200 |
| of these with a technical label (unreliable, step limit, failed; counted as not regular) | 2 | 3 | 0 | 0 | 1 | 49 |
| candidates computed beyond the stop of the walk because of the pool size (counted; never measured or scored; protocol 6.1) | 0 | 15 | 18 | 24 | 3 | 0 |

In set U, 159 of the walked candidates were in scope and the first 64 of them were taken. In set C2 the frozen report adds: "Candidates named in a file under data/ at the registered draw positions [435, 765]: walked [], selected []."

In every set: no technical failure, no abstention of P, no infinite P, no failed prediction, no undecided orbit, no disagreement of the three calculations of the number of circuits, and no orbit under any of the flags "reported apart" of protocol 3.8 (tables "Orbits listed apart" in Appendix B). In set U one walked candidate was linearly stable and out of scope: every candidate radius abstains for it; it was counted and not measured (`LOGBOOK.md` entry 20). The cap binds on 0 in-scope orbits of A, D and set C2, on 37 of 64 of L, on 4 of 64 of H and on 0 of 64 of U; registered expectation (protocol 7.9): none on A, D and set C2, about 3 in 53 on H, about two thirds on L. On set U, P therefore equals rho_geo for every orbit (entry 20).

### 3.1 Set A: fresh orbits of the opened family

**What the set is and why it was included** (protocol 6.2). The opened family is the catalogue family `liliao_large/nonhier135445`: 135,445 repeating orbits with body 3 of mass 1 and the masses of bodies 1 and 2 on a grid of step 0.001. Opening 1 (25 December 2026) measured 417 of them, and the line fractions of rho_geo for orders 1 to 3 were tuned on 137 of those (protocol 3.9). Set A is the in-family set: it asks whether the fitted rule meets its bars on orbits of that same family that had never been measured. Its list of 223 orbits was drawn, before the freeze, by bands of the stability margin stored by opening 1. The orbits in scope and the linearly unstable ones (the negative controls) were measured, on a ladder of 9 rungs from 1e-5 to 0.1. Two things bound what "fresh" means here. Every linearly stable orbit of the list lies within 17 grid steps of a linearly stable orbit measured by opening 1, so "fresh" means "not measured", not "far from what was measured". And the bands of the margin nearest zero, on both sides, were used up in development and are absent from the list.

**The fixed sentences of the set.**

> In-family: on 128 fresh in-scope orbits of the opened family, measured after the freeze, the rule 'at least half of a cloud of neighbours at distance rho is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P', with P = min(rho_geo, 1.41 / E_perp), met both registered bars (share of near pairs right of P minus that of one refitted radius at least +0.10: observed +0.160; abs(median x) of P at most 0.10: observed 0.076). The line fractions of rho_geo (f_1 = f_2 and f_3) were tuned on this family, so this is a statement inside one family. The sample holds no orbit of the margin bands next to the change of linear stability (linearly stable with a stored margin of at most 1e-4, linearly unstable with a stored margin above -1e-3): those bands were used up in development. Of the 143 linearly stable candidates examined, 15 were out of scope; the rule makes no statement about them. Of the 128 in-scope radii, 0 lay outside the ladder; with those entered at their coded values the median x of P was -0.076. Without the 6 in-scope orbits of the band st2 (stored margin from 1e-4 to 1e-3; most of them lie within two grid steps of an orbit measured in development), reported with no bar: bar A1: observed +0.164; bar A2: observed 0.082; bar A3: observed 0.940. Reported with no bar: the measured radius of the nearest development orbit of the reference table of comparator NN (linearly stable development orbits of the family with a measured radius inside their ladder; not every measured development orbit is in it), a prediction that uses the two masses of the orbit only, was right on 0.695 of the near pairs (P: 0.832) and had a half width of x of 0.670 (P: 0.172). 15 of the 128 orbits lay more than 10 grid steps from every orbit of that table; on those the median x of P was -0.010.

> In-family, orbit-level: at distance 0.001 the rule separated, over 2,000 periods, the orbits with at least half of their neighbours regular from the others with a balanced accuracy of 0.919 (bar 0.88), linearly unstable orbits counted as predicted 'not regular'; on the in-scope orbits alone the balanced accuracy was 0.874. The sample holds no orbit of the margin bands next to the change of linear stability (linearly stable with a stored margin of at most 1e-4, linearly unstable with a stored margin above -1e-3): those bands were used up in development. On the development stand-in that holds those bands the balanced accuracy was 0.879.

**The bars.**

| bar | role | statistic | bar value | observed | met |
|---|---|---|---|---|---|
| A1 | second | share of near pairs right of P minus that of one refitted radius at least +0.10 | >= 0.1 | +0.160 | yes |
| A2 | level | abs(median x) of P at most 0.10 | <= 0.1 | 0.076 | yes |
| A3 | orbit-level | balanced accuracy of the orbit-level outcome at rho = 1e-3 at least 0.88 | >= 0.88 | 0.919 | yes |

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 1.27 decades.

**Counts.** Of the 223 listed orbits, 128 were in scope and 80 linearly unstable; all 208 were measured. Of the 143 linearly stable candidates examined, 15 were out of scope (9 short-horizon orbits and 6 for another reason; `LOGBOOK.md` entry 20) and were not measured. The protocol expected about 138 in-scope orbits; a count below 90 would have made the set uninformative (protocol 7.6). Registered expectation by band (protocol 6.2): about 5 of the 15 listed orbits of the band st2 linearly stable and out of scope. Observed: 9 of the 15 listed orbits of st2 out of scope (3 short-horizon, 6 for another reason), 6 of the 32 of st3 (all short-horizon) and none of the 96 of st4. This is the one count made for this report: it is counted from the entries of `results/110_round3_test/test_run/A/selection.json` by band and group; the strata table below gives the matching in-scope counts 6, 26 and 96. Is the set informative? The frozen report prints: "Yes. Share of in-scope radii outside the ladder 0.000; share of in-scope orbits with a technical failure 0.000."

**P and the comparators on the 128 in-scope orbits** (256 near pairs).

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.832 [0.789, 0.871] [0.781, 0.879] | 213 of 256 | -0.076 [-0.099, -0.038] [-0.100, -0.023] | 0.172 | 128 | 111 | 0.92 / 0.92 | 0.958 / 0.971 | 0 |
| C1 (rho_S2) | 0.801 [0.758, 0.844] [0.758, 0.848] | 205 of 256 | +0.150 [+0.120, +0.213] [+0.113, +0.213] | 0.238 | 128 | 92 | 0.90 / 0.90 | 0.946 / 0.947 | 0 |
| comparator C2 (rho_geo without the cap) | 0.832 [0.789, 0.871] [0.781, 0.879] | 213 of 256 | -0.076 [-0.099, -0.038] [-0.100, -0.023] | 0.172 | 128 | 111 | 0.92 / 0.92 | 0.958 / 0.971 | 0 |
| C0 (one refitted radius) | 0.672 [0.641, 0.715] [0.641, 0.730] | 172 of 256 | -0.223 [-0.362, +0.231] [-0.649, +0.231] | 0.636 | 128 | - | - / - | 0.891 / 0.939 | 0 |
| C3 (one radius fixed from development data) | 0.672 [0.633, 0.715] [0.613, 0.730] | 172 of 256 | -0.103 [-0.269, +0.048] [-0.368, +0.146] | 0.636 | 128 | 52 | - / - | 0.891 / 0.939 | 0 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.695 [0.652, 0.738] [0.656, 0.742] | 178 of 256 | +0.012 [-0.032, +0.087] [-0.099, +0.154] | 0.670 | 128 | 60 | 0.38 / 0.38 | 0.876 / 0.907 | 0 |
| P, dense cloud of 512 directions | 0.828 [0.785, 0.871] [0.781, 0.875] | 212 of 256 | -0.082 [-0.104, -0.042] [-0.105, -0.028] | 0.175 | 128 | 111 | 0.92 / 0.92 | 0.958 / 0.971 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.00173. Radius of C3: 0.001316 (column C3 of the orbit table; equal to the number registered in the script).

**Paired differences in the share of near pairs right** (P minus the other; no verdict attaches to the rows on C1 and comparator C2; the row on C0 is the statistic of bar A1).

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | +0.031 | [-0.023, +0.086] | [-0.023, +0.078] | 0.853 |
| P minus comparator C2 (rho_geo without the cap) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus C0 (one refitted radius) | +0.160 | [+0.098, +0.215] | [+0.078, +0.223] | 1.000 |
| P minus NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | +0.137 | [+0.078, +0.195] | [+0.074, +0.195] | 1.000 |
| P minus C3 (one radius fixed from development data) | +0.160 | [+0.102, +0.219] | [+0.082, +0.238] | 1.000 |
| P minus P, dense cloud of 512 directions | +0.004 | [+0.000, +0.012] | [+0.000, +0.012] | 0.632 |

abs(median x) of P minus that of C1: -0.074 [-0.159, -0.034]; half width of P minus that of C1: -0.066 [-0.120, -0.030].

On this set the cap binds on no orbit, so comparator C2 equals P on every orbit and the two rows are the same.

**Further statistics without a bar.**

- Predictions shuffled among the orbits (what a rule with the right level and no knowledge of the single orbit scores). Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.615, 95 % point 0.645; share of shuffles at least as good as P: 0.0005.
- Every orbit weighted alike. The pooled share of near pairs right weights an orbit by its number of near pairs (2 to 2 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.832; C1 (rho_S2) 0.801; comparator C2 (rho_geo without the cap) 0.832; C0 (one refitted radius) 0.672; C3 (one radius fixed from development data) 0.672. P minus C0: +0.160 (pooled: +0.160).
- Comparator NN. NN uses the two masses of the orbit and the radii measured in development, and nothing else. Share of near pairs right: NN 0.695, P 0.832. Half width of x: NN 0.670, P 0.172; median x of NN +0.012. In-scope orbits more than 10 grid steps from every development orbit of the reference table of this comparator (not every measured development orbit is in it): 15; median x of P on them -0.010 (15 orbits with an x). Grid steps to the nearest measured orbit, 16 % / 50 % / 84 %: 3 / 6 / 10.
- Without the band st2 (stored margin from 1e-4 to 1e-3; most of its orbits lie within two grid steps of an orbit measured in development). In-scope orbits of the band: 6. Bars with those orbits left out: A1 observed 0.164 (would be met); A2 observed 0.082 (would be met); A3 observed 0.940 (would be met).
- Linearly unstable orbits measured as controls (counts only). Negative controls (linearly unstable orbits, predicted 'not regular' at every rung): 80 orbits, 720 (orbit, rung) pairs, 0 pairs with at least half of the neighbours regular; 0 orbits have such a rung. By rung: 1e-05: 0, 3e-05: 0, 0.0001: 0, 0.0003: 0, 0.001: 0, 0.003: 0, 0.01: 0, 0.03: 0, 0.1: 0.
- Level shift at the measured radius. Median level shift of the draws at the rung nearest the measured radius (128 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.000 / 0.000 / 0.001 / 0.004; above 0.05: 0; above 0.1: 0 (0.000).
- Margin of the test for the number of circuits of a record (protocol 10.11). Number of circuits K: the smallest state mismatch at a rejected K over the 128 in-scope orbits is 0.96 (threshold 1e-4).
- Width of the intervals. Cells: 16 cells in (m1, m2), 8 to 8 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 0.93; P_minus_C0: 1.23; median_x_P: 1.26; near_P: 1.19.

**Strata** (defined before any neighbour run; reported, never deciding; no expectation was registered for the strata of set A).

**Stratum: band of the stability margin stored by opening 1 (st2: 1e-4 to 1e-3; st3: 1e-3 to 1e-2; st4: above 1e-2) (column `stratum`; defined before any neighbour run; reported, never deciding)**

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| st2 | 6 | +0.299 [-0.012, +0.567] | 0.239 | 0.750 / 0.750 / 0.750 / 0.667 | - |
| st3 | 26 | -0.073 [-0.084, -0.021] | 0.075 | 0.942 / 0.865 / 0.942 / 0.635 | - |
| st4 | 96 | -0.094 [-0.111, -0.044] | 0.179 | 0.807 / 0.786 / 0.807 / 0.682 | - |

**Stratum: distance in the mass plane to the nearest development orbit of the reference table of comparator NN (column `NN_band`; defined before any neighbour run; reported, never deciding)**

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| near (at most 10 grid steps) | 113 | -0.083 [-0.101, -0.040] | 0.174 | 0.836 / 0.814 / 0.836 / 0.686 | - |
| far (more than 10 grid steps) | 15 | -0.010 [-0.074, +0.042] | 0.181 | 0.800 / 0.700 / 0.800 / 0.667 | - |

**The orbit-level outcome** (bar A3 at the reference distance 0.001; the two further distances carry no bar). Reference distance 0.001 (rung 0.001): in-scope orbits measured yes / no: 65 / 63; negative controls measured yes / no: 0 / 80. 'Regular exactly when linearly stable': balanced accuracy 0.780.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.001 | 0.908 | 0.930 | 0.919 [0.875, 0.957] | 112 of 128 | 0.875 |
| P = min(rho_geo, 1.41 / E_perp) | 0.0003 | 0.940 | 0.991 | 0.965 [0.938, 0.989] | 121 of 128 | 0.945 |
| P = min(rho_geo, 1.41 / E_perp) | 0.003 | 0.833 | 0.935 | 0.884 [0.802, 0.955] | 112 of 128 | 0.875 |

On the in-scope orbits alone the balanced accuracy at the reference distance was 0.874 (fixed sentence above); the 80 negative controls lift the registered value (protocol 10.7).

### 3.2 Set D: fresh orbits of `roadmap_case1`

**What the set is and why it was included** (protocol 6.3, 7.4). `liliao_large/roadmap_case1` is a catalogue family of 29,150 records. No number of the rule was tuned on it; the form of rho_geo, and the rule to count resonance orders on the shortest circuit of a record, were chosen with it in view. Every development record examined is three circuits of a shorter orbit, and that shorter orbit is a member of the generated family of set H at one value of its period ratio: the family of D is a slice of the family of H. The set asks whether the numbers of the rule, tuned elsewhere, give a radius of the right size and precision on never-measured orbits of this family. A walk in draw order through the list of 256 candidates (209 were walked) took the first 96 in-scope orbits and the first 32 short-horizon orbits; the ladder has 8 rungs from 0.01 to 0.56. The share of near pairs right carries no bar here, because in development the radii of this family spanned 0.31 decades and one radius for every orbit did nearly as well (protocol 7.4). Bar D3 was added after the adversarial review because one fixed radius might meet D1 and D2 together; no single radius can meet D3.

**The fixed sentence of the set.**

> Transfer of the numbers to a catalogue family seen in development: on 96 fresh in-scope orbits of roadmap_case1 the radius P, with no number refitted, met its three registered bars over 2,000 periods (abs(median x) of P at most 0.15: observed 0.055; half width of x of P at most 0.14: observed 0.049; half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits: observed 0.555). The bars test the size of the predicted radius (median of x), its precision (spread of x), and that the spread of x is smaller than the spread that any single radius has on the same orbits. The share of near pairs right carries no bar in this set, because in development one radius for every orbit did nearly as well on it. Of the 209 linearly stable candidates examined, 113 were out of scope; the rule makes no statement about them. Of the 96 in-scope radii, 0 lay outside the ladder; with those entered at their coded values the median x of P was -0.055. One radius fixed from development data before the freeze (0.133417) gave abs(median x) 0.023 and a half width of x of 0.088 on the same orbits: it would have met bars D1 and D2. No single radius can meet bar D3. Reported with no bar: the measured radius of the nearest development orbit of the reference table of comparator NN (linearly stable development orbits of the family with a measured radius inside their ladder; not every measured development orbit is in it), a prediction that uses the two masses of the orbit only, was right on 0.961 of the near pairs (P: 0.969) and had a half width of x of 0.049 (P: 0.049). 44 of the 96 orbits lay more than 10 grid steps from every orbit of that table; on those the median x of P was -0.049.

**The bars.**

| bar | role | statistic | bar value | observed | met |
|---|---|---|---|---|---|
| D1 | level | abs(median x) of P at most 0.15 | <= 0.15 | 0.055 | yes |
| D2 | second | half width of x of P at most 0.14 | <= 0.14 | 0.049 | yes |
| D3 | second | half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits | <= 0.8 | 0.555 | yes |

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 0.18 decades.

**Counts.** 209 of the 256 candidates were walked; all 209 were linearly stable: 96 in scope, 73 short-horizon (of which the first 32 were measured) and 40 out of scope for another reason. Is the set informative? The frozen report prints: "Yes. Share of in-scope radii outside the ladder 0.000; share of in-scope orbits with a technical failure 0.000."

**P and the comparators on the 96 in-scope orbits** (384 near pairs).

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.969 [0.951, 0.984] [0.938, 0.995] | 372 of 384 | -0.055 [-0.070, -0.049] [-0.079, -0.041] | 0.049 | 96 | 96 | 0.65 / 0.65 | 0.980 / 0.980 | 0 |
| C1 (rho_S2) | 0.831 [0.802, 0.859] [0.781, 0.878] | 319 of 384 | +0.168 [+0.159, +0.186] [+0.147, +0.199] | 0.058 | 96 | 86 | 0.69 / 0.69 | 0.930 / 0.930 | 0 |
| comparator C2 (rho_geo without the cap) | 0.969 [0.951, 0.984] [0.938, 0.995] | 372 of 384 | -0.055 [-0.070, -0.049] [-0.079, -0.041] | 0.049 | 96 | 96 | 0.65 / 0.65 | 0.980 / 0.980 | 0 |
| C0 (one refitted radius) | 0.956 [0.932, 0.977] [0.909, 0.995] | 367 of 384 | +0.023 [+0.013, +0.031] [-0.031, +0.033] | 0.088 | 96 | - | - / - | 0.972 / 0.972 | 0 |
| C3 (one radius fixed from development data) | 0.956 [0.932, 0.977] [0.909, 0.995] | 367 of 384 | +0.023 [+0.013, +0.031] [-0.031, +0.033] | 0.088 | 96 | 92 | - / - | 0.972 / 0.972 | 0 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.961 [0.943, 0.979] [0.927, 0.990] | 369 of 384 | +0.012 [-0.004, +0.025] [-0.007, +0.025] | 0.049 | 96 | 95 | 0.69 / 0.69 | 0.981 / 0.981 | 0 |
| P, dense cloud of 512 directions | 0.971 [0.956, 0.987] [0.940, 0.995] | 373 of 384 | -0.046 [-0.058, -0.034] [-0.070, -0.028] | 0.048 | 96 | 96 | 0.65 / 0.65 | 0.982 / 0.982 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.133. Radius of C3: 0.1334 (column C3 of the orbit table; equal to the number registered in the script).

**Paired differences in the share of near pairs right** (P minus the other; none of these rows carries a bar in set D, and no verdict attaches).

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | +0.138 | [+0.102, +0.174] | [+0.081, +0.195] | 1.000 |
| P minus comparator C2 (rho_geo without the cap) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus C0 (one refitted radius) | +0.013 | [+0.003, +0.026] | [+0.000, +0.036] | 0.994 |
| P minus NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | +0.008 | [-0.013, +0.029] | [-0.026, +0.044] | 0.722 |
| P minus C3 (one radius fixed from development data) | +0.013 | [+0.003, +0.026] | [+0.000, +0.036] | 0.994 |
| P minus P, dense cloud of 512 directions | -0.003 | [-0.008, +0.000] | [-0.008, +0.000] | 0.000 |

abs(median x) of P minus that of C1: -0.113 [-0.132, -0.096]; half width of P minus that of C1: -0.010 [-0.042, +0.002].

The cap binds on no orbit of this set, so comparator C2 equals P on every orbit.

**Further statistics without a bar.**

- Predictions shuffled among the orbits. Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.947, 95 % point 0.953; share of shuffles at least as good as P: 0.0005.
- Every orbit weighted alike. The pooled share of near pairs right weights an orbit by its number of near pairs (4 to 4 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.969; C1 (rho_S2) 0.831; comparator C2 (rho_geo without the cap) 0.969; C0 (one refitted radius) 0.956; C3 (one radius fixed from development data) 0.956. P minus C0: +0.013 (pooled: +0.013).
- Comparator NN. NN uses the two masses of the orbit and the radii measured in development, and nothing else. Share of near pairs right: NN 0.961, P 0.969. Half width of x: NN 0.049, P 0.049; median x of NN +0.012. In-scope orbits more than 10 grid steps from every development orbit of the reference table of this comparator (not every measured development orbit is in it): 44; median x of P on them -0.049 (44 orbits with an x). Grid steps to the nearest measured orbit, 16 % / 50 % / 84 %: 4.2 / 10 / 16.
- The fixed radius C3 against the bars on x: abs(median x) 0.023 and half width of x 0.088, against the bar values 0.15 and 0.14; its ratio for D3 is 1.000 (fixed sentence above; table "The other candidates against the bars of the primary" in Appendix B).
- Level shift at the measured radius. Median level shift of the draws at the rung nearest the measured radius (96 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.025 / 0.043 / 0.050 / 0.058; above 0.05: 18; above 0.1: 0 (0.000).
- Margin of the test for the number of circuits of a record (protocol 10.11). Number of circuits K: the smallest state mismatch at a rejected K over the 96 in-scope orbits is 0.818 (threshold 1e-4).
- Width of the intervals. Cells: 16 cells in (m1, m2), 6 to 6 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 1.57; P_minus_C0: 1.56; median_x_P: 1.80; near_P: 1.69.
- Negative controls: none in this set (every walked candidate was linearly stable).

**Stratum** (reported, never deciding; no expectation was registered).

**Stratum: distance in the mass plane to the nearest development orbit of the reference table of comparator NN (column `NN_band`; defined before any neighbour run; reported, never deciding)**

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| near (at most 10 grid steps) | 52 | -0.072 [-0.098, -0.050] | 0.062 | 0.947 / 0.798 / 0.947 / 0.928 | - |
| far (more than 10 grid steps) | 44 | -0.049 [-0.061, -0.034] | 0.030 | 0.994 / 0.869 / 0.994 / 0.989 | - |

**The orbit-level outcome** (no bar in this set). By protocol 7.6 the orbit-level outcome of set D is uninformative: 15 in-scope orbits fall in the smaller measured class, fewer than the 20 that the protocol asks for (`r3_analysis_D.json`, block `orbit_level`: "15 in-scope orbits in the smaller outcome class, fewer than 20"). The numbers below are printed as the frozen report prints them and carry no bar. Reference distance 0.1 (rung 0.1): in-scope orbits measured yes / no: 81 / 15; negative controls measured yes / no: 0 / 0. 'Regular exactly when linearly stable': balanced accuracy 0.500.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.1 | 1.000 | 0.333 | 0.667 [0.545, 0.794] | 86 of 96 | 0.896 |
| P = min(rho_geo, 1.41 / E_perp) | 0.056 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| P = min(rho_geo, 1.41 / E_perp) | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |

**The 32 short-horizon orbits** (out of scope; measured for the horizon hypothesis; reported apart, no bar). short horizon only: 32 orbits; radius below / inside / above the ladder: [0, 32, 0].

| candidate | share of near pairs right | median x | half width | orbits in x |
|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.977 | +0.059 | 0.033 | 32 |
| C1 (rho_S2) | 0.680 | +0.359 | 0.073 | 32 |
| comparator C2 (rho_geo without the cap) | 0.977 | +0.059 | 0.033 | 32 |
| C3 (one radius fixed from development data) | 1.000 | +0.018 | 0.024 | 32 |
| C0 (one refitted radius) | 1.000 | - | - | - |

**The horizon outcome** (secondary; no deciding bar; it enters no verdict). The 32 short-horizon orbits were followed, with the same neighbours, to 8,000 periods. The registered hypothesis reads: "the median x of the short-horizon orbits is closer to the in-scope median x at 8,000 periods than at 2,000" (protocol 7.8). Outcome word of the frozen script: **closer**.

> Horizon (secondary; no deciding bar): the median x of the 32 short-horizon orbits of set D with both radii inside the ladder was +0.059 at 2,000 periods and +0.047 at 8,000 periods; the median x of the in-scope orbits at 2,000 periods was -0.055. The distance between the two medians fell from 0.115 to 0.102 (difference +0.013, 95 % interval [+0.003, +0.025]; share of the distance at 2,000 periods that closed: +0.11), so the median x of the short-horizon orbits is closer to the in-scope median x at 8,000 periods than at 2,000.

| radius compared with | short-horizon orbits scored | median x, short, main / long | median x, in scope, main | distance main / long | main minus long [95 % interval] | radius smaller / equal / larger at the long horizon | median change (dex) |
|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 32 | +0.059 / +0.047 | -0.055 | 0.115 / 0.102 | +0.013 [+0.003, +0.025] | 27 / 5 / 0 | -0.011 [-0.015, -0.007] |
| C1 (rho_S2) | 32 | +0.359 / +0.344 | +0.168 | 0.191 / 0.176 | +0.014 [+0.000, +0.021] | 27 / 5 / 0 | -0.011 [-0.015, -0.007] |
| comparator C2 (rho_geo without the cap) | 32 | +0.059 / +0.047 | -0.055 | 0.115 / 0.102 | +0.013 [+0.003, +0.025] | 27 / 5 / 0 | -0.011 [-0.015, -0.007] |

Short-horizon orbits with both runs: 32. Radius below / inside / above the ladder at 2000 periods: [0, 32, 0]; at 8000: [0, 32, 0]. Protocol 10.19 said in advance that this hypothesis is close to decided by its construction: a radius can hardly grow with the horizon, and the short-horizon orbits start above the in-scope median. The in-scope orbits were read at 2,000 periods only.

### 3.3 Set C2: fresh orbits of `roadmap_case2`

**What the set is and why it was included** (protocol 6.4). `liliao_large/roadmap_case2` is a catalogue family of 35,895 records, the family on which the scores of rounds 1 and 2 were developed. No number of the rule was tuned on it; the form of rho_geo was chosen with it in view. The set asks the same question as set D on a second catalogue family. A walk through the draw order took the first 96 in-scope orbits; the ladder has 9 rungs from 1e-5 to 0.1. One expectation was registered: "P slightly worse than C1 here" (protocol 6.4 and 10.6; in development 0.857 against 0.917 of the near pairs). The observed numbers of P and C1 are in the tables below; no verdict attaches to that comparison.

**The fixed sentence of the set.**

> Transfer of the numbers to a catalogue family seen in development: on 96 fresh in-scope orbits of roadmap_case2 the rule with P, with no number refitted, met both registered bars over 2,000 periods (abs(median x) of P at most 0.20: observed 0.142; share of near pairs right of P minus that of one refitted radius at least +0.03: observed +0.115). Of the 118 linearly stable candidates examined, 22 were out of scope; the rule makes no statement about them. Of the 96 in-scope radii, 0 lay outside the ladder; with those entered at their coded values the median x of P was -0.142. Reported with no bar: the measured radius of the nearest development orbit of the reference table of comparator NN (linearly stable development orbits of the family with a measured radius inside their ladder; not every measured development orbit is in it), a prediction that uses the two masses of the orbit only, was right on 0.854 of the near pairs (P: 0.859) and had a half width of x of 0.126 (P: 0.128). 12 of the 96 orbits lay more than 10 grid steps from every orbit of that table; on those the median x of P was -0.193.

**The bars.**

| bar | role | statistic | bar value | observed | met |
|---|---|---|---|---|---|
| C2-1 | level | abs(median x) of P at most 0.20 | <= 0.2 | 0.142 | yes |
| C2-2 | second | share of near pairs right of P minus that of one refitted radius at least +0.03 | >= 0.03 | +0.115 | yes |

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 0.65 decades.

**Counts.** 222 of the 1,024 candidates were walked: 96 in scope, 22 short-horizon (not measured) and 104 linearly unstable (not measured in this set). The two candidates named in files under `data/` that the exclusion search did not read (protocol 6.4) were not reached by the walk. Is the set informative? The frozen report prints: "Yes. Share of in-scope radii outside the ladder 0.000; share of in-scope orbits with a technical failure 0.000."

**P and the comparators on the 96 in-scope orbits** (192 near pairs).

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.859 [0.812, 0.901] [0.807, 0.906] | 165 of 192 | -0.142 [-0.161, -0.098] [-0.163, -0.089] | 0.128 | 96 | 80 | 0.87 / 0.87 | 0.961 / 0.961 | 0 |
| C1 (rho_S2) | 0.885 [0.844, 0.927] [0.823, 0.938] | 170 of 192 | +0.030 [-0.036, +0.070] [-0.072, +0.097] | 0.198 | 96 | 83 | 0.89 / 0.89 | 0.975 / 0.975 | 0 |
| comparator C2 (rho_geo without the cap) | 0.859 [0.812, 0.901] [0.807, 0.906] | 165 of 192 | -0.142 [-0.161, -0.098] [-0.163, -0.089] | 0.128 | 96 | 80 | 0.87 / 0.87 | 0.961 / 0.961 | 0 |
| C0 (one refitted radius) | 0.745 [0.724, 0.797] [0.724, 0.849] | 143 of 192 | -0.275 [-0.318, +0.207] [-0.304, +0.196] | 0.324 | 96 | - | - / - | 0.909 / 0.909 | 0 |
| C3 (one radius fixed from development data) | 0.714 [0.667, 0.766] [0.620, 0.807] | 137 of 192 | +0.081 [+0.006, +0.188] [-0.050, +0.323] | 0.324 | 96 | 55 | - / - | 0.931 / 0.931 | 0 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.854 [0.807, 0.901] [0.802, 0.896] | 164 of 192 | +0.003 [-0.032, +0.038] [-0.036, +0.046] | 0.126 | 96 | 85 | 0.89 / 0.89 | 0.956 / 0.956 | 0 |
| P, dense cloud of 512 directions | 0.859 [0.812, 0.901] [0.807, 0.906] | 165 of 192 | -0.134 [-0.157, -0.095] [-0.159, -0.088] | 0.130 | 96 | 81 | 0.87 / 0.87 | 0.961 / 0.961 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.00548. Radius of C3: 0.002408 (column C3 of the orbit table; equal to the number registered in the script).

**Paired differences in the share of near pairs right** (P minus the other; no verdict attaches to the rows on C1 and comparator C2; the row on C0 is the statistic of bar C2-2).

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | -0.026 | [-0.083, +0.031] | [-0.094, +0.036] | 0.166 |
| P minus comparator C2 (rho_geo without the cap) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus C0 (one refitted radius) | +0.115 | [+0.057, +0.151] | [+0.015, +0.146] | 1.000 |
| P minus NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | +0.005 | [-0.052, +0.062] | [-0.052, +0.057] | 0.535 |
| P minus C3 (one radius fixed from development data) | +0.146 | [+0.068, +0.219] | [+0.016, +0.271] | 1.000 |
| P minus P, dense cloud of 512 directions | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |

abs(median x) of P minus that of C1: +0.112 [+0.045, +0.145]; half width of P minus that of C1: -0.070 [-0.100, -0.005].

The cap binds on no orbit of this set, so comparator C2 equals P on every orbit.

**Further statistics without a bar.**

- Predictions shuffled among the orbits. Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.716, 95 % point 0.755; share of shuffles at least as good as P: 0.0005.
- Every orbit weighted alike. The pooled share of near pairs right weights an orbit by its number of near pairs (2 to 2 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.859; C1 (rho_S2) 0.885; comparator C2 (rho_geo without the cap) 0.859; C0 (one refitted radius) 0.745; C3 (one radius fixed from development data) 0.714. P minus C0: +0.115 (pooled: +0.115).
- Comparator NN. NN uses the two masses of the orbit and the radii measured in development, and nothing else. Share of near pairs right: NN 0.854, P 0.859. Half width of x: NN 0.126, P 0.128; median x of NN +0.003. In-scope orbits more than 10 grid steps from every development orbit of the reference table of this comparator (not every measured development orbit is in it): 12; median x of P on them -0.193 (12 orbits with an x). Grid steps to the nearest measured orbit, 16 % / 50 % / 84 %: 3 / 7 / 9.8.
- Level shift at the measured radius. Median level shift of the draws at the rung nearest the measured radius (96 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.000 / 0.001 / 0.005 / 0.008; above 0.05: 0; above 0.1: 0 (0.000).
- Margin of the test for the number of circuits of a record (protocol 10.11). Number of circuits K: the smallest state mismatch at a rejected K over the 96 in-scope orbits is 0.367 (threshold 1e-4).
- Width of the intervals. Cells: 16 cells in (m1, m2), 6 to 6 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 1.14; P_minus_C0: 1.39; median_x_P: 1.18; near_P: 1.12.
- Negative controls: none measured in this set.

**Stratum** (reported, never deciding; no expectation was registered).

**Stratum: distance in the mass plane to the nearest development orbit of the reference table of comparator NN (column `NN_band`; defined before any neighbour run; reported, never deciding)**

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| near (at most 10 grid steps) | 84 | -0.139 [-0.156, -0.084] | 0.127 | 0.863 / 0.881 / 0.863 / 0.750 | - |
| far (more than 10 grid steps) | 12 | -0.193 [-0.245, -0.098] | 0.113 | 0.833 / 0.917 / 0.833 / 0.833 | - |

**The orbit-level outcome** (no bar in this set). Reference distance 0.003 (rung 0.003): in-scope orbits measured yes / no: 48 / 48; negative controls measured yes / no: 0 / 0. 'Regular exactly when linearly stable': balanced accuracy 0.500.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.003 | 0.917 | 0.646 | 0.781 [0.700, 0.858] | 75 of 96 | 0.781 |
| P = min(rho_geo, 1.41 / E_perp) | 0.001 | 0.977 | 0.750 | 0.864 [0.688, 0.995] | 92 of 96 | 0.958 |
| P = min(rho_geo, 1.41 / E_perp) | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |

### 3.4 Set L: elliptic Lagrange solutions

**What the set is and why it was included** (protocol 6.5). In an elliptic Lagrange solution the three bodies sit at the corners of an equilateral triangle that changes size and turns, each on an ellipse. The family is generated by a module of this campaign, not taken from a catalogue. It was seen in development: the cap was designed on it, and the cap constant 1.41 was tuned on 24 of its development orbits. The set asks whether the rule with that cap meets its bars on new draws of the same family; its fixed sentence says that this is not a statement about transfer. A walk in draw order through the list of 480 candidates (328 were walked) took the first 64 in-scope orbits and 16 linearly unstable ones; the ladder has 17 rungs from 1e-5 to 0.1. The two parameters that appear below are beta, the mass parameter of the family, and e, the eccentricity of the ellipses ("Terms").

**The fixed sentence of the set.**

> Generated family seen in development: on 64 fresh in-scope elliptic Lagrange solutions the rule with P, with no number refitted, met both registered bars over 2,000 periods (abs(median x) of P at most 0.20: observed 0.048; share of near pairs right of P minus that of one refitted radius at least +0.03: observed +0.115). The cap constant 1.41 was tuned on 24 development orbits of this family and the form of the cap was chosen with this family in view, so this is not a statement about transfer. Of the 64 linearly stable candidates examined, 0 were out of scope; the rule makes no statement about them. Of the 64 in-scope radii, 1 lay outside the ladder; with those entered at their coded values the median x of P was -0.048.

**The bars.**

| bar | role | statistic | bar value | observed | met |
|---|---|---|---|---|---|
| L1 | level | abs(median x) of P at most 0.20 | <= 0.2 | 0.048 | yes |
| L2 | second | share of near pairs right of P minus that of one refitted radius at least +0.03 | >= 0.03 | +0.115 | yes |

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 1.10 decades.

**Counts.** 328 of the 480 candidates were walked: 64 in scope and 264 linearly unstable, of which 16 were measured as negative controls. One in-scope radius lay below the ladder; it has no x and enters the near pairs with its coded value. Is the set informative? The frozen report prints: "Yes. Share of in-scope radii outside the ladder 0.016; share of in-scope orbits with a technical failure 0.000."

**P and the comparators on the 64 in-scope orbits** (253 near pairs). This is the one set on which the cap changes the prediction for many orbits (it binds on 37 of 64), so the row of comparator C2, rho_geo without the cap, differs from the row of P. No verdict attaches to the difference.

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.826 [0.783, 0.870] [0.758, 0.887] | 209 of 253 | -0.048 [-0.098, +0.005] [-0.122, +0.077] | 0.233 | 63 | 54 | 0.83 / 0.82 | 0.958 / 0.966 | 0 |
| C1 (rho_S2) | 0.735 [0.688, 0.787] [0.660, 0.808] | 186 of 253 | -0.113 [-0.340, -0.014] [-0.453, -0.001] | 0.366 | 63 | 36 | 0.87 / 0.86 | 0.907 / 0.938 | 0 |
| comparator C2 (rho_geo without the cap) | 0.711 [0.660, 0.762] [0.637, 0.780] | 180 of 253 | -0.230 [-0.424, -0.185] [-0.494, -0.180] | 0.348 | 63 | 35 | 0.86 / 0.85 | 0.889 / 0.931 | 0 |
| PN = min(rho_geo, 5.12 x N3) | 0.826 [0.785, 0.867] [0.773, 0.875] | 209 of 253 | -0.012 [-0.057, +0.089] [-0.051, +0.129] | 0.243 | 63 | 49 | 0.90 / 0.89 | 0.959 / 0.966 | 0 |
| C0 (one refitted radius) | 0.711 [0.664, 0.762] [0.664, 0.767] | 180 of 253 | -0.063 [-0.240, +0.074] [-0.302, +0.082] | 0.549 | 63 | - | - / - | 0.882 / 0.918 | 0 |
| C3 (one radius fixed from development data) | 0.711 [0.660, 0.762] [0.652, 0.767] | 180 of 253 | -0.028 [-0.206, +0.074] [-0.285, +0.117] | 0.549 | 63 | 33 | - / - | 0.882 / 0.918 | 0 |
| P, dense cloud of 512 directions | 0.830 [0.787, 0.874] [0.759, 0.893] | 210 of 253 | -0.057 [-0.110, -0.007] [-0.130, +0.070] | 0.234 | 63 | 53 | 0.82 / 0.82 | 0.959 / 0.967 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.00421. Radius of C3: 0.003896 (column C3 of the orbit table; equal to the number registered in the script). The row PN is the cap that was not chosen (protocol 3.7, 3.9); N3 is a length from the normal form of the orbit ("Terms": secondary readings).

**Paired differences in the share of near pairs right** (P minus the other; no verdict attaches to the rows on C1, comparator C2 and PN; the row on C0 is the statistic of bar L2).

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | +0.091 | [+0.033, +0.148] | [+0.028, +0.162] | 0.999 |
| P minus comparator C2 (rho_geo without the cap) | +0.115 | [+0.069, +0.162] | [+0.056, +0.182] | 1.000 |
| P minus C0 (one refitted radius) | +0.115 | [+0.056, +0.170] | [+0.047, +0.168] | 1.000 |
| P minus PN = min(rho_geo, 5.12 x N3) | +0.000 | [-0.055, +0.055] | [-0.063, +0.070] | 0.467 |
| P minus C3 (one radius fixed from development data) | +0.115 | [+0.057, +0.172] | [+0.051, +0.172] | 1.000 |
| P minus P, dense cloud of 512 directions | -0.004 | [-0.012, +0.000] | [-0.012, +0.000] | 0.000 |

abs(median x) of P minus that of C1: -0.065 [-0.318, +0.051]; half width of P minus that of C1: -0.133 [-0.265, -0.011].

**Further statistics without a bar.**

- Predictions shuffled among the orbits. Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.655, 95 % point 0.688; share of shuffles at least as good as P: 0.0005.
- Every orbit weighted alike. The pooled share of near pairs right weights an orbit by its number of near pairs (1 to 4 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.828; C1 (rho_S2) 0.738; comparator C2 (rho_geo without the cap) 0.715; C0 (one refitted radius) 0.703; C3 (one radius fixed from development data) 0.703. P minus C0: +0.125 (pooled: +0.115).
- Linearly unstable orbits measured as controls (counts only). Negative controls (linearly unstable orbits, predicted 'not regular' at every rung): 16 orbits, 272 (orbit, rung) pairs, 0 pairs with at least half of the neighbours regular; 0 orbits have such a rung. By rung: 1e-05: 0, 1.78e-05: 0, 3.16e-05: 0, 5.62e-05: 0, 0.0001: 0, 0.000178: 0, 0.000316: 0, 0.000562: 0, 0.001: 0, 0.00178: 0, 0.00316: 0, 0.00562: 0, 0.01: 0, 0.0178: 0, 0.0316: 0, 0.0562: 0, 0.1: 0.
- Level shift at the measured radius. Median level shift of the draws at the rung nearest the measured radius (63 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.001 / 0.005 / 0.022 / 0.059; above 0.05: 1; above 0.1: 0 (0.000).
- Margin of the test for the number of circuits of a record (protocol 10.11). Number of circuits K: the smallest state mismatch at a rejected K over the 64 in-scope orbits is 0.418 (threshold 1e-4).
- Width of the intervals. Cells: 16 cells in (beta, e), 4 to 4 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 1.16; P_minus_C0: 1.06; median_x_P: 1.93; near_P: 1.48.
- Comparator NN is not defined for a generated family.

**Stratum, with the expectation registered in advance beside the observation** (protocol 7.9; the expectation is the median x of P on the development orbits of the level).

**Stratum: band of the mass parameter beta (column `beta_band`; defined before any neighbour run; reported, never deciding)**

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| 0.08 to 0.12 | 11 | +0.073 [-0.024, +0.097] | 0.080 | 0.932 / 0.568 / 0.591 / 0.864 | median x +0.47; development orbits 12 |
| rest | 53 | -0.079 [-0.125, -0.035] | 0.248 | 0.804 / 0.770 / 0.737 / 0.679 | median x -0.08; development orbits 43 |

**The orbit-level outcome** (no bar in this set). Reference distance 0.00316 (rung 0.00316): in-scope orbits measured yes / no: 35 / 29; negative controls measured yes / no: 0 / 16. 'Regular exactly when linearly stable': balanced accuracy 0.678.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.00316 | 0.829 | 0.911 | 0.870 [0.792, 0.938] | 54 of 64 | 0.844 |
| P = min(rho_geo, 1.41 / E_perp) | 0.00562 | 0.444 | 0.919 | 0.682 [0.562, 0.805] | 49 of 64 | 0.766 |
| P = min(rho_geo, 1.41 / E_perp) | 0.00178 | 1.000 | 0.886 | 0.943 [0.890, 0.986] | 60 of 64 | 0.938 |

### 3.5 Set H: retrograde hierarchical orbits

**What the set is and why it was included** (protocol 6.6, 7.4). The family `hier114` is generated by a module of this campaign: an inner pair of bodies and an outer body that turns in the opposite sense. Its main parameter is the nominal period ratio X (outer over inner revolution time); q_in, which appears below, is the mass ratio of the inner pair. It was seen in development (a development set of 60 orbits, 6 of them pilot orbits), and it contains the catalogue family of set D as a slice. No number of the rule was tuned on it; its bar and its expectations were placed with the development outcomes in view. The set has one bar, on the size of the radius at the median, because in development one refitted radius was right on as many near pairs as the rule (336 against 327 of 406; protocol 7.4). Its fixed sentence therefore makes no statement that the rule tells the orbits of the family apart. A walk through the draw order took the first 64 in-scope orbits and the one linearly unstable orbit met on the way; the ladder has 22 rungs from 1e-5 to 1.

**The fixed sentence of the set.**

> Generated family seen in development (retrograde hierarchical; it contains roadmap_case1): on 64 fresh in-scope orbits the predicted radius P had the registered size (within a factor 1.78 at the median) over 2,000 periods (abs(median x) of P at most 0.25: observed 0.167). This set tests the size of the radius along the period ratio X only. In development one radius for every orbit was right as often as the rule, so no statement that the rule tells the orbits of this family apart is made. Of the 64 linearly stable candidates examined, 0 were out of scope; the rule makes no statement about them. Of the 64 in-scope radii, 0 lay outside the ladder; with those entered at their coded values the median x of P was -0.167. Reported with no bar: refitted on these outcomes, a power law in the period ratio X (two numbers) was right on 0.916 of the near pairs, one radius per band of X on 0.920, the best single radius on 0.826, and P on 0.804. Qualification, registered in advance: for 32 of the 64 orbits the predicted radius lies where the median level shift of a draw exceeds 0.05, so that the neighbours are not small displacements of the orbit; there the measurement describes the cloud as sampled. On the other 32 orbits the median x of P is +0.037; on the 32 it is -0.235.

**The bar.**

| bar | role | statistic | bar value | observed | met |
|---|---|---|---|---|---|
| H1 | level | abs(median x) of P at most 0.25 | <= 0.25 | 0.167 | yes |

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 0.46 decades.

**Counts.** 65 of the 1,200 candidates were walked: 64 in scope and 1 linearly unstable. Is the set informative? The frozen report prints: "Yes. Share of in-scope radii outside the ladder 0.000; share of in-scope orbits with a technical failure 0.000."

**P and the comparators on the 64 in-scope orbits** (499 near pairs).

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.804 [0.779, 0.829] [0.782, 0.826] | 401 of 499 | -0.167 [-0.205, -0.110] [-0.216, -0.092] | 0.218 | 64 | 53 | 0.92 / 0.92 | 0.902 / 0.905 | 0 |
| C1 (rho_S2) | 0.832 [0.800, 0.862] [0.798, 0.862] | 415 of 499 | -0.058 [-0.094, +0.033] [-0.122, +0.068] | 0.210 | 64 | 58 | 0.91 / 0.91 | 0.930 / 0.931 | 0 |
| comparator C2 (rho_geo without the cap) | 0.804 [0.779, 0.829] [0.782, 0.826] | 401 of 499 | -0.170 [-0.210, -0.110] [-0.217, -0.092] | 0.218 | 64 | 53 | 0.93 / 0.93 | 0.902 / 0.905 | 0 |
| C0 (one refitted radius) | 0.826 [0.798, 0.857] [0.798, 0.872] | 412 of 499 | -0.040 [-0.085, +0.051] [-0.085, +0.051] | 0.229 | 64 | - | - / - | 0.917 / 0.919 | 0 |
| C3 (one radius fixed from development data) | 0.812 [0.775, 0.846] [0.760, 0.861] | 405 of 499 | +0.039 [-0.022, +0.142] [-0.059, +0.196] | 0.229 | 64 | 60 | - / - | 0.936 / 0.936 | 0 |
| P, dense cloud of 512 directions | 0.806 [0.782, 0.830] [0.784, 0.827] | 402 of 499 | -0.168 [-0.206, -0.112] [-0.211, -0.099] | 0.218 | 64 | 57 | 0.92 / 0.92 | 0.903 / 0.906 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.154. Radius of C3: 0.1283 (column C3 of the orbit table; equal to the number registered in the script).

**Paired differences in the share of near pairs right** (P minus the other; none of these rows carries a bar in set H, and no verdict attaches).

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | -0.028 | [-0.058, +0.002] | [-0.060, +0.006] | 0.031 |
| P minus comparator C2 (rho_geo without the cap) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus C0 (one refitted radius) | -0.022 | [-0.062, +0.014] | [-0.075, +0.012] | 0.100 |
| P minus C3 (one radius fixed from development data) | -0.008 | [-0.050, +0.036] | [-0.062, +0.048] | 0.342 |
| P minus P, dense cloud of 512 directions | -0.002 | [-0.006, +0.000] | [-0.006, +0.000] | 0.000 |

abs(median x) of P minus that of C1: +0.109 [+0.054, +0.154]; half width of P minus that of C1: +0.008 [-0.063, +0.081].

The cap binds on 4 of the 64 orbits and changes no count of near pairs right (the rows of P and comparator C2 hold the same 401 of 499).

**The rules that know the period ratio X** (reported; no bar; both are fitted on the outcomes they are scored on). Power law log10 rho_50 = -1.157 +0.614 x log10 X, least squares on 64 in-scope orbits with a radius inside the ladder: share of near pairs right 0.916. One radius refitted in each band of X (4 groups): 0.920. P: 0.804. C0: 0.826. Both rules are fitted on the outcomes they are scored on.

**Further statistics without a bar.**

- Predictions shuffled among the orbits. Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.683, 95 % point 0.712; share of shuffles at least as good as P: 0.0005.
- Every orbit weighted alike. The pooled share of near pairs right weights an orbit by its number of near pairs (6 to 8 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.803; C1 (rho_S2) 0.831; comparator C2 (rho_geo without the cap) 0.803; C0 (one refitted radius) 0.820; C3 (one radius fixed from development data) 0.806. P minus C0: -0.017 (pooled: -0.022).
- Linearly unstable orbits measured as controls (counts only). Negative controls (linearly unstable orbits, predicted 'not regular' at every rung): 1 orbits, 22 (orbit, rung) pairs, 2 pairs with at least half of the neighbours regular; 1 orbits have such a rung. By rung: 1e-05: 0, 3.16e-05: 0, 0.0001: 0, 0.000316: 0, 0.001: 0, 0.00178: 0, 0.00316: 0, 0.00562: 0, 0.01: 0, 0.0178: 0, 0.0316: 1, 0.0422: 1, 0.0562: 0, 0.075: 0, 0.1: 0, 0.133: 0, 0.178: 0, 0.237: 0, 0.316: 0, 0.422: 0, 0.562: 0, 1: 0.
- Level shift at the measured radius. Median level shift of the draws at the rung nearest the measured radius (64 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.022 / 0.042 / 0.079 / 0.133; above 0.05: 27; above 0.1: 5 (0.078).
- Margin of the test for the number of circuits of a record (protocol 10.11). Number of circuits K: the smallest state mismatch at a rejected K over the 64 in-scope orbits is 0.705 (threshold 1e-4).
- Width of the intervals. Cells: 16 cells in (X, q_in), 4 to 4 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 1.11; P_minus_C0: 1.14; median_x_P: 1.30; near_P: 0.89.

**Strata, with the expectation registered in advance beside the observation** (protocol 7.9; the expectation is the median x of P on the development orbits of the level).

**Stratum: band of the nominal period ratio X (column `X_band`; defined before any neighbour run; reported, never deciding)**

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| 1 to 1.5 | 12 | +0.166 [-0.094, +0.330] | 0.230 | 0.785 / 0.796 / 0.785 / 0.914 | median x +0.19; development orbits 9 |
| 1.5 to 2.5 | 15 | -0.075 [-0.124, +0.065] | 0.109 | 0.862 / 0.845 / 0.862 / 0.888 | median x -0.12; development orbits 11 |
| 2.5 to 4 | 11 | -0.170 [-0.241, +0.297] | 0.273 | 0.761 / 0.807 / 0.761 / 0.932 | median x -0.09; development orbits 15 |
| 4 to 8 | 26 | -0.235 [-0.255, -0.216] | 0.039 | 0.797 / 0.851 / 0.797 / 0.936 | median x -0.22; development orbits 18 |

**Stratum: median level shift of the draws at the rung nearest P above 0.05 (column `large_displacement`; defined before any neighbour run; reported, never deciding)**

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| yes | 32 | -0.235 [-0.248, -0.216] | 0.042 | 0.796 / 0.864 / 0.796 / 0.920 | median x -0.22; development orbits 26 |
| no | 32 | +0.037 [-0.092, +0.194] | 0.215 | 0.811 / 0.799 / 0.811 / 0.888 | median x +0.12; development orbits 27 |

Large displacements: 32 of the in-scope orbits are flagged (0.500); the registered qualification of the verdict sentence applies above 0.25: yes. This is the qualification that the fixed sentence of the set carries: for the flagged orbits the measurement describes the cloud as sampled, and whether a misfit there belongs to the rule or to the sampler cannot be separated (protocol 10.9).

**The orbit-level outcome** (no bar in this set). Reference distance 0.133 (rung 0.133): in-scope orbits measured yes / no: 35 / 29; negative controls measured yes / no: 0 / 1. 'Regular exactly when linearly stable': balanced accuracy 0.517.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.133 | 0.943 | 0.667 | 0.805 [0.711, 0.892] | 52 of 64 | 0.812 |
| P = min(rho_geo, 1.41 / E_perp) | 0.1 | 0.880 | 0.800 | 0.840 [0.721, 0.945] | 55 of 64 | 0.859 |
| P = min(rho_geo, 1.41 / E_perp) | 0.178 | 1.000 | 0.800 | 0.900 [0.833, 0.961] | 56 of 64 | 0.875 |

### 3.6 Set U: prograde hierarchical orbits, the family not seen in development

**What the set is and why it was included** (protocol 6.7). The family `hpro114` is the construction of the family of set H with the outer body turning in the same sense as the inner pair: it is the second branch of a construction whose other branch was seen in development. It was the one set of the test that could speak about a family that played no part in building the rule. Before the freeze no candidate radius, and no comparison of a prediction with an outcome, existed for any orbit of it. What had been seen (protocol 6.7): a grid of stability data and six pilot orbits with neighbour runs, measured blind by experiment 114. Those observations were used to set the region of the set, its ladder (25 rungs from 1e-5 to 0.562), its cost estimate, and the conditions under which the set is declared uninformative; they were used for no bar and no expected value. A walk in draw order through the list of 600 candidates (176 were walked) took the first 64 in-scope orbits and 16 linearly unstable ones. As in set H, X is the nominal period ratio and q_in the mass ratio of the inner pair.

**The fixed sentence of the set.**

> Set U is uninformative (for 11 of 64 in-scope orbits the share at the top rung (0.562) is above 0.1, more than 0.10 of the orbits); no statement about the family not seen in development is made.

**Why the set is uninformative.** Protocol 7.6 lists, for set U, this condition among others: the set is uninformative when more than 10 % of its in-scope orbits have a share above 0.1 at the top rung of the ladder (0.562). The reason given when the condition was proposed, from the pilot and before the freeze, is that the label then no longer describes a neighbourhood (`experiments/114_unseen_family/README.md`, section 14, item 6): more than a tenth of the neighbours still count as regular at a distance of more than half the orbit's own size. The frozen report prints:

- **No: for 11 of 64 in-scope orbits the share at the top rung (0.562) is above 0.1, more than 0.10 of the orbits.** Share of in-scope radii outside the ladder 0.000; share of in-scope orbits with a technical failure 0.000.
- Top rung 0.562: 11 in-scope orbits with a share above 0.1 (0.172 of them).

So 11 of the 64 in-scope orbits triggered the condition, against a limit of 10 % of the orbits. This is the only condition of protocol 7.6 that holds for set U; the others are clear, and every condition is clear for the other five sets (`results/110_round3_test/recompute/b1_radii_bars/REPORT.md`, section 1). The second measurement at 8,000 periods, whose failure would also have made the set uninformative, met its registered check; the frozen report prints: "Second measurement at 8000 periods (rungs around the fall, same neighbours): 12 in-scope orbits with a long curve, 12 with both radii inside those rungs; median change of log10 rho_50 -0.022, largest in size 0.110. Passed."

**This outcome was named as likely in advance.** Protocol 10.13, written before the freeze: "'Uninformative' is a likely outcome of set U." One of the five linearly stable pilot orbits, the one at the largest period ratio, had met the condition. The protocol did not forecast a rate; it gave an arithmetic statement under an assumption: "If orbits above some X between 7 and 8.5 behave like that pilot orbit, between 5 % and 23 % of the in-scope orbits trigger the condition, and the set is voided when that X lies below about 8.07. (Arithmetic on the registered region; nothing was computed on hpro114 for it.)" It left the condition as experiment 114 had proposed it, because "changing it now would be one more choice made with the pilot in view". The same passage ends: "If U is uninformative, round 3 says nothing about transfer."

**What follows.** Set U has no verdict "met" and none "not met". The registered test makes no statement about the family not seen in development (the second branch of a construction whose other branch was seen in development). An uninformative set is not measured again and not redrawn (protocol 7.6).

**The two bar statistics of set U, with the numbers that the frozen report prints. No verdict attaches to either.**

| bar | statistic | bar value | observed |
|---|---|---|---|
| U1 | abs(median x) of P at most 0.30 | <= 0.3 | 0.184 |
| U2 | share of near pairs right of P minus that of one refitted radius at least +0.03 | >= 0.03 | +0.016 |

This is the one table of section 3 whose rows are not copied whole: the frozen report prints two more columns for these rows, the role of the bar and a column "met" (yes / no), which is the script's comparison of one number with one bar value. Both are left out here because no verdict attaches to a statistic of an uninformative set; Appendix B.6 has the table unchanged.

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 1.02 decades. This report draws no reading from the two numbers, and neither does the logbook: the coordinator withdrew the one remark that did (section 4).

**Counts.** 176 of the 600 candidates were walked: 159 in scope, of which the first 64 were taken; 16 linearly unstable, measured as negative controls; 1 linearly stable and out of scope, not measured. All 64 in-scope radii lay inside the ladder.

**Rows of the table of candidates, as the frozen report prints them (the same rows as for the other sets; the frozen table has nine further rows of secondary readings, all in Appendix B.6). No verdict attaches to any row.**

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.746 [0.706, 0.785] [0.682, 0.806] | 370 of 496 | +0.184 [+0.108, +0.231] [+0.035, +0.327] | 0.266 | 64 | 41 | 0.70 / 0.70 | 0.931 / 0.940 | 0 |
| C1 (rho_S2) | 0.802 [0.760, 0.843] [0.751, 0.855] | 398 of 496 | +0.061 [-0.006, +0.158] [-0.027, +0.202] | 0.219 | 64 | 52 | 0.70 / 0.70 | 0.935 / 0.951 | 0 |
| comparator C2 (rho_geo without the cap) | 0.746 [0.706, 0.785] [0.682, 0.806] | 370 of 496 | +0.184 [+0.108, +0.231] [+0.035, +0.327] | 0.266 | 64 | 41 | 0.70 / 0.70 | 0.931 / 0.940 | 0 |
| C0 (one refitted radius) | 0.730 [0.684, 0.778] [0.659, 0.815] | 362 of 496 | -0.120 [-0.330, -0.008] [-0.456, +0.030] | 0.509 | 64 | - | - / - | 0.794 / 0.883 | 0 |
| C3 (one radius fixed from development data) | 0.552 [0.520, 0.589] [0.502, 0.611] | 274 of 496 | +0.889 [+0.673, +1.009] [+0.496, +1.047] | 0.509 | 64 | 10 | - / - | 0.809 / 0.820 | 0 |
| P, dense cloud of 512 directions | 0.748 [0.708, 0.786] [0.684, 0.808] | 371 of 496 | +0.178 [+0.097, +0.230] [+0.036, +0.319] | 0.263 | 64 | 42 | 0.71 / 0.71 | 0.931 / 0.940 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.154. Radius of C3: 0.01506 (column C3 of the orbit table; equal to the number registered in the script). The cap binds on no orbit of this set, so comparator C2 equals P on every orbit.

**Rows of the table of paired differences in the share of near pairs right, as printed (the same rows as for the other sets; the others are in Appendix B.6). No verdict attaches.**

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | -0.056 | [-0.099, -0.012] | [-0.127, +0.016] | 0.005 |
| P minus comparator C2 (rho_geo without the cap) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus C0 (one refitted radius) | +0.016 | [-0.055, +0.084] | [-0.114, +0.122] | 0.652 |
| P minus C3 (one radius fixed from development data) | +0.194 | [+0.151, +0.237] | [+0.135, +0.254] | 1.000 |
| P minus P, dense cloud of 512 directions | -0.002 | [-0.006, +0.000] | [-0.006, +0.000] | 0.000 |

abs(median x) of P minus that of C1: +0.123 [+0.053, +0.165]; half width of P minus that of C1: +0.047 [-0.020, +0.083].

**Further statistics, as printed; no bar and no verdict.**

- Predictions shuffled among the orbits. Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.631, 95 % point 0.655; share of shuffles at least as good as P: 0.0005.
- Every orbit weighted alike. The pooled share of near pairs right weights an orbit by its number of near pairs (5 to 8 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.742; C1 (rho_S2) 0.798; comparator C2 (rho_geo without the cap) 0.742; C0 (one refitted radius) 0.724; C3 (one radius fixed from development data) 0.549. P minus C0: +0.018 (pooled: +0.016).
- The rules that know the period ratio X (both fitted on the outcomes they are scored on). Power law log10 rho_50 = -3.692 +3.409 x log10 X, least squares on 64 in-scope orbits with a radius inside the ladder: share of near pairs right 0.851. One radius refitted in each band of X (4 groups): 0.877. P: 0.746. C0: 0.730. Both rules are fitted on the outcomes they are scored on.
- Linearly unstable orbits measured as controls (counts only). Negative controls (linearly unstable orbits, predicted 'not regular' at every rung): 16 orbits, 400 (orbit, rung) pairs, 0 pairs with at least half of the neighbours regular; 0 orbits have such a rung. By rung: 1e-05: 0, 3.16e-05: 0, 0.0001: 0, 0.000316: 0, 0.001: 0, 0.00178: 0, 0.00316: 0, 0.00422: 0, 0.00562: 0, 0.0075: 0, 0.01: 0, 0.0133: 0, 0.0178: 0, 0.0237: 0, 0.0316: 0, 0.0422: 0, 0.0562: 0, 0.075: 0, 0.1: 0, 0.133: 0, 0.178: 0, 0.237: 0, 0.316: 0, 0.422: 0, 0.562: 0.
- Level shift at the measured radius. Median level shift of the draws at the rung nearest the measured radius (64 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.017 / 0.100 / 0.178 / 0.492; above 0.05: 44; above 0.1: 32 (0.500).
- Margin of the test for the number of circuits of a record (protocol 10.11). Number of circuits K: the smallest state mismatch at a rejected K over the 64 in-scope orbits is 0.382 (threshold 1e-4).
- Width of the intervals. Cells: 16 cells in (X, q_in), 4 to 4 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 1.65; P_minus_C0: 1.71; median_x_P: 2.36; near_P: 1.58.

**Strata, with the registered expectation beside the observation.** The expectations of set U are not numbers of the family `hpro114`: they are the development orbits of the family of set H whose X lies in the band, that is, what was expected if the prograde branch behaved like the retrograde one at the same X (protocol 7.9).

**Stratum: band of the nominal period ratio X (column `X_band`; defined before any neighbour run; reported, never deciding)**

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| 3 to 4 | 14 | -0.114 [-0.153, +0.131] | 0.200 | 0.819 / 0.724 / 0.819 / 0.752 | median x +0.02; development orbits 10 |
| 4 to 5.5 | 16 | -0.042 [-0.109, +0.076] | 0.128 | 0.852 / 0.773 / 0.852 / 0.875 | median x -0.25; development orbits 5 |
| 5.5 to 7 | 12 | +0.182 [+0.145, +0.220] | 0.050 | 0.812 / 0.969 / 0.812 / 0.938 | median x -0.21; development orbits 12 |
| 7 to 9 | 22 | +0.386 [+0.344, +0.424] | 0.090 | 0.581 / 0.778 / 0.581 / 0.922 | median x -0.26; development orbits 1 |

**Stratum: median level shift of the draws at the rung nearest P above 0.05 (column `large_displacement`; defined before any neighbour run; reported, never deciding)**

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| yes | 43 | +0.231 [+0.182, +0.344] | 0.210 | 0.713 / 0.839 / 0.713 / 0.824 | median x -0.22; development orbits 26 |
| no | 21 | -0.035 [-0.119, +0.127] | 0.184 | 0.814 / 0.727 / 0.814 / 0.702 | median x +0.12; development orbits 27 |

Large displacements: 43 of the in-scope orbits are flagged (0.672); the registered qualification of the verdict sentence applies above 0.25: yes. (The frozen report prints this line for set U as for set H; the sentence of an uninformative set carries no such clause.)

**The orbit-level outcome** (descriptive only: the distance was chosen from the outcomes). Reference distance 0.133 (rung 0.133; chosen from the outcomes as the rung nearest the median measured radius, so this reading is descriptive): in-scope orbits measured yes / no: 28 / 36; negative controls measured yes / no: 0 / 16. 'Regular exactly when linearly stable': balanced accuracy 0.654.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |

## 4. The independent recomputation

Protocol 8.4, step 5, makes a conclusion final only after an agent that wrote neither the pipeline nor the analysis script has recomputed it. The step was run on 27 December 2026 from 04:21 to 05:30 GMT (`LOGBOOK.md` entry 22; workflow script `notes/workflow_tasks/rf-influence-round3-recompute-wf_89c19024-b6b.js`). All tolerances below are those registered in step 5.

**What the five agents did.** Four agents recomputed; a fifth checked their work adversarially, with the task of assuming that the recomputation is weaker than it claims. Their reports are under `results/110_round3_test/recompute/`, their code under `experiments/119_round3_recompute/`.

| Report | What it covers |
|---|---|
| `a_seals_audit/REPORT.md` | step 5 (a): the seals and the manifest checksum against the logbook; an audit of the run record against protocol 8.6 |
| `b1_radii_bars/REPORT.md` | step 5 (b): measured radii of every orbit and the bar statistics, from the raw neighbour records and the sealed predictions, with its own code |
| `b2_radii_bars/REPORT.md` | step 5 (b) a second time, by an agent blind to the first |
| `c_predicted_radii/REPORT.md` | step 5 (c): the predicted radii of the earliest 10 in-scope orbits of each set, from the stored preparation rows |
| `v_check/REPORT.md` | the adversarial check of the four, with a third code of its own for step 5 (b) |

**What agreed, and to what precision** (entry 22; `v_check/REPORT.md` sections 1 and 9).

- *Seals and manifest (a).* The six seals, the three checksums behind each, and the manifest checksum agree in every place they are printed with entries 19 and 20: 270 comparisons, 0 differ. The manifest verifies 93 of 93. The 34 checksums of entry 21 hold. The record files hold 318,872 records: one per planned job, no id twice, none in error. The stage logs hold 32 starts and 32 ends in the registered order.
- *Measured radii, shares, bars, verdicts (b).* Protocol section 7 asks the report to give the value by the protocol text beside the script's wherever the two differ; they do not differ. Three codes written from the protocol text (b1, b2 and the checker's own), reading only the raw neighbour records and the sealed predictions, give the same 657 measured radii as the script (largest relative difference 1.6e-15; tolerance 1e-9), the same 8,550 shares (0 differ), the same 13 bar statistics (largest difference 7.8e-16; tolerance 1e-9), the same 7 verdicts and the same pattern. Both b agents fixed their first pass by checksum before opening any table of the script; neither needed a second pass. No bar statistic lies within 1e-9 of its bar; the nearest that carries a verdict is A2, 0.0243 inside its bar.
- *Predicted radii of 60 orbits (c).* The two quantities that do not depend on a choice of basis (kappa_exact, a weighted average built from the mode projections of protocol 3.2, and rho_S2, the radius of comparator C1) agree to 1.5e-14 (tolerance 1e-5). With the frozen basis function and the pipeline's arithmetic of the phase times, rho_geo, E_perp and P agree to 3.6e-15 (tolerance 1e-9) on all 60 orbits.
- *Set U.* Counted again from the raw neighbour records, 11 of the 64 in-scope orbits have a share above 0.1 at the rung 0.562 (`a_seals_audit/REPORT.md`, section 6; `b1_radii_bars/REPORT.md`, section 6). The registered limit is 10 % of the orbits, that is, more than 6 of 64.
- *Exploratory (outside the registered step 5; it decides nothing).* The audit agent also noted that four further in-scope orbits of set U have 3 regular neighbours of 32 at that rung, a share of 0.094, one neighbour short of a share above 0.1 (`a_seals_audit/REPORT.md`, "Other observations").

**Three points that the recomputation raised.** None is a deviation in the list of protocol 8.6: the audit agent, agent c and the checker each say so, and the coordinator agrees (entry 22). Each bears on how the result should be read.

1. **The 5 % tolerance for a recomputation with its own basis was not met.** Step 5 (c) registered two tolerances for rho_geo, E_perp and P: 1e-9 when the recomputation uses the frozen basis function, and 5 % when it builds its own basis of the space of displacements in which the cloud of directions lives. With its own basis, agent c found 20 of 180 values on 10 of the 60 orbits outside 5 % (largest +11.1 %). Exploratory (outside the registered step 5, which names 60 orbits; it decides nothing): the checker then ran agent c's unchanged first-pass code on all 512 in-scope orbits. P lay outside 5 % on 48 of them (A 1, D 2, set C2 0, L 10, H 14, U 21), outside 10 % on 5 (all in H), and the largest difference was +41.5 % (one orbit of set H). The cause was shown by exchanging only the basis function: the 128 directions of the cloud are fixed in the coordinates of the basis, and the frozen function returns a basis that rounding decides, so another basis is another cloud. Protocol 10.8 had said that rho_geo depends on its cloud by more than 10 % on some orbits; the tolerance of step 5 was set narrower than that, which the coordinator records as its own error in accepting the text. The same section of the protocol had put the dependence of P on the basis lower than the recomputation found it: "P is fixed by the orbit only to within about 3 %", with 0.32 % to 1.93 % for another basis at every phase and 1.8 % to 9.5 % for one rotation of the basis for all phases, measured on five development orbits. The limit registered in advance therefore understated the effect. What it means, in the coordinator's words (entry 22): "the registered P is a number of the frozen code, fixed to the last digits only with bit-identical states; the protocol text alone fixes it to about 1 % with the frozen basis function and to about 5 to 10 % (one orbit in a hundred: more) with another basis." It is stated as a limit of the result (section 5, limit 11), not as a deviation.
2. **The phase-time arithmetic.** The first pass of agent c with the frozen basis function missed the 1e-9 tolerance on all 180 values (by up to 0.56 %), because protocol 3.2, step 1, does not fix the last digits of the times at which the orbit is sampled. With the pipeline's arithmetic for those times (five lines re-typed from the frozen code after the first pass had been fixed by checksum) the agreement is 3.6e-15. The 1e-9 variant is therefore less independent than the text of step 5 suggests: it shows that the stored predictions are what the frozen code gives from the stored preparation rows, and not more (entry 22).
3. **Two differences of wording between the protocol and the code; no number changes.** Protocol 5.2 says that a record without a linear excursion raises an error, while the frozen worker stores the linear excursion only where conditions 1 to 3 of the label hold (protocol 7.7 words it that way); no neighbour meets conditions 1 to 3 without one. And the frozen function for rho_50 writes the interpolation as exp(log a + t (log b - log a)) where the text writes a (b/a)^t; the difference is 1.6e-15.

**Exploratory: the bars with radii from another basis.** This paragraph reports a check that is not part of the registered analysis. It is exploratory and it decides nothing. The checker put the other-basis radii of all 512 in-scope orbits in the place of P and formed the bar statistics again (`v_check/REPORT.md`, section 6). No bar value of A, D, set C2, L or H moved by more than 0.016, and every one of their bars stayed on its side; the seven verdicts and the pattern were the same (entry 22). The bar nearest a change of side was A2 (0.0757 with the registered radii, 0.0777 with the other basis; bar value 0.10). Set U is uninformative whatever P is, because the condition that makes it so uses measured shares only. One number of set U that carries no verdict changed side of its bar value: U2 is 8/496 = 0.016 with the registered radii and 15/496 = 0.030 with another basis of the same space.

**The coordinator's statement on the order of entry 20.** Protocol 8.6 counts it as a deviation if a neighbour run started before the six seals were logged. The audit agent and the checker both reported that the files cannot show the order, because `LOGBOOK.md` keeps only its last write. The coordinator states, from the time stamps of its own tool calls in the session record of 26 December (entry 22, times GMT): at 15:32:54 one command wrote `notes/18_test_run_commands/seals.txt` and appended entry 20 with the six seals to `LOGBOOK.md`, and it printed 0 for the number of neighbour record files; at 15:33:02 one sentence of entry 20 was corrected (the definition of the seal; no seal changed); at 15:33:05 the driver of steps 2 to 4 was started, and the pipeline logged the first neighbour start at 15:33:05. "So the six seals stood in `LOGBOOK.md` about ten seconds before the first neighbour run. No deviation." The same entry corrects two times of entry 21: the driver was started at 15:33:05 GMT (not 15:32:56), and entry 21 was written at 04:18 GMT (not 04:20). The anchor rests on the coordinator's record and on the copies of the seals that the runs wrote themselves.

**One remark withdrawn.** In entry 21, written before the recomputation, the coordinator had added a conditional reading of the two bar statistics of set U. Entry 22 withdraws it: protocol 7.6 provides no conditional reading of an uninformative set, and the checker found that the reading does not even hold from one basis to another, since U2 changes side of its bar value with another basis of the same space (the exploratory paragraph above). Set U is uninformative, whatever P is. This report therefore gives the registered sentence of set U and prints its two statistics as the frozen report does, with no verdict attached.

**Two smaller points, stated for completeness** (entry 22). Step 5 says that the recomputation writes its files under `results/110_round3_test/` only; the coordinator placed the code of the five agents (no output, no orbit table) under `experiments/119_round3_recompute/`, where the campaign keeps all code, and no output lies outside `results/110_round3_test/`. One comment in the code of agent a holds the mass pair of one orbit of set A (not a full id); the id searches of protocol 6.1 read `results/` only, and the file was left as written.

**How independent the recomputation was.** The five reports state these limits themselves; none of them changes a number.

- Agent c used two functions of the frozen code: the frozen basis function, for the 1e-9 variant that step 5 names, and the frozen integrator, which step 5 does not name. An error of the frozen integrator would therefore be common to the script and to agent c (`v_check/REPORT.md`, section 2).
- The 1e-9 variant was not made on stored states of the pipeline: no file stores them. Agent c regenerated them with the frozen integrator and the pipeline's arithmetic of the phase times; that they are the pipeline's states is inferred from the agreement to 3.6e-15 (`v_check/REPORT.md`, section 8, item 2).
- The checker's own code was not blind: the checker had the verdicts of the script from its task text and had opened one analysis file and one orbit table before writing it (`v_check/REPORT.md`, section 2).
- Agent b2 had seen, before its first pass, a file of the pipeline that holds the measured radii of 12 orbits of set U (`second_plan.json`); its code does not read that file (`v_check/REPORT.md`, section 2).
- The three recomputations of step 5 (b) were written from one text by one kind of author, and agree with each other in every bit. A reading of the text that all three share would not show as a difference among them (`v_check/REPORT.md`, section 2).
- The rules of the protocol for cases that did not occur were exercised by no data, so the agreement of the codes shows nothing about them: an abstention of P, an infinite P, a failed prediction, a technical failure, a missing neighbour, a radius above a ladder (`b1_radii_bars/REPORT.md`, section 9, item 4). One radius lay below a ladder (set L).
- The evidence that a first pass was written before its comparison rests on the modification and creation times of files, which a tool can set; the checksums do not have this limit (`a_seals_audit/REPORT.md`, "Other observations"; `v_check/REPORT.md`, section 2).
- The third checksum behind a seal covers the reference state and the scales of the preparation row of an orbit, and not its twist field. The predictions do not depend on this, because the twist values are also columns of the sealed `predictions.csv`; only part of the preparation row is under the seal (`c_predicted_radii/REPORT.md`, section 8).

**What nobody recomputed** (entry 22, from `v_check/REPORT.md` section 8).

- No neighbour was integrated again, beyond the registered re-check at another tolerance (34,200 runs, 0 label changes). Every recomputation takes the stored quantities of a neighbour run (survival, energy error, MEGNO, excursions) as they are.
- The linear-stability verdicts of stage 1, on which the groups and the negative controls rest.
- The number of circuits and the whole numbers that go with it by the second and third of the three calculations (the first was recomputed).
- The normal form behind the stability angles and the twist.
- rho_geo, E_perp and P, with the frozen basis, of the 452 in-scope orbits beyond the registered 60.
- Every statistic without a bar and every interval: the comparators, the secondary readings, the strata, the orbit-weighted shares, the bootstrap intervals and the shuffles. Most of section 3 of this report is of that kind.

**Decision** (entry 22). No difference in a measured radius, a bar statistic or a verdict exceeds the registered tolerances; no deviation in the sense of protocol 8.6 was found by the audit, by the checker or by the coordinator. "The conclusion of the round-3 test is final as the script printed it: pattern "seen families only"; A met, A orbit-level met, D met, C2 met, L met, H met, U uninformative."

## 5. Limits

The protocol listed its limits before the test (section 10). Those that bear on this outcome follow, each with the numbers of the test where there are any.

1. **The numbers of the rule were tuned, on two of the seen families** (protocol 3.9, 10.1). The line fractions 0.25 (orders 1 and 2) and 0.5 (order 3) were tuned on 137 development orbits of the family of set A; the cap constant 1.41 on 24 development orbits of the family of set L; the fraction for order 4 was set to 1 by choice. They are loosely fixed: tuned on other development sets the first fraction ranges from 0.10 to 0.42, and other splits of the Lagrange data give a cap constant from 1.00 to 1.58. The verdicts of A and L are statements about fresh orbits of a family on which a number was tuned.
2. **The form of the rule was chosen with all the seen families in view** (protocol 10.2). The form of rho_geo, the limit "order 4", the counting of orders on the shortest circuit, label v2, the scope conditions and the cap were chosen with the development outcomes of the families of sets A, D, C2, L and H (the family of D is a slice of the family of H) and of one published equal-mass set in view, and the bars were placed with the same outcomes in view. The verdicts "met" of sets A, D, C2, L and H are statements about the fitted rule on fresh orbits of those families; they are not a test of the form (protocol 10.2: "A pass on A, D, set C2, L or H is not a test of the form.").
3. **The cap was at work on one family** (protocol 10.3). The rule is written P = min(rho_geo, 1.41 / E_perp), but the cap is the smaller of the two radii on 37 of the 64 in-scope orbits of set L, the family on which its constant was tuned, on 4 of the 64 of set H, where it changed no count of near pairs right, and on no in-scope orbit of A, D, set C2 or U: there P is rho_geo (section 3, table of counts). rho_geo is itself an empirical radius: it is built from the lowest-order terms of a series that is used outside the range in which its neglected terms are small, also where the cap does not bind (protocol 10.3). The choice of this cap over the other candidate cap (PN) departed from the selection rule that the coordinator had fixed in advance: that rule, read to the letter, gave PN; the coordinator took the present cap and recorded the departure and its reason before the freeze (protocol 3.9; `LOGBOOK.md` entry 17). The protocol lists it as a choice made with outcomes in view.
4. **Nothing was decided about a family not seen in development** (protocol 10.13). Set U, whose family is the second branch of a construction whose other branch was seen in development, was uninformative. The set covers one further family only, built by the same construction as the family of set H, in a region chosen with a grid of stability data and six pilot orbits of that family in view (protocol 10.14): no statement of set U could reach further than that.
5. **Set A has no orbit of the margin bands** (protocol 10.7). The bands next to the change of linear stability were used up in development. On the development stand-in that holds them the balanced accuracy behind bar A3 was 0.879, just under the bar of 0.88. In the test the 80 negative controls lift the registered value: 0.919 with them, 0.874 on the in-scope orbits alone.
6. **In-scope orbits only** (protocol 4, 10.22). The rule makes no statement about a linearly stable orbit out of scope. In this test the linearly stable candidates examined, and those of them out of scope, were: A 143 and 15; D 209 and 113; set C2 118 and 22; L 64 and 0; H 64 and 0; U 160 and 1 (fixed sentences; frozen report of U). In development the scope left out 63 of 101 orbits of a published equal-mass set, and there the measured radius was 10 to more than 100 times the prediction. The scope is part of the rule's claim.
7. **Label v2** (protocol 5.2). "Regular" means what label v2 says. The label was repaired after rounds 1 and 2 and chosen with development outcomes in view.
8. **2,000 periods** (protocol 10.12). Every result reads "regular over 2,000 periods" (8,000 in the two secondary measurements: 32 short-horizon orbits of D and 12 orbits of U). A statement for all time would rest on mathematics, not on the measurement; what that mathematics gives and does not give is set out in protocol 10.12 and `notes/12_regular_forever_statement.md`, and this test does not connect P to it.
9. **Set H tests the size of the radius only** (protocol 7.4, 10.5). One radius for every orbit, a constant with no knowledge of the single orbit, meets the bar of H in nearly every simulated sample (protocol 7.3). In the test, the rules refitted on the outcomes that know the period ratio X were right on 0.916 and 0.920 of the near pairs, the best single radius on 0.826, P on 0.804 (fixed sentence of H). For 32 of the 64 orbits the registered qualification for large displacements applies.
10. **Set D tests the size of the radius and the spread of its error** (protocol 7.4, 10.18). The share of near pairs right carries no bar there. The radius fixed from development data would have met D1 and D2; only D3 is out of reach of a single radius (fixed sentence of D). On D and set C2 the comparator NN, which knows only the two masses and the radii measured in development, scored close to P (D: 0.961 of the near pairs against 0.969, half width of x 0.049 against 0.049; set C2: 0.854 against 0.859, 0.126 against 0.128; fixed sentences): the test orbits of these two sets were not kept away from measured orbits (protocol 10.10). No bar attaches to NN.
11. **The basis dependence of P** (protocol 10.8; `LOGBOOK.md` entry 22). P as registered is a number of the frozen code. The protocol text alone fixes it to about 1 % with the frozen basis function and to about 5 to 10 % with another basis; for about one orbit in a hundred the difference is larger (largest found: +41.5 %, one orbit of set H). A researcher who implements the rule from the text will get other numbers for some orbits. Protocol 10.8 had put the dependence at about 3 % (up to 9.5 % for one rotation of the basis for all phases); the recomputation found more than 5 % on 48 of the 512 in-scope orbits and up to 41.5 % (section 4, point 1). The exploratory check of section 4 decides nothing.
12. **Dependence between orbits and between sets; thirteen bars** (protocol 7.11, 10.10). Orbits with neighbouring parameters resemble each other; the intervals with orbits resampled are too narrow, which is why the intervals with cells resampled are printed beside them. The family of D is a slice of the family of H, and candidate i of U has the mass ratios of candidate i of H. There are thirteen bars and no correction for their number. This is why each set has its own sentence and no count of sets is given.
13. **What "fresh" covers** (protocol 10.10). For a test orbit no neighbour had been run and no radius predicted before the freeze. Whether it would be in scope could be known earlier. For every candidate of the catalogue families, four of the five scope conditions follow from files that existed before the scope rule was written. The generated families depend smoothly on their parameters, so the grids computed in development give the scope of any candidate by interpolation. The choice of which orbits enter the deciding statistics was therefore not made blind; the measured radii and the predictions were.
14. **Large displacements** (protocol 10.9). On 32 of 64 in-scope orbits of H and 43 of 64 of U the predicted radius lies where a draw is not a small displacement of the orbit; there the measurement describes the cloud as sampled.
15. **Censored radii** (protocol 10.16). One in-scope radius of set L lay outside the ladder; none in the other sets.
16. **The record of the test** (protocol 10.11; section 2). `LOGBOOK.md`, which holds the checksum of the manifest and the six seals, is not on the manifest. No checksum inside the pipeline covers the neighbour records after the runs. The order of entry 20 and the first neighbour run rests on the coordinator's statement.
17. **What the recomputation did not cover, and how independent it was** (section 4, "How independent the recomputation was" and "What nobody recomputed"; the two lists there are complete and are not shortened here). Nobody integrated a neighbour again beyond the registered re-check; nobody recomputed the linear-stability verdicts of stage 1, the number of circuits by the second and third of its three calculations, the normal form behind the stability angles and the twist, P with the frozen basis for the 452 in-scope orbits beyond the registered 60, or any statistic without a bar or any interval. Agent c shared the frozen integrator and the frozen basis function with the script, and the three recomputations of the measured radii and the bars share one text and one kind of author.
18. **Numerics** (protocol 10.11). Planar orbits, displacements in the plane only, double precision, no interval arithmetic, 32 neighbours per rung. On the development set of the family of H a measured radius had a sampling error of the order of 0.04 dex.
19. **No literature review by a human; an AI-run campaign** (protocol 10.21). The campaign was designed, run, reviewed and reported by AI agents. No mathematician or statistician reviewed any of it. Prior work was searched by AI agents only: no independent human literature review has been made, and no claim of novelty or originality is made.

## 6. What is open

**The budget** (protocol 9; `PROTOCOL.md` section 8). The campaign allows four iteration rounds and three openings of sealed data. Round 3 was iteration round 3 of 4 and used no opening. One iteration round and two lock-box openings remain. `PROTOCOL.md` section 8 says: "When spent, the campaign reports 'not supported within this budget', which is a complete result." That sentence does not say what would be "not supported". By section 1 of `PROTOCOL.md` the campaign tests the owner's assumption (`CHARTER.md`: an influence decides whether the motions around a repeating orbit are regular forever, and it can be written symbolically and used to predict) in the form of bounded statements that can fail. The reading of this report is therefore: if the budget is spent without such a statement being met in a form that answers the owner's question, the assumption is reported as not supported within this budget, and that is a complete result, not a failure of the campaign. The owner may correct this reading.

### 6.1 Questions that the test leaves open

- *Can the rule be carried to a family that played no part in building it?* The test says nothing about this. The one set that could have spoken (set U, from the second branch of a construction whose other branch was seen in development) was uninformative.
- *The horizon.* Every result is "regular over 2,000 periods". The secondary measurement on 32 short-horizon orbits of D to 8,000 periods (27 radii smaller, 5 equal, 0 larger at the longer horizon; median change -0.011 dex; frozen report of D) concerns short-horizon orbits of one family; the in-scope orbits of every set were read at 2,000 periods only. Nothing here bears on all time.
- *How well the text fixes P* (limit 11). A basis fixed by a rule would remove the dependence; it would change every P and every draw (protocol 10.8).
- *The margin bands of the opened family* (limit 5), which no test set held.
- *Orbits out of scope* (limit 6), about which the rule says nothing.

### 6.2 What the coordinator may do without a new decision of the owner

- *Use of the last iteration round.* The owner's standing instruction is to keep iterating until the question is answered or shown to be out of reach, and round 3 was opened under it, inside the budget (`LOGBOOK.md` entry 12). Under the same instruction the coordinator may start the fourth and last iteration round. A test of whether a rule can be carried to a family not seen in development would need a new family and a new freeze; the measured orbits of this test are development data now. Suggestions for such a round, which decide nothing, are in `results/110_round3_test/exploratory/README.md`, part E5. No fourth round has been started at the date of this report. The owner may stop or redirect this at any time.

### 6.3 Decisions that belong to the owner

1. **A human literature review.** Required by project policy before any claim of novelty or originality (`REPORT.md`, section 7).
2. **Any opening of sealed data.** Two openings remain; round 3 used none because the remaining sealed subsets could not serve this test (`LOGBOOK.md` entry 13). `REPORT.md`, section 7, states what should be recorded before a second opening.
3. **Commit and push of the campaign folder.** The results hold values derived from other groups' catalogues, whose redistribution terms are not settled; `REPORT.md`, section 7, describes what a commit would and would not carry. No git command was run for this report.
4. **An extension to three dimensions.** Everything here is planar, with displacements in the plane only (`REPORT.md`, section 7).
5. **Whether to stop or redirect the campaign** before the last iteration round is used (6.2).

### 6.4 Step 6 of the test, and what lies beside this report

Step 6 of protocol 8.4 asks for this report and for rows in `results/registry.csv`. The registry holds eight rows dated 2026-12-27: one per set, one for the overall conclusion and one for the recomputation. The owner page (`experiments/099_report_page/`) was rebuilt from this report on 27 December 2026 and shows this result as its first part.

Analyses that the protocol does not name are exploratory and decide nothing. They are in `results/110_round3_test/exploratory/README.md`: E1, where the eleven orbits of set U lie and what their measurements look like; E2, every candidate radius of the frozen reports side by side; E3, the basis dependence of P; E4, one figure of predicted against measured radius; E5, suggestions for a possible further round. With E1 the measured orbits of set U have been looked at and are development data.

## 7. How to repeat it

- **The guide.** `REPLICATION.md` gives the machine, the environment and every experiment in order. Its section 9 (added 27 December 2026) is the guide to the finished test: how to verify the freeze, the six seals and the record files (9.4, 9.5), how to rerun the recomputation (9.6, 9.7), and how to run the whole test a second time in a copy (9.8). Its section 8 describes the folder before the freeze and is out of date; section 9.9 lists the statements of section 8 that no longer hold. Where the guide and the protocol differ, the protocol holds.
- **Never start the pipeline in the original folder.** `experiments/110_round3_test/r3_run.py` and `experiments/110_round3_test/r3_analyse.py` must not be started in the original campaign folder. A start there computes no neighbour, but it writes into the record of the test: it adds lines to the stage logs and writes files of the run again (`REPLICATION.md` 9.3).
- **The commands of the test.** Protocol 8.4 lists them, step by step. The two driver scripts that the coordinator ran are `notes/18_test_run_commands/step1_predict.sh` and `notes/18_test_run_commands/step2to4_run.sh`; their console output is under `notes/18_test_run_commands/console/`, and the record of every start is `notes/18_test_run_commands/runlog.tsv`.
- **Running the test a second time** (protocol 8.4, "Running the test a second time"; `REPLICATION.md` 9.8, which has the commands). To run the test again: copy the campaign folder, remove `results/110_round3_test/test_run/` in the copy, and run steps 1 to 4 there, in the copy only, with the manifest unchanged. On the campaign's machine and environment the six seals and every table must come out equal. On another kind of machine a rerun is a new sample of the neighbours, with other seals: a replication of the test and not a repetition of its bytes, in which a verdict whose statistic lies close to its bar can differ (protocol 9). Protocol 9 says that the predictions then agree within the tolerances of step 5; point 1 of section 4 shows that the 5 % tolerance cannot be relied on when the basis differs, so differences of the size reported there are to be expected.
- **Rules that a repetition must keep** (protocol 8.5). The variable `RFI_UNSEAL_LOCKBOX` is never set; nothing under a `sealed/` folder is opened; no loader is run as a program. Files that name an orbit of a test set are written under `results/110_round3_test/` only.
- **The recomputation** (`REPLICATION.md` 9.6 and 9.7). Each folder `results/110_round3_test/recompute/<label>/` (labels `a_seals_audit`, `b1_radii_bars`, `b2_radii_bars`, `c_predicted_radii`, `v_check`) holds a `REPORT.md` that ends with its files and the commands to run it again; the code is under `experiments/119_round3_recompute/<label>/`. These read the record of the test and write under their own folders only.
- **The task texts of the agents.** `notes/workflow_tasks/` holds the orchestration script of every multi-agent run of the campaign, with the task text that each agent received, word for word (`notes/workflow_tasks/README.md`). For round 3: `rf-influence-round3-design-wf_42350acf-17d.js`, `rf-influence-round3-refine-wf_c0fd61e7-340.js`, `rf-influence-round3-protocol-wf_9a0804a2-32d.js` and its resumed copy, `rf-influence-round3-generalise-wf_3c7d8b18-c08.js`, `rf-influence-round3-capselect-wf_549fd531-28c.js`, `rf-influence-round3-prefreeze-check-wf_f46d7596-606.js` and `rf-influence-round3-recompute-wf_89c19024-b6b.js`.

## Appendix A. Where the numbers come from

| What | File |
|---|---|
| The pattern, its sentence, the seven verdicts, the sentence of each set, the horizon sentence, the manifest checksum and the six seals as the script printed them | `results/110_round3_test/test_run/r3_conclusion.md` and `r3_conclusion.json` |
| Every statistic, count, interval and table of a set | `results/110_round3_test/test_run/<set>/analysis/r3_analysis_<set>.md` and its `.json` twin, for the sets A, D, C2, L, H, U |
| The re-check, per set | `results/110_round3_test/test_run/<set>/tables_meta.json` |
| The registered design: the rule, the scope, the label, the sets, the bars, the conditions for "uninformative", the wording rules, the limits, the meaning of each pattern, the fixed sentences | `PROTOCOL_ROUND3.md`, sections 3 to 11 and Appendices A and C |
| The freeze and the manifest checksum | `LOGBOOK.md` entry 19; `ROUND3_FREEZE_MANIFEST.txt` |
| The six seals and the counts of stage 1 | `LOGBOOK.md` entry 20 |
| The run record and the checksums of every file of the run | `LOGBOOK.md` entry 21; `notes/18_test_run_commands/runlog.tsv` |
| The recomputation, the coordinator's statements, the withdrawn remark, the decision that the conclusion is final | `LOGBOOK.md` entry 22; the five files `results/110_round3_test/recompute/<label>/REPORT.md` |
| The rows of the registry for the test (step 6): six sets, the overall conclusion, the recomputation | `results/registry.csv`, the eight rows dated 2026-12-27 |
| Exploratory analyses, which decide nothing (E1 to E5, with one figure) | `results/110_round3_test/exploratory/README.md`; code `experiments/120_round3_exploratory/` |
| How to verify and repeat the test | `REPLICATION.md`, section 9 |
| Rounds 1 and 2; the decisions put to the owner then | `REPORT.md`, `REPORT_part_A.md`, `REPORT_part_B.md` |
| The owner's question; the budget rule | `CHARTER.md`; `PROTOCOL.md`, section 8 |

Where this report and a file of this table differ, the file holds. Among the files: the conclusion file holds for the pattern and the fixed sentences, the frozen report of a set for its statistics, and the protocol for the design. `LOGBOOK.md` records what was done; it is not protected by a checksum (section 2).

## Appendix B. The frozen reports of the six sets, reproduced unchanged

Each block below is the text of `results/110_round3_test/test_run/<set>/analysis/r3_analysis_<set>.md` from its section "Counts" to its end, copied by program without any change other than the level of the headings. Two paragraphs of this report stand inside block B.6 and are marked as such: one at its head and one above its table "The other candidates against the bars of the primary". The opening lines of each frozen report (the checksums of the fixed predictions, the seal, the manifest checksum and two checks of columns) are left out of the blocks; the seals and the manifest checksum are in section 2, and the two checks follow here.

Each frozen report opens with two checks of the column of P in its orbit table. They read, for set A: "Column PE against min(rho_geo, 1.41 / E_perp) computed here: 128 orbits compared, 0 differ by more than 1e-9 (relative)." and "Column P of the pipeline against column PE: 208 orbits, 0 differ." The numbers of the six reports:

| Set | Column PE against min(rho_geo, 1.41 / E_perp) computed by the analysis script: orbits compared | of them differing by more than 1e-9 (relative) | Column P of the pipeline against column PE: orbits | of them differing |
|---|---|---|---|---|
| A | 128 | 0 | 208 | 0 |
| D | 128 | 0 | 128 | 0 |
| Set C2 | 96 | 0 | 96 | 0 |
| L | 64 | 0 | 80 | 0 |
| H | 64 | 0 | 65 | 0 |
| U | 64 | 0 | 80 | 0 |

The names of the secondary readings in these tables (protocol 3.7): *PN = min(rho_geo, 5.12 x N3)* is the cap that was not chosen; *the smaller of both caps* takes the smaller of the two caps; *rho_cov x 0.637* is the simplest member of the same family of estimates as P, without and with the excursion cap; *rho_self* is a variant of C1 with no tuned number; *a L^b* is an estimate from the linearised flow alone, fitted on the opened family; the two *dense cloud* rows use 512 directions on all phases; *every record one circuit* and *no fraction* change one choice inside rho_geo each. Each is scored with the same statistics as P. In the tables "The other candidates against the bars of the primary" the words "would meet" and "would not meet" are the frozen script's comparison of one number with one bar value. No verdict attaches to any of them, in any set.

### B.1 Set A

#### Counts

| item | number |
|---|---|
| orbits in table | 208 |
| linearly stable | 128 |
| linearly unstable | 80 |
| undecided | 0 |
| in scope | 128 |
| short horizon only | 0 |
| other out of scope linearly stable | 0 |
| out of scope linearly stable not measured | 0 |
| technical failures in scope | 0 |
| in scope scored | 128 |
| negative controls scored | 80 |
| in scope radius below ladder | 0 |
| in scope radius inside ladder | 128 |
| in scope radius above ladder | 0 |
| near pairs in scope | 256 |
| cap binds in scope | 0 |
| abstentions PE | 0 |
| infinite PE | 0 |
| abstentions rho S2 | 0 |
| abstentions rho geo | 0 |
| in scope with km agree equal to 0 | 0 |
| in scope with P abstains equal to 1 | 0 |

Neighbours of in-scope orbits: 36864; of these with a technical label (unreliable, step limit, failed; counted as not regular): 2.

Rungs: 1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1.

rho_50 read here from the share table against the column of the orbit table: largest relative difference 0.00e+00, codes that differ 0.

#### Is the set informative?

Yes. Share of in-scope radii outside the ladder 0.000; share of in-scope orbits with a technical failure 0.000.

#### Deciding bars

| bar | role | statistic | bar value | observed | met |
|---|---|---|---|---|---|
| A1 | second | share of near pairs right of P minus that of one refitted radius at least +0.10 | >= 0.1 | +0.160 | yes |
| A2 | level | abs(median x) of P at most 0.10 | <= 0.1 | 0.076 | yes |
| A3 | orbit-level | balanced accuracy of the orbit-level outcome at rho = 1e-3 at least 0.88 | >= 0.88 | 0.919 | yes |

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 1.27 decades.

**Verdict of the set: met.** In-family: on 128 fresh in-scope orbits of the opened family, measured after the freeze, the rule 'at least half of a cloud of neighbours at distance rho is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P', with P = min(rho_geo, 1.41 / E_perp), met both registered bars (share of near pairs right of P minus that of one refitted radius at least +0.10: observed +0.160; abs(median x) of P at most 0.10: observed 0.076). The line fractions of rho_geo (f_1 = f_2 and f_3) were tuned on this family, so this is a statement inside one family. The sample holds no orbit of the margin bands next to the change of linear stability (linearly stable with a stored margin of at most 1e-4, linearly unstable with a stored margin above -1e-3): those bands were used up in development. Of the 143 linearly stable candidates examined, 15 were out of scope; the rule makes no statement about them. Of the 128 in-scope radii, 0 lay outside the ladder; with those entered at their coded values the median x of P was -0.076. Without the 6 in-scope orbits of the band st2 (stored margin from 1e-4 to 1e-3; most of them lie within two grid steps of an orbit measured in development), reported with no bar: bar A1: observed +0.164; bar A2: observed 0.082; bar A3: observed 0.940. Reported with no bar: the measured radius of the nearest development orbit of the reference table of comparator NN (linearly stable development orbits of the family with a measured radius inside their ladder; not every measured development orbit is in it), a prediction that uses the two masses of the orbit only, was right on 0.695 of the near pairs (P: 0.832) and had a half width of x of 0.670 (P: 0.172). 15 of the 128 orbits lay more than 10 grid steps from every orbit of that table; on those the median x of P was -0.010.

**Verdict of the orbit-level outcome: met.** In-family, orbit-level: at distance 0.001 the rule separated, over 2,000 periods, the orbits with at least half of their neighbours regular from the others with a balanced accuracy of 0.919 (bar 0.88), linearly unstable orbits counted as predicted 'not regular'; on the in-scope orbits alone the balanced accuracy was 0.874. The sample holds no orbit of the margin bands next to the change of linear stability (linearly stable with a stored margin of at most 1e-4, linearly unstable with a stored margin above -1e-3): those bands were used up in development. On the development stand-in that holds those bands the balanced accuracy was 0.879.

#### Candidates on the in-scope orbits (only P carries bars)

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.832 [0.789, 0.871] [0.781, 0.879] | 213 of 256 | -0.076 [-0.099, -0.038] [-0.100, -0.023] | 0.172 | 128 | 111 | 0.92 / 0.92 | 0.958 / 0.971 | 0 |
| C1 (rho_S2) | 0.801 [0.758, 0.844] [0.758, 0.848] | 205 of 256 | +0.150 [+0.120, +0.213] [+0.113, +0.213] | 0.238 | 128 | 92 | 0.90 / 0.90 | 0.946 / 0.947 | 0 |
| comparator C2 (rho_geo without the cap) | 0.832 [0.789, 0.871] [0.781, 0.879] | 213 of 256 | -0.076 [-0.099, -0.038] [-0.100, -0.023] | 0.172 | 128 | 111 | 0.92 / 0.92 | 0.958 / 0.971 | 0 |
| PN = min(rho_geo, 5.12 x N3) | 0.832 [0.789, 0.871] [0.781, 0.879] | 213 of 256 | -0.076 [-0.099, -0.038] [-0.100, -0.023] | 0.172 | 128 | 111 | 0.92 / 0.92 | 0.958 / 0.971 | 0 |
| the smaller of both caps | 0.832 [0.789, 0.871] [0.781, 0.879] | 213 of 256 | -0.076 [-0.099, -0.038] [-0.100, -0.023] | 0.172 | 128 | 111 | 0.92 / 0.92 | 0.958 / 0.971 | 0 |
| rho_cov x 0.637 | 0.844 [0.805, 0.883] [0.789, 0.891] | 216 of 256 | -0.014 [-0.045, +0.019] [-0.050, +0.021] | 0.190 | 128 | 107 | 0.91 / 0.91 | 0.959 / 0.967 | 0 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.844 [0.805, 0.883] [0.789, 0.891] | 216 of 256 | -0.014 [-0.045, +0.019] [-0.050, +0.021] | 0.190 | 128 | 107 | 0.91 / 0.91 | 0.959 / 0.967 | 0 |
| rho_self | 0.809 [0.766, 0.852] [0.766, 0.852] | 207 of 256 | +0.142 [+0.114, +0.204] [+0.112, +0.212] | 0.232 | 128 | 93 | 0.90 / 0.90 | 0.948 / 0.950 | 0 |
| a L^b | 0.785 [0.742, 0.828] [0.734, 0.836] | 201 of 256 | +0.038 [-0.005, +0.088] [-0.017, +0.093] | 0.257 | 128 | 96 | 0.82 / 0.82 | 0.941 / 0.956 | 0 |
| rho_geo, dense cloud of 512 directions | 0.828 [0.785, 0.871] [0.781, 0.875] | 212 of 256 | -0.082 [-0.104, -0.042] [-0.105, -0.028] | 0.175 | 128 | 111 | 0.92 / 0.92 | 0.958 / 0.971 | 0 |
| P, dense cloud of 512 directions | 0.828 [0.785, 0.871] [0.781, 0.875] | 212 of 256 | -0.082 [-0.104, -0.042] [-0.105, -0.028] | 0.175 | 128 | 111 | 0.92 / 0.92 | 0.958 / 0.971 | 0 |
| rho_geo, every record one circuit | 0.832 [0.789, 0.871] [0.781, 0.879] | 213 of 256 | -0.076 [-0.099, -0.038] [-0.100, -0.023] | 0.172 | 128 | 111 | 0.92 / 0.92 | 0.958 / 0.971 | 0 |
| rho_geo, no fraction | 0.730 [0.688, 0.773] [0.703, 0.758] | 187 of 256 | -0.206 [-0.241, -0.170] [-0.246, -0.169] | 0.190 | 128 | 87 | 0.91 / 0.91 | 0.937 / 0.962 | 0 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.695 [0.652, 0.738] [0.656, 0.742] | 178 of 256 | +0.012 [-0.032, +0.087] [-0.099, +0.154] | 0.670 | 128 | 60 | 0.38 / 0.38 | 0.876 / 0.907 | 0 |
| C3 (one radius fixed from development data) | 0.672 [0.633, 0.715] [0.613, 0.730] | 172 of 256 | -0.103 [-0.269, +0.048] [-0.368, +0.146] | 0.636 | 128 | 52 | - / - | 0.891 / 0.939 | 0 |
| C0 (one refitted radius) | 0.672 [0.641, 0.715] [0.641, 0.730] | 172 of 256 | -0.223 [-0.362, +0.231] [-0.649, +0.231] | 0.636 | 128 | - | - / - | 0.891 / 0.939 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.00173. Radius of C3: 0.001316 (column C3 of the orbit table; equal to the number registered in the script).

Median x with a radius outside the ladder entered at its coded value (reported only): P = min(rho_geo, 1.41 / E_perp) -0.076; C1 (rho_S2) +0.150; comparator C2 (rho_geo without the cap) -0.076; PN = min(rho_geo, 5.12 x N3) -0.076; the smaller of both caps -0.076; rho_cov x 0.637 -0.014; rho_cov x 0.637 with the cap 1.41 / E_perp -0.014; rho_self +0.142; a L^b +0.038; rho_geo, dense cloud of 512 directions -0.082; P, dense cloud of 512 directions -0.082; rho_geo, every record one circuit -0.076; rho_geo, no fraction -0.206; NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) +0.012; C3 (one radius fixed from development data) -0.103.

#### Paired differences in the share of near pairs right (P minus the other; C0 refitted inside every resample)

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | +0.031 | [-0.023, +0.086] | [-0.023, +0.078] | 0.853 |
| P minus comparator C2 (rho_geo without the cap) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus C0 (one refitted radius) | +0.160 | [+0.098, +0.215] | [+0.078, +0.223] | 1.000 |
| P minus PN = min(rho_geo, 5.12 x N3) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus the smaller of both caps | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus rho_cov x 0.637 | -0.012 | [-0.051, +0.023] | [-0.047, +0.027] | 0.231 |
| P minus rho_cov x 0.637 with the cap 1.41 / E_perp | -0.012 | [-0.051, +0.023] | [-0.047, +0.027] | 0.231 |
| P minus rho_self | +0.023 | [-0.031, +0.078] | [-0.031, +0.070] | 0.783 |
| P minus a L^b | +0.047 | [-0.016, +0.109] | [-0.004, +0.098] | 0.926 |
| P minus rho_geo, dense cloud of 512 directions | +0.004 | [+0.000, +0.012] | [+0.000, +0.012] | 0.632 |
| P minus P, dense cloud of 512 directions | +0.004 | [+0.000, +0.012] | [+0.000, +0.012] | 0.632 |
| P minus rho_geo, every record one circuit | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus rho_geo, no fraction | +0.102 | [+0.062, +0.141] | [+0.066, +0.141] | 1.000 |
| P minus NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | +0.137 | [+0.078, +0.195] | [+0.074, +0.195] | 1.000 |
| P minus C3 (one radius fixed from development data) | +0.160 | [+0.102, +0.219] | [+0.082, +0.238] | 1.000 |

abs(median x) of P minus that of C1: -0.074 [-0.159, -0.034]; half width of P minus that of C1: -0.066 [-0.120, -0.030].

Cells: 16 cells in (m1, m2), 8 to 8 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 0.93; P_minus_C0: 1.23; median_x_P: 1.26; near_P: 1.19.

Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.615, 95 % point 0.645; share of shuffles at least as good as P: 0.0005.

#### The other candidates against the bars of the primary (reported; no verdict attaches)

| candidate | A1 | A2 | A3 |
|---|---|---|---|
| C1 (rho_S2) | 0.129 (would meet) | 0.150 (would not meet) | 0.820 (would not meet) |
| comparator C2 (rho_geo without the cap) | 0.160 (would meet) | 0.076 (would meet) | 0.919 (would meet) |
| PN = min(rho_geo, 5.12 x N3) | 0.160 (would meet) | 0.076 (would meet) | 0.919 (would meet) |
| the smaller of both caps | 0.160 (would meet) | 0.076 (would meet) | 0.919 (would meet) |
| rho_cov x 0.637 | 0.172 (would meet) | 0.014 (would meet) | 0.914 (would meet) |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.172 (would meet) | 0.014 (would meet) | 0.914 (would meet) |
| rho_self | 0.137 (would meet) | 0.142 (would not meet) | 0.828 (would not meet) |
| a L^b | 0.113 (would meet) | 0.038 (would meet) | 0.882 (would meet) |
| rho_geo, dense cloud of 512 directions | 0.156 (would meet) | 0.082 (would meet) | 0.919 (would meet) |
| P, dense cloud of 512 directions | 0.156 (would meet) | 0.082 (would meet) | 0.919 (would meet) |
| rho_geo, every record one circuit | 0.160 (would meet) | 0.076 (would meet) | 0.919 (would meet) |
| rho_geo, no fraction | 0.059 (would not meet) | 0.206 (would not meet) | 0.920 (would meet) |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.023 (would not meet) | 0.012 (would meet) | 0.754 (would not meet) |
| C3 (one radius fixed from development data) | 0.000 (would not meet) | 0.103 (would not meet) | 0.780 (would not meet) |

#### Stratum: band of the stability margin stored by opening 1 (st2: 1e-4 to 1e-3; st3: 1e-3 to 1e-2; st4: above 1e-2) (column `stratum`; defined before any neighbour run; reported, never deciding)

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| st2 | 6 | +0.299 [-0.012, +0.567] | 0.239 | 0.750 / 0.750 / 0.750 / 0.667 | - |
| st3 | 26 | -0.073 [-0.084, -0.021] | 0.075 | 0.942 / 0.865 / 0.942 / 0.635 | - |
| st4 | 96 | -0.094 [-0.111, -0.044] | 0.179 | 0.807 / 0.786 / 0.807 / 0.682 | - |

#### Stratum: distance in the mass plane to the nearest development orbit of the reference table of comparator NN (column `NN_band`; defined before any neighbour run; reported, never deciding)

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| near (at most 10 grid steps) | 113 | -0.083 [-0.101, -0.040] | 0.174 | 0.836 / 0.814 / 0.836 / 0.686 | - |
| far (more than 10 grid steps) | 15 | -0.010 [-0.074, +0.042] | 0.181 | 0.800 / 0.700 / 0.800 / 0.667 | - |

Median level shift of the draws at the rung nearest the measured radius (128 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.000 / 0.000 / 0.001 / 0.004; above 0.05: 0; above 0.1: 0 (0.000).

#### Orbit-level outcome (measured yes: at least half of the neighbours regular at the rung)

Reference distance 0.001 (rung 0.001): in-scope orbits measured yes / no: 65 / 63; negative controls measured yes / no: 0 / 80. 'Regular exactly when linearly stable': balanced accuracy 0.780.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.001 | 0.908 | 0.930 | 0.919 [0.875, 0.957] | 112 of 128 | 0.875 |
| P = min(rho_geo, 1.41 / E_perp) | 0.0003 | 0.940 | 0.991 | 0.965 [0.938, 0.989] | 121 of 128 | 0.945 |
| P = min(rho_geo, 1.41 / E_perp) | 0.003 | 0.833 | 0.935 | 0.884 [0.802, 0.955] | 112 of 128 | 0.875 |
| C1 (rho_S2) | 0.001 | 0.662 | 0.979 | 0.820 [0.760, 0.878] | 103 of 128 | 0.805 |
| C1 (rho_S2) | 0.0003 | 0.830 | 1.000 | 0.915 [0.876, 0.950] | 111 of 128 | 0.867 |
| C1 (rho_S2) | 0.003 | 0.625 | 1.000 | 0.812 [0.712, 0.907] | 119 of 128 | 0.930 |
| comparator C2 (rho_geo without the cap) | 0.001 | 0.908 | 0.930 | 0.919 [0.875, 0.957] | 112 of 128 | 0.875 |
| comparator C2 (rho_geo without the cap) | 0.0003 | 0.940 | 0.991 | 0.965 [0.938, 0.989] | 121 of 128 | 0.945 |
| comparator C2 (rho_geo without the cap) | 0.003 | 0.833 | 0.935 | 0.884 [0.802, 0.955] | 112 of 128 | 0.875 |
| PN = min(rho_geo, 5.12 x N3) | 0.001 | 0.908 | 0.930 | 0.919 [0.875, 0.957] | 112 of 128 | 0.875 |
| PN = min(rho_geo, 5.12 x N3) | 0.0003 | 0.940 | 0.991 | 0.965 [0.938, 0.989] | 121 of 128 | 0.945 |
| PN = min(rho_geo, 5.12 x N3) | 0.003 | 0.833 | 0.935 | 0.884 [0.802, 0.955] | 112 of 128 | 0.875 |
| the smaller of both caps | 0.001 | 0.908 | 0.930 | 0.919 [0.875, 0.957] | 112 of 128 | 0.875 |
| the smaller of both caps | 0.0003 | 0.940 | 0.991 | 0.965 [0.938, 0.989] | 121 of 128 | 0.945 |
| the smaller of both caps | 0.003 | 0.833 | 0.935 | 0.884 [0.802, 0.955] | 112 of 128 | 0.875 |
| rho_cov x 0.637 | 0.001 | 0.877 | 0.951 | 0.914 [0.868, 0.955] | 113 of 128 | 0.883 |
| rho_cov x 0.637 | 0.0003 | 0.920 | 0.991 | 0.955 [0.925, 0.981] | 119 of 128 | 0.930 |
| rho_cov x 0.637 | 0.003 | 0.750 | 0.973 | 0.861 [0.770, 0.944] | 117 of 128 | 0.914 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.001 | 0.877 | 0.951 | 0.914 [0.868, 0.955] | 113 of 128 | 0.883 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.0003 | 0.920 | 0.991 | 0.955 [0.925, 0.981] | 119 of 128 | 0.930 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.003 | 0.750 | 0.973 | 0.861 [0.770, 0.944] | 117 of 128 | 0.914 |
| rho_self | 0.001 | 0.677 | 0.979 | 0.828 [0.768, 0.884] | 104 of 128 | 0.812 |
| rho_self | 0.0003 | 0.830 | 1.000 | 0.915 [0.876, 0.950] | 111 of 128 | 0.867 |
| rho_self | 0.003 | 0.625 | 1.000 | 0.812 [0.712, 0.907] | 119 of 128 | 0.930 |
| a L^b | 0.001 | 0.862 | 0.902 | 0.882 [0.832, 0.928] | 105 of 128 | 0.820 |
| a L^b | 0.0003 | 0.930 | 0.898 | 0.914 [0.877, 0.948] | 110 of 128 | 0.859 |
| a L^b | 0.003 | 0.500 | 0.995 | 0.747 [0.646, 0.849] | 115 of 128 | 0.898 |
| rho_geo, dense cloud of 512 directions | 0.001 | 0.908 | 0.930 | 0.919 [0.875, 0.957] | 112 of 128 | 0.875 |
| rho_geo, dense cloud of 512 directions | 0.0003 | 0.940 | 0.991 | 0.965 [0.938, 0.989] | 121 of 128 | 0.945 |
| rho_geo, dense cloud of 512 directions | 0.003 | 0.833 | 0.929 | 0.881 [0.799, 0.953] | 111 of 128 | 0.867 |
| P, dense cloud of 512 directions | 0.001 | 0.908 | 0.930 | 0.919 [0.875, 0.957] | 112 of 128 | 0.875 |
| P, dense cloud of 512 directions | 0.0003 | 0.940 | 0.991 | 0.965 [0.938, 0.989] | 121 of 128 | 0.945 |
| P, dense cloud of 512 directions | 0.003 | 0.833 | 0.929 | 0.881 [0.799, 0.953] | 111 of 128 | 0.867 |
| rho_geo, every record one circuit | 0.001 | 0.908 | 0.930 | 0.919 [0.875, 0.957] | 112 of 128 | 0.875 |
| rho_geo, every record one circuit | 0.0003 | 0.940 | 0.991 | 0.965 [0.938, 0.989] | 121 of 128 | 0.945 |
| rho_geo, every record one circuit | 0.003 | 0.833 | 0.935 | 0.884 [0.802, 0.955] | 112 of 128 | 0.875 |
| rho_geo, no fraction | 0.001 | 0.923 | 0.916 | 0.920 [0.877, 0.956] | 111 of 128 | 0.867 |
| rho_geo, no fraction | 0.0003 | 0.950 | 0.926 | 0.938 [0.905, 0.967] | 115 of 128 | 0.898 |
| rho_geo, no fraction | 0.003 | 0.833 | 0.886 | 0.860 [0.775, 0.932] | 103 of 128 | 0.805 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.001 | 0.662 | 0.846 | 0.754 [0.689, 0.816] | 84 of 128 | 0.656 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.0003 | 0.790 | 0.778 | 0.784 [0.731, 0.836] | 83 of 128 | 0.648 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.003 | 0.458 | 0.962 | 0.710 [0.609, 0.814] | 108 of 128 | 0.844 |
| C3 (one radius fixed from development data) | 0.001 | 1.000 | 0.559 | 0.780 [0.760, 0.803] | 65 of 128 | 0.508 |
| C3 (one radius fixed from development data) | 0.0003 | 1.000 | 0.741 | 0.870 [0.842, 0.904] | 100 of 128 | 0.781 |
| C3 (one radius fixed from development data) | 0.003 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 104 of 128 | 0.812 |
| C0 (one refitted radius) | 0.001 | 1.000 | 0.559 | 0.780 [0.760, 0.803] | 65 of 128 | 0.508 |
| C0 (one refitted radius) | 0.0003 | 1.000 | 0.741 | 0.870 [0.842, 0.904] | 100 of 128 | 0.781 |
| C0 (one refitted radius) | 0.003 | 1.000 | 0.435 | 0.717 [0.708, 0.729] | 104 of 128 | 0.812 |

#### Every orbit weighted alike (reported; no bar)

The pooled share of near pairs right weights an orbit by its number of near pairs (2 to 2 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.832; C1 (rho_S2) 0.801; comparator C2 (rho_geo without the cap) 0.832; C0 (one refitted radius) 0.672; C3 (one radius fixed from development data) 0.672. P minus C0: +0.160 (pooled: +0.160).

#### The nearest measured development orbit as a prediction (comparator NN; reported; no bar)

NN uses the two masses of the orbit and the radii measured in development, and nothing else. Share of near pairs right: NN 0.695, P 0.832. Half width of x: NN 0.670, P 0.172; median x of NN +0.012. In-scope orbits more than 10 grid steps from every development orbit of the reference table of this comparator (not every measured development orbit is in it): 15; median x of P on them -0.010 (15 orbits with an x). Grid steps to the nearest measured orbit, 16 % / 50 % / 84 %: 3 / 6 / 10.

#### Without the orbits of the band st2 (reported; no bar)

In-scope orbits of the band: 6. Bars with those orbits left out: A1 observed 0.164 (would be met); A2 observed 0.082 (would be met); A3 observed 0.940 (would be met).

#### Orbits listed apart (they stay in every deciding statistic)

| flag | orbits in the table | in scope and scored | negative controls | bars with those orbits left out (reported; no bar) |
|---|---|---|---|---|
| rho_geo found no limit; P is then the cap alone | 0 | 0 | 0 | - |
| more than 8 turning points of the shape curve among the phases behind E_perp | 0 | 0 | 0 | - |
| the stored twist was taken from a shifted starting point | 0 | 0 | 0 | - |
| the twist was computed in a second pass, after the label of the state used | 0 | 0 | 0 | - |
| the verdict computed after the freeze differs from the label stored by opening 1 (set A) | 0 | 0 | 0 | - |
| the three calculations of K and m disagree (P abstains) | 0 | 0 | 0 | - |
| the candidate is named in a file under data/ that the exclusion search did not read (set C2) | column `named_under_data` not in the table | - | - | - |

Number of circuits K: the smallest state mismatch at a rejected K over the 128 in-scope orbits is 0.96 (threshold 1e-4).

#### Counts of stage 1

Candidates: 223; walked: 223; by group: {'short_horizon': 9, 'out_of_scope_other': 6, 'in_scope': 128, 'linearly_unstable': 80}. Linearly stable candidates examined: 143; of them out of scope: 15 (measured: 0). Predictions that failed on a candidate not found linearly unstable (counted with the in-scope orbits without a finite radius of P): 0.

#### Reported apart (no bar)

short horizon only: no measured orbit.

other out of scope linearly stable: no measured orbit.

Negative controls (linearly unstable orbits, predicted 'not regular' at every rung): 80 orbits, 720 (orbit, rung) pairs, 0 pairs with at least half of the neighbours regular; 0 orbits have such a rung. By rung: 1e-05: 0, 3e-05: 0, 0.0001: 0, 0.0003: 0, 0.001: 0, 0.003: 0, 0.01: 0, 0.03: 0, 0.1: 0.

### B.2 Set D

#### Counts

| item | number |
|---|---|
| orbits in table | 128 |
| linearly stable | 128 |
| linearly unstable | 0 |
| undecided | 0 |
| in scope | 96 |
| short horizon only | 32 |
| other out of scope linearly stable | 0 |
| out of scope linearly stable not measured | 0 |
| technical failures in scope | 0 |
| in scope scored | 96 |
| negative controls scored | 0 |
| in scope radius below ladder | 0 |
| in scope radius inside ladder | 96 |
| in scope radius above ladder | 0 |
| near pairs in scope | 384 |
| cap binds in scope | 0 |
| abstentions PE | 0 |
| infinite PE | 0 |
| abstentions rho S2 | 0 |
| abstentions rho geo | 0 |
| in scope with km agree equal to 0 | 0 |
| in scope with P abstains equal to 1 | 0 |

Neighbours of in-scope orbits: 24576; of these with a technical label (unreliable, step limit, failed; counted as not regular): 3.

Rungs: 0.01, 0.018, 0.03, 0.056, 0.1, 0.178, 0.3, 0.56.

rho_50 read here from the share table against the column of the orbit table: largest relative difference 0.00e+00, codes that differ 0.

#### Is the set informative?

Yes. Share of in-scope radii outside the ladder 0.000; share of in-scope orbits with a technical failure 0.000.

#### Deciding bars

| bar | role | statistic | bar value | observed | met |
|---|---|---|---|---|---|
| D1 | level | abs(median x) of P at most 0.15 | <= 0.15 | 0.055 | yes |
| D2 | second | half width of x of P at most 0.14 | <= 0.14 | 0.049 | yes |
| D3 | second | half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits | <= 0.8 | 0.555 | yes |

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 0.18 decades.

**Verdict of the set: met.** Transfer of the numbers to a catalogue family seen in development: on 96 fresh in-scope orbits of roadmap_case1 the radius P, with no number refitted, met its three registered bars over 2,000 periods (abs(median x) of P at most 0.15: observed 0.055; half width of x of P at most 0.14: observed 0.049; half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits: observed 0.555). The bars test the size of the predicted radius (median of x), its precision (spread of x), and that the spread of x is smaller than the spread that any single radius has on the same orbits. The share of near pairs right carries no bar in this set, because in development one radius for every orbit did nearly as well on it. Of the 209 linearly stable candidates examined, 113 were out of scope; the rule makes no statement about them. Of the 96 in-scope radii, 0 lay outside the ladder; with those entered at their coded values the median x of P was -0.055. One radius fixed from development data before the freeze (0.133417) gave abs(median x) 0.023 and a half width of x of 0.088 on the same orbits: it would have met bars D1 and D2. No single radius can meet bar D3. Reported with no bar: the measured radius of the nearest development orbit of the reference table of comparator NN (linearly stable development orbits of the family with a measured radius inside their ladder; not every measured development orbit is in it), a prediction that uses the two masses of the orbit only, was right on 0.961 of the near pairs (P: 0.969) and had a half width of x of 0.049 (P: 0.049). 44 of the 96 orbits lay more than 10 grid steps from every orbit of that table; on those the median x of P was -0.049.

#### Candidates on the in-scope orbits (only P carries bars)

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.969 [0.951, 0.984] [0.938, 0.995] | 372 of 384 | -0.055 [-0.070, -0.049] [-0.079, -0.041] | 0.049 | 96 | 96 | 0.65 / 0.65 | 0.980 / 0.980 | 0 |
| C1 (rho_S2) | 0.831 [0.802, 0.859] [0.781, 0.878] | 319 of 384 | +0.168 [+0.159, +0.186] [+0.147, +0.199] | 0.058 | 96 | 86 | 0.69 / 0.69 | 0.930 / 0.930 | 0 |
| comparator C2 (rho_geo without the cap) | 0.969 [0.951, 0.984] [0.938, 0.995] | 372 of 384 | -0.055 [-0.070, -0.049] [-0.079, -0.041] | 0.049 | 96 | 96 | 0.65 / 0.65 | 0.980 / 0.980 | 0 |
| PN = min(rho_geo, 5.12 x N3) | 0.969 [0.951, 0.984] [0.938, 0.995] | 372 of 384 | -0.055 [-0.070, -0.049] [-0.079, -0.041] | 0.049 | 96 | 96 | 0.65 / 0.65 | 0.980 / 0.980 | 0 |
| the smaller of both caps | 0.969 [0.951, 0.984] [0.938, 0.995] | 372 of 384 | -0.055 [-0.070, -0.049] [-0.079, -0.041] | 0.049 | 96 | 96 | 0.65 / 0.65 | 0.980 / 0.980 | 0 |
| rho_cov x 0.637 | 0.971 [0.956, 0.987] [0.945, 0.992] | 373 of 384 | +0.046 [+0.030, +0.069] [+0.015, +0.080] | 0.072 | 96 | 96 | 0.59 / 0.59 | 0.986 / 0.986 | 0 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.971 [0.956, 0.987] [0.945, 0.992] | 373 of 384 | +0.046 [+0.030, +0.069] [+0.015, +0.080] | 0.072 | 96 | 96 | 0.59 / 0.59 | 0.986 / 0.986 | 0 |
| rho_self | 0.854 [0.823, 0.883] [0.797, 0.911] | 328 of 384 | +0.161 [+0.148, +0.169] [+0.136, +0.198] | 0.068 | 96 | 86 | 0.68 / 0.68 | 0.940 / 0.940 | 0 |
| a L^b | 0.500 [0.500, 0.500] [0.500, 0.500] | 192 of 384 | +1.041 [+1.035, +1.047] [+1.012, +1.054] | 0.067 | 96 | 0 | 0.59 / 0.59 | 0.604 / 0.604 | 0 |
| rho_geo, dense cloud of 512 directions | 0.971 [0.956, 0.987] [0.940, 0.995] | 373 of 384 | -0.046 [-0.058, -0.034] [-0.070, -0.028] | 0.048 | 96 | 96 | 0.65 / 0.65 | 0.982 / 0.982 | 0 |
| P, dense cloud of 512 directions | 0.971 [0.956, 0.987] [0.940, 0.995] | 373 of 384 | -0.046 [-0.058, -0.034] [-0.070, -0.028] | 0.048 | 96 | 96 | 0.65 / 0.65 | 0.982 / 0.982 | 0 |
| rho_geo, every record one circuit | 0.984 [0.971, 0.995] [0.964, 1.000] | 378 of 384 | -0.012 [-0.025, +0.003] [-0.028, +0.010] | 0.041 | 96 | 96 | 0.70 / 0.70 | 0.991 / 0.991 | 0 |
| rho_geo, no fraction | 0.750 [0.734, 0.763] [0.729, 0.768] | 288 of 384 | -0.218 [-0.234, -0.205] [-0.242, -0.197] | 0.047 | 96 | 88 | 0.60 / 0.60 | 0.843 / 0.843 | 0 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.961 [0.943, 0.979] [0.927, 0.990] | 369 of 384 | +0.012 [-0.004, +0.025] [-0.007, +0.025] | 0.049 | 96 | 95 | 0.69 / 0.69 | 0.981 / 0.981 | 0 |
| C3 (one radius fixed from development data) | 0.956 [0.932, 0.977] [0.909, 0.995] | 367 of 384 | +0.023 [+0.013, +0.031] [-0.031, +0.033] | 0.088 | 96 | 92 | - / - | 0.972 / 0.972 | 0 |
| C0 (one refitted radius) | 0.956 [0.932, 0.977] [0.909, 0.995] | 367 of 384 | +0.023 [+0.013, +0.031] [-0.031, +0.033] | 0.088 | 96 | - | - / - | 0.972 / 0.972 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.133. Radius of C3: 0.1334 (column C3 of the orbit table; equal to the number registered in the script).

Median x with a radius outside the ladder entered at its coded value (reported only): P = min(rho_geo, 1.41 / E_perp) -0.055; C1 (rho_S2) +0.168; comparator C2 (rho_geo without the cap) -0.055; PN = min(rho_geo, 5.12 x N3) -0.055; the smaller of both caps -0.055; rho_cov x 0.637 +0.046; rho_cov x 0.637 with the cap 1.41 / E_perp +0.046; rho_self +0.161; a L^b +1.041; rho_geo, dense cloud of 512 directions -0.046; P, dense cloud of 512 directions -0.046; rho_geo, every record one circuit -0.012; rho_geo, no fraction -0.218; NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) +0.012; C3 (one radius fixed from development data) +0.023.

#### Paired differences in the share of near pairs right (P minus the other; C0 refitted inside every resample)

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | +0.138 | [+0.102, +0.174] | [+0.081, +0.195] | 1.000 |
| P minus comparator C2 (rho_geo without the cap) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus C0 (one refitted radius) | +0.013 | [+0.003, +0.026] | [+0.000, +0.036] | 0.994 |
| P minus PN = min(rho_geo, 5.12 x N3) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus the smaller of both caps | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus rho_cov x 0.637 | -0.003 | [-0.026, +0.021] | [-0.031, +0.031] | 0.362 |
| P minus rho_cov x 0.637 with the cap 1.41 / E_perp | -0.003 | [-0.026, +0.021] | [-0.031, +0.031] | 0.362 |
| P minus rho_self | +0.115 | [+0.078, +0.151] | [+0.052, +0.180] | 1.000 |
| P minus a L^b | +0.469 | [+0.451, +0.484] | [+0.438, +0.495] | 1.000 |
| P minus rho_geo, dense cloud of 512 directions | -0.003 | [-0.008, +0.000] | [-0.008, +0.000] | 0.000 |
| P minus P, dense cloud of 512 directions | -0.003 | [-0.008, +0.000] | [-0.008, +0.000] | 0.000 |
| P minus rho_geo, every record one circuit | -0.016 | [-0.031, +0.000] | [-0.036, +0.000] | 0.014 |
| P minus rho_geo, no fraction | +0.219 | [+0.201, +0.234] | [+0.193, +0.242] | 1.000 |
| P minus NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | +0.008 | [-0.013, +0.029] | [-0.026, +0.044] | 0.722 |
| P minus C3 (one radius fixed from development data) | +0.013 | [+0.003, +0.026] | [+0.000, +0.036] | 0.994 |

abs(median x) of P minus that of C1: -0.113 [-0.132, -0.096]; half width of P minus that of C1: -0.010 [-0.042, +0.002].

Cells: 16 cells in (m1, m2), 6 to 6 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 1.57; P_minus_C0: 1.56; median_x_P: 1.80; near_P: 1.69.

Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.947, 95 % point 0.953; share of shuffles at least as good as P: 0.0005.

#### The other candidates against the bars of the primary (reported; no verdict attaches)

| candidate | D1 | D2 | D3 |
|---|---|---|---|
| C1 (rho_S2) | 0.168 (would not meet) | 0.058 (would meet) | 0.666 (would meet) |
| comparator C2 (rho_geo without the cap) | 0.055 (would meet) | 0.049 (would meet) | 0.555 (would meet) |
| PN = min(rho_geo, 5.12 x N3) | 0.055 (would meet) | 0.049 (would meet) | 0.555 (would meet) |
| the smaller of both caps | 0.055 (would meet) | 0.049 (would meet) | 0.555 (would meet) |
| rho_cov x 0.637 | 0.046 (would meet) | 0.072 (would meet) | 0.819 (would not meet) |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.046 (would meet) | 0.072 (would meet) | 0.819 (would not meet) |
| rho_self | 0.161 (would not meet) | 0.068 (would meet) | 0.775 (would meet) |
| a L^b | 1.041 (would not meet) | 0.067 (would meet) | 0.770 (would meet) |
| rho_geo, dense cloud of 512 directions | 0.046 (would meet) | 0.048 (would meet) | 0.544 (would meet) |
| P, dense cloud of 512 directions | 0.046 (would meet) | 0.048 (would meet) | 0.544 (would meet) |
| rho_geo, every record one circuit | 0.012 (would meet) | 0.041 (would meet) | 0.466 (would meet) |
| rho_geo, no fraction | 0.218 (would not meet) | 0.047 (would meet) | 0.541 (would meet) |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.012 (would meet) | 0.049 (would meet) | 0.556 (would meet) |
| C3 (one radius fixed from development data) | 0.023 (would meet) | 0.088 (would meet) | 1.000 (would not meet) |

#### Stratum: distance in the mass plane to the nearest development orbit of the reference table of comparator NN (column `NN_band`; defined before any neighbour run; reported, never deciding)

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| near (at most 10 grid steps) | 52 | -0.072 [-0.098, -0.050] | 0.062 | 0.947 / 0.798 / 0.947 / 0.928 | - |
| far (more than 10 grid steps) | 44 | -0.049 [-0.061, -0.034] | 0.030 | 0.994 / 0.869 / 0.994 / 0.989 | - |

Median level shift of the draws at the rung nearest the measured radius (96 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.025 / 0.043 / 0.050 / 0.058; above 0.05: 18; above 0.1: 0 (0.000).

#### Orbit-level outcome (measured yes: at least half of the neighbours regular at the rung)

Reference distance 0.1 (rung 0.1): in-scope orbits measured yes / no: 81 / 15; negative controls measured yes / no: 0 / 0. 'Regular exactly when linearly stable': balanced accuracy 0.500.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.1 | 1.000 | 0.333 | 0.667 [0.545, 0.794] | 86 of 96 | 0.896 |
| P = min(rho_geo, 1.41 / E_perp) | 0.056 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| P = min(rho_geo, 1.41 / E_perp) | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |
| C1 (rho_S2) | 0.1 | 0.346 | 1.000 | 0.673 [0.623, 0.725] | 43 of 96 | 0.448 |
| C1 (rho_S2) | 0.056 | 0.883 | 1.000 | 0.941 [0.909, 0.973] | 85 of 96 | 0.885 |
| C1 (rho_S2) | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |
| comparator C2 (rho_geo without the cap) | 0.1 | 1.000 | 0.333 | 0.667 [0.545, 0.794] | 86 of 96 | 0.896 |
| comparator C2 (rho_geo without the cap) | 0.056 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| comparator C2 (rho_geo without the cap) | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |
| PN = min(rho_geo, 5.12 x N3) | 0.1 | 1.000 | 0.333 | 0.667 [0.545, 0.794] | 86 of 96 | 0.896 |
| PN = min(rho_geo, 5.12 x N3) | 0.056 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| PN = min(rho_geo, 5.12 x N3) | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |
| the smaller of both caps | 0.1 | 1.000 | 0.333 | 0.667 [0.545, 0.794] | 86 of 96 | 0.896 |
| the smaller of both caps | 0.056 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| the smaller of both caps | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |
| rho_cov x 0.637 | 0.1 | 0.926 | 0.933 | 0.930 [0.847, 0.982] | 89 of 96 | 0.927 |
| rho_cov x 0.637 | 0.056 | 0.989 | 0.500 | 0.745 [0.489, 1.000] | 94 of 96 | 0.979 |
| rho_cov x 0.637 | 0.178 | - | 0.979 | - - | 94 of 96 | 0.979 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.1 | 0.926 | 0.933 | 0.930 [0.847, 0.982] | 89 of 96 | 0.927 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.056 | 0.989 | 0.500 | 0.745 [0.489, 1.000] | 94 of 96 | 0.979 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.178 | - | 0.979 | - - | 94 of 96 | 0.979 |
| rho_self | 0.1 | 0.457 | 1.000 | 0.728 [0.675, 0.782] | 52 of 96 | 0.542 |
| rho_self | 0.056 | 0.883 | 1.000 | 0.941 [0.909, 0.973] | 85 of 96 | 0.885 |
| rho_self | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |
| a L^b | 0.1 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 15 of 96 | 0.156 |
| a L^b | 0.056 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 2 of 96 | 0.021 |
| a L^b | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |
| rho_geo, dense cloud of 512 directions | 0.1 | 1.000 | 0.400 | 0.700 [0.571, 0.833] | 87 of 96 | 0.906 |
| rho_geo, dense cloud of 512 directions | 0.056 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| rho_geo, dense cloud of 512 directions | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |
| P, dense cloud of 512 directions | 0.1 | 1.000 | 0.400 | 0.700 [0.571, 0.833] | 87 of 96 | 0.906 |
| P, dense cloud of 512 directions | 0.056 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| P, dense cloud of 512 directions | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |
| rho_geo, every record one circuit | 0.1 | 0.975 | 0.733 | 0.854 [0.731, 0.960] | 90 of 96 | 0.938 |
| rho_geo, every record one circuit | 0.056 | 1.000 | 1.000 | 1.000 [1.000, 1.000] | 96 of 96 | 1.000 |
| rho_geo, every record one circuit | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |
| rho_geo, no fraction | 0.1 | 1.000 | 0.067 | 0.533 [0.500, 0.615] | 82 of 96 | 0.854 |
| rho_geo, no fraction | 0.056 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| rho_geo, no fraction | 0.178 | - | 0.167 | - - | 16 of 96 | 0.167 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.1 | 0.877 | 0.800 | 0.838 [0.719, 0.940] | 83 of 96 | 0.865 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.056 | 1.000 | 0.500 | 0.750 [0.500, 1.000] | 95 of 96 | 0.990 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.178 | - | 0.990 | - - | 95 of 96 | 0.990 |
| C3 (one radius fixed from development data) | 0.1 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 81 of 96 | 0.844 |
| C3 (one radius fixed from development data) | 0.056 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| C3 (one radius fixed from development data) | 0.178 | - | 1.000 | - - | 96 of 96 | 1.000 |
| C0 (one refitted radius) | 0.1 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 81 of 96 | 0.844 |
| C0 (one refitted radius) | 0.056 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| C0 (one refitted radius) | 0.178 | 0.000 | 1.000 | 0.500 - | 96 of 96 | 1.000 |

#### Every orbit weighted alike (reported; no bar)

The pooled share of near pairs right weights an orbit by its number of near pairs (4 to 4 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.969; C1 (rho_S2) 0.831; comparator C2 (rho_geo without the cap) 0.969; C0 (one refitted radius) 0.956; C3 (one radius fixed from development data) 0.956. P minus C0: +0.013 (pooled: +0.013).

#### The nearest measured development orbit as a prediction (comparator NN; reported; no bar)

NN uses the two masses of the orbit and the radii measured in development, and nothing else. Share of near pairs right: NN 0.961, P 0.969. Half width of x: NN 0.049, P 0.049; median x of NN +0.012. In-scope orbits more than 10 grid steps from every development orbit of the reference table of this comparator (not every measured development orbit is in it): 44; median x of P on them -0.049 (44 orbits with an x). Grid steps to the nearest measured orbit, 16 % / 50 % / 84 %: 4.2 / 10 / 16.

#### Orbits listed apart (they stay in every deciding statistic)

| flag | orbits in the table | in scope and scored | negative controls | bars with those orbits left out (reported; no bar) |
|---|---|---|---|---|
| rho_geo found no limit; P is then the cap alone | 0 | 0 | 0 | - |
| more than 8 turning points of the shape curve among the phases behind E_perp | 0 | 0 | 0 | - |
| the stored twist was taken from a shifted starting point | 0 | 0 | 0 | - |
| the twist was computed in a second pass, after the label of the state used | 0 | 0 | 0 | - |
| the verdict computed after the freeze differs from the label stored by opening 1 (set A) | column `verdict_equals_stored` not in the table | - | - | - |
| the three calculations of K and m disagree (P abstains) | 0 | 0 | 0 | - |
| the candidate is named in a file under data/ that the exclusion search did not read (set C2) | column `named_under_data` not in the table | - | - | - |

Number of circuits K: the smallest state mismatch at a rejected K over the 96 in-scope orbits is 0.818 (threshold 1e-4).

#### Counts of stage 1

Candidates: 256; walked: 209; by group: {'in_scope': 96, 'short_horizon': 73, 'out_of_scope_other': 40}. Linearly stable candidates examined: 209; of them out of scope: 113 (measured: 32). Predictions that failed on a candidate not found linearly unstable (counted with the in-scope orbits without a finite radius of P): 0.

#### Reported apart (no bar)

short horizon only: 32 orbits; radius below / inside / above the ladder: [0, 32, 0].

| candidate | share of near pairs right | median x | half width | orbits in x |
|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.977 | +0.059 | 0.033 | 32 |
| C1 (rho_S2) | 0.680 | +0.359 | 0.073 | 32 |
| comparator C2 (rho_geo without the cap) | 0.977 | +0.059 | 0.033 | 32 |
| PN = min(rho_geo, 5.12 x N3) | 0.977 | +0.059 | 0.033 | 32 |
| the smaller of both caps | 0.977 | +0.059 | 0.033 | 32 |
| rho_cov x 0.637 | 0.773 | +0.178 | 0.034 | 32 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.773 | +0.178 | 0.034 | 32 |
| rho_self | 0.945 | +0.082 | 0.043 | 32 |
| a L^b | 0.500 | +1.063 | 0.041 | 32 |
| rho_geo, dense cloud of 512 directions | 0.961 | +0.071 | 0.033 | 32 |
| P, dense cloud of 512 directions | 0.961 | +0.071 | 0.033 | 32 |
| rho_geo, every record one circuit | 0.906 | +0.117 | 0.034 | 32 |
| rho_geo, no fraction | 0.953 | -0.091 | 0.033 | 32 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.969 | -0.006 | 0.036 | 32 |
| C3 (one radius fixed from development data) | 1.000 | +0.018 | 0.024 | 32 |
| C0 (one refitted radius) | 1.000 | - | - | - |

other out of scope linearly stable: no measured orbit.

#### Horizon hypothesis (secondary; no deciding bar; its verdict enters no set verdict)

**closer.** Horizon (secondary; no deciding bar): the median x of the 32 short-horizon orbits of set D with both radii inside the ladder was +0.059 at 2,000 periods and +0.047 at 8,000 periods; the median x of the in-scope orbits at 2,000 periods was -0.055. The distance between the two medians fell from 0.115 to 0.102 (difference +0.013, 95 % interval [+0.003, +0.025]; share of the distance at 2,000 periods that closed: +0.11), so the median x of the short-horizon orbits is closer to the in-scope median x at 8,000 periods than at 2,000.

Short-horizon orbits with both runs: 32. Radius below / inside / above the ladder at 2000 periods: [0, 32, 0]; at 8000: [0, 32, 0].

| radius compared with | short-horizon orbits scored | median x, short, main / long | median x, in scope, main | distance main / long | main minus long [95 % interval] | radius smaller / equal / larger at the long horizon | median change (dex) |
|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 32 | +0.059 / +0.047 | -0.055 | 0.115 / 0.102 | +0.013 [+0.003, +0.025] | 27 / 5 / 0 | -0.011 [-0.015, -0.007] |
| C1 (rho_S2) | 32 | +0.359 / +0.344 | +0.168 | 0.191 / 0.176 | +0.014 [+0.000, +0.021] | 27 / 5 / 0 | -0.011 [-0.015, -0.007] |
| comparator C2 (rho_geo without the cap) | 32 | +0.059 / +0.047 | -0.055 | 0.115 / 0.102 | +0.013 [+0.003, +0.025] | 27 / 5 / 0 | -0.011 [-0.015, -0.007] |

Only the row of P carries the verdict of the hypothesis.

### B.3 Set C2

#### Counts

| item | number |
|---|---|
| orbits in table | 96 |
| linearly stable | 96 |
| linearly unstable | 0 |
| undecided | 0 |
| in scope | 96 |
| short horizon only | 0 |
| other out of scope linearly stable | 0 |
| out of scope linearly stable not measured | 0 |
| technical failures in scope | 0 |
| in scope scored | 96 |
| negative controls scored | 0 |
| in scope radius below ladder | 0 |
| in scope radius inside ladder | 96 |
| in scope radius above ladder | 0 |
| near pairs in scope | 192 |
| cap binds in scope | 0 |
| abstentions PE | 0 |
| infinite PE | 0 |
| abstentions rho S2 | 0 |
| abstentions rho geo | 0 |
| in scope with km agree equal to 0 | 0 |
| in scope with P abstains equal to 1 | 0 |

Neighbours of in-scope orbits: 27648; of these with a technical label (unreliable, step limit, failed; counted as not regular): 0.

Rungs: 1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1.

rho_50 read here from the share table against the column of the orbit table: largest relative difference 0.00e+00, codes that differ 0.

#### Is the set informative?

Yes. Share of in-scope radii outside the ladder 0.000; share of in-scope orbits with a technical failure 0.000.

#### Deciding bars

| bar | role | statistic | bar value | observed | met |
|---|---|---|---|---|---|
| C2-1 | level | abs(median x) of P at most 0.20 | <= 0.2 | 0.142 | yes |
| C2-2 | second | share of near pairs right of P minus that of one refitted radius at least +0.03 | >= 0.03 | +0.115 | yes |

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 0.65 decades.

**Verdict of the set: met.** Transfer of the numbers to a catalogue family seen in development: on 96 fresh in-scope orbits of roadmap_case2 the rule with P, with no number refitted, met both registered bars over 2,000 periods (abs(median x) of P at most 0.20: observed 0.142; share of near pairs right of P minus that of one refitted radius at least +0.03: observed +0.115). Of the 118 linearly stable candidates examined, 22 were out of scope; the rule makes no statement about them. Of the 96 in-scope radii, 0 lay outside the ladder; with those entered at their coded values the median x of P was -0.142. Reported with no bar: the measured radius of the nearest development orbit of the reference table of comparator NN (linearly stable development orbits of the family with a measured radius inside their ladder; not every measured development orbit is in it), a prediction that uses the two masses of the orbit only, was right on 0.854 of the near pairs (P: 0.859) and had a half width of x of 0.126 (P: 0.128). 12 of the 96 orbits lay more than 10 grid steps from every orbit of that table; on those the median x of P was -0.193.

#### Candidates on the in-scope orbits (only P carries bars)

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.859 [0.812, 0.901] [0.807, 0.906] | 165 of 192 | -0.142 [-0.161, -0.098] [-0.163, -0.089] | 0.128 | 96 | 80 | 0.87 / 0.87 | 0.961 / 0.961 | 0 |
| C1 (rho_S2) | 0.885 [0.844, 0.927] [0.823, 0.938] | 170 of 192 | +0.030 [-0.036, +0.070] [-0.072, +0.097] | 0.198 | 96 | 83 | 0.89 / 0.89 | 0.975 / 0.975 | 0 |
| comparator C2 (rho_geo without the cap) | 0.859 [0.812, 0.901] [0.807, 0.906] | 165 of 192 | -0.142 [-0.161, -0.098] [-0.163, -0.089] | 0.128 | 96 | 80 | 0.87 / 0.87 | 0.961 / 0.961 | 0 |
| PN = min(rho_geo, 5.12 x N3) | 0.859 [0.812, 0.901] [0.807, 0.906] | 165 of 192 | -0.142 [-0.161, -0.098] [-0.163, -0.089] | 0.128 | 96 | 80 | 0.87 / 0.87 | 0.962 / 0.962 | 0 |
| the smaller of both caps | 0.859 [0.812, 0.901] [0.807, 0.906] | 165 of 192 | -0.142 [-0.161, -0.098] [-0.163, -0.089] | 0.128 | 96 | 80 | 0.87 / 0.87 | 0.962 / 0.962 | 0 |
| rho_cov x 0.637 | 0.901 [0.859, 0.938] [0.870, 0.932] | 173 of 192 | -0.068 [-0.100, -0.019] [-0.117, -0.018] | 0.161 | 96 | 81 | 0.87 / 0.87 | 0.975 / 0.975 | 0 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.901 [0.859, 0.938] [0.870, 0.932] | 173 of 192 | -0.068 [-0.100, -0.019] [-0.117, -0.018] | 0.161 | 96 | 81 | 0.87 / 0.87 | 0.975 / 0.975 | 0 |
| rho_self | 0.885 [0.844, 0.927] [0.823, 0.938] | 170 of 192 | +0.030 [-0.036, +0.070] [-0.072, +0.097] | 0.198 | 96 | 83 | 0.89 / 0.89 | 0.975 / 0.975 | 0 |
| a L^b | 0.750 [0.698, 0.802] [0.646, 0.849] | 144 of 192 | -0.360 [-0.417, -0.288] [-0.477, -0.161] | 0.343 | 96 | 40 | 0.10 / 0.10 | 0.922 / 0.922 | 0 |
| rho_geo, dense cloud of 512 directions | 0.859 [0.812, 0.901] [0.807, 0.906] | 165 of 192 | -0.134 [-0.157, -0.095] [-0.159, -0.088] | 0.130 | 96 | 81 | 0.87 / 0.87 | 0.961 / 0.961 | 0 |
| P, dense cloud of 512 directions | 0.859 [0.812, 0.901] [0.807, 0.906] | 165 of 192 | -0.134 [-0.157, -0.095] [-0.159, -0.088] | 0.130 | 96 | 81 | 0.87 / 0.87 | 0.961 / 0.961 | 0 |
| rho_geo, every record one circuit | 0.859 [0.812, 0.901] [0.807, 0.906] | 165 of 192 | -0.142 [-0.161, -0.098] [-0.163, -0.089] | 0.128 | 96 | 80 | 0.87 / 0.87 | 0.961 / 0.961 | 0 |
| rho_geo, no fraction | 0.656 [0.609, 0.703] [0.604, 0.708] | 126 of 192 | -0.268 [-0.299, -0.224] [-0.315, -0.223] | 0.158 | 96 | 55 | 0.87 / 0.87 | 0.900 / 0.900 | 0 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.854 [0.807, 0.901] [0.802, 0.896] | 164 of 192 | +0.003 [-0.032, +0.038] [-0.036, +0.046] | 0.126 | 96 | 85 | 0.89 / 0.89 | 0.956 / 0.956 | 0 |
| C3 (one radius fixed from development data) | 0.714 [0.667, 0.766] [0.620, 0.807] | 137 of 192 | +0.081 [+0.006, +0.188] [-0.050, +0.323] | 0.324 | 96 | 55 | - / - | 0.931 / 0.931 | 0 |
| C0 (one refitted radius) | 0.745 [0.724, 0.797] [0.724, 0.849] | 143 of 192 | -0.275 [-0.318, +0.207] [-0.304, +0.196] | 0.324 | 96 | - | - / - | 0.909 / 0.909 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.00548. Radius of C3: 0.002408 (column C3 of the orbit table; equal to the number registered in the script).

Median x with a radius outside the ladder entered at its coded value (reported only): P = min(rho_geo, 1.41 / E_perp) -0.142; C1 (rho_S2) +0.030; comparator C2 (rho_geo without the cap) -0.142; PN = min(rho_geo, 5.12 x N3) -0.142; the smaller of both caps -0.142; rho_cov x 0.637 -0.068; rho_cov x 0.637 with the cap 1.41 / E_perp -0.068; rho_self +0.030; a L^b -0.360; rho_geo, dense cloud of 512 directions -0.134; P, dense cloud of 512 directions -0.134; rho_geo, every record one circuit -0.142; rho_geo, no fraction -0.268; NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) +0.003; C3 (one radius fixed from development data) +0.081.

#### Paired differences in the share of near pairs right (P minus the other; C0 refitted inside every resample)

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | -0.026 | [-0.083, +0.031] | [-0.094, +0.036] | 0.166 |
| P minus comparator C2 (rho_geo without the cap) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus C0 (one refitted radius) | +0.115 | [+0.057, +0.151] | [+0.015, +0.146] | 1.000 |
| P minus PN = min(rho_geo, 5.12 x N3) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus the smaller of both caps | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus rho_cov x 0.637 | -0.042 | [-0.089, +0.005] | [-0.099, +0.005] | 0.034 |
| P minus rho_cov x 0.637 with the cap 1.41 / E_perp | -0.042 | [-0.089, +0.005] | [-0.099, +0.005] | 0.034 |
| P minus rho_self | -0.026 | [-0.083, +0.031] | [-0.094, +0.036] | 0.166 |
| P minus a L^b | +0.109 | [+0.057, +0.161] | [+0.031, +0.193] | 1.000 |
| P minus rho_geo, dense cloud of 512 directions | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus P, dense cloud of 512 directions | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus rho_geo, every record one circuit | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus rho_geo, no fraction | +0.203 | [+0.146, +0.260] | [+0.120, +0.286] | 1.000 |
| P minus NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | +0.005 | [-0.052, +0.062] | [-0.052, +0.057] | 0.535 |
| P minus C3 (one radius fixed from development data) | +0.146 | [+0.068, +0.219] | [+0.016, +0.271] | 1.000 |

abs(median x) of P minus that of C1: +0.112 [+0.045, +0.145]; half width of P minus that of C1: -0.070 [-0.100, -0.005].

Cells: 16 cells in (m1, m2), 6 to 6 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 1.14; P_minus_C0: 1.39; median_x_P: 1.18; near_P: 1.12.

Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.716, 95 % point 0.755; share of shuffles at least as good as P: 0.0005.

#### The other candidates against the bars of the primary (reported; no verdict attaches)

| candidate | C2-1 | C2-2 |
|---|---|---|
| C1 (rho_S2) | 0.030 (would meet) | 0.141 (would meet) |
| comparator C2 (rho_geo without the cap) | 0.142 (would meet) | 0.115 (would meet) |
| PN = min(rho_geo, 5.12 x N3) | 0.142 (would meet) | 0.115 (would meet) |
| the smaller of both caps | 0.142 (would meet) | 0.115 (would meet) |
| rho_cov x 0.637 | 0.068 (would meet) | 0.156 (would meet) |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.068 (would meet) | 0.156 (would meet) |
| rho_self | 0.030 (would meet) | 0.141 (would meet) |
| a L^b | 0.360 (would not meet) | 0.005 (would not meet) |
| rho_geo, dense cloud of 512 directions | 0.134 (would meet) | 0.115 (would meet) |
| P, dense cloud of 512 directions | 0.134 (would meet) | 0.115 (would meet) |
| rho_geo, every record one circuit | 0.142 (would meet) | 0.115 (would meet) |
| rho_geo, no fraction | 0.268 (would not meet) | -0.089 (would not meet) |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.003 (would meet) | 0.109 (would meet) |
| C3 (one radius fixed from development data) | 0.081 (would meet) | -0.031 (would not meet) |

#### Stratum: distance in the mass plane to the nearest development orbit of the reference table of comparator NN (column `NN_band`; defined before any neighbour run; reported, never deciding)

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| near (at most 10 grid steps) | 84 | -0.139 [-0.156, -0.084] | 0.127 | 0.863 / 0.881 / 0.863 / 0.750 | - |
| far (more than 10 grid steps) | 12 | -0.193 [-0.245, -0.098] | 0.113 | 0.833 / 0.917 / 0.833 / 0.833 | - |

Median level shift of the draws at the rung nearest the measured radius (96 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.000 / 0.001 / 0.005 / 0.008; above 0.05: 0; above 0.1: 0 (0.000).

#### Orbit-level outcome (measured yes: at least half of the neighbours regular at the rung)

Reference distance 0.003 (rung 0.003): in-scope orbits measured yes / no: 48 / 48; negative controls measured yes / no: 0 / 0. 'Regular exactly when linearly stable': balanced accuracy 0.500.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.003 | 0.917 | 0.646 | 0.781 [0.700, 0.858] | 75 of 96 | 0.781 |
| P = min(rho_geo, 1.41 / E_perp) | 0.001 | 0.977 | 0.750 | 0.864 [0.688, 0.995] | 92 of 96 | 0.958 |
| P = min(rho_geo, 1.41 / E_perp) | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| C1 (rho_S2) | 0.003 | 0.812 | 0.979 | 0.896 [0.835, 0.951] | 86 of 96 | 0.896 |
| C1 (rho_S2) | 0.001 | 0.886 | 0.875 | 0.881 [0.733, 0.967] | 85 of 96 | 0.885 |
| C1 (rho_S2) | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| comparator C2 (rho_geo without the cap) | 0.003 | 0.917 | 0.646 | 0.781 [0.700, 0.858] | 75 of 96 | 0.781 |
| comparator C2 (rho_geo without the cap) | 0.001 | 0.977 | 0.750 | 0.864 [0.688, 0.995] | 92 of 96 | 0.958 |
| comparator C2 (rho_geo without the cap) | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| PN = min(rho_geo, 5.12 x N3) | 0.003 | 0.917 | 0.646 | 0.781 [0.700, 0.858] | 75 of 96 | 0.781 |
| PN = min(rho_geo, 5.12 x N3) | 0.001 | 0.977 | 0.750 | 0.864 [0.688, 0.995] | 92 of 96 | 0.958 |
| PN = min(rho_geo, 5.12 x N3) | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| the smaller of both caps | 0.003 | 0.917 | 0.646 | 0.781 [0.700, 0.858] | 75 of 96 | 0.781 |
| the smaller of both caps | 0.001 | 0.977 | 0.750 | 0.864 [0.688, 0.995] | 92 of 96 | 0.958 |
| the smaller of both caps | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| rho_cov x 0.637 | 0.003 | 0.854 | 0.938 | 0.896 [0.832, 0.951] | 86 of 96 | 0.896 |
| rho_cov x 0.637 | 0.001 | 0.955 | 0.875 | 0.915 [0.767, 0.994] | 91 of 96 | 0.948 |
| rho_cov x 0.637 | 0.01 | 0.500 | 0.968 | 0.734 [0.473, 0.995] | 92 of 96 | 0.958 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.003 | 0.854 | 0.938 | 0.896 [0.832, 0.951] | 86 of 96 | 0.896 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.001 | 0.955 | 0.875 | 0.915 [0.767, 0.994] | 91 of 96 | 0.948 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.01 | 0.500 | 0.968 | 0.734 [0.473, 0.995] | 92 of 96 | 0.958 |
| rho_self | 0.003 | 0.812 | 0.979 | 0.896 [0.835, 0.951] | 86 of 96 | 0.896 |
| rho_self | 0.001 | 0.886 | 0.875 | 0.881 [0.733, 0.967] | 85 of 96 | 0.885 |
| rho_self | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| a L^b | 0.003 | 1.000 | 0.104 | 0.552 [0.511, 0.600] | 53 of 96 | 0.552 |
| a L^b | 0.001 | 1.000 | 0.375 | 0.688 [0.500, 0.875] | 91 of 96 | 0.948 |
| a L^b | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| rho_geo, dense cloud of 512 directions | 0.003 | 0.917 | 0.646 | 0.781 [0.700, 0.858] | 75 of 96 | 0.781 |
| rho_geo, dense cloud of 512 directions | 0.001 | 0.977 | 0.750 | 0.864 [0.688, 0.995] | 92 of 96 | 0.958 |
| rho_geo, dense cloud of 512 directions | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| P, dense cloud of 512 directions | 0.003 | 0.917 | 0.646 | 0.781 [0.700, 0.858] | 75 of 96 | 0.781 |
| P, dense cloud of 512 directions | 0.001 | 0.977 | 0.750 | 0.864 [0.688, 0.995] | 92 of 96 | 0.958 |
| P, dense cloud of 512 directions | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| rho_geo, every record one circuit | 0.003 | 0.917 | 0.646 | 0.781 [0.700, 0.858] | 75 of 96 | 0.781 |
| rho_geo, every record one circuit | 0.001 | 0.977 | 0.750 | 0.864 [0.688, 0.995] | 92 of 96 | 0.958 |
| rho_geo, every record one circuit | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| rho_geo, no fraction | 0.003 | 0.938 | 0.500 | 0.719 [0.639, 0.797] | 69 of 96 | 0.719 |
| rho_geo, no fraction | 0.001 | 0.977 | 0.625 | 0.801 [0.614, 0.989] | 91 of 96 | 0.948 |
| rho_geo, no fraction | 0.01 | 1.000 | 0.628 | 0.814 [0.763, 0.862] | 61 of 96 | 0.635 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.003 | 0.875 | 0.854 | 0.865 [0.790, 0.927] | 83 of 96 | 0.865 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.001 | 0.943 | 0.625 | 0.784 [0.587, 0.972] | 88 of 96 | 0.917 |
| NN (the measured radius of the nearest development orbit of the reference table of this comparator; uses the two masses only) | 0.01 | 0.000 | 0.968 | 0.484 [0.463, 0.500] | 91 of 96 | 0.948 |
| C3 (one radius fixed from development data) | 0.003 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 48 of 96 | 0.500 |
| C3 (one radius fixed from development data) | 0.001 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 88 of 96 | 0.917 |
| C3 (one radius fixed from development data) | 0.01 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |
| C0 (one refitted radius) | 0.003 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 48 of 96 | 0.500 |
| C0 (one refitted radius) | 0.001 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 88 of 96 | 0.917 |
| C0 (one refitted radius) | 0.01 | 1.000 | 0.000 | 0.500 [0.500, 0.500] | 94 of 96 | 0.979 |

#### Every orbit weighted alike (reported; no bar)

The pooled share of near pairs right weights an orbit by its number of near pairs (2 to 2 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.859; C1 (rho_S2) 0.885; comparator C2 (rho_geo without the cap) 0.859; C0 (one refitted radius) 0.745; C3 (one radius fixed from development data) 0.714. P minus C0: +0.115 (pooled: +0.115).

#### The nearest measured development orbit as a prediction (comparator NN; reported; no bar)

NN uses the two masses of the orbit and the radii measured in development, and nothing else. Share of near pairs right: NN 0.854, P 0.859. Half width of x: NN 0.126, P 0.128; median x of NN +0.003. In-scope orbits more than 10 grid steps from every development orbit of the reference table of this comparator (not every measured development orbit is in it): 12; median x of P on them -0.193 (12 orbits with an x). Grid steps to the nearest measured orbit, 16 % / 50 % / 84 %: 3 / 7 / 9.8.

#### Orbits listed apart (they stay in every deciding statistic)

| flag | orbits in the table | in scope and scored | negative controls | bars with those orbits left out (reported; no bar) |
|---|---|---|---|---|
| rho_geo found no limit; P is then the cap alone | 0 | 0 | 0 | - |
| more than 8 turning points of the shape curve among the phases behind E_perp | 0 | 0 | 0 | - |
| the stored twist was taken from a shifted starting point | 0 | 0 | 0 | - |
| the twist was computed in a second pass, after the label of the state used | 0 | 0 | 0 | - |
| the verdict computed after the freeze differs from the label stored by opening 1 (set A) | column `verdict_equals_stored` not in the table | - | - | - |
| the three calculations of K and m disagree (P abstains) | 0 | 0 | 0 | - |
| the candidate is named in a file under data/ that the exclusion search did not read (set C2) | 0 | 0 | 0 | - |

Number of circuits K: the smallest state mismatch at a rejected K over the 96 in-scope orbits is 0.367 (threshold 1e-4).

#### Counts of stage 1

Candidates: 1024; walked: 222; by group: {'in_scope': 96, 'linearly_unstable': 104, 'short_horizon': 22}. Linearly stable candidates examined: 118; of them out of scope: 22 (measured: 0). Predictions that failed on a candidate not found linearly unstable (counted with the in-scope orbits without a finite radius of P): 0. Candidates named in a file under data/ at the registered draw positions [435, 765]: walked [], selected [].

#### Reported apart (no bar)

short horizon only: no measured orbit.

other out of scope linearly stable: no measured orbit.

### B.4 Set L

#### Counts

| item | number |
|---|---|
| orbits in table | 80 |
| linearly stable | 64 |
| linearly unstable | 16 |
| undecided | 0 |
| in scope | 64 |
| short horizon only | 0 |
| other out of scope linearly stable | 0 |
| out of scope linearly stable not measured | 0 |
| technical failures in scope | 0 |
| in scope scored | 64 |
| negative controls scored | 16 |
| in scope radius below ladder | 1 |
| in scope radius inside ladder | 63 |
| in scope radius above ladder | 0 |
| near pairs in scope | 253 |
| cap binds in scope | 37 |
| abstentions PE | 0 |
| infinite PE | 0 |
| abstentions rho S2 | 0 |
| abstentions rho geo | 0 |
| in scope with km agree equal to 0 | 0 |
| in scope with P abstains equal to 1 | 0 |

Neighbours of in-scope orbits: 34816; of these with a technical label (unreliable, step limit, failed; counted as not regular): 0.

Rungs: 1e-05, 1.78e-05, 3.16e-05, 5.62e-05, 0.0001, 0.000178, 0.000316, 0.000562, 0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0562, 0.1.

rho_50 read here from the share table against the column of the orbit table: largest relative difference 0.00e+00, codes that differ 0.

#### Is the set informative?

Yes. Share of in-scope radii outside the ladder 0.016; share of in-scope orbits with a technical failure 0.000.

#### Deciding bars

| bar | role | statistic | bar value | observed | met |
|---|---|---|---|---|---|
| L1 | level | abs(median x) of P at most 0.20 | <= 0.2 | 0.048 | yes |
| L2 | second | share of near pairs right of P minus that of one refitted radius at least +0.03 | >= 0.03 | +0.115 | yes |

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 1.10 decades.

**Verdict of the set: met.** Generated family seen in development: on 64 fresh in-scope elliptic Lagrange solutions the rule with P, with no number refitted, met both registered bars over 2,000 periods (abs(median x) of P at most 0.20: observed 0.048; share of near pairs right of P minus that of one refitted radius at least +0.03: observed +0.115). The cap constant 1.41 was tuned on 24 development orbits of this family and the form of the cap was chosen with this family in view, so this is not a statement about transfer. Of the 64 linearly stable candidates examined, 0 were out of scope; the rule makes no statement about them. Of the 64 in-scope radii, 1 lay outside the ladder; with those entered at their coded values the median x of P was -0.048.

#### Candidates on the in-scope orbits (only P carries bars)

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.826 [0.783, 0.870] [0.758, 0.887] | 209 of 253 | -0.048 [-0.098, +0.005] [-0.122, +0.077] | 0.233 | 63 | 54 | 0.83 / 0.82 | 0.958 / 0.966 | 0 |
| C1 (rho_S2) | 0.735 [0.688, 0.787] [0.660, 0.808] | 186 of 253 | -0.113 [-0.340, -0.014] [-0.453, -0.001] | 0.366 | 63 | 36 | 0.87 / 0.86 | 0.907 / 0.938 | 0 |
| comparator C2 (rho_geo without the cap) | 0.711 [0.660, 0.762] [0.637, 0.780] | 180 of 253 | -0.230 [-0.424, -0.185] [-0.494, -0.180] | 0.348 | 63 | 35 | 0.86 / 0.85 | 0.889 / 0.931 | 0 |
| PN = min(rho_geo, 5.12 x N3) | 0.826 [0.785, 0.867] [0.773, 0.875] | 209 of 253 | -0.012 [-0.057, +0.089] [-0.051, +0.129] | 0.243 | 63 | 49 | 0.90 / 0.89 | 0.959 / 0.966 | 0 |
| the smaller of both caps | 0.794 [0.748, 0.840] [0.724, 0.859] | 201 of 253 | +0.079 [-0.013, +0.153] [-0.022, +0.244] | 0.254 | 63 | 48 | 0.87 / 0.86 | 0.954 / 0.958 | 0 |
| rho_cov x 0.637 | 0.739 [0.687, 0.794] [0.656, 0.818] | 187 of 253 | -0.166 [-0.367, -0.117] [-0.461, -0.108] | 0.348 | 63 | 35 | 0.84 / 0.84 | 0.899 / 0.936 | 0 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.838 [0.793, 0.883] [0.766, 0.901] | 212 of 253 | -0.016 [-0.048, +0.043] [-0.062, +0.079] | 0.209 | 63 | 53 | 0.86 / 0.85 | 0.963 / 0.968 | 0 |
| rho_self | 0.731 [0.680, 0.783] [0.652, 0.806] | 185 of 253 | -0.113 [-0.340, -0.014] [-0.486, -0.001] | 0.366 | 63 | 36 | 0.86 / 0.85 | 0.903 / 0.935 | 0 |
| a L^b | 0.696 [0.648, 0.742] [0.639, 0.754] | 176 of 253 | -0.309 [-0.396, -0.203] [-0.418, -0.161] | 0.461 | 63 | 28 | 0.42 / 0.40 | 0.865 / 0.914 | 0 |
| rho_geo, dense cloud of 512 directions | 0.711 [0.660, 0.762] [0.637, 0.780] | 180 of 253 | -0.246 [-0.433, -0.198] [-0.501, -0.183] | 0.348 | 63 | 33 | 0.85 / 0.84 | 0.886 / 0.929 | 0 |
| P, dense cloud of 512 directions | 0.830 [0.787, 0.874] [0.759, 0.893] | 210 of 253 | -0.057 [-0.110, -0.007] [-0.130, +0.070] | 0.234 | 63 | 53 | 0.82 / 0.82 | 0.959 / 0.967 | 0 |
| rho_geo, every record one circuit | 0.711 [0.660, 0.762] [0.637, 0.780] | 180 of 253 | -0.230 [-0.424, -0.185] [-0.494, -0.180] | 0.348 | 63 | 35 | 0.86 / 0.85 | 0.889 / 0.931 | 0 |
| rho_geo, no fraction | 0.656 [0.616, 0.700] [0.597, 0.715] | 166 of 253 | -0.347 [-0.556, -0.298] [-0.652, -0.296] | 0.346 | 63 | 25 | 0.85 / 0.84 | 0.857 / 0.911 | 0 |
| C3 (one radius fixed from development data) | 0.711 [0.660, 0.762] [0.652, 0.767] | 180 of 253 | -0.028 [-0.206, +0.074] [-0.285, +0.117] | 0.549 | 63 | 33 | - / - | 0.882 / 0.918 | 0 |
| C0 (one refitted radius) | 0.711 [0.664, 0.762] [0.664, 0.767] | 180 of 253 | -0.063 [-0.240, +0.074] [-0.302, +0.082] | 0.549 | 63 | - | - / - | 0.882 / 0.918 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.00421. Radius of C3: 0.003896 (column C3 of the orbit table; equal to the number registered in the script).

Median x with a radius outside the ladder entered at its coded value (reported only): P = min(rho_geo, 1.41 / E_perp) -0.048; C1 (rho_S2) -0.100; comparator C2 (rho_geo without the cap) -0.229; PN = min(rho_geo, 5.12 x N3) -0.012; the smaller of both caps +0.088; rho_cov x 0.637 -0.159; rho_cov x 0.637 with the cap 1.41 / E_perp -0.014; rho_self -0.100; a L^b -0.310; rho_geo, dense cloud of 512 directions -0.245; P, dense cloud of 512 directions -0.055; rho_geo, every record one circuit -0.229; rho_geo, no fraction -0.339; C3 (one radius fixed from development data) -0.032.

Not supplied in the orbit table: NN.

#### Paired differences in the share of near pairs right (P minus the other; C0 refitted inside every resample)

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | +0.091 | [+0.033, +0.148] | [+0.028, +0.162] | 0.999 |
| P minus comparator C2 (rho_geo without the cap) | +0.115 | [+0.069, +0.162] | [+0.056, +0.182] | 1.000 |
| P minus C0 (one refitted radius) | +0.115 | [+0.056, +0.170] | [+0.047, +0.168] | 1.000 |
| P minus PN = min(rho_geo, 5.12 x N3) | +0.000 | [-0.055, +0.055] | [-0.063, +0.070] | 0.467 |
| P minus the smaller of both caps | +0.032 | [-0.008, +0.074] | [-0.016, +0.090] | 0.927 |
| P minus rho_cov x 0.637 | +0.087 | [+0.032, +0.142] | [+0.020, +0.162] | 0.999 |
| P minus rho_cov x 0.637 with the cap 1.41 / E_perp | -0.012 | [-0.039, +0.012] | [-0.032, +0.008] | 0.138 |
| P minus rho_self | +0.095 | [+0.039, +0.152] | [+0.035, +0.164] | 1.000 |
| P minus a L^b | +0.130 | [+0.059, +0.200] | [+0.020, +0.229] | 1.000 |
| P minus rho_geo, dense cloud of 512 directions | +0.115 | [+0.069, +0.162] | [+0.056, +0.182] | 1.000 |
| P minus P, dense cloud of 512 directions | -0.004 | [-0.012, +0.000] | [-0.012, +0.000] | 0.000 |
| P minus rho_geo, every record one circuit | +0.115 | [+0.069, +0.162] | [+0.056, +0.182] | 1.000 |
| P minus rho_geo, no fraction | +0.170 | [+0.125, +0.215] | [+0.112, +0.232] | 1.000 |
| P minus C3 (one radius fixed from development data) | +0.115 | [+0.057, +0.172] | [+0.051, +0.172] | 1.000 |

abs(median x) of P minus that of C1: -0.065 [-0.318, +0.051]; half width of P minus that of C1: -0.133 [-0.265, -0.011].

Cells: 16 cells in (beta, e), 4 to 4 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 1.16; P_minus_C0: 1.06; median_x_P: 1.93; near_P: 1.48.

Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.655, 95 % point 0.688; share of shuffles at least as good as P: 0.0005.

#### The other candidates against the bars of the primary (reported; no verdict attaches)

| candidate | L1 | L2 |
|---|---|---|
| C1 (rho_S2) | 0.113 (would meet) | 0.024 (would not meet) |
| comparator C2 (rho_geo without the cap) | 0.230 (would not meet) | 0.000 (would not meet) |
| PN = min(rho_geo, 5.12 x N3) | 0.012 (would meet) | 0.115 (would meet) |
| the smaller of both caps | 0.079 (would meet) | 0.083 (would meet) |
| rho_cov x 0.637 | 0.166 (would meet) | 0.028 (would not meet) |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.016 (would meet) | 0.126 (would meet) |
| rho_self | 0.113 (would meet) | 0.020 (would not meet) |
| a L^b | 0.309 (would not meet) | -0.016 (would not meet) |
| rho_geo, dense cloud of 512 directions | 0.246 (would not meet) | 0.000 (would not meet) |
| P, dense cloud of 512 directions | 0.057 (would meet) | 0.119 (would meet) |
| rho_geo, every record one circuit | 0.230 (would not meet) | 0.000 (would not meet) |
| rho_geo, no fraction | 0.347 (would not meet) | -0.055 (would not meet) |
| C3 (one radius fixed from development data) | 0.028 (would meet) | 0.000 (would not meet) |

#### Stratum: band of the mass parameter beta (column `beta_band`; defined before any neighbour run; reported, never deciding)

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| 0.08 to 0.12 | 11 | +0.073 [-0.024, +0.097] | 0.080 | 0.932 / 0.568 / 0.591 / 0.864 | median x +0.47; development orbits 12 |
| rest | 53 | -0.079 [-0.125, -0.035] | 0.248 | 0.804 / 0.770 / 0.737 / 0.679 | median x -0.08; development orbits 43 |

Median level shift of the draws at the rung nearest the measured radius (63 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.001 / 0.005 / 0.022 / 0.059; above 0.05: 1; above 0.1: 0 (0.000).

#### Orbit-level outcome (measured yes: at least half of the neighbours regular at the rung)

Reference distance 0.00316 (rung 0.00316): in-scope orbits measured yes / no: 35 / 29; negative controls measured yes / no: 0 / 16. 'Regular exactly when linearly stable': balanced accuracy 0.678.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.00316 | 0.829 | 0.911 | 0.870 [0.792, 0.938] | 54 of 64 | 0.844 |
| P = min(rho_geo, 1.41 / E_perp) | 0.00562 | 0.444 | 0.919 | 0.682 [0.562, 0.805] | 49 of 64 | 0.766 |
| P = min(rho_geo, 1.41 / E_perp) | 0.00178 | 1.000 | 0.886 | 0.943 [0.890, 0.986] | 60 of 64 | 0.938 |
| C1 (rho_S2) | 0.00316 | 0.886 | 0.911 | 0.898 [0.827, 0.962] | 56 of 64 | 0.875 |
| C1 (rho_S2) | 0.00562 | 0.889 | 0.774 | 0.832 [0.732, 0.911] | 48 of 64 | 0.750 |
| C1 (rho_S2) | 0.00178 | 0.911 | 0.914 | 0.913 [0.849, 0.971] | 57 of 64 | 0.891 |
| comparator C2 (rho_geo without the cap) | 0.00316 | 1.000 | 0.778 | 0.889 [0.833, 0.946] | 54 of 64 | 0.844 |
| comparator C2 (rho_geo without the cap) | 0.00562 | 0.944 | 0.694 | 0.819 [0.738, 0.889] | 44 of 64 | 0.688 |
| comparator C2 (rho_geo without the cap) | 0.00178 | 1.000 | 0.886 | 0.943 [0.890, 0.986] | 60 of 64 | 0.938 |
| PN = min(rho_geo, 5.12 x N3) | 0.00316 | 0.800 | 0.978 | 0.889 [0.815, 0.956] | 56 of 64 | 0.875 |
| PN = min(rho_geo, 5.12 x N3) | 0.00562 | 0.722 | 0.903 | 0.813 [0.692, 0.920] | 53 of 64 | 0.828 |
| PN = min(rho_geo, 5.12 x N3) | 0.00178 | 0.889 | 0.914 | 0.902 [0.835, 0.963] | 56 of 64 | 0.875 |
| the smaller of both caps | 0.00316 | 0.743 | 0.978 | 0.860 [0.780, 0.932] | 54 of 64 | 0.844 |
| the smaller of both caps | 0.00562 | 0.389 | 0.935 | 0.662 [0.546, 0.783] | 49 of 64 | 0.766 |
| the smaller of both caps | 0.00178 | 0.889 | 0.914 | 0.902 [0.835, 0.963] | 56 of 64 | 0.875 |
| rho_cov x 0.637 | 0.00316 | 0.971 | 0.867 | 0.919 [0.860, 0.972] | 57 of 64 | 0.891 |
| rho_cov x 0.637 | 0.00562 | 0.944 | 0.726 | 0.835 [0.756, 0.905] | 46 of 64 | 0.719 |
| rho_cov x 0.637 | 0.00178 | 1.000 | 0.914 | 0.957 [0.908, 1.000] | 61 of 64 | 0.953 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.00316 | 0.800 | 0.978 | 0.889 [0.815, 0.955] | 56 of 64 | 0.875 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.00562 | 0.444 | 0.935 | 0.690 [0.570, 0.810] | 50 of 64 | 0.781 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.00178 | 1.000 | 0.914 | 0.957 [0.908, 1.000] | 61 of 64 | 0.953 |
| rho_self | 0.00316 | 0.886 | 0.911 | 0.898 [0.827, 0.962] | 56 of 64 | 0.875 |
| rho_self | 0.00562 | 0.889 | 0.774 | 0.832 [0.732, 0.911] | 48 of 64 | 0.750 |
| rho_self | 0.00178 | 0.911 | 0.914 | 0.913 [0.849, 0.971] | 57 of 64 | 0.891 |
| a L^b | 0.00316 | 0.971 | 0.489 | 0.730 [0.672, 0.793] | 40 of 64 | 0.625 |
| a L^b | 0.00562 | 1.000 | 0.452 | 0.726 [0.680, 0.776] | 30 of 64 | 0.469 |
| a L^b | 0.00178 | 1.000 | 0.600 | 0.800 [0.742, 0.870] | 50 of 64 | 0.781 |
| rho_geo, dense cloud of 512 directions | 0.00316 | 1.000 | 0.778 | 0.889 [0.833, 0.946] | 54 of 64 | 0.844 |
| rho_geo, dense cloud of 512 directions | 0.00562 | 0.944 | 0.694 | 0.819 [0.738, 0.889] | 44 of 64 | 0.688 |
| rho_geo, dense cloud of 512 directions | 0.00178 | 1.000 | 0.886 | 0.943 [0.890, 0.986] | 60 of 64 | 0.938 |
| P, dense cloud of 512 directions | 0.00316 | 0.857 | 0.911 | 0.884 [0.810, 0.950] | 55 of 64 | 0.859 |
| P, dense cloud of 512 directions | 0.00562 | 0.444 | 0.919 | 0.682 [0.562, 0.805] | 49 of 64 | 0.766 |
| P, dense cloud of 512 directions | 0.00178 | 1.000 | 0.886 | 0.943 [0.890, 0.986] | 60 of 64 | 0.938 |
| rho_geo, every record one circuit | 0.00316 | 1.000 | 0.778 | 0.889 [0.833, 0.946] | 54 of 64 | 0.844 |
| rho_geo, every record one circuit | 0.00562 | 0.944 | 0.694 | 0.819 [0.738, 0.889] | 44 of 64 | 0.688 |
| rho_geo, every record one circuit | 0.00178 | 1.000 | 0.886 | 0.943 [0.890, 0.986] | 60 of 64 | 0.938 |
| rho_geo, no fraction | 0.00316 | 1.000 | 0.756 | 0.878 [0.819, 0.936] | 53 of 64 | 0.828 |
| rho_geo, no fraction | 0.00562 | 0.944 | 0.661 | 0.803 [0.722, 0.873] | 42 of 64 | 0.656 |
| rho_geo, no fraction | 0.00178 | 1.000 | 0.800 | 0.900 [0.838, 0.962] | 57 of 64 | 0.891 |
| C3 (one radius fixed from development data) | 0.00316 | 1.000 | 0.356 | 0.678 [0.651, 0.716] | 35 of 64 | 0.547 |
| C3 (one radius fixed from development data) | 0.00562 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 46 of 64 | 0.719 |
| C3 (one radius fixed from development data) | 0.00178 | 1.000 | 0.457 | 0.729 [0.690, 0.786] | 45 of 64 | 0.703 |
| C0 (one refitted radius) | 0.00316 | 1.000 | 0.356 | 0.678 [0.651, 0.716] | 35 of 64 | 0.547 |
| C0 (one refitted radius) | 0.00562 | 1.000 | 0.258 | 0.629 [0.616, 0.645] | 46 of 64 | 0.719 |
| C0 (one refitted radius) | 0.00178 | 1.000 | 0.457 | 0.729 [0.690, 0.786] | 45 of 64 | 0.703 |

#### Every orbit weighted alike (reported; no bar)

The pooled share of near pairs right weights an orbit by its number of near pairs (1 to 4 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.828; C1 (rho_S2) 0.738; comparator C2 (rho_geo without the cap) 0.715; C0 (one refitted radius) 0.703; C3 (one radius fixed from development data) 0.703. P minus C0: +0.125 (pooled: +0.115).

#### Orbits listed apart (they stay in every deciding statistic)

| flag | orbits in the table | in scope and scored | negative controls | bars with those orbits left out (reported; no bar) |
|---|---|---|---|---|
| rho_geo found no limit; P is then the cap alone | 0 | 0 | 0 | - |
| more than 8 turning points of the shape curve among the phases behind E_perp | 0 | 0 | 0 | - |
| the stored twist was taken from a shifted starting point | 0 | 0 | 0 | - |
| the twist was computed in a second pass, after the label of the state used | 0 | 0 | 0 | - |
| the verdict computed after the freeze differs from the label stored by opening 1 (set A) | column `verdict_equals_stored` not in the table | - | - | - |
| the three calculations of K and m disagree (P abstains) | 0 | 0 | 0 | - |
| the candidate is named in a file under data/ that the exclusion search did not read (set C2) | column `named_under_data` not in the table | - | - | - |

Number of circuits K: the smallest state mismatch at a rejected K over the 64 in-scope orbits is 0.418 (threshold 1e-4).

#### Counts of stage 1

Candidates: 480; walked: 328; by group: {'linearly_unstable': 264, 'in_scope': 64}. Linearly stable candidates examined: 64; of them out of scope: 0 (measured: 0). Predictions that failed on a candidate not found linearly unstable (counted with the in-scope orbits without a finite radius of P): 0.

#### Reported apart (no bar)

short horizon only: no measured orbit.

other out of scope linearly stable: no measured orbit.

Negative controls (linearly unstable orbits, predicted 'not regular' at every rung): 16 orbits, 272 (orbit, rung) pairs, 0 pairs with at least half of the neighbours regular; 0 orbits have such a rung. By rung: 1e-05: 0, 1.78e-05: 0, 3.16e-05: 0, 5.62e-05: 0, 0.0001: 0, 0.000178: 0, 0.000316: 0, 0.000562: 0, 0.001: 0, 0.00178: 0, 0.00316: 0, 0.00562: 0, 0.01: 0, 0.0178: 0, 0.0316: 0, 0.0562: 0, 0.1: 0.

### B.5 Set H

#### Counts

| item | number |
|---|---|
| orbits in table | 65 |
| linearly stable | 64 |
| linearly unstable | 1 |
| undecided | 0 |
| in scope | 64 |
| short horizon only | 0 |
| other out of scope linearly stable | 0 |
| out of scope linearly stable not measured | 0 |
| technical failures in scope | 0 |
| in scope scored | 64 |
| negative controls scored | 1 |
| in scope radius below ladder | 0 |
| in scope radius inside ladder | 64 |
| in scope radius above ladder | 0 |
| near pairs in scope | 499 |
| cap binds in scope | 4 |
| abstentions PE | 0 |
| infinite PE | 0 |
| abstentions rho S2 | 0 |
| abstentions rho geo | 0 |
| in scope with km agree equal to 0 | 0 |
| in scope with P abstains equal to 1 | 0 |

Neighbours of in-scope orbits: 45056; of these with a technical label (unreliable, step limit, failed; counted as not regular): 1.

Rungs: 1e-05, 3.16e-05, 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562, 1.

rho_50 read here from the share table against the column of the orbit table: largest relative difference 0.00e+00, codes that differ 0.

#### Is the set informative?

Yes. Share of in-scope radii outside the ladder 0.000; share of in-scope orbits with a technical failure 0.000.

#### Deciding bars

| bar | role | statistic | bar value | observed | met |
|---|---|---|---|---|---|
| H1 | level | abs(median x) of P at most 0.25 | <= 0.25 | 0.167 | yes |

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 0.46 decades.

**Verdict of the set: met.** Generated family seen in development (retrograde hierarchical; it contains roadmap_case1): on 64 fresh in-scope orbits the predicted radius P had the registered size (within a factor 1.78 at the median) over 2,000 periods (abs(median x) of P at most 0.25: observed 0.167). This set tests the size of the radius along the period ratio X only. In development one radius for every orbit was right as often as the rule, so no statement that the rule tells the orbits of this family apart is made. Of the 64 linearly stable candidates examined, 0 were out of scope; the rule makes no statement about them. Of the 64 in-scope radii, 0 lay outside the ladder; with those entered at their coded values the median x of P was -0.167. Reported with no bar: refitted on these outcomes, a power law in the period ratio X (two numbers) was right on 0.916 of the near pairs, one radius per band of X on 0.920, the best single radius on 0.826, and P on 0.804. Qualification, registered in advance: for 32 of the 64 orbits the predicted radius lies where the median level shift of a draw exceeds 0.05, so that the neighbours are not small displacements of the orbit; there the measurement describes the cloud as sampled. On the other 32 orbits the median x of P is +0.037; on the 32 it is -0.235.

#### Candidates on the in-scope orbits (only P carries bars)

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.804 [0.779, 0.829] [0.782, 0.826] | 401 of 499 | -0.167 [-0.205, -0.110] [-0.216, -0.092] | 0.218 | 64 | 53 | 0.92 / 0.92 | 0.902 / 0.905 | 0 |
| C1 (rho_S2) | 0.832 [0.800, 0.862] [0.798, 0.862] | 415 of 499 | -0.058 [-0.094, +0.033] [-0.122, +0.068] | 0.210 | 64 | 58 | 0.91 / 0.91 | 0.930 / 0.931 | 0 |
| comparator C2 (rho_geo without the cap) | 0.804 [0.779, 0.829] [0.782, 0.826] | 401 of 499 | -0.170 [-0.210, -0.110] [-0.217, -0.092] | 0.218 | 64 | 53 | 0.93 / 0.93 | 0.902 / 0.905 | 0 |
| PN = min(rho_geo, 5.12 x N3) | 0.804 [0.779, 0.829] [0.782, 0.826] | 401 of 499 | -0.170 [-0.210, -0.110] [-0.217, -0.092] | 0.218 | 64 | 53 | 0.93 / 0.93 | 0.902 / 0.905 | 0 |
| the smaller of both caps | 0.804 [0.779, 0.829] [0.782, 0.826] | 401 of 499 | -0.167 [-0.205, -0.110] [-0.216, -0.092] | 0.218 | 64 | 53 | 0.92 / 0.92 | 0.902 / 0.905 | 0 |
| rho_cov x 0.637 | 0.796 [0.761, 0.829] [0.756, 0.836] | 397 of 499 | -0.068 [-0.165, +0.013] [-0.170, +0.041] | 0.219 | 58 | 52 | 0.92 / 0.92 | 0.892 / 0.895 | 0 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.812 [0.781, 0.842] [0.778, 0.846] | 405 of 499 | -0.109 [-0.167, -0.021] [-0.171, +0.020] | 0.203 | 64 | 58 | 0.92 / 0.92 | 0.909 / 0.912 | 0 |
| rho_self | 0.844 [0.813, 0.872] [0.816, 0.869] | 421 of 499 | -0.084 [-0.115, -0.027] [-0.132, +0.016] | 0.186 | 64 | 60 | 0.89 / 0.89 | 0.929 / 0.931 | 0 |
| a L^b | 0.489 [0.478, 0.500] [0.474, 0.504] | 244 of 499 | +1.108 [+1.043, +1.207] [+1.008, +1.290] | 0.241 | 64 | 0 | -0.42 / -0.42 | 0.774 / 0.774 | 0 |
| rho_geo, dense cloud of 512 directions | 0.806 [0.782, 0.830] [0.784, 0.827] | 402 of 499 | -0.171 [-0.210, -0.114] [-0.213, -0.099] | 0.218 | 64 | 57 | 0.93 / 0.93 | 0.903 / 0.906 | 0 |
| P, dense cloud of 512 directions | 0.806 [0.782, 0.830] [0.784, 0.827] | 402 of 499 | -0.168 [-0.206, -0.112] [-0.211, -0.099] | 0.218 | 64 | 57 | 0.92 / 0.92 | 0.903 / 0.906 | 0 |
| rho_geo, every record one circuit | 0.804 [0.779, 0.829] [0.782, 0.826] | 401 of 499 | -0.170 [-0.210, -0.110] [-0.217, -0.092] | 0.218 | 64 | 53 | 0.93 / 0.93 | 0.902 / 0.905 | 0 |
| rho_geo, no fraction | 0.735 [0.703, 0.770] [0.684, 0.790] | 367 of 499 | -0.298 [-0.362, -0.216] [-0.372, -0.176] | 0.199 | 64 | 29 | 0.93 / 0.93 | 0.847 / 0.853 | 0 |
| C3 (one radius fixed from development data) | 0.812 [0.775, 0.846] [0.760, 0.861] | 405 of 499 | +0.039 [-0.022, +0.142] [-0.059, +0.196] | 0.229 | 64 | 60 | - / - | 0.936 / 0.936 | 0 |
| C0 (one refitted radius) | 0.826 [0.798, 0.857] [0.798, 0.872] | 412 of 499 | -0.040 [-0.085, +0.051] [-0.085, +0.051] | 0.229 | 64 | - | - / - | 0.917 / 0.919 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.154. Radius of C3: 0.1283 (column C3 of the orbit table; equal to the number registered in the script).

Median x with a radius outside the ladder entered at its coded value (reported only): P = min(rho_geo, 1.41 / E_perp) -0.167; C1 (rho_S2) -0.058; comparator C2 (rho_geo without the cap) -0.170; PN = min(rho_geo, 5.12 x N3) -0.170; the smaller of both caps -0.167; rho_cov x 0.637 -0.068; rho_cov x 0.637 with the cap 1.41 / E_perp -0.109; rho_self -0.084; a L^b +1.108; rho_geo, dense cloud of 512 directions -0.171; P, dense cloud of 512 directions -0.168; rho_geo, every record one circuit -0.170; rho_geo, no fraction -0.298; C3 (one radius fixed from development data) +0.039.

Not supplied in the orbit table: NN.

#### Paired differences in the share of near pairs right (P minus the other; C0 refitted inside every resample)

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | -0.028 | [-0.058, +0.002] | [-0.060, +0.006] | 0.031 |
| P minus comparator C2 (rho_geo without the cap) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus C0 (one refitted radius) | -0.022 | [-0.062, +0.014] | [-0.075, +0.012] | 0.100 |
| P minus PN = min(rho_geo, 5.12 x N3) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus the smaller of both caps | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus rho_cov x 0.637 | +0.008 | [-0.020, +0.038] | [-0.024, +0.044] | 0.672 |
| P minus rho_cov x 0.637 with the cap 1.41 / E_perp | -0.008 | [-0.030, +0.016] | [-0.030, +0.016] | 0.217 |
| P minus rho_self | -0.040 | [-0.070, -0.008] | [-0.069, -0.012] | 0.005 |
| P minus a L^b | +0.315 | [+0.284, +0.345] | [+0.285, +0.344] | 1.000 |
| P minus rho_geo, dense cloud of 512 directions | -0.002 | [-0.006, +0.000] | [-0.006, +0.000] | 0.000 |
| P minus P, dense cloud of 512 directions | -0.002 | [-0.006, +0.000] | [-0.006, +0.000] | 0.000 |
| P minus rho_geo, every record one circuit | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus rho_geo, no fraction | +0.068 | [+0.032, +0.101] | [+0.018, +0.118] | 1.000 |
| P minus C3 (one radius fixed from development data) | -0.008 | [-0.050, +0.036] | [-0.062, +0.048] | 0.342 |

abs(median x) of P minus that of C1: +0.109 [+0.054, +0.154]; half width of P minus that of C1: +0.008 [-0.063, +0.081].

Cells: 16 cells in (X, q_in), 4 to 4 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 1.11; P_minus_C0: 1.14; median_x_P: 1.30; near_P: 0.89.

Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.683, 95 % point 0.712; share of shuffles at least as good as P: 0.0005.

#### The other candidates against the bars of the primary (reported; no verdict attaches)

| candidate | H1 |
|---|---|
| C1 (rho_S2) | 0.058 (would meet) |
| comparator C2 (rho_geo without the cap) | 0.170 (would meet) |
| PN = min(rho_geo, 5.12 x N3) | 0.170 (would meet) |
| the smaller of both caps | 0.167 (would meet) |
| rho_cov x 0.637 | 0.068 (would meet) |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.109 (would meet) |
| rho_self | 0.084 (would meet) |
| a L^b | 1.108 (would not meet) |
| rho_geo, dense cloud of 512 directions | 0.171 (would meet) |
| P, dense cloud of 512 directions | 0.168 (would meet) |
| rho_geo, every record one circuit | 0.170 (would meet) |
| rho_geo, no fraction | 0.298 (would not meet) |
| C3 (one radius fixed from development data) | 0.039 (would meet) |

#### Stratum: band of the nominal period ratio X (column `X_band`; defined before any neighbour run; reported, never deciding)

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| 1 to 1.5 | 12 | +0.166 [-0.094, +0.330] | 0.230 | 0.785 / 0.796 / 0.785 / 0.914 | median x +0.19; development orbits 9 |
| 1.5 to 2.5 | 15 | -0.075 [-0.124, +0.065] | 0.109 | 0.862 / 0.845 / 0.862 / 0.888 | median x -0.12; development orbits 11 |
| 2.5 to 4 | 11 | -0.170 [-0.241, +0.297] | 0.273 | 0.761 / 0.807 / 0.761 / 0.932 | median x -0.09; development orbits 15 |
| 4 to 8 | 26 | -0.235 [-0.255, -0.216] | 0.039 | 0.797 / 0.851 / 0.797 / 0.936 | median x -0.22; development orbits 18 |

#### Stratum: median level shift of the draws at the rung nearest P above 0.05 (column `large_displacement`; defined before any neighbour run; reported, never deciding)

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| yes | 32 | -0.235 [-0.248, -0.216] | 0.042 | 0.796 / 0.864 / 0.796 / 0.920 | median x -0.22; development orbits 26 |
| no | 32 | +0.037 [-0.092, +0.194] | 0.215 | 0.811 / 0.799 / 0.811 / 0.888 | median x +0.12; development orbits 27 |

Large displacements: 32 of the in-scope orbits are flagged (0.500); the registered qualification of the verdict sentence applies above 0.25: yes.

Median level shift of the draws at the rung nearest the measured radius (64 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.022 / 0.042 / 0.079 / 0.133; above 0.05: 27; above 0.1: 5 (0.078).

#### Orbit-level outcome (measured yes: at least half of the neighbours regular at the rung)

Reference distance 0.133 (rung 0.133): in-scope orbits measured yes / no: 35 / 29; negative controls measured yes / no: 0 / 1. 'Regular exactly when linearly stable': balanced accuracy 0.517.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.133 | 0.943 | 0.667 | 0.805 [0.711, 0.892] | 52 of 64 | 0.812 |
| P = min(rho_geo, 1.41 / E_perp) | 0.1 | 0.880 | 0.800 | 0.840 [0.721, 0.945] | 55 of 64 | 0.859 |
| P = min(rho_geo, 1.41 / E_perp) | 0.178 | 1.000 | 0.800 | 0.900 [0.833, 0.961] | 56 of 64 | 0.875 |
| C1 (rho_S2) | 0.133 | 0.886 | 0.833 | 0.860 [0.769, 0.938] | 55 of 64 | 0.859 |
| C1 (rho_S2) | 0.1 | 0.820 | 1.000 | 0.910 [0.854, 0.960] | 55 of 64 | 0.859 |
| C1 (rho_S2) | 0.178 | 0.960 | 0.950 | 0.955 [0.897, 1.000] | 61 of 64 | 0.953 |
| comparator C2 (rho_geo without the cap) | 0.133 | 0.943 | 0.667 | 0.805 [0.711, 0.892] | 52 of 64 | 0.812 |
| comparator C2 (rho_geo without the cap) | 0.1 | 0.880 | 0.800 | 0.840 [0.721, 0.945] | 55 of 64 | 0.859 |
| comparator C2 (rho_geo without the cap) | 0.178 | 1.000 | 0.800 | 0.900 [0.833, 0.961] | 56 of 64 | 0.875 |
| PN = min(rho_geo, 5.12 x N3) | 0.133 | 0.943 | 0.667 | 0.805 [0.711, 0.892] | 52 of 64 | 0.812 |
| PN = min(rho_geo, 5.12 x N3) | 0.1 | 0.880 | 0.800 | 0.840 [0.721, 0.945] | 55 of 64 | 0.859 |
| PN = min(rho_geo, 5.12 x N3) | 0.178 | 1.000 | 0.800 | 0.900 [0.833, 0.961] | 56 of 64 | 0.875 |
| the smaller of both caps | 0.133 | 0.943 | 0.667 | 0.805 [0.711, 0.892] | 52 of 64 | 0.812 |
| the smaller of both caps | 0.1 | 0.880 | 0.800 | 0.840 [0.721, 0.945] | 55 of 64 | 0.859 |
| the smaller of both caps | 0.178 | 1.000 | 0.800 | 0.900 [0.833, 0.961] | 56 of 64 | 0.875 |
| rho_cov x 0.637 | 0.133 | 0.943 | 0.833 | 0.888 [0.805, 0.956] | 57 of 64 | 0.891 |
| rho_cov x 0.637 | 0.1 | 0.880 | 0.933 | 0.907 [0.817, 0.971] | 57 of 64 | 0.891 |
| rho_cov x 0.637 | 0.178 | 1.000 | 0.875 | 0.938 [0.882, 0.987] | 59 of 64 | 0.922 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.133 | 0.943 | 0.833 | 0.888 [0.805, 0.956] | 57 of 64 | 0.891 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.1 | 0.880 | 0.933 | 0.907 [0.817, 0.971] | 57 of 64 | 0.891 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.178 | 1.000 | 0.875 | 0.938 [0.882, 0.987] | 59 of 64 | 0.922 |
| rho_self | 0.133 | 0.886 | 0.833 | 0.860 [0.769, 0.938] | 55 of 64 | 0.859 |
| rho_self | 0.1 | 0.840 | 0.867 | 0.853 [0.740, 0.944] | 54 of 64 | 0.844 |
| rho_self | 0.178 | 0.960 | 0.950 | 0.955 [0.897, 1.000] | 61 of 64 | 0.953 |
| a L^b | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 29 of 64 | 0.453 |
| a L^b | 0.1 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 14 of 64 | 0.219 |
| a L^b | 0.178 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 39 of 64 | 0.609 |
| rho_geo, dense cloud of 512 directions | 0.133 | 0.943 | 0.667 | 0.805 [0.711, 0.892] | 52 of 64 | 0.812 |
| rho_geo, dense cloud of 512 directions | 0.1 | 0.880 | 0.800 | 0.840 [0.721, 0.945] | 55 of 64 | 0.859 |
| rho_geo, dense cloud of 512 directions | 0.178 | 1.000 | 0.800 | 0.900 [0.833, 0.961] | 56 of 64 | 0.875 |
| P, dense cloud of 512 directions | 0.133 | 0.943 | 0.667 | 0.805 [0.711, 0.892] | 52 of 64 | 0.812 |
| P, dense cloud of 512 directions | 0.1 | 0.880 | 0.800 | 0.840 [0.721, 0.945] | 55 of 64 | 0.859 |
| P, dense cloud of 512 directions | 0.178 | 1.000 | 0.800 | 0.900 [0.833, 0.961] | 56 of 64 | 0.875 |
| rho_geo, every record one circuit | 0.133 | 0.943 | 0.667 | 0.805 [0.711, 0.892] | 52 of 64 | 0.812 |
| rho_geo, every record one circuit | 0.1 | 0.880 | 0.800 | 0.840 [0.721, 0.945] | 55 of 64 | 0.859 |
| rho_geo, every record one circuit | 0.178 | 1.000 | 0.800 | 0.900 [0.833, 0.961] | 56 of 64 | 0.875 |
| rho_geo, no fraction | 0.133 | 0.971 | 0.600 | 0.786 [0.694, 0.875] | 51 of 64 | 0.797 |
| rho_geo, no fraction | 0.1 | 0.920 | 0.800 | 0.860 [0.744, 0.962] | 57 of 64 | 0.891 |
| rho_geo, no fraction | 0.178 | 1.000 | 0.575 | 0.787 [0.709, 0.863] | 47 of 64 | 0.734 |
| C3 (one radius fixed from development data) | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 29 of 64 | 0.453 |
| C3 (one radius fixed from development data) | 0.1 | 1.000 | 0.067 | 0.533 [0.523, 0.556] | 50 of 64 | 0.781 |
| C3 (one radius fixed from development data) | 0.178 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 39 of 64 | 0.609 |
| C0 (one refitted radius) | 0.133 | 1.000 | 0.033 | 0.517 [0.513, 0.523] | 35 of 64 | 0.547 |
| C0 (one refitted radius) | 0.1 | 1.000 | 0.067 | 0.533 [0.523, 0.556] | 50 of 64 | 0.781 |
| C0 (one refitted radius) | 0.178 | 1.000 | 0.025 | 0.512 [0.510, 0.516] | 39 of 64 | 0.609 |

#### Every orbit weighted alike (reported; no bar)

The pooled share of near pairs right weights an orbit by its number of near pairs (6 to 8 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.803; C1 (rho_S2) 0.831; comparator C2 (rho_geo without the cap) 0.803; C0 (one refitted radius) 0.820; C3 (one radius fixed from development data) 0.806. P minus C0: -0.017 (pooled: -0.022).

#### Rules that know the period ratio X and the outcomes of the set (reported; no bar)

Power law log10 rho_50 = -1.157 +0.614 x log10 X, least squares on 64 in-scope orbits with a radius inside the ladder: share of near pairs right 0.916. One radius refitted in each band of X (4 groups): 0.920. P: 0.804. C0: 0.826. Both rules are fitted on the outcomes they are scored on.

#### Orbits listed apart (they stay in every deciding statistic)

| flag | orbits in the table | in scope and scored | negative controls | bars with those orbits left out (reported; no bar) |
|---|---|---|---|---|
| rho_geo found no limit; P is then the cap alone | 0 | 0 | 0 | - |
| more than 8 turning points of the shape curve among the phases behind E_perp | 0 | 0 | 0 | - |
| the stored twist was taken from a shifted starting point | 0 | 0 | 0 | - |
| the twist was computed in a second pass, after the label of the state used | 0 | 0 | 0 | - |
| the verdict computed after the freeze differs from the label stored by opening 1 (set A) | column `verdict_equals_stored` not in the table | - | - | - |
| the three calculations of K and m disagree (P abstains) | 0 | 0 | 0 | - |
| the candidate is named in a file under data/ that the exclusion search did not read (set C2) | column `named_under_data` not in the table | - | - | - |

Number of circuits K: the smallest state mismatch at a rejected K over the 64 in-scope orbits is 0.705 (threshold 1e-4).

#### Counts of stage 1

Candidates: 1200; walked: 65; by group: {'in_scope': 64, 'linearly_unstable': 1}. Linearly stable candidates examined: 64; of them out of scope: 0 (measured: 0). Predictions that failed on a candidate not found linearly unstable (counted with the in-scope orbits without a finite radius of P): 0.

#### Reported apart (no bar)

short horizon only: no measured orbit.

other out of scope linearly stable: no measured orbit.

Negative controls (linearly unstable orbits, predicted 'not regular' at every rung): 1 orbits, 22 (orbit, rung) pairs, 2 pairs with at least half of the neighbours regular; 1 orbits have such a rung. By rung: 1e-05: 0, 3.16e-05: 0, 0.0001: 0, 0.000316: 0, 0.001: 0, 0.00178: 0, 0.00316: 0, 0.00562: 0, 0.01: 0, 0.0178: 0, 0.0316: 1, 0.0422: 1, 0.0562: 0, 0.075: 0, 0.1: 0, 0.133: 0, 0.178: 0, 0.237: 0, 0.316: 0, 0.422: 0, 0.562: 0, 1: 0.

### B.6 Set U

*Paragraph of this report, not part of the frozen text:* Set U is uninformative. Everything below is printed as the frozen report prints it; no verdict attaches to any line. The column "met" of the table "Deciding bars" and the words "would meet" and "would not meet" are the frozen script's comparison of one number with one bar value; they are not a reading of the set, and this report draws none (`LOGBOOK.md` entry 22).

#### Counts

| item | number |
|---|---|
| orbits in table | 80 |
| linearly stable | 64 |
| linearly unstable | 16 |
| undecided | 0 |
| in scope | 64 |
| short horizon only | 0 |
| other out of scope linearly stable | 0 |
| out of scope linearly stable not measured | 0 |
| technical failures in scope | 0 |
| in scope scored | 64 |
| negative controls scored | 16 |
| in scope radius below ladder | 0 |
| in scope radius inside ladder | 64 |
| in scope radius above ladder | 0 |
| near pairs in scope | 496 |
| cap binds in scope | 0 |
| abstentions PE | 0 |
| infinite PE | 0 |
| abstentions rho S2 | 0 |
| abstentions rho geo | 0 |
| in scope with km agree equal to 0 | 0 |
| in scope with P abstains equal to 1 | 0 |

Neighbours of in-scope orbits: 51200; of these with a technical label (unreliable, step limit, failed; counted as not regular): 49.

Rungs: 1e-05, 3.16e-05, 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00422, 0.00562, 0.0075, 0.01, 0.0133, 0.0178, 0.0237, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562.

rho_50 read here from the share table against the column of the orbit table: largest relative difference 0.00e+00, codes that differ 0.

#### Is the set informative?

**No: for 11 of 64 in-scope orbits the share at the top rung (0.562) is above 0.1, more than 0.10 of the orbits.** Share of in-scope radii outside the ladder 0.000; share of in-scope orbits with a technical failure 0.000.

Top rung 0.562: 11 in-scope orbits with a share above 0.1 (0.172 of them).

Second measurement at 8000 periods (rungs around the fall, same neighbours): 12 in-scope orbits with a long curve, 12 with both radii inside those rungs; median change of log10 rho_50 -0.022, largest in size 0.110. Passed.

#### Deciding bars

| bar | role | statistic | bar value | observed | met |
|---|---|---|---|---|---|
| U1 | level | abs(median x) of P at most 0.30 | <= 0.3 | 0.184 | yes |
| U2 | second | share of near pairs right of P minus that of one refitted radius at least +0.03 | >= 0.03 | +0.016 | no |

Spread of the measured radii of the in-scope orbits (16 % to 84 % range of log10 rho_50): 1.02 decades.

**Verdict of the set: uninformative.** Set U is uninformative (for 11 of 64 in-scope orbits the share at the top rung (0.562) is above 0.1, more than 0.10 of the orbits); no statement about the family not seen in development is made.

#### Candidates on the in-scope orbits (only P carries bars)

| candidate | share of near pairs right [orbits] [cells] | near pairs right | median x [orbits] [cells] | half width of x | orbits in x | within a factor 2 | rank correlation (all / inside) | all-pairs balanced accuracy (in scope / with negative controls) | abstentions |
|---|---|---|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.746 [0.706, 0.785] [0.682, 0.806] | 370 of 496 | +0.184 [+0.108, +0.231] [+0.035, +0.327] | 0.266 | 64 | 41 | 0.70 / 0.70 | 0.931 / 0.940 | 0 |
| C1 (rho_S2) | 0.802 [0.760, 0.843] [0.751, 0.855] | 398 of 496 | +0.061 [-0.006, +0.158] [-0.027, +0.202] | 0.219 | 64 | 52 | 0.70 / 0.70 | 0.935 / 0.951 | 0 |
| comparator C2 (rho_geo without the cap) | 0.746 [0.706, 0.785] [0.682, 0.806] | 370 of 496 | +0.184 [+0.108, +0.231] [+0.035, +0.327] | 0.266 | 64 | 41 | 0.70 / 0.70 | 0.931 / 0.940 | 0 |
| PN = min(rho_geo, 5.12 x N3) | 0.746 [0.706, 0.785] [0.682, 0.806] | 370 of 496 | +0.184 [+0.108, +0.231] [+0.035, +0.327] | 0.266 | 64 | 41 | 0.70 / 0.70 | 0.931 / 0.940 | 0 |
| the smaller of both caps | 0.746 [0.706, 0.785] [0.682, 0.806] | 370 of 496 | +0.184 [+0.108, +0.231] [+0.035, +0.327] | 0.266 | 64 | 41 | 0.70 / 0.70 | 0.931 / 0.940 | 0 |
| rho_cov x 0.637 | 0.806 [0.766, 0.846] [0.751, 0.857] | 400 of 496 | +0.121 [+0.068, +0.197] [+0.049, +0.260] | 0.198 | 64 | 48 | 0.75 / 0.75 | 0.948 / 0.953 | 0 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.806 [0.766, 0.846] [0.751, 0.857] | 400 of 496 | +0.121 [+0.068, +0.197] [+0.049, +0.260] | 0.198 | 64 | 48 | 0.75 / 0.75 | 0.948 / 0.953 | 0 |
| rho_self | 0.804 [0.764, 0.843] [0.755, 0.855] | 399 of 496 | +0.061 [-0.011, +0.135] [-0.063, +0.202] | 0.216 | 64 | 53 | 0.70 / 0.70 | 0.935 / 0.951 | 0 |
| a L^b | 0.530 [0.503, 0.561] [0.494, 0.575] | 263 of 496 | +1.162 [+0.964, +1.309] [+0.837, +1.359] | 0.459 | 64 | 8 | -0.09 / -0.09 | 0.761 / 0.762 | 0 |
| rho_geo, dense cloud of 512 directions | 0.748 [0.708, 0.786] [0.684, 0.808] | 371 of 496 | +0.178 [+0.097, +0.230] [+0.036, +0.319] | 0.263 | 64 | 42 | 0.71 / 0.71 | 0.931 / 0.940 | 0 |
| P, dense cloud of 512 directions | 0.748 [0.708, 0.786] [0.684, 0.808] | 371 of 496 | +0.178 [+0.097, +0.230] [+0.036, +0.319] | 0.263 | 64 | 42 | 0.71 / 0.71 | 0.931 / 0.940 | 0 |
| rho_geo, every record one circuit | 0.746 [0.706, 0.785] [0.682, 0.806] | 370 of 496 | +0.184 [+0.108, +0.231] [+0.035, +0.327] | 0.266 | 64 | 41 | 0.70 / 0.70 | 0.931 / 0.940 | 0 |
| rho_geo, no fraction | 0.817 [0.780, 0.851] [0.772, 0.861] | 405 of 496 | -0.071 [-0.119, +0.009] [-0.145, +0.072] | 0.198 | 64 | 55 | 0.73 / 0.73 | 0.923 / 0.951 | 0 |
| C3 (one radius fixed from development data) | 0.552 [0.520, 0.589] [0.502, 0.611] | 274 of 496 | +0.889 [+0.673, +1.009] [+0.496, +1.047] | 0.509 | 64 | 10 | - / - | 0.809 / 0.820 | 0 |
| C0 (one refitted radius) | 0.730 [0.684, 0.778] [0.659, 0.815] | 362 of 496 | -0.120 [-0.330, -0.008] [-0.456, +0.030] | 0.509 | 64 | - | - / - | 0.794 / 0.883 | 0 |

Radius of C0 (the cut with the most near pairs right): 0.154. Radius of C3: 0.01506 (column C3 of the orbit table; equal to the number registered in the script).

Median x with a radius outside the ladder entered at its coded value (reported only): P = min(rho_geo, 1.41 / E_perp) +0.184; C1 (rho_S2) +0.061; comparator C2 (rho_geo without the cap) +0.184; PN = min(rho_geo, 5.12 x N3) +0.184; the smaller of both caps +0.184; rho_cov x 0.637 +0.121; rho_cov x 0.637 with the cap 1.41 / E_perp +0.121; rho_self +0.061; a L^b +1.162; rho_geo, dense cloud of 512 directions +0.178; P, dense cloud of 512 directions +0.178; rho_geo, every record one circuit +0.184; rho_geo, no fraction -0.071; C3 (one radius fixed from development data) +0.889.

Not supplied in the orbit table: NN.

#### Paired differences in the share of near pairs right (P minus the other; C0 refitted inside every resample)

| comparison | difference | 95 % interval, orbits resampled | 95 % interval, cells of neighbouring parameters resampled | share of orbit resamples above 0 |
|---|---|---|---|---|
| P minus C1 (rho_S2) | -0.056 | [-0.099, -0.012] | [-0.127, +0.016] | 0.005 |
| P minus comparator C2 (rho_geo without the cap) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus C0 (one refitted radius) | +0.016 | [-0.055, +0.084] | [-0.114, +0.122] | 0.652 |
| P minus PN = min(rho_geo, 5.12 x N3) | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus the smaller of both caps | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus rho_cov x 0.637 | -0.060 | [-0.088, -0.030] | [-0.097, -0.020] | 0.000 |
| P minus rho_cov x 0.637 with the cap 1.41 / E_perp | -0.060 | [-0.088, -0.030] | [-0.097, -0.020] | 0.000 |
| P minus rho_self | -0.058 | [-0.100, -0.016] | [-0.127, +0.014] | 0.003 |
| P minus a L^b | +0.216 | [+0.175, +0.256] | [+0.160, +0.273] | 1.000 |
| P minus rho_geo, dense cloud of 512 directions | -0.002 | [-0.006, +0.000] | [-0.006, +0.000] | 0.000 |
| P minus P, dense cloud of 512 directions | -0.002 | [-0.006, +0.000] | [-0.006, +0.000] | 0.000 |
| P minus rho_geo, every record one circuit | +0.000 | [+0.000, +0.000] | [+0.000, +0.000] | 0.000 |
| P minus rho_geo, no fraction | -0.071 | [-0.124, -0.018] | [-0.161, +0.018] | 0.004 |
| P minus C3 (one radius fixed from development data) | +0.194 | [+0.151, +0.237] | [+0.135, +0.254] | 1.000 |

abs(median x) of P minus that of C1: +0.123 [+0.053, +0.165]; half width of P minus that of C1: +0.047 [-0.020, +0.083].

Cells: 16 cells in (X, q_in), 4 to 4 orbits each. Width of the interval with cells resampled over the width with orbits resampled: P_minus_rho_S2: 1.65; P_minus_C0: 1.71; median_x_P: 2.36; near_P: 1.58.

Predictions of P shuffled among the in-scope orbits (2000 shuffles): mean share of near pairs right 0.631, 95 % point 0.655; share of shuffles at least as good as P: 0.0005.

#### The other candidates against the bars of the primary (reported; no verdict attaches)

*Paragraph of this report, not part of the frozen text:* set U is uninformative. The words "would meet" and "would not meet" in the table below are the frozen script's comparison of one number with one bar value. They are not a reading of the set, no verdict attaches to any cell, and this report draws no conclusion from them (`LOGBOOK.md` entry 22).

| candidate | U1 | U2 |
|---|---|---|
| C1 (rho_S2) | 0.061 (would meet) | 0.073 (would meet) |
| comparator C2 (rho_geo without the cap) | 0.184 (would meet) | 0.016 (would not meet) |
| PN = min(rho_geo, 5.12 x N3) | 0.184 (would meet) | 0.016 (would not meet) |
| the smaller of both caps | 0.184 (would meet) | 0.016 (would not meet) |
| rho_cov x 0.637 | 0.121 (would meet) | 0.077 (would meet) |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.121 (would meet) | 0.077 (would meet) |
| rho_self | 0.061 (would meet) | 0.075 (would meet) |
| a L^b | 1.162 (would not meet) | -0.200 (would not meet) |
| rho_geo, dense cloud of 512 directions | 0.178 (would meet) | 0.018 (would not meet) |
| P, dense cloud of 512 directions | 0.178 (would meet) | 0.018 (would not meet) |
| rho_geo, every record one circuit | 0.184 (would meet) | 0.016 (would not meet) |
| rho_geo, no fraction | 0.071 (would meet) | 0.087 (would meet) |
| C3 (one radius fixed from development data) | 0.889 (would not meet) | -0.177 (would not meet) |

#### Stratum: band of the nominal period ratio X (column `X_band`; defined before any neighbour run; reported, never deciding)

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| 3 to 4 | 14 | -0.114 [-0.153, +0.131] | 0.200 | 0.819 / 0.724 / 0.819 / 0.752 | median x +0.02; development orbits 10 |
| 4 to 5.5 | 16 | -0.042 [-0.109, +0.076] | 0.128 | 0.852 / 0.773 / 0.852 / 0.875 | median x -0.25; development orbits 5 |
| 5.5 to 7 | 12 | +0.182 [+0.145, +0.220] | 0.050 | 0.812 / 0.969 / 0.812 / 0.938 | median x -0.21; development orbits 12 |
| 7 to 9 | 22 | +0.386 [+0.344, +0.424] | 0.090 | 0.581 / 0.778 / 0.581 / 0.922 | median x -0.26; development orbits 1 |

#### Stratum: median level shift of the draws at the rung nearest P above 0.05 (column `large_displacement`; defined before any neighbour run; reported, never deciding)

| level | in-scope orbits | median x of P [95 % interval] | half width | share of near pairs right: P / C1 / comparator C2 / one radius refitted inside the stratum | expected in advance |
|---|---|---|---|---|---|
| yes | 43 | +0.231 [+0.182, +0.344] | 0.210 | 0.713 / 0.839 / 0.713 / 0.824 | median x -0.22; development orbits 26 |
| no | 21 | -0.035 [-0.119, +0.127] | 0.184 | 0.814 / 0.727 / 0.814 / 0.702 | median x +0.12; development orbits 27 |

Large displacements: 43 of the in-scope orbits are flagged (0.672); the registered qualification of the verdict sentence applies above 0.25: yes.

Median level shift of the draws at the rung nearest the measured radius (64 in-scope orbits; reported only): 16 % / 50 % / 84 % / largest = 0.017 / 0.100 / 0.178 / 0.492; above 0.05: 44; above 0.1: 32 (0.500).

#### Orbit-level outcome (measured yes: at least half of the neighbours regular at the rung)

Reference distance 0.133 (rung 0.133; chosen from the outcomes as the rung nearest the median measured radius, so this reading is descriptive): in-scope orbits measured yes / no: 28 / 36; negative controls measured yes / no: 0 / 16. 'Regular exactly when linearly stable': balanced accuracy 0.654.

| candidate | distance | sensitivity | specificity | balanced accuracy [orbits resampled] | in scope only: orbits right | share right |
|---|---|---|---|---|---|---|
| P = min(rho_geo, 1.41 / E_perp) | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |
| C1 (rho_S2) | 0.133 | 0.607 | 0.865 | 0.736 [0.630, 0.838] | 46 of 64 | 0.719 |
| comparator C2 (rho_geo without the cap) | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |
| PN = min(rho_geo, 5.12 x N3) | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |
| the smaller of both caps | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |
| rho_cov x 0.637 | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |
| rho_cov x 0.637 with the cap 1.41 / E_perp | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |
| rho_self | 0.133 | 0.607 | 0.865 | 0.736 [0.630, 0.838] | 46 of 64 | 0.719 |
| a L^b | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |
| rho_geo, dense cloud of 512 directions | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |
| P, dense cloud of 512 directions | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |
| rho_geo, every record one circuit | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |
| rho_geo, no fraction | 0.133 | 1.000 | 0.788 | 0.894 [0.840, 0.946] | 53 of 64 | 0.828 |
| C3 (one radius fixed from development data) | 0.133 | 0.000 | 1.000 | 0.500 [0.500, 0.500] | 36 of 64 | 0.562 |
| C0 (one refitted radius) | 0.133 | 1.000 | 0.308 | 0.654 [0.633, 0.682] | 36 of 64 | 0.562 |

#### Every orbit weighted alike (reported; no bar)

The pooled share of near pairs right weights an orbit by its number of near pairs (5 to 8 per in-scope orbit here). With every orbit weighted alike: P = min(rho_geo, 1.41 / E_perp) 0.742; C1 (rho_S2) 0.798; comparator C2 (rho_geo without the cap) 0.742; C0 (one refitted radius) 0.724; C3 (one radius fixed from development data) 0.549. P minus C0: +0.018 (pooled: +0.016).

#### Rules that know the period ratio X and the outcomes of the set (reported; no bar)

Power law log10 rho_50 = -3.692 +3.409 x log10 X, least squares on 64 in-scope orbits with a radius inside the ladder: share of near pairs right 0.851. One radius refitted in each band of X (4 groups): 0.877. P: 0.746. C0: 0.730. Both rules are fitted on the outcomes they are scored on.

#### Orbits listed apart (they stay in every deciding statistic)

| flag | orbits in the table | in scope and scored | negative controls | bars with those orbits left out (reported; no bar) |
|---|---|---|---|---|
| rho_geo found no limit; P is then the cap alone | 0 | 0 | 0 | - |
| more than 8 turning points of the shape curve among the phases behind E_perp | 0 | 0 | 0 | - |
| the stored twist was taken from a shifted starting point | 0 | 0 | 0 | - |
| the twist was computed in a second pass, after the label of the state used | 0 | 0 | 0 | - |
| the verdict computed after the freeze differs from the label stored by opening 1 (set A) | column `verdict_equals_stored` not in the table | - | - | - |
| the three calculations of K and m disagree (P abstains) | 0 | 0 | 0 | - |
| the candidate is named in a file under data/ that the exclusion search did not read (set C2) | column `named_under_data` not in the table | - | - | - |

Number of circuits K: the smallest state mismatch at a rejected K over the 64 in-scope orbits is 0.382 (threshold 1e-4).

#### Counts of stage 1

Candidates: 600; walked: 176; by group: {'in_scope': 159, 'linearly_unstable': 16, 'out_of_scope_other': 1}. Linearly stable candidates examined: 160; of them out of scope: 1 (measured: 0). Predictions that failed on a candidate not found linearly unstable (counted with the in-scope orbits without a finite radius of P): 0.

#### Reported apart (no bar)

short horizon only: no measured orbit.

other out of scope linearly stable: no measured orbit.

Negative controls (linearly unstable orbits, predicted 'not regular' at every rung): 16 orbits, 400 (orbit, rung) pairs, 0 pairs with at least half of the neighbours regular; 0 orbits have such a rung. By rung: 1e-05: 0, 3.16e-05: 0, 0.0001: 0, 0.000316: 0, 0.001: 0, 0.00178: 0, 0.00316: 0, 0.00422: 0, 0.00562: 0, 0.0075: 0, 0.01: 0, 0.0133: 0, 0.0178: 0, 0.0237: 0, 0.0316: 0, 0.0422: 0, 0.0562: 0, 0.075: 0, 0.1: 0, 0.133: 0, 0.178: 0, 0.237: 0, 0.316: 0, 0.422: 0, 0.562: 0.
