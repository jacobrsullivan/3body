# Charter: the influence behind regular-forever repeating orbits

Started 24 December 2026. Owner's goal, verbatim:

> Assume that "regular-forever" of a stable repeating orbit of a 3 body system is an emergent
> property of a unseen influence, and this influence can be described symbolically to be used to
> predict which 3-body system represent regular-forever stable repeating orbits. Research, design,
> test ... iteratively and systematically, keeping careful documentation to enable future
> researchers to replicate your findings, ... until you have found the solution.

## Working assumption and what would count as a solution

**Assumption (the owner's).** There is an influence, not visible in the instantaneous forces, that
decides whether the motions around a repeating three-body orbit are regular forever, and it can be
written symbolically.

**A solution is** a symbolic object S, computed from finite data about one repeating orbit, with:

1. a stated definition (formula or finite algorithm whose every step is closed-form);
2. a prediction for each orbit: regular forever around it, or not;
3. a test on orbits not used to build S, against outcomes computed independently of S;
4. a comparison with stated baselines;
5. a failure rule (what S says when the answer is "not regular"), so both outcomes are predicted;
6. a replication package (data provenance, code, environment, logbook, results).

**Not a solution:** a restatement of the definition of stability, a fit that is scored on the data
it was tuned on, or a claim of mathematical proof. No novelty claim is made anywhere in this
folder: project policy requires an independent human literature review first.

## Definitions

- **Repeating orbit:** a periodic solution of the Newtonian three-body problem (possibly periodic
  only up to a rotation of the whole system).
- **Regular forever around it** (target, level 3): a positive-measure set of quasi-periodic motions
  (invariant tori) surrounds the orbit. Sufficient conditions at an elliptic orbit: no resonance up
  to order 4 among its stability angles, and a non-degenerate twist (a KAM theorem).
- **Linear stability** (level 1): all Floquet multipliers of the orbit on the unit circle.
- **Outcome proxies used in tests**, in increasing cost: O1 multipliers from variational equations;
  O2 order-4 non-resonance and twist (non-rigorous numerics); O3 long simulations of perturbed
  neighbours scored by frequency drift and a chaos indicator.

## Candidate influences (to be tested, none assumed true)

- **C1 Tidal rhythm table (Hill).** The orbit's own periodic tidal field acts on its neighbours.
  The Fourier coefficients ("rhythm table") of the tidal tensor along the orbit define an infinite
  matrix (Hill's matrix) whose spectrum gives the Floquet exponents. Symbolic at every truncation.
- **C2 Effective static field (Floquet-Magnus / Kapitza).** The time-averaged tidal field of a
  gravitating system is a saddle, so stability cannot come from it. An emergent static field,
  written as a series of commutators of rhythm-table entries, may supply it. Low orders are
  closed-form.
- **C3 Parametric resonance margin.** Instability is a resonance between a harmonic of the tidal
  field and the neighbours' natural frequencies; S is distance divided by strength, per resonance.
- **C4 Topological symbols.** Syzygy sequence or free-group word of the orbit; index parity
  (Morse / Conley-Zehnder), obtainable from the sign of one Hill determinant.
- **C5 Action twin rule.** Stable and unstable satellites are born in pairs; the action may order
  them.
- **C6 Distilled law.** A short formula found by symbolic regression on features of the rhythm
  table, scored on held-out families.

## Plan (phases; each ends with a logbook entry and a go/no-go)

0. Scout tools and data (done, see LOGBOOK).
1. Acquire catalogues with provenance; background research; red-team the design.
2. Freeze PROTOCOL.md: outcomes, splits, baselines, decision rules.
3. Build and cross-verify the ground-truth labeller (two independent implementations).
4. Build the candidate predictors; verify on analytic cases (Lagrange and Routh's criterion,
   Euler, figure-eight).
5. Run the pre-registered tests on held-out orbits; adversarial verification.
6. Iterate on failures; document; replication check from a clean start.

## Folder map

- `CHARTER.md` this file. `PROTOCOL.md` frozen test plan. `LOGBOOK.md` dated record of every step.
- `env/` environment definition and lock. `data/` catalogues with provenance and checksums.
- `src/` library code. `tests/` unit tests. `experiments/` numbered runs. `results/` outputs.
- `notes/` background research notes. `REPORT.md` findings.
