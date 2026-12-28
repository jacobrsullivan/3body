# Round 4: the pre-pilot lock

*Written 27 December 2026, about 12:20 GMT, by an AI research agent (task label `prepilot-lock`) for the coordinator of the campaign `investigations/rf-influence-v1`. Status: DEVELOPMENT PHASE of round 4, the fourth and last iteration round. This file is not a test result and not the protocol of round 4. Not reviewed by a mathematician or a statistician. No claim of novelty or originality is made: no independent human literature review has been made. Statements from memory of the scientific literature are marked "from memory, not checked against a source". Paths are relative to the campaign folder. Units: G = 1.*

## 0. What this file is

`LOGBOOK.md` entry 25, decision 7, asks for one file that fixes the rule, the test sets, every bar, the gate, the ladder rule, the order of cuts and the fixed sentences of round 4 **before the first neighbour of a pilot orbit is run**, so that no pilot outcome can shape them. This is that file.

- **How it binds.** Its SHA-256 is entered in `LOGBOOK.md` by the coordinator before the first pilot neighbour run. From then on a pilot may change the ladders (section 9) and the cost plan (section 10), and may keep set N1 out of the test through the gate (section 8.3). It changes nothing else. The freeze manifest of round 4 will list every difference between this file and the frozen test, each with its reason (entry 25, decision 7); a difference that the manifest does not list is a deviation.
- **What it covers.** Section 16 lists 77 files with their SHA-256; the same list is `PREPILOT_LOCK_ROUND4.sha256`, in the format that `shasum -a 256 -c` reads from the campaign folder. A covered file may still be corrected before the freeze; the manifest then lists the change and its reason.
- **Which text holds.** The merged design `notes/19_round4_design.md` (SHA-256 `@@SHA:notes/19_round4_design.md@@`, as corrected for this lock) is the longer text. Sections 4.5, 5, 6, 7, 8.2, 8.3, 9.2, 10 and 11 below hold passages copied from it word for word by a script. In a copied passage a bare section number is a section of the design: design 1.2 and 1.3 are sections 2 and 3 here, 2.1 to 2.3 are 4.1 to 4.4, 2.4 is 4.5, 3.1 and 3.2 are 8.2, 3.3 is 8.3, 3.4 is 9.2, 3.5 is 10, 4.1 to 4.8 are 5, 4.9 is 6, 5 is 7, 6.1 is this file, and 7 is 11. Where this file and the design differ, this file holds.
- **One decision is open and can change which orbits enter set N1** (section 14.2, point 1: whether a horseshoe record that misses the closure bound is handed to the frozen preparation). This file is written for the lists as they were built. If the coordinator decides the other way, labels have to be added and this file has to be written again. **No pilot neighbour should be run before that decision.**

## 1. Terms and source tags

- **Repeating orbit; family; labels.** A planar motion of three point masses that returns to its starting state after the period T, up to a rotation by the angle theta. A family is a set of such orbits that depends smoothly on parameters; the labels are those parameters.
- **Record; candidate; list.** A record is one repeating orbit as stored (masses, starting positions and velocities, T, theta). A candidate is one draw of a seeded stream of numbers, from which a generator tries to build a record. A list is the candidates of one stream in draw order.
- **Built; closed; not closed.** A candidate is built when its generator finds a member of the family. Its closure error is the largest difference, in any component, between the state after one period, turned back by theta, and the starting state. It is closed when that error is at most 1e-12, and "not closed" otherwise.
- **Neighbour; rho; rung; ladder; share.** A neighbour is a motion started displaced from the orbit by the scale-free distance rho (1 is roughly the size of the orbit). A rung is one measured distance; the ladder is the list of rungs of a set; the share of a rung is the number of its regular neighbours divided by the number sampled.
- **Regular over N periods.** The outcome label of section 3.3 (label v2), read at the horizon of N periods. The campaign measures 2,000 periods, and 32,000 on a part of the orbits. No measurement of the campaign bears on all time.
- **Linearly stable; linearly unstable.** No small displacement in the plane grows exponentially, to lowest order; or one does, by its multiplier per period. Decided by the frozen labeller A of the campaign.
- **Stability angles; Krein signs; twist.** The two rhythms omega_1 <= omega_2, in turns per period, at which a slightly displaced neighbour of a linearly stable orbit circles it; the sign sigma_j (+1 or -1) that the action of mode j can take; the matrix that says how the rhythms change with the size of the displacement, to lowest order.
- **Resonance line; order; sign-definite line.** A relation k_1 omega_1 + k_2 omega_2 = n with whole numbers; its order is |k_1| + |k_2|; it is sign-definite when k_1 and k_2 are both different from 0 and sigma_1 k_1 sigma_2 k_2 < 0.
- **rho_50; censored; x; near pair; right.** rho_50 is the measured radius: the lowest distance at which the share falls through 1/2 (section 3.4). It is censored when it lies outside the ladder. x = log10(rho_50 / predicted radius), in dex (0.25 dex is a factor 1.78). A near pair is an (orbit, rung) pair with abs(log10(rung / rho_50)) at most 0.5 (the script allows 1e-12 on the 0.5); a censored radius enters with its coded value. A rule is right on a near pair when "rung at most the predicted radius" and "share at least 1/2" are both true or both false.
- **Deciding orbits.** The selected in-scope orbits of a set (for N2: those that are not hierarchical, section 4.4).
- **Not seen; blind; pilot; freeze; seal; bar.** A family is not seen when no neighbour of a test orbit was run, no candidate radius was computed and no prediction was compared with an outcome before the freeze. Blind: computed without any candidate radius. A pilot is a blind measurement of neighbours, before the freeze, on orbits of no test list. The freeze is the writing of the manifest of the test with its checksums. A seal is the checksum that fixes the predictions of a set before any of its neighbours is run. A bar is a threshold fixed before the test.
- **Hindsight.** Read off outcomes that were known when the number or the form was chosen.

**Source tags** (they stand in the copied sections). `E25-n`: decision n of `LOGBOOK.md` entry 25. `TF x`, `BR x`: section x of `results/130_round4_design/design-transfer-first/DESIGN.md` and `design-best-rule/DESIGN.md`. `JS-n`, `JO-n`: point n of the lists of changes that must be made in `judge-sceptic/JUDGEMENT.md` (its section 7) and `judge-owner/JUDGEMENT.md` (its section 8). `SF`, `SR`, `SH`: the scout reports `families/`, `rule/`, `horizon/REPORT.md`. `P3 x`: section x of `PROTOCOL_ROUND3.md`. `MD-n`: a decision of the writer of the merged design (its section 10.2). `PL-n`: a correction or clarification made for this lock (section 14.1).

## 2. The two registered forms

