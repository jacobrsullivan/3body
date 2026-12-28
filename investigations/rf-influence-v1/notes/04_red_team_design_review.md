# Red-team review of the campaign design

*Written 24 December 2026 by the red-team agent, before PROTOCOL.md is frozen. Scope: the design in
`CHARTER.md` and the earlier page `reports/Three body regularity hypothesis.md`. Units: G = 1.*

The job here is to attack the design as a hostile but fair referee would, and to turn each attack
into something the frozen protocol must contain. Nothing below is a campaign result.

**How each statement is marked.**

- **[run]** I computed it for this note. Script: `notes/04_red_team_checks.py`. Output:
  `notes/04_red_team_checks_output.json`. Double precision, one orbit (the figure-eight) or
  synthetic data. Illustrations, not tests.
- **[page]** Taken from the hypothesis page as its agents recorded it. I did not open the papers.
- **[recall]** Standard material from memory, not re-checked against a source.
- **[record]** I confirmed on Crossref that a paper with this title, authors and DOI exists. I did
  not open the paper, so what I say it contains is still recall.
- **[argument]** My reasoning. Check it.

## Verdict in brief

1. **The headline candidate is a re-computation.** C1 at a converged truncation is the Floquet
   calculation written in Fourier space. Agreement between C1 and O1 is guaranteed and proves
   nothing about the owner's assumption. On the figure-eight the two agree to 1 part in 10¹¹ once
   enough terms are kept [run].
2. **Low truncations are not harmlessly "approximate"; on the best-known stable orbit they give
   the wrong answer.** Keeping tidal harmonics up to K = 0, 2, 4 or 8 calls the figure-eight
   strongly unstable [run]. So "a few harmonics suffice" is an open empirical claim that can fail,
   which is what makes it worth testing.
3. **Two of the three outcome levels coincide on catalogue orbits for a reason, not by luck.** An
   exact low-order resonance is a measure-zero event [argument]. A yes/no test of level 3 is
   therefore a test of level 1 with a longer name.
4. **The label is a knife edge.** Linear stability flips on differences as small as 10⁻⁵⁴ [page].
   No simulation can see that, and no short formula can resolve it. The share of such orbits in
   the test set, not the quality of S, may set the score.
5. **The catalogues are not samples of independent orbits.** Random splits will score near 100%
   with no transferable knowledge at all (0.997 against 0.51 in a synthetic example [run]).
6. **"Iterate until you have found the solution" is a stopping rule that always succeeds.** With
   40 independent test units and 50 signal-free candidates, the best one reaches AUC 0.73 at the
   median [run].
7. **The owner's assumption, as written, cannot be falsified.** Read generously it is already a
   theorem (Floquet plus KAM); read strictly it is an existence claim over all formulas. The
   protocol must replace it with bounded statements that can fail.

## 0. Supporting calculations

All from `notes/04_red_team_checks.py`, run with
`.env/bin/python` (Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1). Seeds fixed. Runtime about 90 s.

### 0.1 Figure-eight: variational equations against Hill matrices

Three unit masses in the plane, starting state from the hypothesis page, velocity and period
refined here until the orbit closed (largest closure error 4.8 × 10⁻¹³). State and variational
equations integrated with SciPy DOP853 at tolerance 10⁻¹³.

| Quantity | Value |
| --- | --- |
| Period T | 6.325914009781 |
| Stability angles ÷ 2π (two non-trivial pairs) | 0.008422724714 and 0.298092529003 |
| Largest distance of a non-trivial multiplier from the unit circle | 1.7 × 10⁻¹³ |
| Symplectic residual of the monodromy matrix | 4.1 × 10⁻¹² |
| Largest distance from 1 of the eight trivial multipliers | 1.5 × 10⁻⁵ |

The two angles match the values I recall from Simó's work (0.00842272, 0.29809253) [recall].

**Trivial multipliers are 10⁸ times less accurate than the others.** Eight multipliers equal 1
exactly, and they sit in defective blocks, so an error ε in the matrix moves them by about √ε
[recall for the mechanism; the 1.5 × 10⁻⁵ is run]. Any stability flag that thresholds
"distance from the unit circle" on all twelve multipliers in double precision cannot resolve
instabilities below about 10⁻⁵ on this orbit.

**Hill matrix with Bloch blocks −N…N, all tidal harmonics that fit.** "Angle error" compares with
the variational result. "Largest real part × T" is over every eigenvalue in the central strip; it
is zero for a stable orbit.

| N | Eigenvalues in strip (expect 12) | Largest real part × T | Angle error, non-trivial pairs | Largest of the other eight exponents × T (exact value 0) |
| --- | --- | --- | --- | --- |
| 2 | 16 | 7.7 | not resolved | — |
| 4 | 16 | 4.8 | not resolved | — |
| 6 | 10 | 1.8 × 10⁻⁷ | not resolved (nearest is 8.0 × 10⁻² away) | — |
| 8 | 12 | 1.3 × 10⁻⁷ | not resolved (nearest is 4.2 × 10⁻² away) | — |
| 12 | 12 | 2.4 × 10⁻⁷ | 1.5 × 10⁻³ | 0.21 |
| 16 | 12 | 3.3 × 10⁻⁷ | 5.0 × 10⁻⁵ | 3.0 × 10⁻² |
| 24 | 12 | 2.8 × 10⁻⁷ | 2.5 × 10⁻⁸ | 7.8 × 10⁻⁴ |
| 32 | 12 | 1.7 × 10⁻⁷ | 1.3 × 10⁻¹¹ | 1.3 × 10⁻⁵ |
| 48 | 12 | 4.8 × 10⁻⁷ | 5.7 × 10⁻¹² | 8.0 × 10⁻⁶ |

- **From N = 12 the non-trivial angles converge geometrically to the variational answer.** This
  is the circularity of section 1, measured.
