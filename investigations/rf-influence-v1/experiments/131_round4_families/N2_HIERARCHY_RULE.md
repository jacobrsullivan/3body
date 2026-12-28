# Set N2 of round 4: the rule "hierarchical member"

*Written 27 December 2026 by an AI research agent (task label `generators`) for the coordinator of the campaign `investigations/rf-influence-v1`. Status: DEVELOPMENT PHASE of round 4, before the round-4 freeze. This file fixes one rule; it is not a test result. Not reviewed by a mathematician. No claim of novelty is made. Paths are relative to the campaign folder. Units: G = 1.*

**When the rule was fixed.** On 27 December 2026, before any pilot of round 4, and at a time when no neighbour of any orbit of the family had been integrated and no candidate radius of any kind had been computed for any orbit of the family, by anyone. What was in view when it was fixed is listed in section 4.

## 1. Terms

- **Set N2; member.** Set N2 is the round-4 test set of co-orbital orbits of the quasi-satellite type: a heavy body of mass 1 and two light bodies on ellipses of one period about it, with opposite apses (`fam_n2_quasisatellite.py`). A member is one such repeating orbit, stored as a record (masses, starting positions and velocities, the period T, and the angle theta by which the whole system is turned after one period).
- **Bodies.** In every record of the set, bodies 1 and 2 are the two light bodies and body 3 is the heavy body.
- **Light pair; its separation; the distance of the heavy body.** The light pair is bodies 1 and 2. Its separation at a time t is d_in(t) = |r_1(t) - r_2(t)|. The distance of the heavy body is d_out(t) = |r_3(t) - c_12(t)|, where c_12 is the centre of mass of the two light bodies.
- **Close pair.** Of the three pairs of bodies, the pair whose largest separation over one period is the smallest.
- **Hierarchical (in the sense of this rule).** Two bodies stay nearer to each other than the third body is to their centre of mass, at every time of the period.
- **Deciding orbit of set N2.** An orbit of the set that is in scope (the five conditions of `PROTOCOL_ROUND3.md` section 4) and not hierarchical. Hierarchical members in scope are measured, reported apart, and enter no verdict (`LOGBOOK.md` entry 25, decision 3).

## 2. The rule

The orbit is integrated over one period T with the campaign's integrator (`rfi.dynamics.propagate`, tolerance 1e-18) and sampled at the 4,097 equally spaced times t_k = k T / 4096, k = 0 to 4096.

h = the smallest value of d_out(t_k) / d_in(t_k) over the samples.

**A member of set N2 is hierarchical when both conditions hold:**

1. the light pair is the close pair, with the largest separations taken over the samples;
2. h > 1.

Otherwise it is not hierarchical. The threshold is the number 1, with a strict inequality. The rule reads the masses, the starting state and the period, and nothing else: no stability quantity, no scope flag, no neighbour, no radius.

Implementation: `n2_hierarchy.hierarchy(record)`; the constants are `N_SAMPLES = 4096`, `THRESHOLD = 1.0`. With 8,192 samples the flag is the same and h moves by less than 1e-5 on the twelve probe orbits tried (`test_r4_families.py`).

**Reported beside the flag for every closed candidate, deciding nothing:**

- h;
- the flag "near the threshold": |h - 1| < 0.05;
- the smallest d_out divided by the largest d_in (the stricter reading of section 3, point 2);
- the turning number of the light pair in the rotating frame of the record: the number of turns that the line from body 2 to body 1 makes in one period, minus theta in turns, rounded to a whole number. It is 0 when the line swings without going round (the quasi-satellite type), and -1 or another whole number when the two light bodies revolve about each other;
- whether the light pair and the heavy body turn in opposite senses in the inertial frame.

## 3. How the rule and its threshold were chosen