Both forms are defined by the text `experiments/132_round4_rule/RULE_TEXT_ROUND4.md`, SHA-256 `@@SHA:experiments/132_round4_rule/RULE_TEXT_ROUND4.md@@`, and computed by the library `experiments/132_round4_rule/r4_rule.py`, SHA-256 `@@SHA:experiments/132_round4_rule/r4_rule.py@@` (version string "r4_rule 1.0 (27 December 2026)"; entry point `predict(orb, twist, K, m)`). Its 21 checks are `experiments/132_round4_rule/test_r4_rule.py`, SHA-256 `@@SHA:experiments/132_round4_rule/test_r4_rule.py@@`. The text is authoritative for the definition.

| | Form R (printed first) | Form V |
|---|---|---|
| Predicted radius | P_R = min(rho_geo, 1.41 / E_perp) | P_V = min(rho_res, 1.41 / E_perp) |
| Resonance lines counted | every line of order at most 4 of the primitive orbit | the same lines, sign-definite lines left out |
| Fraction of the way to a line, by order 1, 2, 3, 4 | 0.25, 0.25, 0.5, 1 | 0.25, 0.25, 0.25, 0.25 |
| Cap | 1.41 / E_perp, the same for both | |
| Standing | every constant of round 3; the only one of the two fixed before set U of round 3 was measured | two changes chosen in hindsight with all development families in view; the sign rule was found on set U; no prospective result yet |

**Constants, in clear** (section 5 of the rule text says where each comes from; nothing is tuned for round 4):

| Constant | Value |
|---|---|
| phases along the orbit; fine time steps behind them | 2,048; 32,768 |
| directions per phase; seed of the registered cloud; seed of the second cloud | 1,024; 1; 2 |
| generator of the directions | a counter put through three multiply-xor-shift steps with the constants 9E3779B97F4A7C15, BF58476D1CE4E5B9, 94D049BB133111EB and the shifts 30, 27, 31; twelve uniform numbers per ray, turned into twelve normal numbers and projected onto the reduced normal space. No basis is named |
| share that defines a level; factor of the level rule | 1/2; (1 - 1e-12) |
| largest order of a line | 4 |
| cap constant | 1.41 |
| shape directions per phase; turning-point floor; turning points above which an orbit is reported apart | 180; 1e-6; 8 |
| largest admitted eigenvalue miss; rank rule of the reduced normal space | 1e-4; smallest singular value at most 1e-9 times the largest |
| shares and factor of the flag "ill-conditioned" | 0.45 and 0.55; 1.5 |
| integrator tolerance of the library | 1e-18 |

- **Flags of the rule text:** "the cap is the smaller radius" (one per form; 1 when 1.41 / E_perp is strictly below the base radius); "a sign-definite line carries the level of rho_geo" (one per orbit); "ill-conditioned" (one per form; the radius read at the share 0.55 is more than 1.5 times the radius read at the share 0.45). A flagged orbit stays in every statistic.
- **Both forms abstain together** in every undefined case of section 4.2 of the rule text, because they share inputs, lines and cap. A form is never infinite: an infinite base radius gives the cap.
- **Comparator rho_S2:** the closed form of rounds 1 and 2 as round 3 registered it (step R4-11 of the rule text); read with no verdict.
- **Which form the campaign names at the end, fixed now (E25-2):** if exactly one form reaches the mark for transfer (section 6), that form; if both, form V; if neither, none.
- **What the library has been shown to do** (development orbits only; `results/132_round4_rule/dev_tables.md`, `dev_tolerance_tables.md`, `continuity_tables.md`): it returns the scout's numbers to a relative 2.95e-14 on 855 development orbits; three bases in place of the projector change a radius by 4.7e-12 at most; integrator tolerance 1e-15 and a starting state changed by a relative 1e-13 change P_R and P_V by 1.1e-05 at most; the second cloud differs from the first by 0.48 % at most. On the 512 in-scope orbits of round 3 no set statistic of form R differs from that of the registered P of round 3 by more than 0.010. All of this is hindsight and carries no verdict.

## 3. Rule, scope, label, measurement

### 3.1 The rule

For each form, with P the radius of that form: "at least half of a cloud of neighbours at distance rho from the orbit is regular over 2,000 periods" exactly when the orbit is linearly stable, in scope, and rho <= P. A distance equal to P counts as "regular". A linearly unstable orbit gets "not regular" at every distance. For a linearly stable orbit out of scope the rule makes no statement.

### 3.2 The scope condition (that of `PROTOCOL_ROUND3.md` section 4, unchanged)

An orbit is in scope when all five hold, computed from the orbit alone:

1. it is linearly stable by the frozen labeller A;
2. its twist status, from the frozen preparation, is "ok";
3. it does not sit exactly on a resonance line of order 4 or less of the primitive orbit;
4. both stability angles, as stored, are at least 0.003 away from 0 and from 1/2;
5. the slower rhythm makes at least 20 turns in 2,000 periods: 2,000 x min(omega_j, 1 - omega_j) >= 20 for both j.

A short-horizon orbit meets conditions 1 to 4 and not 5. **Closure (PL-1; open, section 14.2):** a candidate is used only if the record that its generator built closes to 1e-12; a candidate above that bound is "not closed": counted, not handed to the frozen preparation, never labelled, predicted or measured.

### 3.3 The label (label v2 as frozen, for every set; E25-6)

`experiments/100_label_repair/label_v2.py`, SHA-256 `@@SHA:experiments/100_label_repair/label_v2.py@@`, candidate "c" with c_l = 3 and g = 3, unchanged. A neighbour is regular at a horizon of N periods when all four hold:

