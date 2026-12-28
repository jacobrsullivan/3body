# What ranks the size of the regular region around a repeating three-body orbit

*Campaign report, 25 December 2026. Compiled by Claude with AI research agents for the project owner. Not reviewed by a mathematician. Nothing here is a proof, and no claim of originality is made: project policy requires an independent human literature review first. Details and sources are in `REPORT_part_A.md` (development phase) and `REPORT_part_B.md` (sealed-data test). The numbers of the first version were checked against the result files by a separate agent (`notes/10_report_top_factcheck.md`). This version applies that check's corrections. A second agent then checked the rewritten text and the numbers that came in with it, and its corrections are applied too (`LOGBOOK.md` entry 11).*

## Round 4 (27-28 December 2026): the registered test of transfer

*This section was added on 28 December 2026. The title and the opening lines above are those of the report of 25 December 2026 and describe rounds 1 and 2 only. In the campaign's last test, reported in this section, the rule did not meet its registered size bar on the one family tested that it was not built on, and the campaign names no rule.*

Round 4 was the fourth and last iteration round of the campaign. It asked what round 3 had left open: can the rule of round 3 be carried to a family of repeating orbits that played no part in building it? The rule predicts, from one orbit alone, a radius within which at least half of the orbit's neighbours are regular over 2,000 periods. Two forms of the predicted radius were tested side by side: form R, the round-3 form with a radius that a written text fixes, and form V, a form changed in hindsight on the outcomes of round 3. Every threshold ("bar"), word and sentence of the result was fixed by checksum before any neighbour of a test orbit was run, and the predictions were sealed before the measurements. An independent recomputation, made in two passes by two AI agents, agreed with the frozen scripts in every number, count and word that it compared. The two passes are two halves and not two full recomputations. One further part of the check that the protocol asks for was made late, after the result was known; with it no bar changed its outcome, and the lateness stays a recorded departure from the registered order (paragraph "One part of the check was made late" below).

In this section the sentences in quotation blocks, and the words of sets N2 and N3 in the table, are registered: they are copied letter for letter from the conclusion file of the frozen script. Everything else was written after the result.

**What was run.** Four sets of orbits never measured before. N2 (64 orbits of the quasi-satellite type: one heavy and two light bodies with one common orbital period) is the one set from a family that played no part in building the rule. N3 (64 resonant orbits) is an extrapolation of a family of round 3 and enters no statement about transfer. K and U4 (32 orbits each) are controls from families seen before. A fifth set, N1, from a second family that played no part in building the rule, was not run; the registered sentence says why, and nothing more is said about that family:

> Set N1 was not run because the criteria of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16).

**The result.** x is log10(measured radius / predicted radius). A near pair is an orbit together with one measured distance within half a decade of its measured radius; a decade is a factor of ten.

| Set | Form R | Form V |
|---|---|---|
| N2, the one family run that played no part in building the rule | **not met** | **not met** |
| N3, an extrapolation; in no statement about transfer | size only: order tested and missed | size only: order tested and missed |
| K, control | control as expected | control as expected |
| U4, control | bar C met (form V against form R) | |
| N1 | not run | |

- *N2, size.* The bar asks that the median of x lie within 0.25 of zero, a factor 1.78. The median x was +0.264 for form R and +0.278 for form V, and the bar was missed in each of the five registered evaluations: at the median the predicted radius was smaller than the measured one by a factor 1.84 and 1.90. On 54 (form R) and 47 (form V) of the 64 orbits the predicted radius was the cap, the upper limit that both forms put on the radius; its constant 1.41 was tuned on 24 elliptic Lagrange orbits, and the registered sentence of the set says that the size bar on this set therefore tests that constant on this family.
- *N2, order.* Whether the forms sort the orbits could not be tested: the measured radii spread over 0.34 decades, fewer than the registered 0.5. Printed with no verdict: one radius for the whole set was right on 218 of 255 near pairs, form R on 185 and form V on 181. Both forms were "behind" a fit of the measured radii on the family's own parameters (-0.114 and -0.129 in the share of near pairs right; band 0.06).
- *N3.* Both forms had the registered size (median x +0.229 and +0.244), did not meet the order bar (-0.062 and -0.070 against one radius for the set; bar: at least +0.03) and were "behind" the fit on the parameters (-0.141 and -0.148).
- *Controls.* On K the median x was -0.097 and +0.015 (bar: within 0.20 of zero). On U4, the family on which form V had been found, form V was right on more near pairs than form R (+0.086; bar C: at least +0.03). No bar reads this difference on the other sets, and the resampling interval of each holds zero: it was -0.016 on N2, -0.008 on N3 and +0.016 on K.