- **N = 2 and N = 4 call the orbit unstable,** with multiplier about e^7.7 ≈ 2,000 and
  e^4.8 ≈ 120.
- **N = 6 and N = 8 show no real part, but their angles are wrong.** At N = 8 the strip holds
  angles 0.256, 0.131, 0.074 and 0.019 where the true ones are 0.298 and 0.008. A correct
  verdict from an unconverged spectrum is not evidence that the truncation works.
- **The exponents that should be zero converge far more slowly than the others.** At N = 12 the
  strip holds three small angles: 0.0335, 0.0100 and 0.0038. One is the genuine 0.0084, shifted;
  two are spurious. A reader who did not already know the answer could not tell which.

**Hill matrix at N = 48, keeping only tidal harmonics up to K.** This is the "how few harmonics
suffice" question.

| K | Largest real part × T in strip | Verdict at any tolerance below that | Angle error of the pairs nearest the true ones |
| --- | --- | --- | --- |
| 0 | 7.75 | unstable (wrong) | not resolved |
| 2 | 7.72 | unstable (wrong) | not resolved |
| 4 | 5.84 | unstable (wrong) | large pair 1.4 × 10⁻²; small pair not resolved |
| 8 | 1.26 | unstable (wrong) | not resolved |
| 12 | 0.20 | unstable (wrong) | large pair 2.1 × 10⁻³; small pair not resolved |
| 16 | 6.0 × 10⁻² | unstable (wrong) | 4.4 × 10⁻⁴ |
| 24 | 9.8 × 10⁻⁴ | unstable (wrong) | 3.7 × 10⁻⁷ |
| 32 | 3.3 × 10⁻⁵ | unstable (wrong) | 4.1 × 10⁻¹⁰ |

- **K = 0 is the time-averaged field.** Its four non-zero eigenvalues are 1.2565 (twice) and
  1.5020 (twice), all repelling. Every planar orbit gets "unstable" from K = 0, because the trace
  of the in-plane averaged tensor is a sum of positive terms (m_i + m_j) ⟨1/r_ij³⟩ [argument].
  K = 0 is a constant classifier.
- **From K = 16 both genuine pairs are present and on the unit circle** (real part × T below
  10⁻¹³), **but two spurious pairs sit beside them.** At K = 16 the strip holds the genuine
  angles 0.2980 and 0.0080, a spurious angle 0.0182, and a spurious real pair ±0.060. At K = 24
  the spurious ones have shrunk to 0.0005 and ±0.001.
- **The likely cause is the trivial directions.** Four of the eight zero exponents survive
  truncation exactly (drift of the whole system). The other four rely on the orbit's own velocity
  solving the linearised equations, and truncating the tidal tensor breaks that identity
  [argument for the cause; the numbers are run].
- So in plain Cartesian coordinates, a truncated rhythm table says "unstable" for a stable orbit
  at every K tested up to 32, unless the trivial directions are removed first. Removing them by
  matching to the known answer, as my script does, is not available to a blind predictor.
- **The tidal rhythm table is not short.** The harmonic sizes (2-norms) for j = 0…8 are 1.50,
  0.43, 1.91, 1.52, 2.19, 1.80, 1.82, 1.41, 1.20. Harmonics 2 to 6 are larger than the average.
  The size falls below 10⁻³ of the largest only at j = 25. The orbit itself needs about 14
  harmonics for 10⁻⁵ [page]. The figure-eight has no close approach (closest pair 0.69); orbits
  with close approaches will be worse [argument].

### 0.2 Magnus series for the same orbit

