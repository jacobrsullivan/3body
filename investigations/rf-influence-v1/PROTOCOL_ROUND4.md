# Protocol of round 4: a test, registered in advance, of whether a predicted radius of motion that is regular over 2,000 periods carries to families of repeating three-body orbits that it was not built on

Written 27 December 2026, about 23:25 GMT, for the campaign `investigations/rf-influence-v1` by an AI research agent (task label `protocol-writer`), repaired on 28 December 2026 after four adversarial reviews by a second AI research agent (task label `freeze-repair`), brought to the decisions of `LOGBOOK.md` entry 34 on the same day by a third AI research agent (task label `close-points`), and to the decisions of entry 35 by a fourth (task label `close-points-2`), for the coordinator of the campaign (Claude, an AI system, which directs the AI research agents and takes every decision recorded in `LOGBOOK.md`). Units: G = 1. Paths are relative to the campaign folder.

**Status. This text was written in the DEVELOPMENT PHASE of round 4. Nothing is frozen by it.** It becomes the binding protocol of the round-4 test at the moment the coordinator writes `ROUND4_FREEZE_MANIFEST.txt`, which lists the SHA-256 (a checksum: a fingerprint of a file's content) of this text and of every file that the test reads, and enters the checksum of that manifest in `LOGBOOK.md` (section 13.2). When this text was written, no stage of the test had run, no neighbour of a test orbit had been integrated, and no candidate radius or predicted radius of an orbit of a round-4 test family existed, as far as the audit of section 14 could find. Every number in this text comes from development orbits (orbits measured in rounds 1 to 3), from made-up tables, from the registered outputs of the pilots (section 5), from the stored lists and label files of the test families (the orbits and their linear stability quantities, computed before the freeze to size the lists; no neighbour and no radius; sections 6.2, 6.4, 6.5, 8.5 and 15), or from the design. No number in it is a test result. Not reviewed by a mathematician or a statistician. No claim of novelty or originality is made: project policy requires an independent human literature review before any such claim, and no such review has been made. Nothing here is rigorous: double precision, no interval arithmetic. Four AI agents reviewed the first build of this text (against the lock, against the code, as a cold reader, and the config with the fixed readings; 52 findings); this build holds the repair, the decisions of entry 34 on the 18 points that the repair returned (section 13.7), and the 11 decisions of entry 35, which followed a read of the edits made for entry 34 by an agent that wrote none of them (no blocker, 2 major and 10 minor findings). No agent has read the repaired text from start to end, and no second agent had read the whole of the repair, or the edits made for entry 35, when this build was made; entry 34, point 8, names the sections that the agent of the pre-freeze check reads (section 13.1, step 7).

**What "registered" means here.** A rule, a number or a sentence is registered when it stands in a file whose SHA-256 was entered in `LOGBOOK.md` before the event that it is meant to precede. The pre-pilot lock `PREPILOT_LOCK_ROUND4.md` ("the lock", SHA-256 `dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5`) was registered by entry 29 at 19:29 GMT on 27 December 2026, before the first neighbour of a pilot orbit was run. This protocol, the pipeline and the predictions are registered by the freeze manifest and by the seals of section 13, before the first neighbour of a test orbit is run. The registration is internal to the campaign: the checksums stand in `LOGBOOK.md` in the campaign folder, and no outside registry is involved.

## 1. In short

Section 2 defines the terms; a term that this section needs is explained here at its first use.

**The question.** The project owner asked for a quantity, computed from a repeating three-body orbit, that says which such orbits have regular neighbours and how far the regular motion extends; the owner's wording speaks of orbits that are "regular forever" (`CHARTER.md`). Round 3 tested a rule with a size in it: at least half of a cloud of neighbours at distance rho from a linearly stable orbit is regular over 2,000 periods exactly when rho is at most a predicted radius. The rule met its registered bars on fresh orbits of the five families on which it had been built; the one set from a family that had taken no part was uninformative. Round 4, the last iteration round, asks what round 3 left open: **can the rule, with a radius that a written text fixes, be carried to families that played no part in building it?** It tests two forms of the radius side by side (section 3): form R, the round-3 form on a cloud of directions that the text fixes, and form V, a form changed in hindsight on the outcomes of round 3. Beside this it follows 48 orbits to 32,000 periods, to report how the measured radius changes when the measured time (the horizon) grows. After the gate described below, the test can answer the question in bold for one such family and not for two.

**What is run.** Four sets of orbits that were never measured before, each taken in draw order from a list that a fixed random seed generates (section 6). A neighbour of an orbit is a motion started a distance rho away from it. For every selected orbit both forms give a predicted radius, computed from the orbit alone, once by the rule library (the program of the campaign) and once by a second program written by another agent from the rule text alone. The predictions of all sets are fixed by checksums before any neighbour of any set is integrated. Then, at each distance of a fixed list of distances (the ladder of the set), 32 neighbours are run for 2,000 periods, and each is called regular or not regular over 2,000 periods by an outcome label that has not changed since round 3 (section 4.2). The measured radius of an orbit is the distance at which the share of neighbours that are regular over 2,000 periods falls through one half.

| Set | Family | Standing in the test | Orbits on which the bars are read |
|---|---|---|---|
| N2 | co-orbital orbits of the quasi-satellite type: one heavy and two light bodies in the 1:1 resonance | the one set that is run from a family that played no part in building the rule | 64 |
| N3 | resonant orbits (2:1, 3:1, 3:2) of one heavy and two light bodies | an extrapolation within the construction of set U of round 3 (for two of its three resonances the recipe of set U at much smaller masses and smaller period ratios); it enters no statement about families that played no part | 64 |
| K | elliptic Lagrange solutions | a seen family; a control of the pipeline | 32 |
| U4 | prograde hierarchical orbits, the family of set U of round 3 | a seen family; a control that compares form V with form R (bar C, section 8.6) | 32 |

**What is not run.** The design had a fifth set, N1, from a second family that played no part. Before the test, neighbours were measured on a few orbits that belong to no test list (the pilots, section 5), with no predicted radius computed. The lock fixed, before any pilot neighbour was run, five criteria on the pilot outcomes of two orbits of that family (the gate); they ask whether the outcome label and the run settings can be used, and if one fails the set is not run. One failed (entry 30; section 5.2). The sentence that says so is built from the registered words of patterns F and G (lock section 6); this text calls it "the registered sentence":

> Set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16).

By the rule fixed in the lock, nothing is said about the horseshoe family, and no part of the label, of the scope or of a bar changes. This text says nothing about that family beyond the registered sentence. The paragraphs of the lock that concern set N1 alone (its expectation, its horizon list, cuts 1 and 4 of the cost rule, its T3 band) are without an object in the test. **The consequence: one family that played no part is run, N2, and not two.**

**What can come out.** Every bar is fixed (section 8) and is read over five evaluations of the predicted radius; a bar that does not keep its side over the five is "not decided".

- *Per form, on N2 and on N3: one word* from a fixed table (section 9.1), from "not met" (the predicted radius did not have the registered size at the median), through three words that begin "size only", to "size and order" and "met in full". A set can also be uninformative, by conditions fixed in advance.
- *Per form: one pattern sentence about families that played no part.* With set N1 not run, two of the seven registered patterns can be reached: F, "one set", and G, "nothing decided".
- *Per form: the mark for transfer.* The mark is the registered condition under which the campaign names a form as its rule. The lock wrote it for two families that played no part: the size bar (T1) and the order bar (T2) met on N1 and on N2, four readings. With N1 not run, a form reaches the mark when T1 and T2 are met on N2 alone, and the sentence then says "on N2, on one family only". By entry 33, decision 14: the mark of a form rests on two readings (T1 and T2 on N2) and not on four, so it is easier to reach by sampling alone than the mark the lock was written for. "By sampling alone" means: through the chance of which orbits were drawn and how their neighbours fell, for a form that has no such ability on the family. Without N1 the test has 20 readings and not 27 (section 8.11).
- *One combination sentence,* which names the rule of the campaign by a rule fixed before the test: the one form that reached the mark; form V if both did; none if neither did.
- *With their own words, and with no part in a word of a form:* bar W on the linearly unstable orbits of N3, K and U4 (on N2 it is not testable, known in advance); bar C on U4; the control check on K; the horizon statistics H1 to H4 on 24 orbits each of N2 and N3 (section 10).

**What none of it can show.** No outcome of this test shows that an orbit has neighbours that are "regular forever": every statement is one about 2,000 periods, and for 48 orbits about 32,000 periods, and no registered sentence extrapolates. A word on N2 is a statement about one family; the registered sentence for that case ends "A statement about one family is not a statement about families in general." Every result is limited to systems of one heavy and two light bodies, to orbits inside the scope condition and to the outcome label v2. A "not met" does not say why. Section 15 lists the limits known in advance, and section 16 says what each reachable pattern means for the owner's question.

**What was seen before the freeze** (section 14). Both forms, every bar value and every fixed sentence were registered at 19:29 GMT, before the first pilot neighbour was run. After that, and before the freeze, the coordinator and the agents named in section 14 saw the measured radii of 32 pilot orbits of the families of N2 and N3 (16 each; section 5.3 prints them), the count of the gate criterion that failed, and the stored lists and label files of the test orbits (the orbits and their linear stability quantities; no neighbour and no radius). With these known, the test ladders of N2 and N3 were set by the registered ladder rule, one reading with no verdict was fitted on the 32 pilot radii, the pipeline was repaired after its reviews, and the coordinator took the 19 decisions of entry 33, which fix readings that can change a word in cases that the freeze notes name, the 18 decisions of entry 34 (section 13.7) and the 11 decisions of entry 35, which concern the procedure of the freeze and of the run and the lines of the manifest (Appendix B). An audit found no predicted and no candidate radius of a round-4 orbit, within the limits that section 14 states.

**What was fixed when** (GMT, 27 December 2026; entries of `LOGBOOK.md`).

| Time | What | Entry |
|---|---|---|
| 07:05 to 18:04 | Round 4 opened; the design decided; three build runs of the lock (1, 1b, 1c), none of whose five lock files was registered, with decisions on their open points | 24 to 28 |
| 17:57 to 18:29 | Simulations S1 to S8, on development data and made-up tables | 29, 32 |
| 19:29 | **The lock is registered,** before any pilot neighbour run | 29 |
| 19:30 to 20:33 | The gate runs: not met, set N1 is not run. The pilots of N2 and N3: test ladders of 11 and 14 rungs; cost projection 80.1 CPU hours, no cut | 30, 31 |
| 20:25 to 22:17 | The pipeline repaired after three adversarial reviews; the coordinator's 19 decisions on every point open before the freeze | 32, 33 |
| after 22:19 | Two readings with no verdict formed (section 8.9), one of them fitted on the 32 pilot radii; one change of the sentence code; the config filled; this text written, reviewed by four agents and repaired (to 28 December) | 33, 34 |
| 28 December, 00:21 | The 18 points that were open in this text after its repair closed by the coordinator (section 13.7); the three trials of the test path started again with the files as they will be frozen (section 13.1, step 3, says how they ended) | 34 |
| 28 December, 01:03 | The edits made for entry 34 read by an agent that wrote none of them (no blocker, 2 major and 10 minor findings); the coordinator's 11 decisions on them: the pre-freeze check, the starts of the test, the kept outputs, and further lines of the manifest | 35 |
| to come | The freeze; the seals of the predictions; the neighbour runs; the analysis; the independent recomputation | |

**How this text relates to its sources.** The sources govern in this order: `LOGBOOK.md` entries 24 to 35, the later entry first; the lock; the rule text `experiments/132_round4_rule/RULE_TEXT_ROUND4.md`; the test pipeline `experiments/137_round4_test/` as it stands. A reference "lock 5 (4.8)" means section 5 of the lock, paragraph 4.8 of the design text copied there; "entry 33, decision 7" means decision 7 of `LOGBOOK.md` entry 33. This text changes nothing that the lock fixes: every bar, set, quota, selection rule, ladder, seed, evaluation, tolerance, word rule, pattern, fixed sentence and cost rule is that of the lock, with the decisions of entries 29 to 35. Where the lock leaves a case open and the pipeline takes a reading, this text states the reading, and `ROUND4_FREEZE_NOTES.md` lists it with its reason; that file is the list of differences that the lock asks of the freeze (entry 33, decision 12). Where this text differs from the lock in a way that the notes do not list, the lock holds and the difference is a fault of this text. Section 13.7 lists the 18 points on which the sources differed or were silent and on which no logbook entry had decided when this text was built for the repair of 28 December 2026, and says how entry 34 closed each of them; "(entry 34, point n)" means point n of that entry, which is point n of that section. This document replaces nothing in `PROTOCOL.md` (rounds 1 and 2) or in `PROTOCOL_ROUND3.md` (round 3), which stay as the records of those rounds.

## 2. Terms

Plain words first; symbols after.

- **Repeating orbit; record; family; labels.** A repeating orbit is a planar motion of three point masses that returns to its starting state after the period T, up to a rotation of the whole system by the angle theta. A record is one such orbit as stored: three masses, starting positions and velocities, T and theta. A family is a set of such orbits that depends smoothly on parameters; the labels of a family are those parameters.
- **Candidate; list; stream.** A candidate is one draw of a seeded stream of numbers, from which a generator tries to build a record. A list is the candidates of one stream in draw order.
- **Built; closed; not closed.** A candidate is built when its generator finds a member of the family. The closure error of a record is the largest difference, in any component, between the state after one period, turned back by theta, and the starting state. A record is used when its closure error is at most 1e-12 after the frozen preparation: either its stored state meets the bound ("closed as generated"), or the state that the frozen preparation uses after its own refinement does ("closed by the preparation"). A built record that stays above the bound is "not closed": it is counted and is never predicted or measured.
- **Neighbour; rho; rung; ladder; share.** A neighbour is a motion started displaced from the orbit by the scale-free distance rho (1 is roughly the size of the orbit). A rung is one measured distance; the ladder of a set is its list of rungs; the share of a rung is the number of its regular neighbours divided by the number sampled.
- **Regular over N periods.** The word of the outcome label v2 (section 4.2), read at the horizon of N periods. The campaign measures 2,000 periods, and 32,000 on a part of the orbits. No measurement of the campaign bears on all time.
- **Linearly stable; linearly unstable.** An orbit is linearly stable when no small displacement in the plane grows exponentially, to lowest order. It is linearly unstable when one does; the largest multiplier modulus mu of the orbit, a number above 1, is the factor by which such a displacement grows per period. Both are decided by the frozen labeller A of the campaign.
- **Stability angles; Krein signs; twist.** The stability angles omega_1 <= omega_2 are the two rhythms, in turns per period, at which a slightly displaced neighbour of a linearly stable orbit circles it. The Krein sign sigma_j (+1 or -1) is the sign that the action of mode j can take. The twist matrix tau says how the two rhythms change with the size of the displacement, to lowest order.
- **Primitive orbit; K; m.** A record whose state returns, up to a rotation, already after T / K is K circuits of a shorter (primitive) orbit; m = (m_1, m_2) are the whole numbers that relate its angles to those of the primitive orbit.
- **Resonance line; order; sign-definite line.** A relation k_1 omega_1 + k_2 omega_2 = n with whole numbers. Its order is |k_1| + |k_2|. It is sign-definite when k_1 and k_2 are both different from 0 and sigma_1 k_1 sigma_2 k_2 < 0.
- **Cloud; phase; direction; ray.** The cloud is the set of displacements for which a form is computed: 2,048 phases (points of the orbit), 1,024 directions at each phase, each direction a displacement of scale-free size 1. A ray is one (phase, direction) pair with a weight.
- **Form; predicted radius; base radius; cap.** A form is one registered definition of the predicted radius. Each form is the smaller of a base radius (rho_geo for form R, rho_res for form V) and the cap 1.41 / E_perp, where E_perp is the excursion of section 3.2.
- **rho_50; censored; code.** rho_50 is the measured radius: the lowest distance at which the share falls through 1/2 (section 4.4). It is censored when it lies outside the ladder; its code is 0 inside the ladder, -1 when censored below, +1 when censored above.
- **x; dex.** x = log10(rho_50 / predicted radius). The unit of a difference of two base-10 logarithms is the dex; 0.25 dex is a factor 1.78.
- **Near pair; right.** A near pair is an (orbit, rung) pair with abs(log10(rung / rho_50)) at most 0.5; the code allows 1e-12 on the 0.5, and a censored radius enters with its coded value. A rule is right on a near pair when "rung at most the predicted radius" and "share at least 1/2" are both true or both false.
- **Deciding orbits; scored.** The deciding orbits of a set are its selected in-scope orbits (for N2: those that are not hierarchical members, section 6.5). A deciding orbit is scored when every one of its planned neighbours has a result.
- **Technical failure; abstention; prediction failed.** An orbit is a technical failure when a planned neighbour has no result when its stage is over. A form abstains on an orbit when the library returns a result without a radius of the two forms. A prediction failed when the prediction worker raised an error before a result existed (section 3.5).
- **Evaluation; decided.** Each bar that reads a predicted radius is evaluated five times, with five sets of radii (section 7.1). A bar is decided when all five evaluations fall on one side.
- **Bar; word; class; level; pattern; mark.** A bar is a threshold fixed before the test. The word of a form on a set is the entry of the word table of section 9.1; its class is one of "out", X, O-, O?, O+. A set has a level for a form when its class is not "out". A pattern is the fixed sentence about the families that played no part. The mark for transfer is the registered condition under which the campaign names a form as its rule.
- **Not seen; blind; pilot; freeze; seal; anchor.** A family is not seen when no neighbour of a test orbit was run, no candidate radius was computed and no prediction was compared with an outcome before the freeze. "Not seen" does not mean that no outcome of the family was known: pilot neighbours of other orbits of the families of N2 and N3 were measured before the freeze (section 5). Blind means computed without any candidate radius. A pilot is a blind measurement of neighbours, before the freeze, on orbits that belong to no test list. The freeze is made when the SHA-256 of the manifest of the test is entered in `LOGBOOK.md` in its registering line (section 13.2). A seal is the checksum that fixes the predictions of a set before any of its neighbours is run. The anchor is the file that holds all seals; its checksum is logged before the neighbour runs.
- **Hindsight.** Read off outcomes that were known when the number or the form was chosen.
- **Design scout.** The exploratory work of the design run of round 4 (entry 25): code that computed candidate forms on development orbits, and 259 orbits of candidate families on which blind quantities only were computed (lock section 13); those orbits are excluded from every list.
- **The development sets; names of the development record.** The six test sets of round 3, which are development data since entry 24, are named A (the opened family), D (`roadmap_case1`), C2 (`roadmap_case2`), L (elliptic Lagrange solutions), H (retrograde hierarchical orbits, `hier114`) and U (prograde hierarchical orbits); `PROTOCOL_ROUND3.md`, sections 6.2 to 6.7, describes the family of each. The earlier development sets are named devA, devD, devC2, devC2p, devR2b (37 orbits of equal masses, measured over 300 or 382 periods), devL and devH. "The opened family", `roadmap_case1`, `roadmap_case2` and `hier114` are the family names of the development record; this text uses them as names and does not describe the families.
- **Labeller A; the frozen preparation; twist status.** Labeller A is the frozen program `src/rfi/labels.py`, which decides linear stability in double precision from the orbit alone. The frozen preparation is the frozen code of round 3 that refines the stored state of a record and computes the quantities that the rule reads (stability angles, Krein signs, twist). The twist status is "ok" when the frozen twist calculation ran and passed its own error checks (`PROTOCOL_ROUND3.md`, sections 2 and 3.2).
- **Letters used for more than one thing.** Labeller A decides linear stability; label A and label B are two samplings of the outcome label in the gate (section 5.2). K is a control set and also the number of circuits of a primitive orbit. C is a bar, a pattern, a model of simulation S8 and a null of simulation S3; C0 is the best single radius. [N1] and [N2] in the H2 sentence are counts, not sets.
- **Development orbits; stand-in.** Development orbits are the orbits measured in rounds 1 to 3, the six test sets of round 3 included; 855 of them are linearly stable and in scope, and 446 are linearly unstable. A stand-in is a development set, or a made-up orbit of a seen family, used in the place of a test set in a rehearsal or a simulation.
- **CPU hour.** One hour of computing time of one processor core.

## 3. The two forms, the rule text and the library

### 3.1 Which files are authoritative

**The text governs** (entry 26, decision 2). Both forms are defined in words and formulas by `experiments/132_round4_rule/RULE_TEXT_ROUND4.md`, SHA-256 `6b08080058233e169f294f9169b7283d13c2f8249d03df922f0bcf37069a1125` (the text as amended by rule amendment 1). They are computed by the library `experiments/132_round4_rule/r4_rule.py`, SHA-256 `6f0c8e87d1cdefdc9433aa9da198635800ad6ca29846c3d73cdf66237e72e360`, version string "r4_rule 1.1 (27 December 2026)", entry point `predict(orb, twist, K, m)`, in which K and m have no default. Both checksums are those of the lock (section 2), and the freeze manifest lists both files.

