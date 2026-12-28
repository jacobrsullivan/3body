# Experiment 131: the generators of the round-4 families and their candidate lists

*Written 27 December 2026 by an AI research agent (task label `generators`) for the coordinator of the campaign `investigations/rf-influence-v1`. Status: DEVELOPMENT PHASE of round 4, before the round-4 freeze. Nothing here is frozen and nothing here is a test result. Not reviewed by a mathematician or a statistician. No independent human literature review has been made, and no claim of novelty or originality is made. Statements taken from memory of the scientific literature are marked "from memory, not checked against a source". Paths are relative to the campaign folder. Units: G = 1. "The design" is `results/130_round4_design/design-transfer-first/DESIGN.md`; "the scout" is the scout "families" (`results/130_round4_design/families/REPORT.md`); "entry 25" is `LOGBOOK.md` entry 25; "protocol 3" is `PROTOCOL_ROUND3.md`.*

*Changed 27 December 2026, about 13:00 GMT, by an AI research agent (task label `n1-closure`), to carry out decisions 1 and 11 of `LOGBOOK.md` entry 26 ("entry 26"). A record is now used if it closes to 1e-12 **after the frozen preparation**; before, a record was dropped on the closure error of the generated state. No list file changed, no generator changed, no orbit id changed. Labels, counts, walks and the pilot selection were formed again; the stand-in draws of experiment 132 are on the exclusion list. Section 11 states what was done and gives every count before and after. Where a number of sections 0 to 10 changed, the section holds the new number.*

Code: this folder. Output: `results/131_round4_families/`.

## 0. What this experiment is, in short

Round 4 tests a rule that predicts, from one repeating three-body orbit alone, how far around the orbit motion is regular over 2,000 periods. The test needs lists of fresh orbits. This experiment builds them: five generator modules, one per test set, and eight candidate lists (five test lists and three pilot lists). For every candidate it stores the orbit. For every candidate whose orbit closes to 1e-12 after the frozen preparation it also stores the verdict "linearly stable" or "linearly unstable" and the scope flags, which entry 25 (decision 8) allows before the freeze so that the lists can be sized. No neighbour of any candidate was integrated and no candidate radius of any kind was computed or stored.

| Set | Family | Test list | Built | Closed as generated | Closed by the preparation | Used (closed after the preparation) | Linearly stable | In scope | Deciding orbits | Quota | Linearly unstable | Pilot list |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N1 | co-orbital horseshoe orbits | 320 | 267 | 165 | 39 | 204 | 183 | 146 | 146 | 64 | 21 | 56 plain and 56 edge draws |
| N2 | co-orbital orbits of the quasi-satellite type | 400 | 325 | 320 | 4 | 324 | 302 | 186 | 164 (22 more are in scope and hierarchical) | 64 | 22 | 40 plain and 40 edge draws |
| N3 | planetary-type prograde resonant orbits 2:1, 3:1, 3:2 | 1,500 | 1,143 | 1,135 | 3 | 1,138 | 433 | 328 | 328 | 64 | 705 | 120 plain and 120 edge draws |
| K | elliptic Lagrange solutions (control) | 300 | 300 | 300 | 0 | 300 | 55 | 55 | 55 | 32 | 245 | none |
| U4 | prograde hierarchical orbits (control) | 200 | 200 | 200 | 0 | 200 | 182 | 182 | 182 | 32 | 18 | none |

Every test list holds at least 1.5 times its quota of deciding orbits and at least 12 linearly unstable orbits (1.5 times 8). No test list had to be lengthened. One pilot list (N1) was lengthened. The full tables are in `results/131_round4_families/COUNTS.md`.

## 1. Terms

- **Repeating orbit; period T; rotation theta; record.** A planar motion of three point masses that returns to its starting state after a time T, up to a rotation of the whole system by the angle theta. A record is one such orbit as stored: masses, starting positions and velocities, T, theta.
- **Family; member; labels.** A family is a set of repeating orbits of one kind that depends smoothly on parameters. A member is one orbit of it. The labels of a member are the parameters from which the generator builds it (masses, an eccentricity, and so on).
- **Generator; draw; candidate; list.** A generator is the numerical recipe that builds a member from its labels. A draw is one set of labels from a seeded stream of random numbers. A candidate is one draw of a list, whether the generator finds a member for it or not. A list is the sequence of candidates of one stream, in draw order.
- **Stream.** `numpy.random.default_rng([20270104, k])`; row i of stream k is the i-th call `rng.random(width)`. A longer list has the shorter one as its beginning.
- **Built; not built; closure error.** A candidate is built when the generator finds a member, and "not built" when it finds none. The closure error of a state is the largest difference, in any component, between the state after one period, turned back by theta, and the starting state (`rfi.dynamics.closure_error`).
- **The frozen preparation and its own refinement.** `run_regular_test.prep_work` of experiment 080, the worker that every round of the campaign runs on a record before anything else. It uses a record as it is when its closure error is at most 1e-12. Otherwise it attempts a refinement of its own (at most 12 Newton iterations on the half-period equations, then on the full-period equations) and accepts the refined state only if the iteration converges, the closure error becomes smaller and no component of the state moves by more than 1e-6.
- **Closed as generated; closed by the preparation; used; still not closed** (entry 26, decision 1). *Closed as generated:* the closure error of the stored record is at most 1e-12. *Closed by the preparation:* the closure error of the stored record is above 1e-12 and that of the state which the frozen preparation uses is at most 1e-12. *Used:* one or the other; a used record gets a label row and is served to later stages. *Still not closed:* above 1e-12 after the frozen preparation: counted, never labelled, never measured. In a list file the words "closed" and "not_closed" keep their first meaning, the closure error of the stored record; the list files did not change.
- **Linearly stable; linearly unstable.** Verdict of the frozen labeller A in double precision: no small displacement in the plane grows exponentially, to lowest order; or one does. Displacements out of the plane are not examined anywhere in the campaign.
- **Stability angles; Krein signs; twist status.** The two rhythms, in turns per period, at which a slightly displaced neighbour circles a linearly stable orbit; the sign of the action of each; whether the frozen twist calculation met its error thresholds ("ok").
- **In scope.** The five conditions of protocol 3, section 4, at 2,000 periods: linearly stable; twist status "ok"; not exactly on a resonance line of order 4 or less; both stability angles at least 0.003 away from 0 and from 1/2; at least 20 turns of the slower rhythm in 2,000 periods. **Short horizon:** the first four hold and the fifth does not.
- **Hierarchical (set N2 only).** The rule of `N2_HIERARCHY_RULE.md`: the two light bodies are the close pair and the heavy body is, at every sampled time, farther from their centre of mass than they are from each other.
- **Deciding orbit.** A candidate that is in scope and, in set N2, not hierarchical. The bars of a set are read on its deciding orbits.
- **Quota; walk.** The test of a set walks its list in draw order and takes deciding orbits until it has the quota (64, or 32 for a control) and linearly unstable orbits until it has theirs.
- **Pilot; plain draw; edge draw.** A pilot is a small measurement of neighbours before the freeze, on orbits of a stream that no test list uses. A plain draw is an ordinary draw of the pilot stream. An edge draw is a draw in which one label is replaced by the value at 5 % or at 95 % of its range.
- **Neighbour; candidate radius.** A neighbour is a motion started slightly displaced from the orbit. A candidate radius is any number computed from the orbit that is meant to predict how far the regular region reaches (rho_geo, rho_res, E_perp, rho_S2, P, PU and others). Neither exists for any candidate of this experiment.
- **Blind.** Computed without a neighbour and without a candidate radius.

## 2. The five families and how a member is built