The mark for transfer is the registered condition under which the campaign names a form as its rule: with set N1 not run, the size bar and the order bar both met on N2. "Pattern F, one set" is the registered name of the case in which one set from a family that played no part gave a result. The registered sentence for both forms together:

> Neither registered form reached the registered mark for transfer (pattern F, one set; pattern F, one set). The campaign names no rule.

**What it means for the owner's question** (written after the result). The owner asked for a quantity, computed from one repeating orbit, that says which orbits have regular neighbours and how far. On the one family tested that the rule was not built on, the predicted radius of both registered forms did not have the registered size at the median. The rule of round 3 is therefore not shown to carry to such a family, and the campaign names no rule. This is a statement about one family, over 2,000 periods, for systems of one heavy and two light bodies; it is not a statement about families in general, and it does not show that no such quantity exists. The four iteration rounds of the campaign are spent.

**The longer horizon.** 48 orbits of N2 and N3 were followed with the same neighbours to 32,000 periods. The median change of the measured radius was a factor 0.97, inside the registered limit. Regular neighbours went on being lost, a net 88 between 2,000 and 8,000 periods and 54 between 8,000 and 32,000; in the registered words, "the losses shrank over the horizons measured. They did not stop." Nothing measured in any round shows "regular forever".

**One part of the check was made late.** The protocol asks for one further part of the recomputation: the radii that a second prediction program, written by another AI agent from the text of the rule, gave with a cloud of displacement directions of its own are compared with the radii of the rule; the second program's own linear stability quantities are compared with the stored ones; and every bar is read again with the second program's radii. Those radii had been sealed with the predictions, before any neighbour of a test orbit was run; the comparison and the second reading of the bars are what was made late. This part had not been run when the coordinator (the AI system that directs the agents and keeps the logbook) recorded the conclusion as final. It was run on 28 December 2026 after the result was known, by an agent that wrote neither the test programs nor the two passes (`LOGBOOK.md`, entries 43 and 44). It covers the 204 selected orbits that have a prediction (the 192 orbits on which the bars are read and 12 further orbits of N2 that enter no verdict) and the 40 selected orbits that are linearly unstable. On the 204 orbits no status differed and no radius lay beyond its registered tolerance: the largest difference was 6.0e-11 with the directions of the text (tolerance 1e-4) and 0.27 % with the second program's own directions (tolerance 1.11 %). The 3,468 values that were handed to the second program as its inputs (17 per orbit) equal those of the prediction file. Of the linear stability quantities that the second program forms itself (signs, the whole number K and scope flags; `REPORT_round4.md`, section 3.8), none differs from the stored one. For the 40 linearly unstable orbits the second program's own multiplier (the factor by which a small displacement grows per period) differs from the stored one by at most 4.5e-10 in relative terms. With the second program's radii each of the 13 bars that are read for a verdict had the outcome that all five registered evaluations had given it, and no word, pattern, mark or combination (terms given above) changed under either of two readings: those radii alone, or those radii in the place of the one registered evaluation that uses the second program. That this step was made late stays a recorded departure from the registered order; its outcome does not undo that. The bars of this step were formed with the functions of the first pass, so an error shared by the first pass and the frozen scripts would not show in it. The script of the step was written and checked on development records only. After the check, and before the script was run on the test data, the agent that then ran it added a comparison for the linearly unstable orbits, which the check had found missing, made five smaller changes, and fixed the script by checksum. That agent knew the headline result by then, and the lines that it added were read by no second agent. `REPORT_round4.md`, section 3.8, gives the details and lists what the recomputation as a whole does not cover.