1. it reaches N periods without a close approach (a pair distance below 0.01 times the smallest pair distance of the orbit), an escape, or the step limit (more than 400 times the orbit's own steps in one chunk of 4 periods);
2. its relative energy error is at most 1e-9;
3. its chaos indicator MEGNO is finite and at most 3;
4. its stored excursion over the N periods is at most 3 times its linear excursion: the same excursion measurement applied to the orbit plus the neighbour's starting displacement moved by the linearised flow, over the leading P* periods, where P* = N if mu^N <= 3 and otherwise floor(ln 3 / ln mu), at least 1 (mu: the largest multiplier modulus of the orbit).

The excursion is the largest distance, over 16 sample times per period, of the neighbour's shape (the three pair distances divided by the scale ell) from the shape curve of the orbit. The worker stores the linear excursion only where conditions 1 to 3 hold (the wording of `LOGBOOK.md` entry 22, point 3). No part of the label depends on a pilot outcome.

### 3.4 The measurement

- **Sampler and runs (frozen, P3 5.1):** `rfi.neighbourhood.sample_neighbour`; neighbour k of rung number j of an orbit is fixed by (base seed 20261224, orbit id, j, k), and the orbit ids of round 4 are new; a phase uniform along the orbit, a direction uniform on the unit sphere of the reduced normal space, the displacement moved onto the energy and angular-momentum level of the orbit. Integration with the run settings of `experiments/080_lockbox/config_lockbox.json` (SHA-256 `@@SHA:experiments/080_lockbox/config_lockbox.json@@`), tolerance 1e-18.
- **Horizon and counts:** 2,000 periods; 32 neighbours per rung in the test (16 in a pilot).
- **rho_50 (frozen `rfi.neighbourhood.regular_radius`):** going up the ladder, the lowest pair of consecutive rungs (a, b) with a share of at least 1/2 at a and below 1/2 at b gives rho_50 = exp(log a + t (log b - log a)), t = (share(a) - 1/2) / (share(a) - share(b)), code 0. A share below 1/2 at the smallest rung: rho_50 = smallest rung / 3, code -1 (censored below). A share that never falls through 1/2: rho_50 = largest rung x 3, code +1 (censored above).
- **Re-check:** every neighbour whose index is a multiple of 8 is run again at integrator tolerance 1e-15; it changes no label and carries no bar.
- **Limit to state:** 2,000 periods are about 2,000 revolutions in N2 and, by the stored turning numbers, 58,000 to 181,000 revolutions for the earliest 64 deciding candidates of N1 (29 to 91 revolutions per period).

## 4. The sets

### 4.1 Common rules

- **Streams:** `numpy.random.default_rng([20270104, k])`; row i of a stream is its i-th call `random(width)`. A longer list has the shorter list as its beginning.
- **Lists are served by checksum.** The pipeline reads the stored list files below and refuses a file with another SHA-256 (`r4f_lists.records_checked`); it builds no record again. A rebuild of all eight lists on this machine gave the stored bytes (`results/131_round4_families/rebuild_check.json`); on another machine this was not tried.
- **Selection: a walk in draw order with quotas (P3 6.1).** An orbit is taken into a group that has a quota while that group is not full. The walk stops at the earliest candidate at which every quota that is waited for is full. A group with a search limit L is waited for only among the earliest L candidates; its orbits met before the walk stops are still taken. If the list ends first, the set consists of the orbits taken. No filter on labels.
- **Stage 1 after the freeze** puts every walked candidate in one group from the orbit alone: in scope; short horizon; linearly stable and out of scope otherwise; linearly unstable; undecided; not closed; not built; preparation failed; prediction failed.
- **The selection is blind neither in its length nor in its membership (E25-8; PL-3).** Labels and scope flags of every closed candidate were computed and stored before the freeze to size the lists (`results/131_round4_families/labels/`, `SELECTION_NOT_BLIND.md`). They fix which candidates each walk takes. Anyone who reads them knows the test orbits before the freeze, with their masses, periods, stability angles and Krein signs. No measured radius and no predicted radius of a test orbit exists.
- **Exclusions,** each to a relative 1e-9, checked again for this lock (section 13): no candidate of any list has the three masses of one of the 259 orbits of `results/130_round4_design/families/all_orbits_with_stability_computed.csv`; no two of the eight lists share a mass triple; N1, N2 and N3 share no single light mass; K shares no (beta, q, e) with the 480 candidates of the round-3 list of set L, its 8 pilot orbits, 227 development entries, 912 grid points or the 136 stand-in draws of experiment 132; U4 shares no (q_in, q_out, X) with the 600 candidates of the round-3 list of set U, its 6 pilot orbits or 684 grid and edge points. No candidate had to be removed.
- **Every set is run through every stage, whatever the others gave** (N1: if it passes the gate).

### 4.2 The five sets

| | N1 | N2 | N3 | K | U4 |
|---|---|---|---|---|---|
| Family | co-orbital horseshoe orbits of one heavy and two light bodies | co-orbital orbits of the quasi-satellite type of one heavy and two light bodies | planetary-type prograde resonant orbits 2:1, 3:1, 3:2 of one heavy and two light bodies | elliptic Lagrange solutions | prograde hierarchical orbits (the family of set U of round 3) |
| Status (E25-3) | not seen; strongest claim | not seen; partial claim | extrapolation within the construction of set U; in no pattern | seen; control of the pipeline | seen; control for bar C |
| Labels | mu_in, mu_out, c = delta / (mu_in + mu_out)^(1/3), delta the difference of the two starting distances | m_in, m_out, signed eps_in | resonance, m_in, m_out, signed eps_in, two more signs | beta, q, e | q_in, q_out, X |
| Region | mu_in, mu_out log-uniform in [3e-5, 3e-4]; c uniform in [0.15, 0.60] | m_in, m_out log-uniform in [0.005, 0.05]; abs(eps_in) uniform in [0.25, 0.60]; sign at random | light masses log-uniform in [0.003, 0.03] (2:1 and 3:1) or [0.001, 0.006] (3:2); abs(eps_in) uniform in [0.02, 0.45]; three signs at random; draw i has the resonance number i modulo 3 of (2:1, 3:1, 3:2) | that of set L of round 3: beta uniform in [0.08, 1.25]; log10 q uniform in [-1.5, 0]; e uniform in [0.10, 0.60] | that of set U of round 3: q_in uniform in [0.20, 0.60]; q_out uniform in [0.20, 0.80]; X log-uniform in [3, 9] |
| Stream k; numbers per row | 11; 3 | 12; 4 | 13; 6 | 14; 3 | 15; 3 |
| Candidates listed; ids | 320; `r4n1-T0000` to `-T0319` | 400; `r4n2-T0000` to `-T0399` | 1,500; `r4n3-T0000` to `-T1499` | 300; `r4k-T0000` to `-T0299` | 200; `r4u4-T0000` to `-T0199` |
| Deciding quota | 64 in scope | 64 in scope and not hierarchical | 64 in scope | 32 in scope | 32 in scope |
| Linearly unstable: quota; search limit | 8; 320 | 8; 400 | 16; 100 | 8; 40 | 8; 160 |
| Also measured | | up to 16 in scope and hierarchical, taken when met before the walk stops, never waited for | | | |
| Ladder | rule of section 9 | rule of section 9 | rule of section 9 | 17 rungs (section 9.3) | 23 rungs (section 9.3) |
| Horizon list | earliest 8 deciding orbits, to 8,000 periods | earliest 24, to 32,000 | earliest 24, to 32,000 | none | none |

**List files and generators, with SHA-256.**

| Set | List file under `results/131_round4_families/lists/` | SHA-256 of the list | Generator under `experiments/131_round4_families/` | SHA-256 of the generator |
|---|---|---|---|---|
| N1 | `N1_test_records.json` | `@@SHA:results/131_round4_families/lists/N1_test_records.json@@` | `fam_n1_horseshoe.py` | `@@SHA:experiments/131_round4_families/fam_n1_horseshoe.py@@` |
| N2 | `N2_test_records.json` | `@@SHA:results/131_round4_families/lists/N2_test_records.json@@` | `fam_n2_quasisatellite.py` | `@@SHA:experiments/131_round4_families/fam_n2_quasisatellite.py@@` |
| N3 | `N3_test_records.json` | `@@SHA:results/131_round4_families/lists/N3_test_records.json@@` | `fam_n3_resonant.py` | `@@SHA:experiments/131_round4_families/fam_n3_resonant.py@@` |
| K | `K_test_records.json` | `@@SHA:results/131_round4_families/lists/K_test_records.json@@` | `fam_k_lagrange.py` (imports the frozen `lagrange_family.record`) | `@@SHA:experiments/131_round4_families/fam_k_lagrange.py@@` |
| U4 | `U4_test_records.json` | `@@SHA:results/131_round4_families/lists/U4_test_records.json@@` | `fam_u4_prograde.py` (imports the frozen `unseen_family_pro.try_record`) | `@@SHA:experiments/131_round4_families/fam_u4_prograde.py@@` |

The generators of N1, N2 and N3 are those of the scout "families" with no change of arithmetic; on the scout's seeds they give the scout's stored probe orbits bit for bit (`scout_reproduction.json`). Shared code: `r4f_lib.py`, `r4f_kepler.py`, `r4f_shoot.py`, `r4f_lists.py` (section 16).

**Counted on the lists as built** (labels and scope flags only; `results/131_round4_families/COUNTS.md`; counted again for this lock from the label files). The walk positions hold if stage 1 after the freeze gives the labels stored now.

| | N1 | N2 | N3 | K | U4 |
|---|---|---|---|---|---|
| Built; closed; not closed; not built | 267; 165; 102; 53 | 325; 320; 5; 75 | 1,143; 1,135; 8; 357 | 300; 300; 0; 0 | 200; 200; 0; 0 |
| Linearly stable; in scope | 146; 114 | 298; 184 | 432; 327 | 55; 55 | 182; 182 |
| Deciding orbits in the list; ratio to the quota | 114; 1.78 | 162; 2.53 | 327; 5.11 | 55; 1.72 | 182; 5.69 |
| Linearly stable and out of scope (the rule is silent on them) | 32 | 114 | 105 | 0 | 0 |
| Linearly unstable in the list | 19 | 22 (all hierarchical) | 703 | 245 | 18 |
| Candidate at which the deciding quota is full | 155 | 152 | 311 | 195 | 34 |
| Candidate at which the linearly unstable quota is full | 160 | 199 | 26 | 10 | 102 |
| Candidate at which the walk stops | 160 | 199 | 311 | 195 | 102 |

In N2, 12 in-scope hierarchical orbits are met before the walk stops. In N3 the 327 in-scope candidates are 155 at 2:1, 73 at 3:1 and 99 at 3:2.

### 4.3 Status clauses (fixed text in every sentence of the set)

- **N1:** "co-orbital horseshoe orbits of one heavy and two light bodies in the 1:1 resonance, a family that is not a branch or a slice of a construction measured before, as far as the campaign could establish without a literature review; like the Lagrange family it has two light bodies sharing one orbit around a heavy body; the family passed a gate on pilot outcomes that concern the label and the numerics".
- **N2:** "co-orbital orbits of the quasi-satellite type of one heavy and two light bodies in the 1:1 resonance; members in which the two light bodies stay nearer to each other than the heavy body is to their centre of mass were left out of the deciding orbits by a geometric rule fixed in advance, because the design counted that end of the family with the construction of set H at other masses; in a part of the members left out the two light bodies swing about each other and do not revolve".
- **N3:** "resonant orbits of one heavy and two light bodies; an extrapolation within the construction of set U: for two of its three resonances the recipe is, as far as the campaign knows without a literature review, the recipe of set U at much smaller masses and smaller period ratios; set U took no part in fixing form R; the sign rule of form V was found on set U; the outcomes of set U were known when this test was designed". N3 has its own bars and sentence for both forms; it is never called a family that played no part and enters no pattern of section 6.
- **K:** "elliptic Lagrange solutions, a seen family on which the cap constant was tuned; a control of the pipeline, not a statement about transfer".
- **U4:** "fresh orbits of the prograde hierarchical family, development data since round 3 and the family on which the sign rule of form V was found; an in-family reading of the change of form, not a statement about transfer".
- **Every set:** one body holds at least 0.9 of the mass; one solver, one pipeline, one kind of agent; regions chosen with linear stability data in view. A result reaches systems of one heavy and two light bodies and no further.

Objections that go into the protocol's limits: those of TF 3.1 to 3.3, and for N1 that the set is a selection by numerical closure (section 14.2, point 1).

### 4.4 The N2 criterion "hierarchical member"

Text `experiments/131_round4_families/N2_HIERARCHY_RULE.md`, SHA-256 `@@SHA:experiments/131_round4_families/N2_HIERARCHY_RULE.md@@`; code `n2_hierarchy.py`, SHA-256 `@@SHA:experiments/131_round4_families/n2_hierarchy.py@@`. In clear:

1. Bodies 1 and 2 are the two light bodies, body 3 is the heavy body. The orbit is integrated over one period T at tolerance 1e-18 and sampled at the 4,097 times t_k = k T / 4,096, k = 0 to 4,096.
2. d_in(t) = |r_1(t) - r_2(t)|. d_out(t) = |r_3(t) - c_12(t)|, with c_12 the centre of mass of the two light bodies. h = the smallest sampled value of d_out / d_in.
3. **The member is hierarchical when both hold:** (a) the two light bodies are the close pair, that is, of the three pairs the pair (1, 2) has the smallest value of its largest sampled separation; (b) h > 1, a strict inequality.

The rule reads the masses, the starting state and the period, and nothing else. It was fixed and tested on the scout's probe orbits before the labels of the N2 candidates were computed, and was not changed afterwards. The threshold 1 was not tuned; it is the inequality by which the round-3 generators of sets H and U accept a member. Stored beside the flag and deciding nothing: h; the flag "near the threshold" (|h - 1| < 0.05); the turning number of the light pair in the rotating frame.

**What the count showed (labels only).** Of the 320 closed candidates of the test list, 45 are hierarchical: 22 in scope, 1 linearly stable and out of scope, and 22 linearly unstable. Of the 22 in scope, 14 have a light pair that swings and does not revolve, and 8 a pair that revolves. The deciding candidates have h from 0.343 to 0.939; one in-scope candidate lies within 0.05 of the threshold (h = 1.0004, list position 335, beyond the end of the walk). **All 22 linearly unstable candidates of the list are hierarchical; all 275 closed candidates that are not hierarchical are linearly stable** (consequence for bar W: section 5, 4.5).

### 4.5 Strata (written in stage 1; reported, never deciding)

@@EMBED:### 2.4 Strata|## 3. Pilots@@

## 5. Bars, tolerance rule, uninformative sets, flags

Copied word for word from sections 4.1 to 4.8 of the design. The headings keep the design's numbers.

@@EMBED:## 4. Bars, words, patterns|### 4.9 Verdict words@@

**In clear, where the copied text points to another document.**

- **C0 (P3 3.6):** one radius for every orbit of the set, refitted on the test sample. With the rungs r_1 < ... < r_n the cuts are r_1 / 2, the geometric means of consecutive rungs, and 2 r_n; C0 is the cut with the most near pairs right over the deciding orbits, the smallest such cut on a tie.
- **Technical failures and abstentions (P3 7.7):** an orbit for which a planned neighbour has no result when its stage is over is a technical failure: left out of every statistic, listed, and counted towards the 10 % of condition 2. A neighbour that ends in an escape, a close approach, the step limit or an energy error above the limit is a result. A candidate for which the prediction code raises an error goes to the group "prediction failed" and the walk takes the next one. An abstention of a form on an in-scope orbit counts as wrong on every near pair of the orbit, and the orbit has no x; if a form gives no finite radius for more than 5 % of the deciding scored orbits, every bar of that form that is read on x counts as not met. Abstentions never make a set uninformative.
- **Intervals (P3 7.5):** 95 % percentile intervals from 10,000 resamples of orbits and of cells of neighbouring orbits; they are reported and decide nothing. The seeds and the cell coordinates of round 4 are fixed by the protocol; none reads a pilot outcome.
- **Large displacement (P3 6.8):** 1 when the median level shift (the sampler's correction divided by rho), over the 32 draws at the rung nearest the predicted radius in log distance (the lower rung on a tie), is above 0.05. Read per form.

**The bars at a glance** (the copied text above holds where the two differ).

| Bar | Read on | Statistic | Value | Read for |
|---|---|---|---|---|
| T1, size | N1, N2, N3 | abs(median x), censored radii entered as bounds (low and high median) | at most 0.25 | each form |
| T2, order, first form | N1, N2, N3 when the spread s of log10 rho_50 is at least 0.5 decades | (near pairs right of the form minus those of C0) / near pairs | at least +0.03 | each form |
| T2, order, second form | the same sets when s is below 0.5; registered only if simulation S1 supports it | half width of x / half width of log10 rho_50 | at most 0.80 | each form |
| T3, against the family's labels | N1, N2, N3 | (near pairs right of the form minus those of the opponent) / near pairs; the opponent is whichever of rule Q and rule N has more near pairs right on the set, rule Q on a tie | "ahead" from +0.03; "behind" to -0.03; "level" strictly between; the band may be widened only by the rule of S3 | each form |
| W | N1, N3, K, U4 with at least 8 linearly unstable orbits measured; N2 not testable | share of the (orbit, rung) pairs of the linearly unstable orbits with at least half of the neighbours regular | at most 0.10 | once per set |
| C | U4 | share of near pairs right of form V minus that of form R | at least +0.03 | once |
| Control check | K | abs(median x) over the deciding orbits with a radius inside the ladder | at most 0.20 | each form |
| H1 | N2, N3 | median of log10(rho_50 at 32,000 periods / rho_50 at 2,000) | at least -0.05 dex | once |
| H2, H3, H4 | N2, N3 | section 7 | no bar | |

## 6. Verdict words, sentences, patterns

Copied word for word from section 4.9 of the design. These are the fixed sentences; the script fills the brackets.

@@EMBED:### 4.9 Verdict words, sentences, patterns|## 5. The horizon part@@

## 7. The horizon part

Copied word for word from section 5 of the design.

@@EMBED:## 5. The horizon part|## 6. Protections and order of operations@@

**In clear, where the copied text points to another document.**

- **Runs (TF 5).** One run per neighbour to 32,000 periods (N1: 8,000) with the seed, rung and draw index of the main run, read at 2,000, 4,000, 8,000, 16,000 and 32,000 periods (N1: 2,000, 4,000, 8,000), by a copy of the frozen run function without its block of spectral lines, which label v2 does not read; that copy goes on the freeze manifest.
- **H2 and H3, the sentences of SH 4.5.** With N1 the net number of regular neighbours lost between 2,000 and 8,000 periods (regular at 2,000 and not at 8,000, minus the reverse), summed over the planned rungs of the scored orbits of the families that enter, and N2 the same between 8,000 and 32,000 (these two letters are counts here, not sets):
  - shrinking: "Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]): the losses shrank over the horizons measured. They did not stop." If N2 is 0 the last sentence reads "None was lost in the last step."
  - not shrinking: "Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]): the losses did not shrink over the horizons measured. The measurements give no ground for a statement about horizons longer than 32,000 periods."
  - not decided: "Horizon, trend: the net number of regular neighbours lost between 8,000 and 32,000 periods was [N2], against [N1] between 2,000 and 8,000 (ratio [q], 95 % interval [lo, hi]): the interval holds 1, and whether the losses shrink was not decided."
  - H3: "Horizon, inner region: of [n] neighbours at no more than half of the measured radius that were regular at 2,000 periods, [k] were not regular at 32,000 periods."
- The extrapolation sentence of SH 4.5 is not registered and is not printed among the fixed sentences.

## 8. The pilot plan

### 8.1 Pilot lists

| Family | List file under `results/131_round4_families/lists/` | SHA-256 | Stream k | Candidates (plain + edge) | Closed; in scope; linearly unstable |
|---|---|---|---|---|---|
| N1 | `N1_pilot_records.json` | `@@SHA:results/131_round4_families/lists/N1_pilot_records.json@@` | 21 | 56 + 56 | 58; 38; 10 |
| N2 | `N2_pilot_records.json` | `@@SHA:results/131_round4_families/lists/N2_pilot_records.json@@` | 22 | 40 + 40 | 65; 40 (36 not hierarchical); 8 |
| N3 | `N3_pilot_records.json` | `@@SHA:results/131_round4_families/lists/N3_pilot_records.json@@` | 23 | 120 + 120 | 179; 56; 113 |

K and U4 have no pilot: their ladders come from round 3, and no neighbour of a K or U4 candidate is run before the freeze.

**The pilot orbits by rule** (`results/131_round4_families/pilot_selection.json`, SHA-256 `@@SHA:results/131_round4_families/pilot_selection.json@@`; formed again for this lock from the label files, with the same result). The walk is in the order of the list file (plain draw 0, edge draw 0, plain draw 1, ...). It takes the first 8 deciding orbits from plain draws, the first 8 from edge draws and the first 2 linearly unstable orbits, and stops at the earliest candidate at which all three groups are full: after 51 candidates in N1, 40 in N2 and 74 in N3. In N2 the in-scope hierarchical orbits met before the stop, at most 4, are measured as well; there are 2. **The two gate orbits of N1** are the two in-scope orbits taken earliest in walk order: `r4n1-E000` (33.3 revolutions per period) and `r4n1-P001` (47.3). Pilot orbits are seen afterwards and belong to no test list; no test list shares a mass triple with a pilot list.

### 8.2 Pilot orbits and what a pilot may compute

@@EMBED:### 3.1 Pilot orbits|### 3.3 The two-orbit horseshoe gate@@

### 8.3 The horseshoe gate, its criteria and its consequence

@@EMBED:### 3.3 The two-orbit horseshoe gate|### 3.4 The ladder rule@@

**The agreement test of the excursion sampling, in clear (criterion b; E25-6; PL-7).** For every neighbour of the gate orbits two labels are formed from the same run or from two runs of the same neighbour (same seed, rung and index). Label A is label v2 as frozen, from the frozen worker unchanged: the excursion of the neighbour and its linear excursion are taken over 16 sample times per period. Label B is the same label with one change: both excursions are taken over n sample times per period, equally spaced, n = 16 x ceil(R), where R is the number of revolutions of the light bodies about the heavy body in one period, the entry `given.build.revolutions_per_period` of the stored record (33.28 and 47.34 for the two gate orbits, so n = 544 and 768). The sample times of label A are among those of label B. The thresholds, P* and the reference shape curve are those of label A. The test counts the neighbours for which label A and label B differ at 2,000 periods. **Limit: 2 %.** On the two gate orbits (768 neighbours) the gate fails with 16 or more; on the 16 in-scope pilot orbits (6,144 neighbours) the set fails with 123 or more. **Consequence, fixed now:** set N1 is not run; the protocol and the report say so with the count; nothing is said about the horseshoe family; no part of the label, the scope or a bar changes. Label B is a diagnostic of the pilot and is never the label of a test.

## 9. The ladder rule

### 9.1 In a form that a script applies to the pilot outcomes

Input, per family F of N1, N2, N3: for each of the 16 in-scope pilot orbits (N2: not hierarchical) that has a result at every one of its planned pilot neighbours, the measured radius rho_50 and its code (0, -1, +1) by section 3.4, read at 2,000 periods on the pilot ladder with 16 neighbours per rung. A pilot orbit with a planned neighbour without a result is left out and counted.

1. **Grid.** g_j = 10^(-j/4) rounded to three significant digits, for j = 1 to 24: 0.562, 0.316, 0.178, 0.1, 0.0562, 0.0316, 0.0178, 0.01, 0.00562, 0.00316, 0.00178, 0.001, 0.000562, 0.000316, 0.000178, 0.0001, 5.62e-05, 3.16e-05, 1.78e-05, 1e-05, 5.62e-06, 3.16e-06, 1.78e-06, 1e-06. The pilot ladder is all 24 values.
2. Let I be the radii with code 0. If I is empty, the test ladder of F is the pilot ladder, and the rule ends.
3. a = the smallest and b = the largest value of I.
4. **Lowest rung.** If any pilot radius has code -1: 1e-06. Otherwise the largest g_j with g_j <= a / 10; if there is none, 1e-06.
5. **Top rung.** If any pilot radius has code +1: 0.562. Otherwise the smallest g_j with g_j >= b x 10^0.75; if there is none, 0.562.
6. **The test ladder of F** is every g_j from the lowest rung to the top rung, both included.
7. Comparisons are in double precision on the rounded grid values. No other quantity enters: no level shift, no share at a rung, no label of an orbit, no cost.

The script prints, and the protocol's ladder table carries, with no effect on the ladder: the 16 radii and codes; per rung the median level shift of the pilot draws, and the lowest rung at which it exceeds 0.05 (MD-5).

### 9.2 As the design words it

@@EMBED:### 3.4 The ladder rule|### 3.5 Cost rules@@

### 9.3 The two ladders that no pilot sets

- **K: the ladder of set L of round 3, 17 rungs:** 1e-05, 1.78e-05, 3.16e-05, 5.62e-05, 0.0001, 0.000178, 0.000316, 0.000562, 0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0562, 0.1.
- **U4: the ladder of set U of round 3 from 1e-4, 23 rungs:** 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00422, 0.00562, 0.0075, 0.01, 0.0133, 0.0178, 0.0237, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562.

## 10. Cost rules and the order of cuts

@@EMBED:### 3.5 Cost rules and the order of cuts|## 4. Bars, words, patterns@@

**The projection as a formula (CPU hours).** With c_F the mean CPU seconds of a pilot run of family F at 2,000 periods on the rungs of its test ladder (all pilot runs of the family, runs that end early included), R_F the number of rungs of its test ladder, and n_F the orbits that the walk takes by the stored labels (72 for N1; 84 for N2: 64 deciding, 12 hierarchical, 8 linearly unstable; 80 for N3; or fewer after a cut):

- main_F = n_F x R_F x 32 x c_F / 3,600 for N1, N2, N3; main_K = 3; main_U4 = 6.5;
- re-check = 0.13 x (the sum of the five main terms);
- long_F = (orbits of the horizon list of F) x 6 x 32 x c_F x 16 x 1.3 / 3,600 for N2 and N3, and x 4 x 1.3 in place of x 16 x 1.3 for N1;
- stage 1 and second code = 5;
- projection = the sum of all terms.

If the projection is above 200, cut 1 is applied and the projection formed again, then cut 2, and so on, until it is at or below 200 or the five cuts are spent. A cut changes the term it concerns and nothing else (cut 2 removes main_U4 and its share of the re-check). The second decision point, after the main runs and before any long run, uses the measured CPU time of the main runs in place of the projected main terms and the plan files in place of the long terms; only cuts 1 and 3 can still be applied there.

The plan before the pilots, from step counts and not from measured runs (design 8.1): 158,720 main runs, 19,840 re-check runs, 10,752 long runs, 1,344 long re-check runs; about 166 CPU hours, of which N1 main is about 57; wall time at the measured 8.4 CPU hours per hour, 20 to 24 hours.

## 11. Simulations still to be run, and the rule under which one may change a band or a word

None of S1 to S9 has been run. They use development data and made-up tables only, never a pilot outcome and never a test orbit.

@@EMBED:## 7. Simulations required before the freeze|## 8. Budget and development steps@@

**Every change made under this rule is listed in the freeze manifest with its reason and the checksum of the simulation output.** The only registered numbers that a simulation can move are the band of T3 (to 0.04, 0.05, 0.06 or 0.08, or the withdrawal of the words "ahead" and "behind") and whether the second form of T2 is registered. The bar values 0.25, +0.03 (T2), 0.80, 0.10, +0.03 (C), 0.20 and -0.05 do not move after this lock.

**Also still to be done before the freeze, none of it reading a pilot radius:** the independent second code, written from the rule text alone, run on the 855 development orbits and the 24 stand-in orbits with the text's directions and with its own, which fixes the tolerances T_text and T_own by the rule of section 5 (4.8); the pipeline with its rehearsal on development stand-in sets and made-up tables for every row of the word and pattern tables; the fixed readings of section 5 (4.6); the protocol; three adversarial reviews and their repair; the audit of entry 25, decision 11.

## 12. Where the rest of the design stands

The order of operations after the freeze, the seals, the deviations, the budget table, what the report may say per outcome and what the rule is silent on are sections 6, 8 and 9 of `notes/19_round4_design.md`, which this lock covers by its checksum. Two points of them are repeated here because they concern what may be computed before the freeze:

- **Allowed and logged as such (E25-8):** the prediction code may be run on pilot orbits with every radius discarded inside the worker; only "ran" or "raised an error" and the CPU time leave it.
- **A candidate radius of a test-family orbit computed and kept before the freeze is a deviation** (design 6.4).

## 13. Everything computed so far on orbits of the test families

Stated for the audit of entry 25, decision 11. "Blind quantities" means: the orbit with its period, closure error, turning numbers and pair distances; for a closed orbit the verdict of the frozen labeller A with its margin, the stability angles and Krein signs, the largest multiplier modulus, the twist status with its error estimates (the twist matrix is formed inside the frozen function and discarded there), K and m of the primitive orbit, the scope flags at 2,000 periods, the integration steps per period.

1. **The scout's 259 orbits** (`results/130_round4_design/families/all_orbits_with_stability_computed.csv`; by tag: 84 `explore`, 6 `explore_chs_above_bound`, 5 `explore_horseshoe`, 22 `probe_chs`, 45 `probe_coq`, 22 `probe_dsr`, 27 `probe_ehp`, 48 `probe_pmr`). Blind quantities only. They are excluded from every list by their masses.
2. **The eight candidate lists of experiment 131: 3,152 candidates.** Records were built for 2,577 (2,422 closed, 155 not closed); 575 were not built. Blind quantities were computed and stored for the 2,422 closed candidates, and for N2 the hierarchy flag with the quantities it is formed from. The 155 records that are not closed have a stored record and no label.
3. **Counts and selections formed from those labels:** `counts.json`, `COUNTS.md`, `pilot_selection.json`. The lengths of the lists were set with them in view; the N1 pilot list was lengthened once.
4. **Stand-in orbits of the family of control K** (experiment 132; elliptic Lagrange solutions with light masses; none is a candidate of K): 136 draws with a linear stability label; for 24 of them both forms, rho_S2 and the flags were computed. They are development orbits of a seen family; 66 of the 136 draws lie inside the region of K, and none equals a candidate (nearest at 0.020 in the unit box of the region).
5. **For this lock:** the label files were read and counted; the draws of all eight lists were formed again from the streams and regions and compared with the list files; the checks of experiment 131 were run again, which rebuild eight candidates of every list and put one record of every list through the frozen preparation (blind quantities already stored). Nothing new was computed on a candidate.

**What does not exist for any candidate or pilot orbit of N1, N2, N3, K or U4, by anyone, as far as the files show:** a neighbour run; a draw of the neighbour sampler; a candidate radius (rho_geo, rho_res, E_perp, rho_S2, P_R, P_V or another). The list and label files hold no field of such a kind (every field name was listed and read; section 15 says how far this search reaches).

**Known from the stand-ins, and bearing on N1.** On the 12 stand-in Lagrange orbits with light masses of 3e-5 to 3e-4, the masses of list N1, the cap 1.41 / E_perp is 20 to 40 times below rho_geo and rho_res, so that the two forms are one number there. Those 12 are out of scope, and no neighbour of a stand-in was run. If horseshoe orbits behave alike, forms R and V are one number on N1, the clause of 4.7 applies to the whole set, and T1 on N1 tests the constant 1.41 at masses far below those it was tuned on. Nothing was computed on N1 to see this; it is reasoning from another family.

## 14. Checks made for this lock, what they found, and what waits for the coordinator

### 14.1 Checks and corrections

| Check | Result |
|---|---|
| The merged design against the twelve decisions of entry 25 | Every decision has its place in the design (its section 10.1 was ticked again point by point). Two decisions of entry 25 disagree with each other on the order of cuts (decision 3: U4 "the first thing cut"; decision 10: the horizon list of N1 before it); the ordered list of decision 10 is followed |
| The design against the 14 points of the sceptical judge and the 16 points of the owner-side judge | Every point has its place. Where the two judges differ (order of cuts; horizon orbits of U4; which form is named), entry 25 decides and the design follows entry 25 |
| Regions, streams, list lengths, ids: the generator code and the list files against the design | Equal. Every candidate of all eight lists was formed again with numpy alone from `default_rng([20270104, k])` and the regions of section 4.2; all 3,152 agree with the list files to a relative 1e-13 |
| Quotas against the counted lists | Every quota can be filled inside its search limit (table of section 4.2) |
| The rule text against the design | Both forms, their lines, fractions, cap, cloud and second cloud are defined as the design names them |
| The library against the rule text (both read; the 21 checks run) | 21 of 21 pass (76 s). The steps R4-1 to R4-13 and the cases of section 4.2 of the text were read beside the code. One difference in a case that no prepared orbit can reach (section 14.2, point 3) |
| The 65 tests of experiment 131 | 65 of 65 pass (220 s) |
| Exclusions and shared masses, run again without writing, and a second time with code of this lock | No candidate has the masses of one of the 259 orbits (nearest at a relative 0.0046; 0.0033 when mass triples are normalised and sorted); no two lists share a mass triple; N1, N2, N3 share no light mass at 1e-9 (the nearest pair, one mass of N2 and one of N3, differs by a relative 1.1e-08, as chance gives among 800 by 3,000 masses); K and U4 share no parameters with the lists named in section 4.1. The stored `exclusions.json` is reproduced exactly |
| Stored checksum lists | `LISTS_SHA256.txt` and `experiments/132_round4_rule/SHA256.txt` hold for every file they name. `ROUND3_FREEZE_MANIFEST.txt` holds 93 of 93; the manifest of experiment 080 holds 35 of 36, the 36th being `PROTOCOL.md`, as `LOGBOOK.md` records |
| Anything stored for a candidate beyond orbit, linear quantities and scope flags | No. Every field name of the 8 list files, 8 label files and 16 log files was listed; none holds a radius, a share, a neighbour or a sampler draw. The words "radius" and "neighbour" occur in them only inside the status line that says there is none |
| Any neighbour integrated in experiments 131 and 132 | No record of one. Neither folder calls the neighbour sampler, the neighbour worker or the radius function. No folder under `results/` other than 131 and 132 was written after entry 25 |
| No file of experiments 131 and 132 changed while these checks ran; no bytecode folder was written | Held (95 files compared by checksum before and after) |

**Corrections and clarifications made to the design for this lock** (its section 10.3 gives the reason of each).

| # | What |
|---|---|
| PL-1 | "Not closed" is decided on the generated record, as the lists were built; the designs said "after the frozen preparation". **Open: section 14.2, point 1** |
| PL-2 | Exclusions stated as implemented (by mass triple; the lists compared; what was not compared) |
| PL-3 | What is stored per candidate; the selection is blind neither in length nor in membership |
| PL-4 | U4 has 200 candidates; the in-scope hierarchical group of N2 is never waited for; the counted walks; bar W counts no hierarchical member, so that it is "not testable" on N2, with a sentence of its own |
| PL-5 | The status clause of N2 reworded; the hierarchy rule stated as implemented |
| PL-6 | Order, lengths and edge rule of the pilot lists; the gate orbits by rule |
| PL-7 | Whole-number limits of the gate; the number of samples of the diagnostic label; criterion b a second time on the 16 in-scope pilot orbits |
| PL-8 | Grid values rounded to three significant digits; the case of no pilot radius inside the pilot ladder |
| PL-9 | What the mean cost is taken over; the reading of "the first thing cut"; a sentence for a part that was cut |
| PL-10 | The outcome of T1 per evaluation; uninformative condition 3 is read on evaluation 1 |
| PL-11 | Bar C and the control check on K can be "not decided"; the sentence of C states the difference and the word; the K statistic is that of bar L1 of round 3 |
| PL-12 | The continuity figures of the final table (0.010; 23.7 %) |
| PL-13 | A seed-2 cloud without a value: evaluation 5 uses the seed-1 radius, and the orbit is flagged |

### 14.2 What waits for the coordinator

**1. Closure of horseshoe records (can change which orbits are pilot and test orbits of N1).** Both designs said that a record is used if it closes to 1e-12 after the frozen preparation, whose own refinement repaired 2 of 6 such records in the scout's probe. The lists as built decide on the generated record and hand no record above the bound to the frozen preparation. This concerns 102 of 267 built candidates of the N1 test list (47 of them among the earliest 160, where the walk stops), 38 of 96 built candidates of the N1 pilot list (21 among the earliest 51; the first candidate of the pilot list is one of them), and 5 and 8 test candidates of N2 and N3. The loss is uneven: 60 of 100 built N1 candidates with c below 0.30 against 13 of 85 with c above 0.45. This lock is written for the lists as built (PL-1). To follow the designs instead: put the 155 records that are not closed through the frozen preparation with the blind chain (`label_lists.py` reads only the block `records` of a list file; it would have to read the block `not_closed` as well and keep the rows whose state meets the bound after the preparation), let `r4f_lists.records_checked` serve those records, form `counts.json` and `pilot_selection.json` again, and write this lock again. No list file would change. A third way, a polishing step in the generator or a bound relative to the period, changes the generator and every N1 list. **Until this is decided the gate orbits are not fixed, and no pilot neighbour should be run.**

**2. Bar W on N2 is "not testable", known now.** All 22 linearly unstable candidates of the N2 list are hierarchical members, and entry 25, decision 3, puts hierarchical members in no verdict (PL-4). The other reading, W on N2 read on those orbits, would rest a verdict of a not-seen set on the end of the family that the design counts with the construction of set H.

**3. One difference between the rule text and the library.** Case 1 of section 4.2 of `RULE_TEXT_ROUND4.md`: a missing entry of the preparation row makes both forms abstain. `r4_rule.py`, in `check_inputs` and in `phase_data`, reads a missing or empty `orb.relative_rotation` as 0. The frozen preparation always writes that entry as a number, so no prepared orbit can meet the case and no predicted radius depends on it. To make them agree, either the text says "a missing rotation is read as 0", or the two places of the library read `orb["relative_rotation"]` without a default. Either change alters a checksum of section 2 and has to stand in the freeze manifest with its reason.

**4. Decisions of the merged design that entry 25 does not cover, taken into this lock as written** (design 10.2): the mark for transfer admits one set when the other was not run or is uninformative for a reason no form can influence (MD-1); level shifts move no rung (MD-5); the ceiling of 200 CPU hours (MD-6); the sealed second-code prediction follows the text with seed 1 (MD-7); the thresholds of the simulation rules, 0.80, 0.05, 0.70, the band ladder 0.04 to 0.08 and the clause window 0.00 to +0.06 (MD-9), which a statistician has not read.

**5. Gate criterion (d)** asks for an energy error of every regular neighbour below 1e-10, ten times stricter than the label's own limit of 1e-9, on runs of 67,000 and 95,000 revolutions (the two gate orbits). It is TF's criterion, unchanged, and both judges let it stand. Set N1 can be lost on it alone.

**6. The pilot copy of the worker** that forms label B (section 8.3) does not exist. Whether the frozen worker can be copied with a denser sampling of both excursions at small cost was not examined. The definition of n in section 8.3 is this lock's (PL-7).

**7. The clause of N2 and its hierarchy rule (PL-5).** A division by the turning number of the light pair would set apart 8 in-scope candidates and not 22. The turning number is stored, so the report can show both divisions; the registered division is that of section 4.4.

**8. What the seal covers.** In round 3 the checksum of the preparation rows did not cover `twist.omega`, `twist.sigma`, `twist.tau`, `twist.action_unit`, K and m. The pipeline of round 4 has to say whether its seal does.

**9. Weakly linearly unstable negative controls.** Among the eight linearly unstable orbits that the N1 walk takes, one has a largest multiplier modulus of 1.003; among the sixteen of N3 one has 1.030. Round 3 saw orbits of this kind keep a share of 1/2 or more at single rungs (P3 10.7). Bar W enters the test with no development estimate of its chance (S9).

**10. The expectation about the cap on N1** (section 13, last paragraph): whether the protocol states it beside the stratum is the coordinator's choice. It changes no bar.

## 15. What was not checked

- No neighbour was run and no orbit of a test family was integrated for this lock, other than inside the checks of experiment 131 named in section 13, point 5. No simulation was run. No second code exists.
- The fixed sentences were read for this lock by one agent, once, against the word and pattern tables. No script has yet filled them; the pipeline rehearsal with made-up tables for every row is the first check that they cover every case.
- The library was compared with the rule text by reading and by its own 21 checks. Eight of the 24 undefined cases of the text were not run through the whole prediction (cases 6, 9, 10, 15, 17, 22, 23, 24), as `rule-library` reports.
- The search for stored radii and neighbour records covered the folders `experiments/131_round4_families`, `experiments/132_round4_rule`, `results/131_round4_families` and `results/132_round4_rule`, and the modification times of the other folders under `results/` and `experiments/`. It did not read the scratch folders of other agents or anything outside the campaign folder.
- The round-3 report was read in its section 1 and by its headings; protocol 3 in its sections 3.5, 3.6, 4, 5, 6.1, 6.8, 7.5, 7.7, 8.6 and Appendix A; the scout reports in the sections that the design cites. The frozen label and sampler code were read only where the excursion is sampled.
- Whether the frozen neighbour run and label v2 can be used on a horseshoe orbit, and what a run costs, is not known; the gate is there to find out. The plan figure of 57 CPU hours for N1 is scaled from step counts.
- Whether a candidate that is linearly stable or linearly unstable by a margin of a few 1e-6 (N1 has such candidates) keeps its side in higher precision was not checked. Labeller B was not run.
- Statements about how the families relate to families of the literature are the scouts', from memory, not checked against a source.
- Byte-equal rebuilds and equal numbers of the library were shown on this machine and environment only.
- No git command was run. `RFI_UNSEAL_LOCKBOX` was never set; nothing under a `sealed/` folder was opened; no loader file was run as a program. Written by this task: this file, `PREPILOT_LOCK_ROUND4.sha256`, the corrections to `notes/19_round4_design.md`, and scratch files outside the campaign folder.

## 16. The files this lock covers

@@TABLE@@