Every record is in one convention: at t = 0 the three bodies are on the x axis with velocities along y, the centre of mass at rest at the origin. For N1, N2, N3 and U4 body 2 is at distance 1 from body 3 on the positive side (the "collinear convention" of `rfi.continuation.CollinearProblem`), and the orbit is symmetric: after half a period the bodies are on a line again, turned by theta / 2, with velocities at right angles to it. The solver (`r4f_lib.solve_sym`, copied from the scout without a change of arithmetic) corrects a starting guess by a damped Newton iteration on these half-period conditions, with the integrator of the campaign (heyoka, tolerance 1e-18), and accepts a result whose half-period residual is at most 1e-12.

### 2.1 Set N1: co-orbital horseshoe orbits (`fam_n1_horseshoe.py`)

- **The family.** A heavy body of mass 1 and two light bodies that share one orbit around it and never pass each other. Seen from the heavy body, the angle between the two light bodies swings between a small value and a full turn minus that value; near the closest approach the two exchange their distances from the heavy body. One period holds 29 to 91 revolutions of the light bodies about the heavy one among the earliest 64 deciding candidates (median 46).
- **Labels.** The light masses mu_in (body 2) and mu_out (body 1), and c = delta / (mu_in + mu_out)^(1/3), where delta is the difference of the two starting distances from the heavy body.
- **Region.** mu_in and mu_out log-uniform in [3e-5, 3e-4]; c uniform in [0.15, 0.60].
- **Construction.** (1) Start with the heavy body between the two light bodies on a line: body 2 at distance 1, body 1 at distance 1 + delta on the other side, each with the speed of a circular orbit at its distance, in the same sense. (2) Integrate to t = 1500. The first later instant (after t = 3) at which the three are again on a line with the heavy body in the middle gives the guess of the half period and of theta. (3) Newton correction with the position of body 1 held (at most 120 iterations, steps limited to 2 %). (4) Identity: over one period the turning numbers of the two light bodies about the heavy body differ by less than half a turn. (5) Closure over the full period.
- **What the list shows.** Of 320 candidates, 267 were built. 165 are closed as generated; 102 have a generated closure error between 1.0e-12 and 3.8e-12. The frozen preparation closed 39 of these 102 (section 11), so that 204 records are used and 63 are still not closed (closure errors after the preparation between 1.0e-12 and 3.5e-12). Closure is missed more often at long periods and at small c. Still not closed after the preparation: 24 of the 31 built candidates with a period above 450 time units, 36 of the 165 with a period from 250 to 450, 3 of the 71 with a period below 250; by band of c (below 0.30; 0.30 to 0.45; above 0.45): 38 of 100, 17 of 82 and 8 of 85. Before the preparation the same bands had 60, 29 and 13 records above the bound. The set is therefore still a selection by numerical closure that favours large c and short periods, as the design says in its objection (iv) to set N1; the selection is weaker than on the generated closure and it is a limit of set N1. The scout's probe had 6 of 28 built orbits above the bound, of which the frozen preparation closed 2; this list has 102 of 267, of which it closed 39.

### 2.2 Set N2: co-orbital orbits of the quasi-satellite type (`fam_n2_quasisatellite.py`)

- **The family.** A heavy body of mass 1 and two light bodies on ellipses of one period about it, with opposite apses and both on the same side of the heavy body at t = 0. Each light body then circles the other once per revolution, as seen from a frame that turns with them. One period is one revolution.
- **Labels.** The light masses m_in (body 2) and m_out (body 1), and the signed eccentricity eps_in of the starting ellipse of body 2 about the heavy body (positive: the start is the pericentre; negative: the apocentre).
- **Region.** m_in and m_out log-uniform in [0.005, 0.05]; |eps_in| uniform in [0.25, 0.60]; the sign at random.
- **Construction.** (1) Guess: two Kepler ellipses of one period, body 2 with eps_in, body 1 with -eps_in shifted by 0, +0.03, -0.03, +0.08, -0.08, +0.15, -0.15, +0.25, -0.25 in turn. (2) Newton correction with theta free and eps_in held. (3) If no member is found at the target eps_in, a member at |eps_in| = 0.4, 0.5 or 0.3 is followed to the target in steps of at most 0.02. (4) Identity: turning numbers 1 : 1; the outer signed eccentricity has the sign opposite to eps_in; the smallest pair distance is more than 0.1 of the largest. (5) Closure.
- **The hierarchy flag.** `n2_hierarchy.py`, rule and its choice in `N2_HIERARCHY_RULE.md`. Of the 186 in-scope candidates of the test list, 22 are hierarchical and 164 are deciding orbits. The flag is computed from the stored record, also for the 4 records closed by the preparation (none of them is hierarchical or within 0.05 of the threshold). In 14 of the 22 the line between the two light bodies swings without going round; in 8 the two light bodies revolve about each other. No deciding orbit has a revolving light pair.

### 2.3 Set N3: planetary-type prograde resonant orbits (`fam_n3_resonant.py`)

