# What decides which three-body systems are stable?

*Discussion draft, 24 December 2026. Written by Claude with AI research agents, as a starting point for revisiting the project's founding hypothesis. It has not been reviewed by a human mathematician. Sources: the project's literature review of the same date, plus a further check of about 60 papers on stability criteria.*

The thesis is already true in pieces. For several precise meanings of "stable", the literature names the quantity that decides it. What the literature rules out is one simple quantity that decides the strongest meaning, regular motion forever, across the whole problem, because the boundary between stable and unstable states is fractal. For a new "something" to be defined or discovered, seven things would need to be true: three are choices we make, two have evidence behind them, and two are open. The most promising restatement keeps the instinct behind the founding hypothesis: the stable part of the three-body problem is the part where hidden conserved quantities survive, and the question is what decides where they survive.

## The thesis

**Thesis.** Something determines which three-body configurations are stable and which are not.

Two guards are needed before this says anything.

**It must not be true by definition.** The list of stable states is itself a "something": the function that is 1 on stable states and 0 on the rest. The founding hypothesis fell into the same trap, since every system is a projection of an integrable one in a trivial sense. So the something, called S below, has to be cheaper than the answer it gives. It should be computable from the starting state, or from a short stretch of motion, without following the system for the whole time it predicts. It should also need far fewer numbers than the full state. In space, once position, orientation and overall size are removed, a three-body state is ten numbers: two mass ratios and eight for shape and motion (my own count; eight in the plane).

**"Stable" and "configuration" must be pinned down.** The literature uses "stable" in at least five ways, and what decides stability differs for each.

## Five meanings of stable

