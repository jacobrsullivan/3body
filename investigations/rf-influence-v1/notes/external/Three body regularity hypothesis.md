# Resonance decides which three-body motions are regular forever

*Hypothesis for review, 24 December 2026. Drafted by Claude with AI research agents from a discussion with the project owner. Not yet reviewed by a mathematician. It replaces the project's founding hypothesis that the whole three-body problem becomes integrable in a larger space.*

A three-body motion is regular forever exactly where extra conserved quantities exist around it. Those quantities are endless sums that divide by combinations of the motion's frequencies, so they are undefined at and near resonances. We propose that a test S, which weighs each resonance's distance against its strength, predicts from finite, exactly computed data whether a motion is regular forever.

## Terms

- **Regular forever:** the motion stays on a smooth doughnut-shaped surface (a torus) and repeats a regular pattern for all time. It never turns chaotic.
- **Conserved quantity:** a number computed from positions and speeds that never changes as the bodies move, such as energy.
- **Resonance:** a whole-number combination of the motion's basic frequencies that equals zero, for example 2 × the first − 3 × the second.
- **S:** for each resonance, compare how far the motion's frequencies are from it with how strongly it is driven. The motion passes when distance wins for every resonance.

## Why the whole problem is not integrable

*Added 24 December 2026. Drawn from the project's literature review of the same date, which lists the sources in full. Parts marked "textbook" were not re-checked against sources.*

**Short answer.** The three-body problem contains chaotic motions, and chaos cannot coexist with a full set of well-behaved conserved quantities.

### Integrable means six, and there are three

- A problem is **integrable** when it has as many compatible conserved quantities as it has independent ways to move.
- Three bodies in space have six independent ways to move, once the drift of the whole system is set aside. So six are needed.
- The known conserved quantities come from symmetries: energy from time, angular momentum from direction. They supply four, of which only three are compatible with each other.
- Three are missing. The project's founding documents said one was missing; that count is wrong.
- Two bodies need three and have three, so the two-body problem is integrable. A third body doubles the need and adds no symmetry.

### A hidden symmetry was a reasonable hope