1. **Where the rule comes from.** It is the criterion of the scout "families" (`experiments/130_round4_design/families/f_lib.py`, function `describe`, field `hierarchical`), applied to the light pair. Design "transfer first", section 3.2, names that function as the criterion of set N2, and `LOGBOOK.md` entry 25, decision 3, takes it over. I did not design a new rule; I fixed the wording, the sampling and the threshold of the existing one.
2. **One difference between the design text and the scout's code, and how I settled it.** The design text says that the heavy body stays farther from the centre of mass of the pair "than the largest separation of the pair": the smallest d_out against the largest d_in. The scout's code compares d_out and d_in at the same time: the smallest value of the ratio. The second is the weaker condition. I took the code's reading, for two reasons: the count "4 of the 19 in-scope probes" in the design, in the judgements and in the logbook was produced by the code; and the inequality d_out / d_in > 1 at every sampled time is the one by which the generators of sets H and U of round 3 accept a member (`unseen_family.py` and `unseen_family_pro.py`, function `_identity`, field `min_outer_over_inner_distance`), so the rule asks of the light pair what the construction of set H asks of its inner pair. On all 35 built probe orbits the two readings give the same flag. The stricter quantity is stored for every candidate, and `COUNTS.md` says on how many candidates the two readings differ.
3. **The threshold was not tuned.** The number 1 is the one of the identity check named in point 2. It was not placed by looking for a gap in the probe values. The probe values are continuous across it: among the 19 in-scope probes, the four largest values of h below 1 are 0.685, 0.802, 0.809 and 0.909, and the values above 1 are 1.042, 1.057, 1.150 and 2.079. The rule therefore cuts a smooth family at a conventional place, as the design says in its list of objections to set N2.
4. **Test on the scout's probe orbits** (`results/130_round4_design/families/probe_coq.jsonl`; `test_r4_families.py::test_n2_criterion_on_the_probes_of_the_scout`). Of 40 draws, 35 gave an orbit. The rule gives the scout's flag for 35 of 35. Six probes are hierarchical: numbers 002, 007, 024 and 026, which are linearly stable and in scope, and numbers 011 and 033, which are linearly unstable. So 4 of the 19 in-scope probes are hierarchical and 15 are deciding orbits, as the design counts them.
5. **A rule by turning numbers was considered and not taken.** Of the four hierarchical in-scope probes, only number 002 has a light pair that revolves (turning number -1 in the rotating frame); in numbers 007, 024 and 026 the line between the two light bodies swings and does not go round (turning number 0), with h between 1.04 and 1.15. A rule "the light pair revolves" would have no threshold, and it would call 1 of the 19 in-scope probes hierarchical, not 4. I did not take it, because decision 3 of entry 25 and both judgements accept the rule of the design, and the list length of set N2 was sized with its count. The turning number is stored for every candidate, so that the report can show the statistics of the set under both divisions. Whether the three probes with turning number 0 are "the construction of set H at other masses" in more than the geometric sense is an open point for the coordinator: read as an inner pair with an outer body, their nominal period ratio would be below 1 (my estimate from the turning numbers: about 0.07 to 0.12), far from the region of set H (1 to 8).

## 4. What was in view when the rule was fixed, and what was not

- **In view:** the probe table of the scout for the 40 draws of its stream (masses, eccentricity, pair distances, turning numbers, the scout's flag; the verdict of the frozen labeller, the stability angles and the scope flags). These are geometry and linear quantities. The 259 orbits of the scout are excluded from every list of round 4.
- **Not in view when the constants were written:** the labels and scope flags of the round-4 candidates of set N2. They did not exist when the threshold and the sampling were written into `n2_hierarchy.py` and tested on the probes; the label step then computed the flag and the labels of the candidates in one pass. The threshold and the sampling were not changed afterwards.
- **Not in view, because it does not exist:** any neighbour run, any measured radius, any candidate radius (rho_geo, rho_res, E_perp, rho_S2, P, PU or another) of any orbit of the family.

## 5. What I did not check

- Whether h has a meaning for the dynamics near the orbit. The rule is geometric.
- Whether a hierarchical member of set N2 can be reached from a member of the family of set H by a continuous change of parameters. The statement of the design that this end of the family "is the construction of set H at other masses" is the scout's, from the turning numbers and distances of four probes; statements that link the family to known families of the restricted problem are, in the scout's report, from memory and not checked against a source.
- The value of h between the samples. The rule is defined on the 4,097 samples; a member whose true minimum falls below 1 between two samples by less than the sampling error would be flagged hierarchical. The flag "near the threshold" marks the members for which this could matter.
- The rule on a family other than N2. It is defined for records whose light bodies are bodies 1 and 2.
