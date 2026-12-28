# Round 4: the merged design of the test

*Written 27 December 2026, about 10:30 GMT, by an AI research agent (task label `merged-design`) for the coordinator of the campaign `investigations/rf-influence-v1`. Status: DEVELOPMENT PHASE of round 4, the fourth and last iteration round. Nothing here is frozen and nothing here is a test result. It merges the design "transfer first" with named elements of the design "best rule", as `LOGBOOK.md` entry 25 decides. Not reviewed by a mathematician or a statistician. No claim of novelty or originality is made: no independent human literature review has been made. Statements from memory of the scientific literature are marked "from memory, not checked against a source". Paths are relative to the campaign folder. Units: G = 1.*

*Corrected 27 December 2026, about 12:15 GMT, by the agent `prepilot-lock`, where this text and the final files of the agents `generators` and `rule-library` differed, and where a script could not have applied a rule without judgement. Every correction carries a tag `PL-n` and is listed in section 10.3 with its reason. The text as it stood before the corrections has the SHA-256 `4d6cfb9b315450ad20338decb23249ddbfd449850de09e86815eab5b6e81b8b6`.*

**Source tags.** `E25-n`: decision n of entry 25. `TF x`, `BR x`: section x of `results/130_round4_design/design-transfer-first/DESIGN.md` and `design-best-rule/DESIGN.md`. `JS-n`, `JO-n`: point n of the list of changes that must be made in `judge-sceptic/JUDGEMENT.md` (section 7) and `judge-owner/JUDGEMENT.md` (section 8). `SF`, `SR`, `SH`: the scout reports `families/`, `rule/`, `horizon/REPORT.md`. `P3 x`: section x of `PROTOCOL_ROUND3.md`. `MD-n`: a decision of the writer of this text (section 10.2), which the coordinator may overrule before the pre-pilot lock. `PL-n`: a correction or a clarification by the agent `prepilot-lock` (section 10.3), which the coordinator may overrule before the checksum of the lock is entered in `LOGBOOK.md`.

## Terms

Those of P3 2 and TF "Terms". Reminders:

- **Repeating orbit; family; labels.** A planar motion of three point masses that returns to its starting state after the period T, up to a rotation; a set of such orbits that depends smoothly on parameters; those parameters.
- **Neighbour; rho; rung; ladder; share.** A motion started displaced from the orbit by the scale-free distance rho (1 is roughly the orbit's size); one measured distance; the list of rungs; the number of regular neighbours of a rung divided by 32.
- **Regular over N periods (label v2, P3 5.2).** The neighbour reaches N periods (the horizon) without close approach, escape or step limit, keeps its energy, has a chaos indicator (MEGNO) of at most 3, and strays at most 3 times as far from the orbit as its linearised motion does.
- **Linearly stable; linearly unstable.** No small displacement in the plane grows exponentially, to lowest order; or one does, by its multiplier per period.
- **Sign-definite line.** A resonance line k_1 omega_1 + k_2 omega_2 = n between the two stability angles of a linearly stable orbit, of order |k_1| + |k_2|, with both k different from 0 and sigma_1 k_1 sigma_2 k_2 < 0 (sigma: the Krein signs of the two modes).
- **rho_50; censored; x; near pair; right.** The measured radius: the lowest distance at which the share falls through 1/2; censored when outside the ladder. x = log10(rho_50 / predicted radius), in dex. A near pair is an (orbit, rung) pair with the rung within half a decade of rho_50; a rule is right on it when "rung at most the predicted radius" and "share at least 1/2" are both true or both false.
- **Not seen; blind; pilot.** A family for which no neighbour run of a test orbit, no candidate radius and no comparison of a prediction with an outcome exists before the freeze. Computed without any candidate radius. A blind measurement of neighbours before the freeze on orbits of no test list.
- **Freeze; seal; bar; deciding orbits; hindsight.** The writing of the manifest (the files of the test with their checksums). The checksum that fixes the predictions of a set before any neighbour is run. A threshold fixed before the test. The selected in-scope orbits of a set (N2: those not hierarchical). Read off outcomes known when the number or form was chosen.

## 1. Claim, forms, scope, label, horizon

### 1.1 The claim (TF 1.1)

> On in-scope orbits of families that played no part in building it, the rule 'at least half of a cloud of neighbours at distance rho from a repeating planar three-body orbit is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P', with P computed from the one orbit by a text that names no basis, gives a radius of the right size at the median (bar T1), orders the orbits better than one radius for the whole set (bar T2), and is right on more near pairs than a fit of the family's own measured radii on its labels (bar T3). For a linearly unstable orbit it says "not regular at every distance" (bar W).

It is read once per set and per form. Each set has its own sentence. No count of sets is printed.

### 1.2 The two registered forms (E25-2; SR 5)

Defined by `experiments/132_round4_rule/RULE_TEXT_ROUND4.md` (agent `rule-library`), which is authoritative; its checksum and the library's go into the pre-pilot lock.

| | Form R (printed first) | Form V |
|---|---|---|
| Radius | min(rho_geo, 1.41 / E_perp) | min(rho_res, 1.41 / E_perp) |
| Resonance lines | every line of order at most 4 of the primitive orbit | the same, sign-definite lines left out |
| Fraction of the way to a line | 0.25 (orders 1, 2); 0.5 (order 3); 1 (order 4) | 0.25 for every order |
| Cap constant; share of a level | 1.41; 1/2 | 1.41; 1/2 |
| Names in the designs | P4 (TF); P3\* (BR, SR) | PU |
| Standing | every constant of round 3; the only form fixed before set U was measured | two changes chosen in hindsight with all development families in view; sign rule found on set U; no prospective result yet |

- **Cloud of the prediction, for both (SR 5):** 2,048 phases; 1,024 directions per phase; seed 1; no basis is named. A second cloud, seed 2, serves the tolerance rule (4.8).
- **Nothing is tuned for round 4** (what the constants were tuned on: P3 3.9, SR 4).
- **Each form is sealed, read against the same bars, and gets its own verdict word.**
- **Which form the campaign names at the end, fixed now (E25-2):** if exactly one form reaches the mark for transfer (4.9), that form; if both, form V (it also repairs the development misfit on set U and has a stated reason); if neither, none.
- **Round 3 and form R (PL-12):** on the 512 in-scope orbits of round 3 no set statistic of form R differs from that of the registered P by more than 0.010 (median x; 0.002 in the half width, 0.008 in the share of near pairs right), though single radii differ by up to 23.7 % (`results/132_round4_rule/continuity_tables.md`). This is hindsight; the protocol quotes that table.

### 1.3 Rule, scope, label, horizon

- **Rule (P3 3.5).** "Regular at distance rho over 2,000 periods" when the orbit is linearly stable, in scope, and rho is at most the radius of the form. A linearly unstable orbit gets "not regular" at every rho. For a linearly stable orbit out of scope the rule makes no statement.
- **Scope (P3 4, unchanged):** (1) linearly stable by the frozen labeller A; (2) twist status "ok"; (3) not exactly on a resonance line of order 4 or less; (4) both stability angles at least 0.003 from 0 and from 1/2; (5) at least 20 turns of the slower rhythm in 2,000 periods. **Closure (PL-1):** a candidate is used only if the record that its generator built closes to 1e-12 (closure error over the full period, as stored in the list file); a candidate above that bound is "not closed": it is counted, is not handed to the frozen preparation, and is never labelled, predicted or measured. TF 2.3 and BR 3.3 both said "after the frozen preparation", whose own refinement repaired 2 of 6 such records in the scout's probe; the lists, the counts behind their lengths, the pilot selection and the scout's yields were all formed on the closure of the generated record. The text here follows the files as built. **This is the one correction that can change which orbits are pilot orbits and test orbits of N1, and it waits for the coordinator's decision (10.3).**
- **Label (E25-6):** label v2 as frozen, for every set. The protocol text is corrected in the two places where protocol 3 and the frozen code differed without a change of a number (`LOGBOOK.md` entry 22, point 3).
- **Horizon and measurement:** 2,000 periods; 32 neighbours per rung; frozen sampler and run settings (P3 5.1); rho_50 by P3 5.4. Limit to state: 2,000 periods are about 2,000 revolutions in N2 and 66,000 to 132,000 in N1.

## 2. The sets

### 2.1 Common rules (TF 3.0; E25-3, E25-8)

- **Streams:** `numpy.random.default_rng([20270104, k])`, k = 11 (N1), 12 (N2), 13 (N3), 14 (K), 15 (U4, as `generators` chose); pilots k = 21, 22, 23. No two lists share masses.
- **Generators and lists:** agent `generators` (`experiments/131_round4_families/`, `results/131_round4_families/`). Its files are authoritative for list lengths, which it may lengthen from the same stream.
- **Computed on a test candidate before the freeze, and nothing else (blind rule; E25-8; PL-3):** the orbit with its period, closure error, turning numbers and pair distances; for a closed candidate the verdict of the frozen labeller A with its margin, the stability angles and Krein signs, the largest multiplier modulus, the twist status with its error estimates (the twist matrix is formed inside the frozen function and discarded there), K and m of the primitive orbit, the scope flags at 2,000 periods, the integration steps per period; for N2 the hierarchy flag with the quantities it is formed from. These rows are stored per candidate (`results/131_round4_families/labels/`). **The selection is therefore blind neither in its length nor in its membership:** the stored labels fix which candidates each walk takes, and anyone who reads them knows the test orbits before the freeze. The protocol says so (JO-9; `results/131_round4_families/SELECTION_NOT_BLIND.md`), and the label files count among what was seen of each test family.
- **Exclusions (PL-2),** each to a relative 1e-9. No candidate of any list has the three masses of one of the 259 orbits of `results/130_round4_design/families/all_orbits_with_stability_computed.csv` (a comparison of the masses alone, which excludes more than a comparison of all parameters). No two of the eight lists (five test lists, three pilot lists) share a mass triple, and N1, N2 and N3 share no single light mass. For K: no candidate has the (beta, q, e) of one of the 480 candidates of the round-3 list of set L, its 8 pilot orbits, the 227 development entries or the 912 grid points; the stand-in draws of experiment 132 were compared as well (136 draws, none equal, nearest at 0.020 in the unit box of the region). Not compared with K: the benchmark Lagrange records under `data/` and the circular Lagrange orbit of experiment 050 (K has e of at least 0.10). For U4: no candidate has the (q_in, q_out, X) of one of the 600 candidates of the round-3 list of set U, its 6 pilot orbits or the 684 grid and edge points. No candidate had to be removed.
- **Stage 1 after the freeze** puts every walked candidate in one group from the orbit alone: in scope; short horizon; linearly stable and out of scope otherwise; linearly unstable; undecided; not closed; not built; preparation failed; prediction failed. "Not closed" and "not built" are the states of the stored list file (PL-1). The pipeline serves the stored lists by their checksums and builds no record again.
- **Selection:** a walk in draw order with quotas (P3 6.1). An orbit is taken into a group that has a quota while that group is not full; the walk stops at the earliest candidate at which every quota that is waited for is full; a group with a search limit L is waited for only among the earliest L candidates, and its orbits met before the walk stops are still taken. No filter on labels. Every set is run through every stage whatever the others gave.

### 2.2 The five sets

| | N1 | N2 | N3 | K | U4 |
|---|---|---|---|---|---|
| Family | co-orbital horseshoe orbits | co-orbital orbits of the quasi-satellite type | planetary-type prograde resonant orbits 2:1, 3:1, 3:2 | elliptic Lagrange solutions | prograde hierarchical orbits (`hpro114`) |
| Status (E25-3) | not seen; strongest claim | not seen; partial claim | **extrapolation within the construction of set U** | seen; control | seen; control for bar C |
| Region | mu_in, mu_out log-uniform in [3e-5, 3e-4]; c uniform in [0.15, 0.60] | m_in, m_out log-uniform in [0.005, 0.05]; abs(eps_in) uniform in [0.25, 0.60], sign at random | light masses log-uniform in [0.003, 0.03] (2:1, 3:1) or [0.001, 0.006] (3:2); abs(eps_in) uniform in [0.02, 0.45]; three signs at random; draw i has resonance i modulo 3 | that of set L (P3 6.5): beta in [0.08, 1.25], log10 q in [-1.5, 0], e in [0.10, 0.60] | that of set U (P3 6.7): q_in in [0.20, 0.60], q_out in [0.20, 0.80], X log-uniform in [3, 9] |
| Candidates listed | 320 | 400 | 1,500 | 300 | 200 |
| Deciding quota | 64 in scope | 64 in scope, not hierarchical | 64 in scope | 32 in scope | 32 in scope |
| Linearly unstable: quota; search limit | 8; 320 | 8; 400 | 16; 100 | 8; 40 | 8; 160 |
| Also measured | | up to 16 in scope and hierarchical: taken when met before the walk stops, never waited for (PL-4) | | | |
| Ladder | rule of 3.4 | rule of 3.4 | rule of 3.4 | set L: 17 rungs, 1e-5 to 0.1 | set U from 1e-4: 23 rungs to 0.562 |

- **Sources:** N1 to N3 TF 3.1 to 3.3; K TF 4.6; U4 BR 3.2. **Yields,** share of draws in scope: from the blind probes (SF 1) N1 0.44, N2 0.375 (in scope and not hierarchical), N3 0.11; counted by `generators` on the lists as built (`results/131_round4_families/COUNTS.md`) K 55 of 300, U4 182 of 200. `generators` checked from counted scope flags that each list holds at least 1.5 times its quota of deciding orbits and at least 12 linearly unstable orbits; no test list was lengthened. **Counted on the lists as built (PL-4;** labels and scope flags only; checked again by `prepilot-lock`**):** deciding orbits in the list N1 114, N2 162, N3 327, K 55, U4 182; linearly unstable N1 19, N2 22, N3 703, K 245, U4 18; the walk stops at candidate 160 (N1), 199 (N2), 311 (N3), 195 (K) and 102 (U4), if stage 1 after the freeze gives the labels stored now; 12 hierarchical in-scope orbits of N2 are met before its walk stops.
- **Linearly unstable quotas (JS-2; MD-3).** Bar W needs 8 per set. Probe rates: N1 4 of 32 draws, N2 2 of 40, N3 21 of 44. At the lower end of the probe interval the quota is reached with probability above 0.98 in N1 and 0.20 in N2. **The count of E25-8 has settled it (PL-4):** every list holds its quota of linearly unstable orbits inside its search limit (the eighth at candidate 160 in N1, 199 in N2, 10 in K, 102 in U4; the sixteenth at candidate 26 in N3). **In N2 every one of the 22 linearly unstable candidates is a hierarchical member** (h from 1.17 to 3.61, with a light pair that revolves), and all 275 closed candidates that are not hierarchical are linearly stable. Hierarchical members enter no verdict (E25-3), so bar W counts only linearly unstable orbits that are not hierarchical: on N2 it is "not testable", and this is known before the pilots. The eight linearly unstable orbits of N2 are still measured and their counts are printed apart, with no verdict. W is testable on N1, N3, K and U4 unless runs fail. Among the earliest linearly unstable orbits N1 has one with a multiplier of 1.003 and N3 one of 1.030 (the limit of 4.5).

### 2.3 Status clauses (fixed text in every sentence of the set) and objections

The full objections of TF 3.1 to 3.3 go into the protocol's limits.

- **N1.** *Clause:* "co-orbital horseshoe orbits of one heavy and two light bodies in the 1:1 resonance, a family that is not a branch or a slice of a construction measured before, as far as the campaign could establish without a literature review; like the Lagrange family it has two light bodies sharing one orbit around a heavy body; the family passed a gate on pilot outcomes that concern the label and the numerics". *Objections:* from memory, not checked against a source, Lagrange, tadpole and horseshoe motion are parts of one 1:1 resonance, and the cap constant was tuned on the Lagrange family; only members that close to 1e-12 enter.
- **N2.** *Clause:* "co-orbital orbits of the quasi-satellite type of one heavy and two light bodies in the 1:1 resonance; members in which the two light bodies stay nearer to each other than the heavy body is to their centre of mass were left out of the deciding orbits by a geometric rule fixed in advance, because the design counted that end of the family with the construction of set H at other masses; in a part of the members left out the two light bodies swing about each other and do not revolve" (reworded, PL-5: of the 22 in-scope hierarchical candidates of the test list, 14 have a light pair that only swings). *Objections:* the cut is a threshold on a smooth family; the slower stability angle follows abs(eps_in); many members lie near the scope limit of 20 turns; N1 and N2 are two configurations of one resonance.
- **N3.** *Clause:* "resonant orbits of one heavy and two light bodies; an extrapolation within the construction of set U: for two of its three resonances the recipe is, as far as the campaign knows without a literature review, the recipe of set U at much smaller masses and smaller period ratios; set U took no part in fixing form R; the sign rule of form V was found on set U; the outcomes of set U were known when this test was designed". N3 has its own bars and sentence for both forms; it is never called a family that played no part and enters no pattern of 4.9.
- **K.** *Clause:* "elliptic Lagrange solutions, a seen family on which the cap constant was tuned; a control of the pipeline, not a statement about transfer".
- **U4.** *Clause:* "fresh orbits of the prograde hierarchical family, development data since round 3 and the family on which the sign rule of form V was found; an in-family reading of the change of form, not a statement about transfer".
- **All sets (TF 3.6).** One body holds at least 0.9 of the mass; one solver, one pipeline, one kind of agent; regions chosen with linear stability data in view. A result reaches systems of one heavy and two light bodies and no further.

**The N2 rule for hierarchical members (E25-3; JS-5).** Defined and implemented by `generators` in `experiments/131_round4_families/N2_HIERARCHY_RULE.md`, which is authoritative. Requirements: it reads the orbit alone (no stability quantity, neighbour or radius); it is fixed before any pilot with its checksum in the pre-pilot lock; it flags the retrograde hierarchy that 4 of the 19 in-scope probes showed; stage 1 computes it. As implemented (final; PL-5): the orbit is sampled at the 4,097 times k T / 4,096; h is the smallest sampled value of (distance of the heavy body from the centre of mass of the two light bodies) / (separation of the two light bodies); the member is hierarchical when the two light bodies are the close pair (the pair whose largest sampled separation is the smallest of the three) and h > 1. Where TF 3.2 ("the largest separation of the pair") and the scout's code (the ratio at the same time) differ, the code's reading was taken; on every closed candidate of the test list the two readings give the same flag. The turning number of the light pair is stored and decides nothing. Hierarchical in-scope members are measured (up to 16), reported apart with every statistic and no bar, and enter no verdict.

### 2.4 Strata (TF 3.5; JS-8; written in stage 1; reported, never deciding)

- **All sets:** turns of the slower rhythm in 2,000 periods (20 to 40; more); large displacement (P3 6.8) and "the cap is the smaller radius" (4.7), each per form; Krein signs equal or opposite; "a sign-definite line carries the level of rho_geo".
- **N1:** c below 0.30; 0.30 to 0.45; above. **N2:** sign of eps_in; abs(eps_in) below or from 0.40; which pair is closest. **N3:** the resonance. **K:** beta from 0.08 to 0.12 against the rest. **U4:** X in 3 to 4, 4 to 5.5, 5.5 to 7, 7 to 9.
- **Registered expectation, hindsight from set U:** where a sign-definite line carries the level, the median x of form R is positive and larger than on the other orbits of the set; printed with intervals and no word of agreement. **Corrected wording (JO-14):** equal Krein signs hold on 516 of 855 development orbits and do not by themselves predict the misfit of set U; which form the new families favour is not known.

## 3. Pilots, the horseshoe gate, ladders, cuts

### 3.1 Pilot orbits (TF 3.4; E25-7)

- No pilot neighbour is run before the pre-pilot lock exists with its checksum in `LOGBOOK.md` (6.1). The two gate orbits of N1 run first (JO-6).
- **Piloted:** N1, N2, N3. K and U4 have ladders from round 3; no neighbour of a K or U4 candidate is run before the freeze.
- **Per family:** 16 in-scope orbits (N2: not hierarchical) and the first 2 linearly unstable ones met. Eight are plain draws of the pilot stream; eight are edge draws, in which one label, taken in turn, is set to the value at 5 % or 95 % of its range. Both kinds are taken in list order; draws without an in-scope orbit are passed over. In N2 up to 4 hierarchical in-scope orbits met on the way are also measured.
- **The pilot lists as built (PL-6).** One list per family: row 2j of the pilot stream is plain draw j, row 2j + 1 is edge draw j; the walk order is the order of the list file (plain 0, edge 0, plain 1, ...). In edge draw j the uniform number of one label, taken in turn (first label low, first label high, second label low, ...), is replaced by 0.05 (j even) or 0.95 (j odd): 5 % or 95 % of the range on the scale on which the label is drawn, logarithmic for a mass, linear for c and abs(eps_in); signs stay as drawn. In N3 edge draw j has the resonance number (j + j div 6) modulo 3, so that every kind of edge meets every resonance. Lengths: N1 56 + 56 (lengthened from 32 + 32 from the same stream after its count), N2 40 + 40, N3 120 + 120. The walk takes the first 8 deciding orbits from plain draws, the first 8 from edge draws and the first 2 linearly unstable orbits, and stops when all three groups are full: after 51 (N1), 40 (N2) and 74 (N3) candidates (`results/131_round4_families/pilot_selection.json`). The two gate orbits of N1 are the two in-scope orbits taken earliest in that order: `r4n1-E000` and `r4n1-P001`. The horizon readings of 3.2 use the four in-scope pilot orbits taken earliest in walk order.
- **Pilot ladder:** 24 rungs in quarter decades from 1e-6 to 0.562; 16 neighbours per rung.
- Pilot orbits are seen afterwards and belong to no test list.

### 3.2 What a pilot computes

- **May compute and store:** the blind quantities of 2.1; the level shift (the sampler's correction divided by rho) of every draw; neighbour runs with every part of label v2; share per rung; rho_50; CPU time; for 4 orbits per family the same neighbours read at 1,000, 2,000 and 8,000 periods; for N1 the labels a second time with the excursion sampled per revolution (3.3, b).
- **Allowed and logged as such (E25-8):** the prediction code on pilot orbits with every radius discarded inside the worker; only "ran" or "raised an error" and the CPU time leave it.
- **May not compute or keep:** any candidate radius (rho_geo, rho_res, E_perp, rho_S2, form R, form V, another); any score built on the twist (discarded inside the worker, as in experiment 114); any comparison of a prediction with an outcome.

### 3.3 The two-orbit horseshoe gate (TF 3.4; E25-6; JO-5; MD-4)

The first two in-scope pilot orbits of N1 decide whether set N1 is run. The criteria concern the usability of label and numerics only; none reads where a radius lies.

| | Criterion, on 768 neighbours (2 orbits, 24 rungs, 16 each) | Fails when |
|---|---|---|
| a | every neighbour record carries every field that label v2 reads | a record lacks one |
| b | **agreement of the excursion sampling:** label v2 with the excursion and linear excursion sampled 16 times per period (the frozen label, from the frozen worker unchanged) against the same label with both sampled n times per period, n = 16 x the smallest whole number at least R, where R is the number of revolutions of the light bodies in one period as stored in the record (`given.build.revolutions_per_period`); nothing else of the label differs (a diagnostic; PL-7) | the labels differ on more than 2 % of the neighbours (16 or more of 768) |
| c | runs that end at the step limit | 1 % or more (8 or more of 768) |
| d | largest relative energy error of a neighbour labelled regular | 1e-10 or more |
| e | re-check at integrator tolerance 1e-15 of every neighbour whose index is a multiple of 4 (192 neighbours) | 1 % or more change label (2 or more of 192) |

- **Consequence, fixed now:** if a criterion fails, set N1 is not run; protocol and report say so with the criterion and its numbers; nothing is said about the horseshoe family. No part of the label, scope or bars changes (E25-6; JS-11).
- **Criterion b again on all 16 pilot orbits:** more than 2 % of the neighbours of the 16 in-scope pilot orbits of N1 differing (123 or more of 6,144) has the same consequence (MD-4; PL-7). The count on the two linearly unstable pilot orbits is printed and decides nothing.
- **The gate does not ask that any neighbour be regular** (TF's criterion "15 of 16 regular at the three lowest rungs" is not taken over; MD-4). A share below 1/2 at the lowest rung gives a radius censored below, which enters T1 as a bound.
- **N2 and N3 enter whatever their pilots show.** A pilot changes the ladder (3.4) and the cost plan (3.5), and nothing else.

### 3.4 The ladder rule, written before any pilot (TF 3.4; MD-5)

A script applies it without judgement.

1. Rungs lie on the grid 10^(-j/4), j whole, each value rounded to three significant digits as the ladders of round 3 are written (0.562, 0.316, 0.178, 0.1, ...; PL-8). The pilot ladder is j = 1 to 24.
2. a and b are the smallest and largest rho_50 inside the pilot ladder among the 16 in-scope pilot orbits (N2: not hierarchical).
3. Lowest rung: the largest grid value at most a / 10, not below 1e-6; 1e-6 if a pilot radius is censored below.
4. Top rung: the smallest grid value at least b x 10^0.75, at most 0.562; 0.562 if a pilot radius is censored above.
5. The ladder holds every grid value between them (12 to 14 rungs when the pilot radii span one decade). If no pilot radius lies inside the pilot ladder, the test ladder is the pilot ladder (PL-8).
6. **Level shifts move no rung.** The protocol's ladder table carries the median level shift of the pilot draws per rung and names the lowest rung at which it exceeds 0.05. The per-orbit flag "large displacement" is computed in stage 1 (P3 6.8).

### 3.5 Cost rules and the order of cuts (E25-10; MD-6)

They read CPU time and counts only.

- **Projection of the test (PL-9: the mean is over all pilot runs of the family at 2,000 periods on the rungs of the test ladder, runs that end early included; orbits measured are those that the walk takes by the stored labels, 72 for N1, 84 for N2 (64 deciding, 12 hierarchical, 8 linearly unstable) and 80 for N3, or fewer after a cut).** Piloted families: orbits measured x rungs x 32 x the mean CPU seconds of a pilot run on the rungs of the test ladder. K 3 and U4 6.5 CPU hours. Re-check: 0.13 of the main runs. Long runs per orbit: 16 x 1.3 x the cost of its 2,000-period runs on at most six rungs (N1: 4 x 1.3). Stage 1 and second code: 5.
- **Ceiling:** 200 CPU hours (the plan is about 166).
- **Cuts in the order of E25-10, one at a time until the projection is at or below the ceiling:** (1) the horizon list of N1; (2) control U4; (3) the horizon lists of N2 and N3 from 24 to 16 orbits each; (4) the quota of N1 from 64 to 48; (5) the quota of N3 from 64 to 48. Decision 3 of entry 25 calls U4 "the first thing cut": it is the first set cut; only the horizon list of N1, which is not a set, goes before it (MD-6; PL-9).
- **Sentence for a part that was cut (PL-9):** "{Part} was not run: cut {i} of the registered order of cuts was applied {before the freeze / after the main runs}, at a projected cost of {h} CPU hours against the ceiling of 200." A cut reads cost and time only.
- **When:** before the freeze, from pilot timings (cuts made stand in config and manifest); again after the main runs and before any long run, from the plan files, when only cuts 1 and 3 remain. With cut 3 the H2 sentence says in advance that "not decided" is the likely word.

## 4. Bars, words, patterns

The frozen analysis script decides every bar in double precision; a difference of two shares is one quotient of whole numbers (P3 7.3). Statistics are over the deciding orbits. T1, T2, T3 are read for each form.

### 4.1 The bars

| Bar | Sets | Statistic | Value | Source |
|---|---|---|---|---|
| T1, size | N1, N2, N3 | abs(median x), censored radii as bounds | at most 0.25 | TF 4.1 |
| T2, order, first form | N1, N2, N3 with spread s of at least 0.5 decades | (near pairs right of the form minus those of C0) / near pairs | at least +0.03 | TF 4.2 |
| T2, order, second form | the same sets with s below 0.5 | half width of x / half width of log10 rho_50 | at most 0.80 | BR 4.1; E25-4 |
| T3, against the family's labels | N1, N2, N3 | (near pairs right of the form minus those of the opponent) / near pairs | "ahead" from +0.03; "behind" to -0.03; "level" strictly between | TF 4.3 |
| W | sets with at least 8 linearly unstable orbits measured | share of their (orbit, rung) pairs with at least half of the neighbours regular | at most 0.10 | BR 4.5; JS-2 |
| C | U4 | share of near pairs right of form V minus that of form R | at least +0.03 | BR 4.5; E25-3 |
| Control check | K | abs(median x), each form | at most 0.20 | TF 4.6 |
| H1 | N2, N3 | median change of log10 rho_50 from 2,000 to 32,000 periods | at least -0.05 dex | SH 4.2 |

No bar on a residual correlation. No condition on a share curve or on a share of censored radii voids a set (E25-4; JS-6, JS-7).

### 4.2 T1

- Inside the ladder: x = log10(rho_50 / radius of the form). Censored above the top rung t: x at least log10(t / radius). Censored below the lowest rung b: x at most log10(b / radius).
- Low median: orbits censored below at minus infinity, orbits censored above at their bound. High median: orbits censored below at their bound, orbits censored above at plus infinity.
- In one evaluation (4.8) the outcome is "met" when both medians lie within 0.25 of zero, "not met" when both lie outside on one side, and "split" otherwise. T1 of a form is met when all five evaluations are "met" and not met when all five are "not met". If evaluation 1 is "split" the set is uninformative for that form (4.8, condition 3). In every other case T1 is not decided (PL-10).
- **Cannot show** more than the level: radii shuffled among the orbits of a set meet it in nearly every shuffle.

### 4.3 T2

- **Spread s:** the 16 % to 84 % range of log10 rho_50 over the deciding orbits with a radius inside the ladder; a half width is half of such a range.
- **C0:** the single radius with the most near pairs right, refitted on the outcomes it is scored on (P3 3.6).
- **The second form** cannot be met by any single radius (ratio 1). **It is registered only if simulation S1 supports it (E25-4; section 7);** if not, a set with s below 0.5 reads "order could not be tested".
- **Stated in advance:** near s = 0.5, which form is read depends on sampling; a quantity that follows the governing label of a family can meet T2.

### 4.4 T3: the two opponents (TF 4.3; JS-6; JO-7)

Both know the family's labels only, are fitted on the measured radii of the set itself, each time without the scored orbit, and do not depend on the form.

- **Rule Q:** least squares of log10 rho_50 on a polynomial in the standardised labels (label minus mean, divided by standard deviation, over the fitted orbits), on the deciding orbits with a radius inside the ladder other than the scored one.
- **Rule N:** the mean of log10 rho_50 of the 6 nearest such orbits by Euclidean distance in the standardised labels; equal distances in draw order.
- **Terms, fixed with no outcome of these families in view.** N1: log10 mu_in, log10 mu_out, c; all terms of degree at most 2 (10 coefficients). N2: rule N on log10 m_in, log10 m_out, signed eps_in; rule Q all terms of degree at most 2 in log10 m_in, log10 m_out, abs(eps_in), plus the sign of eps_in and the sign times abs(eps_in) (12 coefficients). N3: rule N among orbits of the same resonance when it has at least 7 fitted orbits, by distance in log10 m_in, log10 m_out, signed eps_in; rule Q an intercept, linear terms in log10 m_in, log10 m_out, abs(eps_in), two indicators of the resonance and the three signs (9 coefficients).
- **The opponent** is whichever of Q and N has more near pairs right on the set (Q on a tie). The band may be widened before the freeze only by the rule of S3 (section 7).
- **Cannot show:** in a family whose radius is smooth in its labels a fit on 63 measured radii can equal even a perfect prediction; the word is then "level". A miss of T3 is not a failure of transfer.

### 4.5 W, C and the control check

- **W (BR 4.5; JS-2; JO-4).** One bar per set, the same for both forms, since both say "not regular at every distance". In N2 only linearly unstable orbits that are not hierarchical count, and the list holds none (2.2; PL-4). Words: "met", "not met", "not testable" (fewer than 8 such orbits). It has a verdict of its own and enters no word of a form. **Limit known in advance:** from memory, not checked against a source, a weakly linearly unstable orbit can have orderly motion a short distance away; the linearly unstable probes have multipliers from 1.014. The "whether" half of the rule could first miss here, and no development estimate of the bar's chance exists (S9).
- **C (BR 4.5; E25-3).** Development value on set U: +0.099 (shares of near pairs right 0.845 against 0.746 in the continuity table of `rule-library`). Words: "met", "not met", "not decided within the recomputation tolerance" (PL-11). It enters no word of a form and no pattern. T1 and T2 of both forms on U4 are printed with no verdict (MD-2).
- **K (TF 4.6; E25-3),** read for both forms. The statistic is that of bar L1 of round 3: the median of x over the deciding orbits with a radius inside the ladder; the number of censored radii is printed (PL-11). Words per form: "control as expected", "control not as expected", "control not decided within the recomputation tolerance" (PL-11). In the second case every set sentence of that form carries: "the control set of the same run did not reproduce, for this form, the size found on development data, so that a fault of the round-4 pipeline cannot be excluded".

### 4.6 Readings with no verdict (JO sections 5.4, 7; TF 2.4)

- **rho_S2,** the closed form of rounds 1 and 2, against T1 to T3.
- **One radius fitted on all development families:** the single radius with the most near pairs right over the 855 in-scope development orbits, fixed on the manifest. It says what "size only" is worth.
- **rho_p:** the rank correlation between what rule Q leaves of the measured radius and of the predicted radius. No bar, because label-only rules reach high values (both judges' checks); the words "adds to the labels" are not printed.
- **A label rule fitted on pilot orbits:** linear in the labels, fitted on the 16 pilot orbits of the family, fixed on the manifest; like the forms it has seen no test orbit.
- Also: the paired difference of the two forms per set; each form shuffled among the orbits; every bar statistic without the flagged orbits of 4.8; intervals as P3 7.5. **Multiplicity:** 18 readings of T1 to T3, up to 4 of W (N2 is not testable; PL-4), 1 of C, 2 of K, 1 of H1; no correction.

### 4.7 The stratum "the cap is the smaller radius" (JS-8; E25-4)

Per form, T1 and T2 are printed on the orbits where the cap 1.41 / E_perp is the smaller radius, on the others, and for the radius without the cap on all; no verdict. When the cap is the smaller radius on more than half of the deciding orbits, the sentence of that form carries: "On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family."

### 4.8 Decided within tolerance; uninformative; single orbits

- **Five evaluations (E25-5).** Every bar that reads a predicted radius is evaluated with: (1) the sealed library radii, seed 1; (2) the sealed radii of the second code, which follows the text with seed 1 (MD-7); (3) library radii times 0.99; (4) times 1.01; (5) the sealed library radii of the seed-2 cloud. Met when all five meet it; not met when none does; otherwise **not decided within the recomputation tolerance**. Printed: evaluation 1 with the lowest and highest of the five. Each T3 word needs all five. If the seed-2 cloud gives no value for an orbit (case 22 of the rule text; not observed on 879 orbits), evaluation 5 uses the seed-1 radius of that orbit, and the orbit is flagged and counted (PL-13).
- **Tolerances, fixed after the second-code run (E25-5; JO-8; MD-8).** T_text (a code that follows the text): the larger of 1e-4 and the largest difference between library and second code on the 855 development orbits and the stand-in orbits with light masses. T_own (a code with its own directions): the larger of 1 % and the largest such difference. If T_own exceeds 1 %, evaluations 3 and 4 use 1 - T_own and 1 + T_own.
- **A level stops below an undecided bar and names it (E25-4; JO-2).** An undecided bar never voids a set.
- **Uninformative (TF 4.5): three conditions, none on a share.** For both forms: (1) fewer than 40 deciding orbits scored (30 with a quota of 48; K and U4: 20); (2) more than 10 % of the deciding orbits are technical failures (a planned neighbour without a result when the stage is over). For one form: (3) the two medians of 4.2 lie on different sides of the T1 bar. An uninformative set is not measured again and not redrawn.
- **Single orbits:** technical failures and abstentions as P3 7.7, read per form. Flags, which leave the orbit in every statistic (BR 4.8): "tail" (share above 0.1 at the top rung); "re-crossing" (share at least 1/2 again above the crossing pair); large displacement; "ill-conditioned" (radius changes by more than a factor 1.5 between the shares 0.45 and 0.55); "second code beyond T_text".

### 4.9 Verdict words, sentences, patterns

**Word of a form on N1, N2, N3 (TF 1.2; E25-4).**

| T1 | T2 | T3 | Word | Class |
|---|---|---|---|---|
| not decided | | | "size not decided" | out |
| not met | | | "not met" | X |
| met | not met | | "size only: order tested and missed" | O- |
| met | no order bar (s below 0.5, second form not registered) | | "size only: order could not be tested" | O? |
| met | not decided | | "size only: order not decided" | O? |
| met | met | behind, level or not decided | "size and order" with that T3 word | O+ |
| met | met | ahead | "met in full" | O+ |

A set that is uninformative for the form, was not run (the gate) or was not run to the end has the class "out".

**Set sentence.** "Set {S} ({status clause}): on {n} in-scope orbits measured after the freeze, over 2,000 periods. Form R, the round-3 form on the text-fixed cloud, {fragments}. Form V, the form changed in hindsight on the outcomes of round 3, {fragments}." For N3 it ends: "This set is an extrapolation within the construction of set U; it enters no statement about families that played no part in building the rule." The fragments follow the bars and stop where the level stops:

- **Size.** Met: "had the registered size (median x {m}; bar: abs at most 0.25)". Not met: "did not have the registered size: median x {m}; at the median the predicted radius was too {strict / generous} by a factor {f} (bar: at most 1.78)". Not decided: "has no decided size bar ({values}); no level is given".
- **Order.** Met: "and met the order bar ({order text})". Missed: "and did not meet the order bar ({order text})". Not testable: "; the radii span {s} decades, fewer than 0.5, and no order bar is registered for such a set: order could not be tested, which is not a miss of the order bar". Not decided: "; the order bar was not decided within the recomputation tolerance ({values}), and the level stops here". {order text}: "difference to the best single radius in the share of near pairs right {d2}; bar: at least +0.03", or "radii span {s} decades; ratio of the half width of x to that of log10 rho_50 {r}; bar: at most 0.80".
- **Labels.** Ahead: "; it was right on more near pairs than a fit of the measured radii of the set on its parameters, made without the scored orbit (difference {d3}; bar: at least +{band}): it met its three registered bars". Otherwise: "; against a fit of the measured radii of the set on its parameters, made without the scored orbit, it was {level / behind / not decided within the recomputation tolerance} (difference {d3}). It is not shown that this form adds to what the parameters of this family tell. The form had none of those measured radii; the fit had all but one".
- **Uninformative:** "Set {S} is uninformative{ for form X} ({why}); no statement about {family} is made."

**Clauses appended, deciding nothing (TF 1.2; BR 4.9):** linearly stable candidates examined and those out of scope ("the rule makes no statement about them"); censored radii; counts of each flag; the clauses of 4.5 (K), 4.7 and section 7; the large-displacement qualification of P3 7.10; N1: candidates "not closed"; N2: the statistics of the hierarchical members.

**W, C, K.**
- "Set {S}, linearly unstable orbits: of {n} (orbit, rung) pairs of {k} linearly unstable orbits measured over 2,000 periods, {j} had at least half of the neighbours regular (share {p}; bar: at most 0.10): bar W {met / not met}. Their multipliers ran from {a} to {b}; weakly linearly unstable orbits can have regular neighbours over 2,000 periods." Or: "bar W not testable: {k} linearly unstable orbits measured, fewer than 8." For N2 (PL-4): "Set N2, linearly unstable orbits: bar W not testable: every linearly unstable orbit met in the list is a hierarchical member, and hierarchical members enter no verdict. Of {n} (orbit, rung) pairs of the {k} linearly unstable hierarchical orbits measured over 2,000 periods, {j} had at least half of the neighbours regular; this count enters no verdict."
- "Control U4 ({status clause}): on {n} fresh in-scope orbits, over 2,000 periods, the share of near pairs on which form V was right, minus that of form R, was {d} (bar: at least +0.03): bar C {met / not met / not decided within the recomputation tolerance}." (PL-11: the earlier skeleton read "right on {more / not more} near pairs", which a difference between 0 and +0.03 would have made untrue.)
- "Control K ({status clause}): on {n} in-scope orbits, over 2,000 periods, the median x was {m_R} for form R and {m_V} for form V (bar: abs at most 0.20): control {as expected / not as expected / not decided within the recomputation tolerance} for form R, {...} for form V."

**Patterns of a form over the not-seen sets N1 and N2 (TF 1.3; JS-1, JS-12; JO-3, JO-15).** N3, K and U4 never enter. {both} stands for "both sets of co-orbital orbits (1:1 resonance) of one heavy and two light bodies that played no part in building the rule (N1, horseshoe; N2, quasi-satellite type)".

| Pattern | Condition | Sentence skeleton |
|---|---|---|
| A, order on both | both O+ | "On {both}, form {X} had the registered size and met the registered order bar, on fresh in-scope orbits measured after the freeze over 2,000 periods. Against a fit of each family's own measured radii on its parameters it was {word per set}. Regions and ladders were set with linear stability data and blind pilot orbits in view." |
| B, size on both, order missed | T1 met on both; at least one O- | "On {both} the predicted radius of form {X} had the registered size at the median. On {sets} the order bar was tested and not met{; on {set} it was met / could not be tested / was not decided}." |
| C, size on both, order not settled | T1 met on both; no O-; at least one O? | "On {both} the predicted radius of form {X} had the registered size at the median. The order bar was met on {set / neither set}; on {sets} order {could not be tested / was not decided within the recomputation tolerance}. This is not a miss of the order bar." |
| D, no transfer | both X | "On neither of {both} did the predicted radius of form {X} have the registered size. Form {X} did not transfer as a radius to these families." |
| E, mixed | both have a level; none of A to D | "For form {X} the outcomes differ between the two families and no summary is given: {word per set}." |
| F, one set | exactly one has a level | "Only one set of a family that played no part gave a level for form {X}: {S}, where it {word}. Set {other} {was not run because the horseshoe gate was not passed ({criterion}) / was uninformative ({why}) / had no decided size bar}; nothing is said about its family. A statement about one family is not a statement about families in general." |
| G, nothing decided | neither has a level | "For form {X} nothing is decided about families that played no part: {list with reasons}." |

**The mark for transfer (E25-2; MD-1).** A form reaches it when it has class O+ on every not-seen set that was run and is not uninformative by condition 1 or 2 of 4.8, and at least one such set exists: pattern A, or pattern F with O+ when the other set was not run or is uninformative by condition 1 or 2.

**The four combinations (E25-2; JS-12; JO-1),** one printed after the two pattern sentences:

| | Fixed sentence |
|---|---|
| both | "Both registered forms reached the registered mark for transfer on {sets}. By the rule fixed before the test the campaign names form V as its rule: it also repairs the development misfit on set U and has a stated reason. Form R is the only one of the two that was fixed before set U was measured." |
| V only | "Form V reached the registered mark for transfer on {sets}; form R did not ({pattern of R}). By the rule fixed before the test the campaign names form V as its rule. Form V was chosen in hindsight on the outcomes of round 3; this is its first prospective result." |
| R only | "Form R reached the registered mark for transfer on {sets}; form V did not ({pattern of V}). By the rule fixed before the test the campaign names form R as its rule. The two changes of form chosen in hindsight did not reach the mark on these families." |
| neither | "Neither registered form reached the registered mark for transfer ({pattern of R}; {pattern of V}). The campaign names no rule." |

**Always printed after it:** "Two forms were read against the same bars on the same orbits, which doubles the chance that a form reaches a word by sampling alone; no correction was made." In pattern F the combination sentence carries "on one family only".

**Wording rules (P3 7.10; TF 1.3).** "Transfer" is used only for N1 and N2. "Met its registered bars" is the strongest wording. Every sentence names the horizon. No count of sets, no summary word. The sentences are symmetric in the forms, so that the same data are never called transfer under one name and not under the other.

## 5. The horizon part (E25-9; TF 5; SH 4)

No horizon outcome enters a set verdict.

- **Lists:** the earliest 24 selected deciding orbits of N2 and of N3, in the order of the sealed selection, to 32,000 periods; the earliest 8 of N1 to 8,000, reported apart. None for K and U4.
- **Runs, rung plan, scored orbit: as TF 5.** One long run per neighbour with the seed, rung and draw index of the main run, read at each doubling from 2,000 periods, by the frozen run function without its block of spectral lines. The plan, written per set before any long run, holds the rungs within -0.75 to +0.5 decades of rho_50 at 2,000 periods (at most the six nearest) and always both rungs of the crossing pair. An orbit is scored when every planned long run has a result and rho_50 lies inside the planned rungs at 2,000, 8,000 and 32,000 periods.

| | Definition | Reading |
|---|---|---|
| H1, size | M = median, over the scored orbits of the families that enter, of log10(rho_50 at 32,000 / rho_50 at 2,000) | bar: M at least -0.05 dex; chooses between two sentences |
| H2, trend | q = net neighbours lost from 8,000 to 32,000 periods divided by net neighbours lost from 2,000 to 8,000, pooled; 95 % interval from resampled orbits | "shrinking" (upper end below 1); "not shrinking" (lower end 1 or more); "not decided" |
| H3, inner region | of the neighbours at most 0.5 x rho_50 that are regular at 2,000 periods, the number not regular at 32,000 | counts |
| H4 | T1, T2, T3 of both forms on the horizon orbits, radii at 2,000 and at 32,000 periods side by side | no verdict |

- **Conditions per family (E25-9; JO-10).** A family is left out of H1 to H4, and named, when: fewer than three quarters of its planned orbits are scored; more than 5 % of its losses are due to the energy condition; more than 2 % of its neighbours re-checked at tolerance 1e-15 change label at the long horizon; or a 2,000-period label of a long run differs from the main run. H2 also needs 30 net losses in its first step. If no family enters, the horizon part is uninformative. The runs of N1 can void only the N1 reading.
- **Fixed sentences (SH 4.5, with JS-9, JS-10).**
  - H1: "Horizon, size: for {n} in-scope orbits of {sets}, followed with the same neighbours for 32,000 periods (16 times the registered horizon), the measured radius at 32,000 periods was smaller than at 2,000 periods for {a}, equal for {b} and larger for {c}. The median change was {M} dex (a factor {F}), {inside the registered limit of 0.05 dex / beyond the registered limit of 0.05 dex: the radius read at 2,000 periods does not carry to 32,000 periods at the registered level}. {p} of the orbits changed by more than 0.10 dex. Median per set: {...}; per band of turns of the slower rhythm: {...}. Label v2 becomes stricter as the horizon grows, because its chaos indicator has more time to cross its limit; a smaller radius at a longer horizon mixes a change of the motion with a change of what the indicator can detect."
  - H2 and H3: the sentences of SH 4.5, unchanged.
  - N1: "Horizon, set N1, to 8,000 periods only: of {n} orbits the measured radius at 8,000 periods was smaller than at 2,000 for {a}, equal for {b} and larger for {c}; median change {m} dex."
  - Always: "Nothing was measured beyond 32,000 periods. No measurement of this campaign bears on all time."
- **No registered sentence extrapolates to unlimited time (E25-9; JS-9).** The extrapolation sentence of SH 4.5 is removed. An extrapolation under assumed laws may stand in an appendix of the report headed as such; the words "radius for unlimited time" are not printed.
- **Stated in the protocol in advance (JS-10):** on resampled development orbits H1 was met in nearly every draw, so it guards against a family that behaves differently and is not a test with two live outcomes; "not decided" is the expected word of H2.

## 6. Protections and order of operations

### 6.1 The pre-pilot lock (E25-7; JS-3)

`PREPILOT_LOCK_ROUND4.md` (agent `prepilot-lock`); its SHA-256 enters `LOGBOOK.md` before the first pilot neighbour run. It holds: the checksums of the rule text, library, generators, lists and N2 hierarchy rule; the constants, scope and label; per set the region, stream, quotas and status clause; every bar and value, the T3 opponents, the tolerance rule and the uninformative conditions; words, patterns and fixed sentences; the pilot plan, gate criteria, ladder rule, cost rules and order of cuts; the simulations still to run with the rule of section 7; everything computed so far on orbits of the test families. **The freeze manifest lists every later difference with its reason.**

### 6.2 Before the freeze

- **Second code (E25-5; JS-4; JO-8).** Written from `RULE_TEXT_ROUND4.md` alone, with its own integrator, projector and generator, by an agent that has read neither the library nor the scout's second code. Run on all 855 development orbits and on the stand-in orbits with light masses (elliptic Lagrange orbits with light masses of 3e-5 to 3e-4 and of 0.005 to 0.05, built by `rule-library`), with the text's directions and with its own (at least 1,024 per phase). Where it differs, the text or the library is corrected and the record kept. It goes on the manifest.
- **Reviews (TF 6.1).** Three adversarial reviews (blinding and leakage; statistics; code); one repair; a check of the repair and a cold read by agents that did not make it; a reading of the protocol's computation sentences against the code; a trial of the test path in a scratch copy.
- **Audit (E25-11).** An agent that wrote nothing lists everything seen of each test family (the 259 scout orbits; labels and scope flags of the candidates; pilot outcomes; "ran or raised an error" records) and every difference between lock and manifest.
- **Freeze.** The coordinator alone writes `ROUND4_FREEZE_MANIFEST.txt` and logs its checksum, after the pre-freeze check says "ready" (E25-10). It covers the protocol, the pipeline (`experiments/140_round4_test/`), the library and its text, the second code, generators and lists, the fixed readings of 4.6 and the simulation notes. The files of the two earlier manifests are verified unchanged before the freeze and after the test.

### 6.3 After the freeze (TF 6.3; BR 6.3)

1. **Stage 1 for K, U4, N2, N3, N1:** labels, preparation, scope, hierarchy flag, strata, selection; both forms with seed 1 and with seed 2; rho_S2. **Stage 1b:** the second code predicts both forms for every selected linearly stable orbit. **Seals (E25-5):** one per set over the predictions of both forms, the seed-2 radii, the second-code predictions and the selection. `seals_anchor.json` holds all seals, the manifest checksum and the time; its checksum enters `LOGBOOK.md`. All of this precedes any neighbour run.
2. **Neighbour runs** set by set; each stage refuses without the anchor and its checksum on the command line and appends the checksum of its record file to `chain.jsonl` (TF 6.2).
3. **Horizon:** plan files; the cost rule of 3.5; the long runs; the equality check of the 2,000-period labels.
4. **Re-check** at tolerance 1e-15 of every neighbour whose draw index is a multiple of 8, main and long runs.
5. **Tables and analysis** per set; the overall conclusion, run once.
6. **Independent recomputation** by agents that wrote neither pipeline nor analysis script: (a) seals, anchor, chain and manifest against the logbook; (b) measured radii, bars with their five evaluations, words, patterns and the combination sentence from the raw records and sealed files, by two agents blind to each other, each fixing its first pass by checksum before opening a table of the script; (c) the two sealed prediction files against each other (T_text), and the second code with its own directions (T_own) and its own linear stability quantities, on every selected orbit; (d) every bar again with those radii. A conclusion is final only after this step. The verdicts are those of the script.
7. **Report, registry rows, owner page;** the first page as in 9.2.

**Standing rules.** The pipeline refuses every stage on a test orbit unless the manifest holds. `RFI_UNSEAL_LOCKBOX` is never set; nothing under a `sealed/` folder is opened; the test loads no catalogue, and development work loads catalogue data only through `src/rfi_r3/catalog_round3.py`. Files that name a test orbit are written under `results/140_round4_test/` only. A test compares the fixed sentences in the script with the protocol.

### 6.4 Deviations (P3 8.6; TF 6.4; BR 6.5; E25-5; JO-13)

The list of P3 8.6 with its two cases of a second freeze, and:

- a neighbour run started without the anchor; a horizon plan written or changed after a long run of its set has started; a test list built again after the freeze;
- a second-code prediction missing for a selected linearly stable orbit;
- **library and second code further apart than T_text on more than 5 % of the selected orbits of a set;** the set is then reported with both radii and the words "the text did not fix the prediction within the registered tolerance". **A single orbit beyond T_text is a flag, not a deviation**;
- a decided bar that the recomputation finds on the other side;
- a candidate radius of a test-family orbit computed and kept before the freeze;
- a difference between lock and manifest that the manifest does not list.

The prediction code meets the test families after the freeze. If it stops for a class of orbits before any neighbour has run, case (a) of P3 8.6 applies: a second freeze that changes nothing but the fault.

## 7. Simulations required before the freeze

They use development data and made-up tables only, never a pilot outcome. Results are written into the protocol beside each bar (JS-14). Each row is the judge-sceptic's simulation of the same number (its section 8), with the points of JO 5.4.

**Rule for changes (JO-11; E25-7; MD-9).** No bar value moves after the pre-pilot lock (0.25; +0.03; 0.80; 0.10; +0.03 for C; 0.20; -0.05). A simulation changes only what its last column says, by the rule written there; that rule is the test of whether a band or word is a coin toss. Each change is listed in the freeze manifest with its reason and the checksum of the simulation output.

| # | Simulation | Bar | Shows | May change, by which rule |
|---|---|---|---|---|
| S1 | Stand-in families drawn in two stages from the development sets (P3 7.3), 64 and 48 orbits on a ladder built by 3.4: chance of met, not met, not decided, for both forms, shuffled radii and C0; the second form on the narrow stand-ins (`roadmap_case1`, retrograde) | T2 | whether the order bar is a coin toss near its value; whether the second form can be registered | **Second form registered only if** shuffled radii meet it in at most 0.05 of the draws on each narrow stand-in, and a form whose development ratio is at most 0.70 meets it in at least 0.80. **Clause:** a T2 sentence whose observed difference lies between 0.00 and +0.06 carries "within 0.03 of the bar; in simulation a true difference this close gave either word in {p} of the samples" |
| S2 | T2 for a monotone function of one label and for a label rule fitted on another sample | T2 | what "size and order" can be reached by | a fixed clause with that share in every "size and order" sentence |
| S3 | T3 with the 10-, 12- and 9-coefficient opponents on 64 orbits for: (a) the radius measured from one half of the stored neighbours, a stand-in for a perfect prediction of the other half, on a family smooth in its labels and on one rough in them; (b) a label rule from another sample; (c) a copy of rule Q fitted on a resample of the other orbits, whose true difference is zero by construction | T3 | whether "ahead" can be reached; whether a noisy opponent hands it out; how often a true zero reads "level" | **Band:** if case (c) reads "level" in fewer than 0.80 of the samples, the band becomes the smallest of 0.04, 0.05, 0.06, 0.08 at which it does. If none, the words "ahead" and "behind" are withdrawn: T3 is printed as a number with its interval and the highest word is "size and order" |
| S4 | T1 with censored radii as bounds on made-up tables with 10, 30, 50 % censored | T1 | that 4.2 gives its three outcomes | a fault of the code is repaired; no value |
| S5 | The control check on 32 Lagrange orbits and bar C on 32 prograde orbits, two-stage draws | K, C | the chance that a control is missed by sampling alone | if that chance exceeds 0.10 for K, or C is met in fewer than 0.80 of the draws at its development difference, the "not as expected" or "not met" sentence carries the figure with "registered before the test; it says nothing about the cause of the miss observed" |
| S6 | The share of simulated sets with a bar not decided under the five evaluations, with second code and seed-2 cloud on development orbits | all | whether "not decided" is rare | nothing; a share above 0.20 is stated as a limit beside the bar |
| S7 | Counted in-scope candidates of every list against 1.5 times its quota (in place of a simulated walk, since E25-8 allows the count) | lists | that the lists are long enough | `generators` lengthens a short list from the same stream |
| S8 | H1 and H2 for lists of 48 and of 32 orbits with the share of orbits below 40 turns that the probes show, and with one family that loses no neighbour | H1, H2 | the chance of each H2 word; that H1 is a guard | the protocol sentences that state these chances |
| S9 | Bar W on the linearly unstable orbits of round 3 | W | nothing about weakly linearly unstable orbits | the protocol states that W enters without a development estimate of its chance |

## 8. Budget and development steps

### 8.1 The test, at 8.4 CPU hours per hour of wall time (E25-10)

The rate is that of round 3 (107 CPU hours in 12 h 44 min, 10 worker processes). Ladders of 14 rungs are assumed for N1, N2, N3; their costs are the scout's estimates from step counts (6.9 and 1.2 CPU seconds per run). No neighbour of these families has been run.

| Step | Orbits | Neighbour runs | CPU hours |
|---|---|---|---|
| Stage 1, all sets, both clouds | 1,100 to 1,600 candidates walked | | 2 to 3 |
| Stage 1b, second code | about 270 | | 1 to 4 (not timed on long periods) |
| K main | 32 + 8 | 21,760 | about 3 |
| U4 main | 32 + 8 | 29,440 | about 6.5 |
| N2 main | 64 + up to 16 + 8 | 39,424 | about 13 |
| N3 main | 64 + 16 | 35,840 | about 12 |
| N1 main | 64 + 8 | 32,256 | about 57 |
| Re-check, main runs | | 19,840 | about 12 |
| Horizon, N2 and N3 | 48 | 9,216 to 32,000 periods | about 43 |
| Horizon, N1 | 8 | 1,536 to 8,000 periods | about 9 |
| Re-check, long runs | | 1,344 | about 6.5 |
| **Sum** | **224 deciding; up to 320 measured** | **158,720 main; 19,840 re-check; 10,752 long; 1,344 long re-check** | **about 165 to 169** |

- **Wall time of the test:** 166 / 8.4 = 19.8 hours; with the uncertainty of the horseshoe cost, 20 to 24 hours.
- **Savings of the cuts of 3.5, in order:** about 10; 7.5; 16; 14; 2.5 CPU hours.
- **After the runs:** about 4 hours (recomputation, report, page). **Before the freeze:** 14 to 20 hours of wall time and about 40 to 50 CPU hours.
- **Whole round:** about 38 to 48 hours from entry 25. No outside deadline; the coordinator's target for the freeze is the morning of 28 December GMT. At most 10 worker processes.

### 8.2 Development steps before the freeze

Labels of agents not yet started are proposals.

| # | Step | Owner | CPU hours | After |
|---|---|---|---|---|
| 1 | This design | `merged-design` | 0 | |
| 2 | Generators; test and pilot lists (records, labels, scope flags; no radius); N2 hierarchy rule; counts | `generators` | about 3 | |
| 3 | Rule text; library; stand-in orbits with light masses; continuity table of both forms on the 512 round-3 orbits; timing | `rule-library` | about 2 | |
| 4 | Consistency check; pre-pilot lock; its checksum into `LOGBOOK.md` | `prepilot-lock`; coordinator | 0 | 1 to 3 |
| 5 | **The two-orbit horseshoe gate,** with a pilot copy of the worker that also stores the excursion per revolution | pilot agent | about 1.5 | 4 |
| 6 | The other pilots (N1 14 + 2; N2 18 to 22; N3 18); horizon readings on 4 orbits per family; the discarded run of the prediction code | pilot agent | about 21 | 5 |
| 7 | Second code; runs on the 855 development orbits and the stand-ins, both kinds of directions; T_text and T_own | second-code agent | 5 to 12 (not timed) | 3 |
| 8 | Pipeline `experiments/140_round4_test/` and analysis script with every fixed sentence; tests; a rehearsal from empty folders on development stand-in sets, with made-up tables for every row of the word and pattern tables | pipeline agent | about 3 | 1 to 3 |
| 9 | Simulations S1 to S9; the fixed readings of 4.6 | statistics agent | about 3 | 3, 6 to 8 |
| 10 | Ladders by 3.4; projection and cuts by 3.5; config | pilot agent | 0 | 6 |
| 11 | `PROTOCOL_ROUND4.md` with simulation results beside each bar and the list of limits | protocol agent | 0 | 1 to 10 |
| 12 | Reviews, repair, check, cold read, text against code, trial run | review and repair agents | about 2 | 11 |
| 13 | Audit (E25-11) | an agent that wrote nothing | 0 | 12 |
| 14 | Pre-freeze check "ready"; the freeze | coordinator | 0 | 13 |

## 9. What the report may say, and what the rule is silent on

### 9.1 Per outcome, in plain words

Every row is limited to in-scope orbits, label v2, 2,000 periods, the sampled regions, and systems of one heavy and two light bodies.

| Outcome | The report may say | It may not say |
|---|---|---|
| A form reaches the mark on N1 and N2 | That form gave the size of the regular region and ordered the orbits on two co-orbital families that played no part in building it. With T3 "level" or "behind": once a family is measured, a fit on its labels does as well or better; the form's use is that it needs no such measurement. | That the rule holds for three-body systems in general; anything about three comparable masses, orbits out of scope, or all time. |
| Both forms reach it | The above for both; the campaign names form V; two forms had two chances. | That one form was shown to be better, beyond the printed paired difference. |
| Only form V | Form V reached the mark; it was chosen in hindsight and this is its first prospective result; the round-3 form did not. | That "the rule of round 3 transferred". |
| Only form R | The round-3 form reached the mark; the changes of form did not. | That the misfit on set U is repaired. |
| Size on both (B, C) | The quantity gives the scale of the regular region within a factor 1.78 at the median. B: it is not shown to tell the orbits apart. C: order could not be tested or was not decided. | That it predicts orbit by orbit. In C: that order failed. |
| No transfer for both forms (D) | Neither form carried as a radius to the families tested. With the iteration budget spent, "one quantity from the orbit predicts the size of the regular region on families it was not built on" is not supported within this budget, in the registered forms. | That no such quantity exists. |
| Mixed (E) | One sentence per family. | Any summary or count. |
| One set (F) | What that one family showed, by name. | A statement about families in general. |
| Nothing decided (G) | That the test could not decide, with the reasons. | Any statement about transfer. |
| Any word on N3 | What the forms did on an extrapolation within the construction of set U. | That N3 played no part. |
| W met / not met | The counts. If not met on a set: linearly unstable orbits there had regular neighbours over 2,000 periods at more than a tenth of the pairs, so the "whether" half of the rule missed there. | Anything beyond the counts; a general statement on weakly linearly unstable orbits. |
| C met / not met | On fresh orbits of the family where the sign rule was found, form V was, or was not, right on more near pairs than form R. | Transfer. |
| K not as expected | A fault of the round-4 pipeline cannot be excluded for that form. | That the rule failed on K. |
| H1, H2 | The measured change of the radius up to 32,000 periods; the word of H2; that label v2 becomes stricter with the horizon; that nothing was measured beyond. | Anything about all time, or a limit radius, outside an appendix headed as an extrapolation under assumed laws. |

A "not met" will not say why: label, sampler and scope were all chosen on other families (TF 8, point 16).

### 9.2 What the rule is silent on: the first page of the report (E25-12; JO-16)

1. **Linearly stable orbits out of scope,** with their count per family from stage 1 (in the blind probes 14 of 33 linearly stable quasi-satellite orbits).
2. **Every system without one dominant mass.** Beyond round 3 nothing is said about three comparable masses.
3. **Hierarchical members of N2,** measured and in no verdict.
4. **Displacements out of the plane.**
5. **Any time beyond 2,000 periods,** and beyond 32,000 for the orbits followed longer.
6. **What an opening of sealed data could add (TF 3.7; SF 8.6):** orbits that no generator of this campaign builds; a population chosen by other authors without knowledge of the rule; an independent check of labels. It cannot promise in-scope orbits and has no family labels, so T3 would not exist for it. No opening is planned; each is the owner's decision.
7. Any claim of originality waits for a human literature review.

## 10. How disagreements were resolved

### 10.1 By entry 25, and where each point stands in this text

- **From TF:** the frame; sets N1, N2, N3 and K; pilots and ladder rule; censored radii as bounds; T3 with an opponent; the horizon lists. **From BR:** the second code sealed in stage 1; a level that stops below an undecided bar; the second form of the order bar; bars W and C with set U4; the flags; the 5 % deviation rule. **From the judges or entry 25, in neither design:** both forms treated alike with form R printed first; the status of N3; the pre-pilot lock; five evaluations; the stratum of the cap; no change of the label; no extrapolation sentence; the order of cuts.
- **Entry 25:** decision 1: the whole frame; 2: 1.2, 4.9; 3: 2.2, 2.3; 4: 4.1 to 4.9; 5: 4.8, 6.2 to 6.4; 6: 1.3, 3.3; 7: 6.1, section 7; 8: 2.1, 3.2; 9: section 5; 10: 3.5, 8.1; 11: 6.2; 12: 9.2.
- **Judge-sceptic, points 1 to 14:** 2.3 and 4.9; 2.2 and 4.5; 6.1; 6.2 and 6.3; 2.3; 4.1 and 4.6; 4.1 and 4.8; 4.7; 5; 5; 3.3; 4.9; 3.5 and 8.1; section 7.
- **Judge-owner, points 1 to 16:** 4.9; 4.8; 4.3 and 4.9; 4.5; 3.3; 3.1; 4.4 and 4.6; 4.8 and 6.2; 2.1; 5; section 7; 3.5 (in the order of E25-10, which differs from the judge's); 6.4; 2.4; 4.9; 9.2.

### 10.2 By the writer, where entry 25 is silent

| # | Decision | Reason |
|---|---|---|
| MD-1 | The mark for transfer: class O+ on every not-seen set that was run and is not uninformative by a condition independent of the form; at least one such set. | Entry 25 uses the term without defining it. The one-set case counts only when the other set is missing for a reason no form can influence, so that a form cannot reach the mark by being undecided where the other form missed. |
| MD-2 | T1 and T2 of both forms on U4 are printed with no verdict; U4 has no T3 and no horizon list. | Entry 25 gives U4 bar C only and no horizon orbits. |
| MD-3 | The linearly unstable quotas and search limits of 2.2. | JS-2 asks for them. The limits equal the list lengths where such orbits are rare; a longer walk costs stage 1 only. |
| MD-4 | TF's gate criterion (a) is replaced by a check that every label field exists. Criterion (b) decides on the two gate orbits and again on the whole N1 pilot. | TF's (a) reads where the radius lies, which E25-6 excludes. Entry 25 says "the pilot neighbours", the judge "the two orbits"; both readings are applied. |
| MD-5 | Level shifts move no rung. | Removing rungs would create radii censored above, as in set U; an added rung costs about 4.4 CPU hours in N1. |
| MD-6 | A ceiling of 200 CPU hours triggers the cuts; two decision points; TF's cost rules are dropped. | Entry 25 fixes the order and no trigger; 200 is the plan plus 20 %. Decision 3 calls U4 "the first thing cut", decision 10 lists the N1 horizon list before it; the ordered list is followed. |
| MD-7 | The sealed second-code prediction follows the text with seed 1; its own-directions run on test orbits belongs to the recomputation. | Evaluation 2 then tests whether the text fixes the number; evaluation 5 measures the sampling error. |
| MD-8 | T_text and T_own: the larger of the default and the largest measured difference. | E25-5 fixes the tolerance "after that run" without a rule; JO-8 says "whichever is larger". |
| MD-9 | The change rules of section 7. | JO-11 asks for a rule and gives none. |
| MD-10 | W is one bar per set. Patterns C and F are added. Uninformative condition 3 holds per form. Thresholds 30 (cut quota) and 20 (K, U4). | Consequences of two forms and of JO-3, JO-15. |
| MD-11 | Bar C reads "met" or "not met". | BR's words for it are excluded by the wording rules. |
| MD-12 | Run order K, U4, N2, N3, N1. | Cheapest first; the order changes no result. |

### 10.3 Corrections and clarifications by the pre-pilot lock (27 December 2026)

Made by the agent `prepilot-lock` after reading the final files of `generators` and `rule-library` beside this text. None changes a bar value, a region, a stream, a list or the rule text. The coordinator may overrule any of them before the checksum of `PREPILOT_LOCK_ROUND4.md` is entered in `LOGBOOK.md`; an overruled point needs a new lock file.

| # | Where | Correction or clarification | Reason |
|---|---|---|---|
| PL-1 | 1.3, 2.1 | "Not closed" is decided on the generated record; a record above 1e-12 is not handed to the frozen preparation. **Waits for the coordinator's decision.** | Both designs (TF 2.3, BR 3.3) said "after the frozen preparation", and the judges read the selection by closure at the scout's rate (6 of 28 built probes above the bound, 2 of them repaired by the frozen preparation). The files as built decide on the generated record: 102 of 267 built candidates of the N1 test list are "not closed" and have no label (47 of them among the earliest 160 candidates, where the walk stops), and 38 of 96 built candidates of the N1 pilot list (21 among the earliest 51; the first candidate of the pilot list is one of them). In N2 and N3 it concerns 5 and 8 test candidates. Entry 25 and the judges do not speak of it. To follow the designs instead, the 155 "not closed" records of the eight lists would have to be put through the frozen preparation by the blind chain (orbit, linear quantities and scope flags only), the counts and the pilot selection formed again, and the lock written again; no list file would change. Either way the set is a selection by numerical closure, stronger as built (38 % of the built candidates lost, 60 % of those with c below 0.30) than the designs described. |
| PL-2 | 2.1 | Exclusions as implemented: by mass triple for the 259 scout orbits; the lists that K and U4 were compared with; what was not compared. | The implementation excludes more than this text asked. |
| PL-3 | 2.1 | The list of what is computed and stored per candidate; the selection is blind neither in length nor in membership. | The label rows are stored per candidate; `generators` says so in `SELECTION_NOT_BLIND.md`. |
| PL-4 | 2.2, 4.5, 4.6, 4.9 | U4 has 200 candidates; the hierarchical in-scope group of N2 is never waited for; the counted walks; bar W counts no hierarchical member, so that it is "not testable" on N2, with a sentence of its own. | The counts exist now. "Up to 16" had no walk rule; TF's "met on the way" is kept for this group. All 22 linearly unstable candidates of the N2 list are hierarchical members, and entry 25, decision 3, puts hierarchical members in no verdict; this text had W read on them. |
| PL-5 | 2.3 | The status clause of N2 is reworded; the hierarchy rule is stated as implemented. | 14 of the 22 in-scope hierarchical candidates have a light pair that only swings, so the earlier clause ("is the construction of set H at other masses") claimed more than is known. |
| PL-6 | 3.1 | Order, lengths and edge rule of the pilot lists; the gate orbits; the orbits of the horizon readings. | This text fixed no walk order; the reading of `generators` is taken. |
| PL-7 | 3.3 | Counts behind each percentage of the gate; the number of samples of the diagnostic label; criterion b a second time on the 16 in-scope orbits. | A script needs whole numbers; "16 samples per revolution" needs a rule for a period that holds a fractional number of revolutions. |
| PL-8 | 3.4 | Grid values rounded to three significant digits; the case of no pilot radius inside the pilot ladder. | The ladders of round 3 are written that way; the rule had no value for that case. |
| PL-9 | 3.5 | What the mean cost is taken over; the reading of "the first thing cut"; a sentence for a part that was cut. | The plan figure of 6.9 CPU seconds is per run that reaches the horizon, the projection uses the mean over all runs; no sentence existed for a cut part. |
| PL-10 | 4.2 | The outcome of T1 per evaluation; condition 3 is read on evaluation 1. | T1 has three outcomes per evaluation and five evaluations; the text did not say how they combine. |
| PL-11 | 4.5, 4.9 | Bar C and the control check on K can be "not decided"; the sentence of C states the difference and the word; the K statistic is that of bar L1 of round 3. | Both read predicted radii, so the five evaluations apply to them; the earlier C skeleton could print an untrue clause. |
| PL-12 | 1.2 | The continuity figures of `rule-library` (0.010; 23.7 %). | The final table exists. |
| PL-13 | 4.8 | A seed-2 cloud without a value. | The rule text (case 22) leaves this to the protocol. |

**Found and not corrected here** (reported to the coordinator): case 1 of section 4.2 of `RULE_TEXT_ROUND4.md` says that a missing entry makes both forms abstain, while `r4_rule.py` reads a missing `orb.relative_rotation` as 0. The frozen preparation always writes that entry, so no prepared orbit can meet the case; the text or the library should be made to agree before the freeze, and the freeze manifest will list the change.

## 11. What was not checked

- No neighbour was integrated, no orbit built and no radius computed for this text. Statements about the test families are the scouts'; where their radii lie is reasoning.
- The only computation was arithmetic (Wilson intervals, binomial chances for the quotas, run counts, budget sums; `/private/tmp/claude-501/s/728465154207/scratchpad/r4build/merged-design/arith.py`).
- The work of `generators` and `rule-library` was in progress. Streams, regions, list lengths and the hierarchy rule were compared once with their files as they stood (the lists of N3 were not built yet); `RULE_TEXT_ROUND4.md` did not exist yet. The agent `prepilot-lock` compares the final files.
- No simulation of section 7 was run. The chance of any word, of "not decided" and of a missed control is unknown.
- The fixed sentences were read by nobody else. Whether the word and pattern tables cover every case has to be shown by the pipeline rehearsal.
- Whether a copy of the frozen worker can store the excursion per revolution, and what the second code costs on horseshoe periods, was not examined.
- The scout reports and protocol 3 were read in the sections cited, not in full. Statements marked "from memory" were not checked against a source.
- No git command, no pytest and neither frozen script of round 3 was run. `RFI_UNSEAL_LOCKBOX` was never set; nothing under `data/` was opened. Only this file was written in the campaign folder.