- **The family.** A heavy body of mass 1 and two light bodies on an inner and an outer ellipse, turning in the same sense, with period ratio 2:1, 3:1 or 3:2. One period holds 2 or 3 revolutions of the inner body, up to the common rotation theta (1.6 to 3.0 turns in the inertial frame among the earliest 64 deciding candidates).
- **Labels.** The resonance; m_in (inner body 2) and m_out (outer body 1); the signed eccentricity eps_in of the inner ellipse; the sign of the outer eccentricity of the starting guess; the side of the heavy body on which the outer body starts.
- **Region.** 2:1 and 3:1: the light masses log-uniform in [0.003, 0.03]; 3:2: log-uniform in [0.001, 0.006]; |eps_in| uniform in [0.02, 0.45]; the three signs at random. Draw i of the test list has the resonance number i modulo 3 of (2:1, 3:1, 3:2).
- **Construction.** (1) Guess: two Kepler ellipses with the period ratio of the resonance, all bodies on a line, each light body at an apse; the outer eccentricity has the drawn sign and the sizes 0.02, 0.1, 0.2, 0.35 in turn. (2) Newton correction with theta free and eps_in held; accepted when the inner body makes p and the outer body q turns per period, up to the common rotation. (3) If no member is found at the target, a member at |eps_in| = 0.1, 0.2, 0.3 or 0.05 is followed to the target. (4) Closure.
- **What the list shows.** In scope: 155 of 500 candidates at 2:1, 73 of 500 at 3:1, 100 of 500 at 3:2. The share in scope is 0.22 of the candidates (the scout's probe: 5 of 44, 0.11, with a 95 % interval of 0.05 to 0.24).

### 2.4 Control set K: elliptic Lagrange solutions (`fam_k_lagrange.py`)

- **The family, which is a family seen in development.** Three bodies at the corners of an equilateral triangle that changes size and turns. Labels: beta = 27 (m1 m2 + m2 m3 + m3 m1) / M^2, q = m3 / m2, and the eccentricity e. Total mass 1, period 2 pi.
- **Region of set L of round 3, unchanged.** beta uniform in [0.08, 1.25]; log10 q uniform in [-1.5, 0]; e uniform in [0.10, 0.60].
- **Construction.** The closed form of round 3: `record(beta, q, e)` of `experiments/111_lagrange_rehearsal/lagrange_family.py`, imported and never edited. This module adds the stream, the id and the source name.

### 2.5 Control set U4: prograde hierarchical orbits (`fam_u4_prograde.py`)

- **The family, which is the family of set U of round 3 and is development data now.** An inner pair (bodies 2 and 3, total mass 1) and an outer body 1 that turns in the same sense. Labels: q_in = m3 / m2, q_out = m1 / (m2 + m3), and the nominal period ratio X.
- **Region of set U of round 3, unchanged.** q_in uniform in [0.20, 0.60]; q_out uniform in [0.20, 0.80]; X uniform in log X in [3, 9].
- **Construction.** That of round 3: `try_record(q_in, q_out, X)` of `experiments/114_unseen_family/unseen_family_pro.py`, imported and never edited. This module adds the stream, the id and the source name. The stream is new and independent: no candidate has the mass ratios of a candidate of another list.

## 3. The lists

| List | Stream k | Numbers per draw | Candidates | Ids | File under `results/131_round4_families/lists/` |
|---|---|---|---|---|---|
| N1 test | 11 | 3 | 320 | `r4n1-T0000` to `r4n1-T0319` | `N1_test_records.json` |
| N2 test | 12 | 4 | 400 | `r4n2-T0000` to `r4n2-T0399` | `N2_test_records.json` |
| N3 test | 13 | 6 | 1,500 | `r4n3-T0000` to `r4n3-T1499` | `N3_test_records.json` |
| K test | 14 | 3 | 300 | `r4k-T0000` to `r4k-T0299` | `K_test_records.json` |
| U4 test | 15 | 3 | 200 | `r4u4-T0000` to `r4u4-T0199` | `U4_test_records.json` |
| N1 pilot | 21 | 3 | 112 | `r4n1-P000` to `P055`, `r4n1-E000` to `E055` | `N1_pilot_records.json` |
| N2 pilot | 22 | 4 | 80 | `r4n2-P000` to `P039`, `r4n2-E000` to `E039` | `N2_pilot_records.json` |
| N3 pilot | 23 | 6 | 240 | `r4n3-P000` to `P119`, `r4n3-E000` to `E119` | `N3_pilot_records.json` |

- **An id encodes the set, the list and the position, never a mass.** `T` is a test candidate, `P` a plain pilot draw, `E` an edge pilot draw; the number is the position in draw order.
- **A list file** holds, with keys sorted and no time stamp: the stream, the region, the name of the generator; `candidates` (one row per draw: id, labels, state "closed", "not_closed" or "not_built" by the closure error of the generated state, that closure error, period, theta); `records` (the candidates closed as generated, in draw order, in the campaign format that the frozen preparation takes: id, source, dim, masses, q0, v0, period, relative_rotation, ic_strings, given; the closure error is `given.closure_full_period`); `not_closed` (the records whose generated closure error is above the bound, in the same format); `rejected` (id and reason of the draws without a member).
- **Reading a list in a pipeline.** `r4f_lists.served_checked(set, list, sha256, labels_sha256)` returns one row per used record, in draw order: `record` (the record as stored in the list file, unchanged), `closed_by_preparation` (true for a record of the block `not_closed` that the frozen preparation closed), `closure_generated`, `closure_after_preparation`. `r4f_lists.records_checked(set, list, sha256, labels_sha256)` returns the same records without the flag. Both refuse a list file or a label file whose SHA-256 is not the one given; without `labels_sha256` the label file must have the SHA-256 that `LISTS_SHA256.txt` states. Both refuse a label row that is not the row of the stored record. A pipeline should serve this stored copy and never build the records again (as protocol 3, section 6.1, required for sets H and U). **A record closed by the preparation is served with its generated state.** The frozen preparation of the later stage refines it again with the same frozen code; whether a record is used is decided there, by `refine.meets_bound` of its own preparation row, and the flag served here says what experiment 131 found.
- **Pilot lists.** Row 2 j of the pilot stream is plain draw j and row 2 j + 1 is edge draw j; the list has them in this order. In edge draw j one label, taken in turn, is replaced by the value at 5 % (j even) or at 95 % (j odd) of its range: first label low, first label high, second label low, and so on. The labels are the two masses and c (N1), the two masses and |eps_in| (N2, N3); for a mass the place is taken on the logarithmic range. For N3, plain draw j has the resonance number j modulo 3 and edge draw j the resonance number (j + j div 6) modulo 3, so that every one of the six edge kinds meets every resonance once in 18 edge draws.
- **The pilot orbits by the rule of the design** (section 3.4: 8 deciding orbits from plain draws, 8 from edge draws, the first 2 linearly unstable ones met) are listed in `results/131_round4_families/pilot_selection.json`, read on the pilot list in list order. All three groups are full in every pilot list, after 41 (N1), 40 (N2) and 74 (N3) candidates. The two gate orbits of N1, "the first two in-scope pilot orbits of N1 in the pilot walk order", are `r4n1-E000` and `r4n1-P001`, both closed as generated (section 11.4).
- **Sets K and U4 have no pilot list.** They use the ladders of sets L and U of round 3 (design, section 3.4; entry 25, decision 3).

## 4. What was computed on a candidate, and what was not

**Step 1, every candidate (`build_lists.py`, `r4f_lists.py`): the orbit only.** The member (Newton correction or closed form), the identity check by turning numbers and pair distances, the closure error, the period.

**Step 2, every built candidate (`label_lists.py`, `r4f_lib.blind_row`): the frozen preparation; labels and scope flags of the used records.** Every built record goes through the chain below, the records of the block `records` and those of the block `not_closed` alike. For a record that meets the bound of 1e-12 after the frozen preparation the row holds: the verdict and margin of the frozen labeller A; the stability angles and Krein signs; the twist status with its error estimates; the number of circuits K of a shorter orbit; the scope flags of protocol 3, section 4, with the turns of both rhythms in 2,000 periods; the largest multiplier modulus; the scales of the orbit and its integration steps per period. For set N2 the hierarchy flag with the quantities of `N2_HIERARCHY_RULE.md`. This is the blind chain of the scout and of experiment 114: the frozen preparation worker `run_regular_test.prep_work` runs unchanged, through `experiments/114_unseen_family/u_lib.prepare_blind`, in a process in which the two functions that turn the twist into scores are replaced by stubs. The row also holds the closure error of the record (`closure_prep`), that of the state the preparation used (`closure_used`), and, when the preparation attempted its own refinement, what the refinement did (`refine_by_prep`: method, convergence, closure reached, the largest shift of a state component, the shifts of period and theta). For a record that does not meet the bound after the frozen preparation, everything else is dropped inside the worker: its row holds the two closure errors and the refinement record, and no label. The scout's probe put its six records above the bound through this chain in the same way (`experiments/130_round4_design/families/x_explore4.py`).

**Step 3 (`counts.py`).** Counts of the stored labels, and for the earliest deciding orbits the number of revolutions per period (turning numbers of the orbit).

**Not computed, for any candidate, by this experiment:** a neighbour run; a draw of the neighbour sampler or its level shift; any candidate radius (rho_geo, rho_res, E_perp, rho_S2, rho_cov, P, PU or another); any score of rounds 1 and 2; any comparison of a prediction with an outcome. The label files do not hold the distance of the stability angles from the nearest resonance line either (the scout's rows did); it follows from the stored angles.

**Two qualifications, the same as in experiment 114 and in the scout's report.** (1) The frozen twist function `rfi.normal_form.analyse` forms the twist matrix inside itself to set its status. It is discarded inside the worker and was never stored or printed. (2) The frozen preparation integrates the orbit itself to get its scales.

**A third point, which is not a qualification of the blind rule but should be known.** The labels and scope flags stored here fix which candidates a walk will take. The selection of the test orbits is therefore known before the freeze (`results/131_round4_families/SELECTION_NOT_BLIND.md`).

## 5. Counts and the quota check

Rule of the task: a test list is long enough when it holds at least 1.5 times its quota of deciding orbits and, where the family has linearly unstable members, at least 1.5 times 8 of them. All numbers below are from `results/131_round4_families/counts.json`.

| Set | Candidates | Used (closed after the preparation) | Still not closed | Not built | Linearly stable | In scope | Short horizon | Linearly stable, out of scope for another reason | Linearly unstable | Deciding | Ratio to quota | Walked when the quota is full | Walked when 8 linearly unstable are met |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N1 | 320 | 204 | 63 | 53 | 183 | 146 | 17 | 20 | 21 | 146 | 2.28 | 129 | 147 |
| N2 | 400 | 324 | 1 | 75 | 302 | 186 | 99 | 17 | 22 | 164 | 2.56 | 150 | 199 |
| N3 | 1,500 | 1,138 | 5 | 357 | 433 | 328 | 96 | 9 | 705 | 328 | 5.12 | 304 | 13 |
| K | 300 | 300 | 0 | 0 | 55 | 55 | 0 | 0 | 245 | 55 | 1.72 | 195 | 10 |
| U4 | 200 | 200 | 0 | 0 | 182 | 182 | 0 | 0 | 18 | 182 | 5.69 | 34 | 102 |

No used candidate is undecided and no preparation failed. The frozen preparation attempted its own refinement for no record closed as generated, and for every one of the 155 records of the eight lists whose generated closure error is above the bound; it accepted the refined state for 87 of them, and 53 of those meet the bound (section 11.2).

The rule makes no statement about a linearly stable orbit out of scope. Linearly stable candidates out of scope: 37 of 183 (N1), 116 of 302 (N2), 105 of 433 (N3), 0 of 55 (K), 0 of 182 (U4). Those out of scope "for another reason" than the short horizon alone are: a stability angle within 0.003 of 0 or of 1/2 together with too few turns (18 in N1, 17 in N2, 9 in N3); such an angle alone (1 in N1); twist status "near_resonance" (1 in N1).

- **Decision on the lengths.** Every test list meets the rule at the length the design gave it (N1 320, N2 400, N3 1,500, K 300) and at the length the first agent chose for U4 (200; section 8, decision 3). No test list was lengthened. The N1 pilot list was lengthened from 32 + 32 to 56 + 56 draws from the same stream, because the first count, on the generated closure, gave 8 deciding orbits from plain draws and 11 from edge draws, fewer than 12 (1.5 times 8). The 64 earlier candidates are unchanged; a build of the whole list from nothing gives the stored bytes. **Applied again after entry 26 (section 11.5):** with the records closed by the preparation, the earliest 32 + 32 draws give 10 deciding orbits from plain draws and 13 from edge draws, so the lengthening is still needed by the rule (the shortest list that meets it has 36 + 36 draws); the list of 56 + 56 draws gives 23 and 22. No list falls short of the rule, and nothing was shortened.
- **Linearly unstable orbits met on the way.** Before the deciding quota is full the walk meets 6 linearly unstable orbits in N1 and 5 in N2; the eighth comes at candidates 147 and 199. A quota of 8 for N1 and N2 therefore needs a walk that goes on beyond the deciding quota, as the walk of set U did in round 3. In U4 the 32nd in-scope orbit comes at candidate 34 and the eighth linearly unstable one at candidate 102.
- **Weakly linearly unstable orbits.** Protocol 3, section 10.7, notes that linearly unstable orbits whose largest multiplier modulus mu is below about 1.03 can show a share of regular neighbours of 1/2 or more at single rungs over 2,000 periods. Linearly unstable candidates with mu below 1.03: 5 of 21 (N1), 2 of 22 (N2), 16 of 705 (N3), 0 of 245 (K), 0 of 18 (U4); among the earliest 8 of each list: 2, 1, 0, 0, 0. Two of the earliest 8 of N1 have mu = 1.003 (`r4n1-T0084`) and mu = 1.001 (`r4n1-T0132`, a record closed by the preparation, margin of labeller A -1.2e-6 with an error estimate of 6e-8), and two of N2 have mu = 1.03 and 1.06. This bears on a bar for the linearly unstable orbits of N1 and N2.
- **Hierarchical members of N2.** 9 in-scope hierarchical candidates are met before the deciding quota is full, 12 before the eighth linearly unstable orbit at candidate 199; the 16th comes at candidate 266. All 22 linearly unstable candidates of the list are hierarchical.
- **If the quota of N1 or N3 is cut to 48** (entry 25, decision 10): the 48th deciding orbit comes at candidate 104 (N1), 112 (N2) and 211 (N3).
- **The strata of the earliest 64 deciding orbits** (labels only): N1 by band of c: 23 below 0.30, 22 from 0.30 to 0.45, 19 above; N2 by sign of eps_in and band of |eps_in| (below 0.40; 0.40 and above): 10 and 17 with the plus sign, 22 and 15 with the minus sign; N3 by resonance: 29 at 2:1, 15 at 3:1, 20 at 3:2.
- **Orbits close to the scope limit of 20 turns.** Of the earliest deciding orbits, those with fewer than 40 turns of the slower rhythm in 2,000 periods number 1 of 64 (N1), 33 of 64 (N2), 20 of 64 (N3), 10 of 32 (K), 0 of 32 (U4). In N2 the short-horizon candidates are 99, of which 96 have |eps_in| of 0.40 or more.

**Figures for cost estimates** (the earliest deciding orbits of each test list; the orbit alone):

| Set | Period in revolutions of the fastest pair: median (range) | Period in time units: median (range) | Integration steps per period: median (range) | Estimated CPU seconds for one neighbour run of 2,000 periods at the median |
|---|---|---|---|---|
| N1 | 45.8 (28.9 to 90.6) | 294 (190 to 574) | 321 (257 to 486) | 7.2 |
| N2 | 0.99 (0.89 to 1.00) | 3.9 (2.8 to 19.2) | 48 (40 to 67) | 1.1 |
| N3 | 2.9 (1.6 to 3.0) | 17.1 (10.7 to 30.3) | 54 (29 to 95) | 1.2 |
| K | 1.0 | 6.28 | 24 (19 to 41) | 0.5 |
| U4 | 1.2 (1.1 to 1.5) | 7.8 (7.2 to 10.4) | 20 (17 to 40) | 0.4 |

The last column uses the scout's figure of 0.0224 CPU seconds per integration step per period, scaled from the measured cost of set H of round 3. It is an estimate; no neighbour was run here. The earliest 8 linearly unstable orbits have 227 to 575 steps per period in N1, 65 to 93 in N2, 56 to 148 in N3, 24 to 41 in K and 29 to 41 in U4.

## 6. Exclusions and shared masses (`check_exclusions.py`, `results/131_round4_families/exclusions.json`)

Every comparison is "equal to a relative 1e-9 in every compared number".

- **The 259 orbits of the scout.** No candidate of any of the eight lists has the mass triple of one of them. The comparison is by the three masses alone, which excludes more than a comparison of all parameters would. The nearest scout orbit lies at a relative distance of 0.0046 in the masses (N2 test list).
- **No two lists share masses.** 28 pairs of lists were compared: no mass triple occurs in two lists, and for the sets N1, N2 and N3 no pair of light masses and no single light mass does. The heavy body has mass 1 in all three; that is not counted as shared.
- **Set K against the Lagrange orbits that rounds 1 to 3 examined,** by (beta, q, e): the 480 candidates of the round-3 list of set L, the 8 pilot orbits of experiment 111, the 227 entries of `results/113_lagrange_dev/dev_exclusion_list.json`, the 912 grid points of experiment 111. None is equal; the nearest lies at a relative 0.0135.
- **Set U4 against the prograde orbits that round 3 examined,** by (q_in, q_out, X): the 600 candidates of the round-3 list of set U, its 6 pilot orbits, the 684 grid and edge points of experiment 114. None is equal; the nearest lies at a relative 0.0091.
- **The stand-in draws of experiment 132** (entry 26, decision 11): the 136 elliptic Lagrange draws of `results/132_round4_rule/standin_parameters.json` (14 with light masses, 122 with medium masses; 24 were kept as stand-in orbits). Experiment 132 computed a linear stability label on every one of them and both forms of the rule on the kept ones; they are development orbits of a seen family. Set K, the only list of elliptic Lagrange solutions, against them by (beta, q, e): none is equal; the nearest lies at a relative 0.0207, and at 0.0196 in the unit box of the region of set K (stand-in `r4standin-medium-111` and candidate `r4k-T0104`); 66 of the 136 draws lie inside the region of set K, none closer than 0.01 to a candidate. Every one of the eight lists against them by the three masses as shares of the total mass: none is equal; the nearest lies at a relative 0.00095 (N3 pilot list). No candidate had to be reported and nothing was removed.
- **What the exclusions guard against.** A repeated draw, and nothing more. They do not keep a candidate away from a measured orbit in parameter space (protocol 3, section 6.5, says the same of round 3).

## 7. Determinism and tests

- **Every list was built a second time from nothing** and compared with the stored file byte for byte (`rebuild_check.py`, `results/131_round4_families/rebuild_check.json`): equal for all eight lists.
- **The generators of N1, N2 and N3 give the scout's orbits.** Built with the generators of this folder, the draws of the scout's three seeded probes give the scout's stored solutions bit for bit: 28 of 28 built horseshoe probes, 35 of 35 of the quasi-satellite type, 26 of 26 resonant ones, and the same draws without a member (`check_against_scout.py`, `results/131_round4_families/scout_reproduction.json`). The probe orbits are among the 259 excluded orbits.
- **`test_r4_families.py`** (99 tests): the draws are deterministic and a longer list keeps the shorter one; streams and regions are those of the design; ids; a sample of eight candidates of every list rebuilt twice in the test to the stored bytes; the record of the full rebuild; exclusions and shared masses, and that the exclusion test can fail; the record format; one record closed as generated per list through the frozen preparation worker (taken as it is, no refinement attempted, the stored closure error found again, the stored label row reproduced); every used candidate has a label row, every record that is still not closed has its two closure errors and no label, every candidate that is not built has nothing; no stored row has a field that is a radius or a score; no file holds an id of a round-3 test orbit; the rule of N2 on the scout's probes (35 of 35 flags, 4 of the 19 in-scope probes) and under a doubled number of samples; the generators against the scout's stored solutions; the checksum file. **Added after entry 26:** no list file differs from its SHA-256 as first built; the numbers of records closed as generated, closed by the preparation, still not closed and not built of every list; the earliest record closed by the preparation of each of the four lists that have one, through the frozen preparation worker (refinement attempted and accepted, bound met, state moved by no more than the identity condition allows, stored label row reproduced); the earliest record that is still not closed of each of the six lists that have one (no label leaves the worker, stored row reproduced); what `served_checked` and `records_checked` serve (the stored records of the used candidates in draw order, the flag, the refusals); the walk of the first lock on made-up rows; counts, walks, pilot orbits and gate orbits formed again from the label files and compared with the stored files; the N1 closure table; the stand-in draws of experiment 132, and that this exclusion test can fail.
- **Checksums.** `results/131_round4_families/LISTS_SHA256.txt`: every list file, every label file, every generator module, the other code and texts of this folder, the count files, and the files of other experiments that the generators and the blind chain import.

## 8. Decisions taken in this task (the sources left them open)

1. **The stream of U4 is k = 15.** The design gives 11 to 14 and 21 to 23; entry 25 asks for a new independent stream.
2. **Ids:** `r4n1`, `r4n2`, `r4n3`, `r4k`, `r4u4`, then `-T`, `-P` or `-E` and the position.
3. **U4 has 200 candidates.** In round 3 the walk of set U took 176 candidates for 64 in scope and 16 linearly unstable ones, about one linearly unstable candidate in eleven. Eight of them need about 88 candidates, 132 with the margin of 1.5; I took 200 because the count of linearly unstable ones is small and scatters. The list holds 18.
4. **One pilot list per family, plain and edge draws alternating** in one stream, as many of each; the walk order of a pilot is the list order.
5. **The resonance of an N3 edge draw is (j + j div 6) modulo 3.** With j modulo 3 each of the six edge kinds would always meet the same resonance.
6. **"The value at 5 % of the range"** is taken on the scale on which the label is drawn: logarithmic for a mass, linear for c and |eps_in|. The uniform number of the label is replaced by 0.05 or 0.95; the other labels of the draw stay as drawn.
7. **The hierarchy rule of N2** follows the scout's code where the design text and the code differ (`N2_HIERARCHY_RULE.md`, section 3).
8. **A "not closed" record is kept in the list file,** in a block of its own, and gets no label. *Superseded by entry 26, decision 1: the block is kept as it is; a record of it is used and labelled if the frozen preparation closes it (section 11).*
9. **The exclusion by the scout's orbits compares the three masses only.**
10. **The margin rule of 1.5 was also applied to the pilot lists** (12 deciding orbits from plain draws, 12 from edge draws, 3 linearly unstable ones); this lengthened the N1 pilot list.
11. **The label files keep fewer fields than the scout's rows:** no distance from a resonance line.
12. **The generators of N1, N2 and N3 are the scout's, with no change of arithmetic.** I did not add a polishing step to the horseshoe generator, although 102 of 267 built horseshoe candidates miss the closure bound by less than a factor 4: the design fixes the generator, and a change would alter which members enter the set.
13. **Pool size.** Workers are counted, at most 5; the parent process waits.

## 9. What I did not check

- **No neighbour and no radius.** Nothing here says where a regular region lies, whether the frozen neighbour run and label v2 can be used on a horseshoe orbit, or what a run costs. The cost column of section 5 is scaled from step counts.
- **Identity against the literature.** I compared no orbit with a published one. The names "horseshoe", "quasi-satellite type" and "resonant" describe turning numbers and distances.
- **Completeness of the families.** Each generator takes the first member its starting guesses reach. Other branches at the same labels exist (the scout's Appendix B) and were not mapped. The shares in section 5 are properties of the generator together with the region.
- **Closure in higher precision.** No multiprecision closure of a horseshoe orbit was tried. It is not known whether the 63 candidates of the N1 test list that are still not closed have a better-closed state within rounding.
- **Labeller B and margins near zero.** Labeller A decided every used candidate by its margin; labeller B was not run. In the N1 test list the smallest margin of a linearly stable candidate is 9.8e-6 and the margin of a linearly unstable candidate closest to zero is -1.2e-6 (`r4n1-T0132`, a record closed by the preparation, among the earliest 8 linearly unstable candidates); in the N1 pilot list the smallest margin of a linearly stable candidate is 1.8e-6. It was not checked whether verdicts with margins that small keep their side under labeller B or in higher precision.
- **Linear stability out of the plane** is not examined anywhere in the campaign.
- **The benchmark Lagrange records under `data/benchmarks`** were not compared with set K: this task opens no file under `data/`.
- **Determinism on another machine.** The byte-equal rebuild was made on this machine, with this installation of numpy and heyoka. Another machine may give other last digits.
- **The level shift of sampler draws** was not computed (it needs draws of the neighbour sampler).
- **Whether the pilot selection by my walk order is the one the coordinator wants.** The design does not fix the order in which plain and edge draws are walked.
- **The yields are not blind estimates.** The regions were set by the scout with linear stability data of 259 orbits in view, and two of its draw rules were changed after a first run.

## 10. Files, commands and times

Code (this folder):

| File | What it is |
|---|---|
| `fam_n1_horseshoe.py`, `fam_n2_quasisatellite.py`, `fam_n3_resonant.py`, `fam_k_lagrange.py`, `fam_u4_prograde.py` | The five generators: region, stream, draw rule, construction |
| `r4f_lib.py` | Streams, the symmetric solver, the description of an orbit by turning numbers, records, the blind chain, comparisons of parameters |
| `r4f_kepler.py`, `r4f_shoot.py` | Two-ellipse guesses and the follower (N2, N3); shooting from a symmetric start (N1) |
| `n2_hierarchy.py`, `N2_HIERARCHY_RULE.md` | The hierarchy rule of set N2 |
| `r4f_lists.py`, `build_lists.py` | Step 1: the list files |
| `label_lists.py` | Step 2: the frozen preparation of every built record; labels and scope flags of the used records |
| `counts.py` | Step 3: counts, closure before and after the preparation, quota check, the walks of the first lock, pilot orbits and gate orbits by rule |
| `check_exclusions.py`, `rebuild_check.py`, `check_against_scout.py`, `write_sha256.py` | Exclusions (the stand-in draws of experiment 132 among them) and shared masses; the full rebuild; the generators against the scout's stored solutions; the checksum file |
| `test_r4_families.py` | Tests |

Output (`results/131_round4_families/`): `lists/` (8 list files), `labels/` (8 label files, one row per candidate), `counts.json`, `COUNTS.md`, `pilot_selection.json`, `exclusions.json`, `rebuild_check.json`, `scout_reproduction.json`, `SELECTION_NOT_BLIND.md`, `LISTS_SHA256.txt`, `logs/` (CPU times and console output; not part of any list; the files `console_*_entry26.log` and `repeat_above_bound_entry26.json` are those of the run after entry 26).

Commands, from the campaign folder, with `PYTHONDONTWRITEBYTECODE=1` exported:

    .env/bin/python -B experiments/131_round4_families/build_lists.py <N1|N2|N3|K|U4> <test|pilot> --workers 5
    .env/bin/python -B experiments/131_round4_families/label_lists.py <N1|N2|N3|K|U4> <test|pilot> --workers 5
    .env/bin/python -B experiments/131_round4_families/counts.py
    .env/bin/python -B experiments/131_round4_families/check_exclusions.py
    .env/bin/python -B experiments/131_round4_families/rebuild_check.py --workers 5
    .env/bin/python -B experiments/131_round4_families/check_against_scout.py
    .env/bin/python -B experiments/131_round4_families/write_sha256.py
    .env/bin/python -B -m pytest experiments/131_round4_families/test_r4_families.py -p no:cacheprovider -q

Option `--reuse` of the first two commands keeps what is stored for unchanged candidates (used once, when the N1 pilot list was lengthened). To lengthen a list: raise `N_TEST` or `N_PILOT` in its generator module, then build and label with `--reuse`, then run the commands from `counts.py` on again.

CPU times measured here (one machine, at most 5 worker processes, other work running beside it):

| List | Building: CPU seconds | Labels and scope flags: CPU seconds | In all: CPU seconds per deciding orbit found |
|---|---|---|---|
| N1 test | 100 | 721 | 5.6 |
| N1 pilot | 41 | 267 | 6.8 |
| N2 test | 608 | 128 | 4.5 |
| N2 pilot | 130 | 31 | 4.5 |
| N3 test | 7,074 | 236 | 22 |
| N3 pilot | 1,000 | 40 | 19 |
| K test | 0.1 | 23 | 0.4 |
| U4 test | 10 | 47 | 0.3 |

The building times are those of the first build; the label times are those of the run after entry 26, in which every built record of every list went through the chain again (1,493 CPU seconds in all; a record above the bound costs more, since the frozen preparation runs its refinement). Building and labelling all eight lists once takes about 2.9 CPU hours, of which the N3 test list takes 2.0. The full rebuild takes about as long as the building again. The test file takes 4 to 6 minutes on one process, by the load of the machine.

## 11. Closure after the frozen preparation (entry 26, decisions 1 and 11)

*Written 27 December 2026 by the agent `n1-closure`. Everything here is a count of stored closure errors, labels and scope flags, or a figure of the orbit alone. No neighbour was integrated, no draw of the neighbour sampler was made and no candidate radius of any kind was computed for any candidate.*

### 11.1 What was decided and what was done

- **The decision.** Both designs and the merged design say that a record is used if it closes to 1e-12 after the frozen preparation. The lists as first built dropped a record on the closure error of the generated state and handed no record above the bound to the frozen preparation. Entry 26, decision 1, follows the designs: no list file changes; the block `not_closed` of each list file goes through the same blind chain; labels, counts, walks and the pilot selection are formed again; no polishing step is added to a generator and the bound is not made relative to the period.
- **What was done.** (1) `label_lists.py` puts every built record through the blind chain, the block `not_closed` included (six of the eight list files have such a block with records; K and U4 have none). A record that meets the bound after the frozen preparation gets a label row and scope flags like any record closed as generated, with `closure_state` "closed_by_preparation". A record that does not keeps the group "not_closed", gets no label, and its closure error after the preparation is stored (`closure_used`). (2) `r4f_lists.served_checked` and `records_checked` serve the used records in draw order, with the flag `closed_by_preparation`. In `pilot_selection.json` the gate orbits of N1 are a list of their own (`gate_orbits`), and the in-scope hierarchical pilot orbits of N2 that are measured as well are a fourth group of `taken` (`hierarchical_in_scope`, without a quota). (3) `counts.py` forms `counts.json`, `COUNTS.md` and `pilot_selection.json` again and states the walks under the quotas and search limits of the first pre-pilot lock. (4) `check_exclusions.py` compares every list with the stand-in draws of experiment 132 (section 6). (5) Tests, this README, `SELECTION_NOT_BLIND.md` and `LISTS_SHA256.txt` were brought up to date.
- **What did not change.** The eight list files have the SHA-256 they had when first built; this was checked before the work, after the labelling and at the end, and `test_r4_families.py` holds the eight values. The five generator modules are unchanged. No orbit id changed. All eight lists were built again from nothing after the change and equal the stored files byte for byte (`rebuild_check.json`).
- **The rows of the records closed as generated did not change.** Every list was labelled again from nothing. The 2,422 rows of records closed as generated and the 575 rows of candidates that are not built equal the rows stored before, byte for byte, apart from the two new fields `closure_state` and `closed_by_preparation`.

### 11.2 Closure of every list, before and after the frozen preparation

| List | Candidates | Built | Closed as generated ("closed before") | Closed by the preparation | Closed after the preparation (used) | Still not closed | Not built |
|---|---|---|---|---|---|---|---|
| N1 test | 320 | 267 | 165 | 39 | 204 | 63 | 53 |
| N1 pilot | 112 | 96 | 58 | 7 | 65 | 31 | 16 |
| N2 test | 400 | 325 | 320 | 4 | 324 | 1 | 75 |
| N2 pilot | 80 | 66 | 65 | 0 | 65 | 1 | 14 |
| N3 test | 1,500 | 1,143 | 1,135 | 3 | 1,138 | 5 | 357 |
| N3 pilot | 240 | 180 | 179 | 0 | 179 | 1 | 60 |
| K test | 300 | 300 | 300 | 0 | 300 | 0 | 0 |
| U4 test | 200 | 200 | 200 | 0 | 200 | 0 | 0 |

- **What the frozen preparation did with the 155 records above the bound.** It attempted its own refinement for all 155. It accepted the refined state for 87 (N1 test 59, N1 pilot 19, N2 test 5, N3 test 3, N3 pilot 1); 53 of the 87 meet the bound and are used; 34 were improved and stay above it (N1 test 20, N1 pilot 12, N2 test 1, N3 pilot 1). For the other 68 it kept the generated state.
- **How far a record closed by the preparation moved.** The largest shift of a state component is 4.0e-11 (N1 test), 7.2e-14 (N1 pilot), 1.6e-11 (N2 test), 1.8e-11 (N3 test); the largest shift of the period is 1.8e-8 time units (N1 test). The frozen preparation allows 1e-6. The closure errors of the 39 records of the N1 test list went from between 1.0e-12 and 3.6e-12 to between 5.3e-14 and 9.6e-13.
- **The label of the record and of the prepared state agree.** For every used record of every list the verdict of labeller A on the stored record equals its verdict on the state that the preparation used.
- **Groups of the records closed by the preparation.** N1 test: 32 in scope, 1 short horizon, 4 linearly stable and out of scope for another reason, 2 linearly unstable. N1 pilot: 7 in scope. N2 test: 2 in scope (neither hierarchical), 2 short horizon. N3 test: 1 in scope, 2 linearly unstable.

### 11.3 Set N1: closure by band of c and by period, before and after

Test list (267 built candidates):

| Band | Built | Closed before | Closed by the preparation | Closed after | Still not closed |
|---|---|---|---|---|---|
| c below 0.30 | 100 | 40 | 22 | 62 | 38 |
| c from 0.30 to 0.45 | 82 | 53 | 12 | 65 | 17 |
| c above 0.45 | 85 | 72 | 5 | 77 | 8 |
| period below 250 time units | 71 | 62 | 6 | 68 | 3 |
| period from 250 to 450 | 165 | 101 | 28 | 129 | 36 |
| period above 450 | 31 | 2 | 5 | 7 | 24 |

Pilot list (96 built candidates):

| Band | Built | Closed before | Closed by the preparation | Closed after | Still not closed |
|---|---|---|---|---|---|
| c below 0.30 | 41 | 17 | 5 | 22 | 19 |
| c from 0.30 to 0.45 | 25 | 15 | 1 | 16 | 9 |
| c above 0.45 | 30 | 26 | 1 | 27 | 3 |
| period below 250 time units | 26 | 25 | 0 | 25 | 1 |
| period from 250 to 450 | 56 | 31 | 5 | 36 | 20 |
| period above 450 | 14 | 2 | 2 | 4 | 10 |

**The limit of set N1 that remains.** After the frozen preparation 63 of the 267 built candidates of the test list are still not closed and are in no set: 38 of 100 with c below 0.30 against 8 of 85 with c above 0.45, and 24 of 31 with a period above 450 time units against 3 of 71 with a period below 250. Set N1 is a selection by numerical closure at the bound of 1e-12 in double precision. The selection falls on small c and long periods. A verdict on N1 is a verdict on the members that close, and says less about horseshoe orbits with c below 0.30 or a period above 450 time units than about the others. Among the 147 candidates that the walk covers (section 11.4), 120 are built: 75 closed as generated, 15 closed by the preparation, 30 still not closed.

### 11.4 Counts, walks and pilot orbits, before and after

**Test lists.** "Before" is the count on the generated closure (the first build); "after" is the count on the closure after the frozen preparation.

| Set | Used: before; after | In scope: before; after | Deciding: before; after | Ratio of deciding orbits to the quota: before; after | Linearly unstable: before; after | In scope and hierarchical: before; after |
|---|---|---|---|---|---|---|
| N1 | 165; 204 | 114; 146 | 114; 146 | 1.78; 2.28 | 19; 21 | - |
| N2 | 320; 324 | 184; 186 | 162; 164 | 2.53; 2.56 | 22; 22 (all 22 hierarchical) | 22; 22 |
| N3 | 1,135; 1,138 | 327; 328 | 327; 328 | 5.11; 5.12 | 703; 705 | - |
| K | 300; 300 | 55; 55 | 55; 55 | 1.72; 1.72 | 245; 245 | - |
| U4 | 200; 200 | 182; 182 | 182; 182 | 5.69; 5.69 | 18; 18 | - |

**The walks under the quotas and search limits of the first pre-pilot lock** (`PREPILOT_LOCK_ROUND4.md`, section 4: deciding quota 64, or 32 for K and U4; linearly unstable quota and search limit 8 and 320 for N1, 8 and 400 for N2, 16 and 100 for N3, 8 and 40 for K, 8 and 160 for U4; in N2 up to 16 in-scope hierarchical orbits taken when met). `counts.lock_walk` applies the rule; on the label rows stored before this task it gives the positions of the first lock.

| Set | Candidate at which the deciding quota is full: before; after | Candidate at which the linearly unstable quota is full: before; after | Candidate at which the walk stops: before; after | Linearly unstable orbits met before the stop (taken) | In scope and hierarchical, met before the stop |
|---|---|---|---|---|---|
| N1 | 155; 129 | 160; 147 | 160; 147 | 8 (8) | - |
| N2 | 152; 150 | 199; 199 | 199; 199 | 8 (8) | 12 |
| N3 | 311; 304 | 26; 26 | 311; 304 | 138 (16) | - |
| K | 195; 195 | 10; 10 | 195; 195 | 163 (8) | - |
| U4 | 34; 34 | 102; 102 | 102; 102 | 8 (8) | - |

- **Who is in the walks now.** N1: 53 of the 64 deciding orbits of the walk on the generated closure are in the walk now; 11 records closed by the preparation enter, and the 11 deciding orbits met after candidate 129 leave. Of the 8 linearly unstable orbits, 7 stay; `r4n1-T0132` (closed by the preparation) enters and `r4n1-T0159` leaves. N2: 63 of 64 deciding orbits stay; `r4n2-T0127` (closed by the preparation) enters and `r4n2-T0151` leaves; the 8 linearly unstable and the 12 in-scope hierarchical orbits are the same. N3: 63 of 64 stay; `r4n3-T0155` (closed by the preparation) enters and `r4n3-T0310` leaves; the 16 linearly unstable orbits are the same. K and U4: unchanged.
- **With the deciding quota cut to 48** (entry 25, decision 10): the 48th deciding orbit comes at candidate 104 (N1) and 211 (N3); the N1 walk still stops at candidate 147, where the eighth linearly unstable orbit is met, and the N3 walk stops at 211.
- **N2, hierarchical counts.** Used records flagged hierarchical: 45. In scope and hierarchical: 22 (in 14 the light pair swings, in 8 it revolves). Linearly unstable: 22, all hierarchical. Met before the deciding quota is full: 9 in scope and hierarchical; before the walk stops: 12; the 16th at candidate 266.
- **The positions hold if stage 1 after the freeze gives the labels stored now,** which includes that the frozen preparation closes the same records again.

**Pilot lists.**

| Set | Used: before; after | In scope: before; after | Linearly unstable | Deciding from plain draws: before; after | Deciding from edge draws: before; after | Walk stops after: before; after |
|---|---|---|---|---|---|---|
| N1 | 58; 65 | 38; 45 | 10; 10 | 20; 23 | 18; 22 | 51; 41 |
| N2 | 65; 65 | 40; 40 (36 not hierarchical) | 8; 8 | 20; 20 | 16; 16 | 40; 40 |
| N3 | 179; 179 | 56; 56 | 113; 113 | 28; 28 | 28; 28 | 74; 74 |

**The pilot orbits by the rule** (the first 8 deciding orbits from plain draws, the first 8 from edge draws, the first 2 linearly unstable orbits met, in list order; `pilot_selection.json`):

- **N1** (walk stops after 41 candidates; of these 21 are closed as generated, 3 closed by the preparation, 15 still not closed, 2 not built). Plain: `r4n1-P001`, `P002`, `P005`, `P006`, `P010` (closed by the preparation), `P013`, `P015`, `P020`. Edge: `r4n1-E000`, `E005` (closed by the preparation), `E007`, `E008`, `E011`, `E013`, `E015` (closed by the preparation), `E017`. Linearly unstable: `r4n1-E001`, `r4n1-E003`. Against the selection on the generated closure: `P010`, `E005` and `E015` enter; `P025`, `E018` and `E020` leave; the two linearly unstable orbits are the same.
- **N2** (40 candidates) and **N3** (74 candidates): the same orbits as before. N2 plain: `r4n2-P002`, `P003`, `P005`, `P006`, `P007`, `P008`, `P010`, `P011`; edge: `r4n2-E001`, `E007`, `E009`, `E010`, `E013`, `E016`, `E018`, `E019`; linearly unstable: `r4n2-E000`, `r4n2-P016`; in scope and hierarchical, met before the stop: `r4n2-P009`, `r4n2-E015`. N3 plain: `r4n3-P007`, `P008`, `P009`, `P025`, `P027`, `P032`, `P034`, `P036`; edge: `r4n3-E008`, `E010`, `E011`, `E023`, `E024`, `E027`, `E029`, `E036`; linearly unstable: `r4n3-P001`, `r4n3-E001`. No pilot orbit of N2 or N3 is a record closed by the preparation.
- **The two gate orbits of N1,** by the rule "the first two in-scope pilot orbits of N1 in the pilot walk order": `r4n1-E000` (edge draw, 33.28 revolutions per period) and `r4n1-P001` (plain draw, 47.34). Both are closed as generated; they are the gate orbits that the first lock named. The first candidate of the pilot list, `r4n1-P000`, is still not closed after the preparation.
- **The horizon lists of the test** (first lock, section 4.2: the earliest 8 deciding orbits of N1, the earliest 24 of N2 and of N3) follow from the walks. N1: `r4n1-T0002`, `T0005`, `T0013`, `T0014`, `T0015`, `T0016`, `T0020`, `T0022`, of which `T0005`, `T0014` and `T0016` are records closed by the preparation. N2: from `r4n2-T0002` to `r4n2-T0066`; N3: from `r4n3-T0022` to `r4n3-T0111`; none of these 48 is a record closed by the preparation.
- **How many orbits each walk takes** is as in the first lock: 72 in N1 (64 deciding, 8 linearly unstable), 84 in N2 (64, 12 in scope and hierarchical, 8), 80 in N3 (64, 16), 40 in K and 40 in U4 (32, 8). In-scope orbits met after the deciding quota is full are not taken: 7 in N1 and 17 in N2.
- **The four orbits of the horizon readings of each pilot** (the in-scope pilot orbits taken earliest in walk order): `r4n1-E000`, `P001`, `P002`, `P005`; `r4n2-E001`, `P002`, `P003`, `P005`; `r4n3-P007`, `P008`, `E008`, `P009`.

### 11.5 The lengthening rule, applied again

The rule of section 5: a test list holds at least 1.5 times its quota of deciding orbits and at least 12 linearly unstable orbits; a pilot list holds at least 12 deciding orbits from plain draws, 12 from edge draws and 3 linearly unstable orbits.

- **No list falls short.** Test lists: 146, 164, 328, 55 and 182 deciding orbits against 96, 96, 96, 48 and 48 needed; 21, 22, 705, 245 and 18 linearly unstable orbits against 12. Pilot lists: 23 and 22 (N1), 20 and 16 (N2), 28 and 28 (N3) deciding orbits from plain and edge draws; 10, 8 and 113 linearly unstable orbits.
- **The lengthening of the N1 pilot list is still needed.** At its first length of 32 + 32 draws the list now gives 10 deciding orbits from plain draws and 13 from edge draws; 10 is fewer than 12. The shortest list that meets the rule has 36 + 36 draws. The list keeps its 56 + 56 draws; nothing was shortened.
- **The quota of linearly unstable orbits of N3** is 16 with a search limit of 100 candidates in the first lock, not the 8 of this folder's rule. Among the earliest 100 candidates of the N3 test list 52 are linearly unstable.

### 11.6 Checks made in this task

- The eight list files against the list-file lines of `LISTS_SHA256.txt` as it stood before the task, with `shasum -a 256 -c`: before the work, after the labelling and at the end, eight times "OK" each time.
- The label rows formed again against the rows stored before (above, 11.1).
- `counts.lock_walk` and `counts.pilot_selection` on the label rows stored before: the positions of the first lock (160, 199, 311, 195, 102; 12 hierarchical orbits in N2; pilots 51, 40, 74; gate orbits `r4n1-E000` and `r4n1-P001`) and the pilot orbits stored before.
- All 155 records above the bound a second time through the chain, in a process of its own, after the label files were written: 155 of 155 rows equal the stored rows byte for byte (`logs/repeat_above_bound_entry26.json`).
- The full rebuild of all eight lists from nothing, after the code of this task was in place: byte-equal (`rebuild_check.json`).
- `test_r4_families.py`: 99 tests (65 before this task, 34 added), run after every file of this folder had its last form: none failed.

### 11.7 Decisions taken in this task (the sources left them open)

1. **A record closed by the preparation is served with its stored state,** not with the refined state. The list files hold no refined state and do not change; the frozen preparation of a later stage refines the record again with the same frozen code. The served row carries the flag `closed_by_preparation`.
2. **The serving functions read the label file** to know which records of the block `not_closed` are used, and refuse a label file whose SHA-256 is not the one given or, without one, the one in `LISTS_SHA256.txt`. `records_checked(set, list, sha256)` can still be called with three arguments.
3. **Label rows keep the field `state` as the state of the list file** (the generated closure). Two fields were added to every row: `closure_state` and `closed_by_preparation`. The keys of `counts.json` name the closure state in full (`closed_as_generated`, `closed_by_preparation`, `closed_after_preparation`, `not_closed_after_preparation`); the old keys `closed` and `not_closed` are gone.
4. **A record that stays not closed loses its label inside the worker.** The chain computes the label of every record it is given; for a record above the bound after the preparation only the closure errors and the refinement record leave the worker, and nothing else is stored or printed.
5. **The refinement record is stored** (`refine_by_prep`: method, convergence, residual, closure reached, shifts of state, period and theta, the tries) for every record on which the frozen preparation attempted its refinement. These are quantities of the orbit and its closure.
6. **The hierarchy flag of N2 and the revolutions per period are computed from the stored record,** also for a record closed by the preparation, whose prepared state differs from it by at most 1.6e-11 in N2.
7. **The stand-in draws are compared with every list by mass shares** (the three masses divided by their sum, sorted), and with set K by (beta, q, e) as well. A stand-in is an elliptic Lagrange solution and can be a member of set K only; the comparison by masses excludes more.
8. **The bands of the N1 closure table** are those the first agent used in section 2.1: c below 0.30, from 0.30 to 0.45, above 0.45; period below 250, from 250 to 450, above 450 time units.
9. **`counts.py` states two walks:** the reach of each quota by itself with the quotas of this folder, and the walk of the first lock with its quotas, search limits and stopping rule. They differ in set N3 only.

### 11.8 What was not checked in this task

- **No neighbour and no radius,** as before. Whether the frozen neighbour run and label v2 behave on a record closed by the preparation as on a record closed as generated is not known.
- **Whether the records that are still not closed could be closed** in higher precision, with more than 12 Newton iterations, or with another parametrisation. None of this was tried: each would be a polishing step that the decision rules out.
- **Whether the frozen preparation closes the same records on another machine** or with another installation of numpy and heyoka. A horseshoe record closed by the preparation has a closure error within a factor of 4 above the bound before and within a factor of 20 below it after, and 34 records were improved without reaching the bound; the result of the refinement rests on the last digits of the integration. On this machine the rows were formed twice with the same bytes.
- **Verdicts with margins near zero.** `r4n1-T0132`, linearly unstable with a margin of -1.2e-6 and mu = 1.001, is one of the 8 linearly unstable orbits of the N1 walk. Labeller B was not run on it.
- **The pilot code, the rule library, the lock and the design text** were not read for places that name the old counts or call `records_checked`; they belong to other agents. At the time of this task no file outside this folder called `records_checked`.
- **The 259 probe orbits of the scout** were not touched.
- **Whether a stand-in draw lies near a candidate in a sense other than equality** matters to nobody's rule here; the nearest distances are stated in section 6.