**Rule amendment 1** (entry 27, decision 7; entry 28) was made before the lock was registered, so that no rule file changes while pilots run. The text has 31 marked places, [A1.1] to [A1.31]: 27 added sentences, each of which states what the library does where the text was silent or could be read two ways, and 4 replacements of wording that was untrue or had become untrue. No step and no constant changed. The library was repaired where it departed from the text: no text and no truth value is read as a number; a K or an m that is not a whole number makes both forms abstain; the defaults K = 1 and m = (0, 0) are gone. Shown by the agent of the amendment, on development data: 0 of 89,775 cells of the stored table of the 855 development orbits and 0 of 3,384 cells of the table of the 24 stand-in orbits differ between library version 1.0 and version 1.1 (entry 28; record in `experiments/132_round4_rule/README.md` and in the kept copy of the agent's scratch folder, `notes/21_support_freeze_prep/rule_amend_scratch_of_build_1c/`).

**Changes after the lock** (entry 26, decision 14). After the lock the rule text may be changed only by a clarification under which the library and its predictions on the 855 development orbits and the stand-ins are unchanged, or by a repair of the library where it departs from the text as locked; each such change is listed in `ROUND4_FREEZE_NOTES.md` with its reason. None had been made when this text was written.

### 3.2 The two forms

| | Form R (printed first) | Form V |
|---|---|---|
| Predicted radius | P_R = min(rho_geo, 1.41 / E_perp) | P_V = min(rho_res, 1.41 / E_perp) |
| Resonance lines counted | every line of order at most 4 of the primitive orbit | the same lines, with the sign-definite lines left out |
| Fraction of the way to a line, by order 1, 2, 3, 4 | 0.25, 0.25, 0.5, 1 | 0.25, 0.25, 0.25, 0.25 |
| Cap | 1.41 / E_perp, the same for both forms | |
| Standing | every constant of round 3; the only one of the two that was fixed before set U of round 3 was measured | two changes chosen in hindsight with all development families in view; the sign rule was found on set U; no prospective result before this test |

In plain words. A slightly displaced neighbour of a linearly stable orbit circles it with two rhythms. The twist says how these rhythms shift as the displacement grows. The forms take the places where a whole-number relation between the shifted rhythms holds (the resonance lines) as the places where the forms expect regular motion to end. The base radius of a form is the distance at which half of all neighbours of the cloud have come a fixed fraction of the way, measured in action, to the nearest line that the form counts. The excursion E_perp measures, per unit of rho and to lowest order, how far the shape of the triangle of a neighbour moves from the shape curve of the orbit; the cap 1.41 / E_perp is the distance at which that movement reaches the constant 1.41 for half of the neighbours. The predicted radius is the smaller of the two. The cap is an empirical limit with one tuned constant; no mechanism is claimed for it, and both base radii are empirical as well (rule text, step R4-10).

The definition in full is sections 2 to 4 of the rule text: the phases (step R4-2), the states and the flow matrix along the orbit (R4-3), the two mode vectors (R4-4), the reduced normal space and its projector (R4-5), the rays (R4-6), the lines and their classes (R4-7), the level of a ray, the level rule and the two base radii (R4-8), the excursion (R4-9), the two forms (R4-10), the comparator rho_S2 (R4-11), two flags (R4-12) and the second cloud (R4-13). An independent researcher needs that text, the format of a preparation row (its section 2.1) and nothing else to write a second code; the second code of section 7.3 was written in that way.

### 3.3 The cloud and the constants

**The cloud is fixed by the text and names no basis.** Each direction is the projection of a text-fixed vector of twelve normal numbers onto the reduced normal space of the orbit at its phase: the displacements that keep the centre of mass, the mean velocity, the energy and the angular momentum to lowest order and are orthogonal to the flow direction and to the rotation direction. The twelve numbers of a ray come from a counter put through three multiply-xor-shift steps (rule text, step R4-6). The registered cloud has seed 1. A second cloud, with seed 2 and everything else unchanged, gives a second pair of radii, which is the fifth evaluation of section 7.1.

| Constant (lock section 2; rule text section 5) | Value |
|---|---|
| phases along the orbit; fine time steps behind them | 2,048; 32,768 |
| directions per phase; seed of the registered cloud; seed of the second cloud | 1,024; 1; 2 |
| generator of the directions | a counter put through three multiply-xor-shift steps with the constants 9E3779B97F4A7C15, BF58476D1CE4E5B9, 94D049BB133111EB and the shifts 30, 27, 31; twelve uniform numbers per ray, turned into twelve normal numbers and projected onto the reduced normal space |
| share that defines a level; factor of the level rule | 1/2; (1 - 1e-12) |
| largest order of a line | 4 |
| cap constant | 1.41 |
| shape directions per phase; turning-point floor; turning points above which an orbit is reported apart | 180; 1e-6; 8 |
| largest admitted eigenvalue miss; rank rule of the reduced normal space | 1e-4; smallest singular value at most 1e-9 times the largest |
| shares and factor of the flag "ill-conditioned" | 0.45 and 0.55; 1.5 |
| integrator tolerance of the library | 1e-18 |

Nothing is tuned for round 4. Section 5 of the rule text says where each constant comes from: the fractions of form R and the cap constant 1.41 are those of round 3 (the fractions tuned on the family of set A of round 3, the cap constant on 24 elliptic Lagrange orbits); the fraction 0.25 for every order and the sign rule of form V were chosen in hindsight on the development sets.

**K and m** are not in the preparation row. The pipeline forms them by the three calculations of round 3 (the frozen function `r3_predict.primitive`, imported and not copied; the numbers of those calculations stand in Appendix A under `rule.primitive_orbit`) and hands them to both codes. When the three calculations disagree, K and m are handed over as "no value", both forms abstain (case 3 of the rule text), and the orbit is counted.

**Flags of the rule text.** There are three: "the cap is the smaller radius" (one per form; 1 when 1.41 / E_perp is strictly below the base radius); "a sign-definite line carries the level of rho_geo" (one per orbit); and "ill-conditioned" (one per form; the radius read at the share 0.55 is more than 1.5 times the radius read at the share 0.45). A flagged orbit stays in every statistic.

**The comparator rho_S2** is the closed form of rounds 1 and 2 as round 3 registered it (rule text, step R4-11). It is read against the bars with no verdict (section 8.9).

**What the library has been shown to do** (development orbits only; hindsight; no verdict; lock section 2). It returns the numbers of the design scout to a relative 2.95e-14 on 855 development orbits. Three bases in the place of the projector change a radius by 4.7e-12 at most. An integrator tolerance of 1e-15 and a starting state changed by a relative 1e-13 change P_R and P_V by 1.1e-05 at most. The second cloud differs from the first by 0.48 % at most. On the 512 in-scope orbits of round 3 no set statistic of form R differs from that of the registered radius of round 3 by more than 0.010.

### 3.4 The rule

For each form, with P the radius of that form:

> At least half of a cloud of neighbours at distance rho from the orbit is regular over 2,000 periods exactly when the orbit is linearly stable, in scope, and rho <= P.

A distance equal to P counts as "regular". A linearly unstable orbit gets "not regular" at every distance; no radius is computed for it, and the pipeline writes 0 into every radius column. For a linearly stable orbit out of scope the rule makes no statement.

**Which form the campaign names at the end** was fixed by entry 25, decision 2: if exactly one form reaches the mark for transfer (section 9.6), that form; if both, form V; if neither, none.

### 3.5 Abstentions, and "prediction failed"

**Both forms abstain together.** They share their inputs, the lines and the cap. Section 4.2 of the rule text lists 24 numbered ties and undefined cases with what is done in each; the cases that end in an abstention are 1 (an entry of the preparation row is missing or is not a finite number), 2 (a Krein sign that is not +1 or -1, or an action unit that is not positive), 3 (K and m have no agreed value or are not whole numbers), 4 (the stored angles are not eigenvalue angles of the record: an eigenvalue miss above 1e-4), 8 (the reduced normal space is not defined at a phase), 9 (a ray without a direction), 10 (the orbit sits exactly on a resonance line of order 4 or less), 15 and 16 (the cap is not defined). The text adds one reason without a case number, "a non-finite state or flow along the orbit" (sentence [A1.23]), which is counted under that name. An orbit to which more than one case applies is counted under the first of them in the order 1, 2, 4, 8, 3, 9, 10, 15, 16. A form is never infinite: an infinite base radius ("no limit found") gives the cap. If the second cloud gives no value while the registered cloud does (case 22), the forms keep their values; section 7.1 says what the fifth evaluation does then.

**What an abstention means in the test.** A selected orbit on which the forms abstain stays in its set. It has no x, is left out of the medians and half widths, and counts as wrong on each of its near pairs, for both forms (section 8.7).

**"Prediction failed" is not an abstention.** It is an error raised before a result is returned. The lock (section 5, 4.8) names the library and the frozen functions that form K and m. The pipeline's reading, accepted by entry 33, decision 12: an error raised anywhere in the prediction worker of stage 1 counts as "prediction failed", also one raised after the library returned (in the level shift or in a strata column). No neighbour exists at stage 1, so the case cannot depend on an outcome. A candidate whose prediction failed leaves the walk, which takes the next candidate; unless labeller A found it linearly unstable, it counts in the 5 % rule of section 8.7 for both forms; every such orbit is reported with its error text.

**Case 6 against case 4, a recorded limit** (entry 28, decision 4). On a row whose stored angles are not eigenvalue angles of its record, rounding decides between "prediction failed" (case 6) and "abstain, case 4". The largest eigenvalue miss on the 879 development and stand-in orbits is 7.0e-07, far below the limit of 1e-4. In the test the library's status decides how an orbit is treated. An orbit on which library and second code differ in status is flagged and listed; the flag changes no statistic.

**Cases that did not occur in development** (rule text section 4.2). On the 855 development orbits and the 24 stand-in orbits the library met none of the cases that end in an abstention or in "prediction failed". The flag "ill-conditioned" was 1 for form R on 8 and for form V on 6 of the 855 development orbits. The branches of the cases 10, 15 and 17 and of sentence [A1.23] were not run through the whole prediction.

## 4. The scope condition, the outcome label, the measured radius, the ladders

### 4.1 The scope condition (that of `PROTOCOL_ROUND3.md` section 4, unchanged)

An orbit is in scope when all five hold, computed from the orbit alone:

1. it is linearly stable by the frozen labeller A;
2. its twist status, from the frozen preparation, is "ok";
3. it does not sit exactly on a resonance line of order 4 or less of the primitive orbit;
4. both stability angles, as stored, are at least 0.003 away from 0 and from 1/2;
5. the slower rhythm makes at least 20 turns in 2,000 periods: 2,000 x min(omega_j, 1 - omega_j) >= 20 for both j.

A short-horizon orbit meets conditions 1 to 4 and not 5. **Readings that the pipeline takes** (entry 33, decision 11; `README_stages.md` section 7): the verdict of labeller A that decides is that of the state which the frozen preparation uses, and the verdict of the stored record is carried beside it; condition 3 is formed with the K and m of each of the three calculations of round 3 and holds only if it holds for all of them. The rule is silent on linearly stable orbits out of scope; their number per set is printed (section 9.3).

### 4.2 The outcome label (label v2 as frozen, for every set)

`experiments/100_label_repair/label_v2.py`, SHA-256 `461b7ceca9630bbf043be6a8d9a024ac53eb2a0d5c8b932e316de9b81d0095ce`, the variant of the label that round 3 froze (named candidate "c" there, with its two constants c_l = 3 and g = 3), unchanged since round 3 (entry 25, decision 6). A neighbour is regular at a horizon of N periods when all four hold:

1. it reaches N periods without a close approach (a pair distance below 0.01 times the smallest pair distance of the orbit), an escape, or the step limit (more than 400 times the orbit's own steps in one chunk of 4 periods);
2. its relative energy error is at most 1e-9;
3. its chaos indicator MEGNO (an indicator computed along the run that keeps growing when nearby motions separate exponentially; this description is from memory and was not checked against a source) is finite and at most 3;
4. its stored excursion over the N periods is at most 3 times its linear excursion: the same excursion measurement applied to the orbit plus the neighbour's starting displacement moved by the linearised flow, over the leading P* periods, where P* = N if mu^N <= 3 and otherwise floor(ln 3 / ln mu), at least 1 (mu: the largest multiplier modulus of the orbit).

The excursion is the largest distance, over 16 sample times per period, of the neighbour's shape (the three pair distances divided by the scale ell) from the shape curve of the orbit. No part of the label depends on a pilot outcome. A neighbour that ends in an escape, a close approach, the step limit or an energy error above the limit has a result, and its word is "not regular". **A stated property of the label:** it becomes stricter as the horizon grows, because the chaos indicator has more time to cross its limit (section 10).

### 4.3 The neighbour runs

- **Sampler and runs (frozen since round 1; `PROTOCOL_ROUND3.md` 5.1).** `rfi.neighbourhood.sample_neighbour`. Neighbour k of rung number j of an orbit is fixed by (base seed 20261224, orbit id, j, k); the orbit ids of round 4 are new, and rung number j is the index of the rung in the test ladder of the set, the lowest rung having the number 0. A phase is drawn uniformly along the orbit and a direction uniformly on the unit sphere of the reduced normal space; the displacement is then moved onto the energy and angular-momentum level of the orbit. The correction that this takes, divided by rho, is the level shift of the draw. Integration with the run settings of `experiments/080_lockbox/config_lockbox.json` (SHA-256 `ca2bcb71238e4f7229af1fdd873e8f8b5671f0801e2685abe0547d90c7442c92`), tolerance 1e-18.
- **Horizon and counts.** 2,000 periods; 32 neighbours per rung. The frozen worker also reads every run at 1,000 periods; no bar reads that.
- **Re-check.** Every neighbour whose index k is a multiple of 8 is run again at integrator tolerance 1e-15. It changes no label and carries no bar; the number of re-checked neighbours whose label changes between regular and not regular is written to `tables_meta.json` and to the analysis file of the set.
- **Complete.** An orbit is complete when every planned neighbour has a record on its rung and no record lacks the linear excursion that the label needs. An orbit that is not complete when its stage is over is a technical failure (section 8.8).

### 4.4 The measured radius rho_50 (frozen `rfi.neighbourhood.regular_radius`)

Going up the ladder, the lowest pair of consecutive rungs (a, b) with a share of at least 1/2 at a and below 1/2 at b gives rho_50 = exp(log a + t (log b - log a)), with t = (share(a) - 1/2) / (share(a) - share(b)); code 0. A share below 1/2 at the smallest rung: rho_50 = smallest rung / 3, code -1 (censored below). A share that never falls through 1/2: rho_50 = largest rung x 3, code +1 (censored above). The analysis forms rho_50, its code and the near pairs again from the table of shares and compares rho_50 and its code with the table of the stages (agreement to a relative 1e-9 and equal codes; the table of the stages holds no near pairs). The bars read the values of the analysis; the horizon plan, which is formed earlier, reads the value of the stages. A difference is printed as a warning, and the analysis goes on with its own values. **Such a warning is a deviation: it is recorded in `LOGBOOK.md` before the analysis of that set is read** (entry 34, point 12; section 13.6). The console output of every start is kept, in the folder of the manifest checks, and before anything else of an analysis file is read, its key `rho50_check_against_table` is printed and looked at (entry 35, decision 7; section 13.3).

**Flags on a measured orbit,** which leave the orbit in every statistic: "tail" (a share above 0.1 at the top rung); "re-crossing" (a share of at least 1/2 again above the crossing pair; for a radius censored below, the flag is 1 when any rung has a share of at least 1/2, and for a radius censored above it is 0); "large displacement" (per form: 1 when the median level shift over the 32 draws at the rung nearest the predicted radius in log distance, the lower rung on a tie, is above 0.05); "ill-conditioned" (section 3.3); "second code beyond T_text" (section 7.2).

### 4.5 The ladders

| Set | Rungs | Ladder | Source |
|---|---|---|---|
| K | 17 | 1e-05, 1.78e-05, 3.16e-05, 5.62e-05, 0.0001, 0.000178, 0.000316, 0.000562, 0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0562, 0.1 | the ladder of set L of round 3 (lock 9.3) |
| U4 | 23 | 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00422, 0.00562, 0.0075, 0.01, 0.0133, 0.0178, 0.0237, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562 | the ladder of set U of round 3 from 1e-4 (lock 9.3) |
| N2 | 11 | 0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0562, 0.1, 0.178, 0.316, 0.562 | the ladder rule applied to the pilot of N2 (section 5.3) |
| N3 | 14 | 0.000316, 0.000562, 0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0562, 0.1, 0.178, 0.316, 0.562 | the ladder rule applied to the pilot of N3 (section 5.3) |

The ladders of K and U4 stand in the config. The ladders of N2 and N3 are read by the pipeline from the pilot's ladder file `results/133_round4_pilot/pilot/ladder_result.json`, which the config names with its SHA-256 `19187c76ad20de42ad5b93f4fdf57f2d6b06d4f159562c2df3c5fa26cd59facb` (entry 31); of that file the pipeline uses the family names and the ladders and nothing else; the file is loaded whole, so the 32 pilot radii that it holds pass through the process and are used by no code. For N1 the file holds no ladder.

## 5. The pilots and the gate: what was run under the lock

### 5.1 What a pilot is, and the starts

A pilot is a blind measurement of neighbours on orbits that belong to no test list. The lock (sections 8 and 9) fixed, before any pilot neighbour was run, which orbits are pilot orbits, what a pilot may compute, the gate, the ladder rule and the cost rule. A pilot may change the ladder of its family and the cost plan, and the gate may keep set N1 out of the test. A pilot changes nothing else: no bar, no set, no selection, no part of the label or of the scope.

- **Pilot orbits.** Per family, from a pilot list of its own stream (streams 21, 22, 23 for N1, N2, N3): 16 in-scope orbits (N2: not hierarchical) and the first 2 linearly unstable orbits met. Eight of the 16 are plain draws of the pilot stream. Eight are edge draws, in which one label, taken in turn, is set to the value at 5 % or at 95 % of its range. In N2 the in-scope hierarchical orbits met on the way, at most 4, are measured as well; there were 2. K and U4 have no pilot: their ladders come from round 3, and no neighbour of a K or U4 candidate is run before the freeze. The selected orbits are named in `results/131_round4_families/pilot_selection.json` and in lock section 8.1. No pilot orbit is in a test list, and no test list shares a mass triple with a pilot list (checked again by the audit, section 14).
- **What a pilot computed** (lock 8.2). The blind quantities of the orbit; the level shift of every draw; neighbour runs with every part of label v2, read at 1,000 and at 2,000 periods, on a pilot ladder of 24 rungs in quarter decades from 1e-6 to 0.562 with 16 neighbours per rung; the share per rung; rho_50; CPU time. Every neighbour whose index is a multiple of 4 was run again at integrator tolerance 1e-15.
- **What a pilot may not compute or keep.** Any candidate radius (rho_geo, rho_res, E_perp, rho_S2, form R, form V or another); any score built on the twist; any comparison of a prediction with an outcome.
- **Pilot code.** `experiments/133_round4_pilot/`, built before the lock, covered by the lock's checksum list and tested on development orbits only.

**The starts** (entries 30 and 31; each through `experiments/138_round4_pilot_runs/start.sh`, written by the coordinator after the registration for the procedures of entry 29). Before each start the 136 files of the lock's checksum list were checked (136 of 136 OK) and the SHA-256 of the lock on disk was compared with the registered one; the outputs are kept under `results/133_round4_pilot/pilot/_starts/`. The lock allows each entry point at most three counted starts and at most three starts ended from outside; a start with `--stage prep` integrates no neighbour and is not counted (entry 28, decision 2).

| Start (GMT) | Command | Counted | Ended | Exit code |
|---|---|---|---|---|
| 19:30:19 | `p4_run.py gate --stage prep --workers 8` | no | 19:30:24, by the program | 0 |
| 19:30:33 | `p4_run.py gate --workers 8` | yes, start 1 of at most 3 | 19:56:29, by the program | 0 |
| 19:56:36 | `p4_gate.py` | the one run of this part | 19:56:37 | 0 |
| 19:57:18 | `p4_run.py pilot --family N2 --stage prep --workers 8` | no | 19:57:21, by the program | 0 |
| 19:57:30 | `p4_run.py pilot --family N2 --workers 8` | yes, start 1 of at most 3 | 20:13:25, by the program | 0 |
| 20:13:32 | `p4_run.py pilot --family N3 --stage prep --workers 8` | no | 20:13:35, by the program | 0 |
| 20:13:38 | `p4_run.py pilot --family N3 --workers 8` | yes, start 1 of at most 3 | 20:31:49, by the program | 0 |
| 20:32:00 | `p4_ladder.py` | one run | 20:32:00 | 0 |
| 20:32:04 | `p4_cost.py --orbits-n1 72 --orbits-n2 84 --orbits-n3 80` | one run | 20:32:05 | 0 |
| 20:32:05 and 20:32:27 | `p4_predict_dryrun.py --family N2 --workers 4`, then `--family N3` | one run each | 20:32:27 and 20:32:45 | 0 and 0 |

These are 11 starts. No start was ended from outside. The rest of the N1 pilot, the second part of the gate and the dry run of N1 were not started, because the gate was not met. No pilot entry point was started after the ladder script.

### 5.2 The horseshoe gate

The first two in-scope pilot orbits of N1 decided whether set N1 is run. The gate has five criteria, a to e, fixed in lock section 8.3 before any pilot neighbour was run. They concern whether label v2 and the frozen run settings can be used; none reads where a radius lies, and the gate does not ask that any neighbour be regular. They were read at 2,000 periods on 768 neighbours (2 orbits, 24 rungs, 16 neighbours each) and on 192 re-check runs.

| Criterion | What is counted (lock section 8.3) | Fails from | Of |
|---|---|---|---|
| a | neighbour records that lack a field that label v2 reads | 1 | 768 |
| b | neighbours on which label A and label B differ | 16 (more than 2 %) | 768 |
| c | runs that end at the step limit | 8 | 768 |
| d | neighbours that miss the energy condition (relative energy error above 1e-9) and meet every other condition of "regular" | 8 | 768 |
| e | neighbours run again at integrator tolerance 1e-15 that change between regular and not regular | 2 | 192 |

**Criterion b failed: the count was 19 of 768, and the criterion fails from 16.** The other four criteria did not fail. By entry 33, decision 14, this text gives for set N1 the criterion that failed with its numbers and nothing more: the counts of the other four criteria and the further counts of the gate script stand in `results/133_round4_pilot/pilot/N1/GATE_RESULT.md` and in entry 30 and are not repeated here. This narrow text stands (entry 34, point 13).

Label A is label v2 as frozen, with the excursion and the linear excursion sampled 16 times per period. Label B is the same label with both sampled n times per period, n = 16 times the smallest whole number at least R, where R is the stored number of revolutions of the light bodies in one period; nothing else of the label differs. Label B is a diagnostic of the pilot and is never the label of a test. The limit of criterion b, more than 2 % of the neighbours, and its consequence were fixed in the lock before the run.

**The registered consequence** (lock section 8.3, in its words): "if a criterion fails, set N1 is not run; protocol and report say so with the criterion and its numbers; nothing is said about the horseshoe family. No part of the label, scope or bars changes". Accordingly: set N1 is not run; the slot {criterion} of the fixed sentences reads "criterion b: 19 of 768, fails from 16"; label v2 stays the label of every set that is run; and a form can reach the mark for transfer on N2 alone, with the words "on one family only" (section 9.6). `GATE_RESULT.md` has the SHA-256 `2d3a30b71657fbcf9b2b521ee2d3a3012dbed2ba5b54511682a961775c6368c3`. The gate result file `gate_result.json` has the SHA-256 `b6233551954337a996bba9ea064bc125a1b889dc5fb79d6d3da6ef34a15a00ae`.

**How the pipeline carries the gate.** The pipeline reads no gate file. The config holds `sets.N1.gate.met = false` and the criterion text; the code checks the text against the three forms of lock section 6 and against the whole numbers of the gate table, and the config check before the freeze compared it letter for letter with the text of entry 30. Every stage of N1 writes the one file `N1/not_run.json` and ends; the N1 test list is not opened.

### 5.3 The ladder rule and the test ladders of N2 and N3

**The rule** (lock section 9.1; applied by `p4_ladder.py` without judgement). Input, per family: for each of the 16 in-scope pilot orbits (N2: not hierarchical) that has a result at every planned pilot neighbour, the measured radius rho_50 and its code, read at 2,000 periods on the pilot ladder with 16 neighbours per rung.

1. Grid: g_j = 10^(-j/4) rounded to three significant digits, for j = 1 to 24: 0.562, 0.316, 0.178, 0.1, 0.0562, 0.0316, 0.0178, 0.01, 0.00562, 0.00316, 0.00178, 0.001, 0.000562, 0.000316, 0.000178, 0.0001, 5.62e-05, 3.16e-05, 1.78e-05, 1e-05, 5.62e-06, 3.16e-06, 1.78e-06, 1e-06. The pilot ladder is all 24 values.
2. Let I be the radii with code 0. If I is empty, the test ladder is the pilot ladder.
3. a is the smallest and b the largest value of I.
4. Lowest rung: 1e-06 if any pilot radius has code -1; otherwise the largest g_j with g_j <= a / 10, and 1e-06 if there is none.
5. Top rung: 0.562 if any pilot radius has code +1; otherwise the smallest g_j with g_j >= b x 10^0.75, and 0.562 if there is none.
6. The test ladder is every g_j from the lowest rung to the top rung, both included.
7. The comparisons are made in double precision on the rounded grid values. No other quantity enters: no level shift, no share at a rung, no label of an orbit, no cost.

**The outcome** (`results/133_round4_pilot/pilot/LADDER_RESULT.md`, written 20:32:00 GMT; the radii below are registered pilot outputs, printed as that file prints them).

| | N2 | N3 |
|---|---|---|
| In-scope pilot orbits; with a result at every planned neighbour; left out | 16; 16; 0 | 16; 16; 0 |
| Radii with code 0; code -1; code +1 | 16; 0; 0 | 16; 0; 0 |
| a; b | 0.0178; 0.0825237 | 0.0046386; 0.0681016 |
| a / 10; b x 10^0.75 | 0.00178; 0.464065 | 0.00046386; 0.382964 |
| Test ladder | 11 rungs, 0.00178 to 0.562 | 14 rungs, 0.000316 to 0.562 |

| Pilot orbit of N2 | rho_50 | Code | Pilot orbit of N3 | rho_50 | Code |
|---|---|---|---|---|---|
| `r4n2-E001` | 0.0316 | 0 | `r4n3-P007` | 0.0421417 | 0 |
| `r4n2-P002` | 0.0510577 | 0 | `r4n3-P008` | 0.0121192 | 0 |
| `r4n2-P003` | 0.0562 | 0 | `r4n3-E008` | 0.01 | 0 |
| `r4n2-P005` | 0.0707688 | 0 | `r4n3-P009` | 0.0681016 | 0 |
| `r4n2-P006` | 0.0421417 | 0 | `r4n3-E010` | 0.0046386 | 0 |
| `r4n2-P007` | 0.0599161 | 0 | `r4n3-E011` | 0.0296477 | 0 |
| `r4n2-E007` | 0.0510577 | 0 | `r4n3-E023` | 0.00562 | 0 |
| `r4n2-P008` | 0.0500872 | 0 | `r4n3-E024` | 0.0562 | 0 |
| `r4n2-E009` | 0.046386 | 0 | `r4n3-P025` | 0.0486658 | 0 |
| `r4n2-P010` | 0.0697566 | 0 | `r4n3-P027` | 0.0500872 | 0 |
| `r4n2-E010` | 0.0649086 | 0 | `r4n3-E027` | 0.016169 | 0 |
| `r4n2-P011` | 0.0439109 | 0 | `r4n3-E029` | 0.0316 | 0 |
| `r4n2-E013` | 0.0178 | 0 | `r4n3-P032` | 0.0205464 | 0 |
| `r4n2-E016` | 0.0354566 | 0 | `r4n3-P034` | 0.0522974 | 0 |
| `r4n2-E018` | 0.0825237 | 0 | `r4n3-P036` | 0.0316 | 0 |
| `r4n2-E019` | 0.0472848 | 0 | `r4n3-E036` | 0.0316 | 0 |

**The median level shift of the pilot draws per rung** (256 draws per rung and family; printed as the lock asks; level shifts move no rung).

| Rung | N2 | N3 | Rung | N2 | N3 |
|---|---|---|---|---|---|
| 1e-06 | 5.76e-07 | 1.2e-06 | 0.001 | 0.000593 | 0.00124 |
| 1.78e-06 | 1.05e-06 | 2.29e-06 | 0.00178 | 0.000835 | 0.00225 |
| 3.16e-06 | 1.71e-06 | 3.87e-06 | 0.00316 | 0.00182 | 0.00386 |
| 5.62e-06 | 2.96e-06 | 7.28e-06 | 0.00562 | 0.00318 | 0.00653 |
| 1e-05 | 5.93e-06 | 1.11e-05 | 0.01 | 0.00529 | 0.013 |
| 1.78e-05 | 1.02e-05 | 2.32e-05 | 0.0178 | 0.00956 | 0.0219 |
| 3.16e-05 | 1.73e-05 | 3.76e-05 | 0.0316 | 0.0162 | 0.0416 |
| 5.62e-05 | 3.04e-05 | 6.86e-05 | 0.0562 | 0.0302 | 0.0686 |
| 0.0001 | 6.34e-05 | 0.000129 | 0.1 | 0.0527 | 0.107 |
| 0.000178 | 0.000101 | 0.00022 | 0.178 | 0.099 | 0.206 |
| 0.000316 | 0.000175 | 0.000427 | 0.316 | 0.169 | 0.312 |
| 0.000562 | 0.000295 | 0.000693 | 0.562 | 0.258 | 0.436 |

The lowest rung at which the median level shift is strictly above 0.05 is 0.1 for N2 and 0.0562 for N3. At and above these rungs a neighbour is not a small displacement of the orbit in the sense of the sampler: the correction onto the energy and angular-momentum level is more than a twentieth of the distance. The flag "large displacement" of section 4.4 is read per form and per test orbit on the orbit's own 32 draws at the rung nearest its predicted radius; the pilot medians say at which rungs it is to be expected. The qualification of section 9.3 is printed for the flagged orbits.

### 5.4 The cost projection

`results/133_round4_pilot/pilot/COST_RESULT.md` (written 20:32:05 GMT; `cost_result.json` has the SHA-256 `d06d5fc6b06a07e51c28fb5c874f9d00cf743e57ab713c7824f95896a8a19cec`). The formula is that of section 12; the ceiling is 240 CPU hours.

| Family | Pilot runs on the rungs of the test ladder | Mean CPU seconds per run | Rungs | Orbits measured | Run |
|---|---|---|---|---|---|
| N1 | 0 of 0 planned | 0.000 | 0 | 72 | no: the gate is not met |
| N2 | 3,520 of 3,520 planned | 0.669 | 11 | 84 | yes |
| N3 | 4,032 of 4,032 planned | 1.066 | 14 | 80 | yes |

| Main N1 | Main N2 | Main N3 | Main K | Main U4 | Re-check | Long N1 | Long N2 | Long N3 | Stage 1 and second code | Projection (CPU hours) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.0 | 5.5 | 10.6 | 3.0 | 6.5 | 3.3 | 0.0 | 17.8 | 28.4 | 5.0 | **80.1** |

**No cut is triggered:** 80.1 CPU hours is below the ceiling of 240. The config holds an empty list of cuts made before the freeze. Wall time at the measured 8.4 CPU hours per wall hour: about 9.5 hours. The plan of the lock, 192.5 to 196.2 CPU hours, assumed that N1 is run.

### 5.5 The prediction dry run

Entry 25, decision 8, allows the prediction code to be run on pilot orbits with every radius discarded inside the worker; only the id, "ran" or "raised an error", and the CPU time leave it. N2: 18 of 20 pilot orbits "ran" and 2 were "not called" (the linearly unstable ones); no error; mean 4.26 CPU seconds per orbit. N3: 16 of 18 "ran", 2 "not called"; no error; mean 4.29 CPU seconds. The audit found that every row of the two dry-run files holds exactly the fields id, outcome, CPU seconds and one describing text; that text is the general text of the pilot ("a blind measurement of neighbours ..."), although a dry run measures no neighbour. No dry run was made for N1.

### 5.6 What the pilots show and do not show

- **Runs** (entry 31). N2: 7,680 of 7,680 main runs and 1,920 of 1,920 re-check runs have a usable record (main runs: 6,004 completed, 755 ended in a close approach, 921 in an escape; 0.806 CPU seconds per main run). N3: 6,912 of 6,912 and 1,728 of 1,728 (5,639 completed, 821 close approach, 452 escape; 1.033 CPU seconds per main run). In the re-check at tolerance 1e-15, 0 of 1,920 (N2) and 0 of 1,728 (N3) neighbours change between regular and not regular.
- **They show** that label v2 and the frozen run settings give a measured radius inside the pilot ladder for every one of the 32 in-scope pilot orbits of N2 and N3 that entered the ladder rule, that the tolerance re-check changes no label there, and what the test costs.
- **They show nothing about either form of the rule.** No radius was predicted for a pilot orbit and nothing was compared.
- **The spread of the pilot radii decides nothing about bar T2.** The smallest and largest pilot radius are 0.0178 and 0.0825 for N2 (0.67 decades apart) and 0.00464 and 0.0681 for N3 (1.17 decades). The order bar T2 reads the range between the 16 % and the 84 % point of the measured radii of the test orbits, not the full span of 16 pilot orbits; entry 32 withdrew the comparison that entry 31 had drawn between the two.
- **Counted by the coordinator from the pilot shares, deciding nothing** (entry 31): of the four linearly unstable pilot orbits of N2 and N3, three have no rung with at least half of the neighbours regular over 2,000 periods, and one (`r4n2-P016`) has 5 of 24 such rungs. The two hierarchical in-scope pilot orbits of N2 have 19 and 20 of 24 such rungs. These are counts on 4 and 2 pilot orbits, on the pilot ladder of 24 rungs with 16 neighbours per rung. They are not a reading of bar W, which is read on the test ladders with 32 neighbours per rung on the orbits that the walks take. Bar W stays as registered.
- **The one further use of pilot radii** is the fixed reading "label rule fitted on pilot orbits" (section 8.9), which the lock registers and which has no verdict.

### 5.7 Calls that were refused before the registration, said for the record

Entry 33, from the audit: before the registration of the lock an agent (`lock-verify`, 14:32 to 14:33 GMT) called the pilot entry points without a rehearsal flag to try the guard: `p4_run.py gate`, `pilot --family N1 / N2 / N3 / K`, `p4_ladder.py`, `p4_cost.py` and `p4_predict_dryrun.py` (each answered "REFUSED ... Nothing was computed"), and `p4_gate.py` with and without `--part b16` (each answered "NOT READY ... No verdict"). At 16:27 GMT the agent `stages` called the driver of the test pipeline with `config_round4.json` twice; both calls were refused, because the freeze does not hold. Nothing was computed or written. By lock section 8.3 a refused call is no start; the table of section 5.1 and the rule "`p4_gate.py` once per part" stand. Lock section 13, point 6, says that the reader of the pilot selection was called once before the lock; it was called more than once, on stored fields only.

## 6. The sets

### 6.1 Streams, generators and lists

- **Streams.** `numpy.random.default_rng([20270104, k])`; row i of a stream is its i-th call `random(width)`. A longer list has the shorter list as its beginning.
- **Lists and labels are served by checksum.** The pipeline reads the stored list files and label files through `r4f_lists.served_checked`, which refuses a list file or a label file with another SHA-256 and a label row that is not of the stored record. It serves the used records in draw order and builds no record again. A record closed by the preparation is served with its stored state; a later stage takes the reference state of such an orbit from the row of its own frozen preparation (lock section 4.1; the counted walks of N2 and of N3 hold one such record each). A rebuild of all lists on this machine gave the stored bytes (`results/131_round4_families/rebuild_check.json`); on another machine this was not tried.
- **Not exercised before the test.** No test, rehearsal or trial has run the branch of the pipeline that reads a round-4 list; its first run is the first stage of the test (section 13.3 holds the hand check that answers this).

| | N2 | N3 | K | U4 |
|---|---|---|---|---|
| Family | co-orbital orbits of the quasi-satellite type of one heavy and two light bodies | planetary-type prograde resonant orbits 2:1, 3:1, 3:2 of one heavy and two light bodies | elliptic Lagrange solutions | prograde hierarchical orbits (the family of set U of round 3) |
| Status (entry 25, decision 3) | not seen; "partial claim" in the words of the lock's table, which the lock does not explain (the hierarchical members of the family are in no verdict, section 6.5) | extrapolation within the construction of set U; in no pattern | seen; control of the pipeline | seen; control for bar C |
| Labels | m_in, m_out (the two light masses), eps_in (the signed eccentricity of the starting ellipse of the inner light body) | the resonance, m_in, m_out, signed eps_in, and two more signs (`sign_out`, `side`) | beta, q, e | q_in, q_out, X |
| Region | m_in, m_out log-uniform in [0.005, 0.05]; abs(eps_in) uniform in [0.25, 0.60]; sign at random | light masses log-uniform in [0.003, 0.03] (2:1 and 3:1) or [0.001, 0.006] (3:2); abs(eps_in) uniform in [0.02, 0.45]; three signs at random; draw i has the resonance number i modulo 3 of (2:1, 3:1, 3:2) | that of set L of round 3: beta uniform in [0.08, 1.25]; log10 q uniform in [-1.5, 0]; e uniform in [0.10, 0.60] | that of set U of round 3: q_in uniform in [0.20, 0.60]; q_out uniform in [0.20, 0.80]; X log-uniform in [3, 9] |
| Stream k; numbers per row | 12; 4 | 13; 6 | 14; 3 | 15; 3 |
| Candidates listed; ids | 400; `r4n2-T0000` to `-T0399` | 1,500; `r4n3-T0000` to `-T1499` | 300; `r4k-T0000` to `-T0299` | 200; `r4u4-T0000` to `-T0199` |
| Generator under `experiments/131_round4_families/` | `fam_n2_quasisatellite.py` | `fam_n3_resonant.py` | `fam_k_lagrange.py` (imports the frozen `lagrange_family.record`) | `fam_u4_prograde.py` (imports the frozen `unseen_family_pro.try_record`) |
| SHA-256 of the generator | `331314992f41578071707ec4e05b052e0d09862a08036ba8e361480243cb9965` | `b1dae8965c7ebe73f7caa693baabf505fcb00612ce25f2d2df1034b89877777f` | `f76350210785c544c6af14f2359273e32fc0489b032f896e184e3fe62e9c37c6` | `55c47d44fd4359b3fa4b2bf143ff9b958146155eee93af9a824a6f59556657c3` |
| List file under `results/131_round4_families/lists/` | `N2_test_records.json` | `N3_test_records.json` | `K_test_records.json` | `U4_test_records.json` |
| SHA-256 of the list | `76e4dd826cba2147a85e4a54312d3c84eb9edc3bad664a32d1efe60365023aa0` | `fbf318f3c191c27360a0d755a76da8796fd7d315e194db8d8a235d734f855c1b` | `dc8692f8849b47c030c7b36a90468a699eeac87bb7a39cd3058151bbdf80153e` | `51c4511812659a7ecf2cce129e2326c25cec627336f26292192658eeb888dab6` |
| SHA-256 of the label file under `labels/` | `853569cf201cdf8bea49da1ead40a5e55324c38e89914e4ae362fd356d33ce34` | `70a4e6478adc0d051f7991b71db9fedb06b369913ca1a91e0bd62df2070d53d4` | `72a7d222b3b8b8c3404ca070f6ead62d5c4ee897ae2517932b02bf784ab0f242` | `9633362e0a5c85aa2a6915c5d9bbf808f5895bd48e8be98aeebf5253e2f2083f` |
| Deciding quota | 64 in scope and not hierarchical | 64 in scope | 32 in scope | 32 in scope |
| Linearly unstable: quota; search limit | 8; 400 | 16; 100 | 8; 40 | 8; 160 |
| Also measured | up to 16 in scope and hierarchical, taken when met before the walk stops, never waited for | | | |
| Ladder (section 4.5) | 11 rungs | 14 rungs | 17 rungs | 23 rungs |
| Horizon list (section 10) | earliest 24 deciding orbits, to 32,000 periods | earliest 24, to 32,000 | none | none |

The generators of N2 and N3 are those of the design scout with no change of arithmetic; on the scout's seeds they give the scout's stored probe orbits bit for bit (`scout_reproduction.json`). `experiments/131_round4_families/README.md`, section 2, describes how a member of each family is built. The shared code is `r4f_lib.py`, `r4f_kepler.py`, `r4f_shoot.py` and `r4f_lists.py`. No list file and no generator module has changed since the first build of the lock.

**Set N1 is not run** (section 5.2). Its list, label file, quotas and other entries stand in lock section 4.2 and in the config, because the pipeline's config check asks for them; no stage opens its list.

**Every set that is run is run through every stage, whatever the others gave.**

### 6.2 The selection: a walk in draw order with quotas

- **Groups.** Stage 1 after the freeze puts every walked candidate in one group, from the orbit alone: in scope; short horizon; linearly stable and out of scope otherwise; linearly unstable; undecided; not closed; not built; preparation failed; prediction failed. Only orbits of the groups "in scope" and "linearly unstable" can be selected; an orbit of the group "short horizon" or "linearly stable and out of scope otherwise" is counted and is never taken. The roles that have a quota are "deciding" (in scope; N2: and not hierarchical), "hierarchical in scope" (N2 only) and "linearly unstable".
- **The walk** (as `PROTOCOL_ROUND3.md` 6.1). An orbit is taken into a role that has a quota while that role is not full. The walk stops at the earliest candidate at which every quota that is waited for is full. A role with a search limit L is waited for only among the earliest L candidates of the list, the candidates that are not built included; its orbits met before the walk stops are still taken. The role "hierarchical in scope" of N2 has the search limit 0: it is never waited for, and its orbits met before the walk stops are taken, up to 16. If the list ends first, the set consists of the orbits taken. There is no filter on labels.
- **Stage 1 decides with what it computes** (entry 33, decision 13). Stage 1 puts every served record through its own frozen preparation. A served record whose state then misses the closure bound goes to the group "not closed", and the walk takes the next candidate; the number of such records is printed. A built candidate that the stored label rows do not serve is counted as "not closed" from the list and is not prepared again.
- **Pools.** The walk is computed in pools of 32 candidates, then 16 more at a time; the pool sizes are fixed numbers, so that the selection does not depend on the number of worker processes. Stage 1 may therefore prepare and predict a few candidates beyond the stop of a walk; their rows enter nothing, are counted in `selection.json`, and stand in no file that the seal covers as a selection. The library is called for every walked linearly stable orbit whose twist status is "ok", also for one out of scope, on which the rule makes no statement.

**The walks as counted from the stored labels** (lock section 4.2; `results/131_round4_families/COUNTS.md`; counted again for the lock by other code). The positions hold if stage 1 after the freeze gives the labels and the closure outcomes that are stored now. The stored scope flags were formed with one calculation of K and m, and stage 1 forms them with the three calculations of round 3; an orbit on which the calculations disagree can leave the scope in stage 1, and the walk then goes further than counted. No computation on a test orbit was made before the freeze to compare the two (entry 33, decision 13). A reviewer of the pipeline counted, on the five stored test label files, 0 of 2,166 labelled rows on which the verdict of the stored record and that of the state used differ (recorded in `experiments/137_round4_test/README.md`, section 10, point 3; no kept script); nobody repeated that count.

| | N2 | N3 | K | U4 |
|---|---|---|---|---|
| Built; closed as generated; closed by the preparation; still not closed; not built | 325; 320; 4; 1; 75 | 1,143; 1,135; 3; 5; 357 | 300; 300; 0; 0; 0 | 200; 200; 0; 0; 0 |
| Used (closed after the frozen preparation) | 324 | 1,138 | 300 | 200 |
| Linearly stable; in scope | 302; 186 | 433; 328 | 55; 55 | 182; 182 |
| Deciding orbits in the list; ratio to the quota | 164; 2.56 | 328; 5.12 | 55; 1.72 | 182; 5.69 |
| Linearly stable and out of scope (the rule is silent on them) | 116 | 105 | 0 | 0 |
| Linearly unstable in the list | 22 (all hierarchical) | 705 | 245 | 18 |
| Candidate at which the deciding quota is full | 150 | 304 | 195 | 34 |
| Candidate at which the linearly unstable quota is full | 199 | 26 | 10 | 102 |
| Candidate at which the walk stops | 199 | 304 | 195 | 102 |
| Orbits that the walk takes: deciding + linearly unstable (+ in scope and hierarchical) | 64 + 8 + 12 | 64 + 16 | 32 + 8 | 32 + 8 |
| Of them records closed by the preparation | 1 | 1 | 0 | 0 |
| Largest multiplier modulus of the linearly unstable orbits that the walk takes | 1.030 to 2.67 | 1.030 to 905 | 1.31 to 15.1 | 1.10 to 2.36 |
| Candidates that stage 1 computes beyond the stop because of the pool size (a reviewer's dry count on the stored labels; return of the review, no kept file) | 9 | 0 | 13 | 10 |

In N3 the 328 in-scope candidates of the list are 155 at 2:1, 73 at 3:1 and 100 at 3:2.

### 6.3 Closure, and the change of membership after the closure rework

A record is used if it closes to 1e-12 after the frozen preparation (section 2). No polishing step was added to a generator, and the bound is not relative to the period (entry 26, decision 1). The first build of the lists had left out every record whose generated state missed the closure bound. The designs had not registered that selection. Entry 26 decided, before any pilot neighbour run and on no measured radius, to follow the designs; all 155 records of the eight lists above the bound went through the frozen preparation, which closed 53 of them (entry 27). No list file changed. The membership of the sets changed once by this rework, on no measured radius: in N2 and in N3, 1 of the 64 deciding orbits is another orbit than under the first build, and the linearly unstable and the hierarchical orbits are the same; K and U4 are unchanged. The figures for set N1 stand in lock section 4.1 and concern a set that is not run. In the sets that are run, the records that stay not closed are few: 1 of 325 built candidates in N2 and 5 of 1,143 in N3. The sets N2 and N3 are selections by numerical closure to that extent; which records the preparation closes can rest on the last digits of an integration (lock section 4.2 gives the largest closure errors observed).

### 6.4 The selection is not blind in its length or in its membership

Entry 25, decision 8, allowed the in-scope candidates of every test list to be counted before the freeze, to size the lists. Labels and scope flags of every used candidate were computed and stored for this (`results/131_round4_families/labels/`; `SELECTION_NOT_BLIND.md`). They fix which candidates each walk takes. Anyone who reads the label files knows the test orbits before the freeze, with their masses, periods, stability angles, Krein signs, multipliers, K and m. The label files hold no neighbour outcome, no twist matrix and no radius of any kind. All test lists met the rule "at least 1.5 times the quota of deciding orbits" at their first length; no test list was lengthened or shortened after its count was seen. The regions are those of the design scout and of round 3; the scout had set them with linear stability data of 259 other orbits in view. Section 14 names who read the label files.

### 6.5 The hierarchical members of N2

**The criterion** (`experiments/131_round4_families/N2_HIERARCHY_RULE.md`, SHA-256 `00a851db69207867f9616c65ae64e72028d53e228d4a6023d2b4981d7c0318ea`; code `n2_hierarchy.py`, SHA-256 `abe5f06fb767b144a48b74040cfdee75b75ad7d510f11fc93feea617042247cd`). Bodies 1 and 2 are the two light bodies and body 3 is the heavy body. The orbit is integrated over one period T at tolerance 1e-18 and sampled at the 4,097 times t_k = k T / 4,096. d_in(t) is the distance of the two light bodies; d_out(t) is the distance of the heavy body from the centre of mass of the two light bodies; h is the smallest sampled value of d_out / d_in. **The member is hierarchical when both hold:** (a) the two light bodies are the close pair, that is, of the three pairs the pair (1, 2) has the smallest value of its largest sampled separation; (b) h > 1, a strict inequality.

The rule reads the masses, the starting state and the period, and nothing else. It was fixed and tested on the scout's probe orbits before the labels of the N2 candidates were computed, and was not changed afterwards. The threshold 1 was not tuned; it is the inequality by which the round-3 generators of sets H and U accept a member. The design left such members out of the deciding orbits because it counted that end of the family with the construction of set H of round 3 at other masses. In stage 1 the flag is formed on the stored record, also for a record closed by the preparation.

**What the count on the stored labels showed.** Of the 324 used candidates of the list, 45 are hierarchical: 22 in scope, 1 linearly stable and out of scope, and 22 linearly unstable. Of the 22 in scope, 14 have a light pair that swings and does not revolve, and 8 a pair that revolves. The deciding candidates have h from 0.343 to 0.939. All 22 linearly unstable candidates of the list are hierarchical, and all 279 used candidates that are not hierarchical are linearly stable. By the counted walk, 12 in-scope hierarchical orbits are met before the walk stops, and all 12 are taken.

**What is measured and what is printed.** Hierarchical in-scope members are measured on the ladder of N2 like every selected orbit, are reported apart, and enter no verdict, no bar, no word and no horizon list. Printed for them: the appended clause of section 9.3 with the median x of each form on them, read with evaluation 1, and the number of their radii inside the ladder. The report shows the division by the turning number of the light pair beside the registered geometric division, with no verdict (entry 26, decision 8). The 8 linearly unstable orbits of the walk, all hierarchical, are measured and printed apart; bar W is "not testable" on N2 for that reason, known in advance, with its own fixed sentence (section 8.5).

### 6.6 Exclusions

Each to a relative 1e-9, checked for the lock and formed again in part by the audit: no candidate of any list has the three masses of one of the 259 orbits on which the design scout computed a stability quantity; no two of the eight lists (five test lists, three pilot lists) share a mass triple; N1, N2 and N3 share no single light mass (the nearest pair, one light mass of an N2 and of an N3 test candidate, agrees to a relative 1.1e-8, which is above the tolerance); K shares no (beta, q, e) with the 480 candidates of the round-3 list of set L, its 8 pilot orbits, 227 development entries or 912 grid points; U4 shares no (q_in, q_out, X) with the 600 candidates of the round-3 list of set U, its 6 pilot orbits or 684 grid and edge points; no list shares a mass triple with one of the 136 stand-in draws of the next paragraph (lock section 4.1). Not compared with K: the benchmark Lagrange records under `data/` and the circular Lagrange orbit of experiment 050 (K has e of at least 0.10).

**The Lagrange stand-ins of the rule library.** To show what the rule library does at light masses, experiment 132 drew 136 elliptic Lagrange orbits with light masses, development orbits of a seen family whose ids begin `r4standin-`. For 24 of them both forms, rho_S2 and the flags were computed, three times (for the first build of the lock, after the library repair of entry 26, and with library version 1.1), and the second code predicted the same 24. Of the 136 draws, 66 lie inside the region of control K; of the 24 with predicted radii, 6 are in-scope orbits inside that region (`r4standin-medium-08`, `-38`, `-51`, `-52`, `-109`, `-121`). None of the 136 is a candidate of K: the nearest draw lies at a relative 0.0207 from a K candidate and at 0.0196 in the unit box of the region. All 136 are on the formal exclusion list (entry 26, decision 11). No neighbour of a stand-in was run. Control K is therefore a seen family in this sense as well: predicted radii exist for orbits of its family and region, though for none of its candidates.

### 6.7 Status clauses

Each set sentence carries the status clause of its set, fixed in lock section 4.3 and printed in Appendix C under the keys `STATUS_CLAUSE.N2`, `.N3`, `.K` and `.U4`. The text that lock section 4.3 fixes for every set is printed by the pipeline as a sentence of its own, "Every set: one body holds at least 0.9 of the mass; one solver, one pipeline, one kind of agent; regions chosen with linear stability data in view. A result reaches systems of one heavy and two light bodies and no further.", after the set sentence, the C sentence or the K sentence of every analysis and once in the conclusion. The lock does not say where this text stands; the place is the pipeline's choice, accepted by entry 33, decision 10.

N3 has its own bars and its own sentence for both forms. It is never called a family that played no part, and it enters no pattern, no mark and no combination sentence.

### 6.8 Strata (written in stage 1; reported, never deciding)

- **All sets:** turns of the slower rhythm in 2,000 periods (20 to 40; more than 40; exactly 40 turns belongs to "20 to 40"); "large displacement" and "the cap is the smaller radius", each per form; Krein signs equal or opposite; "a sign-definite line carries the level of rho_geo".
- **N2:** sign of eps_in; abs(eps_in) below 0.40 or from 0.40; which pair is closest. **N3:** the resonance. **K:** beta from 0.08 to 0.12 against the rest. **U4:** X in 3 to 4, 4 to 5.5, 5.5 to 7, 7 to 9. A label equal to an open band edge goes to the band above it; the band of K, beta from 0.08 to 0.12, includes both of its ends.
- **Registered expectation, hindsight from set U of round 3:** where a sign-definite line carries the level, the median x of form R is positive and larger than on the other orbits of the set; printed with intervals and with no word of agreement. Equal Krein signs hold on 516 of 855 development orbits and do not by themselves predict the misfit of set U; which form the new families favour is not known.

## 7. The five evaluations, the tolerances, the second code

### 7.1 The five evaluations (entry 25, decision 5; lock 5, 4.8)

Every bar that reads a predicted radius is evaluated five times:

| # | Radii |
|---|---|
| 1 | the sealed library radii of the registered cloud (seed 1) |
| 2 | the sealed radii of the second code, which follows the text with seed 1 |
| 3 | the library radii of evaluation 1 times 1 - T_own, that is, times 0.9889 |
| 4 | the library radii of evaluation 1 times 1 + T_own, that is, times 1.0111 |
| 5 | the sealed library radii of the seed-2 cloud |

A bar is **met** when all five evaluations meet it, **not met** when none does, and otherwise **not decided within the recomputation tolerance**. Each T3 word needs all five evaluations. The sentences print the statistic of evaluation 1 with the lowest and the highest of the five. A level stops below an undecided bar and names it; an undecided bar never voids a set.

- **Evaluation 5 without a value.** If the seed-2 cloud gives no value for an orbit while the registered cloud does (case 22 of the rule text; not observed on 879 orbits), evaluation 5 uses the seed-1 radius of that orbit, and the orbit is flagged and counted.
- **Evaluation 2 without a value** (entry 33, decision 9; as built). A form that gives no radius for an orbit in an evaluation abstains there in that evaluation, in either direction: where the second code gives no radius and the library does, the orbit has no radius in evaluation 2, counts as wrong on each of its near pairs there, and is counted in the 5 % rule of that evaluation. A bar can become "not decided" in this way. For membership the library's status decides (entry 28, decision 4): the orbit stays in its set. Such an orbit is flagged, listed and counted, and a second-code prediction that is missing for a selected linearly stable orbit is recorded as a deviation (section 13.6). The pipeline prints no text for this case: it counts such orbits (`second_only_one_code`), stage `seal` prints the count before any neighbour run, and the coordinator records the deviation from that count. If the row of an orbit is absent from the file of the second code, stage `seal` refuses. The second code is not asked for a linearly unstable orbit.
- **Stated limit.** Evaluations 3 and 4 move every radius by one factor. They shift a median x by log10(1 + T_own), 0.0048 dex. A change that differs from orbit to orbit is not among the five evaluations, apart from what evaluations 2 and 5 bring.

### 7.2 The tolerances (entry 27, decision 8; entry 28, decision 5)

The difference of an orbit between two codes is abs(P of the second code / P of the library - 1), the larger of the two forms, over the orbits on which both codes give a radius. The writer of the lock's sentence fixed this definition before reading the comparison.

- **T_text = 1e-4,** for a code that follows the text. Rule: the larger of 1e-4 and the largest difference between library and second code, run with the text's directions, on the 855 development orbits and the 24 stand-in orbits. The largest measured difference is 3.5e-06 for a form (development orbit A#025) and 6.9e-06 for any quantity of the cloud.
- **T_own = 1.11 %,** for a code with its own directions. Rule: the larger of 1 % and the largest such difference, rounded up to the next 0.01 %. The largest measured difference is 1.1009 %, on the development orbit H#039, which both codes flag ill-conditioned; one orbit sets T_own, and on every other orbit the difference was below 0.65 %.

Both were read again after rule amendment 1 by the same rule and are unchanged. The rule reads development orbits and stand-ins only and leaves no choice of a value. Source: `results/136_round4_second_code/compare/REPORT_round3.md` (SHA-256 beginning `09a990836aab`).

**In the test.** For every selected orbit for which the second code was asked, the relative difference between the two sealed predictions is formed. One orbit beyond T_text is a flag ("second code beyond T_text"), not a deviation. If library and second code are further apart than T_text on more than 5 % of the selected orbits of a set, read on whole numbers as 20 x (orbits beyond) > (selected orbits for which the second code was asked), that is a deviation: the set is reported with both radii and with the words "the text did not fix the prediction within the registered tolerance", and no bar changes. The analysis prints the sentence in full as "Deviation (design 6.4): library and second code are further apart than T_text on {b} of the {a} selected orbits for which the second code was asked; the text did not fix the prediction within the registered tolerance."; its last eleven words are the text `OWN.text_not_fixed` of Appendix C, and the words before them stand in `r4_analyse.py`.

### 7.3 The second code and its limits

`experiments/136_round4_second_code/code/r4second.py`, version string "r4second 1.2 (27 December 2026)", SHA-256 beginning `94ed06274925`. It was written from the rule text alone, by an agent that had read neither the library nor the design scout's code, and was brought to the amended text by an agent that read the text alone. The lock does not cover it; the freeze manifest fixes it and its comparison report. In the test it runs as a separate process, with the text's directions and seed 1, on the selected linearly stable orbits whose twist status is "ok", and its predictions are under the seal before any neighbour run.

**What the comparison after amendment 1 showed** (development orbits, stand-ins and made-up rows only). Both codes give a radius on 879 of 879 orbits. With the text's directions the largest difference is 3.5e-06, and every status, case, flag and carrier line is equal on 879 of 879. With the second code's own directions the largest difference is 1.1009 %.

**The comparison report's own verdict is "agreement_reached: false", by its stated definition.** The reason is its second condition alone: status and case do not agree on every row that was run. They differ on 4 of 144 altered or made-up rows, all of one kind (a row whose stored rotation was replaced by 0, so that its stored angles are not eigenvalue angles of its record; rounding then decides between "prediction failed" and "abstain, case 4", in either code), and on 5 of 19 exploratory rows whose scales were multiplied by powers of ten beyond the range of double precision. Every orbit is within the stated tolerances, and the report found no difference that is a fault of either code. Entry 28, decision 4, records the 4 rows as a limit and does not change the rule text (section 3.5); entry 29, point 6, asks that protocol and freeze notes name both groups of rows beside the recorded limit, which this paragraph does. Whether a row of a test family has an eigenvalue miss above 1e-4 is not known before stage 1.

**Limits of the second code as an independent check.** Both codes use the same Taylor integrator package; another integrator was tried on 12 orbits only (difference 1.2e-06). Both read the same preparation rows, so an error in the frozen preparation or in K and m is shared. Both were written by AI agents of one kind on one machine. The second code has not predicted an orbit of a test family before the freeze.

## 8. The bars

The frozen analysis decides every bar in double precision on the unrounded statistic; a difference of two shares is one quotient of whole numbers. Statistics are over the deciding scored orbits of a set. T1, T2 and T3 are read for each form. No bar value has changed since the first build of the lock, and no bar value moves after the lock (0.25; +0.03; 0.10; +0.03 for C; 0.20; -0.05). The functions that form each statistic are those of `experiments/137_round4_test/r4_stats.py`, version "r4_stats 1.1 (27 December 2026)"; each quotes in its docstring the sentence of the lock that it implements. For the lock-against-pipeline comparison of entry 33, 152 checks of that module at and beside every bar were made against hand answers or exact fractions, and none differed.

### 8.1 The bars at a glance

| Bar | Read on | Statistic | Value | Read for |
|---|---|---|---|---|
| T1, size | N2, N3 | abs(median x), censored radii entered as bounds (a low and a high median) | at most 0.25 | each form |
| T2, order | N2, N3, when the spread s of log10 rho_50 is at least 0.5 decades | (near pairs right of the form minus those of the best single radius C0) / near pairs | at least +0.03 | each form |
| T3, against the family's labels | N2, N3 | (near pairs right of the form minus those of the opponent) / near pairs | "ahead" from +0.06; "behind" to -0.06; "level" strictly between | each form |
| W | N3, K, U4, with at least 8 linearly unstable orbits measured; N2 not testable | share of the (orbit, rung) pairs of the measured linearly unstable orbits with at least half of the neighbours regular over 2,000 periods | at most 0.10, on whole numbers: 10 x j <= n | once per set |
| C | U4 | share of near pairs right of form V minus that of form R | at least +0.03 | once |
| Control check | K | abs(median x) over the deciding orbits with a radius inside the ladder | at most 0.20 | each form |
| H1 | N2 and N3 together | median change of log10 rho_50 from 2,000 to 32,000 periods over the scored orbits of the horizon lists (section 10) | at least -0.05 dex | once |
| H2, H3, H4 | N2 and N3 together | section 10 | no bar; the interval of H2 chooses a word | once |

There is no bar on a residual correlation. No condition on a share curve or on a share of censored radii voids a set.

**The second form of T2 is not registered in round 4** (entry 27, decision 2, which revises entry 25, decision 4). That form (the half width of x divided by the half width of log10 rho_50, at most 0.80) was to be read on a set whose radii spread over less than 0.5 decades. It is not read; no simulation and no later decision registers it; the pipeline's config has no key that can switch it on. The analysis file prints the ratio as a number in a row marked "no verdict; the second form of T2 is not registered"; no sentence carries it. The lock says of the text of the second form that it is never printed, and it is not; the printed number is a reading of the pipeline, listed in the freeze notes.

**Percentiles and medians** (entry 33, decision 11). Every percentile is a linear interpolation between two order statistics. The registered arithmetic is that of `r4_stats.percentile`, which is the arithmetic of the frozen round-3 script. The position is pos = (q / 100) x (n - 1), formed in this order in double precision (the order matters in the last digit: for n = 64 and q = 84 it gives 52.919999999999995, and (n - 1) x q / 100 gives 52.92). lo is the whole part of pos, and v_lo and v_hi are the order statistics at lo and at the next whole number at or above pos. If pos is a whole number, or v_lo equals v_hi (also when both are infinite), the result is v_lo. If exactly one of the two is infinite, the result is that one. If they are infinities of opposite sign, the percentile has no value, and no bar is met by it. Otherwise the result is v_lo + (pos - lo) x (v_hi - v_lo). The lock names "numpy's default" and "as in the frozen round-3 script" in one sentence; numpy writes the same interpolation in another order of operations, and on 10,000 made-up cases the two differ in 437, by at most 4.4e-16. The independent recomputation uses the arithmetic of `r4_stats.percentile`, also for the interval of H2. The median is the 50th percentile by this arithmetic: for an even count it is a + 0.5 x (b - a) of the two middle values a and b, with the rules above when the two are equal or one of them is infinite. A percentile of an empty sample has no value.

### 8.2 T1, the size bar

- **x and its bounds.** For an orbit with a radius inside the ladder, x = log10(rho_50 / radius of the form). For a radius censored above the top rung t: x is at least log10(t / radius). For a radius censored below the lowest rung b: x is at most log10(b / radius).
- **Two medians.** Low median: orbits censored below enter at minus infinity, orbits censored above at their bound. High median: orbits censored below enter at their bound, orbits censored above at plus infinity. An orbit without a finite radius of the form in the evaluation enters neither median.
- **Outcome of one evaluation.** "Met" when both medians lie within 0.25 of zero (abs at most 0.25); "not met" when both lie outside on one side (both above +0.25 or both below -0.25); "split" otherwise. The 5 % rule of section 8.7 is read first: in an evaluation in which it holds for the form, the outcome is "not met" and "split" is not read. With no orbit in the medians the outcome is "split" unless the 5 % rule holds.
- **T1 of a form** is met when all five evaluations are "met" and not met when all five are "not met". If evaluation 1 is "split", the set is uninformative for that form (section 8.8, condition 3). In every other case T1 is not decided.
- **Side and factor.** The side that a sentence prints is that of evaluation 1: a median x above 0 reads "too strict" (the predicted radius is smaller than the measured one), below 0 "too generous". The factor is 10 to the power of the smaller of abs(low median) and abs(high median), printed as "at least" that factor when the two medians differ.
- **What T1 cannot show.** It cannot show more than the level: radii shuffled among the orbits of a set meet it in nearly every shuffle.

### 8.3 T2, the order bar

- **Spread s.** The 16 % to 84 % range of log10 rho_50 over the deciding scored orbits with a radius inside the ladder, whatever a form predicts. A half width is half of such a range.
- **C0, the best single radius.** One radius for every orbit of the set, refitted on the test sample itself. With the rungs r_1 < ... < r_n of the ladder the cuts are r_1 / 2, the geometric means of consecutive rungs, and 2 r_n; C0 is the cut with the most near pairs right over the deciding scored orbits, the smallest such cut on a tie.
- **The bar.** In each evaluation: (near pairs right of the form minus near pairs right of C0) / near pairs, at least +0.03, as one quotient of whole numbers. Met when all five evaluations meet it; not met when none does; otherwise not decided. With no near pair the bar counts as not met in that evaluation.
- **When order cannot be tested.** Read in this order. (1) Few radii: with fewer than 2 deciding scored orbits inside the ladder, or with a half width of log10 rho_50 of 0 over the orbits that enter x, T2 reads "order could not be tested". The lock names no evaluation for the half width; the pipeline reads it in all five, and one evaluation with a half width of 0, or with no orbit that enters x, is enough (entry 33, decision 11; this is the reading under which the mark is harder to reach). (2) Narrow set: with s below 0.5 decades, T2 reads "order could not be tested". Such a set cannot reach the mark for transfer; this was accepted with the decision not to register the second form. If N2 is narrow, the round answers the question of size only for it.
- **Near s = 0.5 decades** (lock section 5, 4.3, adapted to one registered form of the bar): whether the order bar is read at all depends on sampling, because s is read on the sample.
- **What T2 can be reached by.** A quantity that follows the governing label of a family can meet T2 (the lock's words; it does not define "governing label", and simulation S2 took rules that read one label or all labels of a family). Simulation S2 gives the figures, and every "size and order" sentence carries its clause (section 11).
- **Near the bar.** Every T2 sentence of the first form carries the standard deviation of the difference in simulation S1 at the size of the set, and, when the difference of evaluation 1 lies within 0.03 of the bar, the clause of simulation S1 (section 9.2 gives the fragments; section 11 the figures and their limits).

### 8.4 T3, the form against the family's own labels

Both opponents know the family's labels only, are fitted on the measured radii of the set itself, each time without the scored orbit, and do not depend on the form.

- **Rule Q.** Least squares of log10 rho_50 on a polynomial in the standardised labels, on the deciding scored orbits with a radius inside the ladder other than the scored one ("the fitted orbits"); solved with `numpy.linalg.lstsq`.
- **Rule N.** The mean of log10 rho_50 of the 6 nearest fitted orbits by Euclidean distance in the standardised labels; equal distances in draw order.
- **Terms, fixed with no outcome of these families in view.**

| Set | Rule Q | Coefficients | Rule N |
|---|---|---|---|
| N2 | all terms of degree at most 2 in log10 m_in, log10 m_out, abs(eps_in), plus the sign of eps_in and the sign times abs(eps_in) | 12 | on log10 m_in, log10 m_out, signed eps_in |
| N3 | an intercept, linear terms in log10 m_in, log10 m_out, abs(eps_in), two indicators of the resonance (for 3:1 and for 3:2) and the three signs (the sign of eps_in, `sign_out`, `side`) | 9 | among the fitted orbits of the same resonance when that resonance has at least 7 fitted orbits, by distance in log10 m_in, log10 m_out, signed eps_in; otherwise the 6 nearest among all fitted orbits |

- **Standardising.** For rule Q and for rule N a label is standardised (label minus mean, divided by standard deviation) over all fitted orbits of the set, also where rule N looks among the orbits of one resonance. The standard deviation has the divisor n. A label whose standard deviation over the fitted orbits is 0 is set to 0 for every orbit. Sign and indicator columns are not standardised; "the sign times abs(eps_in)" uses the standardised abs(eps_in), which gives the same fitted values as the raw product.
- **Few fitted orbits.** For a scored orbit whose fitted orbits are fewer than the coefficients plus one, or whose design matrix has a rank below the number of coefficients (`numpy.linalg.matrix_rank`, default tolerance), rule Q takes the prediction of rule N; the number of such orbits is printed, and a note is printed when this happened on every scored orbit. Rule N takes the mean over all fitted orbits when fewer than 6 exist. With no fitted orbit (fewer than two radii inside the ladder), T3 "could not be tested".
- **Refusals** (a rule of the pipeline that the lock does not carry; listed in the freeze notes). The analysis of a set stops when the resonance column holds a value that the config does not list as a level (2:1, 3:1, 3:2), when a sign column holds a value other than +1 or -1, or when a label is not a finite number. The hand check of section 13.3 looks for these before any neighbour run.
- **The opponent** is whichever of Q and N has more near pairs right on the set, rule Q on a tie.
- **The word of one evaluation.** With d = (near pairs right of the form minus those of the opponent) / near pairs and the band of the set: "ahead" when d is at least +band; "behind" when d is at most -band; "level" strictly between. With no near pair the word is "level". The T3 word of a form is the word that all five evaluations share; otherwise it is "not decided within the recomputation tolerance".
- **The band is 0.06 for N2 and for N3, and the words "ahead" and "behind" are kept** (entry 33, decision 8). The band rule (entry 27, decision 1): the band of a set is the smallest of 0.03, 0.04, 0.05, 0.06, 0.08 at which every null of simulation S3 reads "level" in at least 16,000 of 20,000 samples on both stand-in families, at the quota that is run; if there were none, the words would be withdrawn for the set. Section 11 gives the table of S3. The same entry stands in the config for N1, because the config check asks for it.
- **Stated limits.** The opponent is chosen on the pairs it is scored on, which favours the opponent: "ahead" is harder and "behind" easier to reach than against either rule alone. The band rule allows a form with no true advantage to read "ahead" in up to 0.10 of samples at each reading (at least 16,000 of 20,000 samples "level", the rest on two sides); in simulation S3, at the band 0.06 and 64 orbits, null (d) read "ahead" in 80 to 1,237 of 20,000 samples (0.004 to 0.062; `results/134_round4_sims/S3/s3_band.json`). T3 is read four times (two forms on two sets). The opponent of N2 has 12 coefficients and that of N3 has 9; simulation S3 used the 10-coefficient rule, because no development family has the labels of N2 or N3, so the simulated scatter of the opponent's fit is, if anything, too small for N2.
- **What T3 cannot show.** In a family whose radius is smooth in its labels, a fit on 63 measured radii can equal even a perfect prediction; the word is then "level". A miss of T3 is not a failure of transfer. The words "adds to the labels" are not printed.

### 8.5 W, the linearly unstable orbits

Both forms say "not regular at every distance" for a linearly unstable orbit, so W is one bar per set, the same for both forms. It has a verdict of its own and enters no word of a form.

- **Which orbits count.** Every linearly unstable orbit that the walk takes, whatever its multiplier; a lower limit on the multiplier would be a constant chosen after the multipliers of the lists were seen (entry 26, decision 10). A linearly unstable orbit is measured when every planned neighbour has a result; one with a planned neighbour without a result is left out and counted.
- **The bar, on whole numbers.** With n the (orbit, rung) pairs of the measured orbits and j those of them with at least half of the neighbours regular over 2,000 periods, W is met when 10 x j <= n. Words: "met", "not met", "not testable" (fewer than 8 such orbits measured).
- **N2: not testable, known in advance.** In N2 only linearly unstable orbits that are not hierarchical count, and by the stored labels the list holds none (section 6.5). The fixed sentence of that case prints the count for the hierarchical linearly unstable orbits and says that it enters no verdict.
- **Arithmetic on the test ladders,** if every taken linearly unstable orbit is measured: N3 16 orbits x 14 rungs = 224 pairs, met when j is at most 22; K 8 x 17 = 136, j at most 13; U4 8 x 23 = 184, j at most 18.

**Development figures, printed beside the bar and deciding nothing (simulation S9; `results/134_round4_sims/S9_W_development/REPORT.md`).** In the record of rounds 1 to 3, 446 linearly unstable orbits were measured with label v2 over 2,000 periods.

| Largest multiplier modulus | Orbits | Pairs | Pairs with at least half of the neighbours regular over 2,000 periods | Share | Orbits with such a pair |
|---|---|---|---|---|---|
| below 1.01 | 16 | 125 | 10 | 0.080 | 5 |
| 1.01 to 1.1 | 144 | 1,327 | 58 | 0.044 | 29 |
| 1.1 or more | 286 | 2,981 | 0 | 0.000 | 0 |

Sets of 8 drawn from the bin 1.01 to 1.1 or from the bin below 1.01 met the bar in 0.93 and 0.67 of the draws, and sets of 16 in 0.98 and 0.72. Every development orbit below 1.1 belongs to the opened family, to `roadmap_case2` or to `hier114` (three development families of rounds 1 to 3, named as the development record names them; section 2). The share depends on which rungs the ladder holds: the same curves of the opened family give 0.049 on nine rungs and 0.115 on the three rungs from 1e-3 to 1e-2. In a set of 8, two orbits decide the bar: two orbits with half of their rungs at 1/2 or more give a share of 0.125.

**The development chance of W for the mix of multipliers that each walk takes** (entry 27, decision 9; `results/134_round4_sims/S9_W_development/MIX_for_the_walks.md`, formed again on 27 December 2026 from the stored labels; it decides nothing, and bar W stays 0.10). Each taken linearly unstable orbit is replaced by a development orbit drawn from its own bin of the largest multiplier modulus (100,000 sets; plain draws, and two-stage draws in which the pool of each bin is resampled first; the four bins of the W sentence, and the seven finer bins of S9).

| Set | Linearly unstable orbits taken; their multipliers by bin (1.01 to 1.1; 1.1 to 2; above 2) | Share of 100,000 sets of development orbits with these multipliers that met W, as printed (plain and two-stage draws, coarse and fine bins); not a chance for the family of the set | What stands behind the figure |
|---|---|---|---|
| N3 | 16; 4, 9, 3 | 1.000 in all four | 0 of 100,000 sets missed in each; the exact chance of a miss with plain draws and coarse bins is 7.1e-8; no development orbit is of this family (see the limits below) |
| K | 8; 0, 2, 6 | 1.000 in all four | every taken orbit has a multiplier of 1.1 or more, and no development orbit at that strength has a pair at 1/2 or more: the figure repeats that one count |
| U4 | 8; 0, 6, 2 | 1.000 in all four | as for K; the smallest multiplier of U4 is 1.1011, 0.1 % above the bin edge |
| N2 (bar W not testable; printed only) | 8, all hierarchical; 2, 2, 4 | 1.000 in all four | 12 (plain) and 20 (two-stage) of 100,000 sets missed by coarse bins |

**Limits of these development figures.** They say how sets with these multipliers fared in the seen families of rounds 1 to 3: 356 of the 446 development orbits are of the opened family, 40 of `roadmap_case2`, 25 are elliptic Lagrange solutions, 17 are of the prograde hierarchical family and 8 of `hier114`. No development orbit is a co-orbital orbit of the quasi-satellite type (the family of N2), and none is a planetary-type resonant orbit (the family of N3); the figures therefore give no chance that bar W is met on N3. For K and U4 the set's own family is in the record (25 elliptic Lagrange orbits with multipliers from 1.18 to 13.0 and 0 of 429 pairs at 1/2 or more; 17 orbits of the prograde family with multipliers from 1.14 to 3.03 and 0 of 424 pairs). The largest multiplier that the walk of N3 takes is 905; the largest of any development orbit is 23.3, and the bin "above 2" stands for it. Among the 286 development orbits with a multiplier of 1.1 or more, the largest share of neighbours regular over 2,000 periods at a single rung is 0.469, on one orbit of the prograde family with a multiplier of 1.141; two of the orbits that the walk of U4 takes have multipliers of 1.10 and 1.14. The multipliers are those of the label rows stored before the freeze; the walk takes these orbits only if stage 1 gives the stored labels. Entry 27 says of this record "None of them is a horseshoe or a resonant orbit". This text does not repeat those words, which entry 34, point 1, corrects as not exact: 25 of the 446 are elliptic Lagrange solutions, a family that the lock itself describes as having two light bodies sharing one orbit around a heavy body, so the text names the two families of N2 and N3 and does not call the record "not co-orbital".

**What W can and cannot show.** It can show that the linearly unstable orbits of a set had few rungs with a regular majority over 2,000 periods on the ladder of that set. It cannot show that a weakly linearly unstable orbit has no neighbours that are regular over 2,000 periods, and a miss on a set of 8 can rest on two orbits. The "whether" half of the rule could first miss here.

### 8.6 C on U4, and the control check on K

- **C.** In each evaluation: the share of near pairs on which form V is right minus that of form R, as one quotient of whole numbers, at least +0.03. Words: "met", "not met", "not decided within the recomputation tolerance". It enters no word of a form and no pattern. T1 and T2 of both forms on U4 are printed with no verdict. Development value on set U of round 3: +0.099 (shares of near pairs right 0.845 against 0.746). Stated limit: that difference was read on the orbits on which form V was chosen; on fresh orbits a difference chosen in hindsight is expected to be smaller.
- **The control check on K,** read for each form. The statistic is that of bar L1 of round 3: the median of x over the deciding scored orbits with a radius inside the ladder; abs at most 0.20; the number of censored radii is printed. The 5 % rule makes the check count as not met in an evaluation. An evaluation in which no deciding scored orbit has a radius inside the ladder and a radius of the form counts as not met for the control check, and the K sentence then prints "no value"; an evaluation without a near pair counts as not met for bar C. Words per form: "control as expected", "control not as expected", "control not decided within the recomputation tolerance".
- **What a control that is not as expected does to the set sentences.** If the control check of a form is "not as expected", every set sentence of that form carries: "the control set of the same run did not reproduce, for this form, the size found on development data, so that a fault of the round-4 pipeline cannot be excluded". If it is "not decided", or set K is uninformative, not run or not analysed, every set sentence of that form carries: "the control set of the same run gave no decided reading for this form". The clause is joined to the fragments of its form with "; ", in the conclusion; the set sentence in the analysis file of a single set does not carry it.
- **Figures of simulation S5.** By the rule of the lock (section 11, row S5) neither control sentence carries a figure (section 11). The pipeline's own text that states the figure beside a missed control is accepted as an addition (entry 33, decision 4).

### 8.7 Abstentions, failed predictions and the 5 % rule

- An orbit on which a form has no finite radius in an evaluation (an abstention, or a radius that is not a positive finite number) has no x in that evaluation, is left out of its medians and half widths, and counts as wrong on each of its near pairs.
- A candidate whose prediction failed (section 3.5) leaves the walk. Unless labeller A found it linearly unstable, it counts, for both forms, as a deciding orbit without a finite radius in the 5 % rule, in the numerator and in the denominator.
- **The 5 % rule,** per form and per evaluation, on whole numbers: the bars read on x (T1 and the control check on K) count as not met in an evaluation in which 20 x (orbits without a finite radius) > (deciding scored orbits plus failed predictions).
- **The 5 % rule is read first.** In an evaluation in which it holds for a form, the outcome of T1 is "not met" and "split" is not read; condition 3 of section 8.8 then does not hold for that form.
- Abstentions never make a set uninformative.

### 8.8 Technical failures, and when a set is uninformative

A technical failure is an orbit for which a planned neighbour has no result when its stage is over (section 13.4 says when a stage is over), or whose record lacks the linear excursion that the label needs. It is left out of every statistic, listed, and counted towards condition 2.

**Three conditions, none on a share.** For both forms: (1) fewer than 40 deciding orbits scored in N2 or N3, or fewer than 20 in K or U4 (30 in the place of 40 would hold under a quota of 48, which no cut has set); (2) more than 10 % of the deciding orbits are technical failures, read on whole numbers as 10 x (technical failures) > (deciding orbits). For one form, on N2 or N3: (3) in evaluation 1 the outcome of T1 is "split". Condition 3 is not read on K and U4, whose statistics do not enter censored radii as bounds. The first condition that holds, in the order 1, 2, 3, gives the reason that is printed. An uninformative set is not measured again and not redrawn.

### 8.9 Readings with no verdict

Each is printed with the bars of T1 to T3 beside it and decides nothing.

- **rho_S2,** the closed form of rounds 1 and 2, against T1 to T3.
- **One radius fitted on all development families** (entry 33, decision 6). The single radius with the most near pairs right over the 855 in-scope development orbits, by the C0 construction of section 8.3 on the union of the rungs of all development ladders. Value: **0.1538635759366069**, the geometric mean of the union rungs 0.133 and 0.178. It is right on 2,219 of 3,189 near pairs of the development orbits (share 0.696); every radius from 0.133 up to, and not including, 0.178 gives the same count, so the value inside that range is a convention; one of the 39 cuts has the highest count, so the tie rule had nothing to decide. The lock says of it: "It says what 'size only' is worth." That is: it shows how many near pairs one radius, the same for every orbit and fitted on other families, gets right, and the word "size only" of a form can be weighed against it. On the ladders of N2, N3, K and U4 no rung lies strictly between 0.133 and 0.178, so every radius of that range is right and wrong on the same near pairs of the test. The median x that the analysis prints for this reading depends on the convention by up to 0.127 dex (the size bar is 0.25); the value entered stands 0.063 dex above the lower end of the range. On set K the radius lies above the top rung of the ladder (0.1). Script and output: `experiments/139_round4_freeze/one_radius.py` and `results/139_round4_freeze/one_radius.json`; formed by two agents with separate scripts that agree, by three counts inside the script, and a third time by a reviewer whose script reads the share curves by a second route (all 39 cuts and counts equal; kept in `results/139_round4_freeze/second_computations/`). Readings where the lock is silent, listed in the freeze notes: the union keeps as distinct rungs eight pairs of values that lie close together because the development ladders differ (38 rungs, 39 cuts); the near pairs of an orbit are formed on the rungs on which that orbit was measured. All 855 enter, as the lock words it ("the 855 in-scope development orbits"). For 818 of them the stored outcomes are over 2,000 periods; the 37 orbits of the development set devR2b (a set of equal-mass orbits, section 2) carry outcomes over 300 periods (36 orbits) or 382 periods (1 orbit). Without those 37 the cut is the same (return of the task `one-radius`: computed in a scratch folder and kept in no campaign file). The value stays as entered, with these facts stated (entry 34, point 2).
- **rho_p:** the rank correlation between what rule Q leaves of the measured radius and what it leaves of the predicted radius, each without the scored orbit, over the orbits with a radius inside the ladder (at least 12). No bar, because label-only rules reach high values.
- **A label rule fitted on pilot orbits** (entry 33, decision 7). Linear in the labels: log10 of the radius = intercept + sum of coefficient x transformed label, with the three labels that rule N takes for the family and the transforms that rule N gives them. Fitted by ordinary least squares, with no standardising, no weights and no selection, on the 16 in-scope pilot orbits of the family that entered the ladder rule (the 32 radii of section 5.3); fitted once by a kept script that stores the intercept and the three coefficients per family and nothing else.

| Family | Intercept | Coefficient of log10 m_in | Coefficient of log10 m_out | Coefficient of eps_in |
|---|---|---|---|---|
| N2 | -2.2588313434548284 | -0.27720282611279684 | -0.28244459396757005 | 0.047820603990791334 |
| N3 | -0.8600333622439622 | -0.08042194700006418 | 0.46717976989938553 | 0.512857972050098 |

  Script and output: `experiments/139_round4_freeze/label_rule_fit.py` and `results/139_round4_freeze/label_rule.json`. Stated plainly, as entry 33 states it: this fit is the one use of pilot radii, beside the ladder rule, that the lock registers; it is not a comparison of a prediction of a form with an outcome. The choice of labels and of the procedure was decided before the fit by a rule that reads no pilot radius, but the 32 pilot radii were known to the coordinator and to the agents named in section 14 when it was decided. The rule of N3 has no term for the resonance, for the sign of the outer body or for the side, because rule N has none and the config layout holds no class term. No fitted value, no residual and no measure of fit was formed, and the rule had been evaluated on no orbit when its output file was written; the analysis evaluates it on the test orbits after the test. The sentence of lock section 11 that the fixed readings are formed with "none of it reading a pilot radius" is wrong for this reading and is listed as such in the freeze notes. A reviewer refitted both rules with a script of its own (exact rational arithmetic on the normal equations, no numpy); the eight numbers agree with those above to a relative 1.3e-14 (script and its output of eight numbers kept in `results/139_round4_freeze/second_computations/`). That script read the 32 pilot radii in process and printed none (section 14).
- **Also:** the paired difference of the two forms per set; each form shuffled among the orbits (2,000 permutations per form, form R first); every bar statistic without the flagged orbits; the stratum "the cap is the smaller radius" (T1 and T2 per form on the orbits where the cap is the smaller radius, on the others, and for the radius without the cap on all); every stratum of section 6.8; the hierarchical members of N2 (section 6.5).
- **The clause of the cap.** When the cap is the smaller radius on more than half of the deciding scored orbits (on whole numbers 2 x k > n, with the sealed seed-1 flag), the sentence of that form carries: "On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family." Where the two forms give the same radius on every deciding orbit of a set, their two words on that set are one reading, and a sentence of the pipeline says so (section 9.3).

**Intervals** (they are reported and decide nothing, except the interval of H2, which chooses its word). 95 % percentile intervals (the 2.5th and the 97.5th percentile) from 10,000 resamples, in two kinds as in `PROTOCOL_ROUND3.md` 7.5: resamples of orbits, and resamples of cells of neighbouring orbits (4 x 4 cells in two label coordinates; not computed with fewer than 32 deciding scored orbits). C0 is refitted inside every resample. The predictions of rule Q and rule N for an orbit are those of the full set; which of the two is the opponent is chosen again inside every resample.

**Seeds, streams and cell coordinates** (the lock leaves them to the protocol; entry 33, decision 11, accepts them as they stand in the config; they were written before any pilot neighbour run and read no pilot outcome). Base seed 20270111. Each stream is `numpy.random.default_rng` of the list given.

| Use | Stream |
|---|---|
| resamples of orbits | [20270111, 1, set number] |
| resamples of cells | [20270111, 2, set number, number of the coordinate pair] |
| shuffles | [20270111, 3, set number] |
| the interval of H2 | [20270111, 4] |
| strata (at most 2,000 resamples) | [20270111, 5, set number, stratum number, level number] |

Set numbers: N1 1, N2 2, N3 3, K 4, U4 5. Cell coordinates: N2 and N3 (m_in, eps_in); K (beta, e); U4 (X, q_in).

**How the streams are used** (read in `r4_analyse.py`; stated so that a recomputation can form the same intervals; they decide nothing). Numbers count from 0. The number of the coordinate pair is its place in the list `cell_coords` of the set in the config. The strata of a set are numbered in this order: the keys of `sets.<S>.strata` in the order of the config, then the band of turns, the Krein signs, "a sign-definite line carries the level", "large displacement" of form R and of form V. The levels of a stratum are numbered in the order of the config, or in the sorted order of their values where the config lists none. The stream of a stratum level is started again for each form, so both forms get the same resamples. From the stream of the orbits two draws are made, in this order: the resamples of the deciding scored orbits, then those of the measured linearly unstable orbits that count in bar W, for an interval of its share. Every interval is formed with the radii of evaluation 1.

### 8.10 Number formats (entry 33, decision 10)

Every word is decided in double precision on the unrounded statistic; the formats below concern printing only. Three decimals; a sign on medians of x, on differences and on changes; two decimals for factors, for spreads in decades and for the ratio of H2; whole numbers for counts. A bar statistic is printed with as many more digits as show on which side of its bar it lies. The slot {h} of the cut sentence has one decimal, and more where one decimal would print a projection above the ceiling as the ceiling. Multipliers are printed with four decimals below 1.1 and with three significant digits from 1.1. Infinite medians are printed as "minus infinity" and "plus infinity". The figures {p_lo} and {p_hi} of the S1 clause have two decimals.

### 8.11 Multiplicity

With set N1 not run, the test has 20 readings: per form 6 readings of T1 to T3 (on N2 and on N3) and 1 of the control check on K, which is 14 for the two forms; 1 of C; up to 3 of W (N3, K, U4; N2 is not testable); 1 of H1; 1 of H2. From them follow 4 set words, 2 patterns, 2 marks and 1 combination sentence. No correction is made. The lock (section 5, 4.6) counted 27 readings, 6 set words and a mark that rests on four readings, for a test with N1. **By entry 33, decision 14: the mark of a form rests on two readings (T1 and T2 on N2) and not on four, so it is easier to reach by sampling alone than the mark the lock was written for.** Two forms are read against the same bars on the same orbits; the fixed sentence of section 9.7 on this is printed in every case.

## 9. Words, sentences, patterns, the mark

The sentences below are those of lock section 6, restricted to what can be reached with set N1 not run. Appendix C prints every fixed text, letter for letter, as the code holds it; where a quotation in this section and Appendix C differ, Appendix C holds.

### 9.1 The word of a form on N2 and on N3

| T1 | T2 | T3 | Word | Class |
|---|---|---|---|---|
| not decided | | | "size not decided" | out |
| not met | | | "not met" | X |
| met | not met | | "size only: order tested and missed" | O- |
| met | could not be tested (narrow set, or too few radii inside the ladder) | | "size only: order could not be tested" | O? |
| met | not decided | | "size only: order not decided" | O? |
| met | met | behind, level or not decided | "size and order" with that T3 word | O+ |
| met | met | could not be tested (no fitted orbit) | "size and order" with the fragment "a fit could not be made" | O+ |
| met | met | ahead | "met in full" | O+ |

A set that is uninformative for the form, or that was not run, has the class "out". Two rows of the lock's table are not reachable and are printed in Appendix C all the same: the row for a set whose T3 words are withdrawn (the band rule gave a band for every set), and, by the pipeline's reading of "no fitted orbit", the row "met, met, could not be tested" (T2 is met only with at least two radii inside the ladder, and T3 can then be tested).

### 9.2 The set sentence and its fragments

"Set {S} ({status clause}): on {n} in-scope orbits measured after the freeze, over 2,000 periods. Form R, the round-3 form on the text-fixed cloud, {fragments}. Form V, the form changed in hindsight on the outcomes of round 3, {fragments}." For N3 it ends: "This set is an extrapolation within the construction of set U; it enters no statement about families that played no part in building the rule." {n} counts the deciding scored orbits. The fragments follow the bars and stop where the level stops.

- **Size.** Met: "had the registered size (median x {m}; bar: abs at most 0.25)". Not met: "did not have the registered size: median x {m}; at the median the predicted radius was too {strict / generous} by a factor {f} (bar: at most 1.78)". Not decided: "has no decided size bar ({values}); no level is given". {m} is the median of x of evaluation 1 when no deciding radius is censored, and otherwise "between {m_low} and {m_high}". A bar that counts as not met by the 5 % rule has the fragment "counts as not having the registered size: the form gave no radius for {k} of {n} deciding orbits", with {k} and {n} the numerator and the denominator of the rule; it is printed when T1 is not met and evaluation 1 counts as not met by the rule.
- **Order.** Met: "and met the order bar ({order text})". Missed: "and did not meet the order bar ({order text})". {order text}: "difference to the best single radius in the share of near pairs right {d2}; bar: at least +0.03", followed by the texts of simulation S1. Narrow set: "; the radii span {s} decades, fewer than 0.5, and no order bar is registered for such a set: order could not be tested, which is not a miss of the order bar". Few radii: "; {k} of the measured radii lie inside the ladder, with a half width of {w} decades: order could not be tested, which is not a miss of the order bar" (with {k} below 2 the words on the half width are left out; {w} is the half width of the first evaluation in which it is 0 or in which no orbit enters x, and it is printed as 0.00 in the second case). Not decided: "; the order bar was not decided within the recomputation tolerance ({values}), and the level stops here".
- **The texts of simulation S1 in an order fragment** (lock section 11, row S1; entry 33, decisions 1 and 2). Each is joined with "; ". First, when the difference of evaluation 1 lies in the window (on whole numbers: the difference is at least 0, and 100 x (pairs right of the form minus those of C0) <= 6 x near pairs): "within 0.03 of the bar; in simulation S1, sets of this size drawn from stand-in families whose own difference lay between 0.00 and +0.06 met the bar in {p_lo} to {p_hi} of the samples", which at the quota of 64 prints "0.00 to 0.36". Then, in every case: "standard deviation of the difference in simulation S1 at this size {sd}", which at the quota of 64 prints "0.046". In the fragments "met" and "did not meet" the texts follow the order text inside the brackets. In the fragment "not decided" they follow the values inside the brackets, so that the fragment, put together from its three templates, reads: "; the order bar was not decided within the recomputation tolerance ({v} in evaluation 1; {lo} to {hi} over the five evaluations; within 0.03 of the bar; in simulation S1, sets of this size drawn from stand-in families whose own difference lay between 0.00 and +0.06 met the bar in {p_lo} to {p_hi} of the samples; standard deviation of the difference in simulation S1 at this size {sd}), and the level stops here". The lock asks that every T2 sentence of the first form carry these texts and does not say where they stand in the fragment "not decided"; the place is a reading of the pipeline (`r4_sentences 1.3`), listed in the freeze notes. A T2 that could not be tested carries neither text: the two fragments "order could not be tested" have no slot for them in lock section 6, and no T2 of the first form is read on such a set (a reading, listed in the freeze notes, row D1).
- **Labels.** Ahead: "; it was right on more near pairs than a fit of the measured radii of the set on its parameters, made without the scored orbit (difference {d3}; bar: at least +{band}): it met its three registered bars". Otherwise: "; against a fit of the measured radii of the set on its parameters, made without the scored orbit, it was {level / behind / not decided within the recomputation tolerance} (difference {d3}). It is not shown that this form adds to what the parameters of this family tell. The form had none of those measured radii; the fit had all but one". {d3} is the difference of evaluation 1 for every T3 word.
- **The clause of simulation S2.** When the word of a form is "size and order" (and not when it is "met in full"; entry 34, point 14), the clause of section 11 follows the labels fragment as a sentence of its own.
- **Uninformative.** "Set {S} is uninformative{ for form X} ({why}); no statement about {family} is made." The slot "{ for form X}" is always left empty. The sentence is printed in the place of the set sentence when condition 1 or 2 holds, or condition 3 for both forms. {why}: "fewer than {40 / 30 / 20} deciding orbits were scored: {k}"; "more than 10 % of the deciding orbits were technical failures: {k} of {n}"; "its size bar was split between the low and the high median". When condition 3 holds for one form only, the set sentence is printed, and the fragments of that form read: "gave no reading: with the radii outside the ladder entered as bounds its median x lay between {m_low} and {m_high}, which does not decide the size bar; the set is uninformative for this form". A control set K or U4 that is uninformative by condition 1 or 2 has the uninformative sentence in the place of its K sentence or its C sentence, and the word of the control check or of bar C is then "uninformative". The variant " for form X" of the lock's sentence is printed nowhere, because "no statement about {family} is made" would not hold while the other form has a statement.
- **{values} of a bar that is not decided.** For T1: "median x {m} in evaluation 1; the five evaluations read {o1}, {o2}, {o3}, {o4}, {o5}", each "met", "not met" or "split". For every other bar: "{v} in evaluation 1; {lo} to {hi} over the five evaluations".

### 9.3 Clauses appended, deciding nothing

The lock names these clauses and does not fix their words. The pipeline's texts were accepted as they stand by entry 33, decision 10; Appendix C prints each in full under its key, and the freeze notes list them. They are: the linearly stable candidates examined and those out of scope ("the rule makes no statement about them"); the censored radii; the counts of each flag; the large-displacement qualification, per form; for N2 the statistics of the hierarchical members; the abstentions of a form in evaluation 1; the sentence for two forms that gave the same radius on every deciding orbit of a set; the deviation text "the text did not fix the prediction within the registered tolerance"; the counts of bar W by bin of the multiplier beside the development figures of S9, and the linearly unstable orbits left out; the sentence "Set N1 was not run because the criteria of the horseshoe gate were not met ({criterion}).", printed among the sentences of the sets; a family left out of the horizon part while the other enters; the H2 reading under cut 3; a figure that the rule of simulation S5 withholds; the five {Part} texts of the cut sentence; the entries {family} of the uninformative sentence. The horizon sentences are printed once, in the conclusion, and are not appended to the set sentences. Because set N1 is not run, these texts of the pipeline cannot be printed: the clause on the candidates of N1 that are not closed, the sentence of an N1 horizon reading that its own conditions void, the entry of N1 among the family names, and the cut part of cut 4.

**The cut part of cut 1 can be printed in one case** (read in `r4_run.cost_after_main` and `r4_conclude.conclude`; tried on made-up cost figures by a reviewer). If stage `cost` finds a projection above the ceiling at the second decision point, it takes cut 1 in its order although set N1 has no horizon list, the cost file lists cut 1, and the conclusion prints "The horizon list of N1 was not run: cut 1 of the registered order of cuts was applied after the main runs, at a projected cost of {h} CPU hours against the ceiling of 240." That sentence states a step of the cost rule. The horizon list of N1 was not run because the gate was not met (section 5.2), not because of a cut, and the sentence would stand beside the registered sentence as a second sentence that names set N1. The case needs a measured cost about three times the projection of 80.1 CPU hours. The code is not changed (entry 34, point 3). This text says here, in advance, that the cause is the gate; if the sentence is printed, the report says beside it that the horizon list of N1 was not run because the gate was not met.

**Printed beside the fixed sentences, deciding nothing, and not among the texts of Appendix C:** the deviation sentence of section 7.2 in full; in the conclusion file the lines "Form {X}: pattern {letter}, {name}; mark for transfer {reached / not reached}." and "Case: {case}; rule that the campaign names: {V / R / none}.", which restate the pattern, the mark and the named rule; the line "H1 sentence: PREPILOT_LOCK_ROUND4.md section 7 as built after LOGBOOK.md entry 27 (PL-52), with reading (vi) as widened by PL-61", which names the source of the H1 sentence; and the note on rule Q of section 8.4 ("NOTE: rule Q took the prediction of rule N on every scored orbit ...").

### 9.4 The sentences of W, C and K

- **W.** "Set {S}, linearly unstable orbits: of {n} (orbit, rung) pairs of {k} linearly unstable orbits measured over 2,000 periods, {j} had at least half of the neighbours regular (share {p}; bar: at most 0.10): bar W {met / not met}. Their multipliers ran from {a} to {b}; weakly linearly unstable orbits can have regular neighbours over 2,000 periods." Or, with the same beginning: "bar W not testable: {k} linearly unstable orbits measured, fewer than 8." With the W sentence of every set the script prints, deciding nothing, the number of linearly unstable orbits, of pairs and of pairs at 1/2 or more in each of the four bins of the largest multiplier modulus (below 1.01; 1.01 to 1.1; 1.1 to 2; above 2), beside the development figures of S9. The edges 1.01 and 1.1 belong to the bin that begins with them, and 2 belongs to "1.1 to 2".
- **W on N2.** When no linearly unstable orbit that is not hierarchical was measured: "Set N2, linearly unstable orbits: bar W not testable: every linearly unstable orbit met in the list is a hierarchical member, and hierarchical members enter no verdict. Of {n} (orbit, rung) pairs of the {k} linearly unstable hierarchical orbits measured over 2,000 periods, {j} had at least half of the neighbours regular; this count enters no verdict." Otherwise the general sentence is printed, with {k} counting the orbits that are not hierarchical.
- **C.** "Control U4 ({status clause}): on {n} fresh in-scope orbits, over 2,000 periods, the share of near pairs on which form V was right, minus that of form R, was {d} (bar: at least +0.03): bar C {met / not met / not decided within the recomputation tolerance}."
- **K.** "Control K ({status clause}): on {n} in-scope orbits, over 2,000 periods, the median x was {m_R} for form R and {m_V} for form V (bar: abs at most 0.20): control {as expected / not as expected / not decided within the recomputation tolerance} for form R, {as expected / not as expected / not decided within the recomputation tolerance} for form V."

### 9.5 The pattern of a form

The lock registers seven patterns of a form over the two not-seen sets N1 and N2 (A, order on both; B, size on both, order missed; C, size on both, order not settled; D, no transfer; E, mixed; F, one set; G, nothing decided). N3, K and U4 never enter a pattern. Set N1 was not run and has the class "out" for both forms. Patterns A to E need a level on both sets and cannot be reached. Two remain.

| Pattern | Condition | Sentence |
|---|---|---|
| F, one set | N2 has a level for the form (class X, O-, O? or O+) | "Only one set of a family that played no part gave a level for form {X}: N2, where it was given the word '{w}'. Set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16); nothing is said about its family. A statement about one family is not a statement about families in general." |
| G, nothing decided | N2 has no level for the form (it is uninformative, or its size bar is not decided) | "For form {X} nothing is decided about families that played no part: set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16); set N2 {was uninformative ({why}) / had no decided size bar}." |

{X} is "R" or "V". {w} is the word of the form on N2 from the table of section 9.1 without its quotation marks; for "size and order" it is followed by ", " and the T3 word in its short form ("level", "behind", "not decided" or "not tested").

### 9.6 The mark for transfer

A not-seen set is excused only when (i) it was not run because the horseshoe gate failed, or (ii) it is uninformative by condition 1 or 2 of section 8.8. A form reaches the mark when it has class O+ on every not-seen set that is not excused, and at least one is not excused.

With set N1 excused by (i): **a form reaches the mark exactly when its class on N2 is O+,** that is, when T1 and T2 of the form are both met on N2 over the five evaluations. Its pattern is then F. If N2 is uninformative by condition 1 or 2, both sets are excused and no form reaches the mark. If N2 is uninformative for a form by condition 3, or its size bar is not decided, or its class is X, O- or O?, that form does not reach the mark. T3 does not enter the mark: "size and order" and "met in full" are both of class O+.

### 9.7 The combination sentence, and the rule that the campaign names

One of four fixed sentences is printed after the two pattern sentences. Where a form reached the mark, the words "on {sets}" read "on N2, on one family only".

| Case | Fixed sentence, with the slots filled as far as the gate fixes them | Rule named |
|---|---|---|
| both | "Both registered forms reached the registered mark for transfer on N2, on one family only. By the rule fixed before the test the campaign names form V as its rule: it also repairs the development misfit on set U and has a stated reason. Form R is the only one of the two that was fixed before set U was measured." | form V |
| V only | "Form V reached the registered mark for transfer on N2, on one family only; form R did not ({pattern of R}). By the rule fixed before the test the campaign names form V as its rule. Form V was chosen in hindsight on the outcomes of round 3; this is its first prospective result." | form V |
| R only | "Form R reached the registered mark for transfer on N2, on one family only; form V did not ({pattern of V}). By the rule fixed before the test the campaign names form R as its rule. The two changes of form chosen in hindsight did not reach the mark on these families." | form R |
| neither | "Neither registered form reached the registered mark for transfer ({pattern of R}; {pattern of V}). The campaign names no rule." | none |

{pattern of R} and {pattern of V} read "pattern F, one set" or "pattern G, nothing decided". The sentence of case "R only" ends "on these families", as the lock fixed it for two sets; in this test it is printed for N2 alone, after the words "on N2, on one family only" (listed in the freeze notes).

**Always printed after it:** "Two forms were read against the same bars on the same orbits; this raises the chance that at least one of them reaches a word by sampling alone, at most to twice the chance of one form, and not at all where the two forms give the same radius; no correction was made."

### 9.8 Wording rules

"Transfer" is used only for the not-seen sets. "Met its registered bars" is the strongest wording. Every sentence names the horizon. There is no count of sets and no summary word. The sentences are symmetric in the forms, so that the same data are never called transfer under one name and not under the other. A test of the pipeline compares the 80 templates of `r4_sentences.LOCK` with the lock file letter for letter. A second test compares every fixed text of the code with Appendix C of this text, in both directions and letter for letter, as design 6.3 asks (`test_r4_analysis.py`, `test_the_fixed_sentences_stand_in_appendix_c_of_the_protocol_letter_for_letter`; a third test shows that a copy of this text with one changed letter in a block is refused). The second test reads this file where it lies in the campaign folder; it is among the tests of the pre-freeze step of section 13.1.

## 10. The horizon part

No horizon outcome enters a set verdict, a word of a form, a pattern or the mark.

### 10.1 Lists, runs and the rung plan

- **Lists.** The earliest 24 selected deciding orbits of N2 and of N3, in the order of the sealed selection, are followed to 32,000 periods. There is none for K and U4, and none of N1, which is not run. Hierarchical members of N2 are not in the list.
- **Runs.** One long run per planned neighbour, with the seed, the rung number and the draw index of the main run, read at 2,000, 4,000, 8,000, 16,000 and 32,000 periods, by a copy of the frozen run function without its block of spectral lines, which label v2 does not read (`r4_workers.py`, on the manifest). Every long run whose index is a multiple of 8 is run again at tolerance 1e-15.
- **The rung plan,** written per set before any long run, after the main runs. For each orbit of the list it holds the rungs within -0.75 to +0.5 decades of rho_50 at 2,000 periods (the window -0.75 <= log10(rung / rho_50) <= +0.5 in double precision, with no tolerance), at most the six nearest by abs(log10(rung / rho_50)), the lower rung on a tie, and always both rungs of the crossing pair. An orbit whose rho_50 at 2,000 periods is censored, or whose main runs are not complete, gets no plan and no long run and counts as planned and not scored.
- **Scored orbit** (entry 27, decision 4). An orbit of a horizon list is scored when it has a plan and every planned long run has a result. At 8,000 and at 32,000 periods its rho_50 is read on its planned rungs by the rule of section 4.4, the planned rungs taken as the ladder: it lies inside the planned rungs, or below the lowest planned rung, or above the top planned rung.

### 10.2 Conditions per family

A family is left out of H1 to H4, and named, when one of four conditions holds, each read on whole numbers over the neighbours of every planned orbit of the list in force:

- (a) 4 x scored < 3 x planned, the orbits of its horizon list. An orbit that leaves its planned rungs is scored; the orbits that count against (a) are those without a plan and those with a planned long run without a result.
- (b) 20 x E > L, with L the neighbours on the planned rungs that are regular at 2,000 periods and not regular at 32,000, and E those of them that miss the energy condition of label v2 at that horizon, whatever else they miss; with L = 0 the condition does not hold. For a run that ended before the final horizon the energy value is the record's own.
- (c) 50 x C > R, with R the long runs re-checked at tolerance 1e-15 and C those whose label at 32,000 periods changes.
- (d) a neighbour of a long run has a label at 2,000 periods that differs from that of the main run. The pipeline reads this on regular against not regular, as criterion e of the gate is read; a difference between two words that are both "not regular" is counted beside it and decides nothing (entry 33, decision 11).

A neighbour without a label at a horizon is left out of these sums. If one family is left out and the other enters, the statistics are formed on the family that enters, and a sentence of the pipeline names the family left out: "Horizon: left out of H1 to H4 by the registered conditions: {reasons}.", with {reasons} "set {S}: condition {letters}"; the letters of a family are joined by ", " and the families by "; ". If no family enters, a family without a letter is given the letter a in that sentence. If no family enters, the horizon part is uninformative, and its sentences are "Horizon: no family met the registered conditions ({reasons}); no horizon statistic is given." and the sentence headed "Always" below.

### 10.3 H1, the size of the change, read with bounds

**The bar.** M is the median, over the scored orbits of the families that enter, of the change log10(rho_50 at 32,000 periods / rho_50 at 2,000 periods), or of the bound of an orbit that left its planned rungs. The bar is M at least -0.05 dex, read in double precision. It chooses between the words "inside the registered limit of 0.05 dex" and "beyond the registered limit of 0.05 dex: the radius read at 2,000 periods does not carry to 32,000 periods at the registered level".

**An orbit that leaves its planned rungs enters with a bound** (entry 27, decision 4), so that a loss cannot leave the statistic by being large. The readings, each the one under which a loss counts as a loss:

1. The two horizons read for this are 8,000 and 32,000 periods.
2. An orbit that lies below its lowest planned rung at one of them enters as a bound below, log10(lowest planned rung / radius at 2,000 periods), also when it lies inside or above its planned rungs at the other. Otherwise an orbit that lies above its top planned rung at one of them enters as a bound above, log10(top planned rung / radius at 2,000 periods). Every other scored orbit enters with its change.
3. In every median an orbit that enters as a bound enters with its bound as its change.
4. In the counts of the sentence a bound below is "smaller" and a bound above is "larger", whatever its size; every other orbit is counted by the sign of its change.
5. In the share {p}, an orbit that enters as a bound counts as changed by more than 0.10 dex; every other orbit counts when the absolute value of its change is above 0.10.
6. **The three print forms of a median.** Let L be the lower and U the higher of the two middle values (L = U for an odd count). "Below" holds when an orbit that enters below has a bound that is not smaller than L; "above" holds when an orbit that enters above has a bound that is not larger than U. A bound equal to a middle value counts. When "below" holds and "above" does not, the median is printed as "at most {M}", and H1 reads "beyond the registered limit" whatever the value. When "above" holds and "below" does not, it is printed as "at least {M}", and the limit is read on its value. When both hold, the median is printed as it is, the word "dex" is followed by ", which the orbits entered as bounds limit on neither side", and H1 reads "beyond the registered limit" whatever the value. Otherwise it is printed as it is.

**The H1 sentence.** "Horizon, size: for {n} in-scope orbits of {sets}, followed with the same neighbours for 32,000 periods (16 times the registered horizon), the measured radius at 32,000 periods was smaller than at 2,000 periods for {a}, equal for {b} and larger for {c}; in these counts {u} orbits whose radius left the planned rungs at 8,000 or at 32,000 periods entered as bounds: {u_low} below the lowest planned rung, counted as smaller, each with the change to that rung, which is the least that such an orbit lost; {u_high} above the top planned rung, counted as larger, each with the change to that rung. The median change was {M} dex (a factor {F}), {inside the registered limit of 0.05 dex / beyond the registered limit of 0.05 dex: the radius read at 2,000 periods does not carry to 32,000 periods at the registered level}. {p} of the orbits changed by more than 0.10 dex, the orbits entered as bounds among them. Median per set: {...}; per band of turns of the slower rhythm: {...}. Label v2 becomes stricter as the horizon grows, because its chaos indicator has more time to cross its limit; a smaller radius at a longer horizon mixes a change of the motion with a change of what the indicator can detect." With {u} = 0 the part from "; in these counts" to the full stop reads "; no orbit left its planned rungs", and the words ", the orbits entered as bounds among them" are left out. {sets} is the names of the families that enter, joined by " and ". The two bands of turns are "20 to 40 turns" and "more than 40 turns". {F} is 10 to the power of M and carries the words "at most" or "at least" of {M} (lock section 7); the medians per set and per band are printed by the same rule, with the text ", which the orbits entered as bounds limit on neither side" where it applies.

**Stated limit.** The bound of an orbit that enters below is the least loss that its planned rungs can show; how much more it lost was not measured, because no neighbour below its lowest planned rung was run for the long horizon. H1 is a statement about the median orbit; the count {u_low} of the sentence is what shows orbits that left their planned rungs (section 11, S8).

### 10.4 H2, H3 and H4

- **H2, the trend.** With [N1] the net number of regular neighbours lost between 2,000 and 8,000 periods (regular at 2,000 and not at 8,000, minus the reverse), summed over the planned rungs of the scored orbits of the families that enter, and [N2] the same between 8,000 and 32,000 periods (these two letters are counts here, not sets): q = [N2] / [N1]. H2 is read when [N1] is at least 30. The interval: 10,000 resamples, with replacement, of the scored orbits of the families that enter, pooled in the order N2, N3, each in the order of its table; one call `integers(0, n, size=(10000, n))` of the stream [20270111, 4]; the 2.5th and the 97.5th percentile by the arithmetic of section 8.1, with its rule for infinite values; a resample whose first step has a net loss of 0 or less counts as q = plus infinity. Words: "shrinking" (the upper end is below 1); "not shrinking" (the lower end is 1 or more); "not decided" otherwise. This is the one interval of the test that chooses a word.
- **The H2 sentences.** Shrinking: "Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the losses shrank over the horizons measured. They did not stop." If [N2] is 0 the last sentence reads "None was lost in the last step." Not shrinking: the same beginning, then ": the losses did not shrink over the horizons measured. The measurements give no ground for a statement about horizons longer than 32,000 periods." Not decided: the same beginning, then ": the interval holds 1, and whether the losses shrink was not decided." Not read: "Horizon, trend: the net number of regular neighbours lost between 2,000 and 8,000 periods was [N1], fewer than the 30 that the registered reading needs; no trend was read."
- **H3, the inner region.** Of the neighbours on planned rungs of at most 0.5 x rho_50 that are regular at 2,000 periods, the number not regular at 32,000 periods; rho_50 is the radius at 2,000 periods; over the scored orbits of the families that enter. Sentence: "Horizon, inner region: of [n] neighbours at no more than half of the measured radius that were regular at 2,000 periods, [k] were not regular at 32,000 periods."
- **H4.** T1, T2 and T3 of both forms on the scored orbits of the families that enter, with the radii at 2,000 and at 32,000 periods side by side; evaluation 1 only; near pairs among the planned rungs of each orbit; C0 and the two opponents refitted at each horizon; a radius outside the planned rungs is a censored radius. No verdict.
- **Always printed:** "Nothing was measured beyond 32,000 periods. No measurement of this campaign bears on all time."

**No registered sentence extrapolates to unlimited time** (entry 25, decision 9). An extrapolation under assumed laws may stand in an appendix of the report headed as such; the words "radius for unlimited time" are not printed.

### 10.5 What is stated in advance about H1 and H2 (simulation S8; entry 33, decision 5)

Simulation S8 drew 2,000 horizon lists per case from a development run in which 16 in-scope orbits of the six round-3 sets were followed to 32,000 periods (2 orbits each of sets A and D, 3 each of sets C2, L, H and U of round 3), under three models: A, lists drawn in two stages from the 16 orbits; B, lists with the share of orbits below 40 turns that the stored labels of N2 and N3 show (20 of 48; 13 of 32), each part drawn from the development orbits of its kind; C, one family (half of the list) that loses and gains no neighbour.

| Model | Orbits in the list | shrinking | not shrinking | not decided | not read | H1 inside its limit |
|---|---|---|---|---|---|---|
| A | 48 | 0.569 | 0.0285 | 0.4015 | 0.001 | 0.9925 |
| B | 48 | 0.487 | 0.043 | 0.4695 | 0.0005 | 0.988 |
| C | 48 | 0.4175 | 0.006 | 0.516 | 0.0605 | 1.000 |
| A | 32 | 0.489 | 0.014 | 0.4825 | 0.0145 | 0.987 |
| B | 32 | 0.408 | 0.025 | 0.558 | 0.009 | 0.984 |
| C | 32 | 0.335 | 0.000 | 0.402 | 0.263 | 1.000 |

The list that is run has 48 orbits (24 of N2 and 24 of N3). The rows for 32 orbits apply only if cut 3 is applied at the second decision point (section 12); the pipeline then prints after the H2 sentence its own text "Stated in advance: with cut 3 of the registered order of cuts, which was applied, 'not decided' was the likely word of this reading." whatever the word of H2.

- **H1 is a guard and not a test with two live outcomes.** On these simulated lists H1 was inside its limit in 0.984 to 1.000 of the lists of 48 and of 32 orbits. It guards against a family that behaves differently from the development orbits.
- **H2.** At 48 orbits "shrinking" was the most frequent word in models A and B (0.569 and 0.487) and "not decided" in model C (0.516). "Shrinking" is the favourable word; a reader should weigh a "shrinking" outcome with these chances in view. The lock's sentence that "not decided" is the expected word of H2 holds in one of the three models and is not repeated here (entry 33, decision 5; listed in the freeze notes).
- **With bounds.** In a made-up model in which 40 % of the orbits of a list were made to leave their planned rungs below, H1 still read "inside" in 0.46 of the lists of 48 orbits; with half or more it read "beyond" in every list.
- **Limits.** The 16 development orbits are of seen families; none is a co-orbital orbit of the quasi-satellite type or a planetary-type resonant orbit, the families of N2 and N3, so the figures give no chance for N2 or N3. Model B draws its orbits below 40 turns from 5 development orbits. Entry 33, decision 5, words this limit as "none co-orbital or resonant". This text does not repeat those words, which entry 34, point 1, corrects as not exact: 3 of the 16 are elliptic Lagrange solutions of set L of round 3, a family that the lock itself describes as having two light bodies sharing one orbit around a heavy body, so the text names the two families of N2 and N3 in the place of the general word.

## 11. The simulations

The simulations use development data of rounds 1 to 3 and made-up tables only, never a pilot outcome and never a test orbit. S9 was made before the lock; S1 to S8 were run between 17:57 and 18:29 GMT on 27 December 2026, before the lock was registered, with the statistics of `r4_stats.py` version 1.1 as it stands on the manifest. **Rule for changes** (lock section 11): no bar value moves after the lock. The only bar or word that a simulation can move is the band of T3 of a set, or the withdrawal of its words "ahead" and "behind", by the rule of row S3. The other rows add a clause or a figure to a sentence. `results/134_round4_sims/SUMMARY.md` holds one row per simulation and names every place where a simulation rule needed a reading. That file proposes config entries for S1 (p_lo equal to p_hi) and for S5 (0.0005 and 0.931) that entry 33, decisions 1 and 4, replaced; the figures of this section hold.

| # | What it asked | What it gave | What it changed |
|---|---|---|---|
| S1 | Is the order bar T2 a coin toss near its value? Samples of 64 and of 48 orbits drawn in two stages (the set is resampled with replacement, then the sample is drawn with replacement from the resampled set) from each development set that has at least 32 orbits on one ladder; 20,000 samples per case | The standard deviation of the T2 difference and the share of samples that met the bar, per stand-in set and form (table below) | the clause "within 0.03 of the bar ..." and the standard deviation in every T2 sentence |
| S2 | What can "size and order" be reached by? T1 and T2 for rules that read only the labels of a family; 10,000 samples of 64 orbits per case | Rules fitted on another sample of the family met both bars in 0.0005 to 0.9309 of the samples over 26 cases, and in at least one half of the samples in 10 of them; a monotone function of one label fitted on the scored orbits themselves, up to 0.9964 | the fixed clause of every "size and order" sentence |
| S3 | Can "ahead" be reached, and does a noisy opponent hand it out? Cases (a) and (b), and two nulls, (c) and (d), the second for each form, on two stand-in families | the table of the nulls and the paragraph on cases (a) and (b) below | **the band of T3: 0.06; the words are kept** |
| S4 | Does T1 with censored radii as bounds give its three outcomes? 93,600 made-up sets with 10, 30 and 50 % of the radii censored | no fault of the code; the three outcomes occur at each share | nothing |
| S5 | What is the chance that a control is missed by sampling alone? 20,000 two-stage samples of 32 orbits | the control check on K missed in 9 of 20,000 samples (0.00045); bar C met in 18,624 of 20,000 (0.9312) | no figure is carried by a control sentence (below) |
| S6 | Is "not decided" rare under the five evaluations? | largest share of simulated sets with a bar not decided: T1 0.008, T2 0.046, T3 0.029, K 0.002, C 0.024 | nothing; none is above 0.20, so no limit is stated beside a bar |
| S7 | Are the lists long enough? Counted in-scope candidates against 1.5 times the quota | no list is short (smallest ratio 1.72, K) | no list is lengthened |
| S8 | What are the chances of the H2 words, and is H1 a guard? | section 10.5 | the protocol sentences of section 10.5 |
| S9 | Bar W on the 446 linearly unstable orbits of rounds 1 to 3, by strength of the multiplier | section 8.5 | nothing; the figures are printed beside the bar |

**S1: the clause and its figures** (entry 33, decision 1). The clause speaks of "stand-in families whose own difference lay between 0.00 and +0.06". Five stand-in cases of S1 have their own difference in that window. "Met the bar" is read as the pipeline reads T2: a sample whose radii spread over less than 0.5 decades did not meet it.

| Stand-in set of round 3 or of development; form | Own difference | Own spread (decades) | Share of samples of 64 orbits that met T2 as the pipeline reads it | Share in which the difference alone was at least +0.03 in all five evaluations | Standard deviation of the difference | The same two shares at 48 orbits |
|---|---|---|---|---|---|---|
| D; form R | +0.016 | 0.18 | 0.0 | 0.08885 | 0.0096 | 0.0; 0.1194 |
| D; form V | +0.005 | 0.18 | 0.0 | 0.00215 | 0.0057 | 0.0; 0.00535 |
| H; form V | +0.046 | 0.46 | 0.0596 | 0.63365 | 0.0303 | 0.0644; 0.60005 |
| U; form R | +0.016 | 1.02 | 0.35675 | 0.35675 | 0.0486 | 0.3553; 0.3553 |
| devH; form V | +0.037 | 0.39 | 0.07305 | 0.48565 | 0.0430 | 0.0822; 0.48075 |

The figures entered in the config are the lowest and the highest of the first share: p_lo 0.0 and p_hi 0.35675 at 64 orbits (0.0 and 0.3553 at 48), printed "0.00 to 0.36". Four of the five cases are narrow sets, on which the order bar itself is not read; the low end 0.00 comes from them. The standard deviation printed in a T2 sentence is one number: the median over the 16 cases (a stand-in set with one form) whose spread is at least 0.5 decades, with two-stage samples: 0.04586042613437784 at 64 orbits, with a range from 0.037 to 0.069 over the 16 cases, and 0.05013941243122248 at 48 orbits, with a range from 0.040 to 0.073. Two of the 16 cases are the development set devR2b (37 orbits of equal masses, whose stored outcomes are over 300 or 382 periods and not 2,000); they have the two largest values (0.064 and 0.069 at 64 orbits) and set the upper end of the range. Without them the median is 0.044 at 64 orbits and 0.048 at 48; the figure entered is the larger one, as entry 33, decision 1, fixes it. The lock says that the clause window is "about one such standard deviation wide"; by S1 the window of 0.03 is 0.65 of that standard deviation at 64 orbits and 0.60 at 48. **Difference from the lock's letter, listed in the freeze notes:** the lock asks for S1 "on a ladder built by 3.4"; S1 was run on the stored ladder of each development set, because the stored shares exist on the stored rungs only. No bar and no word reads these figures.

**S1 and the mark.** No simulation gives the chance that a form reaches the mark for transfer by sampling alone, for one family or for two. The nearest figures are these. In S1, a form whose radii were shuffled among the orbits of a development set (the size of the form without its order) met the order bar in at most 0.022 of the samples of 64 orbits (433 of 20,000, development set devC2, form R; `results/134_round4_sims/S1/REPORT.md`). In S2, rules that read only the labels of a family met both bars in up to 0.93 of the samples (next paragraph). Both are figures for seen families.

**S2: the clause** (entry 33, decision 3; the lock names no rule and fixes no words; the simulation took an isotonic fit on one label and linear and quadratic least squares): "In simulation S2, on development families, rules that read only the labels of a family met the size bar and the order bar in these shares of the samples of 64 orbits: rules fitted on another sample of the family (a monotone function of one label, or a linear or quadratic fit of the labels), 0.00 to 0.93 over 26 cases and at least one half in 10 of them; a monotone function of one label fitted on the scored orbits themselves, up to 0.996." The 26 cases are those whose scored set spans at least 0.5 decades. The lowest share is 5 of 10,000 (set L of round 3, a monotone function of e) and the highest 9,309 of 10,000 (development set devC2, a monotone function of log10 m1); the figure 0.996 is 9,964 of 10,000 (set U of round 3, log10 X). The clause says in advance that a word "size and order" does not by itself show that a form holds more than the labels of a family hold.

**S3: the band of T3.** Stand-in families: the round-3 test sets L and U, each with its 64 in-scope orbits as measured, on its stored ladder. Opponents: rule Q with all terms of degree at most 2 in three labels (10 coefficients) and rule N with 6 neighbours. Nulls: (c) a copy of rule Q fitted on a resample of the other orbits, whose true difference to the opponent is zero by construction; (d), for each registered form, the difference to the opponent with the sign of every orbit's difference drawn at random, which is a form with no true advantage and with the discordance that the form has against the opponent. 20,000 samples for each null, stand-in family and quota, each from its own generator `numpy.random.default_rng([20270104, 73, f, q])` for null (c) and `[20270104, 73, f, q, g]` for null (d), with f = 0 for L and 1 for U, q the quota, g = 0 for form R and 1 for form V. Samples that read "level", of 20,000:

| Quota | Set | Null | Band 0.03 | 0.04 | 0.05 | 0.06 | 0.08 |
|---|---|---|---|---|---|---|---|
| 64 | L | (c) | 16,384 | 19,034 | 19,702 | 19,962 | 20,000 |
| 64 | L | (d) form R | 10,531 | 14,761 | 16,342 | 17,558 | 19,424 |
| 64 | L | (d) form V | 11,582 | 13,816 | 15,573 | 17,953 | 19,171 |
| 64 | U | (c) | 18,267 | 19,789 | 19,984 | 20,000 | 20,000 |
| 64 | U | (d) form R | 13,174 | 15,484 | 17,845 | 18,773 | 19,750 |
| 64 | U | (d) form V | 15,508 | 18,310 | 19,245 | 19,850 | 19,994 |
| 48 | L | (c) | 11,975 | 15,204 | 17,538 | 18,901 | 19,845 |
| 48 | L | (d) form R | 9,568 | 12,364 | 14,599 | 16,471 | 18,683 |
| 48 | L | (d) form V | 9,495 | 12,266 | 14,611 | 16,371 | 18,598 |
| 48 | U | (c) | 14,729 | 17,512 | 19,309 | 19,852 | 19,996 |
| 48 | U | (d) form R | 12,089 | 14,319 | 16,587 | 18,088 | 19,421 |
| 48 | U | (d) form V | 14,474 | 16,711 | 18,525 | 19,383 | 19,933 |

The smallest band at which every row of a quota holds at least 16,000 is 0.06, at 64 orbits and at 48; it is set at both quotas by null (d) on set L. "One band per set" is read as one band per quota, the same for every set, since the stand-ins and the opponents are the same. Three runs of the script gave the same samples; 4,800 samples formed a second time with the functions that the lock names gave the same whole numbers; a reviewer recomputed the band with code of its own (entry 32; return of the review, no kept file); and for the brief of entry 33 the table was counted again from the 240,000 stored samples (60 of 60 counts equal). Outputs: `results/134_round4_sims/S3/s3_band.json` (SHA-256 `1fcc33851fd8b75f634c7294286eb13a89a46809fd266781d511b8cc7329cb47`) and `s3_samples.csv` (`2e050c7eb887a0b5b163419deade312e363ccea691eaa8ceec52984e967c069e`), under `r4_stats.py` with the SHA-256 `5406074726866878bec518e879d9899f757574f477580be50e3918984062118c`. At the band 0.03, the value of the lock before the band rule was applied, null (d) read "level" in as few as 9,495 of 20,000 samples (form V on set L at 48 orbits).

**S3, cases (a) and (b)** (`results/134_round4_sims/S3/s3_cases_a_b.md`; development data; they move nothing: the band follows from the nulls alone). (a) A stand-in for a perfect prediction, the radius measured from one half of the stored neighbours (16 per rung) and scored on the other half, read "ahead" at the band 0.06 on both stand-in sets: differences +0.166 and +0.192 on set L, +0.070 and +0.067 on set U. On set U this lies 0.007 to 0.010 above the band, and in samples of 48 orbits it read "ahead" in 0.848 and 0.724 of the samples. (b) A label rule fitted on another sample of the family (linear or quadratic, sets L, devL, H, devH) read "level" at the band 0.06 in 7 of 8 cases and "behind" in one (differences -0.065 to +0.036). So "ahead" can be reached at the band 0.06 by such a stand-in, on set U with little room; and a rule that knows only the labels did not reach it in these eight cases.

**S5: no figure in a control sentence** (entry 33, decision 4). The rule of the lock: if the chance that the control check on K is missed by sampling alone exceeds 0.10, or bar C is met in fewer than 0.80 of the draws at its development difference, the sentence "not as expected" or "not met" carries the figure with the words "registered before the test; it says nothing about the cause of the miss observed". Neither holds: K was missed in 9 of 20,000 samples (the largest figure over every reading of "that chance" is 0.0022), and C was met in 18,624 of 20,000. Neither control sentence therefore carries the lock's figure clause. The pipeline prints, among the appended clauses of a control that was missed, its own text "By the rule of simulation S5 this sentence carries no figure ({what} {v}; the figure is carried {when})."; this is an addition to the lock, accepted because it makes a miss harder to put down to sampling. The config holds K 0.00045 and C 0.9312; in the pipeline's four decimals the first prints as "0.0004" and the second, with three decimals, as "0.931". The figure for C is an upper figure: the development difference of C was read on the orbits on which form V was chosen.

**Limits of the simulations.** No simulation was written a second time by another agent, and no statistician read the scripts. S1, S2, S5 and S8 were run again for the brief of entry 33 with byte-identical outputs. The stand-ins are seen families. The opponents of N2 (12 coefficients) and of N3 (9 coefficients) were simulated nowhere, because no development family has their labels. S8 rests on 16 development orbits. The outputs and their checksums are listed in `results/134_round4_sims/SIMS_SHA256.txt` and on the manifest.

## 12. Cost rule, the second decision point, the order of cuts

The cost rules read CPU time and counts only.

**The projection as a formula (CPU hours).** With c_F the mean CPU seconds of a pilot run of family F at 2,000 periods on the rungs of its test ladder, R_F the number of rungs of its test ladder, and n_F the orbits that the walk takes by the stored labels (84 for N2: 64 deciding, 12 hierarchical, 8 linearly unstable; 80 for N3: 64 deciding, 16 linearly unstable):

- main_F = n_F x R_F x 32 x c_F / 3,600 for N2 and N3; main_K = 3; main_U4 = 6.5; every term of N1 is 0, because the gate is not met;
- re-check = 0.13 x (the sum of the main terms);
- long_F = (orbits of the horizon list of F) x 6 x 32 x c_F x 16 x 1.3 / 3,600 for N2 and N3;
- stage 1 and second code = 5;
- projection = the sum of all terms.

**Ceiling: 240 CPU hours** (entry 28, decision 1: 1.2 x 196.2, the plan by this formula with N1, rounded up to the next 10). There is no outside deadline; the cost is wall time only.

**The order of cuts** (entry 25, decision 10; entry 26, decision 12), one at a time until the projection is at or below the ceiling:

| Cut | What it removes | With set N1 not run |
|---|---|---|
| 1 | the horizon list of N1 | without an object; still taken in its order when the projection is above the ceiling at the second decision point: it changes no run, the cost file lists it, and the conclusion then prints the cut sentence of cut 1 (section 9.3; entry 34, point 3) |
| 2 | control U4, and with it bar C | has an object; can be applied before the freeze only |
| 3 | the horizon lists of N2 and N3, from 24 to 16 orbits each | has an object |
| 4 | the quota of N1, from 64 to 48 | without an object |
| 5 | the quota of N3, from 64 to 48 (the limit of condition 1 of section 8.8 is then 30) | has an object; can be applied before the freeze only |

**First decision point, before the freeze, from pilot timings:** projection 80.1 CPU hours (section 5.4). No cut is applied; the config key `cost_rule.cuts_applied_before_the_freeze` is an empty list.

**Second decision point, after the main runs and before any long run.** Stage `cost` forms the projection again, in CPU hours: the main term of each set that was run is the sum of the field `cpu_total` over its main runs divided by 3,600; re-check = 0.13 x the sum of the main terms; the long term of a family is the sum, over the orbits of its horizon plan, of the `cpu_total` of the orbit's main runs on its planned rungs, x 16 x 1.3 / 3,600; stage 1 and second code = 5. Only cuts 1 and 3 can still be applied there. Cut 3 keeps the earliest 16 orbits of each horizon list; the plan file is not rewritten, and condition (a) of section 10.2 then counts 16 planned orbits. If the projection is above the ceiling after cuts 1 and 3, the cost file says so and the long runs go on with 16 orbits per list; the lock names no further step. The coordinator logs the checksums of the cost file and of the plan files before the first long run (section 13.3).

**The sentence for a part that was cut:** "{Part} was not run: cut {i} of the registered order of cuts was applied {before the freeze / after the main runs}, at a projected cost of {h} CPU hours against the ceiling of 240." {Part} is one of the pipeline's five texts (Appendix C, `CUT_PARTS`); for a cut at the second decision point {h} is the projection that was above the ceiling. If the cut sentence of cut 1 is printed, the report says beside it that the cause is the gate: the horizon list of N1 was not run because set N1 is not run (section 5.2), and cut 1 changed no run (entry 34, point 3; section 9.3).

## 13. Order of operations

### 13.1 Before the freeze

The coordinator, or an agent on the coordinator's instruction. Steps 1 to 6 were done when this text was last built, with the limits that each step states; step 7 follows it, and `LOGBOOK.md` records how it ended.

1. **The two fixed readings** of section 8.9 are formed by kept scripts (done 27 December 2026, after 22:19 GMT).
2. **The config is filled in one edit** (entry 33, decision 15; done at 22:52 GMT): the gate of N1 (not met, with the criterion text), the checksum of the ladder file for N1, N2 and N3, the T3 bands, the simulation figures, the fixed readings. Two texts of the config were corrected once more by the repair of step 4 (`analysis.seed_text`, which still called the seeds "PROPOSED", and `fixed_readings.text`, which did not say that the two hierarchical pilot orbits of N2 did not enter the label rule). The config is checked by `experiments/139_round4_freeze/prefreeze_config_check.py`, which opens no list, label, pilot or ladder file: on the config as it stands it reported "Nothing found.", 28 leaves that differ from the config as it stood before the filling (17 entries filled and 11 texts corrected; that earlier config is kept as `results/139_round4_freeze/config_round4.before_fill.json`, and the check compares its SHA-256 with the one given to it) and 33 comparisons with source files, all equal. The check shows a changed text in full and does not judge its wording. The pipeline's own check `check_test_config` returns true, and `effective_plan` gives: N1 not run ("gate"); N2 64 deciding, 8 linearly unstable and up to 16 hierarchical orbits, horizon list 24; N3 64 and 16, horizon list 24; K 32 and 8; U4 32 and 8; no cut.
3. **The three test files of the pipeline** (192 tests: 83 of the stages, 102 of the analysis, 7 of the join) passed with the files as they stood before this text was last built, and they are run again on the final files immediately before the manifest is written (entry 35, decision 1; step 7, check (d)). With the config as first filled, 5 of the then 190 tests failed, each because the helper `made_up_config` of `test_r4_analysis.py` took the simulation figures and the fixed readings from `config_round4.json` and its assertions expected them null; the repair of step 4 sets those entries to null inside the helper (a change of a test file, of no pipeline module) and added two tests, which compare the fixed texts with Appendix C (section 9.8). **The three trials were repeated with the files as they will be frozen** (entry 34, point 9; `README.md`, step 3.1.4, asks for it). The coordinator started them at 00:20 GMT on 28 December 2026, in this order, and each ended with exit code 0. (i) `rehearse_made_up.py`: 24 branches reached, as in the earlier runs; its record names the checksums of the four analysis modules, which equal the files on disk (`r4_sentences` 1.3). (ii) `rehearse_guards.py` **with 8 worker processes:** 17 steps, of which 11 are refusals; 768 fresh neighbour runs, 768 of them equal to the stored round-3 records outside the timing fields, and 96 re-check runs; the stages `neighbours` and `recheck` report no job failed and none lost; 65 seconds of wall time; record written 00:21 GMT. The record notes that `LOGBOOK.md` changed while the trial ran (entry 34 is dated 00:21 GMT) and that none of the three checksums of the trial stands in it. (iii) `rehearse_test_path.py` with 4 worker processes: 21 steps, of which 5 are refusals; stage 1 of K, U4, N2 and N3, and `not_run.json` alone for N1; 1,536 main runs and 256 long runs; the analysis of every set and the conclusion, which prints the registered sentence of set N1 and gives pattern G for both forms; the module that serves the test lists never loaded; 411 seconds of wall time; record written 00:28 GMT. The records of (ii) and (iii) name the checksums of the eight pipeline modules, which equal the files on disk. All three records lie under `results/137_round4_test/rehearsal_dev/` (`made_up_outcomes/`, `_guard_trial/guard_trial.json`, `_test_path_trial/test_path_trial.json`); the trials ran on development orbits and made-up tables, and nothing in them is a test result. **Not repeated from stage 1:** the rehearsal on development stand-in sets (last made 20:50 to 21:39 GMT, 27 December 2026; its analysis and conclusion stages again at 22:40 GMT with `r4_sentences` 1.3); by entry 34, point 9, no file that its run stages read has changed since 20:50 GMT on 27 December.
4. **Adversarial reviews** of this text and of the freeze notes (against the lock, against the code, by a cold reader), a check of the config and of the fixed readings, and one repair (entry 33). The repair changed no pipeline module.
5. **The two earlier freeze manifests are verified:** `shasum -a 256 -c ROUND3_FREEZE_MANIFEST.txt` must give no line other than OK, and `shasum -a 256 -c experiments/080_lockbox/FREEZE_MANIFEST.txt` must name `PROTOCOL.md` alone, which differs since round 3. The same check is made once more after the test.
6. **`ROUND4_FREEZE_NOTES.md` is written:** every difference between the lock and the frozen test with its reason; the T3 band with the checksums of the S3 outputs; T_text and T_own with the checksum of the comparison report; the cuts made before the freeze (none); the gate result with its checksum; the amendments of the rule text; the texts that the pipeline prints and the lock does not fix; the readings where the lock is silent; what was seen before the freeze.
7. **The pre-freeze check** (entry 34, point 8). Entry 33 names it ("Then the manifest, the pre-freeze check and the freeze"); no script of the campaign prints a word "ready" (`prefreeze_config_check.py` checks the config alone and prints "Nothing found."). The coordinator writes the manifest; then an agent that wrote none of the listed files checks, on the manifest as written and before its checksum is entered in the logbook, that (a) every line of `shasum -a 256 -c ROUND4_FREEZE_MANIFEST.txt` is OK; (b) every path of `r4_lib.FREEZE_FILES` is on it; (c) `prefreeze_config_check.py` reports "Nothing found." on the config that the manifest lists, with the SHA-256 of the config before filling given to it; the check writes its output to a scratch file, which is compared with the stored output `results/139_round4_freeze/prefreeze_config_check.out` (entry 35, decision 5; the stored output is a file of the manifest, and the call in the README of experiment 139 would write over it); (d) check (a) holds for every file that the three test files ran on, with the kept output of that test run (entry 35, decision 1; the paragraph after this step); (e) the lock on disk has the registered SHA-256 and its checksum list gives 136 of 136; (f) no folder `results/137_round4_test/test_run/` exists; (g) every point of section 13.7 is closed by a logbook entry. The same agent reads sections 1, 5.2, 9.3, 13 and 16 of this text, the header and the new rows of the freeze notes, and the rows of Appendix B for entries 25 to 28 against the logbook. It returns "ready" or the list of what does not hold, and the registering line of section 13.2 is written only after "ready".

**Check (d) and the test files** (entry 35, decision 1). The three test files are run on the final files immediately before the manifest is written; 83, 102 and 7 must pass. The console output of that run is kept as `experiments/139_round4_freeze/tests_before_manifest.out`, and the file `tests_before_manifest.sha256` beside it lists the SHA-256 of every file of `experiments/137_round4_test/`, of `experiments/132_round4_rule/`, of `experiments/136_round4_second_code/code/` and of this text as they stood after that run, so that the lines of the manifest can be compared with the bytes that the tests ran on. Check (d) of the pre-freeze agent is that check (a) holds for every file those tests ran on, with that kept output. The agent does not run the test files after the manifest exists. Reason: once the manifest exists, 18 tests of the pipeline skip by design (17 of the stages and 1 of the analysis, which belong to the time before the freeze), and one stage test, `test_in_a_test_run_stage_2_needs_the_seal_and_the_anchor_in_the_logbook`, fails for that reason alone: it is not among the tests that skip, and one of its calls reads the real manifest when one exists (read in `test_r4_stages.py` and `r4_lib.check_seal`). "The three test files pass" can therefore not hold on the manifest as written. The agent of the independent read of 28 December 2026 showed this in a process that took the manifest as present and wrote no manifest file: stages 65 passed, 17 skipped, 1 failed; analysis 101 passed, 1 skipped; join 7 passed. It was not tried with a manifest on disk.

### 13.2 The freeze

- **The manifest.** The coordinator alone writes `ROUND4_FREEZE_MANIFEST.txt` in the campaign folder; its checksum is entered in the logbook after step 7 of section 13.1 returns "ready". It holds checksum lines only, one line `<SHA-256><two spaces><path>` per file; any other non-empty line makes every stage refuse. The reasons that the lock asks the freeze to list stand in `ROUND4_FREEZE_NOTES.md`, which is a line of the manifest (entry 33, decision 12).
- **What it lists** (entry 33, decision 17): the 80 paths of `r4_lib.FREEZE_FILES` (the eight modules of the pipeline, `config_round4.json`, `INTERFACE.md`, the rule text, the library and the second code, the five test lists and their label files with the code that serves them, the hierarchy rule of N2 and its code, the frozen code of round 3 and the label, the lock, the design, the environment file, the files of simulation S3, this protocol, the freeze notes, and the files of the first freeze without `PROTOCOL.md`), and the files of section 5 of `notes/21_round4_lock_vs_pipeline.md`: the generators and the code they share, the simulation scripts and reports, the comparison of the second code, the pilot result files with `gate_result.json`, the rest of the pipeline folder, the lock's checksum list, the scripts and outputs of the fixed readings, and `experiments/138_round4_pilot_runs/start.sh`. It lists further (entry 34, point 17): the check of the config with its output and the config before filling; the README of experiment 139; the second computations of the fixed readings; the two files of the mix note of bar W; notes 20 and 21 with their support folders; the two returns files; the builders of this text and of the freeze notes with their parts; and the kept start records of the pilots. By entry 35, decision 9, it also lists every file under `results/133_round4_pilot/pilot/` (the pilot records, results and kept start records; 64 files when this text was last built, counted by name, with the pilot result files and the start records named above among them) and the three trial records of section 13.1, step 3 (`made_up_outcomes/BRANCHES.json`, `_guard_trial/guard_trial.json` and `_test_path_trial/test_path_trial.json` under `results/137_round4_test/rehearsal_dev/`); nothing of the trial records is copied into the logbook. Section 6.3 of the freeze notes gives each as a path, or as a folder with its number of files. `LOGBOOK.md` is not listed.
- **The registering line.** The SHA-256 of the manifest is entered in `LOGBOOK.md` in a line of the fixed form `ROUND4 FREEZE MANIFEST SHA-256: <64 digits>`. The three registering lines (this one, `ROUND4 SEAL <set>: <64 digits>` and `ROUND4 ANCHOR SHA-256: <64 digits>`) are the only places where the checksum of a manifest, a seal or an anchor is written with its 64 digits. Every other mention of such a checksum that the coordinator or an agent writes, in the logbook and in any document, gives its first 12 digits (entry 33, decision 16). The files that the pipeline itself writes (the seal files, `seals_anchor.json`, the stage logs with their command lines) hold these checksums in full. Reason for the rule: the guards of the pipeline read the text of `LOGBOOK.md` only, and accept a checksum that stands anywhere in it.
- **What the freeze guard enforces.** With the config of the test every stage refuses unless the manifest exists, has only checksum lines, lists each of the 80 required files, shows no listed file with another SHA-256 than its present one, has the SHA-256 given on the command line, and that SHA-256 stands in `LOGBOOK.md`. The two analysis scripts take no checksum of the manifest on their command line: they make the same check for the files they need (their four modules, the three rule files and the config), require that no listed file differs, and take the checksum of the manifest from the anchor, whose own checksum they are given. Because every listed file is compared at every stage, a listed file that is edited after the freeze (a README, a note) makes every stage refuse; `LOGBOOK.md` is not listed. The only config that a test run accepts is `experiments/137_round4_test/config_round4.json` with the checksum that the manifest lists. No list of a test family and no pilot file is opened, and nothing is computed for an id that begins `r4n1`, `r4n2`, `r4n3`, `r4k` or `r4u4`, unless the freeze holds. A folder started under one config, manifest or anchor refuses another. With `RFI_UNSEAL_LOCKBOX` set, every module stops; nothing under a `sealed/` folder is opened and no catalogue is loaded. Round 4 opens no sealed data.

### 13.3 The run

From the campaign folder, with `experiments/137_round4_test/r4_run.py --config <the config> --manifest-sha256 <M> --stage <stage> [--set <S>] [--workers <n>] [--anchor <A>]`; section 3.2 of `experiments/137_round4_test/README.md` holds the block of commands as it is typed. **The driver `r4_drive.sh` is not used for the test** (entry 35, decision 2): every start of the test is a start of `r4_run.py` by that block, preceded by the manifest check. The sets are taken in the order K, U4, N2, N3, N1. A block stops at the first exit code other than 0.

**Environment and machine.** The Python environment is `.env/`, built from `env/lock.yml` (exact versions; `env/explicit-lock.txt` and `env/environment.yml` beside it; all three on the manifest) as `env/REBUILD_TEST.md` describes: Python 3.12, heyoka 7.15.0 (the Taylor integrator package), numpy 2.5.5, as read in the environment on disk on 28 December 2026. One machine: macOS, Apple silicon, 14 cores. **The number of worker processes W of the test** (entry 34, point 16): 4 for stage 1, as the dry run; 8 for the job stages if the guard trial with 8 worker processes ended without a fault, otherwise 5. That trial ended with exit code 0 and with no job failed or lost (section 13.1, step 3). **Decided (entry 35, decision 4): the guard trial with 8 ended without a fault, so the job stages run with 8; stage `predict` with 4; stage `second_code` with 3, as the README block has it.** The coordinator logs the number at the first start. The README allows 1 to 10; before that trial the pipeline had not been run with more than 5; the wall-time figure of section 5.4 assumes 8.4 CPU hours per wall hour. The number changes no result (section 6.2, pools; section 13.6).

**Before each start** the manifest is checked with `shasum -a 256 -c ROUND4_FREEZE_MANIFEST.txt`, the checksum of the manifest is compared with the registered one, and the output is kept; nothing is started when a line is not OK or the checksum differs (entry 33, decision 16). "Before each start" means before every start of `r4_run.py`, as the function `chk` of the README block does it, and the outputs are kept in the folder `results/137_round4_test/manifest_checks/`, which lies outside `results/137_round4_test/test_run/` (entry 34, point 5). The console output of every start is kept in the same folder (entry 35, decision 7); in the README block the function `r4` shows it and appends it to the file `console_output.txt` there.

**Step 0, the first command after the freeze: the state of every set.** It starts no stage, makes no folder and computes on no orbit; of the pilot's ladder file it uses the family names and the ladders and nothing else (the file is loaded whole). Expected: K, U4, N2 and N3 run; N1 not run, with the reason "gate". A refusal or another state: stop. No seal exists at that point, so a wrong entry of the config can still be corrected by a new config, a new manifest and a new logbook entry without a repeated stage. Three refusals of the pipeline that the lock does not carry (freeze notes, rows C49 and C50): a T_own below 1 % or a T_text below 1e-4 in the config; a null ladder for N2 or N3 in the ladder file; and a not-seen set that is not run for another reason than the gate, for which no fixed sentence exists, so that the conclusion stops.

**Step 1, for every set, before any neighbour run of any set.**

- Stage `predict`: the walk of section 6.2 in pools; for every served record labeller A, the frozen preparation, the closure after it, the hierarchy flag of N2, the scope, K and m, the library with seed 1 and seed 2, the level shifts at the rung nearest each predicted radius (from the sampler's draws; no integration of a neighbour), the strata.
- Stage `second_code`: the second code, as a separate process, predicts both forms for every selected linearly stable orbit whose twist status is "ok".
- Stage `seal`: assembles `predictions.csv` and writes the seal of the set. A later start compares and never replaces; a sealed prediction is never computed again.
- Stage `anchor`, once, after the seals of every set that is run: writes `seals_anchor.json`, which holds the checksum of the manifest, the checksum of the config, every seal, and the sets that are not run with the reason.
- For N1 each of these stages writes `N1/not_run.json` and nothing else.

**The seal of a set** (entry 26, decision 9) is the SHA-256 of nine lines `<SHA-256><two spaces><name>`, in this order:

| # | Name | SHA-256 of |
|---|---|---|
| 1 | `predictions.csv` | the file: one row per selected orbit, with the radii of both forms from the library (seed 1 and seed 2) and from the second code |
| 2 | `selection.json` | the file: the selection, the plan in force and the ladder |
| 3 | `prediction_inputs_of_selected_orbits` | for each selected orbit, in selection order, one line of JSON with its id, the field `orb` of its preparation row without the one timing key, the twist entries `status`, `omega`, `sigma`, `tau`, `action_unit`, K, m and mu |
| 4 | `second_input.jsonl` | the file handed to the second code |
| 5 | `second_code.csv` | the file that the second code wrote |
| 6 | `ladder` | the ladder of the set with 32 neighbours per rung, 2,000 periods and the reading at 1,000 |
| 7, 8, 9 | `r4_rule.py`, `r4second.py`, `RULE_TEXT_ROUND4.md` | the three rule files, which must equal the lines of the manifest |

The seal covers every input of the prediction; in round 3 the checksum of the preparation rows did not cover the twist entries, K and m. Other fields of the preparation row (diagnostics and CPU times) are not covered; no later stage reads them. Section 4 of `INTERFACE.md` gives the recipe to the byte. The seal is checked before every later stage and by the analysis, which uses code of its own for it.

**The hand check of the label columns, after step 1 and before the seals are logged** (entry 33, decision 16). No test, rehearsal or trial has run the branch that reads a round-4 list, and stage 1 does not refuse a label that a served record lacks. For each set that is run, the check reads the header and the label columns of `predictions.csv` and no other column. Expected: no label column missing in the header; no empty cell; for N3 every value of the resonance among 2:1, 3:1, 3:2; for N2 and N3 every sign +1 or -1; for N1 no `predictions.csv`. Otherwise: stop, log nothing, and decide before any neighbour run. No neighbour exists at that point. An empty label cell of any selected orbit stops the run in the same way, whether or not the orbit is in a verdict (entry 34, point 6); a linearly unstable or a hierarchical orbit is in no verdict.

**The seals and the anchor are logged before any neighbour run.** The coordinator writes into `LOGBOOK.md` one line `ROUND4 SEAL <set>: <64 digits>` for each set that is run and the line `ROUND4 ANCHOR SHA-256: <64 digits>`. Every later stage needs the checksum of the anchor on its command line and refuses unless the anchor has it, names this config and manifest, holds the seal of the set, and stands in `LOGBOOK.md`.

**Step 2, started by hand** (entry 33, decision 16), and not with the driver's `step2`, so that the checksums of the cost file and of the plan files stand in the logbook before the first long run.

- Per set: stage `neighbours` (32 per rung, 2,000 periods); stage `recheck` (every index that is a multiple of 8, tolerance 1e-15); stage `tables` (shares, rho_50, flags).
- For N2 and N3: stage `horizon_plan` (the rung plan of section 10.1).
- Once: stage `cost`, the second decision point of section 12.
- **The coordinator logs, before the first long run,** the SHA-256 of `cost_after_main.json` and of each plan file, and any cut that stage `cost` applied. A plan that changes after a long run of its set has started is a deviation.
- For N2 and N3: stage `long`, stage `recheck_long`, stage `horizon_tables`.
- Every job stage appends the SHA-256 of its record file to `chain.jsonl` when it ends, and the coordinator logs these.

**Step 3.** Stage `analyse` for every set, then stage `conclude` once. The analysis of a set needs its tables and not its horizon stages; the conclusion needs every analysis, the horizon tables and the cost file. **The code enforces the first of these three needs only.** `r4_conclude.py` refuses without the analysis file of a set that was run. Without the horizon tables of a family it does not refuse: it counts that family as left out by condition (a) of section 10.2 and prints the sentence of that case; without the cost file it prints no cut sentence. Stage `conclude` of `r4_run.py` makes no check of order. Before stage `conclude` the coordinator therefore checks by hand, with the command of the README block, that `horizon_table.csv`, `horizon_neighbours.csv` and `share_curves_long.csv` exist for N2 and for N3 and that `cost_after_main.json` exists, and after it that `horizon.conditions` of `r4_conclusion.json` shows `files_present: true` for N2 and for N3. **Rule (entry 34, point 7): a conclusion written before the horizon tables or the cost file exist is void.** It is logged as a deviation of order (section 13.6), and stage `conclude` is started again after the missing stages; the two hand checks are made before and after that start, as before and after every start of the stage. A further start of the stage writes both conclusion files again (read in `r4_conclude.py`); before stage `conclude` is started again, the two files of the void conclusion (`r4_conclusion.json` and `r4_conclusion.md`) are therefore copied to `results/137_round4_test/void_conclusions/` (entry 35, decision 6). **Before anything else of an analysis file is read, its key `rho50_check_against_table` is printed and looked at** (entry 35, decision 7), with the one-line command of the README block, which prints that key and nothing else of the file; the value `'consistent': False` is the warning of section 4.4. The analysis reads tables, sealed files, `selection.json`, the plan and cost files and the config; it reads no record file of a neighbour run. The run stages import nothing from the analysis modules, and the analysis imports nothing from the run stages.

**What never reads what.** The stages of step 1 read no neighbour record of any set. The stages of step 2 read no output of the analysis. No stage reads a pilot outcome other than the ladders. Files that name a test orbit are written under `results/137_round4_test/` only.

### 13.4 Starts and resumes

A job stage (`neighbours`, `recheck`, `long`, `recheck_long`) resumes with the same command: finished records are kept, and records with the status "error" are run again. The runs are fixed by their seeds, so a new start can fill a missing record and cannot change an existing one. A start that ends with a job lost, in error or without its linear excursion ends with exit code 1. **A job stage is over after one start without a job in error, or after three starts that end with jobs in error** (as round 3; entry 33, decision 12, on finding D5). A test run refuses a fourth such start, and the later stages then go on with the orbits that lack a neighbour as technical failures. A record that lacks its linear excursion is kept and not run again, so one such record leads to three ends with exit code 1 by rule.

This is how the provision of lock section 6 is reached, that a set whose stages are not all over is analysed on the records that exist with its incomplete orbits as technical failures: the stages `tables` and `analyse` wait until `neighbours` and `recheck` are over in the sense above. A start that is ended from outside (a signal, a failure of the machine) does not count as an end with jobs in error: the stage is not over and is started again with the same command. The pipeline sets no limit on such starts; the lock's limit of three starts ended from outside was written for the pilot entry points only. Every start and its end stand in the stage logs of the pipeline (`stage_starts.jsonl`, `stages.jsonl`).

**Stage 1 before the seal** (read in `r4_run.py` and `r4_lib.drop_error_lines`; a reading of the pipeline, listed in the freeze notes). A row of stage 1 with the status "error" (labelling, preparation or prediction) is not final before the seal of its set. The stage drops such rows and computes them again each time the walk takes a further pool, and at each new start of the stage before the seal. The group "preparation failed" or "prediction failed" of a candidate (section 3.5) is that of its last attempt before the seal. The code is deterministic, so a repeated attempt is expected to give the same error; if it does not, the selection can differ between one start and two. Stage `predict` and stage `second_code` of a set may be started again with the same command before the seal of the set is written; rows without an error are kept, and the pipeline itself sets no limit on such starts. **Rule (entry 34, point 10): before the seal of a set, at most three starts of stage `predict` and at most three starts of stage `second_code` of that set. Each start after the first is logged in `LOGBOOK.md` with its cause before it is made. A row whose status changes between attempts is reported. After the seal there is no such start,** and nothing is computed again. No code enforces this limit; it is procedure. **Further (entry 35, decision 3): a loop that stopped is resumed at the set that stopped; a call that is refused is no start; a start beyond the limit, or one not logged beforehand, is a deviation** (section 13.6).

### 13.5 After the run: the independent recomputation

The verdicts of the scripts are not final before the independent recomputation (design 6.3, point 6), by agents that wrote neither the pipeline nor the analysis: (a) seals, anchor, chain and manifest against the logbook, and the config checksum of the anchor against the line of the config on the manifest; (b) measured radii, bars with their five evaluations, words, patterns and the combination sentence from the raw records and the sealed files, by two agents blind to each other, each fixing its first pass by checksum before opening a table of the script; (c) the two sealed prediction files against each other (T_text), and the second code with its own directions (T_own) and its own linear stability quantities, on every selected orbit; (d) every bar again with those radii. The recomputation does not import `r4_stats.py`, and it uses the arithmetic of `r4_stats.percentile` for percentiles and medians. A conclusion is final only after this step. The verdicts are those of the script; a decided bar that the recomputation finds on the other side is a deviation.

Then: the report, the registry rows and the owner page. The first page of the report names what the rule is silent on (design 9.2): linearly stable orbits out of scope, with their count per family from stage 1; every system without one dominant mass; the hierarchical members of N2, measured and in no verdict; displacements out of the plane; any time beyond 2,000 periods, and beyond 32,000 for the orbits followed longer; what an opening of sealed data could add (none is planned; each is the owner's decision); and that any claim of originality waits for a human literature review.

### 13.6 What counts as a deviation, and how it is recorded

A deviation is any of these after the freeze (design 6.4, which takes the list of `PROTOCOL_ROUND3.md` 8.6 and adds to it):

- a change of a file on the manifest; a run made with another script, stage, config or code than section 13.3 names (the number of worker processes, the options `-B` and `nice`, the order of the sets and the redirection of the console output are free); a stage left out for a set, or started before the stage that precedes it was over for that set; a job stage started again by any means after three of its starts ended with jobs in error; a set that is not run to the end;
- a neighbour run of a set started before the predictions of every set that is run were sealed and the seals and the anchor logged; a neighbour run started without the anchor; a prediction, selection or preparation row of a selected orbit that no longer carries its recorded checksum; an orbit added to or removed from a set by hand; a stage repeated with a different result; a test list built again after the freeze;
- a horizon plan written or changed after a long run of its set has started;
- before the seal of a set, a start of stage `predict` or of stage `second_code` of that set beyond the limit of three, or one that was not logged beforehand (entry 35, decision 3; section 13.4, where the rule asks a logged cause for each start after the first);
- a conclusion written before the horizon tables of N2 and of N3 or the cost file exist: it is void, its start is a deviation of order, and stage `conclude` is started again after the missing stages (entry 34, point 7; section 13.3); the deviation that is recorded is the early start; the two files of the void conclusion are copied to `results/137_round4_test/void_conclusions/` before stage `conclude` is started again, and the restart that the rule orders is not "a stage repeated with a different result" (entry 35, decision 6);
- a warning of the analysis that rho_50 formed again differs from the table of the stages (entry 34, point 12; section 4.4);
- a second-code prediction missing for a selected linearly stable orbit;
- library and second code further apart than T_text on more than 5 % of the selected orbits of a set (section 7.2); a single orbit beyond T_text is a flag, not a deviation;
- a decided bar that the recomputation finds on the other side;
- a candidate radius of a test-family orbit computed and kept before the freeze;
- a statistic, bar, stratum, sentence or exclusion that this text does not name, presented as a result; a difference between this text and the frozen code that changes a number; a difference between the lock and the frozen test that `ROUND4_FREEZE_NOTES.md` does not list.

**How it is recorded.** Each deviation gets a dated entry in `LOGBOOK.md`, written when it is noticed and before the affected analysis is read, with what had been seen at that time. Round 3 also kept a file of deviations beside its run folder (`PROTOCOL_ROUND3.md` 8.6). Round 4 keeps none: the dated entries of the logbook are the record of deviations (entry 34, point 11). A warning of the analysis that rho_50 formed again differs from the table of the stages (section 4.4) is a deviation and is recorded in the same way before the analysis of that set is read (entry 34, point 12); the lock names no consequence for it. A result obtained under a deviation is reported with the deviation beside it, and the registered analysis is reported next to any other. An analysis that this text does not name may be added to the report under the word "exploratory" and decides nothing.

**A listed file that was changed by accident** may be restored to its listed bytes (shown by `shasum -a 256 -c` of the manifest), and the run goes on; the event is logged. After the freeze no builder is run and no listed file is opened for writing (entry 35, decision 10).

**If a file on the manifest has to change to make a run possible at all,** the two cases of `PROTOCOL_ROUND3.md` 8.6 apply. (a) No neighbour of any set has been integrated: the coordinator may freeze a second time. Before anything else is done, the change, its reason and everything that had been seen by then are written into the logbook; the old manifest and the old run folder are kept under other names; a new manifest is written and its checksum logged; step 1 starts again for every set. Nothing but the fault that stopped the run is changed: no form, list, bar, sentence, seed, ladder, quota or threshold. The report states the second freeze beside every verdict. The prediction code meets the test families for the first time after the freeze; if it stops for a class of orbits before any neighbour has run, this case applies. (b) A neighbour of some set has been integrated: the manifest is not rewritten. The registered test ends for the sets whose analysis had not ended; those sets are reported as not run, the sets that were analysed keep their words and sentences, and anything run after the change is reported under the word "exploratory".

### 13.7 Points that were open when this text was built for the repair of 28 December 2026, and how entry 34 closed them

These 18 points were open when this text was built for the repair of 28 December 2026 (00:17 GMT): the sources differed or were silent on them, no logbook entry had decided them, and for each the text took a reading and named it. `LOGBOOK.md` entry 34 (28 December 2026, 00:21 GMT) closed every one of them, before the manifest was written: every reading taken in the text is kept, and points 7, 10 and 12 got the rule that they asked for. Each point below says what was open and then gives the decision; words in quotation marks after "entry 34" are those of the entry, with its inner quotation marks written as single ones, and the entry holds the full wording. A reference "(entry 34, point n)" elsewhere in the text means point n of this list. No point is open. `LOGBOOK.md` entry 35 (28 December 2026, 01:03 GMT), after a read of both documents by an agent that wrote neither, added to the procedure of points 5, 7, 8, 10, 12, 16 and 17 (the driver, a void conclusion, checks (c) and (d) of the pre-freeze check, the limit of three starts, the rho_50 warning, the number of worker processes, further lines of the manifest); those decisions stand in the protocol sections that the points name and in Appendix B of the protocol, and they are not repeated in this list. `PROTOCOL_ROUND4.md` (section 13.7) and `ROUND4_FREEZE_NOTES.md` (its header) hold this list in the same words.

1. **Words of two entries that the protocol does not repeat.** Entry 27 says of the 446 linearly unstable development orbits "None of them is a horseshoe or a resonant orbit", and entry 33, decision 5, says of the 16 development orbits behind simulation S8 "none co-orbital or resonant". *Closed by entry 34, point 1,* a correction by the coordinator of its own words: the two statements "are not exact: 25 of the 446 linearly unstable development orbits and 3 of the 16 development orbits behind S8 are elliptic Lagrange solutions, in which two light bodies share one orbit. The protocol's wording stands: none is of the family of N2 or of N3, with the counts of Lagrange solutions." (Protocol sections 8.5 and 10.5; notes row E9.)
2. **The 855 development orbits of the reading "one radius", and the standard deviation of S1.** 37 of the 855 carry outcomes over fewer than 2,000 periods, and their set is behind two of the 16 cases of the S1 standard deviation. *Closed by entry 34, point 2:* "The one radius over all 855 development orbits and the S1 standard deviation as the median of 16 cases stay as entered. Stated: 37 of the 855 (set devR2b) carry outcomes over 300 or 382 periods, and that set gives the two largest of the 16 cases." (Protocol sections 8.9 and 11; notes rows C47, B10a, B7.)
3. **The cut sentence of cut 1.** If stage `cost` found a projection above 240 CPU hours at the second decision point, the conclusion would print "The horizon list of N1 was not run: cut 1 of the registered order of cuts was applied after the main runs, ...", a second sentence that names set N1 and gives a cut as the cause, where the cause is the gate. *Closed by entry 34, point 3:* "The code is not changed. If the projection at the second decision point exceeded 240 CPU hours (three times the pilot projection), the conclusion would print the cut sentence for the horizon list of N1; the protocol says in advance that the cause is the gate and that the report says so beside the sentence." (Protocol sections 9.3 and 12; notes rows A4 and C43.)
4. **What the report may say under pattern F.** Design 9.1 gives one row for pattern F; its rows for the mark, for size on both sets and for no transfer were written for two families. *Closed by entry 34, point 4:* "the reduced text stands (the design's row for F, the word restated in the terms of its bars). Anything the report says beyond the registered sentences is marked there as written after the result." (Protocol section 16.)
5. **The check of the manifest before each start** (entry 33, decision 16): what "each start" means, and where the outputs are kept. *Closed by entry 34, point 5:* "The manifest is checked with `shasum -a 256 -c` before every start of `r4_run.py`; outputs are kept in `results/137_round4_test/manifest_checks/`." (Protocol section 13.3; notes row C51.)
6. **An empty label cell of a selected orbit that is in no verdict,** found by the hand check after step 1. *Closed by entry 34, point 6:* "An empty label cell of a selected orbit stops the run, whether or not the orbit is in a verdict." (Protocol section 13.3; notes row C51.)
7. **A conclusion written before the horizon tables or the cost file exist.** `r4_conclude.py` does not refuse; it prints the sentence of the case that no family enters. *Closed by entry 34, point 7, with a rule:* "A conclusion written before the horizon tables or the cost file exist is void. It is logged as a deviation of order, and stage `conclude` is started again after the missing stages; the two hand checks of the README block are made before and after the stage." (Protocol sections 13.3 and 13.6; notes row C53.)
8. **The pre-freeze check,** which entry 33 names without saying what it holds. *Closed by entry 34, point 8:* it "is step 7 of protocol 13.1, checks (a) to (g), by an agent that wrote none of the listed files, on the manifest as written and before its checksum is entered" in the logbook. "The same agent reads sections 1, 5.2, 9.3, 13 and 16 of the protocol, the header and the new rows of the notes, and the rows of Appendix B for entries 25 to 28 against this logbook."
9. **Trials not repeated with the files as they will be frozen.** `rehearse_test_path.py` and `rehearse_guards.py` had last run with `r4_sentences` 1.2; the rehearsal on development stand-in sets had last run from stage 1 before the change to version 1.3, and its analysis and conclusion stages after it. *Closed by entry 34, point 9:* "The trials are repeated with the files as they will be frozen", `rehearse_made_up.py`, `rehearse_guards.py` with 8 worker processes and `rehearse_test_path.py`; "The rehearsal on development stand-in sets is not repeated from stage 1: no file that its run stages read has changed since 20:50 GMT on 27 December." Protocol section 13.1, step 3, and notes row D1 say how the three trials ended.
10. **Further starts of stage `predict` and stage `second_code` before the seal.** Rows in error are computed again at each such start, and the group of a candidate is that of its last attempt; the pipeline sets no limit. *Closed by entry 34, point 10, with a rule:* "at most three per stage and set; each start after the first is logged with its cause before it is made; a row whose status changes between attempts is reported. None after the seal." (Protocol section 13.4; notes row C54.)
11. **A file of deviations.** Round 3 kept one beside its run folder; no source of round 4 names one. *Closed by entry 34, point 11:* "The dated entries of this logbook are the record of deviations; no separate file." (Protocol section 13.6.)
12. **A warning that rho_50 formed again by the analysis differs from the table of the stages.** The analysis goes on with its own values; the horizon plan was formed with the value of the stages. *Closed by entry 34, point 12, with a rule:* such a warning "is a deviation; it is recorded here before the analysis of that set is read", where "here" is the logbook. (Protocol sections 4.4 and 13.6; notes row C55.)
13. **How much the protocol says of the gate** (entry 33, decision 14: "the one registered sentence ... no other sentence"; lock 8.3: "the criterion and its numbers"). *Closed by entry 34, point 13:* "the narrow text stands (the five criteria with their limits, the count of criterion b, 'the other four did not fail'). The other counts stand in entry 30 and in the gate's result file, which the manifest lists." (Protocol section 5.2; notes row B12.)
14. **Two readings whose deciding entry was not clear:** (a) the refusal of a label of the T3 opponents that is not a finite number (notes row C20); (b) the place of the clause of simulation S2 (notes row C32). *Closed by entry 34, point 14:* "Both readings as built: the analysis refuses a T3 label that is not a finite number; the S2 clause is printed with the word 'size and order' and not with 'met in full'."
15. **Title and header of the protocol.** The title speaks of "families", and one family that played no part is run; the header says that no outside registry is involved. *Closed by entry 34, point 15:* "Title and header of the protocol stand. That no outside registry is involved is true: 'registered' in this campaign means a SHA-256 entered in this logbook before the step it binds."
16. **The number of worker processes of the test.** *Closed by entry 34, point 16:* "4 for stage 1 (as the dry run), 8 for the job stages if the guard trial with 8 ends without a fault, otherwise 5. Logged at the first start. It changes no result." (Protocol section 13.3.)
17. **Which files the manifest lists beyond entry 33, decision 17.** *Closed by entry 34, point 17:* "the config check with its output and the config before filling; the README of experiment 139; the second computations; the two mix files; notes 20 and 21 with their support folders; the two returns files; the builders of the protocol and of the notes with their parts; `experiments/138_round4_pilot_runs/start.sh` and the kept start records of the pilots. Not this logbook." Notes section 6.3 gives each as a path. A listed file that is edited after the freeze makes every stage refuse.
18. **Two changes of the task `sentence-fix` that no entry ordered** (notes section 2.4, point 9): the module docstrings of `r4_analyse.py` and `r4_conclude.py` (the program is the same), and a sixth made-up example. *Closed by entry 34, point 18:* both "stay".

## 14. What was seen before the freeze

Entry 25, decision 11, ordered an audit by an agent that wrote nothing else: `notes/20_round4_audit_seen.md`, with its scripts and outputs in `notes/20_support_audit_seen/`. **Its result: no blocker; in everything searched, the blind rule held.** No predicted or candidate radius of a round-4 orbit or of a scout orbit was found in the campaign folder, in the 12 GB of scratch folders, in the transcripts of the coordinator and of 52 agents, or in the task outputs. The audit searched for the ids of round-4 orbits, for an id beside a radius word or an outcome word, for the field names of every data file with an id, and for 33,975 numbers of the 3,152 candidates and 259 scout orbits to 10 significant digits. Its limits: it cannot see what an agent kept in mind and did not write, a number printed with fewer than 10 significant digits and without an id, or files written and removed; the transcripts were searched by script and the hits were read, and they were not read in full.

**What exists of each family, and who read it** (times GMT, 27 December 2026).

| | N2 | N3 | K | U4 | N1 |
|---|---|---|---|---|---|
| Test list and label file (the orbit, its linear stability quantities, scope flags; no neighbour, no radius) | yes | yes | yes | yes | yes |
| Pilot list and label file | yes | yes | none | none | yes |
| Pilot orbits with neighbour outcomes | 20 (16 in scope and not hierarchical, 2 hierarchical in scope, 2 linearly unstable) | 18 (16 in scope, 2 linearly unstable) | none | none | the 2 gate orbits, from which the gate counts were formed |
| Pilot results | rho_50, code and share per rung of the 16 orbits of the ladder rule; the ladder; costs | the same | none | none | the five gate counts and the verdict |
| Dry-run rows ("ran" or "raised an error", CPU seconds) | 20 | 18 | none | none | none |
| Neighbour of a test candidate; candidate or predicted radius of any orbit | none found | none found | none found | none found | none found |

| What | Read or named in tool calls by |
|---|---|
| The label files (linear stability labels, stability angles, Krein signs, K, m, turns, scope flags) | at least 16 agents, among them the builders of the lists and of the lock, the builders and one reviewer of the pipeline (who recounted the five walks from the label rows and fed the pipeline's own walk functions with them; no worker was called), the brief and the audit; and, after the audit, the agent that formed the chance of bar W for the walks. A reader who knows the rule could form a part of a predicted radius from these fields; no file or transcript shows that anyone did. The twist matrix is not stored |
| The pilot records (neighbour, re-check and preparation rows) | the coordinator (the counts of entries 30 and 31); the audit (field names and record counts) |
| The 32 pilot radii of N2 and N3 (`LADDER_RESULT.md`, `ladder_result.json`) | the coordinator; the four agents of the status-page run `wf_6fbc03fe-290`; the four agents of the run of entry 33 (brief, repair check, lock against pipeline, audit); the script that fitted the label rule (its agent reports that it printed and looked at no radius); the agent that filled the config, which read the family names and the ladders of the ladder file; the writer of this text, who copied the table of section 5.3; the four reviewers of this text and the agent of its repair, who read that table; the scripts of the review of the config and of the fixed readings, which read the 32 radii in process for a second fit of the label rule and for a rerun of `label_rule_fit.py` and printed none. Every reader of this text knows them |
| The summary of the pilots in entries 30 and 31 (gate counts; the smallest and largest pilot radius per family) | every agent that has read the logbook since 20:33 GMT, among them the agent that repaired the pipeline |
| The status page after the pilots (`REPORT_round4_status_pilots.md`; counts, no orbit id and no single radius) | the owner; the four agents of the run `wf_6fbc03fe-290` that wrote and checked it |

**The pipeline was repaired after the pilot summary was known** (entry 33, decision 19). The gate result existed at 19:56 GMT and the ladder and cost results at 20:32 GMT. The pipeline is not covered by the lock; the freeze manifest fixes it. The lock fixes every bar value, set, quota and fixed sentence. What remained open was the implementation and the readings where the lock is silent or is departed from: the rows of classes (c) and (d) of `ROUND4_FREEZE_NOTES.md`, whose section 1 lists them by what they can change. The state of the files when this text was last built (28 December 2026; times GMT, of 27 December unless a date is given):

| File of `experiments/137_round4_test/` | Last change | By |
|---|---|---|
| `r4_workers.py`; `r4_stats.py` | 16:41; 17:47, before any pilot outcome existed | the builders of the pipeline |
| `r4_run.py`, `r4_tables.py`, `r4_drive.sh`; `r4_lib.py` | 20:32; 20:45 | the repair after three adversarial reviews (`pipeline-repair`) |
| `r4_sentences.py` | 22:38 | the repair, and then the one change of entry 33, decision 2 (version 1.3: the order fragment "not decided" carries the texts of S1) |
| `r4_analyse.py`, `r4_conclude.py` | 22:38 | the repair; then a change of the module docstring only (the program is the same) |
| `INTERFACE.md` | 22:38; 28 December, 00:01 | the repair; then corrections of statements of state; then one sentence on which groups can be selected (review of this text) |
| `config_round4.json` | 22:52; 23:52 | the repair (texts); then the filling of section 13.1; then two texts corrected (`analysis.seed_text`, `fixed_readings.text`) |
| `config_rehearsal.json`; `test_r4_stages.py`; the three rehearsal scripts; `test_r4_join.py` | 20:36; 20:45; 20:47 to 20:55; 21:12 | the repair |
| `test_r4_analysis.py` | 22:28; 23:52 | the repair; two tests added with the change of entry 33, decision 2; then the helper `made_up_config` repaired and two tests added that compare the fixed texts with Appendix C (section 13.1, step 3) |
| the three README files; `SHA256.txt` | 22:41 to 22:57; `README.md` and `SHA256.txt` again on 28 December | documents corrected with each change; the checksum list written again after the last change of a file of the folder |

Each change of the repair answers a named finding of the three reviews (31 findings: 5 major, 26 minor, no blocker); the table of section 7.2 of `experiments/137_round4_test/README.md` names the finding behind each change. An independent check of the repair (entry 33) found no hunk of the seven changed code files that no finding asked for, no hunk that changes a bar, a word rule, a selection or a statistic, and the 80 fixed sentences of `r4_sentences.LOCK` in the lock letter for letter. The agent that made the repair had read entries 30 and 31; it named the ladder file and did not open it or any other pilot file. The full returns of the four agents of entry 33 are kept in `notes/21_support_freeze_prep/returns_wf_6ac95d99-46b.json`. `ROUND4_FREEZE_NOTES.md`, section 2.4, point 9, gives each change made after entry 33; a change made to a file of the pipeline after this text was last built would have to be listed there.

**What else was open while pilot outcomes were known,** and how each was closed. The 19 decisions of entry 33 were taken at 22:17 GMT by the coordinator, who had read the 32 pilot radii. They fix readings of which some can change a word, the selection or which orbits are scored, each in a case that the freeze notes name (their section 1, the table of rows by effect); among them are evaluation 2 without a value (section 7.1), the half width of 0 read in all five evaluations (section 8.3), "prediction failed" (section 3.5), the end of a job stage (section 13.4) and horizon condition (d) (section 10.2). Entry 33 states the rule it followed: where the lock is silent, the reading under which a favourable statement is harder to reach. No predicted radius of a round-4 orbit existed, so no reading was chosen with a comparison of a prediction and an outcome in view; that measured pilot radii were known is for the reader to weigh. The 18 points of section 13.7 were closed by entry 34, at 00:21 GMT on 28 December 2026, with the same knowledge. Further: the label rule fitted on pilot orbits (section 8.9; its labels and procedure were fixed before the fit by a rule that reads no pilot radius); the entries of the config that were null (filled from files that hold no pilot radius, apart from that label rule and the checksum of the ladder file); the readings of the clauses of S1, S2 and S5 (decided in entry 33 on simulation outputs that predate the pilots); the wording of this protocol, which is bound by the lock's fixed sentences and by the test that compares them.

**Other points of the audit.** A reviewer's scratch script called pipeline workers with made-up items that carried round-4 ids and an empty orbit; each call was refused, and no list was opened. The scratch folders of the trials hold run folders written under the phase of the test on development orbits, and the folders of made-up examples hold sentences that name N1, N2 and N3 with made-up figures; every such file is marked as made-up or as a rehearsal, and none rests on a test orbit. The start script of the pilots and three counts that the coordinator formed from the pilot records lie outside the lock's checksum list; the counts are logged in entries 30 and 31.

## 15. Limits known in advance

1. **One solver, one machine, one kind of agent.** Library and second code use the same Taylor integrator package. Everything was run on one machine. Every design, code, review and check was made by AI agents of one kind under an AI coordinator. No mathematician and no statistician has read the design, the rule text, the simulations or this protocol.
2. **No literature review.** Statements about how the families relate to known constructions are made without one, and some are from memory. No claim of novelty or originality is made.
3. **2,000 periods, and 32,000 for 48 orbits.** The label reads a finite horizon and becomes stricter as the horizon grows. Nothing measured bears on all time, and no registered sentence extrapolates. In N2, 2,000 periods are about 2,000 revolutions of the light bodies (lock section 4.1, "Limit to state").
4. **Scope.** The rule is silent on linearly stable orbits out of scope: by the stored labels 116 of the 302 linearly stable candidates of the N2 list and 105 of the 433 of the N3 list. Many members lie near the scope limit of 20 turns: of the 64 earliest deciding orbits, 33 (N2) and 20 (N3) have fewer than 40 turns of the slower rhythm in 2,000 periods. Nothing is said about displacements out of the plane, or about systems without one dominant mass: in every set one body holds at least 0.9 of the mass.
5. **The selection.** It is not blind in its length or in its membership (section 6.4). It is a selection by numerical closure to 1e-12 after the frozen preparation (section 6.3). The regions were chosen with linear stability data in view.
6. **The family of N2 is not unrelated to seen families.** Its members are in the 1:1 resonance of one heavy and two light bodies; the elliptic Lagrange solutions of control K, on 24 of which the cap constant 1.41 was tuned, are a configuration of the same resonance when one body is heavy (this relation is stated from memory and was not checked against a source). Members of N2 in which the two light bodies form a close pair resemble the orbits of set H of round 3; the design counted that end of the family with the construction of set H and left it out of the deciding orbits by the rule of section 6.5, a threshold (h > 1) on a quantity that varies smoothly across the family. In N2 the slower stability angle follows abs(eps_in). No construction that the design scout probed is free of every link to a measured family (entry 25).
7. **N3 is an extrapolation** within the construction of set U of round 3, the set on which the sign rule of form V was found. It says nothing about families that played no part.
8. **The mark rests on two readings on one family.** By entry 33, decision 14, it is easier to reach by sampling alone than the mark the lock was written for. A form that reaches it has done so "on N2, on one family only".
9. **Two forms.** Reading two forms against the same bars raises the chance that at least one of them reaches a word by sampling alone, at most to twice the chance of one form. Form V was chosen in hindsight.
10. **T1 shows the level and no more.** Shuffled radii meet it in nearly every shuffle. Where the cap is the smaller radius on more than half of the deciding orbits, T1 tests the constant 1.41 on that family.
11. **T2 can be met by a quantity that follows the governing label of a family** (simulation S2). Near its bar its outcome depends on sampling: the standard deviation of its difference in simulation S1 is 0.046 at 64 orbits, against a bar of +0.03. A narrow set cannot be tested for order at all.
12. **T3.** The opponent is chosen on the pairs it is scored on. The band rule allows a form with no true advantage to read "ahead" in up to 0.10 of samples at each reading; in simulation S3, at the band 0.06 and 64 orbits, it did so in 0.004 to 0.062 of the samples. A stand-in for a perfect prediction read "ahead" on set U with little room (section 11, S3, case (a)). The band was set on two seen families with a 10-coefficient opponent; the opponents of N2 and N3 have 12 and 9 coefficients. A "level" is not a failure of transfer, and an "ahead" on one family is one reading.
13. **W** can rest on two orbits in a set of 8, depends on which rungs the ladder holds, and is not testable on N2. Its development figures say nothing about the families of N2 and N3.
14. **The controls.** K is a seen family; predicted radii exist for stand-in orbits of its family and region. The development difference of bar C was read on the orbits on which form V was chosen.
15. **The tolerance rule.** Evaluations 3 and 4 move every radius by one factor. The second code shares the integrator package and the preparation rows with the library; its comparison report carries the verdict "agreement_reached: false" for the reason of section 7.3. One ill-conditioned development orbit sets T_own.
16. **The label and the sampler were chosen on other families.** A "not met" will not say why: label, sampler and scope were all fixed before these families were measured. On the upper rungs a neighbour is not a small displacement: the median level shift of the pilot draws is above 0.05 from the rung 0.1 (N2) and 0.0562 (N3).
17. **What was known when the test was fixed** (section 14): the pilot radii set the ladders; the label rule of section 8.9 was fitted with them; the pipeline was repaired with the pilot summary known; the label files were read by many agents.
18. **What has not been exercised before the test** (`experiments/137_round4_test/README.md`, section 10): any stage on an orbit of a round-4 list; the list server and the reading of the real ladder file; the hierarchy rule of N2 on an orbit of its family in the pipeline; the 12- and 9-coefficient opponents on labels of a measured family; a set of the registered size under the phase of the test; a stop and a resume in the middle of a job stage; more than 8 worker processes (8 were used in one trial alone, on 8 development orbits of one set; section 13.1, step 3; every other run of the pipeline used at most 5); another machine. That section of the README lists further points (among them a cut through `r4_run.py` on orbits, the clauses of S1 and S2 and the two fixed readings with their real figures, and the driver under the phase of the test).
19. **The simulations** were written by one agent each and read by no statistician; their stand-ins are seen families.
20. **The horizon part.** H1 is a guard; it is a statement about the median orbit, and an orbit that left its planned rungs enters with the least loss that its rungs can show. The chances of the H2 words are those of section 10.5. The label becomes stricter with the horizon, so a smaller radius at a longer horizon mixes a change of the motion with a change of what the indicator can detect.
21. **Procedures in the place of code** (entry 33, decision 18, left as they are): the logbook guard accepts a checksum that stands anywhere in the logbook, so the line forms and the 12 digits of section 13.2 are procedure; a relaxation of the seal check for changed rule files exists for rehearsals only and is refused in a test run; two modules are named `r4_stats.py` (experiments 132 and 137), and the analysis stops if it gets the wrong one; the docstrings of `r4_stats.py` and of two simulation scripts hold statements of state that are out of date; the entry `ceiling_cpu_hours` of `p4_lib.COST`, which no pilot or test code reads, still holds 200.
22. **Nothing here is rigorous:** double precision, no interval arithmetic, no proof.

## 16. What each reachable pattern means for the owner's question

The owner asked for a quantity from the orbit that says which repeating three-body orbits have regular neighbours, and how far. The test can answer this only in the form "over 2,000 periods, for in-scope orbits, under label v2, in the sampled region of one family that played no part in building the rule, for systems of one heavy and two light bodies". The conclusion script picks the pattern of each form by the fixed rule of section 9.5, so that the wording cannot be chosen after the outcomes are known. The registered source for what the report may say per outcome is the table of design section 9.1, which the lock covers by its checksum (lock section 12). The paragraphs below give its rows for the outcomes that can be reached, in plain words; where a paragraph and the design differ, the design holds. They are not printed by the script and are bound by the wording rules of section 9.8.

**Pattern F, one set.** The design's row: the report may say what that one family showed, by name; it may not make a statement about families in general. What the family showed is the word of the form on N2, and a word means what the bars behind it measure (sections 8 and 9.1), on fresh in-scope orbits of the one family, over 2,000 periods:

- *"size and order" or "met in full"* (class O+; the form reaches the mark on N2, on one family only). At the median, the predicted radius of that form lay within a factor 1.78 of the measured radius, and the form was right on more near pairs than the best single radius, by at least 0.03 of the pairs. With "met in full" it was also right on more near pairs, by at least the band of 0.06, than a fit of the family's own measured radii on its parameters; with the T3 word "level" or "behind" it was not. The form was computed from the orbit alone, before any neighbour of the set was run. Simulation S2 states in advance that a quantity that follows one label of a family can meet both bars (section 11). The mark rests on two readings (entry 33, decision 14).
- *A word that begins "size only".* At the median, the predicted radius lay within a factor 1.78 of the measured radius. With "order tested and missed" the order bar was read and not met. With "order could not be tested" or "order not decided" nothing is said about order, and this is not a miss of the order bar.
- *"Not met".* At the median, the predicted radius of that form did not have the registered size on the one family tested.

The design's rows for a form that reaches the mark, for size on both sets and for no transfer were written for two families that played no part. No registered text carries them to one family, and this text carries none of them over. In particular the design's sentence for the case that neither form carried to the families tested ("not supported within this budget, in the registered forms") has no registered counterpart for one family. This reduced text stands, and anything that the report says beyond the registered sentences is marked in the report as written after the result (entry 34, point 4). In every case the report may not make a statement about families in general, about three comparable masses, about orbits out of scope or about all time.

**Pattern G, nothing decided.** *Meaning:* the test could not decide for that form, for the reasons that the sentence names. No statement about transfer is made.

**For both forms together.** If both reach the mark, the campaign names form V, and the report says that two forms had two chances; it may not say that one form was shown to be better beyond the printed paired difference. If only form V reaches it: form V was chosen in hindsight and this is its first prospective result; the report may not say that the rule of round 3 transferred. If only form R reaches it: the round-3 form reached the mark and the changes of form did not; the report may not say that the misfit of round 3 on set U is repaired.

**Any word on N3** says what the forms did on an extrapolation within the construction of set U. The report may not say that N3 played no part.

**W, C, K, H1 and H2.** For W the report gives the counts; if W is not met on a set, linearly unstable orbits there had neighbours that were regular over 2,000 periods at more than a tenth of the pairs, so the "whether" half of the rule missed there; the report makes no general statement on weakly linearly unstable orbits. For C it says whether, on fresh orbits of the family where the sign rule was found, form V was right on more near pairs than form R; that is no statement about transfer. If the control check on K is "not as expected" for a form, a fault of the round-4 pipeline cannot be excluded for that form; the report does not say that the rule failed on K. For H1 and H2 it gives the measured change of the radius up to 32,000 periods, the word of H2, and the statement that label v2 becomes stricter with the horizon and that nothing was measured beyond.

**In every case** the report names the family of set N1 only in the registered sentence and says nothing else about it. A word on N2 is a statement about a radius measured over 2,000 periods. Round 4 is the last iteration round of the campaign; after it the campaign reports what was found, whatever it is. Any claim of originality waits for the human literature review.

## Appendix A. The registered numbers as the config holds them

The lines below are generated by a script from `experiments/137_round4_test/config_round4.json` as it stood when this text was written (SHA-256 beginning `8907d2e53e57`; the checksum that binds is the line of that file on the manifest). Each line is one leaf of the file, in the order of the file: the key path, an equals sign, and the value as JSON. A list of numbers or of pairs is one leaf. 339 leaves are printed. Text leaves longer than 100 characters are not printed, with one exception, the command line of the second code (`rule.second_code.command`), which a stage reads. The 37 leaves that are not printed describe entries; one of them is a fixed sentence, the clause of simulation S2 (`simulation_figures.S2.clause`), which Appendix C prints in full. Their keys are listed after the two blocks. If the config changes before the freeze, this appendix is generated again. Where a line here and the lock differ, the lock holds and the difference is a fault of the config.

**Every entry except those of set N1:**

```
config_name = "round4_test_v1"
phase = "test"
out_root = "results/137_round4_test/test_run"
interface = "experiments/137_round4_test/INTERFACE.md"
registered_design.lock = "PREPILOT_LOCK_ROUND4.md"
registered_design.lock_sha256 = "dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5"
registered_design.lock_registered_by = "LOGBOOK.md entry 29"
registered_design.design = "notes/19_round4_design.md"
manifest = "ROUND4_FREEZE_MANIFEST.txt"
logbook = "LOGBOOK.md"
workers = 8
max_workers = 10
nice = 5
log_every = 1000
frozen_config.file = "experiments/080_lockbox/config_lockbox.json"
frozen_config.sha256 = "ca2bcb71238e4f7229af1fdd873e8f8b5671f0801e2685abe0547d90c7442c92"
frozen_config.sections_used = ["labels (labeller A at rung 0)", "refine (closure bound 1e-12)", "scores (the twist calculation)", "o3.run (neighbour runs: tolerance 1e-18, base seed 20261224, phase uniform)"]
label.name = "label v2: candidate c of experiment 100 (experiments/100_label_repair/label_v2.py), unchanged"
label.file = "experiments/100_label_repair/label_v2.py"
label.sha256 = "461b7ceca9630bbf043be6a8d9a024ac53eb2a0d5c8b932e316de9b81d0095ce"
label.c_linear = 3.0
label.g_growth = 3.0
label.megno_max = 3.0
label.energy_max = 1e-09
rho50.rule = "rfi.neighbourhood.regular_radius (lowest downward crossing, interpolated in log rho)"
rho50.level = 0.5
rho50.censor_factor = 3.0
scope.min_angle_distance_from_0_and_half = 0.003
scope.min_turns_in_horizon = 20
scope.max_line_order = 4
scope.closure_bound = 1e-12
rule.text.file = "experiments/132_round4_rule/RULE_TEXT_ROUND4.md"
rule.library.file = "experiments/132_round4_rule/r4_rule.py"
rule.library.seed_1_columns = "P_R, P_V and the columns beside them"
rule.library.seed_2_columns = "P_R_cloud2, P_V_cloud2 and the columns beside them"
rule.second_code.file = "experiments/136_round4_second_code/code/r4second.py"
rule.second_code.command = "<python> -B experiments/136_round4_second_code/code/r4second.py --input <set folder>/second_input.jsonl --output <set folder>/second_code.csv --workers <n> --no-timing"
rule.second_code.separate_process = true
rule.second_code.max_workers = 3
rule.second_code.memory_text = "about 1.2 GB per process at its peak (its README, measured once)"
rule.second_code.sealed_columns.P_R_second = "P_R_s1"
rule.second_code.sealed_columns.P_V_second = "P_V_s1"
rule.second_code.sealed_columns.second_status = "status"
rule.second_code.sealed_columns.second_case = "case"
rule.primitive_orbit.K_max = 6
rule.primitive_orbit.method_A_state_mismatch_below = 0.0001
rule.primitive_orbit.method_B_off_class_amplitude_below = 0.0001
rule.primitive_orbit.method_B_eigenvalue_distance_below = 1e-06
rule.primitive_orbit.method_B_samples = 4096
tolerance.T_text = 0.0001
tolerance.T_own = 0.0111
tolerance.evaluations[0].n = 1
tolerance.evaluations[0].name = "library_seed1"
tolerance.evaluations[0].radii = "P_R, P_V"
tolerance.evaluations[1].n = 2
tolerance.evaluations[1].name = "second_code_seed1"
tolerance.evaluations[1].radii = "P_R_second, P_V_second"
tolerance.evaluations[2].n = 3
tolerance.evaluations[2].name = "library_seed1_times_low"
tolerance.evaluations[2].factor = "1 - T_own"
tolerance.evaluations[3].n = 4
tolerance.evaluations[3].name = "library_seed1_times_high"
tolerance.evaluations[3].factor = "1 + T_own"
tolerance.evaluations[4].n = 5
tolerance.evaluations[4].name = "library_seed2"
neighbours.n_per_rung = 32
neighbours.n_periods = 2000
neighbours.mid = 1000
neighbours.ids = "<orbit id>|iso|r<rung number>|k<k>"
recheck_tol.k_step = 8
recheck_tol.tol = 1e-15
recheck_tol.ids_main = "<orbit id>|tol|r<rung number>|k<k>"
recheck_tol.ids_long = "<orbit id>|longtol|r<rung number>|k<k>"
recheck_tol.text = "main runs and long runs; changes no label; no bar"
horizon.window_decades_below = 0.75
horizon.window_decades_above = 0.5
horizon.max_nearest_rungs = 6
horizon.always = "both rungs of the crossing pair"
horizon.nearest = "by abs(log10(rung / rho_50)), the lower rung on a tie"
horizon.censored_at_2000 = "no plan and no long run; planned and not scored"
horizon.ids = "<orbit id>|long|r<rung number>|k<k>"
horizon.h2_steps = [[2000, 8000], [8000, 32000]]
horizon.h2_min_net_losses_first_step = 30
horizon.h3_inner_fraction_of_rho50 = 0.5
horizon.conditions.a = "4 x scored < 3 x planned"
horizon.conditions.b = "20 x E > L"
horizon.conditions.c = "50 x C > R"
horizon.conditions.d = "a 2,000-period label of a long run differs from that of the main run"
cost_rule.ceiling_cpu_hours = 240.0
cost_rule.recheck_factor = 0.13
cost_rule.long_factor_N2_N3 = 20.8
cost_rule.long_factor_N1 = 5.2
cost_rule.stage1_and_second_code_cpu_hours = 5.0
cost_rule.cuts.1 = "the horizon list of N1"
cost_rule.cuts.2 = "control U4"
cost_rule.cuts.3 = "the horizon lists of N2 and N3 from 24 to 16 orbits each"
cost_rule.cuts.4 = "the quota of N1 from 64 to 48"
cost_rule.cuts.5 = "the quota of N3 from 64 to 48"
cost_rule.cuts_applied_before_the_freeze = []
bars.T1_abs_median_x_max = 0.25
bars.T2_min_difference = 0.03
bars.T2_min_spread_decades = 0.5
bars.T2_second_form = "not registered in round 4 (LOGBOOK.md entry 27, decision 2); no key of this file can switch it on"
bars.T3_band = "per set: sets.<S>.t3.band"
bars.W_max_share = 0.1
bars.W_min_orbits = 8
bars.C_min_difference = 0.03
bars.K_abs_median_x_max = 0.2
bars.H1_min_median_change_dex = -0.05
bars.near_pair_half_width_decades = 0.5
bars.near_pair_tolerance = 1e-12
bars.five_percent_rule = "20 x (orbits without a finite radius) > (deciding scored orbits plus failed predictions)"
bars.cap_clause_above_share = 0.5
bars.W_multiplier_bins = [1.01, 1.1, 2.0]
uninformative.condition_1_min_deciding_scored.quota_64 = 40
uninformative.condition_1_min_deciding_scored.quota_48 = 30
uninformative.condition_1_min_deciding_scored.K_and_U4 = 20
uninformative.condition_2_max_share_technical_failures = 0.1
uninformative.condition_3 = "N1, N2, N3 only: T1 of evaluation 1 is split"
flags.tail_share_at_top_rung_above = 0.1
flags.ill_conditioned_factor = 1.5
flags.large_displacement_threshold = 0.05
flags.turns_band_edge = 40
analysis.n_boot = 10000
analysis.interval_level_percent = 95.0
analysis.seed = 20270111
analysis.streams.orbits = "[seed, 1, set number]"
analysis.streams.cells = "[seed, 2, set number, cell-coordinate number]"
analysis.streams.shuffles = "[seed, 3, set number]"
analysis.streams.H2 = "[seed, 4]"
analysis.streams.strata = "[seed, 5, set number, stratum number, level number]"
analysis.set_numbers.N1 = 1
analysis.set_numbers.N2 = 2
analysis.set_numbers.N3 = 3
analysis.set_numbers.K = 4
analysis.set_numbers.U4 = 5
analysis.n_shuffles = 2000
fixed_readings.one_radius_from_all_development_families = 0.1538635759366069
fixed_readings.label_rule_fitted_on_pilot_orbits.N1 = null
fixed_readings.label_rule_fitted_on_pilot_orbits.N2.x = [["m_in", "log10"], ["m_out", "log10"], ["eps_in", "id"]]
fixed_readings.label_rule_fitted_on_pilot_orbits.N2.intercept = -2.2588313434548284
fixed_readings.label_rule_fitted_on_pilot_orbits.N2.coefficients = [-0.27720282611279684, -0.28244459396757005, 0.047820603990791334]
fixed_readings.label_rule_fitted_on_pilot_orbits.N3.x = [["m_in", "log10"], ["m_out", "log10"], ["eps_in", "id"]]
fixed_readings.label_rule_fitted_on_pilot_orbits.N3.intercept = -0.8600333622439622
fixed_readings.label_rule_fitted_on_pilot_orbits.N3.coefficients = [-0.08042194700006418, 0.46717976989938553, 0.512857972050098]
simulation_figures.S1.by_quota.64.sd = 0.04586042613437784
simulation_figures.S1.by_quota.64.p_lo = 0.0
simulation_figures.S1.by_quota.64.p_hi = 0.35675
simulation_figures.S1.by_quota.48.sd = 0.05013941243122248
simulation_figures.S1.by_quota.48.p_lo = 0.0
simulation_figures.S1.by_quota.48.p_hi = 0.3553
simulation_figures.S5.clause_K = null
simulation_figures.S5.clause_C = null
simulation_figures.S5.no_figure_by_the_rule_of_row_S5.K = 0.00045
simulation_figures.S5.no_figure_by_the_rule_of_row_S5.C = 0.9312
simulation_figures.S9 = "results/134_round4_sims/S9_W_development/REPORT.md"
order_of_sets = ["K", "U4", "N2", "N3", "N1"]
sets.K.plays = "K"
sets.K.status = "seen; control of the pipeline"
sets.K.list.source = "served_list"
sets.K.list.key = "K"
sets.K.list.kind = "test"
sets.K.list.file = "results/131_round4_families/lists/K_test_records.json"
sets.K.list.sha256 = "dc8692f8849b47c030c7b36a90468a699eeac87bb7a39cd3058151bbdf80153e"
sets.K.list.labels_file = "results/131_round4_families/labels/K_test_labels.jsonl"
sets.K.list.labels_sha256 = "72a7d222b3b8b8c3404ca070f6ead62d5c4ee897ae2517932b02bf784ab0f242"
sets.K.list.n_candidates = 300
sets.K.list.id_prefix = "r4k-T"
sets.K.quota.deciding = 32
sets.K.quota.linearly_unstable = 8
sets.K.search_limits.linearly_unstable = 40
sets.K.labels.columns = ["beta", "q", "e"]
sets.K.labels.given_keys = ["beta", "q_m3_over_m2", "eccentricity"]
sets.K.strata.beta_band.column = "beta"
sets.K.strata.beta_band.edges = [0.08, 0.12]
sets.K.strata.beta_band.levels = ["0.08 to 0.12", "the rest"]
sets.K.ladder.source = "config"
sets.K.ladder.rho_ladder = [1e-05, 1.78e-05, 3.16e-05, 5.62e-05, 0.0001, 0.000178, 0.000316, 0.000562, 0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0562, 0.1]
sets.K.ladder.text = "the 17 rungs of set L of round 3 (lock section 9.3)"
sets.K.horizon = null
sets.K.bars = ["control_K", "W"]
sets.K.cell_coords = [["beta", "e"]]
sets.U4.plays = "U4"
sets.U4.status = "seen; control for bar C"
sets.U4.list.source = "served_list"
sets.U4.list.key = "U4"
sets.U4.list.kind = "test"
sets.U4.list.file = "results/131_round4_families/lists/U4_test_records.json"
sets.U4.list.sha256 = "51c4511812659a7ecf2cce129e2326c25cec627336f26292192658eeb888dab6"
sets.U4.list.labels_file = "results/131_round4_families/labels/U4_test_labels.jsonl"
sets.U4.list.labels_sha256 = "9633362e0a5c85aa2a6915c5d9bbf808f5895bd48e8be98aeebf5253e2f2083f"
sets.U4.list.n_candidates = 200
sets.U4.list.id_prefix = "r4u4-T"
sets.U4.quota.deciding = 32
sets.U4.quota.linearly_unstable = 8
sets.U4.search_limits.linearly_unstable = 160
sets.U4.labels.columns = ["q_in", "q_out", "X"]
sets.U4.labels.given_keys = ["q_in_m3_over_m2", "q_out_m1_over_pair", "X_nominal_period_ratio"]
sets.U4.strata.X_band.column = "X"
sets.U4.strata.X_band.edges = [3.0, 4.0, 5.5, 7.0, 9.0]
sets.U4.strata.X_band.levels = ["3 to 4", "4 to 5.5", "5.5 to 7", "7 to 9"]
sets.U4.ladder.source = "config"
sets.U4.ladder.rho_ladder = [0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00422, 0.00562, 0.0075, 0.01, 0.0133, 0.0178, 0.0237, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562]
sets.U4.ladder.text = "the ladder of set U of round 3 from 1e-4, 23 rungs (lock section 9.3)"
sets.U4.horizon = null
sets.U4.bars = ["C", "W"]
sets.U4.cell_coords = [["X", "q_in"]]
sets.N2.plays = "N2"
sets.N2.status = "not seen; partial claim"
sets.N2.list.source = "served_list"
sets.N2.list.key = "N2"
sets.N2.list.kind = "test"
sets.N2.list.file = "results/131_round4_families/lists/N2_test_records.json"
sets.N2.list.sha256 = "76e4dd826cba2147a85e4a54312d3c84eb9edc3bad664a32d1efe60365023aa0"
sets.N2.list.labels_file = "results/131_round4_families/labels/N2_test_labels.jsonl"
sets.N2.list.labels_sha256 = "853569cf201cdf8bea49da1ead40a5e55324c38e89914e4ae362fd356d33ce34"
sets.N2.list.n_candidates = 400
sets.N2.list.id_prefix = "r4n2-T"
sets.N2.quota.deciding = 64
sets.N2.quota.linearly_unstable = 8
sets.N2.quota.hierarchical_in_scope = 16
sets.N2.search_limits.linearly_unstable = 400
sets.N2.search_limits.hierarchical_in_scope = 0
sets.N2.hierarchy.rule = "experiments/131_round4_families/N2_HIERARCHY_RULE.md"
sets.N2.hierarchy.code = "experiments/131_round4_families/n2_hierarchy.py: hierarchy(record)"
sets.N2.hierarchy.columns.hierarchical = "hierarchical"
sets.N2.hierarchy.columns.h = "h_min_outer_over_inner"
sets.N2.hierarchy.columns.near_threshold = "near_threshold"
sets.N2.hierarchy.columns.light_pair_turns_in_rotating_frame = "light_pair_turns_in_rotating_frame"
sets.N2.labels.columns = ["m_in", "m_out", "eps_in"]
sets.N2.labels.given_keys = ["m_in", "m_out", "eps_in"]
sets.N2.t3.band = 0.06
sets.N2.t3.allowed = [0.03, 0.04, 0.05, 0.06, 0.08]
sets.N2.t3.words_ahead_and_behind_withdrawn = false
sets.N2.t3.rule_Q.design = "quadratic_plus_sign"
sets.N2.t3.rule_Q.x = [["m_in", "log10"], ["m_out", "log10"], ["eps_in", "abs"]]
sets.N2.t3.rule_Q.sign = ["eps_in", "sign"]
sets.N2.t3.rule_Q.n_coefficients = 12
sets.N2.t3.rule_N.x = [["m_in", "log10"], ["m_out", "log10"], ["eps_in", "id"]]
sets.N2.t3.rule_N.k = 6
sets.N2.strata.eps_sign.column = "eps_in"
sets.N2.strata.eps_sign.levels = ["negative", "positive"]
sets.N2.strata.abs_eps_band.column = "eps_in"
sets.N2.strata.abs_eps_band.transform = "abs"
sets.N2.strata.abs_eps_band.edges = [0.4]
sets.N2.strata.abs_eps_band.levels = ["below 0.40", "from 0.40"]
sets.N2.strata.closest_pair.levels = ["12", "13", "23"]
sets.N2.strata.closest_pair.text = "the pair with the smallest largest separation over one period (r4f_lib.describe, key close_pair)"
sets.N2.ladder.source = "pilot_ladder_file"
sets.N2.ladder.file = "results/133_round4_pilot/pilot/ladder_result.json"
sets.N2.ladder.sha256 = "19187c76ad20de42ad5b93f4fdf57f2d6b06d4f159562c2df3c5fa26cd59facb"
sets.N2.ladder.family = "N2"
sets.N2.horizon.first_n = 24
sets.N2.horizon.n_periods = 32000
sets.N2.horizon.horizons = [2000, 4000, 8000, 16000, 32000]
sets.N2.bars = ["T1", "T2", "T3", "W_not_testable_by_rule"]
sets.N2.cell_coords = [["m_in", "eps_in"]]
sets.N3.plays = "N3"
sets.N3.status = "extrapolation within the construction of set U; in no pattern"
sets.N3.list.source = "served_list"
sets.N3.list.key = "N3"
sets.N3.list.kind = "test"
sets.N3.list.file = "results/131_round4_families/lists/N3_test_records.json"
sets.N3.list.sha256 = "fbf318f3c191c27360a0d755a76da8796fd7d315e194db8d8a235d734f855c1b"
sets.N3.list.labels_file = "results/131_round4_families/labels/N3_test_labels.jsonl"
sets.N3.list.labels_sha256 = "70a4e6478adc0d051f7991b71db9fedb06b369913ca1a91e0bd62df2070d53d4"
sets.N3.list.n_candidates = 1500
sets.N3.list.id_prefix = "r4n3-T"
sets.N3.quota.deciding = 64
sets.N3.quota.linearly_unstable = 16
sets.N3.search_limits.linearly_unstable = 100
sets.N3.labels.columns = ["resonance", "m_in", "m_out", "eps_in", "sign_out", "side"]
sets.N3.labels.given_keys = ["resonance", "m_in", "m_out", "eps_in", "sign_out", "side"]
sets.N3.t3.band = 0.06
sets.N3.t3.allowed = [0.03, 0.04, 0.05, 0.06, 0.08]
sets.N3.t3.words_ahead_and_behind_withdrawn = false
sets.N3.t3.rule_Q.design = "linear_class_signs"
sets.N3.t3.rule_Q.x = [["m_in", "log10"], ["m_out", "log10"], ["eps_in", "abs"]]
sets.N3.t3.rule_Q.class.column = "resonance"
sets.N3.t3.rule_Q.class.levels = ["2:1", "3:1", "3:2"]
sets.N3.t3.rule_Q.class.indicators_for = ["3:1", "3:2"]
sets.N3.t3.rule_Q.signs = [["eps_in", "sign"], ["sign_out", "id"], ["side", "id"]]
sets.N3.t3.rule_Q.n_coefficients = 9
sets.N3.t3.rule_N.x = [["m_in", "log10"], ["m_out", "log10"], ["eps_in", "id"]]
sets.N3.t3.rule_N.k = 6
sets.N3.t3.rule_N.within_class = "resonance"
sets.N3.t3.rule_N.within_class_min_fitted = 7
sets.N3.strata.resonance.column = "resonance"
sets.N3.strata.resonance.levels = ["2:1", "3:1", "3:2"]
sets.N3.ladder.source = "pilot_ladder_file"
sets.N3.ladder.file = "results/133_round4_pilot/pilot/ladder_result.json"
sets.N3.ladder.sha256 = "19187c76ad20de42ad5b93f4fdf57f2d6b06d4f159562c2df3c5fa26cd59facb"
sets.N3.ladder.family = "N3"
sets.N3.horizon.first_n = 24
sets.N3.horizon.n_periods = 32000
sets.N3.horizon.horizons = [2000, 4000, 8000, 16000, 32000]
sets.N3.bars = ["T1", "T2", "T3", "W"]
sets.N3.cell_coords = [["m_in", "eps_in"]]
```

**The entries of set N1.** The set is not run (`sets.N1.gate.met` is false). Of these entries the pipeline uses the gate, the checksum of the ladder file and the T3 entries, because its config check asks for them; no stage reads the others.

```
sets.N1.plays = "N1"
sets.N1.status = "not seen; strongest claim"
sets.N1.list.source = "served_list"
sets.N1.list.key = "N1"
sets.N1.list.kind = "test"
sets.N1.list.file = "results/131_round4_families/lists/N1_test_records.json"
sets.N1.list.sha256 = "d5fe146a052773f3ee9361d9c483e57d7b5708c72059bafcc58200116a00c309"
sets.N1.list.labels_file = "results/131_round4_families/labels/N1_test_labels.jsonl"
sets.N1.list.labels_sha256 = "9b763bb9284cfb1520c00aac8b4f6fa9f11aa346c1c370e0260926bbd15f897d"
sets.N1.list.n_candidates = 320
sets.N1.list.id_prefix = "r4n1-T"
sets.N1.gate.met = false
sets.N1.gate.criterion_text = "criterion b: 19 of 768, fails from 16"
sets.N1.quota.deciding = 64
sets.N1.quota.linearly_unstable = 8
sets.N1.search_limits.linearly_unstable = 320
sets.N1.labels.columns = ["mu_in", "mu_out", "c"]
sets.N1.labels.given_keys = ["mu_in", "mu_out", "c"]
sets.N1.t3.band = 0.06
sets.N1.t3.allowed = [0.03, 0.04, 0.05, 0.06, 0.08]
sets.N1.t3.words_ahead_and_behind_withdrawn = false
sets.N1.t3.rule_Q.design = "quadratic"
sets.N1.t3.rule_Q.x = [["mu_in", "log10"], ["mu_out", "log10"], ["c", "id"]]
sets.N1.t3.rule_Q.n_coefficients = 10
sets.N1.t3.rule_N.x = [["mu_in", "log10"], ["mu_out", "log10"], ["c", "id"]]
sets.N1.t3.rule_N.k = 6
sets.N1.strata.c_band.column = "c"
sets.N1.strata.c_band.edges = [0.3, 0.45]
sets.N1.strata.c_band.levels = ["below 0.30", "0.30 to 0.45", "above 0.45"]
sets.N1.not_closed_bands.c = [0.3, 0.45]
sets.N1.not_closed_bands.period = [250.0, 450.0]
sets.N1.not_closed_bands.text = "the clause of lock section 6 on the built candidates that are not closed, by band of c and by period"
sets.N1.ladder.source = "pilot_ladder_file"
sets.N1.ladder.file = "results/133_round4_pilot/pilot/ladder_result.json"
sets.N1.ladder.sha256 = "19187c76ad20de42ad5b93f4fdf57f2d6b06d4f159562c2df3c5fa26cd59facb"
sets.N1.ladder.family = "N1"
sets.N1.horizon.first_n = 8
sets.N1.horizon.n_periods = 8000
sets.N1.horizon.horizons = [2000, 4000, 8000]
sets.N1.bars = ["T1", "T2", "T3", "W"]
sets.N1.cell_coords = [["mu_in", "c"]]
```

**Keys of the text leaves that are not printed:** `status`, `registered_design.logbook_entries`, `registered_design.text`, `frozen_config.comment`, `scope.K_and_m_disagree`, `rule.library.call`, `rule.second_code.text`, `rule.checksums`, `rule.primitive_orbit.text`, `tolerance.evaluations[4].radii`, `tolerance.text`, `neighbours.worker`, `horizon.worker`, `cost_rule.ceiling_text`, `cost_rule.cuts_applied_before_the_freeze_text`, `cost_rule.second_decision_point`, `analysis.seed_text`, `analysis.number_format`, `fixed_readings.text`, `simulation_figures.S2.clause`, `simulation_figures.text`, `sets.K.list.served_by`, `sets.U4.list.served_by`, `sets.N2.list.served_by`, `sets.N2.quota_text`, `sets.N2.t3.text`, `sets.N2.ladder.read`, `sets.N2.ladder.sha256_text`, `sets.N3.list.served_by`, `sets.N3.t3.text`, `sets.N3.ladder.read`, `sets.N3.ladder.sha256_text`, `sets.N1.list.served_by`, `sets.N1.gate.text`, `sets.N1.t3.text`, `sets.N1.ladder.read`, `sets.N1.ladder.sha256_text`.

## Appendix B. The decisions of entries 25 to 35 that bear on the test

Each line gives the entry of `LOGBOOK.md`, the number of the decision or point, and its content in short. The entry holds the full wording, and where a line and the entry differ, the entry holds. Entries 25 to 33 are of 27 December 2026; entries 34 and 35 are of 28 December 2026. The 18 points of entry 34 are those of section 13.7; the 11 decisions of entry 35 followed a read of the edits made for entry 34 by an agent that wrote none of them.

| Entry; decision | Content |
|---|---|
| 25; 1 | Round 4 tests whether the rule carries to families that played no part in building it (the campaign's word for this: transfer). |
| 25; 2 | Two registered forms, R and V, treated alike; form R printed first; which form the campaign names is fixed now (one form at the mark: that form; both: form V; neither: none). |
| 25; 3 | Sets: N1 and N2 not seen; N3 an extrapolation within the construction of set U, in no pattern; control K (32 orbits); control U4 (32 orbits) with bar C. |
| 25; 4 | Bars T1, T2, T3 and W; no bar on a residual correlation; no condition on a share curve voids a set; a level stops below an undecided bar. |
| 25; 5 | A bar is decided only if it keeps its side over five evaluations; the second code is written from the text; one orbit beyond the text tolerance is a flag, more than 5 % of a set a deviation. |
| 25; 6 | Label v2 is not changed; the gate for the horseshoe family with its limit of 2 %; no family is admitted or removed by where its pilot radii lie. |
| 25; 7 | One pre-pilot lock, registered before the first pilot neighbour run; the freeze lists every later difference with its reason. |
| 25; 8 | Allowed before the freeze and logged: counting in-scope candidates to size the lists; the prediction dry run on pilot orbits with every radius discarded. |
| 25; 9 | The horizon part; no registered sentence extrapolates to unlimited time. |
| 25; 10 | The order of cuts; wall time at 8.4 CPU hours per wall hour. |
| 25; 11 | The audit of what was seen of each test family, before the freeze. |
| 25; 12 | The first page of the report names what the rule is silent on. |
| 26; 1 | A record is used if it closes to 1e-12 after the frozen preparation; no polishing step; the bound is not relative to the period. |
| 26; 2 | The rule text governs over the library. |
| 26; 3 | Hierarchical members of N2 are in no verdict; bar W is "not testable" on N2, with its own fixed sentence. |
| 26; 4 | Gate criterion d replaced by one that reads the energy condition of the label itself. |
| 26; 5 | The mark admits one set when the other was not run or is uninformative for a reason no form can influence, with the words "on one family only"; level shifts move no rung. |
| 26; 6 | The pilot code is built and tested on development orbits before the lock. |
| 26; 8 | The registered division of N2 is the geometric rule; the division by turning number is shown beside it with no verdict. |
| 26; 9 | The seal covers every input of the prediction. |
| 26; 10 | Bar W stays at 0.10 with every linearly unstable orbit counted; the development figure is printed. |
| 26; 11 | The stand-in draws of the rule library are on the formal exclusion list. |
| 26; 12 | The ordered list of cuts governs. |
| 26; 14 | After the lock the rule text may change only by a clarification that changes no prediction on development orbits, or by a repair of the library where it departs from the text. |
| 27; 1 | The band rule of T3 gets a second null; the band is the smallest of 0.03, 0.04, 0.05, 0.06, 0.08 at which every null reads "level" in at least 16,000 of 20,000 samples on both stand-in families; otherwise the words are withdrawn. |
| 27; 2 | The second form of T2 is not registered in round 4; a narrow set reads "order could not be tested" and cannot reach the mark. |
| 27; 4 | H1 is read with bounds: an orbit that leaves its planned rungs is scored and counted. |
| 27; 5 | Starts of a pilot entry point: at most three counted, at most three ended from outside; the gate script once per part. |
| 27; 6 | The sentence on two forms: "at most to twice the chance of one form, and not at all where the two forms give the same radius". |
| 27; 7 | Rule amendment 1, made before the lock; library version 1.1. |
| 27; 8 | T_text = 1e-4; T_own = 1.11 %; evaluations 3 and 4 use 1 - T_own and 1 + T_own. |
| 27; 9 | No reading of pilot neighbours at 8,000 periods; the protocol prints the development chance of bar W for the mix of multipliers that each walk takes. |
| 27; 10 | Procedures that no code enforces for the pilots. |
| 28; 1 | Cost ceiling 240 CPU hours in the place of 200. |
| 28; 2 | A pilot start with `--stage prep` is not a counted start. |
| 28; 3 | Readings accepted as rules: a gate whose runs do not end is not met; no T3 word at all for a set whose words are withdrawn; the three print forms of the H1 median with bounds; the rounding of T_text. |
| 28; 4 | Case 6 against case 4 is recorded as a limit; the library's status decides how an orbit is treated; an orbit on which the two codes differ in status is flagged and listed. |
| 28; 5 | The tolerances, read again after amendment 1, are unchanged. |
| 29 | The lock is registered (SHA-256 `dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5`). |
| 29; point 1 | The ceiling of 240 stands in the cost script; the test pipeline reads it from its own config. |
| 29; point 6 | Protocol and freeze notes name the verdict "agreement_reached: false" of the comparison report with the 4 of 144 and the 5 of 19 rows; simulations S1 to S8 were run before the registration on development data. |
| 29; point 7 | A checksum of a lock that is not registered is written with 12 digits. |
| 30 | The horseshoe gate is not met (criterion b: 19 of 768, fails from 16); set N1 is not run; nothing is said about the horseshoe family; no part of the label, the scope or a bar changes. |
| 31 | The pilots of N2 and N3 ended; test ladders of 11 and 14 rungs; projection 80.1 CPU hours; no cut; sets run: N2, N3, K, U4. |
| 32 | The comparison of the span of the pilot radii with the 0.5 decades of bar T2 is withdrawn. |
| 33; record | The calls of pilot and test entry points that were refused before the registration are said for the record; a refused call is no start. |
| 33; 1 | The S1 clause: the five stand-in cases in the window; "met the bar" as the pipeline reads T2; p_lo 0.0 and p_hi 0.35675 at 64 orbits; the standard deviation is the median over 16 cases; S1 on stored ladders listed as a difference. |
| 33; 2 | The T2 fragment "not decided" carries the S1 clause and the S1 standard deviation; `r4_sentences.py` changed for this alone. |
| 33; 3 | The S2 clause, as a fixed text. |
| 33; 4 | By the rule of row S5 neither control sentence carries a figure; the pipeline's own text beside a missed control is accepted; K 0.00045, C 0.9312. |
| 33; 5 | The protocol states the chances of the H2 words per model at 48 and at 32 orbits and H1 inside its limit in 0.984 to 1.000 of the lists; the lock's sentence on the expected word of H2 is not repeated. |
| 33; 6 | The fixed reading "one radius": the C0 construction on the union of the rungs of all development ladders. |
| 33; 7 | The fixed reading "label rule fitted on pilot orbits": the labels and transforms of rule N; ordinary least squares with an intercept; the 16 pilot orbits of the ladder rule; the coefficients kept and nothing else. |
| 33; 8 | The T3 band is 0.06 for N2 and N3; the words "ahead" and "behind" are kept. |
| 33; 9 | Evaluation 2 as built: a form that gives no radius for an orbit in an evaluation abstains there in that evaluation; the 5 % rule is read per evaluation. |
| 33; 10 | The texts that the pipeline prints and the lock does not fix are accepted as they stand; the number formats are accepted. |
| 33; 11 | Readings the code keeps: the percentile arithmetic; a half width of 0 read in all five evaluations; horizon condition (d) on regular against not regular; the seeds, streams and cell coordinates of the intervals. |
| 33; 12 | An error raised anywhere in the prediction worker counts as "prediction failed"; the freeze notes are the list of differences that the lock asks for; a job stage is over after one start without a job in error or three starts that end with jobs in error. |
| 33; 13 | Stage 1 decides the walk with what it computes, in pools; no computation on a test orbit is made before the freeze to compare it with the counted walks. |
| 33; 14 | What the gate changes: the one registered sentence for N1 and no other; patterns F and G remain; 20 readings and not 27; the mark of a form rests on two readings (T1 and T2 on N2) and not on four, so it is easier to reach by sampling alone than the mark the lock was written for; it can be stated "on N2, on one family only". |
| 33; 15 | The config is filled in one edit and checked. |
| 33; 16 | Procedures of the test: the state check first; the hand check of the label columns; fixed forms of the registering lines; 12 digits elsewhere; the manifest checked before each start; step 2 by hand. |
| 33; 17 | What the manifest lists. |
| 33; 18 | What is left as it is. |
| 33; 19 | What the protocol states about what was seen before the freeze. |
| 34; 1 | A correction of the coordinator's words in entry 27 and in entry 33, decision 5: 25 of the 446 linearly unstable development orbits and 3 of the 16 development orbits behind S8 are elliptic Lagrange solutions; the protocol's wording stands. |
| 34; 2 | The one radius over all 855 development orbits and the S1 standard deviation as the median of 16 cases stay as entered; 37 of the 855 (set devR2b) carry outcomes over 300 or 382 periods. |
| 34; 3 | The code is not changed for the cut sentence of cut 1; the protocol says in advance that the cause is the gate, and the report says so beside the sentence. |
| 34; 4 | Pattern F in section 16: the reduced text stands; anything the report says beyond the registered sentences is marked there as written after the result. |
| 34; 5 | The manifest is checked before every start of `r4_run.py`; the outputs are kept in `results/137_round4_test/manifest_checks/`. |
| 34; 6 | An empty label cell of a selected orbit stops the run, whether or not the orbit is in a verdict. |
| 34; 7 | A conclusion written before the horizon tables or the cost file exist is void; it is logged as a deviation of order; stage `conclude` is started again after the missing stages; the two hand checks before and after the stage. |
| 34; 8 | The pre-freeze check is step 7 of section 13.1, checks (a) to (g), by an agent that wrote none of the listed files; the same agent reads named sections of the protocol and of the notes and the rows of this appendix for entries 25 to 28. |
| 34; 9 | The three trials are repeated with the files as they will be frozen; the rehearsal on development stand-in sets is not repeated from stage 1. |
| 34; 10 | At most three starts of stage `predict` and of stage `second_code` per set before the seal; each start after the first is logged with its cause before it is made; a row whose status changes between attempts is reported; none after the seal. |
| 34; 11 | The dated entries of the logbook are the record of deviations; no separate file. |
| 34; 12 | A warning that rho_50 formed again by the analysis differs from the table of the stages is a deviation, recorded before the analysis of that set is read. |
| 34; 13 | The gate in the protocol: the narrow text stands; the other counts stand in entry 30 and in the gate's result file. |
| 34; 14 | As built: the analysis refuses a T3 label that is not a finite number; the S2 clause is printed with the word "size and order" and not with "met in full". |
| 34; 15 | Title and header of the protocol stand; no outside registry is involved. |
| 34; 16 | Worker processes: 4 for stage 1; 8 for the job stages if the guard trial with 8 ends without a fault, otherwise 5; logged at the first start. |
| 34; 17 | What the manifest lists beyond entry 33, decision 17; not the logbook. |
| 34; 18 | The two changes of the task `sentence-fix` that no entry had ordered stay. |
| 35; 1 | Pre-freeze check (d): the three test files are run on the final files immediately before the manifest is written (83, 102 and 7 must pass); check (d) is that check (a) holds for every file those tests ran on, with the kept output of that test run; the agent does not run the test files after the manifest exists. |
| 35; 2 | The driver is not used for the test: every start is a start of `r4_run.py` by the block of README section 3.2, preceded by the manifest check. |
| 35; 3 | The limit of three starts of stage `predict` and of stage `second_code`: a loop that stopped is resumed at the set that stopped; a call that is refused is no start; a start beyond the limit, or one not logged beforehand, is a deviation. |
| 35; 4 | Worker processes: the guard trial with 8 ended without a fault, so the job stages run with 8; stage `predict` with 4; stage `second_code` with 3. |
| 35; 5 | Pre-freeze check (c) writes its output to a scratch file, which is compared with the stored output. |
| 35; 6 | A void conclusion: its two files are copied to `results/137_round4_test/void_conclusions/` before stage `conclude` is started again; the restart that the rule orders is not "a stage repeated with a different result". |
| 35; 7 | The rho_50 warning: the console output of every start is kept in the folder of the manifest checks; before anything else of an analysis file is read, its key `rho50_check_against_table` is printed and looked at. |
| 35; 8 | The readings that no entry had named (freeze notes, rows C56, C57 and points 3 to 6 of row C46) are accepted as listed. |
| 35; 9 | Further lines of the manifest: every file under `results/133_round4_pilot/pilot/` and the three trial records; nothing of the trial records is copied into the logbook. |
| 35; 10 | A listed file that was changed by accident may be restored to its listed bytes, shown by `shasum -c` of the manifest, and the run goes on; the event is logged. After the freeze no builder is run and no listed file is opened for writing. |
| 35; 11 | Small corrections of documents (a table row of section 1, two counts, one row of the freeze notes, one pointer in the README of the pipeline); the title of section 13.7 stands. |

## Appendix C. The fixed sentences as the code holds them

The blocks below are generated by a script from `experiments/137_round4_test/r4_sentences.py` (version string "r4_sentences 1.3 (27 December 2026)"), from the constant `N1_VOID` of `r4_conclude.py` and from two entries of the config. Each block holds one text, letter for letter, under its key; a test of the pipeline compares every block with the code, in both directions (section 9.8). Text in braces or in square brackets is a slot that the script fills. Group 1 is the 80 templates of `r4_sentences.LOCK`, which are copied from the lock and which a test of the pipeline compares with the lock file letter for letter. Group 2 is the status clauses and names, which are texts of the lock as well. Group 3 is the texts that the lock names without fixing their words: the 21 texts of point P8 of the brief of entry 33, accepted as they stand by entry 33, decision 10. Group 4 is the two texts that the config holds. The one change of entry 33, decision 2 (`r4_sentences 1.3`), added no text: it changed where the texts `LOCK.S1_window`, `LOCK.S1_window_none` and `OWN.t2_sd` are printed (section 9.2).

**Texts that cannot be printed in this test,** by the writer's reading of the code, the gate and the config; they are listed here all the same, as the code holds them. Because set N1 is not run: `STATUS_CLAUSE.N1`, `FAMILY.N1`, `BOTH`, the pattern templates `LOCK.A`, `LOCK.A_words`, `LOCK.B`, `LOCK.C_pattern`, `LOCK.C_end`, `LOCK.D`, `LOCK.E`, `LOCK.E_words`, the horizon sentence `LOCK.H_N1` with `LOCK.H_N1_none_left`, `OWN.not_closed_N1` and `r4_conclude.N1_VOID`, and the cut part `CUT_PARTS.4`. Because the band rule gave a band: `LOCK.labels_withdrawn`. Because simulation S1 holds stand-in families in the window: `LOCK.S1_window_none`. Because the rule of simulation S5 gives no figure clause: `LOCK.S5_words`. Because T3 can be tested whenever T2 is met: `LOCK.labels_no_fit`. Because no cut was made before the freeze: `CUT_PARTS.2` and `CUT_PARTS.5`; `CUT_PARTS.1`, `CUT_PARTS.3`, `LOCK.cut` and `OWN.H2_cut_3` can be printed only if the second decision point finds a projection above the ceiling, and `CUT_PARTS.1` is then printed although set N1 is not run (section 9.3). The status clause of N1 says that its family "met the criteria of a gate"; that text was written for the case in which the set is run, it is printed in no sentence of this test, and it states nothing about the outcome of the gate, which was not met (section 5.2).

### C.1 The 80 templates of `r4_sentences.LOCK`

`LOCK.set`

```
Set {S} ({status clause}): on {n} in-scope orbits measured after the freeze, over 2,000 periods. Form R, the round-3 form on the text-fixed cloud, {fragments}. Form V, the form changed in hindsight on the outcomes of round 3, {fragments}.
```

`LOCK.set_N3_end`

```
This set is an extrapolation within the construction of set U; it enters no statement about families that played no part in building the rule.
```

`LOCK.size_met`

```
had the registered size (median x {m}; bar: abs at most 0.25)
```

`LOCK.size_not_met`

```
did not have the registered size: median x {m}; at the median the predicted radius was too {strict / generous} by a factor {f} (bar: at most 1.78)
```

`LOCK.size_not_decided`

```
has no decided size bar ({values}); no level is given
```

`LOCK.size_between`

```
between {m_low} and {m_high}
```

`LOCK.size_five_percent`

```
counts as not having the registered size: the form gave no radius for {k} of {n} deciding orbits
```

`LOCK.order_met`

```
and met the order bar ({order text})
```

`LOCK.order_missed`

```
and did not meet the order bar ({order text})
```

`LOCK.order_narrow`

```
; the radii span {s} decades, fewer than 0.5, and no order bar is registered for such a set: order could not be tested, which is not a miss of the order bar
```

`LOCK.order_few`

```
; {k} of the measured radii lie inside the ladder, with a half width of {w} decades: order could not be tested, which is not a miss of the order bar
```

`LOCK.order_few_half_width`

```
, with a half width of {w} decades
```

`LOCK.order_not_decided`

```
; the order bar was not decided within the recomputation tolerance ({values}), and the level stops here
```

`LOCK.order_text`

```
difference to the best single radius in the share of near pairs right {d2}; bar: at least +0.03
```

`LOCK.labels_ahead`

```
; it was right on more near pairs than a fit of the measured radii of the set on its parameters, made without the scored orbit (difference {d3}; bar: at least +{band}): it met its three registered bars
```

`LOCK.labels_otherwise`

```
; against a fit of the measured radii of the set on its parameters, made without the scored orbit, it was {level / behind / not decided within the recomputation tolerance} (difference {d3}). It is not shown that this form adds to what the parameters of this family tell. The form had none of those measured radii; the fit had all but one
```

`LOCK.labels_no_fit`

```
; a fit of the measured radii of the set on its parameters could not be made ({k} radii inside the ladder)
```

`LOCK.labels_withdrawn`

```
; against a fit of the measured radii of the set on its parameters, made without the scored orbit, the difference in the share of near pairs right was {d3}; the words 'ahead', 'level' and 'behind' are not read on this set, because no registered band met the rule of simulation S3. It is not shown that this form adds to what the parameters of this family tell. The form had none of those measured radii; the fit had all but one
```

`LOCK.uninformative`

```
Set {S} is uninformative{ for form X} ({why}); no statement about {family} is made.
```

`LOCK.uninformative_form`

```
gave no reading: with the radii outside the ladder entered as bounds its median x lay between {m_low} and {m_high}, which does not decide the size bar; the set is uninformative for this form
```

`LOCK.why_1`

```
fewer than {40 / 30 / 20} deciding orbits were scored: {k}
```

`LOCK.why_2`

```
more than 10 % of the deciding orbits were technical failures: {k} of {n}
```

`LOCK.why_3`

```
its size bar was split between the low and the high median
```

`LOCK.values_T1`

```
median x {m} in evaluation 1; the five evaluations read {o1}, {o2}, {o3}, {o4}, {o5}
```

`LOCK.values_other`

```
{v} in evaluation 1; {lo} to {hi} over the five evaluations
```

`LOCK.S1_window`

```
within 0.03 of the bar; in simulation S1, sets of this size drawn from stand-in families whose own difference lay between 0.00 and +0.06 met the bar in {p_lo} to {p_hi} of the samples
```

`LOCK.S1_window_none`

```
within 0.03 of the bar; no stand-in family of simulation S1 had a difference this close to the bar
```

`LOCK.S5_words`

```
registered before the test; it says nothing about the cause of the miss observed
```

`LOCK.cap_clause`

```
On more than half of the deciding orbits the predicted radius was the cap, whose constant 1.41 was tuned on 24 elliptic Lagrange orbits; the size bar on this set therefore tests that constant on this family.
```

`LOCK.K_not_as_expected`

```
the control set of the same run did not reproduce, for this form, the size found on development data, so that a fault of the round-4 pipeline cannot be excluded
```

`LOCK.K_no_reading`

```
the control set of the same run gave no decided reading for this form
```

`LOCK.scope_words`

```
the rule makes no statement about them
```

`LOCK.W`

```
Set {S}, linearly unstable orbits: of {n} (orbit, rung) pairs of {k} linearly unstable orbits measured over 2,000 periods, {j} had at least half of the neighbours regular (share {p}; bar: at most 0.10): bar W {met / not met}. Their multipliers ran from {a} to {b}; weakly linearly unstable orbits can have regular neighbours over 2,000 periods.
```

`LOCK.W_not_testable`

```
bar W not testable: {k} linearly unstable orbits measured, fewer than 8.
```

`LOCK.W_N2`

```
Set N2, linearly unstable orbits: bar W not testable: every linearly unstable orbit met in the list is a hierarchical member, and hierarchical members enter no verdict. Of {n} (orbit, rung) pairs of the {k} linearly unstable hierarchical orbits measured over 2,000 periods, {j} had at least half of the neighbours regular; this count enters no verdict.
```

`LOCK.C`

```
Control U4 ({status clause}): on {n} fresh in-scope orbits, over 2,000 periods, the share of near pairs on which form V was right, minus that of form R, was {d} (bar: at least +0.03): bar C {met / not met / not decided within the recomputation tolerance}.
```

`LOCK.K`

```
Control K ({status clause}): on {n} in-scope orbits, over 2,000 periods, the median x was {m_R} for form R and {m_V} for form V (bar: abs at most 0.20): control {as expected / not as expected / not decided within the recomputation tolerance} for form R, {as expected / not as expected / not decided within the recomputation tolerance} for form V.
```

`LOCK.A`

```
On {both}, form {X} had the registered size and met the registered order bar, on fresh in-scope orbits measured after the freeze over 2,000 periods. Against a fit of each family's own measured radii on its parameters it was {word per set}. Regions and ladders were set with linear stability data and blind pilot orbits in view.
```

`LOCK.A_words`

```
{t} on set N1 and {t} on set N2
```

`LOCK.B`

```
On {both} the predicted radius of form {X} had the registered size at the median. On {sets} the order bar was tested and not met
```

`LOCK.C_pattern`

```
On {both} the predicted radius of form {X} had the registered size at the median. The order bar was met on 
```

`LOCK.C_end`

```
This is not a miss of the order bar.
```

`LOCK.D`

```
On neither of {both} did the predicted radius of form {X} have the registered size. Form {X} did not transfer as a radius to these families.
```

`LOCK.E`

```
For form {X} the outcomes differ between the two families and no summary is given: {word per set}.
```

`LOCK.E_words`

```
set N1: {w}; set N2: {w}
```

`LOCK.F`

```
Only one set of a family that played no part gave a level for form {X}: {S}, where it {word}. Set {other} 
```

`LOCK.F_end`

```
; nothing is said about its family. A statement about one family is not a statement about families in general.
```

`LOCK.F_word`

```
was given the word '{w}'
```

`LOCK.G`

```
For form {X} nothing is decided about families that played no part: {list with reasons}.
```

`LOCK.G_list`

```
set N1 {reason}; set N2 {reason}
```

`LOCK.reason_gate`

```
was not run because the criteria of the horseshoe gate were not met ({criterion})
```

`LOCK.reason_uninformative`

```
was uninformative ({why})
```

`LOCK.reason_size`

```
had no decided size bar
```

`LOCK.pattern_slot`

```
pattern {letter}, {name}
```

`LOCK.both`

```
Both registered forms reached the registered mark for transfer on {sets}. By the rule fixed before the test the campaign names form V as its rule: it also repairs the development misfit on set U and has a stated reason. Form R is the only one of the two that was fixed before set U was measured.
```

`LOCK.V only`

```
Form V reached the registered mark for transfer on {sets}; form R did not ({pattern of R}). By the rule fixed before the test the campaign names form V as its rule. Form V was chosen in hindsight on the outcomes of round 3; this is its first prospective result.
```

`LOCK.R only`

```
Form R reached the registered mark for transfer on {sets}; form V did not ({pattern of V}). By the rule fixed before the test the campaign names form R as its rule. The two changes of form chosen in hindsight did not reach the mark on these families.
```

`LOCK.neither`

```
Neither registered form reached the registered mark for transfer ({pattern of R}; {pattern of V}). The campaign names no rule.
```

`LOCK.two_forms`

```
Two forms were read against the same bars on the same orbits; this raises the chance that at least one of them reaches a word by sampling alone, at most to twice the chance of one form, and not at all where the two forms give the same radius; no correction was made.
```

`LOCK.one_family`

```
on {S}, on one family only
```

`LOCK.H_none`

```
Horizon: no family met the registered conditions ({reasons}); no horizon statistic is given.
```

`LOCK.H_reason`

```
set {S}: condition {letters}
```

`LOCK.H_always`

```
Nothing was measured beyond 32,000 periods. No measurement of this campaign bears on all time.
```

`LOCK.H2_shrinking`

```
Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the losses shrank over the horizons measured. They did not stop.
```

`LOCK.H2_shrinking_none_lost`

```
None was lost in the last step.
```

`LOCK.H2_not_shrinking`

```
Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the losses did not shrink over the horizons measured. The measurements give no ground for a statement about horizons longer than 32,000 periods.
```

`LOCK.H2_not_decided`

```
Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]) (each step is a fourfold increase of the horizon; a loss that is constant per period would give a ratio of 4): the interval holds 1, and whether the losses shrink was not decided.
```

`LOCK.H2_not_read`

```
Horizon, trend: the net number of regular neighbours lost between 2,000 and 8,000 periods was [N1], fewer than the 30 that the registered reading needs; no trend was read.
```

`LOCK.H3`

```
Horizon, inner region: of [n] neighbours at no more than half of the measured radius that were regular at 2,000 periods, [k] were not regular at 32,000 periods.
```

`LOCK.H1_per_set`

```
{S} {M_S} dex ({n_S} orbits)
```

`LOCK.H1_per_band`

```
20 to 40 turns {M} dex ({n} orbits), more than 40 turns {M} dex ({n} orbits)
```

`LOCK.H1_no_orbit`

```
no scored orbit
```

`LOCK.cut`

```
{Part} was not run: cut {i} of the registered order of cuts was applied {before the freeze / after the main runs}, at a projected cost of {h} CPU hours against the ceiling of 240.
```

`LOCK.H1`

```
Horizon, size: for {n} in-scope orbits of {sets}, followed with the same neighbours for 32,000 periods (16 times the registered horizon), the measured radius at 32,000 periods was smaller than at 2,000 periods for {a}, equal for {b} and larger for {c}; in these counts {u} orbits whose radius left the planned rungs at 8,000 or at 32,000 periods entered as bounds: {u_low} below the lowest planned rung, counted as smaller, each with the change to that rung, which is the least that such an orbit lost; {u_high} above the top planned rung, counted as larger, each with the change to that rung. The median change was {M} dex (a factor {F}), {inside the registered limit of 0.05 dex / beyond the registered limit of 0.05 dex: the radius read at 2,000 periods does not carry to 32,000 periods at the registered level}. {p} of the orbits changed by more than 0.10 dex, the orbits entered as bounds among them. Median per set: {...}; per band of turns of the slower rhythm: {...}. Label v2 becomes stricter as the horizon grows, because its chaos indicator has more time to cross its limit; a smaller radius at a longer horizon mixes a change of the motion with a change of what the indicator can detect.
```

`LOCK.H1_none_left`

```
; no orbit left its planned rungs
```

`LOCK.H1_neither_side`

```
, which the orbits entered as bounds limit on neither side
```

`LOCK.H1_among`

```
, the orbits entered as bounds among them
```

`LOCK.H_N1`

```
Horizon, set N1, to 8,000 periods only: of {n} orbits the measured radius at 8,000 periods was smaller than at 2,000 for {a}, equal for {b} and larger for {c}; {u} of them left their planned rungs and entered as bounds ({u_low} below, counted as smaller; {u_high} above, counted as larger); median change {m} dex.
```

`LOCK.H_N1_none_left`

```
no orbit left its planned rungs
```

`LOCK.H1_p`

```
{k} of {n}
```

### C.2 Status clauses and names (texts of lock sections 4.2, 4.3, 6 and 7)

`STATUS_CLAUSE.N1`

```
co-orbital horseshoe orbits of one heavy and two light bodies in the 1:1 resonance, a family that is not a branch or a slice of a construction measured before, as far as the campaign could establish without a literature review; like the Lagrange family it has two light bodies sharing one orbit around a heavy body; the family met the criteria of a gate on pilot outcomes that concern the label and the numerics
```

`STATUS_CLAUSE.N2`

```
co-orbital orbits of the quasi-satellite type of one heavy and two light bodies in the 1:1 resonance; members in which the two light bodies stay nearer to each other than the heavy body is to their centre of mass were left out of the deciding orbits by a geometric rule fixed in advance, because the design counted that end of the family with the construction of set H at other masses; in a part of the members left out the two light bodies swing about each other and do not revolve
```

`STATUS_CLAUSE.N3`

```
resonant orbits of one heavy and two light bodies; an extrapolation within the construction of set U: for two of its three resonances the recipe is, as far as the campaign knows without a literature review, the recipe of set U at much smaller masses and smaller period ratios; set U took no part in fixing form R; the sign rule of form V was found on set U; the outcomes of set U were known when this test was designed
```

`STATUS_CLAUSE.K`

```
elliptic Lagrange solutions, a seen family on which the cap constant was tuned; a control of the pipeline, not a statement about transfer
```

`STATUS_CLAUSE.U4`

```
fresh orbits of the prograde hierarchical family, development data since round 3 and the family on which the sign rule of form V was found; an in-family reading of the change of form, not a statement about transfer
```

`EVERY_SET`

```
one body holds at least 0.9 of the mass; one solver, one pipeline, one kind of agent; regions chosen with linear stability data in view. A result reaches systems of one heavy and two light bodies and no further.
```

`BOTH`

```
both sets of co-orbital orbits (1:1 resonance) of one heavy and two light bodies that played no part in building the rule (N1, horseshoe; N2, quasi-satellite type)
```

`PATTERN_NAMES.A`

```
order on both
```

`PATTERN_NAMES.B`

```
size on both, order missed
```

`PATTERN_NAMES.C`

```
size on both, order not settled
```

`PATTERN_NAMES.D`

```
no transfer
```

`PATTERN_NAMES.E`

```
mixed
```

`PATTERN_NAMES.F`

```
one set
```

`PATTERN_NAMES.G`

```
nothing decided
```

`FORM_HEAD.R`

```
Form R, the round-3 form on the text-fixed cloud, 
```

`FORM_HEAD.V`

```
Form V, the form changed in hindsight on the outcomes of round 3, 
```

`K_WORDS.met`

```
as expected
```

`K_WORDS.not met`

```
not as expected
```

`K_WORDS.not decided`

```
not decided within the recomputation tolerance
```

`GATE_RUNS_DID_NOT_END`

```
the gate runs did not end within the registered number of starts
```

`H1_INSIDE`

```
inside the registered limit of 0.05 dex
```

`H1_BEYOND`

```
beyond the registered limit of 0.05 dex: the radius read at 2,000 periods does not carry to 32,000 periods at the registered level
```

### C.3 Texts that the lock names without fixing their words (the 21 texts of point P8)

In the numbering of point P8: 1 is `EVERY_SET_SENTENCE`; 2 to 17 are the keys of `OWN` in the order below, without `S5_no_figure`; 18 is `OWN.S5_no_figure` with the two entries of `S5_WHAT`; 19 is `CUT_PARTS`; 20 is `FAMILY`; 21 is `r4_conclude.N1_VOID`.

`EVERY_SET_SENTENCE`

```
Every set: one body holds at least 0.9 of the mass; one solver, one pipeline, one kind of agent; regions chosen with linear stability data in view. A result reaches systems of one heavy and two light bodies and no further.
```

`OWN.scope`

```
Of the {w} linearly stable candidates examined, {k} were out of scope; the rule makes no statement about them.
```

`OWN.censored`

```
Of the {n} deciding radii, {c} lay outside the ladder ({b} below, {a} above).
```

`OWN.flags`

```
Flags, which leave the orbit in every statistic: tail {tail}; re-crossing {recrossing}; large displacement {ld_R} (form R) and {ld_V} (form V); ill-conditioned {ill_R} (form R) and {ill_V} (form V); second code beyond T_text {beyond}; seed-2 cloud without a value {cloud2}.
```

`OWN.large_displacement`

```
Qualification, registered in advance: for {k} of the {n} orbits the predicted radius of form {X} lies where the median level shift of a draw exceeds 0.05, so that the neighbours are not small displacements of the orbit; there the measurement describes the cloud as sampled. On the other {m} orbits the median x of form {X} is {x_small}; on the {k} it is {x_large}.
```

`OWN.not_closed_N1`

```
Of the built candidates that the walk covered, {k} were not closed after the frozen preparation and were not measured: {c1} with c below 0.30, {c2} from 0.30 to 0.45 and {c3} above 0.45; {p1} with a period below 250 time units, {p2} from 250 to 450 and {p3} above 450.
```

`OWN.hierarchical_N2`

```
The {k} in-scope hierarchical members measured enter no verdict: the median x of form R on them was {m_R} and that of form V {m_V} ({i} radii inside the ladder).
```

`OWN.text_not_fixed`

```
the text did not fix the prediction within the registered tolerance
```

`OWN.t2_sd`

```
standard deviation of the difference in simulation S1 at this size {sd}
```

`OWN.same_radius`

```
On set {S} the two forms gave the same radius on every deciding orbit, so that their two words on this set are one reading.
```

`OWN.abstentions`

```
Form {X} gave no radius for {k} of the {n} deciding scored orbits in evaluation 1; such an orbit has no x and counts as wrong on each of its near pairs.
```

`OWN.W_prefix`

```
Set {S}, linearly unstable orbits: 
```

`OWN.W_bins`

```
By largest multiplier modulus (orbits; pairs; pairs at 1/2 or more), deciding nothing: below 1.01: {b0}; 1.01 to 1.1: {b1}; 1.1 to 2: {b2}; above 2: {b3}. Development figures of simulation S9 (rounds 1 to 3): below 1.01: 16 orbits, 125 pairs, 10; 1.01 to 1.1: 144, 1,327, 58; 1.1 or more: 286, 2,981, 0.
```

`OWN.W_left_out`

```
{k} linearly unstable orbits had a planned neighbour without a result and were left out.
```

`OWN.not_run_gate`

```
Set N1 was not run because the criteria of the horseshoe gate were not met ({criterion}).
```

`OWN.H_left_out`

```
Horizon: left out of H1 to H4 by the registered conditions: {reasons}.
```

`OWN.H2_cut_3`

```
Stated in advance: with cut 3 of the registered order of cuts, which was applied, 'not decided' was the likely word of this reading.
```

`OWN.S5_no_figure`

```
By the rule of simulation S5 this sentence carries no figure ({what} {v}; the figure is carried {when}).
```

`S5_WHAT.K.what`

```
the chance in simulation S5 that the control check is missed by sampling alone was
```

`S5_WHAT.K.when`

```
when that chance is above 0.10
```

`S5_WHAT.C.what`

```
the share of the draws of simulation S5 in which bar C was met at its development difference was
```

`S5_WHAT.C.when`

```
when that share is below 0.80
```

`CUT_PARTS.1`

```
The horizon list of N1
```

`CUT_PARTS.2`

```
Control U4
```

`CUT_PARTS.3`

```
The part of the horizon lists of N2 and of N3 after the earliest 16 orbits of each
```

`CUT_PARTS.4`

```
The part of the quota of N1 from 48 to 64 deciding orbits
```

`CUT_PARTS.5`

```
The part of the quota of N3 from 48 to 64 deciding orbits
```

`FAMILY.N1`

```
co-orbital horseshoe orbits of one heavy and two light bodies
```

`FAMILY.N2`

```
co-orbital orbits of the quasi-satellite type of one heavy and two light bodies
```

`FAMILY.N3`

```
planetary-type prograde resonant orbits 2:1, 3:1, 3:2 of one heavy and two light bodies
```

`FAMILY.K`

```
elliptic Lagrange solutions
```

`FAMILY.U4`

```
prograde hierarchical orbits (the family of set U of round 3)
```

`r4_conclude.N1_VOID`

```
Horizon, set N1, to 8,000 periods only: the registered conditions were not met (condition {letters}); no reading is given.
```

### C.4 Texts that the config holds

`config: simulation_figures.S2.clause`

```
In simulation S2, on development families, rules that read only the labels of a family met the size bar and the order bar in these shares of the samples of 64 orbits: rules fitted on another sample of the family (a monotone function of one label, or a linear or quadratic fit of the labels), 0.00 to 0.93 over 26 cases and at least one half in 10 of them; a monotone function of one label fitted on the scored orbits themselves, up to 0.996.
```

`config: sets.N1.gate.criterion_text`

```
criterion b: 19 of 768, fails from 16
```