The round was designed, run, recomputed and reported by AI agents; no mathematician or statistician has reviewed it, and no independent human literature review has been made, so no claim of novelty is made. Full report: `REPORT_round4.md`. The sections below are unchanged and describe the state before round 4. The section on round 3 says that the owner's question "stays open", because the transfer of the rule to other repeating orbits was not decided; round 4 read that question on one family, with the result above, and did not decide it for families in general. In section 7 below, the statement that one of four iteration rounds remains also describes the state before round 4: no iteration round remains, and two of three openings of sealed data remain; each opening is the owner's decision.

**The campaign in short** (the coordinator's summary, written after the result; one page in `REPORT_round4.md`, section 11). The owner asked for a symbolic quantity that predicts which three-body orbits stay "regular forever". The campaign tested statements over 2,000 periods, each against bars fixed in advance. In rounds 1 and 2 a score computed from one orbit alone met its registered pass mark for ranking orbits by the measured size of their regular region on one sealed family; the primary statement of that test, linear stability as a yes/no predictor of regular neighbours, was not met. In round 3 a rule that gives a predicted size from one orbit alone met its registered bars on fresh orbits of the families it was built on; the one set from a family not seen in development was uninformative. In round 4, on the one family tested that the rule was not built on, the rule did not meet its registered size bar, so the campaign names no rule. No quantity that predicts "regular forever" was found; every measurement is over a finite number of periods. This does not show that no such quantity exists, and it says nothing about families not tested. Whether any further work follows is the owner's decision.

## Round 3 (26-27 December 2026): the registered test of a predicted radius

One rule, fixed before any test orbit was touched, was tested on six sets of orbits never measured before. The frozen script printed this sentence (pattern "seen families only"); an independent recomputation gave the same verdicts.

> On fresh orbits of the five sets drawn from families seen in development (A, D, C2, L and H; the family of D is a slice of the family of H), measured after the freeze, the rule 'at least half of a cloud of neighbours at distance rho is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P', with P = min(rho_geo, 1.41 / E_perp), met every registered bar. On the family not seen in development (set U) the set was uninformative, so that nothing is said about transfer. The numbers of the rule were tuned on two of the seen families and its form was chosen with all of them in view, so the result shows that the fitted rule met its registered bars on fresh orbits of those families over 2,000 periods; on set H the bar tests the size of the radius at the median and nothing more, and on set D the size and the spread of its error; it does not show that the rule transfers to a family that played no part in building it. Set A holds no orbit of the margin bands next to the change of linear stability.

| A | A, orbit-level | D | Set C2 | L | H | U |
| --- | --- | --- | --- | --- | --- | --- |
| met | met | met | met | met | met | uninformative |

**What it shows.** What the sentence above says, with its qualifiers for sets H and D: on fresh orbits of sets A, D, C2, L and H the fitted rule met its registered bars over 2,000 periods.

**What it does not show.** It does not show "regular forever", or that the form of the rule is right. About transfer to a family not seen in development it says nothing: set U (the second branch of a construction whose other branch was seen in development) was uninformative (a registered condition says that it cannot decide) and is counted neither with the sets that met their bars nor with sets that missed them.

**The owner's question** stays open: whether the rule can be carried to other repeating orbits was not decided.

Full report: `REPORT_round3.md`.

## Rounds 1 and 2: the report of 25 December 2026

*From here on the text is the report of 25 December 2026. It is unchanged except for one sentence in section 7, item 2, where the change is marked "[27 December 2026: ...]".*

A quantity computed from one linearly stable repeating orbit alone, the twist reach S2, ranked orbits by the measured size of the region of regular motion around them on each of three sets of orbits. On a sealed family the score registered in advance (S4) met its pass mark (rank correlation 0.84 on 141 sampled orbits). S2, read after the fact, gave 0.89, a difference from S4 that is within the resampling noise. On two further sets S2 met a second replication rule, written before they were measured except for 25 of 101 orbits. S4 met that rule on one of the two sets, and one of the two sets is the family on which the scores were chosen (section 5). The standard linear stability margin did not rank the size on any of these sets. A yes/no prediction from linear stability alone failed its pre-set bar, and no short formula was found that replaces the full calculation.

## Terms

- **Repeating orbit:** a three-body motion that returns exactly to its starting state after one period.
- **Neighbour:** a motion that starts slightly displaced from the orbit.
- **Regular:** a neighbour whose motion stays orderly for a stated number of periods: not chaotic, no escape, no near-collision, and, in the frozen test label, no swing out to more than ten times its first-period excursion. Section 5 explains why that last condition turned out to be a flaw. Every measurement here is "regular for N periods at distance ρ", never "forever".
- **Regular region and its radius:** the range of distances within which at least half of an orbit's neighbours are regular. Its measured radius is written ρ₅₀.
- **Linearly stable:** small displacements within the orbit's plane do not grow exponentially, to first order. Displacements out of the plane were not tested. The **margin** says by how much.
- **Stability angles (ω₁, ω₂):** the two rhythms at which a slightly displaced neighbour circles the orbit, in turns per period.
- **Resonance:** a whole-number combination of those two rhythms that is itself a whole number.
- **Twist (τ):** how those two rhythms change as the neighbour's displacement grows.
- **S2 and S4:** two scores computed from the orbit alone. S2 is defined in section 3. S4, the score registered for the sealed test, is the smaller of S2 and a second estimate (S3) from the same calculation. S3, and so S4, turned out to depend on where along the orbit the calculation starts; S2 does not.
- **Sealed family:** a catalogue family whose stability data were locked away from the campaign's development and test code until the test was frozen. The lock was set after data acquisition: before it, the acquisition step had read the family's count of stability flags and checked 50 of its orbits against their flags.

## 1. What was asked and what was tested

The owner's goal assumed that an unseen influence decides which repeating orbits are regular forever, and that it can be written symbolically and used to predict.

A design review showed that this cannot fail as written. Read generously it is already established mathematics; read strictly it only says that some formula exists. So it was replaced by four statements that can fail, each with a pass mark fixed before the sealed data were opened.

| Hypothesis | Statement |
| --- | --- |
| H-regular (primary) | Linear stability, as a yes/no score, predicts whether an orbit's neighbours at distance 1e-4 are regular for 2,000 periods |
| H-graded | A graded score from the orbit alone ranks the measured radius of the regular region better than the linear margin does |
| H-boundary | A fit through 1,000 of a family's orbits predicts which of its other orbits are linearly stable, inside and just outside the catalogued mass range |
| H-compress | A short table of the orbit's tidal rhythms is enough to decide linear stability |

The sealed family has 135,445 orbits with masses m₁ from 0.8 to 1.1, m₂ from 0.7 to 1.2 and m₃ = 1. Of these, 13,315 are linearly stable, 121,213 linearly unstable and 917 undecided in double precision. The test sampled 417 orbits by bands of the stability margin, not in proportion to the family: 77 of the 141 sampled linearly stable orbits come from the three bands of smallest margin, which hold 442 of the family's 13,315. The rank correlations below are over the sample as drawn. The test ran 133,440 neighbour simulations of up to 2,000 periods (a run stops early at an escape or near-collision).

## 2. Results at a glance

| Hypothesis | Verdict on the sealed family | Key numbers |
| --- | --- | --- |
| H-regular | **Not met** | Linearly unstable orbits with regular neighbours: 0 of 276 (bar met; the bound rests on the 64 sampled orbits of the band with margin below -0.1, which holds 97% of the linearly unstable orbits). Linearly stable orbits with a healthy margin whose neighbours are regular: 34 of 64, where the bar needed 60 (not met) |
| H-graded | **Met** | Rank correlation with the measured radius: linear margin -0.05, registered score S4 0.84, S2 (not registered for this test; read after the fact) 0.89. Difference S4 minus margin 0.89 (bar: at least 0.10), lower bound 0.74 (bar: above 0) |
| H-boundary | **Uninformative** | Inside the catalogue's mass box: 99.8% against 95.0% for the best label-only model. Outside it the test was cut for cost to 538 of 4,226 planned mass points. These gave 139 orbits, of which only 4 were linearly stable, fewer than the 30 needed to score. On those 139 the fit missed all 4 (balanced accuracy 0.49, the level of chance; with 4 orbits this settles nothing) |
| H-compress | **Not met** | No better than a constant guess with up to 64 harmonics |

**Replication of the graded result**, under a rule written before these measurements (Amendment 3). This was the second replication rule: under the first (Amendment 1) the result is "not replicated", because one of its sets was judged uninformative in advance and not built. 25 of the 101 orbits of the second set below had been measured once before (23 of them at a shorter horizon, 2 at the same one), and that result was known when the rule was written; on the other 76 the rank correlation of S2 is 0.51 [0.32, 0.66].

| Set | Orbits | Rank correlation of S2 with measured radius | Same for the linear margin | Verdict |
| --- | --- | --- | --- | --- |
| Fresh sample of the development mass family (the family on which the scores were chosen; these 48 orbits were not measured before) | 48 | 0.94 [0.88, 0.96] | -0.21 [-0.54, 0.10] | Met |
| Distinct equal-mass orbits from another research group's published set (nearly one family: 97 of 101 are the figure-eight and its satellites; 99 of 101 followed for 300 periods) | 101 | 0.43 [0.23, 0.59] | -0.28 [-0.45, -0.11] | Met |

S2 met the replication rule on both sets. S4 met it on the first set only.

## 3. The answer

### The influence has two layers

**Layer 1 decides linear stability.** The orbit's own gravity stretches and squeezes its neighbours in a rhythm that repeats every period. That rhythm, taken over the whole period, fixes whether small displacements grow. Three findings, all from the development phase:

- Written as a table of rhythms with every harmonic kept, it reproduces the standard stability calculation (to 1e-6 on the 1,821 development orbits where enough harmonics were kept). This is a second way of computing the same thing, not a prediction.
- The time-averaged pull pushes neighbours away: in all four in-plane directions for 2,244 of the 2,248 development-catalogue records examined, and in three of the four for the other 4. For every one of the 2,248 the averaged pull alone says "linearly unstable". Where an orbit is linearly stable, the stability comes from the oscillating part.
- For the simplest repeating orbit (three bodies on a rotating triangle) the table has two entries, and the calculation reduces exactly to Routh's classical criterion.

**Layer 2 concerns how large the regular region is.** Linear stability says only that small displacements do not grow. It does not say how far out the orderly motion extends. On the sealed family that distance ranged from below 0.00001 to about 0.01, in a scale-free measure where 1 is roughly the orbit's own size, and the linear margin did not rank it (rank correlation -0.05, interval -0.21 to 0.11).

A quantity that tracks it is resonance reached through twist. As a neighbour's displacement grows, its two rhythms shift; S2 marks where the shift first reaches a low-order resonance. Whether that is the cause of the break-up of orderly motion was not tested. In exploratory analysis the size of the twist alone (a larger twist going with a smaller region) ranked the radius almost as well (0.84), the distance to resonance alone poorly (0.22), and a quantity of the linearised motion alone as well as S4 (0.85). On this family the lead of S2 over that linearised quantity is within the resampling noise (difference 0.05, interval -0.04 to 0.13).

### The formula

For one linearly stable orbit, from the orbit alone:

**S2 = (1 / U) × smallest value of |d_k ÷ (τ k)_j|, over resonances k of order 4 or less and the two modes j, counting only the pairs (k, j) for which d_k ÷ (τ k)_j has the sign σ_j**

- **d_k** is the signed gap from the combination k₁ω₁ + k₂ω₂ of the two rhythms to the nearest whole number k₀: d_k = k₀ − (k₁ω₁ + k₂ω₂). The order of k is |k₁| + |k₂|.
- **(τ k)_j**, the j-th entry of the twist matrix τ applied to k, is how fast that gap closes per unit of action in mode j. Action is proportional to the squared size of the displacement.
- **σ_j** (+1 or -1, the Krein sign of mode j) is the sign that the action of mode j can take. A pair (k, j) counts only if growing motion in mode j moves the rhythms towards the resonance and not away from it.
- **U** is the period times the size of the energy, which makes the result independent of scale.

In words: S2 is the smallest single-mode action at which the shifted rhythms land on a low-order resonance. Every ingredient is computed from one period of the orbit and the derivatives of its return map up to third order. No simulation of neighbours is used.

### What it predicts

- **Ranking, sealed family (141 linearly stable orbits, sampled by margin band):** rank correlation with the measured radius 0.84 for the registered score S4 and 0.89 for S2 (read after the fact), against -0.05 for the linear margin. The difference between S2 and S4 is 0.06 with interval -0.01 to 0.13. In the band of largest margin, which holds 12,873 of the family's 13,315 linearly stable orbits, the order is reversed on the 64 sampled orbits: 0.85 for S4 and 0.77 for S2, with overlapping intervals (both statements exploratory; `results/084_opening1_diagnosis/q4_tables.md`).
- **Ranking, further sets (rule written beforehand):** 0.94 on fresh orbits of the development mass family, 0.43 on a published set of long equal-mass orbits that is nearly one family.
- **Absolute size (exploratory, found after the test):** after converting S2 to a distance, with no fitted number, the measured radius was 1.26 times the S2 prediction at the median. 77% of orbits (87 of 113) were within a factor 2 of 1.26 times the prediction, and 71% (80 of 113) within a factor 2 of the prediction itself. This covers the 113 of 141 orbits whose radius lay inside the tested range. Two other conversions that were tried give medians of 0.87 and 0.74.

### What it does not do

- It does not say yes or no for an orbit that is linearly unstable.
- It ranks a size measured over a stated time span and distance range. It does not establish "forever".
- It needs an accurately closed orbit and the third-order derivatives of its return map, and in double precision it cannot always be computed: among the 971 published linearly stable equal-mass records it was obtained for 160 (761 could not be labelled in double precision; 50 gave an ill-conditioned twist). It is a calculation, not a one-line formula in the masses.

## 4. What was tried and did not work

| Idea | Result |
| --- | --- |
| Linear stability as a yes/no predictor of regular neighbours (sealed family) | One-sided. "Linearly unstable" meant "not regular nearby" every time under the frozen outcome label (0 of 276; 27 of 276 with the flawed condition of section 5 switched off). "Linearly stable" did not mean "regular nearby": 63 of the 141 sampled linearly stable orbits failed. 37 of them failed only through the flawed condition; of the other 26, the radius measured with that condition switched off was at or below the test distance for 15 |
| The linear margin as a measure of how regular | Did not rank the radius in the right direction on the sealed family or on the replication sets: rank correlations -0.05, -0.21 and -0.28, and -0.49 on a set that was otherwise uninformative (the intervals of the first two include 0). On the development pilot (32 orbits spread over the margin bands) it did rank it: 0.56 under the frozen label |
| A short table of tidal rhythms | Fails. On development data the verdict needs a sizeable share of the harmonics that the orbit's own motion contains: 0.41 at the median in one mass family and 0.21 in the other (10% to 90% points from 0.15 to 0.47). On the sealed family none of the 141 sampled linearly stable orbits is recognised with 64 harmonics |
| A compact formula in the masses, like Routh's (development family) | Not found. Accuracy keeps rising with the number of fitted constants and does not level off |
| Extrapolating a fitted stability formula beyond the catalogued masses | On development data it held only close to the fitted orbits (within about 20% in mass) and failed across a gap. It could not be scored on the sealed family |
| Published stability criteria for triple systems (development family) | As implemented here from formulas read in two papers (for most of them not the original papers), they place every orbit of the development family on the side that those criteria call unstable, including its 16,739 linearly stable ones. This does not contradict them: they concern escape or exchange for generic starting phases, and these orbits are phase-locked |

## 5. How far to trust this

**Confirmed by the frozen test.** The four verdicts in section 2. An agent that did not write the test recomputed the numbers behind them from the raw files with its own code: of 220 quantities, 210 were equal, 4 were equal within bootstrap noise and 6 had nothing to compare against; none differed. That check was made before the orbits outside the mass box had been scored, so it covers three verdicts and the inside-the-box part of H-boundary, not the 139 outside orbits. Re-measuring 24 orbits with different random neighbours changed no outcome under the frozen label (1 of 24 with its flawed condition switched off). Running 13 orbits four times longer changed no outcome under the frozen label (1 of 13 with that condition off; exploratory).

**Supported by replication under an amended rule, with caveats.** S2 was registered as a candidate only after the sealed result was seen (its rank correlation there had been seen to be the higher of the two), on the ground that S4 depends on where along the orbit the calculation starts and S2 does not. S2's result on the sealed family is therefore a reading made after the fact. The rule it met on the two further sets was written before those sets were measured, except that 25 of the 101 orbits of the equal-mass set had been measured once before (23 of them at a shorter horizon, 2 at the same one). Six further limits:

1. Under the first replication rule the result is "not replicated": its set of newly generated orbits was judged uninformative in advance and not built, because only 4 linearly stable orbits were available. Its set from a second mass family was uninformative, because 33 of the 48 measured radii lay above the tested range.
2. The frozen protocol asked for replication on orbits generated after the freeze. Neither set is of that kind.
3. One set is a fresh sample of the development family, on which the scores were chosen and where the pilot had already given 0.91 for S2. The other is nearly one family, followed for 300 periods in 99 of 101 cases, with a moderate rank correlation (0.43). At that horizon its measured radius had not settled: for 46 of the 101 orbits it was smaller at the final horizon than at half of it.
4. S4, the score registered for the sealed test, did not meet the rule on the equal-mass set (rank correlation 0.11, interval -0.10 to 0.31).
5. The intervals treat the orbits of a set as independent. They are not: the 48 orbits of the first set lie on one surface of a mass grid, and 97 of the 101 of the second belong to one family.
6. The check of the replication numbers is partial. A second agent recomputed the measured radii from the raw neighbour files, and the scores and rank correlations from the stored twist data, and found the same values (`notes/09_report_part_B_factcheck.md`, addendum). The twist data themselves were not recomputed.

**Exploratory.** The absolute agreement of S2 with the measured radius, and the explanations of why the yes/no test failed, were worked out after seeing the results. They are hypotheses for a future test.

**The test's outcome label had a flaw.** The frozen definition of "regular" excluded neighbours that swing out to more than ten times their first-period excursion. Exploratory checks afterwards showed that around linearly stable orbits this excluded orderly, bounded motion. Twenty of the thirty failures behind the H-regular verdict come from this. The verdict stands as "not met" under every pre-registered variant of the label (34, 52, 54 and 54 of 64). The graded result does not rest on that condition: with it switched off, the rank correlations with the measured radius on the sealed family are 0.82 for S4, 0.90 for S2 and -0.08 for the linear margin (exploratory), and S2 still meets both conditions of the replication rule on both further sets (0.57 and 0.94; reported beside the registered analysis).

**Labels were audited.** No decided stability verdict disagreed with 1,210 published high-precision values, with a second independently written program on 2,417 orbits (2,000 of the development family and the 417 sampled ones of the sealed family), or with the sealed catalogue's own flags on 134,528 orbits. For 7 further records, where the source gives a flag but no multipliers, the campaign's high-precision verdict (linearly stable, with margins between 2e-55 and 2e-34) differs from the source's flag. The campaign's first labelling rule was wrong for 281 of 971 published linearly stable orbits; the audit caught it before any test.

## 6. Limits

- **One sealed family carried the main test.** The replication sets come from two sources; one of them is the family on which the scores were developed.
- **Finite everything.** 2,000 periods (300 periods for 99 of the 101 orbits of one replication set), distances from 1e-5 to 1e-1, 16 to 64 neighbours per distance, double precision.
- **Planar orbits and in-plane displacements only.** The twist calculation is not written for three dimensions.
- **Linearly unstable orbits near a period doubling (exploratory).** With the flawed label condition switched off, 27 of the 276 sampled linearly unstable orbits had at least 0.9 of their neighbours at distance 1e-4 regular for 2,000 periods; 26 of the 27 sit just past a period doubling. S2 says nothing about them.
- **Four amendments were made after the freeze** (one of them clerical), each listed with what had been seen at the time (`REPORT_part_B.md`, section 8). Two qualifications: the second replication plan was written after 25 of its 101 equal-mass orbits had been measured once, and the written times of the amendments were corrected afterwards and cannot be confirmed from the files.
- **The planned check on newly generated orbits outside the catalogue was cut for cost** to 538 of 4,226 mass points. It produced 139 orbits, of which 4 were linearly stable: too few to score, and too few to build the replication set planned on them.
- **Prior work was searched by AI agents, not by a specialist.** The method behind S2 (normal forms and twist) is classical. Whether its use as a scored predictor across catalogues is known is not settled by this campaign.

## 7. Decisions for the owner

1. **Commission the human literature review.** It is required before any claim of originality, and it should cover normal-form estimates of stability regions specifically.
2. **Decide whether to spend a second opening** of sealed data to test S2 as a registered candidate, with a corrected outcome label. On 25 December two of three openings and two of four iteration rounds remained. [27 December 2026: round 3 has since been run as the third iteration round. It opened no sealed data and did not test S2 on sealed data; it tested a predicted radius on fresh orbits and needed no new opening (section "Round 3" at the head of this report). Two of three openings and one of four iteration rounds remain.] Before the tiers were fixed, the acquisition scripts had read stability data of the still-sealed subsets as well and stored samples of them; those files are now in `sealed/` folders (`data/SEALED_FILES.md`). Before a second opening, record which of those summaries the designer of the test had seen (`notes/11_completeness_review.md`, finding 2).
3. **Decide whether to extend the twist calculation to three dimensions**, which the spatial catalogue of 10,059 orbits would need.
4. **Commit the work.** The campaign folder is untracked in the worktree (checked with `git status` on 25 December 2026). The folder's ignore file now lets a commit carry the results, data scripts and environment files. It keeps out the raw catalogues, the derived orbit index, copies of still-sealed stability data, and two files above GitHub's 100 MB limit. A clone therefore cannot repeat the frozen analysis of opening 1, which reads the excluded `results/080_lockbox/liliao_large__nonhier135445/neighbours.jsonl`, or prepare the equal-mass replication set, which checks `data/derived/orbit_index.parquet` by checksum, until those files are supplied another way. The repository is public, and the results hold values derived from other groups' catalogues whose redistribution terms are not settled; pushing them is the owner's decision.

## 8. Where everything is

All paths are inside `investigations/rf-influence-v1/`.

| Item | File |
| --- | --- |
| Goal and working assumption | `CHARTER.md` |
| Frozen test plan and its amendments | `PROTOCOL.md` |
| Dated record of every step, including mistakes | `LOGBOOK.md` |
| Development-phase report | `REPORT_part_A.md` |
| Sealed-data report | `REPORT_part_B.md` |
| How to reproduce the development phase and the sealed-data run | `REPLICATION.md` |
| Fact-checks and the completeness review | `notes/05_report_part_A_factcheck.md`, `notes/09_report_part_B_factcheck.md`, `notes/10_report_top_factcheck.md`, `notes/11_completeness_review.md` |
| Where still-sealed stability data lie, and the rule for them | `data/SEALED_FILES.md` |
| Test of rebuilding the environment from its lock file | `env/REBUILD_TEST.md` |
| Task texts given to the research agents | `notes/workflow_tasks/` |
| Code | `src/rfi/`, `src/rfi_b/`, `experiments/` |
| Results | `results/` |
| Catalogue sources and checksums | `data/*/PROVENANCE.md` |