The two-body problem has a hidden symmetry that shows only after lifting to four dimensions. It explains why a planet's ellipse does not turn. This was the founding hypothesis's model. The literature review found no refereed work that establishes anything like it for three bodies ([Heckman & de Laat 2012](https://arxiv.org/abs/1007.3695) for the two-body case).

### What a full set would force

With all six, almost every motion would be confined to a smooth surface and wind around it steadily forever. Two nearly identical starts would drift apart only slowly, in proportion to time. (Textbook.)

### What the three bodies actually do

Chaotic motions are proven to exist.

- **The cleanest case is Sitnikov's.** Two equal stars orbit each other, and a small third body moves up and down through their centre. Sitnikov proved chaotic motions exist when the third body has no mass. Alekseev extended this to a small positive mass, and Moser gave a simpler proof in 1973.
- **What "chaotic" means here.** The motions can be labelled by endless sequences of symbols, and every sequence is followed by some motion. The motion is as free as a run of dice throws.
- **Other proven cases** in refereed work: one body of negligible mass; three bodies on a line; and close approaches of all three bodies in the plane, under special conditions on the masses ([Moeckel 2007](https://doi.org/10.1134/S1560354707050012)).
- **The general case in the plane** rests on a 107-page preprint from 2022 that is not yet shown as published ([Guardia, Martín, Paradela & Seara 2022](https://arxiv.org/abs/2207.14351)). Its abstract requires that the three masses are not all equal.

On a chaotic set of this kind, a conserved quantity with a well-defined slope carries no information beyond the energy. This is the review's inference from [Knauf & Taimanov 2005](https://arxiv.org/abs/math/0401202).

### Why chaos appears

Each pair of bodies has its own rhythm. When two rhythms fall into a whole-number ratio (a resonance), the third body's pull adds up instead of averaging out, and regular motion breaks into a thin chaotic layer. Whole-number ratios lie arbitrarily close to every rhythm, so these layers thread through the whole space. Poincaré found this around 1890. (Textbook.)

### The proof that covers all masses

Chaos is proven only in the cases listed above. The result for all masses takes a different route.

- Take one exactly known solution, Lagrange's triangle, and study how neighbouring motions separate from it.
- If a further conserved quantity existed, that separation would have a simple structure. Calculation shows it does not.
- **[Morales-Ruiz & Simon 2009](https://doi.org/10.3934/dcds.2009.24.1225):** for any positive masses, in the plane or in space, there is no further conserved quantity given by an ordinary formula, including formulas that divide by zero at some points. The project's WP4 replicated this calculation.
- **[Maciejewski, Przybylska & Combot 2025](https://arxiv.org/abs/2502.01426):** in the plane, there is no full set on any level of energy and angular momentum except the level where both are zero.

The Morales-Ruiz & Simon theorem was read in the authors' preprint. The journal abstract is narrower, so the statement must be checked in the journal before it is relied on.

### Why lifting to a larger space does not fix it

There are three cases.

1. **A lift with no conditions always exists, for every system.** Any motion at all can be embedded in an integrable system of higher dimension ([Butler 2003](https://doi.org/10.1017/S014338570300004X)). So finding one says nothing about three bodies.
2. **A lift tied to the original by a compact symmetry is integrable only if the original is** ([Zung 2002](https://arxiv.org/abs/math/0201087)). The project's two lifts are of this kind. These theorems do not cover the project's exact setting, so this is a guide and not a proof.
3. **Chaos is carried upward.** A standard measure of chaos cannot be smaller in the lifted system than in the original. Well-behaved conserved quantities force that measure to zero, and the three-body problem's is above zero.

Lifting removes collisions. It does not remove chaos.

### What is true, and what is still open

**True in a limited sense:**

- **Where the bodies fly apart forever,** a full set of smooth conserved quantities exists ([Féjoz, Knauf & Montgomery 2021](https://arxiv.org/abs/2103.13717)). Nothing recurs there, so it says nothing about bounded motion.
- **Around regular motions,** extra conserved quantities exist on a set with gaps at every scale ([Pöschel 1982](https://doi.org/10.1007/BF01230665)). This is where the hypothesis below starts.

**Still open:**

- The level of zero energy and zero angular momentum in the plane.
- A single further conserved quantity that exists only on one level.
- Conserved quantities that are smooth but not given by any convergent formula, for bound systems. No theorem proves or excludes them. They would not make the motion any less chaotic.
- Proven chaos occupies sets of zero volume. Chaos on a set of positive volume is seen in simulations and is not proven.

## The conserved quantities, listed

*Added 24 December 2026. The classical list and the first two rows of the second table are standard textbook material, given from memory and not re-checked. The fly-apart row is from the project's literature review.*

**The classical ones can be listed as formulas. The extra ones cannot.** No formula for the extras holds across the whole problem; that is what the Morales-Ruiz & Simon theorem says. They exist only region by region, and each regular region has its own set.

### The classical conserved quantities (ten)

Symbols: mᵢ is the mass of body i, rᵢ its position, pᵢ its momentum, dᵢⱼ the distance between bodies i and j, G the constant of gravity, t the time. Sums run over the three bodies or the three pairs.

| Quantity | Count | Formula |
| --- | --- | --- |
| Energy | 1 | H = Σ pᵢ² / (2mᵢ) − Σ G mᵢ mⱼ / dᵢⱼ |
| Linear momentum | 3 | P = Σ pᵢ |
| Centre-of-mass motion | 3 | Σ mᵢ rᵢ − P t |
| Angular momentum | 3 | L = Σ rᵢ × pᵢ |

Setting aside the drift of the whole system uses up the middle two rows. Four remain: the energy H and the three components of L. Only three of these are compatible with each other: H, the length of L, and one component of L.

### The extra ones (three in space, two in the plane)

What they are depends on which regular region the motion is in.

| Region | What the extras are | Exact? |
| --- | --- | --- |
| Two bodies orbiting a heavy one, or a close pair with a distant third | The size of each of the two orbits and the shape of each orbit, corrected step by step for the bodies' pull on each other. In space these four stand in for the energy plus three extras | Size and shape alone are only approximately conserved. The corrected versions are the endless sums, and they exist only on the regular motions |
| Around a stable repeating orbit, such as the figure-eight | The size of the wobble in each independent direction around the orbit: three directions in space, two in the plane | The same: endless sums, defined only on the regular motions near the orbit |
| Bodies that fly apart forever | The final velocities of the bodies ([Féjoz, Knauf & Montgomery 2021](https://arxiv.org/abs/2103.13717)) | Exact, and a full set. Nothing recurs there, so it says nothing about bound motion |
| Chaotic regions | None exist | Does not apply |

### What this means for the opening sentence

The page opens with "A three-body motion is regular forever exactly where extra conserved quantities exist around it."

- The extras are not three fixed quantities waiting to be found. They are a different set in each regular region, with gaps at every scale between regions.
- The opening sentence does not say this, so it reads as if there were one list.

## Regular motions as tables of rhythms

*Added 24 December 2026. The first three parts are standard textbook material, given from memory and not re-checked. The figure-eight numbers were calculated for this page; the checks are listed at the end of the section.*

### Speed and separation follow a few rhythms

- **A repeating orbit:** each speed and each separation is exactly periodic.
- **Any other regular-forever motion:** each is a sum of several periodic signals whose periods do not fit into each other. The total never repeats exactly, but it comes back arbitrarily close to any earlier value, again and again.
- **How many rhythms:** up to three independent ones in the plane and up to four in space.

### Every metric has a fixed minimum and maximum

A regular-forever motion stays on a closed, bounded surface that keeps clear of collisions. So any quantity computed continuously from the positions and speeds stays between a fixed minimum and maximum. This covers separations, speeds, the overall size, the kinetic and potential energy separately, and the force on each body.

- **Not bounded:** how far the system has turned in total, and the gap between two nearby motions.
- **Necessary, not sufficient:** a chaotic motion can also stay bounded for a very long time. What separates the two is the next property.

### Each metric is a table of numbers

For a regular-forever motion, every metric can be written as:

**metric(t) = constant + Σ amplitude × cos(frequency × t + phase)**

- Each frequency is a whole-number combination of the motion's few basic rhythms.
- The amplitudes shrink fast, so a finite list of terms gives the metric to any chosen accuracy.
- The motion is therefore described by a finite table: the basic rhythms, plus an amplitude and phase for each term kept.

Five qualifications:

- **The table belongs to one motion, not one system.** Change the starting state slightly and the numbers change. At resonances no table exists.
- **Timing drifts slowly.** The rhythms are known only to finite accuracy, so the predicted timing drifts in proportion to time. The minimum, maximum, averages and frequency list do not drift.
- **A fitted table cannot prove "forever".** A finite run that fits well is evidence. Proof needs the rigorous resonance test.
- **No table exists for chaotic motions.** Their frequencies form a smeared band, so no finite table converges.
- **This is established practice.** Classical theories of the Moon and planets are tables of this kind, and fitting one to a simulation is called frequency analysis.

"This motion has a table that converges" is the same statement as "this motion is regular forever". The table is a third way of saying what the extra conserved quantities and the sharp frequencies say.

### The figure-eight, calculated

Three equal masses chase each other around one figure-eight curve. The orbit is proven to exist ([Chenciner & Montgomery 2000](https://doi.org/10.2307/2661357)), and regular motions are proven to surround it ([Kapela & Simó 2017](https://doi.org/10.1088/1361-6544/aa4ff3)). It is a repeating orbit, so it has one basic rhythm.

**Units and starting state.** Each mass is 1 and the constant of gravity is 1. Time zero is the moment the three bodies are in a line, with body 3 at the centre.

| Item | Value |
| --- | --- |
| Period T | 6.3259140098 |
| Basic rhythm w = 2π / T | 0.9932454500 |
| Energy | −1.28714199 |
| Angular momentum | 0 |
| Body 1 starts at | (0.97000436, −0.24308753) |
| Body 2 starts at | (−0.97000436, 0.24308753) |
| Body 3 starts at | (0, 0) |
| Velocity of bodies 1 and 2 | (0.4662036841, 0.4323657309) |
| Velocity of body 3 | (−0.9324073681, −0.8647314618) |

**Fixed minimum, maximum and average.**

| Metric | Minimum | Maximum | Average |
| --- | --- | --- | --- |
| Separation of bodies 1 and 2 | 0.69052663 | 2.00000001 | 1.33437204 |
| Speed of body 3 | 0.46720953 | 1.27166977 | 0.87483316 |
| Overall size (root-mean-square distance from the centre) | 0.81472090 | 0.81649658 | 0.81561755 |
| Kinetic energy | 1.21285800 | 1.36739107 | 1.28714199 |

- The overall size varies by only 0.2% around the orbit.
- The average kinetic energy equals minus the total energy to every digit shown. This is the forced average that holds for any bounded motion.

**The rhythm tables.** Each metric equals the sum, down its column, of amplitude × cos(k × w × t). Row k = 0 is the constant. Terms smaller than one millionth are left out, and a blank cell means the term is absent or below that size.

| k | Separation 1–2 | Speed of body 3 | Overall size | Kinetic energy |
| --- | --- | --- | --- | --- |
| 0 | 1.33437204 | 0.87483316 | 0.81561755 | 1.28714199 |
| 2 | 0.65575880 | 0.42974828 |  |  |
| 4 | 0.01585506 | 0.00157584 |  |  |
| 6 | −0.00104624 | −0.02785272 | 0.00088768 | −0.07713923 |
| 8 | −0.00496990 | −0.00778464 |  |  |
| 10 | −0.00008492 | 0.00010786 |  |  |
| 12 | 0.00000766 | 0.00082935 | −0.00000881 | 0.00297683 |
| 14 | 0.00010910 | 0.00025727 |  |  |
| 16 | 0.00000173 | −0.00000535 |  |  |
| 18 |  | −0.00003117 |  | −0.00012705 |
| 20 | −0.00000327 | −0.00000997 |  |  |
| 24 |  | 0.00000129 |  | 0.00000570 |

**How to read it.** The first three rows of the separation column say:

separation(t) ≈ 1.33437204 + 0.65575880 × cos(2wt) + 0.01585506 × cos(4wt)

- **Only even k appear** for separation and speed, so both repeat twice per period.
- **Only multiples of 6 appear** for size and kinetic energy, so both repeat six times per period.
- **The other pairs and bodies use the same columns, shifted by a third of a period.** Replace t by t − T/3 for the separation of bodies 2 and 3 and for the speed of body 1. Replace t by t + T/3 for the separation of bodies 1 and 3 and for the speed of body 2.

**The path itself.** All three bodies follow one curve. Body 3 is at (x(t), y(t)), body 1 at the same point a third of a period earlier (t − T/3), and body 2 a third of a period later (t + T/3). Every metric above follows from this one table.

- x(t) = Σ amplitude × sin(k × w × t), using the x column
- y(t) = Σ amplitude × sin(k × w × t), using the y column

| k | x amplitude | y amplitude |
| --- | --- | --- |
| 1 | −1.10084123 |  |
| 2 |  | −0.33880999 |
| 4 |  | −0.05596405 |
| 5 | 0.02539201 |  |
| 7 | 0.00587614 |  |
| 8 |  | 0.00300434 |
| 10 |  | 0.00080587 |
| 11 | −0.00042311 |  |
| 13 | −0.00012295 |  |
| 14 |  | −0.00006792 |
| 16 |  | −0.00002074 |
| 17 | 0.00001147 |  |
| 19 | 0.00000362 |  |
| 20 |  | 0.00000206 |

No multiple of 3 appears in the path. Those terms cancel because the three bodies are spaced a third of a period apart and their centre stays fixed.

**How accurate the tables are.** Each table was compared with a direct simulation at 4,000 random times across 100 periods. The cell shows the number of terms kept and the worst error found.

| Smallest amplitude kept | Separation 1–2 | Speed of body 3 | Overall size | Kinetic energy |
| --- | --- | --- | --- | --- |
| 1 × 10⁻² | 3 terms, 6 × 10⁻³ | 3 terms, 1 × 10⁻² | 1 term, 9 × 10⁻⁴ | 2 terms, 3 × 10⁻³ |
| 1 × 10⁻⁴ | 6 terms, 9 × 10⁻⁵ | 8 terms, 4 × 10⁻⁵ | 2 terms, 9 × 10⁻⁶ | 4 terms, 6 × 10⁻⁶ |
| 1 × 10⁻⁶ | 10 terms, 2 × 10⁻⁷ | 12 terms, 6 × 10⁻⁷ | 3 terms, 2 × 10⁻⁷ | 5 terms, 3 × 10⁻⁷ |
| 1 × 10⁻⁸ | 13 terms, 7 × 10⁻⁹ | 17 terms, 4 × 10⁻⁹ | 4 terms, 4 × 10⁻⁹ | 7 terms, 6 × 10⁻¹⁰ |
| 1 × 10⁻¹⁰ | 17 terms, 1 × 10⁻¹⁰ | 21 terms, 6 × 10⁻¹¹ | 6 terms, 4 × 10⁻¹² | 8 terms, 3 × 10⁻¹¹ |

Ten terms give the separation to better than one part in a million for 100 periods. No timing drift is visible over that span.

**Checks run.**

- **The orbit closes.** After one period every position and velocity returns to its start within 4 × 10⁻¹⁵.
- **Two independent methods agree.** A second simulation method gives the same state after one period within 3 × 10⁻¹³.
- **Energy holds.** It drifts by at most 2 × 10⁻¹⁵ over one period.
- **Sine terms vanish** in the four metric tables (largest 2 × 10⁻¹⁵), and cosine terms vanish in the path table (largest 2 × 10⁻¹⁵).
- **The time shifts hold.** The shifted tables match the other pairs and bodies within 2 × 10⁻¹³.
- **The accuracy test repeats** with the second simulation method over 10 periods, with matching errors.

**Limits.**

- The starting values are Simó's published 8-digit values, with the velocity and period refined here until the orbit closed. The frame was turned by 2 × 10⁻⁹ of a radian to line the curve up with the axes.
- The numbers come from ordinary double-precision arithmetic. They are a calculation, not a proof.
- The tables were fitted to a simulation. They were not built from the endless sums with small divisors.
- Only the figure-eight itself was calculated. A nearby regular motion that does not repeat would need up to three rhythms, and was not calculated.
- The published period and energy were not compared with these values beyond the 8 digits of the starting guess.

The script and the full tables, down to amplitudes of 10⁻¹⁰, are in the project folder `research_notes/Three body figure eight tables/`:

- `figure_eight_tables.py`
- `figure_eight_tables.json`


## The hypothesis in two parts

**Part 1, classical.** The three-body problem has three compatible conserved quantities where six are needed. The missing ones exist around some motions and not others. Where they exist the motion is regular forever; where they do not, it is chaotic. They can be written as endless sums in which each term is divided by a combination of frequencies, and the sum is undefined where a divisor is zero or too close to it.

**Part 2, ours to test.** S can be computed for a given orbit from one period of the motion and its surroundings, term by term in closed form with guaranteed error bounds. Computed this way across a catalogue of orbits, S predicts which are surrounded by regular motion, on orbits it has not seen, better than existing criteria.

**For a mathematician:** "regular forever" means lying on an invariant torus with quasi-periodic motion. For a periodic orbit, S is the set of KAM hypotheses checked rigorously: elliptic Floquet multipliers, no resonance up to the required order, and a non-degenerate twist, giving invariant tori of positive measure nearby.

## Supporting evidence

| Statement | Source | Strength |
| --- | --- | --- |
| Regular motions with extra conserved quantities exist, on a set with gaps at every scale | [Pöschel 1982](https://doi.org/10.1007/BF01230665); [Féjoz 2004](https://doi.org/10.1017/S0143385704000410) | Theorem |
| No extra conserved quantity exists as an ordinary formula across a region, including formulas that divide by zero | [Morales-Ruiz & Simon 2009](https://doi.org/10.3934/dcds.2009.24.1225) | Theorem (read in preprint) |
| Regular and chaotic motions coexist at the same energy and angular momentum | [Trani et al. 2024](https://doi.org/10.1051/0004-6361/202449862) | Numerical survey |
| A missing conserved quantity can be calculated as a sum, and in general the sum does not converge | [Contopoulos 1963](https://doi.org/10.1086/108903), reporting Siegel | Classical result |
| "Forever" has been proven for individual orbits from finite computations | [Kapela & Simó 2017](https://doi.org/10.1088/1361-6544/aa4ff3) for the figure-eight; [Chen et al. 2026](https://arxiv.org/abs/2612.37210) for 154 spatial orbits | Computer-assisted proof. The second is an unrefereed preprint whose computations were partly carried out by AI models, so treat it as provisional |
| Cutting the sum short gives stability for a very long time | [Niederman 1996](https://doi.org/10.1088/0951-7715/9/6/017), planetary problem | Theorem (abstract read) |
| The boundary between regular and chaotic motion is fractal | [Hadden & Lithwick 2018](https://doi.org/10.3847/1538-3881/aad32c); [Lalande & Trani 2022](https://doi.org/10.3847/1538-4357/ac8eab) | Numerical |
| Simple resonance rules predict chaos approximately for two planets | Hadden & Lithwick 2018 | Rule of thumb, "not a sharp boundary" |

## Prior-art search

*Added 24 December 2026 after a dedicated search from three angles: rigorous resonance tests applied across catalogues, resonance-based predictors scored against simulations, and trained predictors.*

**Result.** No paper was found that scores a resonance test against independent outcomes on unseen orbits of the general three-body problem. Parts of the idea are taken, and the search exposed a weakness in Part 2 as written. The appendix gives the assessment in full.

### Where a tested predictor already exists

| Kind of system | Tested predictor? | Closest work |
| --- | --- | --- |
| Three or more planets, closely spaced | **Yes** | [SPOCK, Tamayo et al. 2020](https://doi.org/10.1073/pnas.2001258117): 0.95 to 0.98 on about 20,000 unseen systems. Its second and third most important inputs are a "strength ÷ distance from resonance" measure |
| Two planets around a star | Yes, unscored | [Hadden & Lithwick 2018](https://doi.org/10.3847/1538-3881/aad32c): resonance overlap, compared with simulation grids by eye |
| Close pair plus a distant third | Partly | [Mardling 2008](https://doi.org/10.1017/S1743921308015615): a distance-against-strength test with no fitted numbers, compared by eye. [Iwakura, Funato & Makino 2025](https://doi.org/10.1093/pasj/psaf074): 98 to 99% from the first 1,000 inner orbits, threshold tuned on the same runs |
| Asteroids sharing Jupiter's orbit | One-sided proofs only | Per-asteroid tests since 1997; [Gabern, Jorba & Locatelli 2005](https://doi.org/10.1088/0951-7715/18/4/017) passed 23 of 34. None is scored against simulations object by object |
| Repeating orbits of the general problem | One narrow case | [Liao, Li & Yang 2022](https://doi.org/10.1016/j.newast.2022.101850): a neural network predicts linear stability from the two mass ratios, 99.5% on held-out orbits, within a single orbit family |
| No close pair, comparable masses, arbitrary starting states | **None found** | [Trani et al. 2024](https://doi.org/10.1051/0004-6361/202449862) map the regular regions by simulation only |

### What is taken

- **A rigorous resonance test run across a catalogue.** The [Chen et al. 2026](https://arxiv.org/abs/2612.37210) preprint did this two days before this page was written, for 154 spatial orbits. [Hristov, Hristova & Tanikawa 2026](https://doi.org/10.1016/j.newast.2026.102528) checked a resonance condition on 971 planar orbits.
- **Resonance strength over distance as a predictor**, for planetary systems (SPOCK).

### The weakness this exposes in Part 2

In both catalogue studies, **every orbit that passed the first-order stability check also passed the resonance test**: 154 of 154 and 971 of 971. On repeating orbits, the resonance test as usually applied separates nothing. All the separation happens at the first-order check, which is already standard.

Three further cautions from the search:

- **Failing the test proves nothing.** In all of this literature, passing proves regular motion and failing leaves the question open. A test that predicts both ways needs its own rule for failure.
- **A formula alone did poorly elsewhere.** For closely spaced planets, a purely analytic resonance estimate scored barely better than chance on unseen systems ([Cranmer et al. 2021](https://doi.org/10.1073/pnas.2026053118), Table 1). The predictors that score well all use a short simulation as input.
- **Nobody scores against "regular forever".** The outcomes used are chaos within a few thousand orbits or survival for a million to a billion. SPOCK reports that 55% of systems that looked regular on a short run were in fact unstable.

### What remains open

1. **How large is the regular region around a repeating orbit?** Chen et al. list this as open. A graded S, distance weighed against strength for each resonance, would predict a size and not just yes or no.
2. **Is an arbitrary starting state regular?** For systems with no close pair and comparable masses, labelled maps exist and no predictor was found.
3. **A test with both outcomes present**, scored on unseen cases, with a stated rule for failure.

**Recommended change to Part 2.** Aim S at questions 1 and 2. Predicting whether a catalogue orbit passes is already answered by the first-order check.

## What it does not claim

- That the three-body problem is integrable, in any space.
- That S is one finite formula. Each term is closed-form; the whole is an endless sum.
- That S is exact. The boundary is fractal, so S gives a guarantee one way or a prediction with a stated error rate.
- That every motion near a passing orbit is regular. Most are; a thin remainder is not.
- That a repeating orbit is itself in doubt. A repeating orbit repeats forever by definition; the claim is about the motions surrounding it.
- That failing S means chaos. Passing is evidence of regular motion; failing is not yet evidence of anything.

## How it could fail

- S does not beat a baseline on held-out orbits.
- The terms cannot be computed with tight enough error bounds to decide most orbits.
- The orbits S passes turn out not to be regular in long high-precision runs.

## Still to decide

1. **Which class of systems:** a close pair with a distant third, or systems like the figure-eight.
2. **What counts as "regular forever" in a test:** orbits proven regular (few, certain), or orbits regular over a long fixed span in high-precision runs (many, a stand-in).

## Limits of this draft

- The account of sums, divisors and resonances is standard textbook theory and was not re-checked against sources.
- The section on why the whole problem is not integrable restates the project's literature review. I did not re-open its sources, apart from confirming how the 2022 preprint describes the Sitnikov, Alekseev and Moser results.
- The evidence comes from the project's literature review of 24 December 2026 and a targeted check of about 60 papers on stability. It is not a full survey.
- The prior-art search used arXiv, Crossref and web search. It did not use NASA ADS, zbMATH or MathSciNet, and did not follow citations of the key papers, so a predictor for comparable-mass systems could have been missed. "None found" means the logged searches returned nothing.
- Each linked paper was checked against a bibliographic record; several were read only as abstracts.

## Appendix: prior-art assessment in full

*Added 24 December 2026 for review. Compiled from three research notes written by AI research agents. The page author did not re-open the papers, so every figure below is as the agents recorded it. Section A8 says how far each source was read.*

### A1. The question and how it was searched

**The question:** has anyone used a resonance test as a predictor across a whole catalogue of three-body orbits and scored it on cases it had not seen?

Three searches ran in parallel on 24 December 2026:

1. Rigorous resonance tests computed orbit by orbit across a catalogue.
2. Resonance-based and frequency-based predictors scored against simulations.
3. Trained (machine-learning) predictors of regular or stable motion.

Each paper was placed in one of three groups:

- **Match:** a test computed for each of many systems and scored against independent outcomes.
- **Related:** close, but for a different kind of system, or not scored.
- **Nothing found:** the logged searches returned no paper.

Terms used in this appendix:

- **Linear stability:** the first-order stability check. Nudge the orbit slightly and ask whether the nudge grows, to first order.
- **KAM test:** the rigorous resonance test, named after Kolmogorov, Arnold and Moser. Passing proves that regular motions fill most of the space close to the orbit.
- **Twist:** one condition in the KAM test. The frequencies of nearby motions must change as you move away from the orbit.
- **AUC:** a score for how well a number separates two outcomes, from 0.5 (a coin toss) to 1 (perfect).
- **Held out:** kept aside while the predictor was built and used only to score it.

### A2. Verdict

- **No match was found for the general three-body problem.** Nobody was found who computes a graded resonance test for each orbit in a catalogue and scores it against independent outcomes on held-out orbits.
- **The method is not new.** SPOCK scores a "strength ÷ distance from resonance" measure on about 20,000 held-out planetary systems.
- **The rigorous half is not new.** Chen et al. ran a KAM test with guaranteed error bounds on each of 154 orbits two days before the search.
- **Four things were not found:** a graded test in place of a fixed pass or fail; a sample containing both outcomes; scoring on unseen orbits; and any predictor for comparable masses with no close pair.

Section "The weakness this exposes in Part 2" above says what this means for the hypothesis.

### A3. Search 1: rigorous resonance tests across catalogues

**[Chen, Chen, Liang & Yuille 2026](https://arxiv.org/abs/2612.37210)**, a preprint posted 22 December 2026. This is the closest prior work.

- **What the test checks for each repeating orbit:** (a) the orbit is linearly stable, with six distinct multipliers on the unit circle; (b) no whole-number combination of its three frequencies up to order 4 is a resonance, which is 128 conditions; (c) the twist matrix is non-singular.
- **What passing proves:** regular motions surround the orbit and fill almost all of the space very close to it. It does not prove that every nearby motion stays close.
- **Coverage:** the 154 linearly stable orbits only. These are 4 rotating figure-eights, 42 new orbits and 108 from the Li–Liao catalogue.
- **Result:** 154 of 154 pass.
- **Margins:** the smallest reported non-resonance margin is 5.29 × 10⁻²⁸, and the smallest twist determinant is 1.30 × 10⁻³. An orbit passes with a margin that small because the test asks only whether the margin is above zero. A graded S would treat such an orbit differently. This is my reading; I have not checked how the paper defines the margin.
- **Catalogue flags corrected:** of 185 equal-mass Li–Liao orbits flagged as linearly stable, 110 were confirmed and 75 were proved linearly unstable. Some are unstable by as little as 2 × 10⁻⁵⁴. The abstract says 75 and the body says 74 "representatives"; the notes did not reconcile the two.
- **No comparison with long simulations** was made for the KAM result.
- **The authors' own limits:** "The lemma is a sufficient criterion. A failed enclosure of a small divisor or a twist determinant gives no evidence by itself of nonlinear instability." The sizes of the regular regions are listed as open.
- **Provenance:** the paper states that GPT-6.3 Astra developed the proof programs and the KAM calculation, and that Claude Opus 5.5 recomputed 48 orbits. Certificates and code "will be made publicly available with the final submission", so the result cannot be replicated yet.

**[Hristov, Hristova & Tanikawa 2026](https://doi.org/10.1016/j.newast.2026.102528).** The catalogue holds 971 starting states (685 distinct solutions) of linearly stable planar orbits with equal masses.

- The order-4 resonance condition was checked from frequencies known to 40 digits: "All i.c.s satisfy it."
- A separate simulation was run to scaled time 10⁶: "none of the solutions found diverge."
- "Checking of the twist condition remains for future work."
- Both checks are positive on every orbit, so there is nothing to score. The published 40-digit frequencies are the raw material a graded S would need.

**[Kapela & Simó 2017](https://doi.org/10.1088/1361-6544/aa4ff3).** A rigorous KAM proof for three planar orbits: the figure-eight and two rotating eights chosen "far enough from resonances". For the rest of that family the paper gives one sentence: "A non-rigorous exploration of orbits close to the rotating eights ... gives evidence that for most of them the numerical simulation suggests the existence of tori, but for some resonances they seem to be destroyed." This is a small, unscored sign that resonance decides.

**Asteroids sharing Jupiter's orbit.** Running a stability proof on every object in a catalogue is 20 to 30 years old here. Each proof is one-sided: failing means "not proved", never "predicted unstable".

| Work | Objects | Passed | Compared with simulations? |
| --- | --- | --- | --- |
| Giorgilli & Skokos 1997 | 98 | 4 | No |
| [Skokos & Dokoumetzidis 2001](https://doi.org/10.1051/0004-6361:20000456) | 98 | 1 in three dimensions, 4 in the plane | No |
| [Efthymiopoulos & Sándor 2005](https://doi.org/10.1111/j.1365-2966.2005.09572.x) | 102 | 36, or 49 with a non-rigorous variant | "Rough agreement" with another group's chaos classification |
| [Gabern, Jorba & Locatelli 2005](https://doi.org/10.1088/0951-7715/18/4/017) | 34 | 23; a full proof for 3 | Not stated in the abstract |

**Single systems.** KAM proofs or near-proofs exist for one system at a time: Sun–Jupiter–Ceres and Sun–Jupiter–Victoria (Celletti & Chierchia 1997, 2005), Sun–Jupiter–Saturn (Locatelli & Giorgilli 2000, 2007), and a handful of exoplanet systems. [Caracciolo et al. 2021](https://doi.org/10.1093/mnras/stab3514) extract a "numerical indicator of robustness" for the regular motions they construct. That is the nearest thing found to a graded score, but it covers one system and is not checked against outcomes.

### A4. Search 2: resonance and frequency predictors scored against simulations

| Kind of system | Best evidence | Reported agreement | Held out? |
| --- | --- | --- | --- |
| Two planets around a star | [Deck et al. 2013](https://doi.org/10.1088/0004-637X/774/2/129); [Hadden & Lithwick 2018](https://doi.org/10.3847/1538-3881/aad32c) | Words only: "broadly agrees", "not a sharp boundary" | Does not apply: no fitted numbers, compared by eye |
| Three or more closely spaced planets | [SPOCK 2020](https://doi.org/10.1073/pnas.2001258117); [Cranmer et al. 2021](https://doi.org/10.1073/pnas.2026053118); [Volk & Malhotra 2024](https://doi.org/10.3847/1538-3881/ad3de5) | SPOCK AUC 0.95 and 0.98. Formula-only estimate AUC 0.53 and 0.52. One frequency number alone AUC 0.75 | Yes: about 20,000 unseen systems, or a 40% test share |
| Close pair plus a distant third, comparable masses | [Mardling 2008](https://doi.org/10.1017/S1743921308015615); [Iwakura et al. 2025](https://doi.org/10.1093/pasj/psaf074) | Mardling: "reproduced reasonably well". Iwakura: AUC above 98% | Mardling: by eye. Iwakura: no, tuned on the same runs |
| No close pair, comparable masses | [Trani et al. 2024](https://doi.org/10.1051/0004-6361/202449862) maps regular regions by simulation | None | None |
| Catalogues of repeating orbits | Hristov et al. 2026; Chen et al. 2026 | No score: every orbit passes | None |

**SPOCK in detail.**

- **The resonance input:** for each neighbouring pair of planets, find the strongest resonance within 3% of the pair's period ratio, and divide its strength by the pair's distance from it.
- **Its importance:** the two resonance inputs rank second and third of ten. The two chaos-indicator inputs rank last. The authors caution that the rankings are close.
- **Scores on about 20,000 held-out systems:** AUC 0.95 on systems near resonance and 0.98 on random systems.
- **Scope:** a star with three or more planets, each 10⁻⁷ to 10⁻⁴ of the star's mass. Stability is judged over a billion orbits. The inputs come from a 10,000-orbit simulation, not from the starting state alone.
- **Failure outside its training range:** on one test built from the Kepler-307 system, 87% of unstable systems were called stable.

**A formula with no simulation, scored on the same held-out systems** (Cranmer et al. 2021, Table 1):

| Estimator | AUC, systems near resonance | AUC, random systems |
| --- | --- | --- |
| Formula from overlapping resonances ([Petit et al. 2020](https://doi.org/10.1051/0004-6361/202038764)) | 0.530 | 0.517 |
| SPOCK | 0.946 | 0.949 |
| Cranmer et al. neural network | 0.952 | 0.939 |
| Best possible, given chaos | 0.992 | 0.989 |

Petit et al. designed their formula for circular orbits, and the test systems are not circular. The authors' comment: "such analytical estimates perform poorly in the generic eccentric case".

**Other items.**

- **Volk & Malhotra 2024:** one number measuring how many frequencies a short simulation contains, scored on a 40% test share of about 20,000 systems. Alone it reaches AUC 0.75; with other inputs, 0.88.
- **Mardling 2008:** a recipe with no fitted numbers. Find the nearest resonance between the inner and outer orbits, compute the distance from it and the widths of its neighbours, and call the system unstable if the neighbours overlap. It was compared by eye with one grid of equal-mass, flat systems. The paper says it "will sometimes ... deem an unstable triple stable" near the boundary. A promised follow-up with stability maps was not found.
- **Iwakura, Funato & Makino 2025:** 8,000 equal-mass flat systems run for up to a billion inner orbits. The predictor is the share of low-frequency power in the first 1,000 inner orbits. AUC is above 98%, and accuracy is 0.98 to 0.99. For the stable class, precision is about 0.9 and recall about 0.7, because 95 to 97% of the systems are unstable. The threshold was chosen on the same 8,000 systems.
- **[Rath, Hadden & Lithwick 2022](https://doi.org/10.3847/1538-4357/ac5f57), three planets:** the simplest overlap rule "only agrees with numerical simulations at a very crude level". Agreement improves when resonances among all three planets are included.

**Three qualifications apply to every "yes" above.**

1. The outcome is never "regular forever". It is chaos within 3,000 orbits, or survival for a million to a billion orbits.
2. Chaos and instability are different outcomes. SPOCK: "55% of the systems with MEGNO values consistent with being regular (non-chaotic) were, in fact, unstable."
3. The predictors that score well use a short simulation. Those that use the starting state alone were compared by eye, or scored and found weak.

### A5. Search 3: trained predictors

**[Liao, Li & Yang 2022](https://doi.org/10.1016/j.newast.2022.101850), section 3.** This is the one item that predicts stability for repeating orbits of the general problem and scores it on held-out orbits.

- **Inputs:** the two mass values only.
- **Output:** stable, unstable or not periodic, where "stable" means linearly stable.
- **Data:** two orbit families, each with its own model. The first has 29,150 stable, 0 unstable and 3,128 non-periodic orbits. The second has 16,739 stable, 19,156 unstable and 5,900 non-periodic.
- **Score:** 99.94% and 99.52% on a random 5% test share. In the second family, 846 of 852 stable and 943 of 946 unstable test orbits were labelled correctly.
- **Limits:** a random split inside one smooth family tests filling in between known neighbours. It does not test transfer to unseen families. The label is linear stability, which is cheap to compute directly.

**[Wan et al. 2026](https://arxiv.org/abs/2611.08634), a public benchmark for a close pair plus a distant third.** It uses 111,936 systems for training and 24,000 for testing, all near the stability boundary.

| Predictor | Uses | Accuracy | AUC |
| --- | --- | --- | --- |
| Mardling–Aarseth formula | Starting state | 0.619 | 0.753 |
| Vynatheya formula | Starting state | 0.660 | 0.754 |
| Vynatheya neural network | Starting state | 0.727 | 0.909 |
| Boosted trees | Starting state | 0.805 | 0.853 |
| Boosted trees | Start of the simulation | 0.933 | 0.985 |

**Other trained predictors**, all for other kinds of system:

- A planet around a double star, at least 86% near the boundary ([Lam & Kipping 2018](https://doi.org/10.1093/mnras/sty022)).
- A small body around a planet, 98.48% ([Pinheiro et al. 2025](https://doi.org/10.1051/0004-6361/202451831)).
- A warning from a simpler three-body setting: a learning method "fails" because the boundary between outcomes is fractal ([Payot et al. 2023](https://arxiv.org/abs/2311.18010)).

**Counting conserved quantities as a test.** [Osmanov 2025](https://doi.org/10.1140/epjb/s10051-024-00840-y) states: "If the algorithm discovers that the number of conserved quantities is fewer than the system's degrees of freedom, it indicates that the system's behavior is chaotic." This is the closest published statement of Part 1 used as a test. It is applied to two simple systems, not to three bodies, and is not scored on held-out cases.

**Nothing found for:**

- a stability predictor scored across different families of repeating orbits;
- a trained regular-or-chaotic classifier for comparable masses with no close pair;
- a count of conserved quantities used to classify three-body motions;
- a trained stability predictor for catalogues of the restricted problem (one body of negligible mass).

### A6. What S would have to beat

| Kind of system | Strongest existing baseline | What S must do |
| --- | --- | --- |
| Close pair plus a distant third | AUC about 0.91 from the starting state; about 0.985 with a short simulation (Wan et al. benchmark) | Beat those figures on the same public test split |
| No close pair, comparable masses | None. Labelled maps exist; 28 to 84% of motions are regular, depending on the setup | Beat the majority guess and a short-simulation chaos indicator. Expect a fractal boundary |
| Catalogues of repeating orbits | 99.5% within one family, masses as input. The direct linear stability calculation is cheap and is the real competitor | Score on families held out entirely. State which label is used. Beat or explain the direct calculation |
| Restricted-problem catalogues | None trained. The catalogue already stores a stability number for every orbit | Predict that number on held-out families |

### A7. Where the notes disagree or needed correcting

- **Liao, Li & Yang 2022.** One note counts it as a match and another as related only. My reading: it matches in form, because it is scored on unseen orbits. It is not resonance-based, and it only fills in between neighbours within one family.
- **Chen et al., 75 or 74 unstable orbits.** The two figures come from the abstract and the body. Not reconciled.
- **Chen et al., 154 not 185.** My search brief said KAM stability was proved for 185 orbits. The paper proves it for 154; 185 is the number of catalogue flags it re-examined.
- **Mardling.** The brief pointed to a 2013 paper. The comparison with simulations is in a different 2008 conference paper, and the 2013 paper defers its test to a follow-up that was not found.
- **Iwakura et al. scores.** One agent read only the abstract and found no figure. The figures here come from the agent who read the paper's sections 2 and 3.
- **Papers named in the brief but not found:** "Zhang, Naoz & Will 2023" and "Bailey, Gilbert & Fabrycky 2022".

### A8. How far each key source was read

| Source | Read by the agents |
| --- | --- |
| Chen et al. 2026 | In full by one agent, in part by two. Unrefereed; nothing reproduced |
| Hristov et al. 2026 | In full, arXiv version. Not compared with the journal version |
| Kapela & Simó 2017 | In full, arXiv version |
| SPOCK (Tamayo et al. 2020) | Feature table and results sections |
| Cranmer et al. 2021 | Abstract and Table 1 |
| Volk & Malhotra 2024 | Abstract, one section and Table 1 |
| Mardling 2008 | In full |
| Iwakura et al. 2025 | Sections 2 and 3 |
| Hadden & Lithwick 2018 | One section |
| Liao, Li & Yang 2022 | Section 3, arXiv version, not the journal version |
| Wan et al. 2026 | Full text opened and the quoted table read, arXiv version. Unrefereed |
| Trani et al. 2024 | Abstract and a keyword scan of the text |
| Asteroid studies | One in full, one by keyword search of the text; the rest as abstracts or through a summarising tool |
| Single-system KAM papers | Abstracts or records only |
| Osmanov 2025 | Full text opened and the quoted passage read, arXiv version |

### A9. What was not searched or not verified

- **Indexes not used:** NASA ADS, zbMATH, MathSciNet and Google Scholar.
- **No citation chasing.** Papers citing Mardling 2008, Hadden & Lithwick 2018 and Hristov et al. 2026 were not listed. That is the likeliest place for an unseen predictor to appear.
- **Rate limits.** The arXiv, OpenAlex and Semantic Scholar interfaces refused many requests. The arXiv listing search requires every term to match, so its zero counts are weak evidence.
- **Unopened leads:** two theses on machine learning for three-body chaos and for restricted-problem orbits (Padova, TU Delft); [Pinto 2026](https://doi.org/10.1007/s10569-026-10307-0) on chaos in the free-fall three-body problem, whose abstract was not available; and Mardling's book chapter of 2008.
- **Language and venue.** English-language journals and arXiv only. Russian-language work on stability regions, cited by Hristov et al., was not examined. Theses and conference papers were not searched.
- **No number was reproduced.** Nothing here was recomputed by the project.

### A10. Search log and full notes

- **Search 1:** 26 arXiv queries, 29 Crossref queries and 5 web searches.
- **Search 2:** 13 arXiv queries and 4 web searches.
- **Search 3:** 14 arXiv queries (2 failed), 7 arXiv listing searches, 14 OpenAlex searches, 4 screens of citing papers and 13 web searches.

Every query, hit count and unverified item is in the project's research notes, in the folder `research_notes/Three body regularity predictor prior art/`:

- `kam_across_catalogues.md`
- `resonance_predictors.md`
- `learned_predictors.md`