| Meaning | In plain words | What decides it | Kind of answer |
| --- | --- | --- | --- |
| **1. Hill stability** | A close pair can never be approached or broken up by the third body | One number built from conserved quantities, energy × (angular momentum)², scaled by the masses and compared with its value at a collinear configuration; plus which region the system starts in ([Petit, Laskar & Boué 2018](https://doi.org/10.1051/0004-6361/201833088), Proposition 1, attributed to [Marchal & Bozis 1982](https://doi.org/10.1007/BF01230725)) | A theorem, but one-sided: it guarantees stability when the condition holds and says nothing otherwise. It does not stop the third body escaping, and Hill-stable chaotic orbits exist |
| **2. Linear stability of a repeating orbit** | Small pushes do not grow, to first order | For the Lagrange triangle, exactly two numbers: a mass number β and the eccentricity. The circular case is stable exactly when β < 1 (Gascheau 1843, Routh 1875, as cited in [Hu, Long & Sun 2014](https://doi.org/10.1007/s00205-014-0749-6)). The circular Euler line is unstable for all masses ([Zhou & Long 2017](https://doi.org/10.1007/s00205-017-1154-8)). The figure-eight is stable at equal masses ([Kapela & Simó 2007](https://doi.org/10.1088/0951-7715/20/5/010)) and only in a narrow mass interval ([Galán et al. 2002](https://doi.org/10.1103/PhysRevLett.88.241101), numerical) | Exact for a few special orbits; computed case by case for the rest |
| **3. Regular forever** | The motion stays on a smooth surface (a torus) and never turns chaotic | Whether extra conserved quantities exist around that motion. They do on a set with gaps at every scale ([Pöschel 1982](https://doi.org/10.1007/BF01230665)), proven to have positive volume for small planetary masses ([Féjoz 2004](https://doi.org/10.1017/S0143385704000410)) | Existence theorems only. No sharp criterion |
| **4. Nothing nearby ever drifts away** | Every neighbouring state stays close for all time | Unknown. Slow drift between tori (Arnold diffusion) is claimed for the full planar problem in an unrefereed preprint ([Capiński & Gidea 2025](https://arxiv.org/abs/2504.09273)). Herman's "oldest open question in dynamical systems" asks whether bounded orbits are nowhere dense ([Herman 1998](https://doi.org/10.4171/dms/1-2/76)) | Open, and probably false for most states |
| **5. Survives a set time** | Not disrupted within, say, 100 outer orbits | Fitted formulas and trained classifiers in a handful of orbital numbers. On one test set, published formulas score 86% to 93% and a neural network 95% ([Vynatheya et al. 2022](https://doi.org/10.1093/mnras/stac2540)) | Empirical, for hierarchical triples (a close pair plus a distant third) |

## What the literature rules out

**The known conserved quantities are not enough.** Regular and chaotic motions coexist at the same energy and angular momentum: regular trajectories occupy up to 32% of the phase space in one survey ([Trani et al. 2024](https://doi.org/10.1051/0004-6361/202449862); the percentage differs between versions of the paper). Beyond Hill stability, S has to depend on where in the state space the system sits.

**The boundary is fractal.** For hierarchical triples, the boundary between stable and unstable orbits "is fractal in the initial phase space", so "any criterion based only on partial initial conditions is destined to be approximate at best" ([Lalande & Trani 2022](https://doi.org/10.3847/1538-4357/ac8eab)). For two planets, the boundary between regular and chaotic motion "exhibits fractal structure" ([Hadden & Lithwick 2018](https://doi.org/10.3847/1538-3881/aad32c)). No smooth formula can trace such a boundary exactly.

**S cannot be a new conserved quantity given by an ordinary formula.** This step is my own reasoning. If stability means "for all time", it is a property of a whole trajectory, so the stable states form a set the motion never leaves. The most natural S would be a new conserved quantity. One that is an ordinary (meromorphic) formula valid across a region is excluded for all positive masses ([Morales-Ruiz & Simon 2009](https://doi.org/10.3934/dcds.2009.24.1225), read in preprint). What survives is weaker: conserved quantities that exist only on the stable set itself, as in meaning 3.

**Stability labels are fragile.** An unrefereed preprint from 22 December 2026 re-examined 185 orbits listed as numerically stable and found 75 linearly unstable, some with growth times beyond trillions of orbital periods ([Chen et al. 2026](https://arxiv.org/abs/2612.37210)). The project's own WP1 test found six wrong stability labels in its reference data. Any test of S is only as good as its labels.

## What would need to be true

| # | Condition | Where it stands |
| --- | --- | --- |
| 1 | We fix one meaning of "stable" and one class of systems | Our choice |
| 2 | In that class, far fewer numbers than the full state decide stability | True for Hill stability (one number plus masses) and the Lagrange triangle (two). Good evidence for hierarchical triples, where a formula in about five orbital numbers reaches 93%. Suggestive for repeating orbits: one family holds 13,315 linearly stable members among 135,445 as the masses vary ([Li, Li & Liao 2021](https://doi.org/10.1007/s11433-020-1624-7)), and a 2026 search reports "four stability regions" ([Hristov, Hristova & Tanikawa 2026](https://doi.org/10.1016/j.newast.2026.102528)). Unknown in general |
| 3 | S can be computed without watching the system for the whole time it predicts | True for meanings 1 and 2. For meaning 3 the working tools need a stretch of the trajectory, so they diagnose; they do not explain. Whether anything cheaper exists is open |
| 4 | S has a mechanism, so we can say why | Partial candidates only: overlapping resonances (a rule of thumb, not sharp), index theorems (one-directional), survival of local conserved quantities |
| 5 | The labels we test against can be trusted | Not for ordinary floating-point labels. It needs computer-assisted bounds, or a stated finite time span |
| 6 | S predicts cases it has not seen, and beats a baseline | Ours to design: declared candidates, a held-out set, planted controls. This is the discipline WP3 already uses |
| 7 | We accept the form the answer can take | For meanings 3 and 4 an exact formula is ruled out. What is attainable is a rigorous one-sided condition, an exact rule for a narrow class, or a prediction with a stated error rate |

## Candidate somethings

| Candidate | What it would decide | State of knowledge | What the project could do |
| --- | --- | --- | --- |
| **A. Energy × (angular momentum)²** | Hill stability | Theorem | Use as a baseline and a control |
| **B. Mass number and eccentricity** | Linear stability of the Lagrange triangle | Known exactly | Calibrate WP4's code on it. Linear stability and the Galois obstruction are read from the same equation, the variational equation along an orbit (my observation) |
| **C. Resonance spacing against width** | Onset of chaos | A rule of thumb for planetary and hierarchical systems; its authors say it is "not a sharp boundary" | Baseline |
| **D. Local conserved quantities** | Regular or chaotic | Established in principle (Pöschel). Machine-learning counts of them depend on the region sampled; any system has many near a single point ([Adriazola et al. 2026](https://arxiv.org/abs/2610.23760), preprint) | Run WP3's test region by region over long times. It should find extra conserved directions on regular islands and none in the chaotic sea |
| **E. Orbit topology and scaled period** | Linear stability of repeating orbits? | The period follows a simple law in the orbit's topology ([Dmitrašinović & Šuvakov 2015](https://doi.org/10.1016/j.physleta.2015.06.026); [Li & Liao 2017](https://doi.org/10.1007/s11433-017-9078-5)). A 2018 test found 21 linearly stable orbits among several hundred, including all the simplest of each sequence ([Dmitrašinović et al. 2018](https://doi.org/10.1088/1751-8121/aaca41)). No stability law is stated | Test on WP1's family and the public catalogues |
| **F. Index parity** | Instability | One-directional theorems: an odd index implies instability of relative equilibria ([Barutello, Jadanza & Portaluri 2014](https://doi.org/10.1016/j.jde.2014.05.017)). The figure-eight is an action minimiser yet stable, so no general rule holds | Candidate feature |
| **G. Trained classifier** | Survival for a set time | 95% for hierarchical triples | Baseline, not a mechanism |

## The founding hypothesis, restated

### Two terms first

- A **conserved quantity** is a number you can compute from the positions and speeds of the bodies that never changes as they move. Energy is one. Angular momentum is another.
- A system is **integrable** when it has enough conserved quantities to pin its motion down completely. Each one removes a direction the motion could wander in. With enough of them, the motion is confined to a smooth doughnut-shaped surface (a torus), winds around it in a regular pattern forever, and can be predicted for all time. Two bodies are integrable, which is why a single planet around a star traces the same ellipse again and again.

Three bodies do not have enough. In space, three compatible conserved quantities are known and six are needed. With three missing, the motion has room to wander, and that room is where chaos comes from.

### What the original hypothesis said

The missing conserved quantities do exist, for every three-body motion. We cannot see them because we describe the problem in too small a space. Rewrite it in a larger space with extra dimensions (the "lift") and they would appear. Chaos would then be an illusion caused by how we look at the problem.

### Why that fails

- **Chaos is real.** It has been proven in several special cases of the three-body problem, and it belongs to the motion itself, not to the coordinates used to describe it.
- **A lift carries chaos with it.** For lifts of the kind the project built, a chaotic motion stays chaotic in the larger space.
- **Theorems exclude the simplest version.** No extra conserved quantity given by an ordinary formula exists across a whole region of states ([Morales-Ruiz & Simon 2009](https://doi.org/10.3934/dcds.2009.24.1225)).

### What is true instead

The missing conserved quantities do exist, but only for some motions. Three-body motions come in two kinds:

| | Regular motions | Chaotic motions |
| --- | --- | --- |
| Missing conserved quantities | Exist around that motion | Do not exist |
| What the motion does | Stays on its torus and repeats a regular pattern forever | Wanders; tiny differences between two starts grow quickly |
| Predictable for all time? | Yes | No |
| How common | Proven to exist, for example for a star with two small planets ([Féjoz 2004](https://doi.org/10.1017/S0143385704000410)). One survey found them in up to about a third of the states it sampled ([Trani et al. 2024](https://doi.org/10.1051/0004-6361/202449862)) | The rest |

The two kinds are mixed together at every scale. Zoom in on a region of regular motions and there are thin gaps in it where the motion is not regular.

"Locally integrable" means exactly this: integrable in some places and not in others. The problem is not integrable as a whole, but around each regular motion it behaves as if it were.

### The restated hypothesis

**A three-body motion is regular forever exactly when the missing conserved quantities exist around it.**

This sentence is the standard picture from KAM theory, so it is not a new claim. What it does is turn your goal into a sharper question.

| | Original | Restated |
| --- | --- | --- |
| Where the hidden conserved quantities exist | Everywhere | Only around regular motions |
| Chaos | An illusion | Real, wherever they do not exist |
| The question | *What* are the hidden conserved quantities? | *Where* do they exist? |
| Standing | Not supported by the literature | Agrees with the theorems |

### Where S comes in

Predicting "regular forever" is the same as predicting where the missing conserved quantities exist. S is a test, computed from the starting state, that answers "they exist here" or "they do not". Nobody has such a test in general. That is the thing to discover.

Three consequences follow for the project:

- **WP3's null result becomes informative.** WP3 looked for extra conserved quantities and found none. On chaotic motions, that is what the restated hypothesis predicts. It also predicts that the same test would find them on regular motions. The project has not run that test, and it is a direct check of the idea.
- **S cannot be exact.** Because regular and chaotic motions are mixed at every scale, no simple formula can trace the boundary. S will be a prediction with a stated error rate, or a guarantee that only works one way.
- **"Forever" cannot be observed.** No simulation runs forever. To test S we need something to test it against, and there are two options: orbits where regular motion has been proven by computer-assisted proof, or orbits that stay regular over a long, fixed span in high-precision runs. Which we accept is a decision to make before testing.

## Dividing by zero

*Added 24 December 2026, in answer to a question: why not define the missing conserved quantities so that they are infinite or undefined wherever the motion is not regular forever?*

That structure is right, and it is how the mathematics already works. It cannot be one finite closed-form formula. It can be an endless sum, and the test for where that sum divides by zero is the S we are looking for.

### Why one finite formula cannot do it

- **The theorems already cover formulas that divide by zero.** The class they exclude is called meromorphic, which means a ratio of ordinary formulas that is allowed to blow up where the bottom is zero. A conserved quantity of the form top ÷ bottom, valid across a region, is excluded with the rest ([Morales-Ruiz & Simon 2009](https://doi.org/10.3934/dcds.2009.24.1225)).
- **A formula divides by zero in too few places.** The bottom of a formula is zero only on a thin set, like the surface of a ball inside a room. Everywhere else the formula is defined. We need the opposite. The regular motions are the thin set with gaps at every scale ([Pöschel 1982](https://doi.org/10.1007/BF01230665)), and the quantity has to be undefined throughout the gaps. A finite formula that is undefined on that much is undefined everywhere.

### What does work: a sum with infinitely many divisions

The classical way to write a missing conserved quantity is as an endless sum of terms. Contopoulos calculated a "third integral" this way in 1963 ([Contopoulos 1963](https://doi.org/10.1086/108903)).

- A regular motion has a few basic frequencies: how often each of its cycles repeats.
- Each term in the sum is divided by a whole-number combination of those frequencies, such as 2 × the first − 3 × the second.
- When a combination is exactly zero, the frequencies are in **resonance** (here 3 to 2) and that term divides by zero. When it is nearly zero, the term is huge.
- There is a term for every whole-number combination, so there are infinitely many chances to divide by zero, and some resonance lies arbitrarily close to any set of frequencies.

The sum settles to a finite value only where the frequencies stay far enough from every resonance, given how strongly the bodies pull on each other. There the conserved quantities exist and the motion is regular forever; this is what KAM theory proves. Elsewhere the sum fails: Siegel proved that in general the formal third integral does not converge (as reported by Contopoulos).

Your proposal, made precise, is therefore:

**The missing conserved quantities are an endless sum. They are undefined where that sum divides by zero, or nearly does. S is the test for whether it does.**

This also explains the fractal boundary. There is an undefined zone around every resonance, resonances are everywhere, and the zones get narrower as the resonances get more complicated.

### What this makes S

For a given motion, S compares two things for each resonance: **how far the motion's frequencies are from it**, and **how strongly it is driven**. The motion is regular forever when distance wins for every resonance.

- **It is symbolic where it matters.** Around a known regular orbit, each divisor and each term above it can be written in closed form. Every term is closed-form; only the whole sum is endless. The project's symbolic tools suit this.
- **It speaks about forever without simulating forever.** That is what you wanted from a closed form. The frequencies and terms are computed from one period of an orbit and its surroundings, with guaranteed error bounds, and the theorem then covers all time. This has been done for the figure-eight ([Kapela & Simó 2017](https://doi.org/10.1088/1361-6544/aa4ff3)) and, in an unrefereed preprint, for spatial orbits ([Chen et al. 2026](https://arxiv.org/abs/2612.37210)).
- **Cutting the sum short gives a weaker promise.** Checking resonances only up to some complexity ignores zones that are extremely narrow. The result is regular motion for a very long time, not forever. Stability over exponentially long times is proven for the planetary problem ([Niederman 1996](https://doi.org/10.1088/0951-7715/9/6/017)).
- **It covers most nearby motions, not every one.** Around a good orbit, most starting states are regular forever and a thin remainder is not.

### What would be new

The sum and the theorem are classical, and proofs for individual orbits exist. What the papers checked do not contain is S used as a **predictor across a catalogue**: compute the resonance distances and driving strengths for thousands of orbits, predict which are surrounded by regular motion, and test the predictions against proven or long-run cases. That is an absence in what was read, not a searched negative.

## A first test

- **Class:** planar repeating orbits with equal masses and zero angular momentum, where public catalogues are largest (24,582 initial conditions in [Hristov et al. 2024](https://doi.org/10.1007/s10569-023-10177-w); 971 linearly stable ones in Hristov, Hristova & Tanikawa 2026). The alternative is the Li, Li & Liao family, where WP1 already holds 169 members.
- **Meaning:** regular forever. Linear stability with validated error bounds is the first filter, since a repeating orbit that fails it is not surrounded by regular motions.
- **Controls first:** reproduce the β < 1 rule for the Lagrange triangle and the stability of the figure-eight.
- **Declared candidates:** the resonance test from "Dividing by zero" as the main one, with A, E and F and a WP3-style count of local conserved quantities (D) alongside.
- **Held-out set and baseline** fixed before any candidate is scored.
- **Result stated in the project's existing form:** "S predicts stability of type X on domain Y with error Z", or a bounded null.

## Decisions and open questions

**Decided, 24 December 2026:**

- "Stable" means **regular forever** (meaning 3 above).
- The goal is an S that **predicts** whether a three-body motion is regular forever.

**Still open:**

1. **Which class of systems?** A close pair with a distant third has strong existing criteria to beat. Systems like the figure-eight have fewer results and more room.
2. **What counts as "regular forever" when we test S?** Proven cases only (few, but certain), or regular over a long fixed span in high-precision runs (many, but a stand-in for forever).
3. **Is prediction enough, or must S also explain?** A trained classifier can predict without saying why.

## Sources and limits

- **Verified records.** Each paper linked above was checked against a bibliographic record on 24 December 2026. How much of each was read (full text, abstract, or record only) is tagged in `research_notes/Three body stability determinants/stability_criteria.md` and `research_notes/Three body integrability literature update/`.
- **My own reasoning, not literature:** the triviality guard, the count of ten numbers, the step from "stable for all time" to "conserved quantity", the link between WP4's equation and linear stability, the plain-language account of the restated hypothesis, and the proposed test.
- **Standard theory, not re-checked against sources for this page:** the account of sums with frequency divisors, resonances, and the condition under which KAM theory makes the sum converge.
- **Not verified:** whether the Lagrange triangle is stable beyond first order (no source found); the width of the figure-eight's stable mass interval; the Gascheau and Routh originals (cited through Hu, Long & Sun); the regular-fraction percentage in Trani et al.
- **Preprints:** Capiński & Gidea 2025, Chen et al. 2026 and Adriazola et al. 2026 are unrefereed.
- **Coverage:** the stability check was a targeted list of about 60 papers, not a full survey. Criteria for non-hierarchical systems may exist that it did not reach.