A sufficient condition for the Magnus series over [0, T] to converge is ∫₀ᵀ ‖B(t)‖₂ dt < π, where
x′ = B(t) x is the linearised system [recall; Moan & Niesen, "Convergence of the Magnus Series",
[record](https://doi.org/10.1007/s10208-007-9010-0)].

| Quantity | Value |
| --- | --- |
| ∫ ‖B‖ dt, velocities unscaled | 55.97 |
| ∫ ‖B‖ dt, best constant rescaling of velocities | 20.81 |
| π | 3.14 |

The condition is missed by a factor of 6.6 on the mildest orbit available. It is sufficient, not
necessary, so this does not prove divergence. It does mean C2 has no convergence guarantee here,
and I did not minimise over other changes of variable.

### 0.3 Best of many signal-free candidates

Independent, balanced test units. Each candidate is pure noise. The sign of each score is chosen
after the fact. 2,000 repetitions.

| Independent test units | Candidates tried | Best AUC, median | Best AUC, 95th percentile |
| --- | --- | --- | --- |
| 20 | 1 | 0.59 | 0.76 |
| 20 | 50 | 0.82 | 0.91 |
| 40 | 10 | 0.67 | 0.76 |
| 40 | 50 | 0.73 | 0.80 |
| 40 | 200 | 0.77 | 0.83 |
| 100 | 50 | 0.64 | 0.69 |
| 100 | 200 | 0.67 | 0.71 |

With a threshold tuned on the same data, the best of 50 candidates on 40 units reaches accuracy
0.73 at the median.

### 0.4 Random split against family split, synthetic

40 families of 50 members. Each family is a tight cluster in feature space and carries one
coin-flip label. Nothing transfers between families, so the honest score is 0.5.

| Split | Accuracy of nearest-neighbour |
| --- | --- |
| Random 5% test share | 0.997 |
| 8 whole families held out | 0.51 (standard deviation 0.16 across repetitions) |

The 0.16 is its own warning: with 8 held-out families, one score can land anywhere from 0.2 to
0.8 by chance.

## 1. Circularity

### The objection

For the linearised motion x′ = B(t) x around a periodic orbit, the Floquet exponents are the
eigenvalues of Hill's infinite matrix built from the Fourier coefficients of B [recall; Deconinck
& Kutz 2006, [record](https://doi.org/10.1016/j.jcp.2006.03.020); convergence in Curtis &
Deconinck 2010, [record](https://doi.org/10.1090/s0025-5718-09-02277-7)]. C1 and O1 are two
numerical methods for one number. Section 0.1 shows the agreement on one orbit.

Three consequences:

- **C1 scored against O1 measures software correctness.** A disagreement is a bug. An agreement
  is expected. Neither bears on the assumption.
- **C1 and O1 need the same input.** Both need the orbit over one full period. The variational
  equations add a constant factor to that cost. C1 saves nothing.
- **"Symbolic at every truncation" does not separate C1 from direct computation.** A Taylor
  integrator with fixed steps is also a finite algorithm whose every step is closed-form. The
  charter's item 1 ("formula or finite algorithm whose every step is closed-form") admits the
  direct calculation as a "solution". The protocol needs a size limit on S, or the word
  "symbolic" excludes nothing.

### Two truncations that must not be confused

- **N, the size of the Bloch ansatz.** Numerics only. Raising N uses the same information better.
- **K, the number of tidal harmonics used.** Information. Lowering K withholds data from S.

A claim about N is a claim about a numerical method. Only a claim about K, or about the size of
the formula, is a claim about an "influence". Section 0.1 shows they behave differently: the
false instability is gone from N = 6 (though the angles are right only from N = 12), while it is
still present at K = 32.

### When a result about C1 is a prediction

All of these must hold [argument]:

1. **S is frozen before the test labels are opened:** its formula, K, N, coordinates, the rule
   for trivial directions, and the decision threshold.
2. **S uses strictly less than the full calculation:** a stated K and a stated formula size, the
   same for every orbit. A truncation chosen per orbit "until converged" is numerics.
3. **S is scored against a label made by a different route** (variational equations at high
   precision), on orbits from families S has not seen.
4. **S is compared with the matched-information numeric baseline:** the exact Floquet calculation
   for the K-truncated tidal field. This isolates what the symbolic form adds beyond the
   truncation.
5. **No oracle steps.** Identifying which eigenvalues are "the trivial ones", or which branch of
   an exponent to take, by looking at the true answer is forbidden.

### Legitimate and empty claims

| Claim | Status |
| --- | --- |
| "C1 at N ≥ N₀ reproduces O1 to d digits on n orbits" | Legitimate as a cross-check of the labeller in phase 3. Never reported as predictive accuracy |
| "Error falls geometrically in N" | Legitimate numerical observation. Expected from theory for smooth periodic coefficients [recall], so not a finding about three bodies |
| "Accuracy as a function of K, with K fixed in advance, on held-out families" | Legitimate. It measures how much of the stability information sits in low harmonics. It can fail (section 0.1) |
| "A fixed formula of stated size in the first K harmonics beats the baselines on held-out families" | Legitimate, and the only C1 claim that is a prediction in the charter's sense |
| "S, evaluated at a few points of a continuation family, predicts where along the family stability changes" | Legitimate and strong. It is the three-body analogue of Routh's criterion: a boundary, not a re-check |
| "Among linearly stable orbits, a graded S predicts the measured size of the regular region better than the linear margin does" | Legitimate. Direct computation is expensive here, so S could earn its keep |
| "C1 predicts linear stability with ~100% accuracy" at a converged truncation | Empty. It is the definition |
| "C1 agrees with an independently computed outcome" offered as support for the assumption | Empty. Floquet theory guarantees it |
| "The minimum K needed is small", where K was read off after seeing the answers | Empty unless K was fixed on development data and confirmed on untouched orbits |
| "C1 agrees with the catalogue's stability flags" | Empty or worse. The flags are wrong near the boundary (section 3) |
| "The influence exists, because C1 works" | Empty. That the tidal field over a period fixes linear stability is Floquet's theorem |

### The same audit for the other candidates

| Candidate | Where the circle hides |
| --- | --- |
| C2 effective static field | The first term is the K = 0 average, which says "unstable" for every planar orbit (section 0.1). Higher terms come from a series with no convergence guarantee here (section 0.2). The order kept is then a tuning knob. If the series is applied over short sub-intervals where it does converge, the product is a Magnus integrator, which is direct computation again |
| C3 resonance margin | "The neighbours' natural frequencies" must be defined. If they are the Floquet exponents of the full problem, the input is the outcome, and the margin is the distance to a collision of multipliers, which is the label with a number attached. If they come from the averaged field, they are not real frequencies in the plane (section 0.1) |
| C4 index parity | The sign of a Hill determinant is a function of the multipliers. Odd parity can prove instability; even parity proves nothing [recall]. It is one-sided and must be scored as such |
| C4 syzygy word | The word identifies the family. Under a random split it is a carrier of leakage. Under a family split every test word is new, so only numeric summaries (length, counts) can transfer |
| C5 action twin rule | Needs both twins in the catalogue. Catalogues list what a search converged to, so pairs are incomplete in a biased way |
| C6 distilled law | Symbolic regression searches millions of expressions. Its real number of comparisons is far beyond the table in section 0.3 |

## 2. The outcome

### What each proxy answers

"Regular forever" is not observable. The three proxies answer three different questions, and the
campaign must say which one S is predicting.

| Proxy | Question it answers | How it misleads |
| --- | --- | --- |
| O1 multipliers | Does a small displacement grow, to first order? | Says nothing about size of the regular region. Flips on differences far below anything observable. "On the unit circle" is not enough: repeated multipliers with a defective block give growth [recall] |
| O2 order-4 non-resonance and twist | Do the hypotheses of one KAM theorem hold? | Passes with any margin above zero, so passes almost always (below). Gives no size. Failing proves nothing [page]. Without interval arithmetic it is not the theorem's hypothesis, only a number that looks like it |
| O3 long runs of neighbours | Do sampled neighbours at distance ρ look regular for N periods? | Finite time, finite ρ, finite sample, tuned indicator thresholds, round-off. Slow chaos and sticky orbits look regular. Escape and chaos are different outcomes [page: 55% in SPOCK] |

### Why O1 and O2 coincide on catalogues

- A resonance up to order 4 is a finite list of exact equalities among the stability angles (128
  conditions in the spatial case [page]). The angle vectors satisfying any of them have measure
  zero. A singular twist is one more exact equality [argument].
- An orbit found by a numerical search lands on one exactly only if a symmetry forces it or the
  orbit sits at a bifurcation point of a family [argument].
- So 154 of 154 and 971 of 971 [page] is what one should expect before looking. It is not
  evidence that resonance is unimportant, and not evidence that these orbits have large regular
  regions. One of the 154 passed with margin 5.29 × 10⁻²⁸ [page].

**What follows for the design:**

1. **Do not score O2 as a yes/no outcome.** It adds no information to O1 on catalogue orbits, and
   reporting it as a second level makes one result look like two.
2. **State plainly that the yes/no target of this campaign is linear stability.** The charter's
   level 3, as defined, reduces to level 1 for almost every orbit.
3. **If level 3 is to mean something, make it graded and give it a scale.** Outcome: the share of
   neighbours at distance ρ that look regular for N periods, at several ρ. Question: among
   linearly stable orbits, does a graded S rank that share better than the linear margin alone?
4. **To get both outcomes for a resonance test, build the sample.** Follow families through
   their resonance crossings and stability changes by continuation. A catalogue will not supply
   them.

### Levels 1 and 3 come apart at any scale one can observe

- An orbit unstable by 2 × 10⁻⁵⁴ [page] grows too slowly for any simulation to see. If that
  figure is a multiplier's excess over 1, one e-folding takes about 5 × 10⁵³ periods. If it is
  the excess of a stability index over its limit, the growth rate is about its square root and
  one e-folding takes about 10²⁷ periods. I do not know which the source means. Either way every
  feasible simulation will call the surroundings regular [argument].
- An orbit that is linearly stable with a tiny non-resonance margin satisfies the theorem, but
  the theorem's neighbourhood may be far below any ρ used in O3 [argument].
- So O1 and O3 will disagree on exactly the marginal orbits, in both directions. On those orbits
  a predictor that is "wrong" against O1 may be "right" against O3. The protocol must name one
  primary outcome in advance and report the O1 × O3 table, split by size of the linear margin.

### More than two degrees of freedom

After removing the trivial symmetries the planar problem has three degrees of freedom and the
spatial problem four [recall]. Invariant tori then do not wall off regions of an energy surface,
so slow drift between them is not excluded even when tori fill most of the volume [recall].
"Regular forever around it" therefore means "most neighbours, by volume", never "all neighbours",
and never "the orbit is stable in Lyapunov's sense". The hypothesis page says this; the charter's
one-line definition does not, and reports will be read from the charter.

### What must be reported with any O3 number

- Integration length in periods, and the label flip rate when the length is doubled.
- Each ρ, the norm it is measured in, the number of neighbours, and how they were drawn.
- Whether neighbours keep the orbit's energy and angular momentum. A neighbour with different
  values is a neighbour of a different orbit in the family.
- That displacements along trivial directions (shift in time, rotation, scaling, drift of the
  whole system) were removed. They reproduce the same orbit and inflate the regular share.
- Integrator, tolerance, precision, worst energy error, and the flip rate on a subset re-run at
  higher precision.
- Indicator thresholds, fixed before the runs, with the indicator's values on known regular and
  known chaotic controls.
- Counts of escapes and collisions, reported apart from "chaotic".
- The name of the outcome in every table: "regular for N periods at distance ρ". Not "forever".

### Perturbation classes

A planar orbit can be stable to in-plane displacements and unstable to vertical ones [recall].
Catalogue flags for planar orbits usually mean in-plane only [recall; check per catalogue].
The protocol must state which is meant, and "regular forever" in space requires both.

## 3. Label quality

### The objection

Of 185 equal-mass Li–Liao orbits flagged linearly stable, 75 (or 74; the source is inconsistent)
were shown to be linearly unstable [page; from an unrefereed preprint whose proofs cannot yet be
replicated]. That is about 40% of the flagged set. The flags are worst exactly where a predictor is
tested hardest.

- A predictor trained on flags learns the flags, double-precision artefacts included.
- A predictor scored on flags is penalised when it is right.
- Section 0.1 shows one mechanism that would produce such errors: trivial multipliers accurate to
  only 10⁻⁵ in double precision. I have not shown that this is what happened in the catalogue.

### How labels should be produced

1. **Never use a catalogue flag as a label or as an input.** Keep it as a column for comparison.
2. **Refine every orbit before labelling.** Newton iteration on the return map in multiprecision
   until the closure error is below a stated bound. Then confirm it is still the catalogued
   orbit: same period within tolerance, same symmetry, same syzygy sequence. Newton can jump to a
   neighbouring orbit.
3. **Label on the reduced problem.** Remove the trivial directions (or deflate the eight or twelve
   unit multipliers explicitly) before deciding anything. Never threshold all multipliers
   together. For orbits that repeat only up to a rotation, compose the monodromy with the
   rotation first.
4. **Store a margin, not a flag.** For the planar case the reduced characteristic polynomial is
   reciprocal, so stability is three inequalities on two real stability indices: both real, both
   in (−2, 2) [recall; Broucke's formulation]. Record the smallest slack as a signed number with
   an error estimate. The yes/no label is its sign.
5. **Two precisions at least.** A label counts as decided only if the margin exceeds its error
   estimate by a stated factor at two successive precisions. Otherwise raise the precision, up to
   a stated cap. Given 2 × 10⁻⁵⁴ [page], some orbits will need well over 60 digits, and a few may
   stay undecided without interval arithmetic.
6. **Two independent implementations** that differ in integrator, coordinates and method. The
   natural pair is variational equations against a Hill matrix. If C1 serves as the second
   labeller, converged C1 is thereby retired as a candidate predictor.
7. **Invariant checks on every orbit:** symplectic residual of the monodromy; the right number of
   unit multipliers; reciprocal characteristic polynomial; energy and angular momentum drift; the
   same multipliers from two different starting points on the orbit.
8. **External audits:**
   - Lagrange's circular triangle against Routh's criterion, 27 (m₁m₂ + m₂m₃ + m₃m₁) < (m₁ + m₂ +
     m₃)² [recall], across the mass boundary.
   - Euler's collinear orbits, unstable [recall].
   - The figure-eight: angles in section 0.1; Roberts 2007,
     [record](https://doi.org/10.1017/s0143385707000284).
   - The 30-digit eigenvalues published in the Sofia database (per the logbook).
   - The 185 re-examined Li–Liao flags as an adversarial subset. Agreement with an unrefereed
     preprint is a consistency check, not a validation, and any disagreement is investigated in
     both directions.
9. **Add a periodic test with a known boundary.** The circular Lagrange orbit is a steady state in
   a rotating frame, so its rhythm table has almost nothing in it. It cannot test truncation. The
   elliptic Lagrange orbit has a published stability diagram in mass and eccentricity [recall;
   locate the source before use] and is a fairer check for C1 to C3.

### Marginal cases

- **Three classes: stable, unstable, undecided at precision p.** Undecided is a result.
- **Never drop undecided orbits silently.** Report every score three ways: undecided removed,
  all counted stable, all counted unstable. The spread is the uncertainty the labels impose.
- **Stratify every score by the size of the margin.** State the primary metric on orbits with
  margin above a pre-set size, and show the rest beside it.
- **Report the share of marginal orbits per catalogue and per family.** If satellites born at
  bifurcations make up much of a catalogue, many labels will be marginal by construction
  [argument; not checked].

## 4. Leakage and splits

### What is not independent

| Unit | Why members share an outcome | Evidence it occurs |
| --- | --- | --- |
| One orbit listed more than once | Different starting point, body order, mirror image, time direction, rotation or scale | 971 starting states are 685 distinct solutions [page] |
| One orbit in two catalogues | Same solution found by two groups | Sofia and Shanghai both cover equal-mass planar orbits (logbook) |
| An orbit and its repeats | k circuits listed as a longer orbit; multipliers are the k-th powers | [argument] |
| Continuation in mass, angular momentum or energy | Stability varies smoothly along a family and changes only at isolated points | 29,150 stable and 0 unstable in one family [page] |
| Satellites of one progenitor | Near birth a satellite inherits the progenitor's multipliers | 821 figure-eight satellites (logbook) |
| One search method | One region of the starting-state plane, one symmetry class, one selection effect | Each catalogue |
| One research group | Shared numerics, conventions, precision and stability test | Each catalogue |

**The catalogue itself can predict the label.** The Sofia list of 971 contains only stable orbits
[page]. If stable examples come mostly from one source and unstable from another, anything that
reveals the source (scale convention, digits given, starting-plane convention) predicts the
label. This is the leak most likely to go unnoticed.

### Preparation before any split

1. **Canonical form.** Fix a scale (for example a fixed energy), body order, starting phase,
   orientation and time direction. Compute every feature from the canonical form only.
2. **De-duplicate** across and within catalogues by comparing canonical orbits. Reduce repeats to
   the primitive period. Keep a table that maps every catalogue row to an orbit identity.
3. **Assign a family identity** by a rule frozen before any predictor is run: continuation
   lineage where known, progenitor for satellites, otherwise a conservative grouping on topology,
   scale-free period and masses. When in doubt, merge.
4. **Count independent units.** Every result table states the number of families and of
   progenitors, not only the number of orbits.

### Required splits

Each answers a different question, so report each, with its number of independent units and both
class counts.

| Split | Train on | Test on | Tests |
| --- | --- | --- | --- |
| By family | Whole families | Other whole families | Transfer between families. The primary split |
| By catalogue and group | Shanghai | Sofia, and the reverse | Robustness to numerics, conventions and selection |
| By region of the starting-state plane | Blocks of the plane, with a gap between | Other blocks | Extrapolation in starting state. Random points in the plane do not test this |
| By mass | Equal masses, or one mass range | Unequal masses, or a range outside | Extrapolation in mass. Report interpolation separately |
| By complexity | Short periods or short words | Long ones | Whether S degrades as the rhythm table lengthens |
| By class | Planar; zero angular momentum | Spatial; rotating; free-fall | Far transfer |
| Lock-box | Nothing | A set unopened until the final run | The claim itself |

**The strongest "unseen" set is one that does not exist yet.** After the freeze, generate new
orbits by continuation from held-out seeds, into mass ranges no catalogue covers. This also
yields both outcomes inside one family, and so the boundary test of section 1.

### Further leaks to close

- **Features derived from the linearised equations** carry the label. List them and bar them
  from every baseline and every "symbolic" candidate that claims to use less.
- **A source classifier.** Train a model to predict the catalogue from the features. If it
  succeeds, the features leak the source.
- **Preprocessing fitted on everything.** Scaling, feature selection and thresholds are fitted on
  training folds only.
- **The designer has seen the test set.** The agents and the literature already know that the
  figure-eight is stable and Euler's orbits are not. Famous orbits cannot count as unseen. Keep
  them as checks.
- **Reuse across iterations.** Each pass of "iterate on failures" spends the test set. See
  section 6.

### Uncertainty

Resample whole families, not orbits, for every interval. Report scores averaged per family as
well as per orbit. Section 0.4 shows the spread to expect with 8 held-out families.

## 5. Baselines

### What must be run

| Baseline | Why it is needed |
| --- | --- |
| Majority class, overall and per catalogue | The floor. Per catalogue exposes the source leak |
| Scale-free period alone; word length alone | If longer orbits are mostly unstable, one number does much of the work [argument; check on the data] |
| Closest approach along the orbit; angular momentum; mass ratios | Cheap physical summaries any formula must beat |
| Nearest neighbour in canonical starting-state space | Measures how much "prediction" is interpolation. Run under random and family splits |
| Neural network or boosted trees on masses and starting state | Reproduces the published 99.5% [page] under a random split; the family split shows what is left |
| Time-averaged field, K = 0 | A constant classifier for planar orbits (section 0.1). Any C2 result must be reported beside it |
| Exact Floquet calculation for the K-truncated tidal field | Matched information. Shows what the symbolic form adds beyond the truncation |
| Direct monodromy in double precision | The cheap real competitor, scored against multiprecision labels |
| Direct monodromy at lower accuracy, at the same cost as S | Matched cost |
| For O3: the linear margin; a short-run chaos indicator | S must add something to these to claim more than linear information |
| For a graded S: distance to resonance alone, without strength | The ablation that shows whether "strength" does any work |

### When "beats direct computation" means something

- **Not on accuracy against O1.** Direct computation at high precision is the label. S can only
  approach it. The honest framing is "S recovers x% of the label from y% of the information".
- **Possibly against double-precision direct computation.** If double-precision flags are wrong
  on many marginal orbits, matching the multiprecision label better than double precision does
  is a real, modest bar. It should be checked whether deflating the trivial multipliers closes
  the gap first.
- **Not on cost, while S needs the orbit.** Getting the rhythm table costs an orbit integration.
  The variational equations cost a constant factor more. A cost advantage is meaningful only if S
  uses data available without integrating the orbit, or replaces many integrations.
- **Yes, where direct computation is expensive:**
  - the size of the regular region (O3 needs long runs of many neighbours);
  - where along a family stability changes, from a few evaluations;
  - a guaranteed error bound on the verdict.
- **Yes, as explanation,** if S is short enough to read and its terms can be checked one at a
  time. That is a claim about size and must come with the size.

## 6. Multiple comparisons and tuning

### The size of the problem

Six candidate families, each with truncation orders, coordinate choices, thresholds and feature
sets; three outcomes; seven splits; several metrics. The number of independent test units is the
number of families, likely tens. Section 0.3 shows what noise alone yields at that size.

Choices that are easy to miss as tuning:

- the coordinates in which the tidal tensor is truncated (section 0.1 shows the verdict depends
  on how trivial directions are handled);
- the tolerance that turns a real part into a verdict;
- the order at which a divergent or unproven series is cut (C2);
- which resonances are "counted" in C3 and up to what order;
- which expression is picked from a symbolic-regression front;
- which orbits are "excluded as marginal".

### What the protocol must fix

1. **One primary hypothesis:** one candidate, one outcome, one split, one metric, one threshold,
   one comparison baseline, and a numeric bar. Example of the form: "the lower end of the 95%
   family-resampled interval for balanced accuracy on the lock-box exceeds the best baseline's
   score by at least δ".
2. **A short list of secondary hypotheses,** corrected for their number. Everything else is
   labelled exploratory in every table and sentence.
3. **Three data tiers.**
   - Development: free use.
   - Validation: used to choose among candidates; every look logged.
   - Lock-box: opened once per frozen candidate, a fixed small number of times in total. The
     significance level is divided across those openings.
4. **Freeze before opening.** The predictor's code, constants and threshold are checksummed and
   the checksum is written to the logbook before any lock-box label is read.
5. **A candidate registry.** Every variant evaluated on validation or lock-box data is a row:
   definition, date, data tier, score. Abandoned variants stay in. The report quotes the count.
6. **Thresholds** are either fixed by theory with no free number, or tuned on development data
   only.
7. **Symbolic regression** gets a complexity cap and a selection rule written in advance (for
   example: the simplest expression within one standard error of the best validation score).
8. **Minimum test size.** State the smallest number of held-out families and of each class below
   which a test is declared uninformative, whatever it shows.
9. **Stopping rules.**
   - A budget: a maximum number of lock-box openings and of iteration rounds.
   - When the budget is spent the campaign ends and reports "not supported within this budget".
     That is a complete result.
   - Stopping early on success needs the pre-set bar met on the lock-box, then one replication on
     data not yet used (the post-freeze orbits of section 4).
10. **Amendments.** PROTOCOL.md changes only by a dated amendment that says what changed, why,
    and which results were already seen. Results obtained under different versions are not
    pooled.
11. **Independent re-implementation.** A second agent builds S from its written definition alone
    and reproduces the lock-box score. This also tests whether the definition is complete.

## 7. What would falsify the assumption

### The assumption as written cannot fail

- **Generous reading.** "An influence, not visible in the instantaneous forces, decides, and can
  be written symbolically." The ordered product of the tidal field over one period decides linear
  stability (Floquet), and finitely many derivatives of the flow along the orbit decide the KAM
  hypotheses. Both can be written as series. On this reading the assumption is established
  mathematics, and confirming it is empty.
- **Strict reading.** "Some short formula exists." No finite search can refute an existence claim
  over all formulas.

A referee will also ask what "not visible in the instantaneous forces" means. The tidal tensor is
the gradient of the instantaneous force. What is not instantaneous is the accumulation over a
period. The Kapitza picture in C2 relies on the drive being much faster than the response
[recall]; here both run at the orbital rate, and section 0.2 is the numerical sign of that.

### Bounded statements that can fail

The protocol should replace the assumption with statements of this form, each with numbers fixed
in advance:

- **H-compress(K, c, a):** a formula of size at most c in tidal harmonics up to K predicts O1 on
  held-out families with balanced accuracy at least a, and beats every baseline of section 5.
- **H-boundary:** S locates the stability change along held-out families within a stated error.
- **H-graded:** among linearly stable held-out orbits, S ranks the measured regular share at
  distance ρ better than the linear margin does, by a stated amount.

### What would count against

| Result | What it shows |
| --- | --- |
| Every pre-registered candidate in the bounded class misses the bar on the lock-box, with enough families for the test to have power | The bounded hypothesis is rejected at that size. This is the strongest negative available |
| The K needed for a correct verdict grows in step with the number of harmonics needed to describe the orbit itself, across families | No compact influence: S can only be the full linear calculation. This counts against the assumption's content, not merely against one formula |
| Pairs of held-out orbits with matching symbolic data (within tolerance) and opposite, well-resolved outcomes | The chosen data do not determine the outcome. Counts against that choice of data |
| A graded S that ranks regular-region size no better than the linear margin, or worse, with adequate power | Nothing beyond first order is captured. The "regular forever" part of the assumption is unsupported, whatever happens for O1 |
| Orbits that pass S with a wide margin and show chaos at every ρ tested | S does not predict regular motion at observable scales. This would not contradict the KAM theorem, whose neighbourhood may be smaller |

### What would merely fail to support

- A null result with few independent families, or an interval that covers the baseline.
- Failure traceable to label error or to undecided labels.
- Failure of one candidate at one truncation. The others are untouched.
- Failure on one catalogue only.
- "Every orbit passes" on O2. Nothing was tested.
- Agreement of converged C1 with O1. Nothing was tested.

### What would look like support and is not

- High accuracy under a random split.
- High accuracy on a set where one class dominates, quoted as accuracy.
- Agreement with catalogue flags.
- Success after the truncation, tolerance or coordinates were adjusted on the test orbits.
- Success on famous orbits whose outcome the designer already knew.

### A ceiling to state up front

If a large share of orbits are marginal (about 40% of one flagged set [page]), no short formula can
resolve them, and no simulation can tell them from stable ones. The protocol should estimate
this share before testing and state the best score any size-limited S could reach against O1.
Missing that ceiling is not a failure of S; claiming to exceed it would be a red flag.

## 8. Wording traps

| Phrase | The trap | Use instead |
| --- | --- | --- |
| "regular forever" | No test here observes it. O1 is first-order, O2 is non-rigorous, O3 is finite | "linearly stable", or "regular for N periods at distance ρ" |
| "proves", "establishes", "rigorous" | Nothing here uses guaranteed error bounds | "computed", "consistent with", and the precision used |
| "predicts" | A converged C1 computes; it does not predict | "predicts" only for a frozen S scored on held-out families against an independent label |
| "unseen orbits" | Same family, or same orbit from a second catalogue | "orbits from held-out families", with the number of families |
| "independent outcome" | Same integration or same mathematics behind S and the label | Say what differs: code, method, precision |
| "symbolic", "closed form" | True of any polynomial algorithm, including direct integration | Give the size: harmonics used, number of terms, degree |
| "the influence", "decides", "emergent", "unseen" | Causal and existential language for a function of the tidal field | "a quantity computed from the tidal field over one period" |
| "the solution", "found" | The charter's goal presumes one exists | "candidate S met / did not meet the pre-set bar" |
| "stable" alone | Linear, in-plane, spatial, long-run and KAM stability differ | Always qualify |
| "accuracy 9x%" | Class imbalance and family structure | Balanced accuracy or AUC, the baseline beside it, interval by family |
| "new", "first", "to our knowledge", "not previously", "discovered" | Each is a novelty claim, which project policy forbids before a human literature review | "not found in the logged searches", with the search limits |
| "confirms" or "reproduces Chen et al." | The preprint is unrefereed, was computed in part by AI models, and its certificates are not public [page] | "agrees with the figures reported in the preprint" |
| "all catalogue orbits" | Catalogues are what a search converged to, not a sample of orbits | Name the catalogue, the count after de-duplication, and the selection |
| "the three-body problem" | Results will cover planar, mostly equal-mass, mostly zero-angular-momentum orbits | State the class each result covers |
| "a few harmonics suffice" | True for N on one orbit, false for K on the same orbit (section 0.1) | Say which truncation, which coordinates, which tolerance |

Two points of structure, not wording:

- **A negative final report must be possible.** "Until you have found the solution" cannot be a
  completion condition. The report template needs a section for "not supported within budget"
  that is as complete as the one for success.
- **The charter's short definitions will be quoted.** "All Floquet multipliers on the unit
  circle" is incomplete (it omits the defective case and the trivial multipliers), and "regular
  forever around it" omits "most, not all". The protocol should carry the exact versions, since
  the charter cannot be edited by this note.

## Requirements for PROTOCOL.md

The frozen protocol must contain each of the following.

**Scope and claims**

1. **The primary outcome, named for what it is.** Linear stability on the reduced problem, in a
   stated perturbation class (in-plane, or in-plane and vertical). A statement that O2 is not
   scored as a yes/no outcome because it coincides with O1 on catalogue orbits.
2. **Exact definitions:** linear stability including the defective case and the handling of the
   8 (planar) or 12 (spatial) trivial multipliers; orbits periodic up to rotation; "regular around
   an orbit" as "most neighbours by volume at distance ρ for N periods".
3. **The owner's assumption restated as bounded hypotheses** (compression, boundary, graded),
   each with its numbers, and for each: what result rejects it and what result is uninformative.
4. **A size limit that defines "symbolic":** maximum tidal harmonics K, maximum expression size
   or degree, the same for every orbit, with no per-orbit adaptive truncation.
5. **A ruling on C1.** Converged C1 is a labeller cross-check and is never reported as predictive
   accuracy. Only fixed-K, fixed-size forms are candidates. N and K are reported separately.
6. **An input audit per candidate:** the list of quantities each S may read, with anything
   derived from the linearised equations or from the label barred unless it is the declared
   truncated tidal data. C3 must define "natural frequencies" without using the Floquet exponents.
7. **The coordinate and trivial-direction rule for every candidate,** fixed in advance, with no
   step that consults the true answer.

**Labels**

8. **Labels recomputed from refined orbits; catalogue flags never used** as label or input.
9. **The labelling procedure:** refinement tolerance; identity check after refinement; starting
   precision, escalation rule and cap; the factor by which a margin must exceed its error to count
   as decided; the three classes stable, unstable, undecided.
10. **A signed stability margin stored for every orbit** with its error estimate.
11. **Two independent implementations** and the agreement required between them; the per-orbit
    invariant checks; the external audit set (Routh boundary, Euler, figure-eight, published
    eigenvalues, the 185 re-examined flags) with pass criteria.
12. **Rules for marginal and undecided orbits:** never dropped silently; every score given three
    ways; every score stratified by margin size; the share of marginal orbits reported per
    catalogue and family; the resulting ceiling on any size-limited S stated before testing.

**Data and splits**

13. **Provenance and canonical form:** source, retrieval date and checksum per catalogue; the
    canonical scale, body order, phase, orientation and time direction; features computed from the
    canonical form only.
14. **De-duplication and family assignment rules,** frozen before any predictor runs, with a table
    mapping every catalogue row to an orbit identity and a family identity.
15. **The splits:** by family (primary), by catalogue and group, by starting-plane block with
    gaps, by mass range, by complexity, by class; plus a lock-box and a post-freeze set generated
    by continuation. Each with its count of independent families and of each class.
16. **Minimum sizes** below which a test is declared uninformative.
17. **Leak checks:** a source classifier on the features; preprocessing fitted on training folds
    only; famous orbits kept as checks, not test items.

**Baselines and scoring**

18. **The baseline list of section 5,** including the K = 0 average, the matched-information
    numeric baseline, double-precision direct monodromy, and for O3 the linear margin and a
    short-run indicator. Each run under the same splits as S.
19. **Metrics:** balanced accuracy or AUC as primary, with the confusion table; intervals by
    resampling whole families; per-family averages beside per-orbit ones.
20. **The meaning of "beats direct computation"** for each claim: information used, cost, or
    explanation, and where no such claim is made.
21. **A failure rule for S** with its own score: what S outputs for "not regular", and separate
    error rates for each predicted class.

**O3, if used**

22. **Full specification before any run:** ρ values and norm; neighbour sampling; whether energy
    and angular momentum are held; removal of trivial directions; integration length; integrator,
    tolerance and precision; indicator and thresholds with controls; treatment of escape and
    collision.
23. **Convergence reporting:** flip rate under doubled length and under higher precision; the
    O1 × O3 table split by linear margin.

**Process**

24. **One primary hypothesis** with candidate, outcome, split, metric, threshold, baseline and
    numeric bar; a short corrected list of secondary hypotheses; all else exploratory.
25. **Three data tiers** with access rules; a fixed number of lock-box openings; the significance
    level divided across them.
26. **Freeze procedure:** checksum of code, constants and threshold logged before any lock-box
    label is read.
27. **A candidate registry** recording every variant evaluated outside development data,
    including abandoned ones, with the count quoted in the report.
28. **Selection rules fixed in advance** for thresholds, truncation orders, series orders and
    symbolic-regression output.
29. **Stopping rules:** a budget of rounds and lock-box openings; "not supported within budget" as
    a valid final result; replication on post-freeze data required before any positive claim.
30. **Amendment rule:** dated, reasoned, stating what had been seen; no pooling across versions.
31. **Independent re-implementation** of S from its written definition by a second agent.
32. **Wording rules** from section 8, including the ban on novelty language and on "forever",
    "proof" and unqualified "stable".
33. **Evidence marking:** every number in the report tagged as computed here (with script and
    output path), taken from a source that was read, or recalled.

## The three most likely ways this campaign fools itself

1. **It scores a re-computation as a prediction.** Converged C1, C3 fed with Floquet exponents,
   or any S whose truncation was raised until it agreed, will match O1 on every orbit. The match
   will look like the solution. It is the definition of the label.
2. **It counts orbits where it should count families, and trusts labels it did not make.**
   Duplicates, continuations and satellites on both sides of a split, a catalogue that contains
   one class only, and flags that are wrong near the boundary will together produce scores near
   100% that vanish on a held-out family.
3. **It keeps iterating until something passes, then renames the outcome.** Many variants, a
   reused test set and adjustable coordinates, tolerances and series orders will yield a passing
   candidate by chance. The report then says "predicts regular forever" for what was a fit to
   first-order stability of catalogue orbits.

## Provenance and limits of this note

- **Files written:** this note; `notes/04_red_team_checks.py`;
  `notes/04_red_team_checks_output.json`.
- **To reproduce the numbers in section 0:** from the investigation folder run
  `.env/bin/python notes/04_red_team_checks.py`.
- **Read in full:** `CHARTER.md`, `LOGBOOK.md`, `reports/Three body regularity hypothesis.md`.
- **Network use:** six Crossref title searches to confirm that the five papers marked [record]
  exist. No paper was opened.
- **Not verified:**
  - every figure marked [page], including 75 of 185, 2 × 10⁻⁵⁴, 154 of 154 and 971 of 971;
  - every statement marked [recall], including the Magnus convergence condition, the √ε behaviour
    of defective multipliers, Routh's inequality and the stability-index conditions;
  - that the double-precision mechanism in section 0.1 is the cause of the catalogue's wrong
    flags;
  - anything about orbits other than the figure-eight. Section 0.1 is one orbit in one coordinate
    system. A symmetry-reduced formulation may behave better at low K, and the campaign should
    test that under the protocol, not assume it from this note.
- **In section 0.1 the "angle error" columns use the known answer** to pick out the non-trivial
  eigenvalues. They show convergence, not blind performance.
