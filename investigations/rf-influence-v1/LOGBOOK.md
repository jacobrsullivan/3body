# Logbook

Chronological record. Newest entry last. Each entry: what was done, what was found, what was
decided, and where the evidence is. Times are local.

## 2026-12-24, entry 0: scout

**Machine.** Apple M4 Pro, 14 cores, 64 GB RAM.

**Tools found.** heyoka 7.12 (Taylor integrator, arbitrary-order variational equations,
multiprecision reals), SciPy, SymPy, mpmath. Missing and added to `env/environment.yml`: pandas,
scikit-learn, python-flint, PySR.

**Data reachable over the network (checked by HTTP request, not yet downloaded).**

- Hristov group, Sofia: `https://db2.fmi.uni-sofia.bg/` lists 971 linearly stable orbits by
  region; 4,860 free-fall orbits with central symmetry, with 30-digit eigenvalues; 12,431 Euler
  starting states; 24,582 free-fall starting states; 821 figure-eight satellites; 164 and 462
  choreographies; 123 new solutions.
- Li and Liao, Shanghai: `https://github.com/sjtu-liao/three-body` holds 695 equal-mass and 1,349
  unequal-mass planar orbits, 316 free-fall orbits, a 14 MB table for the family of 135,445
  unequal-mass orbits, 10,059 three-dimensional orbits, and the data behind the 2022 classifier.
- JPL three-body periodic orbit API (restricted problem) responds.

**Earlier result that shapes the design** (see `reports/Three body regularity hypothesis.md`):
in two catalogue studies every linearly stable orbit also passed the order-4 resonance test
(154 of 154; 971 of 971). So the separation between stable and unstable repeating orbits happens
at the linear level, and a predictor must work there first.

**Decision.** Open this investigation folder; write `CHARTER.md`; build a dedicated environment;
start phase 1 (acquire data, background research) in parallel.

## 2026-12-24, entry 1: environment and a one-orbit feasibility prototype

**Environment.** Built at `.env/` from `env/environment.yml` (Python 3.12, heyoka 7.15, NumPy
2.5.5, SciPy 1.18.1, pandas, scikit-learn, python-flint, PySR 2.7.3). Exact package list in
`env/lock.yml` and `env/explicit-lock.txt`. Log of the build: `env/create.log`.

**Phase 1 launched** (8 parallel agents): four acquire catalogues into `data/`, three write
background notes into `notes/`, one red-teams the design. Results are logged in entry 2.

**Prototype** `experiments/000_prototype_figure8/proto.py` (figure-eight, equal masses, planar;
output in `proto_results.json`). Run with `.env/bin/python`.

1. *Variational equations.* The 12 x 12 monodromy matrix has 8 multipliers at 1 (to about 5e-7,
   the size expected from their Jordan blocks) and 4 on the unit circle with angles
   0.0084227247 and 0.2980925290 turns. Orbit closure 3e-15.
2. *Hill matrix from the tidal rhythm table.* Sampling the tidal matrix K(t) (neighbours obey
   xi'' = K(t) xi) at 1,024 points, taking its Fourier table, and truncating Hill's matrix at h
   harmonics reproduces the four non-trivial Floquet exponents with error:
   h = 14: 2e-4; h = 20: 2e-6; h = 30: 8e-11; h = 40: 4e-14.
   So candidate C1 works on this orbit and converges exponentially.
   A first attempt gave wrong values because the sign of the tidal matrix was reversed; fixed.
3. *The table is not a small perturbation.* Harmonics 2 to 9 of the tidal table are as large as
   the constant term. Low-order averaging expansions (candidate C2) are therefore not expected to
   converge in the inertial frame.
4. *The time-averaged tidal field repels in every direction.* The constant term K0 has
   eigenvalues 0, 0 (translations) and 1.2565, 1.2565, 1.5020, 1.5020, all positive. Neighbours
   of the figure-eight would separate exponentially under the averaged field alone, yet the orbit
   is linearly stable. The trace of K0 is positive for every planar orbit (it equals the sum of
   m_j / r_ij^3 over pairs, averaged) and zero in space, so the averaged field can never hold an
   orbit together. Stability, where it occurs, comes entirely from the oscillating part of the
   tidal field. This is the sense in which the influence is "unseen"; it is the gravitational
   analogue of a Paul trap. To be checked across catalogues, and for prior art.

**Decision.** Keep C1 as the primary candidate. Use traces of powers of the monodromy matrix
(not individual eigenvalues) to get the stability indices of the non-trivial block, because the
trivial multipliers sit in Jordan blocks and are ill-conditioned.

**Library started** (`src/rfi/`): `dynamics.py` (three bodies in 2 or 3 dimensions, masses as
runtime parameters, optional multiprecision), `stability.py` (monodromy, stability indices from
traces, verdict), `hill.py` (tidal table, Hill matrix, verdict). Check script
`experiments/000_prototype_figure8/check_lib.py`: the figure-eight is returned stable with the
same indices by both routes (difference 6e-13 at 40 harmonics); circular Lagrange orbits switch
from stable to unstable between beta = 0.77 and 1.12, as Routh's criterion requires, by both
routes. Timing: one figure-eight period with variational equations takes 5 ms in double
precision, 1 s at 113 bits, 6 s at 200 bits (`proto_mp.py`).

**Experiment 001, clock** (`experiments/001_clock/clock_proto.py`). Replacing time by a clock
that runs slower when bodies are close (dt = g dtau, g = (sum of 1/r_ij)^(-p)) leaves the
multipliers unchanged and shortens the table. Figure-eight, error in the stability indices at 20
harmonics: 1e-5 with plain time, 2e-7 with p = 1 or 1.5, 1e-7 with p = 2. A modest gain here;
the figure-eight has no close approaches, so the gain should be re-measured on harder orbits.

**Experiment 002, Routh's criterion from the tidal table**
(`experiments/002_routh_symbolic/routh_from_tidal_table.py`, SymPy, exact). For the circular
Lagrange orbit the tidal table holds only harmonics 0 and +-2, and the Hill problem closes into a
constant-coefficient system. Its characteristic polynomial factors exactly as

    s^2 (s^2 + w^2)^3 (s^4 + w^2 s^2 + (beta/4) w^4),   beta = 27 (m1 m2 + m2 m3 + m3 m1) / M^2.

The first two factors are the symmetry-forced exponents; the quartic gives the four non-trivial
ones, imaginary exactly when beta < 1. This is Routh's criterion, obtained here as the simplest
closed-form instance of candidate C1. The time-averaged table entry K_0 has eigenvalues w^2 / 2
and 0 for every choice of masses: the averaged field repels whether or not the orbit is stable.

## 2026-12-24, entry 2: red-team review received; draft protocol; truncation test

**Red-team review** (`notes/04_red_team_design_review.md`, with its own script and output).
Main points accepted:

1. Candidate C1 with every harmonic kept is a second way of computing the multipliers. Its
   agreement with the variational equations is a software check, never a prediction.
2. Only bounded statements can be tested: a fixed-size truncation scored on held-out families
   (H-compress), a stability boundary located along a family (H-boundary, the analogue of Routh's
   criterion), and a graded score ranking the measured size of the regular region (H-graded).
3. Order-4 non-resonance is not scored as a yes/no outcome; on catalogue orbits it coincides with
   linear stability because an exact resonance is a measure-zero event.
4. Labels are recomputed here with a signed margin at two precisions; catalogue flags are never
   labels or inputs. Splits are by family, not by orbit. A lock-box and a budget are fixed.

`PROTOCOL.md` written as draft v0.1 on that basis. Not yet frozen.

**Experiment 004, information truncation**
(`experiments/004_K_truncation/k_trunc_fig8.py`). Figure-eight, Hill matrix size fixed at 48
blocks, tidal table cut at harmonic K, verdict from trace-based indices. Reference indices
-0.59519334 and 1.99719996.

| K | plain time: verdict, error | clock p = 1.5: verdict, error |
| --- | --- | --- |
| 0, 2, 4, 6, 8 | unstable (wrong) | unstable (wrong) |
| 10 | stable, 5e-1 | stable, 2e-1 |
| 12 | stable, 3e-1 | stable, 7e-2 |
| 16 | stable, 9e-3 | stable, 6e-4 |
| 20 | stable, 4e-4 | stable, 9e-6 |
| 24 | stable, 8e-6 | stable, 4e-8 |

- The red team reported "unstable at every K up to 32" for the same orbit. That came from
  thresholding the largest real exponent, which is dominated by the trivial directions that a
  truncation splits. With trace-based indices the trivial splitting cancels to first order and
  the verdict is right from K = 10.
- The verdict needs about as many tidal harmonics as the orbit's own path needs (14 terms for
  1e-6, see `research_notes/Three body figure eight tables/`). On this orbit there is no short
  table. This is one orbit; H-compress is tested under the protocol, not decided here.
- The run took 18 minutes because the machine was loaded by phase 1 validations and by an
  unrelated job; it needs seconds on a free machine. Later experiments use a job runner with a
  fixed number of workers and single-threaded linear algebra.

## 2026-12-24, entry 3: phase 1 results; labeller written; data tiers fixed

**Phase 1 deliverables** (workflow run `wf_f5361ba7-8c5`; each agent's notes say what it
verified and what it did not):

| Deliverable | Where | Headline |
| --- | --- | --- |
| Sofia databases | `data/hristov/` | 49,865 starting states in 11 subsets (25,683 distinct orbits), plus 421,562 unlabelled; published multipliers for 48,127 records; 1,224 rows flagged stable. Many of the 971 "stable" orbits are marginal: 278 have a stability angle below 1e-6 turns, 12 below 1e-20. Most unstable orbits cannot be followed for one period in double precision |
| Li-Liao planar | `data/liliao_planar/` | 2,360 starting states; no stability data in the repository; published states are converged only to about 1e-8 |
| Li-Liao large | `data/liliao_large/` | 210,549 starting states: one mass family of 135,445 (13,315 flagged stable), two families of 29,150 and 35,895 periodic up to a rotation, 10,059 spatial orbits (1,996 flagged stable). Flags have no stated tolerance; 383 spatial orbits listed more than once, 3 groups with conflicting flags |
| Benchmarks | `data/benchmarks/` | 21 orbits with independently known verdicts (Lagrange circular and elliptic, Euler, figure-eight, hierarchical); 166 checks, 0 failures |
| Hill method note | `notes/01_...` | Method is classical; no use on three-body catalogues found; low-order Floquet-Magnus expansion fails qualitatively on the figure-eight |
| Index and topology note | `notes/02_...` | Index parity is one-sided: it flags 198 of 4,860 unstable orbits. No universal action ordering of stable and unstable twins (stable twin lower in 14 of 23 published pairs) |
| KAM note | `notes/03_...` | Twist recipe run on the figure-eight reproduces the published rigorous values. Twist has not been published for the 971 planar orbits |
| Red team | `notes/04_...` | See entry 2 |

**Reading of the marginal orbits (coordinator's interpretation, to be tested).** High-order
satellites of a stable orbit are born in stable and unstable pairs whose multipliers differ from
1 by amounts that shrink exponentially with the order. Their verdicts are decided in the 10th to
50th digit, while both twins sit inside the same regular region. For such orbits linear stability
is a knife edge with little bearing on whether nearby motion is regular. Every score is therefore
stratified by margin, and the measured regular share (O3) is the target that carries meaning.

**Labeller A written** (`src/rfi/labels.py`, `src/rfi/jobs.py`, `src/rfi/catalog.py`).

- Signed margin from the reduced characteristic coefficients; double precision at two
  integrator tolerances, then multiprecision rungs.
- Bug found and fixed through the benchmarks: for an orbit that closes only after a rotation by
  theta, four of the eight symmetry-forced multipliers are exp(+-i theta), not 1. Before the fix
  the four hierarchical benchmark orbits came out unstable; after it all 21 benchmarks match.
- Development family `roadmap_case2`, all 35,895 orbits, double precision, 83 s on 9 workers
  (`experiments/003_dev_labels/label_dev.py`, output `results/labels_rung0/`): our verdict equals
  the catalogue flag for every orbit (16,739 stable, 19,156 unstable). Before the fix 113
  disagreed, all near the boundary. Stable margins in this family are small (largest 0.031).

**Data tiers fixed** in `PROTOCOL.md` section 4 and enforced by `rfi.catalog`. The largest mass
family (135,445 orbits) and the spatial catalogue are lock-box.

**Decision.** Launch phase 2: harden and audit the labeller against published multipliers; an
independent second labeller; canonical forms and families; the Hill-matrix truncation study; a
continuation tool; the neighbourhood (O3) tool; the twist tool; and three independent
development studies of the boundary hypothesis on the development family.

## 2026-12-24, entry 4: phase 2 results (eight of ten studies in; two labeller studies still running)

Workflow run `wf_f55f39b9-80f`. Each study has a README with scripts, outputs, tables and limits.
The numbers below are copied from those READMEs; none was recomputed by the coordinator.

| Study | Folder | Result |
| --- | --- | --- |
| Hill matrix, information truncation | `experiments/020_hill_dev/` | With every harmonic kept the Hill route reproduces the monodromy route on all benchmarks and development samples (software check). With few harmonics it is a constant classifier: the K-truncated field is linearly unstable for every orbit until K is about 1.3 to 3 times the number of harmonics holding 90% of the tidal table's oscillating power. In the development mass family no linearly stable orbit is predicted stable at K <= 8. A slowed clock halves the K needed in that family and changes nothing elsewhere. Development evidence says H-compress will fail for small fixed K |
| Boundary, surrogate from anchors | `experiments/030_boundary_surrogate/` | Fitting the stability coefficients (a, b) at anchor orbits and applying the exact margin formula beats every label-only model from about 75 anchors up: balanced accuracy 0.9989 at 300 anchors and 0.99997 at 1,000 (1 wrong of 34,895), against 0.985 and 0.988 for the best label-only model. Across a gap in the mass plane the advantage does not survive; within about 20% in mass of the anchors it does. Frozen procedure proposed: P1 |
| Boundary, symbolic regression | `experiments/031_boundary_symbolic/` | The development family has no compact law of the Routh kind. Best single combination of masses: 97.9%. The search procedure recovers Routh's form for Lagrange orbits in 4 of 5 splits. On the development family its formula (22 nodes) does not beat the best baseline (0.957 against 0.972) |
| Boundary, physics | `experiments/032_boundary_physics/` | The family is a retrograde 3:1 pattern (pair turns three times while the third body goes round once), not hierarchical. The stability boundary has two pieces with different causes: a fold of the family (index reaches +2) and a period doubling (index reaches -2). No complex instability. Published triple-stability criteria call every one of these orbits unstable. No single formula in masses or orbit shape was found for the whole boundary |
| Continuation | `experiments/040_continuation/` | Catalogue orbits are one connected family; refinement changes no verdict. The family continues 1.3 to 7.6 times beyond the catalogue's mass range and ends at period-halving points. Figure-eight with m1 = m2 = 1: linearly stable for m3 between 0.99987910968 and 1.00004030058 (double and multiprecision agree to 1e-15), matching Simo's values to the digits he prints |
| Neighbourhood tool (O3) | `experiments/050_o3_dev/` | Gives both outcomes. Regular share at N = 2,000 periods: figure-eight 1.00 up to distance 1e-3, 0.98 at 3e-3, 0.33 at 1e-2; a stable development orbit 1.00 at 1e-4, 0.56 at 1e-3, 0 at 1e-2; Euler and unstable development orbits 0 at every distance. A Lagrange orbit just outside Routh's range is linearly unstable yet 0.8 of its neighbours look regular after leaving it, so "regular" and "stays near the orbit" must be separated |
| Twist tool | `experiments/060_twist_dev/` | Reproduces the published twist values for the figure-eight and two rotating eights. Defines graded scores S0 to S5 with exact formulas, two of them (twist reach, normal-form radius) as predictions in absolute units |
| Canonical forms and families | `experiments/012_canonical/`, `data/derived/` | Index of 684,909 catalogue rows with orbit and family identities, built without stability information; family rules frozen in `FAMILY_RULES.md` |

**What this means for the hypotheses.**

- *H-compress:* development evidence is against it. A short table does not carry the verdict.
- *H-boundary:* a compact formula in the masses was not found; interpolation from anchors works
  and far extrapolation does not.
- *A better primary test.* Every test so far scores a quantity against linear stability, which is
  computed from the same linearised equations. The neighbourhood tool gives an outcome that is
  independent of them: direct simulation of displaced neighbours. The primary hypothesis is
  therefore changed, before any validation or lock-box data is touched, to **H-regular**: the
  linear-stability score computed from the orbit alone predicts the measured regular share of
  its neighbours on a sealed family; and **H-graded**: the twist-based scores predict the size of
  the regular region. H-boundary and H-compress become secondary.

**Decision.** Pilot H-regular and H-graded on the development families (workflow run
`wf_3db859eb-ba2`: a builder, then an adversarial verifier). Freeze the protocol after the pilot
and the labeller audits are in.

## 2026-12-24, entry 5: labeller audits in; pilot of the main test; protocol 1.0 written

**Labeller audit** (`experiments/010_label_audit/`). The audit agent rewrote
`src/rfi/labels.py` and showed why it had to: on the 971 orbits that the Sofia group publishes
as linearly stable, the coordinator's first rule (two runs from the same rounded state, and
"unstable" when the largest multiplier exceeded 10 twice) decided 562 and got 281 wrong. The
cause was a shared rounding error of the starting state, amplified along orbits with close
approaches. The current rule (three double-precision runs, two from the state moved by one unit
in the last place; error scaled by the closure error; multiprecision rungs at 80 to 448 bits)
has no decided verdict against a published multiplier or angle among 1,210 decided records
with published values. Double precision decides 1,697 of 3,285 audited records and none of the
530 whose published margin is below 1e-6. Seven rows that their source does not list as stable
come out linearly stable at 224 to 320 bits with margins of 1e-34 to 1e-55; two of them are
listed as stable in the newer Sofia database. 70 tests.

**Independent labeller B** (`src/rfi_b/`, `experiments/011_labeller_b/`). Different integrator,
explicit symmetry reduction in Jacobi coordinates, written without reading labeller A. Agrees
with A on 2,000 of 2,000 sampled development orbits (margin difference median 3e-10, largest
1.3e-9, explained by the 7e-11 closure error of the catalogue states) and on all 21
benchmarks; no opposite verdict on 1,283 Sofia records. It found that a small discriminant
term in the margin does not always mean closeness to instability (pairs of equal Krein
signature cannot leave the unit circle on colliding); the protocol now stores `margin_rho`
beside the margin.

**Shared-code patches applied by the coordinator:** `rfi.catalog` also seals `derived`
stability fields and has `load_aux`; `rfi.jobs.run` flushes every result and survives a dead
worker; a file holding lock-box flags (`data/liliao_large/duplicate_check.json`) was moved to
`data/liliao_large/sealed/`; `results/registry.csv` started. Full test suite: 295 passed.
Development labels regenerated with the current labeller
(`results/labels_rung0/liliao_large__roadmap_case2.jsonl`; first version kept in
`_first_version/`): all 35,895 decided, verdicts equal to the catalogue flags, margins changed
by at most 1e-11.

**Pilot of the main test** (`experiments/070_regular_pilot/`; 104 orbits, 16,640 neighbour runs
of 2,000 periods, 73 minutes).

- Family with both verdicts, 72 orbits. No linearly unstable orbit has Y = 1 (0 of 40). Of 32
  linearly stable orbits 19 have Y = 1: 8 of 8 with margin above 1e-2, 7 of 8 in (1e-3, 1e-2],
  4 of 8 in (1e-4, 1e-3], 0 of 8 in (0, 1e-4]. Balanced accuracy 0.877 on the equal-strata
  sample and 0.966 [0.93, 0.99] weighted to the family.
- So the yes/no score is one-sided: "linearly unstable" meant "not regular nearby" every time;
  "linearly stable" means "regular nearby" only when the margin is not tiny. This fits the
  reading in entry 3.
- Graded scores, 32 linearly stable orbits: rank correlation with the measured size of the
  regular region 0.83 for the linear margin, 0.92 for the normal-form radius S3 and 0.93 for
  S4; difference S4 minus S0 = +0.10 [0.00, 0.23].
- Weak points found: the distance ladder did not bracket either family; the frequency-drift
  indicator mislabels neighbours of orbits with a slow stability angle at 2,000 periods.

**Protocol 1.0 written** (`PROTOCOL.md`). Changes from the draft, all made on development
evidence before any validation or lock-box outcome: H-regular is primary; the regularity label
uses MEGNO, escape, close approach and departure, without the drift test (reported beside it);
the ladder runs from 1e-5 to 1e-1; 64 neighbours at the distance that defines Y; 32 orbits per
stratum; bars and "uninformative" rules for the four hypotheses; opening 1 is the family of
135,445 orbits.

**Running now:** an adversarial verifier of the pilot (`experiments/071_...`) and an agent
preparing the frozen pipeline with a smoke test on development data (`experiments/080_lockbox/`,
workflow run `wf_7c65610f-dac`). The protocol is frozen only after both are in.

## 2026-12-24, entry 6: protocol 1.0 FROZEN; opening 1 authorised

**Inputs to the freeze.**

- Pilot verified adversarially (`experiments/071_regular_pilot_verify/`): every headline number
  of the pilot recomputed independently and confirmed; no leak found; 15 defects listed, the
  ones that affect the frozen run fixed in `experiments/080_lockbox/` (see its `CHANGES.md`).
- Frozen pipeline prepared and smoke-tested end to end on the development family
  (`experiments/080_lockbox/README.md`; 43 minutes; resume re-ran nothing; refuses every sealed
  subset without the token).
- Descriptive side result (`experiments/061_twist_stab971/`): the twist matrix was computed for
  160 of the 971 published linearly stable planar orbits (those decided in double precision);
  smallest |det| 25.7, no degenerate twist among them.

**Last changes before the freeze, all made on development evidence, none on sealed data.**

1. H-regular's bar is two one-sided statements with exact binomial bounds, replacing a bar on
   balanced accuracy. Reason: the verifier showed that a bootstrap cannot bound a weighted
   balanced accuracy when a cell of the table is empty, and a short calculation showed the
   amended bar could not be met at any feasible sample size when nine tenths of a family is
   linearly unstable. Bar (i): linearly stable orbits with margin above 1e-2 have Y = 1, exact
   95% lower bound of the share at least 0.85. Bar (ii): linearly unstable orbits have Y = 1 in
   at most 5%, exact 95% upper bound. The threshold 1e-2 was chosen on the development family,
   where the stratum (1e-3, 1e-2] was mixed (7 of 8 in the pilot, 1 of 3 in the smoke test).
2. Sample: 64 orbits in the top linearly stable stratum, 32 in the other three, 64 in each
   linearly unstable stratum, 32 undecided.
3. Workers raised to 10 for neighbour integrations (does not affect results).

**Freeze.**

| Item | SHA-256 |
| --- | --- |
| `PROTOCOL.md` (version 1.0) | `ee87927639160f4c195d1f3abf813faf842f1282cbd3c5103e6856abca88e120` |
| `experiments/080_lockbox/FREEZE_MANIFEST.txt` (lists every code, config, data-loader and environment file of the run) | `c09c1b021f88682810c10c63c1897fcbaf3180c7d07e28126be91db4b3339ed6` |
| `experiments/080_lockbox/config_lockbox.json` | `ca2bcb71238e4f7229af1fdd873e8f8b5671f0801e2685abe0547d90c7442c92` |

Test suite before the freeze: 295 passed.

**Opening 1 authorised.** Sealed family `liliao_large / nonhier135445` (135,445 orbits). Token
`opening1-20261224T232742Z-370a1997a088` (also in `results/opening1_token.txt`). Command:

    RFI_UNSEAL_LOCKBOX=opening1-20261224T232742Z-370a1997a088 bash experiments/080_lockbox/run_all.sh liliao_large nonhier135445 results/080_lockbox/liliao_large__nonhier135445

This is opening 1 of 3 and iteration round 1 of 4. Whatever the verdict table says is the
result; the pipeline is not changed after this point without a dated amendment.

## 2026-12-25, entry 7: opening 1 ran; first verdict table; two amendments planned; replication started

**Run.** `results/080_lockbox/liliao_large__nonhier135445/` (console log
`results/080_lockbox/opening1_console.log`). Stages A to G finished at 07:59 after 8.5 hours on
10 workers: 135,445 labels (29 minutes), 417 sampled orbits, 133,440 neighbour runs of 2,000
periods (5.4 hours), 33,360 tolerance re-runs, 144 runs at 113 bits, 5,184 mode-wise runs. No
failed job. Labels: 13,315 linearly stable, 121,213 linearly unstable, 917 undecided in double
precision (the 32 sampled ones were all decided at 113 bits).

**First verdict table** (frozen analysis run on the finished stages,
`.../analysis_before_postfreeze/`; the post-freeze part of H-boundary was not yet available):

| Hypothesis | Verdict | Numbers of the bar |
| --- | --- | --- |
| H-regular (primary) | **not met** | (i) 34 of 64 linearly stable orbits with margin above 1e-2 have Y = 1; exact 95% lower bound 0.421, needed 0.85. (ii) 0 of 276 linearly unstable orbits have Y = 1; exact 95% upper bound 0.044, needed at most 0.05 |
| H-graded | **met** | Spearman(S4) - Spearman(S0) = 0.886, lower bound 0.740; 141 orbits, censored share 0.199 |
| H-compress | **not met** | Balanced accuracy 0.500 at K = 16 |
| H-boundary | pending | P1 0.99815 against best label-only baseline 0.94985 at 1,000 anchors; boundary error 4.8e-5 against 2.0e-3 |

These are the results of the frozen run. They are being recomputed independently
(`experiments/082_...`), re-measured on a subsample (`083_...`) and diagnosed (`084_...`,
exploratory), workflow run `wf_ef384155-d16`.

**Deviation 1: post-freeze generation cut to a random subset (Amendment 2,
`notes/07_amendment_2_postfreeze_subset.md`).** The stage that follows the family to 4,226
lattice points outside the box cost 89 CPU seconds per target against an estimate of 1 to 4;
the full lattice would have taken about 100 CPU hours. It was stopped after 38 targets, before
any post-freeze label or score had been read, and restarted on the first 500 targets of a
seeded shuffle (`experiments/081_postfreeze_subset/run_subset.py`, frozen worker unchanged).

**Replication of H-graded (Amendment 1, `notes/06_amendment_1_replication_plan.md`),** written
before the frozen analysis ran but after the coordinator had looked at the neighbour outputs;
the plan says exactly what had been seen. Three sets with no earlier measurement of the
regular radius. Results so far (`experiments/090_replication/README.md`):

- R2, 40 records of the Sofia stable set: bar met, S4 - S0 = 0.466 [0.109, 0.771]. Weak
  support: the difference comes from S0 ranking the radius backwards (-0.25); S4's own
  correlation is 0.22 with an interval that contains 0; the 40 records are 25 distinct orbits;
  32 are measured for only 100 periods.
- R3, 48 orbits of the second mass family: uninformative, 33 of 48 censored above the ladder.
- R1, post-freeze orbits of the opened family: waits for the post-freeze subset.

**Both amendments are copied into `PROTOCOL.md` after the final opening-1 analysis is written,**
so that the frozen files stay byte-identical while the frozen scripts read them.

Iteration round 2 of 4 is in use (replication). Openings used: 1 of 3.

## 2026-12-25, entry 8: opening 1 final verdict table; amendments entered in the protocol

**Final verdict table of opening 1** (frozen analysis,
`results/080_lockbox/liliao_large__nonhier135445/analysis/verdicts.json`, `tables.md`):

| Hypothesis | Verdict | Numbers of the bar |
| --- | --- | --- |
| H-regular (primary) | **not met** | (i) 34 of 64, exact 95% lower bound 0.421 (needed 0.85). (ii) 0 of 276, exact 95% upper bound 0.044 (needed at most 0.05). Reported without a bar: weighted balanced accuracy 0.976 [0.970, 0.981]; 0.760 if the share of bar (ii) sat at its upper bound |
| H-graded | **met** | Spearman(S4) - Spearman(S0) = 0.886, lower bound 0.740; 141 orbits; censored share 0.199 |
| H-boundary | **uninformative** | Inside the catalogue's box, 1,000 anchors: P1 0.99815 against 0.94985 for the best label-only baseline; mean boundary error 4.8e-5 against 2.0e-3. Outside the box: 4 linearly stable and 135 linearly unstable post-freeze orbits, fewer than the 30 of each that the bar requires; on those 139 the balanced accuracy of P1 is 0.493 |
| H-compress | **not met** | Balanced accuracy 0.500 at K = 16 |

**Post-freeze subset (Amendment 2).** 538 targets tried (the 38 before the stop and 500 of the
seeded shuffle; 4 of the 500 were among the 38): 139 orbits generated, 335 not reached, 64 seed
refinements failed. 135 of the generated orbits are linearly unstable and 4 linearly stable.
The linearly stable part of this family does not continue outside its catalogue box.

**Replication set R1 is therefore impossible** (it needed 30 to 48 linearly stable post-freeze
orbits). Amendment 3 (`notes/08_amendment_3_replication_extension.md`), written before any new
measurement, declares R1 uninformative, records that Amendment 1's rule can no longer be
satisfied, and defines two further sets and a stricter bar: R2b (all distinct Sofia orbits with
a twist value) and R4 (a fresh sample of 48 orbits of the development mass family). It also
registers S2 beside S4, because experiment 090 found that S3, and so S4, depends on the starting
state of the orbit while S2 does not. Running now (workflow run `wf_d6236953-a5c`).

**Protocol.** `PROTOCOL.md` now carries Amendments 0 (clerical), 1, 2 and 3 after the frozen
text; the frozen version is kept as `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md`. From this
point `experiments/080_lockbox/verify_freeze.py` reports `PROTOCOL.md` as changed; every other
frozen file is unchanged.

## 2026-12-25, entry 9: opening 1 verified; what the outcome label measured; disclosures

**Independent recomputation** (`experiments/082_opening1_recompute/`). An agent that did not
write the pipeline recomputed every number behind the four verdicts from the raw stage files,
with its own code and its own implementation of the exact stratified bound, without importing
or reading the analysis script. 220 quantities compared: 210 equal, 4 equal within bootstrap
noise, 6 without a counterpart, none different. Same four verdicts. The sample draw could not
be reproduced from the documentation alone; it was reproduced after reading the 60 lines of
code that define the random stream (a documentation gap, now noted in the 082 README).

**Re-measurement** (`experiments/083_opening1_remeasure/`). 24 orbits with 48 new neighbours
per distance from other seeds: Y differs for 0 of 24 (primary label). The pipeline's own 64
neighbours of 13 orbits run to 8,000 periods: no neighbour changes its primary label after
2,000 periods; Y changes for 0 of 13.

**What the departure bound measured (exploratory, post hoc).** The frozen primary label counts a
neighbour as "departed" when its largest excursion exceeds 10 times that of its first period.
Around linearly stable orbits this ratio is reproduced by the linearised, bounded motion alone
(rank correlation 0.996 to 0.9998; 2,596 of 2,611 "departed" labels at small distances
predicted by the linear flow; Y from the linear prediction equals the measured Y for 140 of
141 orbits). Such neighbours stay within 1.3% of the orbit's size (median) and do not move
further up to 8,000 periods. So the bound measured how elongated the bounded linear motion is,
not leaving the orbit. The coordinator's explanation in terms of the slow stability angle was
tested and refuted as a predictor (rank correlation -0.03 to -0.16). Around linearly unstable
orbits the same bound does flag neighbours that have moved ten times further, which MEGNO at
2,000 periods does not. Consequence: of the 30 top-stratum orbits that failed bar (i), 20 fail
only because of this label; 10 fail under every label, and 7 of those have a predicted regular
radius (S4) below the test distance. Bar (i) is not met under any pre-registered label (34, 52,
54, 54 of 64 at departure bounds 10, 30, 100, off).

**Other exploratory findings of `experiments/084_opening1_diagnosis/`** (hypotheses for future
tests, not results of the campaign):

- The 27 linearly unstable orbits whose neighbours look regular with the departure bound off
  are weakly unstable orbits just past a period doubling (26 of 27 with an index just below
  -2). For 12 of 12 tried, a linearly stable orbit of twice the period was found close by.
- S2 gives the measured radius in absolute units with no fitted number: the ratio of measured
  to predicted radius has median 1.26, and 77% of orbits are within a factor 2 of that. On the
  mode-wise draw, log A_50 = 1.05 [0.92, 1.17] log S2 - 0.08.
- S2 carries the ranking; S3 adds nothing detectable (partial rank correlation 0.19 [-0.04,
  0.42] given S2) and makes S4 slightly worse than S2.
- A quantity of the linearised flow alone (median transient amplification) ranks the radius
  about as well as S4 (0.85 against 0.84); S2 keeps a partial correlation of 0.73 given it. The
  linear margin S0 was therefore a weak baseline for this family.
- The Hill table needs harmonic 192 to give every sampled orbit's verdict, and gives none of
  the linearly stable ones at 64 or fewer.

**Disclosures.**

1. *Time stamps corrected.* At 09:44 the coordinator replaced the estimated clock times written
   in the three amendment notes and in the protocol's amendment headings by the files' actual
   times (06:05 to 06:00, 08:35 to 08:22, 10:05 to 09:26, 10:20 to 09:34). Nothing else was
   changed. Check: restoring the original time line in `notes/06` and `notes/08` reproduces the
   SHA-256 values that the replication code recorded when it implemented them (`0f89ff2b...315c`
   and `21b21309...483d`).
2. *Amendment 3 and experiment 084.* The 084 README, which recommends S2 over S4, has file time
   09:12, before Amendment 3 (09:26). The coordinator read it after writing the amendment (the
   session order: amendment, protocol copy, time-stamp fix, then the 082 and 084 READMEs). What
   the coordinator had seen is what the amendment lists: its own preliminary rank correlations
   (S2 0.89) and the R2 finding that S3 depends on the starting state.
3. *Two limits of the R2b run are in the task given to the agent and not in the amendment
   text:* a budget of 60 CPU hours (orbits taken in order of increasing scale-free period) and
   the exclusion of orbits that do not close to 1e-6 in double precision. Both are independent
   of the outcome.
4. *Post-freeze counts.* 42 targets had finished when the first job was stopped (38 at the
   time the amendment was written); 496 of the 500 shuffled targets were run and 4 were already
   among the 42. Total 538.
5. *R2 freshness.* One R2 record (`hristov-stab971-0002`) is the equal-mass member of the
   opened family. It was not in the opening-1 sample.

## 2026-12-25, entry 10: replication of the graded result; reports written; where the campaign stands

**Extended replication (Amendment 3)** (`experiments/090_replication/`, tables in
`results/090_replication/analysis_amendment3/tables.md`; workflow run `wf_d6236953-a5c`).
Primary label, final horizon, 95% bootstrap intervals over orbits:

| Set | n | Spearman(S0, rho_50) | Spearman(S2, rho_50) | S2 - S0 | Spearman(S4, rho_50) | S4 - S0 |
| --- | --- | --- | --- | --- | --- | --- |
| R2b, 101 distinct orbits of the Sofia stable set (18.3 CPU hours, all measured) | 101 | -0.281 [-0.448, -0.107] | 0.425 [0.227, 0.593] | 0.706 [0.453, 0.940] | 0.114 [-0.097, 0.309] | 0.395 [0.205, 0.583] |
| R4, 48 fresh orbits of the development mass family | 48 | -0.209 [-0.541, 0.101] | 0.940 [0.879, 0.965] | 1.148 [0.832, 1.454] | 0.932 [0.864, 0.962] | 1.141 [0.830, 1.444] |

By the rule written before these measurements: **S2 replicated** (both conditions on both
sets); **S4 replicated on one further family set** (R4 only; on R2b its own correlation has an
interval containing 0). Under the rule of Amendment 1: not replicated, because R1 could not be
run. With the departure bound off the verdicts are the same.

**Status of the four hypotheses.**

| Hypothesis | Sealed family | After replication |
| --- | --- | --- |
| H-regular | not met | not re-tested (by decision; its outcome label needs repair first) |
| H-graded | met for the registered score S4 | S2 replicated on two further sets; S4 on one |
| H-boundary | uninformative | not pursued |
| H-compress | not met | not pursued |

**Reports.** `REPORT.md` (top level, written by the coordinator), `REPORT_part_A.md`
(development phase; drafted, fact-checked on 121 items and corrected by three agents),
`REPORT_part_B.md` (sealed-data test; drafted, fact-checked on 1,105 items and corrected by
three agents; Amendment 3 results inserted by the coordinator), `REPLICATION.md`. Fact-check
notes: `notes/05_...`, `notes/09_...`. A fact-check of the top-level report and a completeness
review of the folder are running (`notes/10_...`, `notes/11_...`, workflow run
`wf_7b1b93a1-fd5`).

**Budget used.** Lock-box openings: 1 of 3. Iteration rounds: 2 of 4 (the frozen test; the
replication). The other sealed subsets (`spatial10059`, `unequal1349`, `free24582`) were never
opened.

**What the campaign found, in three sentences.** Linear stability of a repeating orbit is
decided by the orbit's periodic tidal field taken over a whole period, cannot be read from a
short table, and does not by itself tell how far regular motion extends around the orbit. The
size of that region was ranked, on a sealed family and on two further sets, by the twist reach
S2: the smallest displacement at which the amplitude-dependent shift of the two stability
angles reaches a resonance of order four or less. Nothing here is rigorous; no claim of
originality is made; an independent human literature review is the next step.

## 2026-12-25, entry 11: reports checked and corrected; seal repaired; replication guide completed; close of the campaign

Written at 13:21 GMT by the coordinator.

**Fact-check of the top-level report.** An agent that wrote none of it checked `REPORT.md`
against the result files: 113 items, 64 right, 49 needing a change
(`notes/10_report_top_factcheck.md`). All 49 were applied. A second agent then read the
rewritten text as an opponent, checked 120 items, confirmed the numbers that came in with the
rewrite, and returned 22 further corrections (17 for `REPORT.md`, 5 for parts A and B and one
missing script). All were applied. The corrections that change what a reader takes away:

- The S2 formula was printed without the absolute value and without the sign restriction.
  With the wrong form S2 changes for 62 of 141 orbits and its rank correlation with the radius
  falls from 0.894 to 0.766. The sign convention of d_k is now printed too.
- S2 is an action (a squared amplitude), not a displacement. The same slip is in the last
  paragraph of entry 10 above, which says "the smallest displacement".
- "Sealed family" was defined as a family whose stability data nobody had looked at. That was
  wrong: see "Seal" below and entry 3.
- The replication was described as cleaner than it was. 25 of the 101 orbits of R2b had been
  measured in R2 (23 for fewer periods, 2 for the same number) and R2's result was known when
  Amendment 3 was written; R4 is the development family; R2b is nearly one family (97 of 101)
  followed for 300 periods in 99 cases; the intervals treat orbits as independent.
- S2's lead over S4 on the sealed family (0.057, interval -0.006 to 0.126) is within the
  resampling noise, and in the margin band that holds 12,873 of the 13,315 linearly stable
  orbits the order is reversed (S4 0.85, S2 0.77 on 64 orbits; exploratory).
- The graded result does not rest on the flawed "departed" condition of the outcome label:
  with it off, S4 0.82, S2 0.90, margin -0.08 on the sealed family (exploratory).
- The sample of opening 1 is stratified by margin band; the rank correlations are over the
  sample as drawn, not weighted to the family.
- The linear margin did rank the radius on the development pilot (0.56 under the frozen
  label); "on no set measured" was false.

**Corrections to earlier entries of this logbook.** Entries are not rewritten; these stand
beside them.

- Entry 10 and Amendment 3 say that R1 "could not be run". The files show that R1 was declared
  uninformative from a projection and not built; the further generation batches that
  Amendment 2 prescribed were not run.
- Entry 10 says the other sealed subsets "were never opened". No opening was made, and no
  pipeline of the campaign loaded their stability data after the tiers were fixed. But see
  "Seal" below: the acquisition scripts had read and stored samples of those data earlier.
- Entries 7 and 8 and Amendment 2 give 38 early post-freeze targets. The file holds 42
  (`results/080_lockbox/liliao_large__nonhier135445/postfreeze/generated.jsonl`): 496 of the
  500 chosen targets ran, 4 were already there.
- Three command lines of 25 December were not recorded when they were run: the first analysis
  (output `analysis_before_postfreeze/`), the start of
  `experiments/081_postfreeze_subset/run_subset.py`, and the final analysis (`analysis/`).
  `REPLICATION.md` section 7.2, steps 3, 4 and 6, gives them as the code implies them and
  marks them as not recorded.
- The first post-freeze generation run was stopped by the coordinator by ending its
  background task. Six worker processes and a resource tracker of that run stayed alive, idle,
  until the coordinator ended them today at 12:44 GMT (process ids 90209 to 90215). Ending
  them appended two lines, a Python resource-tracker warning, to
  `results/080_lockbox/opening1_console.log` and to the run folder's `logs/run_all.log`.
  Nothing else under `results/080_lockbox/` changed.

**Sealed-data report.** `REPORT_part_B.md` was re-checked for everything added after its first
fact-check (`notes/09_report_part_B_factcheck.md`, addendum: 45 rows). The measured radii of
all four replication sets were recomputed from the raw neighbour files (237 rows identical),
the scores from the stored twist data, and the rank correlations. Four statements were wrong
or too strong and nine stale; all are corrected. The twist data themselves were not
recomputed, so the frozen protocol's "independent recomputation" is met only in part for the
replication.

**Completeness review** (`notes/11_completeness_review.md`, 14 findings). What was done:

| Finding | Done |
| --- | --- |
| 1. A commit would drop `results/`, `data/`, `env/` | the folder's `.gitignore` now re-includes them and keeps out the raw catalogues, `data/derived/`, the `sealed/` folders and two files above 100 MB; tested with `git check-ignore` |
| 2. Sealed stability data outside the loader | see "Seal" below |
| 3. `REPLICATION.md` stopped before the sealed run | section 7 added, each command checked against the code; README for experiment 081 |
| 4. Broken step 5 of experiment 012 | the script reads `data/liliao_large/duplicate_groups_ids.json` (ids only); compiled, not re-run |
| 5. Experiment 090 refuses regenerated inputs | stated in `REPLICATION.md` section 7; code unchanged |
| 6. Untraceable and stale report statements | applied in `REPORT.md`, `REPORT_part_A.md`, `REPORT_part_B.md` |
| 7. Print-only scripts, missing READMEs | five outputs stored under `results/`; READMEs for experiments 000 to 004. Not done: `proto.py` was not run again (it overwrites its result file), so the eigenvalues of the figure-eight's constant term are still stored nowhere |
| 8. Things not kept | the task texts of eleven multi-agent runs are in `notes/workflow_tasks/`. Still not kept: the two short scripts with which the coordinator read neighbour outputs before the frozen analysis; the first labeller's code; the fact-checkers' scratch scripts |
| 9. Environment never rebuilt | rebuilt from `env/lock.yml` on this machine; 295 tests pass (`env/REBUILD_TEST.md`). Not tested on another machine; no Julia version recorded |
| 10. Nothing fixes the state of the folder | `FOLDER_MANIFEST.sha256` written after this entry (it covers this logbook, so its own checksum cannot be stated here) |
| 11. Leftover processes | ended, see above |
| 12. Stale README statements | corrected, except `CHARTER.md` |
| 13. Material outside the folder | copied to `notes/external/` with checksums |
| 14. Hygiene | not done: stray `__pycache__` folders and figures stored under `experiments/` are left as they are |

**Seal.** Before the tiers were fixed (entry 3), the data-acquisition scripts read the
sources' stability fields for every subset and stored samples of them in plain files beside
the loaders. Entry 5 moved one such file. Today at 12:55 GMT seven more were moved, byte for
byte, into `data/liliao_large/sealed/`, `data/hristov/sealed/` and
`data/liliao_planar/sealed/` (one of the seven was not in the review: a computed multiplier
modulus for 40 records of `unequal1349`). Stripped copies lie at the old paths; the scripts no
longer read or store such data (`data/strip_sealed_copies.py`, `data/SEALED_FILES.md`). After
the repair: 295 tests pass; 35 of the 36 frozen files equal the freeze manifest, the 36th
being `PROTOCOL.md`, which carries the amendments.

What the move does not repair, stated for any later opening:

- The contents of those files were printed to the agents that ran the acquisition scripts on
  24 December. For `spatial10059`, `free24582` and 40 records of `unequal1349` it can no
  longer be shown from the folder that nobody saw their stability data.
- During today's repair the agent printed no stability value, but key names and list lengths
  showed it which stability classes occur for `free24582`, the number of duplicate groups with
  conflicting flags in `spatial10059`, and the number of undecided records of one lock-box
  subset; and two lines of `data/hristov/loader.py` state the source's flag for the records of
  `free24582`. The values were not passed to the coordinator and are not written here.
- The coordinator knew, from entry 3, the flag count of the opened family before the freeze,
  and used its share of linearly unstable orbits when choosing the form of the H-regular bar
  (entry 6).
- Two repairs wait for the next freeze because they touch frozen files: the flag counts that
  `data/liliao_large/loader.py` prints when run by itself (line 358), and the seal test in
  `src/rfi/catalog.py` (line 75), which accepts any non-empty value of the variable and then
  opens every sealed subset, not only the one named in the opening.

**Owner page.** A private page was created from `REPORT.md` with one figure (linear margin and
S2 against the measured radius, 141 orbits): https://claude.ai/artifact/EbSt2JNdivBfFSq9pUkr2z .
Builder: `experiments/099_report_page/build.py`.

**Budget.** Unchanged: lock-box openings 1 of 3, iteration rounds 2 of 4.

**Where the campaign stands against the goal.** The goal asked for a symbolic description of
an unseen influence that predicts which repeating orbits are regular forever. What was found
is narrower and is stated in `REPORT.md`: a quantity computed from one linearly stable orbit,
the twist reach S2, ranked the measured size of the region of regular motion on a sealed
family (as a reading after the fact; the registered score S4 met its bar) and on two further
sets under an amended rule with the limits listed there. What was not found: a yes/no
predictor (H-regular not met), a short formula (H-compress not met), a mass law that
extrapolates (H-boundary uninformative), and anything about "forever", which no finite
measurement reaches. Nothing is rigorous, no claim of originality is made, and the next step
is the owner's: an independent human literature review, and the decision whether to spend a
second opening on S2 with a repaired outcome label.

## 2026-12-25, entry 12: round 3 opened

Written at 13:27 GMT by the coordinator.

**Why.** Entry 11 closed the campaign with the yes/no question unanswered and listed a second
test as the owner's decision. The owner's standing instruction is to keep iterating until the
question is answered or shown to be out of reach, and the protocol's budget allows it (openings
1 of 3 used, iteration rounds 2 of 4). So round 3 starts now, inside the budget. The
`FOLDER_MANIFEST.sha256` of entry 11 (SHA-256 `bb115de9...6a967`) fixes the state before it.

**Status of earlier data.** Everything measured so far, including the 417 sampled orbits of
the opened family, is development data for round 3. Nothing of it can count as a test again.

**First look (exploratory, in-sample; `experiments/103_round3_first_look/first_look.py`,
output `results/103_round3_first_look/first_look.txt`).** On the 141 sampled linearly stable
orbits of the opened family, the rule "regular at distance rho when rho <= c x rho_S2" with
c = 1 (no fitted number) gives a balanced accuracy of 0.911 against the frozen label and 0.945
with the departure bound off, pooled over the nine rungs. At rho = 1e-4 with c = 1.26 it agrees
with the measured outcome for 122 of 141 orbits (frozen label) and 133 of 141 (bound off).
Much of the pooled figure is trivial (rungs far from any orbit's radius), and no baseline was
run; both are the design agents' task.

**Plan.**
1. Design (running; workflow run `wf_42350acf-17d`, task text in `notes/workflow_tasks/`
   when finished): a repaired outcome label (experiment 100); the yes/no rule with baselines,
   transfer and power (experiment 101); candidate test sets and their cost, without reading
   any sealed outcome (experiment 102); the mathematical statement behind "regular forever"
   (`notes/12_regular_forever_statement.md`).
2. The coordinator writes protocol version 2 for round 3; an adversarial review; repairs.
3. Freeze by checksum, including the two seal repairs that waited for a freeze
   (`data/SEALED_FILES.md`).
4. Run; independent recomputation; report.

**Rule kept from the start.** No reading of sealed outcomes during design; the test sets are
chosen from masses, periods and costs alone.

**Addendum to entry 12, 20:42 GMT.** The four design agents of run `wf_42350acf-17d` stopped
after about four minutes at 13:30 GMT on a usage limit of the service, before writing anything
into the folder (checked at 20:37: the six folders of experiments 100 to 102 did not exist,
and `FOLDER_MANIFEST.sha256` matched every file except this logbook). Nothing ran between
13:30 and 20:37. The same run was started again at 20:37 with unchanged task texts.

## 2026-12-25, entry 13: round 3 design results; refinement started

Written at 21:36 GMT by the coordinator. Everything in this entry is development-phase and
exploratory. Sources: the READMEs of experiments 100, 101 and 102 and
`notes/12_regular_forever_statement.md` (run `wf_42350acf-17d`, finished about 21:35 GMT).

**Outcome label (experiment 100).** Compared on 758 measured orbits and 184,208 stored
neighbour runs. Recommended: "regular" (alive at the horizon, energy error at most 1e-9,
MEGNO at most 3) and "near" (stored excursion at most 3 times the excursion of the linearised
motion of the same initial displacement, with growth along unstable directions followed only
until it reaches a factor 3). On the 141 linearly stable orbits of the opened family it
equals the pre-registered variant "departure bound off" (Y = 1 for 115); on the 276 linearly
unstable ones it gives Y = 1 for 2 (bound off: 27; frozen label: 0). Around linearly stable
orbits a regular neighbour follows the linearised motion closely (measured over linear
excursion: median 0.99, 99% point 1.11). Two things the campaign had not recorded: the stored
excursion is a distance from a 4,096-point polyline and has a resolution floor that dominates
for the long orbits of R2 and R2b; and near the change of linear stability "left the orbit" has
no sharp meaning, so the label there is decided by its two constants. Code:
`experiments/100_label_repair/label_v2.py`.

**Yes/no rule from S2 (experiment 101).** The conversion of S2 to a distance used so far
(experiment 084) depends on the random neighbour draw and on the two largest rungs; a version
from the orbit alone (`kappa_exact`) replaces it. Rule: regular at distance rho when the
orbit is linearly stable and rho <= rho_S2, no fitted number.
- Opened family, 141 linearly stable orbits, pooled over nine rungs: balanced accuracy 0.949
  [0.939, 0.960] with the bound off, 0.911 under the frozen label. R4: 0.978. Pilot: 0.90.
- Much of that is trivial. On all 417 orbits the rule equals "verdict plus one radius for
  every orbit" (0.910 against 0.910). On the pairs within half a decade of the measured
  radius the rule is right 0.80 of the time against 0.64 for the single radius.
- It is not shown to need the twist: a fitted power of a quantity L of the linearised flow
  does as well inside the opened family (difference 0.005 [-0.008, 0.019]).
- It does not transfer cleanly. On R2b at c = 1 it loses to a single radius (-0.089); the
  fitted constant there is 12.5, and 2.1 where the horizon is long. The 17 orbits of the
  opened family off by more than a factor 3 are 16 times "too strict", where S2 comes from an
  isolated resonance of order 3 or 4.

**Test sets (experiment 102).** No sealed outcome was read.
- The two planar sealed subsets cannot serve: on the open sister set of `unequal1349` the
  refinement diverged for 18 of 18 sampled orbits and the twist failed for 18 of 18;
  `free24582` holds orbits that start at rest, on which the twist code was never run, and
  whose open analogue mostly cannot be followed for one period in double precision. The
  spatial subset needs a twist code in three dimensions. So round 3 will not use an opening.
- Proposed: (A) 223 fresh orbits of the opened family (143 linearly stable), at least 3 grid
  steps from every orbit already measured, ids in `results/102_round3_sets/A_candidates.json`
  (SHA-256 `10db76bf...0cc8cb`); (D) fresh orbits of `liliao_large/roadmap_case1` with a
  ladder reaching 0.3. The margin bands nearest zero of the opened family are used up.
- On (D)'s development orbits (R3 with an extended ladder, 2,112 new neighbour runs) the rule
  with c = 1.26 is right for 28 of 48 at rho = 0.1, the measured over predicted radius has
  median 1.9, and the rank correlation is 0.32.

**Mathematical statement (notes/12).** The only rigorous sense of "regular forever" found: for
a linearly stable orbit with distinct multipliers, no resonance up to order 4 and a
non-degenerate twist, a share of neighbours that tends to 1 as the distance tends to 0 is
quasi-periodic for all time (a KAM theorem for elliptic fixed points of symplectic maps; in
dimension 4 the tori do not enclose the orbit, so the orbit need not be Lyapunov stable).
Evaluated numerically, those conditions hold for all 141 sampled linearly stable orbits of the
opened family, so they cannot be the yes/no rule; all predictive content lies in the size
estimate. Prior work found for the mechanism behind S2: in accelerator physics "detuning with
amplitude" carries the tune onto a resonance and limits the dynamic aperture (Zimmermann et
al. 1998); Páez and Efthymiopoulos 2018 take the inner border of the lowest-order resonance,
located by a normal form, as a boundary of effective stability. The scalar S2 used to rank
orbits across a catalogue was not found in the sources opened. This is an AI search, not the
required human literature review.

**Decision.** The rule as it stands would probably pass inside the opened family and fail on
transfer, and a pass inside one family would not answer the goal. So before any freeze the size
estimate is refined on development data, with transfer between families without refitting as
the criterion: one master table (experiment 104), three independent attempts (geometry of the
neighbours' actions and the resonance lines; resonance widths and overlap; a least-theory
search with leave-one-set-out scoring) and an adversarial judge (experiments 105, 106). Run
`wf_c0fd61e7-340`, started about 21:45 GMT. The orbits of the two proposed test sets are not
to be touched by any of this.

## 2026-12-25, entry 14: refinement results; coordinator's decisions for the round-3 test

Development-phase. Refinement run `wf_c0fd61e7-340` ended about 23:25 GMT (5 agents, no
failure). Folders: `experiments/104_dev_master`, `105_refine_empirical`, `105_refine_geometry`,
`105_refine_widths`, `106_refine_judge`, with results under the same names in `results/`.
x = log10(measured rho_50 / predicted radius) under label v2; "transfer sets" are the opened
family, R4, pilot2, R3 (merged ladder) and R2b restricted to orbits whose slower stability
angle makes at least 20 turns within the horizon.

**Master table (104).** 441 rows (opened 141, R2 40, R2b 101, R3 48, R4 48, pilot1 31,
pilot2 32; 416 distinct records), 92,984 neighbour rows. Every "equals stored" check passed
(`results/104_dev_master/checks.json`). Found on the way: the stored `s2_detail` names the
wrong resonance order for 23 orbits (a tie between k, 2k, 3k); the opened family's counts by
order of the resonance that gives S2 are 13/20/66/42, not 12/20/67/42 as in the README of
experiment 101.

**Three attempts (105).**
- Least-theory search: of 4,089 fitted products of powers, none transfers better than the
  twist reach with no fitted number; a fitted constant in front of rho_S2 makes transfer
  worse; the frozen a L^b of experiment 101 has per-set medians from -1.51 to +1.04. The
  twist with the conversion and no resonance at all, 1/sqrt(2 pi kappa max|tau|), has rank
  correlation 0.82 to 0.91 with the measured radius in every transfer set.
- Resonance widths and overlap: negative. No width-based estimate beats rho_S2 on transfer.
  A typical zone of order 3 or 4 is as wide as its distance from the orbit, outside the range
  of the pendulum formula.
- Geometry: a neighbour at distance rho has signed mode actions rho^2 a (a "ray"); it meets
  the resonance line (k, n) where (tau^T k).a rho^2 = n - k.omega. S2 is the case of two rays
  along the axes. Taking the distance at which half of a fixed cloud of rays has reached a
  set fraction of the way to its first line gives `rho_geo`.
- Every record of `roadmap_case1` (R3, pilot1) is an exact triple cover of a shorter orbit,
  with omega = 3 omega' - (2, 1). Resonance orders must be counted on the shorter orbit.
- No estimate describes orbits whose slower angle makes fewer than about 20 turns within the
  horizon (most of R2b): measured radii there are 10 to more than 100 times the prediction.

**Judge (106).** Rewrote every candidate from its written definition and its own scoring;
radii agree to 6.0e-15, 8.7e-7 and 2.2e-16; 285 of 309 scores agree to 5e-4 and 24 differ by
convention only. Numbers (`results/106_refine_judge/scores.md`, `attack.md`):

| | rho_S2 | rho_self | rho_cov x 0.637 | rho_geo |
|---|---|---|---|---|
| median x: opened / R4 / pilot2 / R3 / R2b long | +0.09 / +0.01 / -0.01 / +0.27 / +0.32 | +0.09 / +0.01 / -0.01 / +0.11 / +0.32 | -0.00 / -0.05 / -0.06 / +0.12 / +0.14 | -0.02 / -0.11 / -0.10 / -0.01 / +0.02 |
| sd of the five medians | 0.151 | 0.131 | 0.094 | 0.057 |
| near-pair accuracy, pooled | 0.781 | 0.808 | 0.812 | 0.837 |
| near-pair accuracy on R4 | 0.885 | 0.885 | 0.885 | 0.823 |

rho_geo minus rho_S2: sd of medians -0.095 [-0.160, -0.036]; pooled near-pair accuracy +0.056
[+0.027, +0.086]; on R4 -0.062 [-0.135, +0.010]. With the fractions tuned on four sets and
scored on the fifth, near-pair accuracy is 0.819 against 0.771 for rho_S2. The fractions are
not pinned by the data (f12 from 0.10 to 0.42 depending on the tuning set). On R3 the gain is
in level only: rho_geo shuffled among R3 orbits keeps 0.846 of 0.885 and one radius for every
orbit gets 0.877. The judge printed the first 300 characters (header keys, no id) of the two
test-list files.

**Coordinator's decisions (23:40 GMT).**
1. Primary: `rho_geo` as defined in `results/106_refine_judge/frozen_candidates.md` section 2,
   with the fractions tuned on the opened family only (0.25, 0.5, 1). Considered and not
   taken: fractions tuned on all development sets, which would remove the expected small loss
   on roadmap_case2 but leave no family on which the numbers were not tuned. Comparators:
   rho_S2 (no tuned number) and one radius for every orbit refitted on the test sample.
2. Label v2, unchanged. No change of the candidate after this entry.
3. Scope condition from the orbit alone (linearly stable, twist ok, not on a line of order at
   most 4, both angles at least 0.003 from 0 and 1/2, at least 20 turns of the slower angle
   within the horizon). Out-of-scope orbits are measured and reported apart. A registered
   horizon hypothesis: for short-horizon orbits of set D the radius measured at 8,000 periods
   is smaller than at 2,000 and nearer the prediction.
4. Test sets: A (223 fresh orbits of the opened family; in-family), D (fresh
   `roadmap_case1`; transfer of the numbers), C2 (96 fresh `roadmap_case2`; transfer of the
   numbers; the primary is expected to be slightly worse than rho_S2 there), and L, a family
   the design has not seen: elliptic Lagrange solutions generated in closed form (transfer of
   form and numbers). L is rehearsed for feasibility and for its ladder on a pilot list that
   is disjoint from its test list; nothing in the candidate may change because of the pilot.
5. The files of the first freeze are not edited. The two seal repairs that waited for a freeze
   go into a new guard module used by every round-3 script.
6. Predictions for a set are written and their checksum recorded before any neighbour run of
   that set.

Build run `wf_9a0804a2-32d` started 23:45 GMT: pipeline (experiment 110), Lagrange rehearsal
(111), statistics and analysis script (112), then the protocol `PROTOCOL_ROUND3.md`, three
adversarial reviews (leakage, statistics, code against protocol) and one repair pass. Script:
`notes/workflow_tasks/rf-influence-round3-protocol-wf_9a0804a2-32d.js`.

## 2026-12-26, entry 15: the Lagrange pilot; decision 4 of entry 14 amended before any freeze

Development-phase. 00:15 GMT. The rehearsal agent's pilot on the Lagrange family
(`results/111_lagrange_rehearsal/pilot_tables.md`, `pilot_orbits.csv`; 7 linearly stable and
1 linearly unstable orbit, 16 neighbours per rung, 2,000 periods) shows the candidates too
generous on a family the design had not seen: x = log10(measured rho_50 / predicted) for
rho_geo is -0.86, -0.48, -0.40, -0.69, -0.12, -1.05, -0.25 (median -0.48); for rho_S2 the
median is -0.39; for rho_cov x 0.637 it is -0.29.

**What the coordinator read in the same file (a hypothesis, not a result).** The linearised
excursion per unit displacement is 220 to 490 for these orbits; in the five catalogue
development sets its median is 1.1 to 4.2 (`results/104_dev_master`, column `L`). The product
measured rho_50 x (linearised excursion / rho) is 2.07, 3.2, 1.88, 1.82, 0.90, 1.05, 0.41 for
the seven pilot orbits; in the catalogue sets rho_50 x L is at most 0.20 (computed at 00:25
from the master table and `results/106_refine_judge/predictions.csv`: opened 0.0002 to 0.082,
R4 up to 0.022, pilot2 up to 0.072, R3 0.055 to 0.20, R2b long horizon up to 0.024). So in
the Lagrange family neighbours may be lost when their linearised excursion reaches about the
size of the orbit, before any resonance line of order up to 4; in the catalogue families the
resonance reach binds first. A term min(rho_geo, c_e / L) with c_e from 1 to 3 binds on none
of the 298 catalogue development orbits with a radius inside the ladder, so those data cannot
test it.

**Decision (amends decision 4 of entry 14; nothing was frozen).** Entry 14 said that nothing
in the candidate may change because of the Lagrange pilot. That would have sent to the frozen
test a rule already seen to miss by a factor of about 3 on the first family outside the
catalogues, and would have used the test to confirm a known defect. Instead:
1. The Lagrange family becomes development data. A development set of about 56 Lagrange
   orbits is measured (experiment 113), the excursion hypothesis is tested against rivals
   (higher-order lines, horizon, validity of the normal form, family-specific causes), and an
   independent agent attacks the result (experiment 115).
2. The role "family not seen by the design" passes to a second generated family, hierarchical
   retrograde orbits (experiment 114), rehearsed blind: no candidate radius is computed for
   any of its orbits before the freeze, and its pilot is used for the ladder and cost only.
3. A change of the candidate is admitted only with a stated mechanism, the fewest tuned
   numbers, and no worsening of the five catalogue development sets. Fresh Lagrange orbits in
   the test then count as a family seen in development.
The protocol step of build run `wf_9a0804a2-32d` is held until this is in. Run
`wf_3c7d8b18-c08` started 00:35 GMT.

## 2026-12-26, entry 16: Lagrange diagnosis, its adversarial check, the blind rehearsal; one more development step before the freeze

Development phase. Nothing is frozen and nothing below is a test result. Run
`wf_3c7d8b18-c08` (three agents) ended shortly before 03:40 GMT; its script is in
`notes/workflow_tasks/`.

**Correction of entry 15 (my error).** Entry 15 compared two different quantities. Column `L`
of the master table (experiments 101 and 104) is a growth ratio: largest linearised excursion
over the horizon divided by the largest in the opening period. It is not the linearised
excursion per unit displacement that `results/111_lagrange_rehearsal/pilot_orbits.csv` holds.
With one definition for every set (E_lin: first-order excursion of the shape per unit
displacement, in units of the orbit's size, from the orbit alone) the contrast is real but
smaller: median rho_50 x E_lin is 1.35 on the Lagrange set against 0.027 to 0.55 on the five
catalogue sets (`results/113_lagrange_dev/repair.md` section 3).

**Experiment 113 (Lagrange development set; `results/113_lagrange_dev/diagnosis.md`, `repair.md`).**
- 55 linearly stable Lagrange orbits measured (48 new draws of seed 20261231 and 7 pilot
  orbits; 26,368 new neighbour runs, 2,000 periods, 32 neighbours per rung). Every rho_50 lies
  inside the ladder (2.1e-5 to 0.016). Candidate radii were hashed before the runs.
- As registered, the candidates are too generous here: median x = -0.32 (rho_geo), -0.14
  (rho_S2), -0.20 (rho_cov x 0.637); share of near pairs right 0.69, 0.74, 0.75.
- "Neighbours are lost when the linearised excursion equals the size of the orbit" fails as a
  law: the sd of log10(rho_50 x E_lin) is 0.52 against 0.32 for x(rho_geo), and the product
  falls with the mass parameter beta.
- As a cap it works on held-out orbits of the family: min(rho_geo, c_e / E_lin) with c_e tuned
  on 24 orbits gives, on the other 24, median x -0.31 -> -0.04 and near pairs right
  0.70 -> 0.82. It binds on 0 of 307 catalogue development orbits, so the catalogue scores of
  experiment 106 do not change and the catalogue data cannot test it.
- Rivals: higher order caps (5 to 12) and lines in the slow angle worsen every catalogue set
  (pooled near pairs right 0.837 -> 0.800 at order 6); the horizon has no effect (8,000 against
  2,000 periods: at most -0.026 decades on 11 orbits); the normal form is used far outside its
  range (neglected terms at rho_geo about 100 times the leading ones against 0.6 to 2.3 on the
  catalogue sets).
- What ends the lost neighbours (3,498 near rho_50, re-integrated): 74 % after the two smaller
  bodies pass to the other triangular side; 75 % end in a close approach of those two bodies.
  The neighbours are lost at the edge of the libration of the two smaller bodies.
- Known defect of the cap: too strict for beta from 0.08 to 0.12 (median x about +0.5).

**Experiment 115 (adversarial check; `results/115_lagrange_verify/verdict.md`).** Recomputed
with its own code: 64 of 64 radii and 117 scores equal. Three disagreements: (D1) E_lin as
coded in experiment 113 depends on rounding at the turning phases of the shape curve (26 of 55
values up to 23 % high); a rounding-free definition E_perp
(`experiments/115_lagrange_verify/capped_radius.py`) moves the tuned constant from 1.585 to
1.41. (D2) every 8th phase is not converged on R2b; all 2,048 phases are used now. (D3) the
gain is positive in 499 of 500 splits, not in every split. Attack results: the cap is not a
proxy for the masses, the eccentricity or the slow angle; inside the family the held-out data
do not separate it from a plain factor 0.47 x rho_geo or from a cap on the smallest mass, but
those rules, applied unchanged, lower the pooled catalogue score from 0.837 to between 0.55 and
0.80, while the excursion cap changes no catalogue orbit. The label's "near" condition decides
no radius. Recommendation: primary min(rho_geo, 1.41 / E_perp), worded as an empirical limit of
validity with one number tuned on 24 Lagrange orbits, not as a mechanism.

**Experiment 114 (blind rehearsal; `experiments/114_unseen_family/README.md`).**
- The retrograde hierarchical family (`hier114`) is not a family the design has not seen: all
  64 prepared records of `liliao_large/roadmap_case1` (set R3, and so the proposed test set D)
  are three circuits of a member at nominal period ratio X = 1.8276, to 1.3e-13 in three
  invariants (`results/114_unseen_family/identity_roadmap.json`). Blind pilot, five linearly
  stable orbits with X from 1.2 to 7.2: rho_50 = 0.081 to 0.203.
- The agent used the one allowed fallback, the prograde construction (`hpro114`,
  `unseen_family_pro.py`, 600 candidates, seed 20270101). No development record examined is a
  member. Blind pilot, five linearly stable orbits with X from 3.6 to 8.5: rho_50 = 0.012 to
  0.256 (1.3 decades). No candidate radius was computed for any orbit of either family.

**Coordinator's own check at about 03:43 GMT (exploratory).** From
`results/113_lagrange_dev/dev_orbit_table.csv`, `results/115_lagrange_verify/frames.csv` and
the master table: a second cap, built from the normal form itself, does about as well on the
Lagrange set as the excursion cap. With N3 = 1 / sqrt(h3_max x kappa_exact) (the distance at
which the cubic part of the normalising change of variables equals the linear part), the rank
correlation of rho_50 with N3 is 0.86 and the sd of log10(rho_50 / N3) is 0.36 over the 55
orbits (excursion: 0.57 and 0.51; rho_geo: 0.84 and 0.32). min(rho_geo, c x N3) with c = 5.25
(median x = 0 on all 55; not a held-out number) gives sd of x 0.26, 76 % within a factor 2, and
median x +0.28 in the band beta 0.08 to 0.12 (excursion cap at 1.35: 0.26, 82 %, +0.49). On the
catalogue sets it binds on 3 of 307 orbits (all in the opened family) at c = 5.25 and on none
at c = 7.9. The quadratic analogue (h2_max) does worse (sd 0.41). So two caps compete, and the
second has a stated reason: the twist formula is a truncated series, and it is trusted only
where its next terms are small.

**Decisions (nothing is frozen).**
1. `hpro114` is accepted as the set that tests transfer to a family not seen in development,
   with the weakness the agent names (prograde and retrograde orbits are two branches of one
   construction). It stays blind until the freeze: no candidate radius for any of its orbits.
2. `hier114` becomes a development set (experiment 116). It contains set R3, so it was never
   unseen; it shows whether the rule and the two caps hold along the period ratio X from 1 to
   8, which is the regime of the unseen set. Predictions are hashed before its neighbour runs.
   Neither cap has a number tuned on it.
3. The two caps are compared by a rule fixed now, before experiment 116 has data.
   PE = min(rho_geo, 1.41 / E_perp). PN = min(rho_geo, c_N x N3), c_N tuned on the same 24
   Lagrange orbits by the same rule (median x = 0) in experiment 117.
   (a) A cap is set aside if, against rho_geo unchanged, it lowers the share of near pairs
       right by more than 0.02 on the hier114 development set or on any catalogue set.
   (b) Of the caps that remain, the one with the higher mean share of near pairs right over
       the seven development sets (Lagrange: scoring half only) becomes the primary. If the
       paired resampling interval of the difference contains 0, PN is preferred, because its
       quantity is already part of the rule's own series and its reason is stated.
   (c) If none remains, rho_geo stays the primary, the caps are reported as secondary
       readings, and the protocol says in advance that the Lagrange set is expected to miss.
   (d) If rho_geo itself misses on hier114 (|median x| above 0.3 and no cap repairs it), that
       is diagnosed before any freeze, as was done for the Lagrange set.
4. Entry 15 admitted a change "only with a stated mechanism". The excursion cap does not meet
   that in the strict sense (experiment 115). The rule in 3 replaces that wording: a cap is
   admitted as a stated limit of validity of the truncated series, with one tuned number, if
   it changes no catalogue score for the worse and holds on a development set it was not
   tuned on. The report must call it that, and must name the tuned numbers: three line
   fractions (tuned on the opened family) and one cap constant (tuned on 24 Lagrange orbits).
5. Test sets after this step: A (opened family), D (roadmap_case1), C2 (roadmap_case2), L
   (Lagrange, seen in development; `results/113_lagrange_dev/dev_exclusion_list.json`
   excluded), H (hier114, seen in development; fresh orbits), U (hpro114, not seen).
6. Run `wf_549fd531-28c` (script `notes/workflow_tasks/rf-influence-round3-capselect-wf_549fd531-28c.js`)
   started 03:47 GMT: experiment 116 (hier114 development set, hashed predictions),
   experiment 117 (the normal-form cap as a defined quantity, on the existing six sets only),
   then experiment 118 (independent recomputation, the rule of decision 3, the final written
   definitions). The protocol step of build run `wf_9a0804a2-32d` stays held until it is in.

## 2026-12-26, entry 17: seventh development set, the normal-form cap, the judge; the primary is fixed, with one departure from the rule of entry 16

Development phase. Nothing is frozen and nothing below is a test result. Written 06:53 GMT
from the result files of run `wf_549fd531-28c`, whose last agent (experiment 118) had written
its verdict but not yet returned.

**Experiment 116 (hier114 development set; `results/116_hier_dev/scores.md`, `diagnosis.md`).**
53 linearly stable in-scope orbits and 7 linearly unstable ones; 40,128 new neighbour runs.
The prediction file (SHA-256 `ae1df90d...4fe77e`) was written 53 seconds before the neighbour
pool started; this holds for the 48 + 6 new draws, not for the 6 pilot orbits. Nothing was
tuned on this set.
- rho_geo: median x -0.12, half width 0.24, near pairs right 327 of 406 (0.805), rank
  correlation with the measured radius +0.92, 44 of 53 within a factor 2.
- Neither cap acts: PE binds on 3 orbits and changes no near pair; PN binds on none.
- Trend along the nominal period ratio X: median x +0.19 (X 1 to 1.5), -0.12, -0.09, and
  -0.23 (X 4 to 8, generous by a factor of about 1.7 on every one of 18 orbits). The spread of
  the radii is carried by X: one refitted radius does as well as rho_geo (336 of 406).
- Weakest point named by the agent: at X above 4 the radii lie near 0.2 of the orbit's size,
  where a draw is no longer a small displacement.

**Experiment 117 (normal-form cap; `results/117_validity_cap/cap_study.md`).** Negative. N3
as stored is a property of the record: along a Lagrange orbit it changes by a median factor
22 with the starting phase and by up to 10.4 with the numbering of the bodies. Made a property
of the orbit (two forms), it is set aside by decision 3(a) of entry 16 (pilot2 loses 0.115 and
0.213 of its near pairs right). Only the stored form passes, with c_N = 5.12 where its stated
reason gives 1.

**Experiment 118 (judge; `results/118_cap_judge/verdict.md`, `table.md`).** Recomputed with
its own code: 60 of 60 radii, 1,320 of 1,320 shares, radii to 2.6e-12. Rule of entry 16 to the
letter: neither cap set aside; mean share of near pairs right over the seven sets PE 0.820,
PN 0.814, rho_geo 0.805; PE minus PN +0.006 (95 % interval -0.006 to +0.018). The interval
contains 0, so the tie clause of 3(b) gives PN.

**Decision: the primary is PE = min(rho_geo, 1.41 / E_perp). This departs from the letter of
decision 3(b) of entry 16, and the reason is recorded here before any freeze.** The tie clause
preferred PN "because its quantity is already part of the rule's own series and its reason is
stated". Experiments 117 and 118 show that this premise is false: the quantity that passes
3(a) depends on how the orbit is recorded on the one family where the cap acts, and its
constant is 5.12 against the 1 of the stated reason. The data do not prefer PN (PE is ahead or
level on every set). A limit of validity that changes with the starting point of the record
cannot be handed to an outside researcher as a property of the orbit. PN is kept as a declared
secondary reading with no bar, as are the smaller of both caps and rho_cov x 0.637 with the
excursion cap. Comparators: C1 = rho_S2 (no tuned number), C2 = rho_geo unchanged, C0 = one
radius per set refitted on the test sample.

**What the protocol must say in advance (from experiments 116 to 118).**
- Tuned numbers of the primary: the line fractions f_1 = f_2 and f_3 (opened family, 137
  orbits), the choice f_4 = 1, and the cap constant 1.41 (24 Lagrange orbits).
- The cap has been seen at work on one family only.
- rho_geo is expected to be generous by a factor of about 1.7 where its value comes from a far
  line (hier114 with X from 4 to 8). The blind set U is the prograde branch of the same
  construction with X from 3 to 9, so this is a stated risk for U.
- On hier114 the rule can be tested for level along X, not for ranking: no bar of the form
  "primary beats one refitted radius" on set H.
- Weakly linearly unstable orbits (mu below about 1.03) can show a share of 1/2 or more at
  single rungs near rho = 0.04.
- Exclusion lists for the test: `results/113_lagrange_dev/dev_exclusion_list.json`,
  `results/116_hier_dev/dev_exclusion_list.json`.
Next: the build run `wf_9a0804a2-32d` is resumed with these decisions (pipeline and statistics
extended to sets L, H and U, then the protocol, three adversarial reviews, repair), then the
freeze and the test.

**Corrections and additions to entries 16 and 17 (written 07:11 GMT, 26 December).**
- Entry 16 says of the higher order caps that they "worsen every catalogue set". That holds
  from order 8 on. At order 5 set R3 is unchanged and at order 6 it improves (115 to 119 of
  130); the pooled catalogue share of near pairs right falls at each of the four orders tried
  (0.837 to 0.812, 0.800, 0.718, 0.637 at orders 5, 6, 8, 12; `results/113_lagrange_dev/repair.md`
  section 2). Found by the fact check of the owner page (run `wf_b1618fdb-8a3`).
- The factor 22 of entry 17 (N3 along a Lagrange orbit) is experiment 117's figure; the judge's
  own sampling of starting points gives 13 (largest 30). On the catalogue sets the factor is
  1.04 to 1.35 and on hier114 1.13.
- The judge (experiment 118) returned after entry 17 was written and agrees with the choice of
  PE on the evidence; it then named both radii in `final_candidates.py`
  (`primary(..., which=...)` has no default) and added a dated note to
  `frozen_candidates_v2.md`.
- Owner page: `REPORT_round3_status.md` (interim status of round 3) and two figures were added
  to `experiments/099_report_page/build.py`. Three review agents checked the text against the
  result files, the wording and the rendered page; 2 false statements and 17 misleading or
  incomplete ones were corrected before the page was updated.
- Build run `wf_9a0804a2-32d` resumed at about 07:10 GMT with an edited script (copy in
  `notes/workflow_tasks/`): pipeline and statistics extended to the rule of entry 17 and to
  sets L, H and U; then the protocol, three adversarial reviews and the repair.

## 2026-12-26, entry 18: the test pipeline, the protocol, three adversarial reviews, the repair; coordinator's decisions before the freeze

Written 12:16 GMT. DEVELOPMENT PHASE. Nothing is frozen; `ROUND3_FREEZE_MANIFEST.txt` does not
exist; no orbit of a test set was labelled, prepared, predicted or measured; nothing was
computed for an orbit of hpro114.

**What the build run `wf_9a0804a2-32d` delivered** (10 agents; script in `notes/workflow_tasks/`).
- Pipeline `experiments/110_round3_test/` extended to the rule of entry 17 and to sets L, H, U
  (`r3_caps.py` holds copies of the functions of experiment 118; 415 of 415 development radii
  equal `results/118_cap_judge/orbit_radii.csv` to 4.4e-12; three calculations of K and m agree
  on 415 of 415).
- Statistics `experiments/112_round3_stats/`, `notes/13_round3_statistics.md`: bars, simulated
  pass probabilities (`results/112_round3_stats/passmarks_v3.md`), the analysis script
  `r3_analyse.py` version 2.1 with the fixed sentences.
- `PROTOCOL_ROUND3.md` (909 lines) and `experiments/110_round3_test/FREEZE_FILES.txt` (91 files:
  Part 1 74, Part 2 17).
- Three adversarial reviews, none of which repaired anything: `notes/14_round3_redteam_leakage.md`
  (4 major, 12 minor), `notes/14_round3_redteam_statistics.md` (5 major, 10 minor),
  `notes/14_round3_redteam_code.md` (5 major, 9 minor). No blocker. No evidence of a leak.
- Repair, `notes/15_round3_review_response.md`: 45 findings; 37 repaired, 8 accepted as limits
  and written into section 10 of the protocol, the second half of one repaired finding rejected.
  No bar was weakened. One bar was added (D3). Tests after the repair: 139 + 39 pass. Rehearsal
  on development orbits from empty folders, twice, byte-identical, same seal; 9,788 + 416
  neighbour records equal the stored draws; 1,255 re-check runs, 0 changes.

**The findings that changed the design** (all found by the reviews, not by me).
1. Predictions could be overwritten by a second start of stage 1, and nothing compared them with
   their checksum after the neighbour runs. Now: a seal per set (SHA-256 of three checksum
   lines: predictions, selection, preparation rows of the selected orbits); `--seal` is
   mandatory for every later stage; fixed predictions are never replaced.
2. Bar D2 was not a bar on skill: on the test ladder one fixed radius could meet D1 and D2
   (probability 0.68 to 0.92 under the reviewer's ladder model, against the 0.004 to 0.015 that
   notes/13 had stated). Bar D3 was added (half width of x of P at most 0.80 times the half
   width of log10 rho_50 of the same orbits; exactly 1 for any single radius).
3. A nearest-measured-orbit rule (comparator NN, from the masses alone) predicts about as
   precisely as P on the two catalogue families of D and set C2 in development (leave-one-out
   half width of x, NN against P: 0.081 / 0.122 on roadmap_case1, 0.168 / 0.139 on
   roadmap_case2, 0.537 / 0.187 on the opened family). NN is now written in stage 1 and
   reported with no bar; the sentences of A, D and set C2 carry it.
4. "Met" on set U would show "better than one constant" only; on hier114 a two-number function
   of the period ratio beats P. A power law in X and one radius per band of X are now reported
   for H and U and carried by their sentences.
5. P is fixed by the orbit only to about 3 %: the basis of the reduced normal space comes from
   an SVD null space. Accepted as a limit (protocol 10.8).
6. The raw catalogue files of A, D and set C2 were not pinned. They are on the freeze list now.
7. The sentences of set A did not say that the margin bands next to the change of linear
   stability are absent from the set. They do now.

**Coordinator's decisions on the points the agents left open.** In each case the stricter or
the unchanged option is taken; none was chosen with a test outcome in view, because none exists.
1. Thirteen deciding bars: D2 is kept and D3 added (the conjunction is never weaker than D2).
2. Censored radii: bars unchanged; every sentence carries the count of censored in-scope radii
   and the median x with coded values (limit 10.16).
3. Set U, top-rung condition: unchanged. U may end "uninformative"; the protocol says so
   (10.13). Changing it now would be a choice made with the blind pilot in view.
4. Set U, bar U1 at 0.30 and bar L2 at +0.03: unchanged.
5. Level shift on U: a qualifying clause, not a voiding condition.
6. Second measurement of U: "fewer than 8 of 12 orbits scored makes the set uninformative" stays.
7. Set H: one deciding bar, which rules with no skill meet too; the shuffle comparison is a
   reported reading. The sentence of H says that it tests the size along X only.
8. Basis of the reduced normal space: unchanged (a rule-fixed basis would change every P and
   every draw and need every development check again).
9. The two candidates of set C2 named in files under `data/` (draw positions 435 and 765): kept
   and marked, listed apart if the walk reaches them; the list and its checksum stay.
10. Verdict of set A: `r3_workers.label_direct` is confirmed (decision U5 of entry 17's update:
    the verdict of every test orbit is computed after the freeze). It reads no sealed data: the
    family was opened by opening 1; `RFI_UNSEAL_LOCKBOX` is never set; it is not an opening.
    The stored verdict is carried beside the computed one and every difference is listed.
11. K/m disagreement: the orbit stays in scope as a counted abstention of P (a rule that
    abstains fails).
12. Hashing `results/114_unseen_family/prograde/test_list_records.json` for the manifest is
    accepted: a checksum reads no value.
13. `notes/14_*` and `notes/15_*` stay off the manifest; their SHA-256 are written into the
    logbook entry of the freeze instead.
14. Order: predictions of all six sets, six seals in this logbook, then neighbour runs
    (the stricter form of protocol 8.4).
15. Number of worker processes: to be stated in the protocol as free between 1 and 12 and
    recorded per stage, so that a run with another count than 8 is not a deviation (results
    are fixed by per-neighbour seeds; 1, 3 and 5 workers gave equal bytes in the code review).
    This is a text change before the freeze; the last check below makes it.
16. No update of the owner page before the freeze; the page is updated with the test result.

**Weak points known before the freeze** (from the agents' own reports).
- The guards of a test run (refusal of `--stage all`, `--seal`, `--manifest-sha256`, the check
  that all six sets have fixed predictions, the one-manifest check of `--conclude`) were tested
  as functions on made-up folders only; the path through `main()` with a real manifest was
  never run.
- The repairs themselves were reviewed by nobody but the repair agent.
- The path of set U was run only on hier114 development orbits with small quotas.
- The D3 threshold 0.80 is one more number placed with development outcomes in view
  (development ratio 0.546).
- Set U's bars rest on stand-in families: if U behaves like hier114 the simulated outcome is
  "level only" (0.968) and "met" has probability 0.033; if like Lagrange, "met" 0.961.

**Next.** One last independent check before the freeze (a workflow, started now): (a) the
test-run path through `main()` on development orbits with a scratch manifest; (b) an adversarial
check that every repair is in the code and that protocol text, code and numbers agree; (c) a cold
read of the protocol for freedom left to the coordinator after the freeze. Then fixes if any,
the rehearsal once more, the list stage once more, the manifest, the six seals, the test.

## 2026-12-26, entry 19: the last check before the freeze; THE ROUND-3 FREEZE

**The last check** (run `wf_f46d7596-606`, five agents; reviews `notes/16_prefreeze_testpath.md`,
`notes/16_prefreeze_repairs.md`, `notes/16_prefreeze_coldread.md`; response
`notes/17_prefreeze_response.md`; confirmation `notes/17_prefreeze_confirm.md`).
- Three verifiers that repaired nothing found 70 points: 2 graded blocker, 22 major, 46 minor.
  The two blockers: (1) set U could have been made "uninformative" by leaving out or mistiming
  the stage `second`, and the text did not call that a deviation; (2) an exact tie on the four
  bars "P minus C0 at least ..." was decided by rounding, against the words "at least".
  Among the major points: a neighbour job that ends its worker process lost every unfinished
  job of the stage; a start in which no job finished left a file that stopped every later
  start; the analysis script could be called directly without the freeze check; the pattern
  "catalogue families only" was printed in cases its sentence did not cover; one sentence of
  the protocol (section 6.7, item 4) was false.
- One agent judged all 70 (every runnable one reproduced first; none rejected): 66 repaired,
  2 repaired in part, 2 accepted as limits and written into the protocol. No bar was
  weakened; P, the label, the scope, the lists, seeds, ladders, quotas and thresholds are
  unchanged. Code changed in `r3_lib.py`, `r3_run.py`, `r3_analyse.py` (version 2.2). The freeze
  list grew from 91 to 93 files (two stored files of opening 1 that stage 1 of set A reads).
  Rehearsal on development orbits once more from empty folders
  (`results/110_round3_test/rehearsal_dev_v4`): equal to the stored draws and byte-identical to
  the rehearsal before the fixes in predictions, selections, plans, tables and seals.
- A fifth agent, which repaired nothing, compared the 13 changed files with the copies I took
  at 12:16 GMT, read every changed passage and ran the changed behaviour in a scratch copy:
  no blocker, no major point, 7 minor points; "ready to freeze". The one change that touches a
  deciding statistic (the difference of two shares is now one quotient of whole numbers) moves
  a verdict only at an exact tie.
- The test-run path through the command line was run on development orbits in scratch copies
  of the folder with a scratch manifest, twice (before and after the fixes): every command of
  protocol 8.4 ended with exit code 0, 49 refusals came with their registered messages, and
  8, 10 and 12 worker processes gave equal bytes.

**Coordinator's decisions on the points left open by the last check.**
1. Protocol 8.6 case (a) (a second freeze is allowed if a file on the manifest must change
   before any neighbour of any set is integrated; nothing but the fault is then changed) is
   KEPT. Reason: stage 1 on the six real lists has never been run and cannot be before the
   freeze; a predicted radius alone tells nothing about an outcome. Any use of it is a
   deviation and is reported beside every verdict.
2. Pattern "catalogue families only" needs L, H and U all "not met" (the stricter form): kept.
3. The freeze list has 93 lines (not the 91 of entry 18): accepted.
4. `results/112_round3_stats/passmarks_v3.md` stays as stored (made with version 2.1 of the
   analysis script; with 2.2 two figures move by 0.001).
5. I accept the logbook duties of protocol 8.4: the six seals before any neighbour run; for
   every start of every stage the time, the number of worker processes and how it ended; after
   each job stage the SHA-256 of its record file; the SHA-256 of `orbit_table.csv`.
6. From now to the end of the test nothing is written under `results/` outside
   `results/110_round3_test/`, except registry rows that name no orbit id. No agent works in
   the campaign folder beside the test.
7. After the confirmation I changed four sentences of the protocol by hand: limit 10.21 (it
   now names the confirmation and these four changes); the list of notes in 8.2; a wrong count
   struck from section 11 (minor point 1 of the confirmation); the Appendix B row on the second
   freeze. Nobody reviewed these four changes. Both registered test commands passed afterwards
   (145 and 41, none skipped). The copy before my edits:
   `/private/tmp/claude-501/s/728465154207/scratchpad/PROTOCOL_ROUND3_before_coordinator_edits.md`
   (scratch; the difference is 4 lines).
8. Duty taken from the confirmation's minor point 2: the report says so when a bar statistic
   lies within 1e-9 of its bar.
9. Worker processes for the test: 10 (the machine has 10 performance cores).

**Steps of protocol 8.1, done by me at 15:20 to 15:21 GMT.**
- Tests: 145 passed, 41 passed, none skipped.
- List stage at 15:21:29: set A unchanged (rerun = stored = expected =
  `10db76bfb220966028bfd4faa89eeb5d19126fdd0dacb934edea0670300cc8cb`, 223 entries); set D file
  `7ee11db2...317f72c0`, 0 of 256 candidates named in a result file; set C2 draw unchanged,
  file `bc7e6ff4...88d81a`, 0 of 1,024 named; L 480 candidates, H 1,200, U 600, none dropped.
- First freeze: 35 of 36 files equal; the 36th is `PROTOCOL.md`, as expected.
- `RFI_UNSEAL_LOCKBOX` unset. `results/110_round3_test/test_run/` did not exist.
- The correct count of list-stage runs by the fix agent is three (its note says two).

**THE FREEZE. 2026-12-26, 15:21:44 GMT.** I wrote `ROUND3_FREEZE_MANIFEST.txt` with the command
of protocol 8.3: 93 lines; `shasum -a 256 -c` reports 93 OK; `r3_lib.manifest_state()` holds.

    SHA-256 of ROUND3_FREEZE_MANIFEST.txt:
    d388f8ac7f0cc9db6387a89bd208d27f954ffbad6b743522338d4f98ad9930eb

Lines of the manifest for the main files:

    be5949fa535e42260bf97929b3b79309f58b3bbf050112fdc1afe1e3ca55e15a  PROTOCOL_ROUND3.md
    b4850b10932a556a2bcaa6ed4720745fa6d66414f7e983bda782c63c1403acf9  experiments/110_round3_test/FREEZE_FILES.txt
    fbd543d9918d84358e628dab2b615682d6a13de59f78e6f2d587ca274f8d2da3  experiments/110_round3_test/config_round3.json
    518322228a6a43cd4bc11b8a9d0b48093c4bf35e1516c57fb40c4b51836d3552  experiments/110_round3_test/r3_lib.py
    5a31b12289118c6174fb17a45c39b4c7a5ebfb197edd65fd9edfdceeb9bfb36f  experiments/110_round3_test/r3_run.py
    e100284472e52a751efe41c1e90ba0fe419f35dbb29b38d5c77c2e28faf4f856  experiments/110_round3_test/r3_analyse.py

Review notes, not on the manifest (SHA-256 at the freeze):

    22ceb38fc9fdc0c2d7eb0be1513ffba8788fef2f22e187b110f8a45fb1d6ddca  notes/14_round3_redteam_code.md
    0ad9e379ef26a38f24ed41c5cac104b83945beabcccea4945ed37a781320cfd7  notes/14_round3_redteam_leakage.md
    13fb88c1babba4d0c5ee5ddb6b655f123abf43eaf0c898fe6c331d916c2276e7  notes/14_round3_redteam_statistics.md
    fdf3aaf2f6296bccf9c369c6fb5f745f6b8904f165f3e04676b0f9865ad12d3b  notes/15_round3_review_response.md
    7166c5fb9589f588119f3b9f6fb299764177413a4d519f9d9059942d3c8b8395  notes/16_prefreeze_coldread.md
    5e21d9e39fbc4256f3b570ce0621032a7d23f1643acb05ba88b1fb35639365be  notes/16_prefreeze_repairs.md
    5990a5f5335e6736333061aabc1b149af836625d4ec4b80b3036cd3fb60be145  notes/16_prefreeze_testpath.md
    b3d52de13d709c090f1040dce158b0d09cebf76c9419d207f229226f0884ec6a  notes/17_prefreeze_response.md
    37669932b46a9cecd453bf541d6283c02576c81beefd2a69d5c9f257d3ea3dbe  notes/17_prefreeze_confirm.md

From this moment no file on the manifest changes. Nothing has been computed on a test orbit.
Next: stage 1 (predictions) of all six sets with `--manifest-sha256` and 10 worker processes;
the six seals are written here before any neighbour run.

## 2026-12-26, entry 20: step 1 of the test; THE SIX SEALS, written before any neighbour run

Step 1 of protocol 8.4 (predictions of all six sets), started by me at 15:22:34 GMT with
`notes/18_test_run_commands/step1_predict.sh` (the commands of protocol 8.4 with
`--manifest-sha256 d388f8ac...30eb`), 10 worker processes, each stage started once, each ended
with exit code 0. Console output: `notes/18_test_run_commands/console/predict_<set>.*.log`.
No file `neighbours.jsonl` exists in any folder of `results/110_round3_test/test_run/` at the
time of this entry (15:33 GMT): no neighbour of any test orbit has been integrated.

| Set | Start (GMT) | End | Workers | Exit | Candidates walked | Selected | Seal (SHA-256 of the three checksum lines) |
|---|---|---|---|---|---|---|---|
| A | 15:22:34 | 15:24:07 | 10 | 0 | 223 of 223 | 128 in scope, 80 linearly unstable | `13573e0a570ae723589b8ebae42c04feb02ed9b79b46cffa3f6c3580bf979da5` |
| D | 15:24:07 | 15:28:07 | 10 | 0 | 209 of 256 | 96 in scope, 32 short-horizon | `437ef564a579d43ed4b86716b4524f9b511ea14f3f65530ec72f9bead69099d9` |
| C2 | 15:28:07 | 15:28:51 | 10 | 0 | 222 of 1,024 | 96 in scope | `1cbd735cf0df4e77dfb8b69d062fab5c7574bedf8a253e8cd4858678a247d13e` |
| L | 15:28:51 | 15:29:39 | 10 | 0 | 328 of 480 | 64 in scope, 16 linearly unstable | `f51371313452026bfc251371f717f885a38177927d1706dbf772709cf5c2bfd2` |
| H | 15:29:39 | 15:30:26 | 10 | 0 | 65 of 1,200 | 64 in scope, 1 linearly unstable | `cfc8da49ffc5951b3d782c4e5bbeb85f9b4a360f57882c813e2a67deb8dbfd02` |
| U | 15:30:26 | 15:32:27 | 10 | 0 | 176 of 600 | 64 in scope, 16 linearly unstable | `9110bf70baf2cc9d979170af0a92b7316d6e5dd152d99e3770e0ce668244ec66` |

SHA-256 of `predictions.csv`: A `2a1dd5f2891578e067809d249b319b1ffc1f3db7c7cca59a4c4259c00dec4e8f`;
D `f463e8ef706a6338113f44dd940d351925574b3ae115203464cbda61fe053442`;
C2 `05bca3c12a94f312cedaf92fc590fd0dcbacdcce190bb64951e0daf4e1713d5e`;
L `70a3475809cafa6edece9639a5ed0cf9b730b7eddcf5ace51b303ea95aef6c84`;
H `1efdb8f5f26200fdf01f2f108f9c21915657ac05a731149773add3ea7de4ea8c`;
U `6defd559e0fb3441e1db3728e7ee1e5a2f51b9ee751a790a32c86aba088c151d`.
Each seal equals the SHA-256 of the three checksum lines at the head of the file
`predictions.sha256` that the pipeline wrote (recomputed by me with `head -3 ... | shasum -a 256`
for all six sets; the file also holds two comment lines, so the checksum of the whole file is
another number).

What stage 1 printed, with no outcome in it (counts only; I looked at no predicted radius):
- No preparation or prediction failed, no abstention of P, no infinite P, no disagreement of
  the three calculations of K and m, no verdict of set A that differs from the stored label,
  in any set. Set U: one walked candidate for which every candidate radius abstains (counted,
  out of scope, not measured).
- Set A: 143 linearly stable candidates examined, 15 out of scope (9 short-horizon, 6 other);
  128 in scope (the protocol expected about 138; the limit for "uninformative" is 90).
- Set D: K = 3 for all 128. Set C2: the two candidates named under `data/` (draw positions
  435, 765) were not reached by the walk.
- The cap 1.41 / E_perp binds on 37 of 64 in-scope orbits of L, 4 of 64 of H, and on none of
  A, D, C2 and U. So on set U the primary P equals rho_geo for every orbit.
- Set H: 1 linearly unstable orbit (quota 16, as expected by design). Large-displacement flag:
  32 of 64 in H, 43 of 64 in U (more than a quarter, so the qualifying clause will be printed).

Next: step 2 (neighbour runs, second measurements of D and U, re-check), then step 3 (tables,
analysis) and step 4 (overall conclusion), by `notes/18_test_run_commands/step2to4_run.sh`,
10 worker processes, sets in the order A, D, C2, L, H, U. The script stops when a job stage
ends with jobs in error; I look at the cause before any restart. Its record of every start
(time, workers, exit code, SHA-256 of the record file) is
`notes/18_test_run_commands/runlog.tsv`; I copy it into this logbook when the run ends.

## 2026-12-27, entry 21: steps 2 to 4 of the test ended; the run record; the verdicts of the script (not final before the independent recomputation)

Written 2026-12-27 04:20 GMT by the coordinator, before any recomputation and before any
report. The verdicts below are those printed by the frozen script. Protocol 8.4 step 5: the
conclusion is final only after the independent recomputation; that step has not started.

**How the run went.** `notes/18_test_run_commands/step2to4_run.sh` was started once
(2026-12-26 15:32:56 GMT) and ended by itself with exit code 0 (2026-12-27 04:16:43 GMT). It
was never stopped, resumed or started again. No stage ended with a job in error: every job
stage of every set has exactly one start and one end, `failed` 0, `lost_and_run_again_in_pieces`
0, `retried_errors` 0, `linear_errors` 0, `skipped_done` 0 (read from `stage_starts.jsonl` and
`stages.jsonl` of the six sets). Order of the sets A, D, C2, L, H, U, as planned. 10 worker
processes for every job stage. The stages `tables` and `analyse` were started without the
option `--workers` (the commands of 8.4 step 3 carry none); the pipeline recorded its default 8
for them in `stage_starts.jsonl` and `stages.jsonl`. My file `runlog.tsv` prints `workers=10`
on those lines too: that is the variable of my driver script and not what the pipeline used;
the pipeline's own record (8) is the right one. Neither stage runs a neighbour.
No deviation in the sense of protocol 8.6 was noticed; no file `DEVIATIONS.md` exists.

**Checks made by me at 04:17-04:20 GMT.** `shasum -a 256 -c ROUND3_FREEZE_MANIFEST.txt`: 93 of
93 OK; SHA-256 of the manifest `d388f8ac7f0cc9db6387a89bd208d27f954ffbad6b743522338d4f98ad9930eb`
(as in entry 19). The six seals recomputed from the head of each `predictions.sha256` equal
those of entry 20. No file under `results/` outside `results/110_round3_test/` is newer than
the manifest (`find results -newer ROUND3_FREEZE_MANIFEST.txt -type f -not -path
"results/110_round3_test/*"` prints nothing). `r3_conclusion.json` carries the script checksum
`e100284472e52a751efe41c1e90ba0fe419f35dbb29b38d5c77c2e28faf4f856` (`r3_analyse.py` of the
manifest), one manifest checksum for the six sets, and the six seals of entry 20.

**Every start (copy of `notes/18_test_run_commands/runlog.tsv`; times GMT).**

| set | stage | start | end | workers | exit | jobs | failed | SHA-256 of the file written |
|---|---|---|---|---|---|---|---|---|
| A | neighbours | 26 Dec 15:33:05 | 18:53:22 | 10 | 0 | 59,904 | 0 | `neighbours.jsonl` `265bc42487897481a41aead97b9991da27af840bc3f01c82cbe6d96e7b6a8680` |
| A | recheck | 18:53:22 | 19:29:09 | 10 | 0 | 7,488 | 0 | `recheck_tol.jsonl` `857d7d7309bf3e227339b19d7b2609fd6eddff039b3ac8f490304ba10b34d7fe` |
| D | neighbours | 19:29:09 | 21:03:49 | 10 | 0 | 32,768 | 0 | `neighbours.jsonl` `b74ffb34214ddcb8964a0f600be5dab19af873d0c923633afd8e38506f48505b` |
| D | second | 21:03:49 | 22:49:10 | 10 | 0 | 8,192 | 0 | `neighbours_long.jsonl` `ec44721a79c0a22f34ba5af0274e78b6a538f52dee1047f244e3f682fce5ef95` |
| D | recheck | 22:49:10 | 22:59:56 | 10 | 0 | 4,096 | 0 | `recheck_tol.jsonl` `935a4a731c16c00e7f439ac5474df7cee6f25e432359aa8adcd6d605575995ef` |
| C2 | neighbours | 22:59:57 | 27 Dec 00:13:16 | 10 | 0 | 27,648 | 0 | `neighbours.jsonl` `8517046f1299703f83a106d762a505666dfc4175a6067f76ad3d985d5014257a` |
| C2 | recheck | 00:13:16 | 00:21:19 | 10 | 0 | 3,456 | 0 | `recheck_tol.jsonl` `d07885f637fdbcdefa2ffd2f0dbcaedccdf85f4aaf320dec8bc4a6529c999048` |
| L | neighbours | 00:21:19 | 01:01:35 | 10 | 0 | 43,520 | 0 | `neighbours.jsonl` `f1891a1617420e9dc4182fdc9b6d37e4569c79e491b06139c0b411bc7e8ec276` |
| L | recheck | 01:01:35 | 01:06:14 | 10 | 0 | 5,440 | 0 | `recheck_tol.jsonl` `13ef9f725214a21f66f430199f321da72689887a79431334d6602929ab68badf` |
| H | neighbours | 01:06:14 | 02:00:48 | 10 | 0 | 45,760 | 0 | `neighbours.jsonl` `150d8f7a049fe66937f8aaabb69caad073f96cab3f3d5540488d083415acbe96` |
| H | recheck | 02:00:48 | 02:06:37 | 10 | 0 | 5,720 | 0 | `recheck_tol.jsonl` `800c922dff6592d45f4a7b8c045a39aa13780adba5f1f40d9b9dc36bb079defa` |
| U | neighbours | 02:06:37 | 03:36:05 | 10 | 0 | 64,000 | 0 | `neighbours.jsonl` `10a2039e8a1899d8d982e9034c5d6a412cc6af5be0bef9cf42d7f3972854f497` |
| U | second | 03:36:05 | 04:05:37 | 10 | 0 | 2,880 | 0 | `neighbours_long.jsonl` `16b68cf426dc9bb92dc447c43b69b9fc7b6ac04d663d2af8be2cc7ccecec0a16` |
| U | recheck | 04:05:37 | 04:16:16 | 10 | 0 | 8,000 | 0 | `recheck_tol.jsonl` `bfacecf50a67e08b2523338f46b59c5583c86860c93143ad9b6192cf149cfce2` |

Totals: 273,600 neighbour runs at 2,000 periods, 11,072 runs of the second measurement
(8,000 periods), 34,200 re-check runs; no job failed. Re-check at another tolerance: 0 changes
between "regular" and "not regular" in 34,200 matched neighbours (each set 0).

| set | tables (start, exit) | SHA-256 of `orbit_table.csv` | analyse (start, exit) | line printed |
|---|---|---|---|---|
| A | 04:16:16, 0 | `4e6bd7b7f3163ccc5ef87ebf502746214c39559ecf1330e473afbfb202a748df` | 04:16:19, 0 | set A (design A): verdict of the set: met; orbit-level outcome: met |
| D | 04:16:21, 0 | `d4dd824d62b24b1fffe270bb2f55f8334620aecd155932c1090486cd2791ad8b` | 04:16:24, 0 | set D (design D): verdict of the set: met; horizon hypothesis: closer |
| C2 | 04:16:26, 0 | `80d1ec83de1196cafa1157e6aeceaa3a43e1b2caf230acd3dacbc73845db29fc` | 04:16:28, 0 | set C2 (design C2): verdict of the set: met |
| L | 04:16:30, 0 | `722ac90fdc9953fb9cf3becf785ef09c6a7636b21a1be62e3d23ac8596267d99` | 04:16:32, 0 | set L (design L): verdict of the set: met |
| H | 04:16:34, 0 | `dde3e50057ddc3e6eba47d9f424cc6bb3297116b56de654678afedc7a20cae13` | 04:16:37, 0 | set H (design H): verdict of the set: met |
| U | 04:16:38, 0 | `d5f7ca9c98439aec9107807c3100874b07557e8826f5ce854f6bb0fe3b54af94` | 04:16:41, 0 | set U (design U): verdict of the set: uninformative |

`--conclude` was run once, 04:16:43 GMT, exit 0, after the sixth report existed.
SHA-256 of `r3_conclusion.md` `eb9f6aa8be609d192b70c161631e8997853a5392f36b9b823766cb3481574dab`,
of `r3_conclusion.json` `c4bc0f0afb76c1b16d03482cb12d11246cd8a3c6d1297c363d06325c2ee13547`.
SHA-256 of the six reports (`<set>/analysis/r3_analysis_<set>.md`, then its JSON twin):
A `dadedb7ac1aba88aa1382ebdfd5fc1d507f39e112db229d62576b606d4ef165c`, `67c999c5b9f7b977d6b3035e50a28cb734bac296c6fa08347cac4261f71f97e6`;
D `9702480fee00bbe0f45b600141f2dd47142d187d937b6b262a626a86c6399cff`, `c0edb0f63763ea4d5af87d3a2fe946974434d186e9f0bae03a12d9c4da29662a`;
C2 `f3f8c806099396b2361c6afcdf384ef78cd8f90d52b3b7515fc10ad4eaa9f8e4`, `cd0a927f7692651592ab3b1b476bfb9b43b23607b1d692ed4c5b2de52d8fa205`;
L `3094e34c0d6c7f8a475d2d1d9808f34a55b589b7c1ca6696176e1f1a67e3ce2d`, `9e630c82bd6dabee50a83f12dc43096c97324e320057410ad7fa98cf3f44db8e`;
H `f16edd2906bd97a82daf4173821462e9d21d06e7e556105ce0faca5f24a72305`, `1d2e6c07debf608835ff1a43b1a05f76f2b3fc40227ab0b8b28b21844350c927`;
U `48fa81c97d9db7bb0ec1de82a1356c858fc29655de9d7b25c453cc1b4208e847`, `84040156fc8b31afff534eb7feb645f3e7ec4a6df9a604a6cb68a2f579616458`.

**What the script printed (pattern "seen families only").** A met (A1 +0.160 against +0.10;
A2 0.076 against 0.10); A orbit-level met (0.919 against 0.88); D met (D1 0.055 / 0.15,
D2 0.049 / 0.14, D3 0.555 / 0.80); C2 met (0.142 / 0.20; +0.115 / +0.03); L met (0.048 / 0.20;
+0.115 / +0.03); H met (0.167 / 0.25); **U uninformative**: for 11 of the 64 in-scope orbits
the share at the top rung (0.562) is above 0.1, more than the registered 10 % of the orbits
(protocol 7.6). So the registered test makes no statement about the family that played no
part in building the rule. The report of U prints the two bar statistics all the same, with no
verdict attached: U1 0.184 (bar 0.30), U2 +0.016 (bar +0.03). I record here, before anything
else is computed, that with an informative set those two numbers would have read "level only"
and not "met", and that on set U four secondary candidates (rho_S2, rho_self, rho_cov x 0.637,
rho_geo without the line fraction) were right on more near pairs than P. Nothing of this
paragraph is a verdict; set U stays "uninformative" and will be reported so.

No bar statistic printed above lies within 1e-9 of its bar (nearest: A-orbit on the in-scope
orbits alone 0.874, which carries no bar; D3 0.555 against 0.80; U2 is not a verdict).

**Next.** Step 5: independent recomputation by agents that wrote neither the pipeline nor the
analysis script (seals and manifest; measured radii and bar statistics from `neighbours.jsonl`
with their own code; predicted radii of the earliest 10 in-scope orbits of each set), writing
under `results/110_round3_test/` only. Then the report, the registry rows, and the owner page.

## 2026-12-27, entry 22: step 5, the independent recomputation; coordinator's statements; THE CONCLUSION OF THE ROUND-3 TEST IS FINAL

Written 2026-12-27 05:35 GMT by the coordinator.

**What was run.** Workflow `wf_89c19024-b6b` (script: `notes/workflow_tasks/rf-influence-round3-recompute-wf_89c19024-b6b.js`),
04:21 to 05:30 GMT: four agents that wrote neither the pipeline nor the analysis script, then
one adversarial check of their work. Reports (SHA-256 at 05:30 GMT), all under
`results/110_round3_test/recompute/`:
- `a_seals_audit/REPORT.md` `ffca57445a41344764334ad2b3240ac2ea46278897e69a7572b0685f5d6695ae` (step 5 (a), and an audit of the run record against protocol 8.6);
- `b1_radii_bars/REPORT.md` `df0a62b0d76251860928abc117006bf65d1054d5a352ad99017668322f8fa3d3` and
  `b2_radii_bars/REPORT.md` `fe474968afd8f4e5bd1a777a41563c2b86140d6fe635521770f09440aa79201d` (step 5 (b), twice, each blind to the other);
- `c_predicted_radii/REPORT.md` `1dc166839332db1c5c6b45cbaeddcc482265af7b7ddc9fbc6f08e1a5a04ce90f` (step 5 (c));
- `v_check/REPORT.md` `540c03103c8bb6fab707ca4c9215fa949fa7847f34fc1f4726e152310fa406f4` (the adversarial check, with a third own code).
Their code is under `experiments/119_round3_recompute/<label>/`. Step 5 says the recomputation
"writes its files under `results/110_round3_test/` only"; I placed the code (no output, no orbit
table) under `experiments/`, where the campaign keeps all code. No output lies outside
`results/110_round3_test/`. The check found in one comment of
`experiments/119_round3_recompute/a_seals_audit/s4_order.py` the mass pair of one orbit of set A
(not a full id; the id searches of protocol 6.1 read `results/` only). I leave the file as written.

**Result of step 5.**
- (a) Seals and manifest: the six seals, the three checksums behind each, and the manifest
  checksum agree in every place they are printed with entries 19 and 20 (270 comparisons, 0
  differ). Manifest 93 of 93. The 34 checksums of entry 21 hold. 318,872 records: one per planned
  job, no id twice, none in error. 32 starts and 32 ends in the registered order.
- (b) Measured radii, shares, bars, verdicts: three codes written from the protocol text (b1, b2
  and the checker's own), reading only the raw neighbour records and the sealed predictions,
  give 657 measured radii (largest relative difference from the script 1.6e-15; tolerance 1e-9),
  8,550 shares (0 differ), the 13 bar statistics (largest difference 7.8e-16; tolerance 1e-9),
  the 7 verdicts and the pattern (all equal). Both b agents hashed their first pass before
  opening any table of the script; neither needed a second pass. No bar statistic lies within
  1e-9 of its bar (nearest verdict-carrying: A2, 0.0243 inside its bar).
- (c) Predicted radii of the earliest 10 in-scope orbits of each set: kappa_exact and rho_S2 agree
  to 1.5e-14 (tolerance 1e-5); with the frozen basis function and the pipeline's arithmetic of the
  phase times, rho_geo, E_perp and P agree to 3.6e-15 (tolerance 1e-9) on all 60 orbits.

**Three points that the recomputation raised. None is a deviation in the list of protocol 8.6
(the audit agent, agent c and the checker each say so; I agree); each is stated in the report.**
1. *The 5 % tolerance of step 5 (c) for a recomputation with its own basis was not met.* With an
   own basis of the reduced normal space, 20 of 180 values on 10 of the 60 orbits lie outside 5 %
   (largest +11.1 %). The checker ran agent c's unchanged first-pass code on all 512 in-scope
   orbits: P outside 5 % on 48 (A 1, D 2, C2 0, L 10, H 14, U 21), outside 10 % on 5 (all H),
   largest +41.5 % (one H orbit). Cause, shown by exchanging only the basis function: the 128
   cloud directions are fixed in basis coordinates, and the frozen `normal_basis` returns an SVD
   basis of a four-fold degenerate null space that rounding decides, so another basis is another
   cloud (limit 10.8 says the cloud dependence exceeds 10 % on some orbits; the tolerance of step
   5 was set narrower than that, which was my error in accepting the text). Consequence, which I
   state as a limit of the result and not as a deviation: **the registered P is a number of the
   frozen code, fixed to the last digits only with bit-identical states; the protocol text alone
   fixes it to about 1 % with the frozen basis function and to about 5 to 10 % (one orbit in a
   hundred: more) with another basis.** Exploratory, by the checker, deciding nothing: with the
   other-basis radii of all 512 in-scope orbits no bar value of A, D, C2, L, H moves by more than
   0.016 and every bar keeps its side; the seven verdicts and the pattern are unchanged.
2. *The first pass of (c) with the frozen basis function missed 1e-9 on all 180 values (up to
   0.56 %)* because protocol 3.2 step 1 does not fix the last digits of the phase times; with the
   pipeline's arithmetic (five lines re-typed from the frozen code after the first pass was
   hashed) the agreement is 3.6e-15. The 1e-9 variant is therefore less independent than the
   text of step 5 suggests: it shows that the stored predictions are what the frozen code gives
   from the stored preparation rows, and not more.
3. *Wording of the protocol against the code, no number changed:* section 5.2 says a record
   without a linear excursion raises an error, while the worker stores the linear excursion only
   where conditions 1 to 3 of the label hold (and 7.7 words it that way); no neighbour passes
   conditions 1 to 3 without one. The frozen `regular_radius` writes the interpolation as
   exp(log a + t (log b - log a)) where the text writes a (b/a)^t (difference 1.6e-15).

**Coordinator's statement on the order of entry 20 and the first neighbour run** (asked by the
audit agent and the checker; the files cannot show it because `LOGBOOK.md` keeps only its last
write). The session record of this campaign
(`/Users/bob/.claude/projects/-Users-bob/ddc1ea98-ffb6-4d8d-a226-aed7d0a27d50.jsonl`, time stamps
of my tool calls on 26 December, GMT) shows: 15:32:54.355 one command wrote
`notes/18_test_run_commands/seals.txt` and appended entry 20 with the six seals to `LOGBOOK.md`
(it returned at 15:32:54.528 and printed 0 for the number of `neighbours.jsonl` files);
15:33:02.108 I corrected one sentence of entry 20 (the definition of the seal; no seal changed);
15:33:05.076 I started `step2to4_run.sh`; the pipeline logged the first neighbour start at
15:33:05. **So the six seals stood in `LOGBOOK.md` about ten seconds before the first neighbour
run. No deviation.** Two times in my entry 21 are corrected here: the driver was started at
15:33:05 GMT (not 15:32:56), and entry 21 was written at 04:18 GMT (not 04:20). The anchor rests
on my record and on the copies of the seals that the runs wrote themselves (`seals.txt`, the
console logs of stage 1 and of every job stage, `stages.jsonl`); no checksum protects
`LOGBOOK.md` (limit stated in the protocol).

**One remark of entry 21 withdrawn.** I wrote there that with an informative set the two numbers
of set U "would have read level only". Protocol 7.6 provides no such conditional reading, and the
checker found that it is not even stable: U2 is 8/496 = 0.016 with the registered radii and
15/496 = 0.030 with another basis of the same space. Set U is uninformative, whatever P is, and
the report gives the registered sentence of U and prints its two statistics as the frozen report
does, with no verdict and no "would have".

**What was not recomputed by anyone** (from the checker's list; the report repeats it): no
neighbour was integrated again beyond the registered re-check at another tolerance (34,200 runs,
0 label changes); the linear-stability verdicts of stage 1; K and m by calculations B and C; the
normal form behind the stability angles and the twist; rho_geo, E_perp and P of the 452 in-scope
orbits beyond the registered 60 with the frozen basis; every statistic without a bar and every
interval. The three recomputations of (b) share one text and one kind of author.

**Decision.** Step 5 is done; no difference in a measured radius, a bar statistic or a verdict
exceeds the registered tolerances; no deviation in the sense of 8.6 was found by the audit, by
the checker or by me. **The conclusion of the round-3 test is final as the script printed it:
pattern "seen families only"; A met, A orbit-level met, D met, C2 met, L met, H met, U
uninformative.** Manifest after step 5: 93 of 93 OK (05:30 GMT).

**Next.** Step 6: report, registry rows, owner page. Analyses that the protocol does not name
(set U as development data, the basis dependence of P) are written under the word
"exploratory", under `results/110_round3_test/exploratory/`, and decide nothing.

## 2026-12-27, entry 23: step 6 of the test: report, registry rows, exploratory notes, owner page; round 3 closed

Written 2026-12-27 06:55 GMT by the coordinator. (Correction to entry 22: it was written at
05:31 GMT, not 05:35.)

**What was run.** Workflow `wf_a9c06757-bfc` (script:
`notes/workflow_tasks/rf-influence-round3-report-wf_a9c06757-bfc.js`), about 05:33 to 06:47 GMT, eight
agents: three writers (report; exploratory notes with a figure; registry rows, replication
guide, readme files), three checkers that each read the result independently (every number
against its source; wording and completeness against protocol 7.9, 7.10, 11 and step 6; a cold
read as the owner), one repairer, one builder of the owner page.

**Checks and repair.** The three checkers returned 60 findings: no blocker, 17 major, 43 minor
(several the same point seen by two checkers). The numbers checker found no wrong digit, bar,
interval, checksum, count or time in the report. Majors, all repaired: section 1 did not say
that bar A3 also counts the 80 linearly unstable orbits (0.874 on the in-scope orbits alone);
terms of bar A3 undefined; a plain-terms sentence added to the registered "Meaning" paragraph,
which read as "the rule holds" (deleted: protocol 11 allows that paragraph unchanged or not at
all); the basis dependence of P absent from section 1; the phrase "the five verdicts met" (a
count, and a wrong one); a missing limit (the cap changed the prediction on set L, where its
constant was tuned, and on 4 orbits of H, and on no orbit of A, D, C2, U); the pointer to the
out-of-date section of the replication guide; no statement of who decides on the last round;
in the exploratory notes the words "better / worse" on comparisons that carry no verdict, a
table of conditional readings of set U, one interval described wrongly, and one table whose
counts did not add up (a category of "not regular" had been left out). The repairer reports 33
repairs and 9 points declined with reasons (they are in its answer; among them: tables copied
from the frozen reports keep the frozen words; numbers are copied and not computed).

**Coordinator's decisions on the points left to me.**
1. Appendix B.6 of the report keeps the frozen report of set U word for word, with its column
   "met yes / no" and its cells "would meet / would not meet", under two notes of the report
   that no verdict attaches. A frozen report is shown as it is; my withdrawal in entry 22 was of
   my own sentence, and the report's own text draws no conditional reading.
2. Section 6 of the report: I confirm both readings. (a) "Not supported within this budget"
   (`PROTOCOL.md` section 8) refers to the owner's assumption in the testable form the protocols
   gave it. (b) Under the owner's standing instruction (entry 12) the coordinator may start the
   fourth and last iteration round without a new decision; any opening of sealed data stays the
   owner's decision, as do the literature review, commit and push, and the 3D extension.
3. One sentence of section 6.4 of the report changed by me after the repair (the owner page "was
   rebuilt from this report on 27 December 2026"), then the page was built again and its 43
   checks pass.
4. With part E1 of the exploratory notes the measured orbits of set U have been looked at. All
   six test sets are development data from now on.

**State at 06:55 GMT (SHA-256).**
- `REPORT_round3.md` `f5eab7bd887b4908352dbc6a0d62a522125da1c9126920cd2eaf9383ea7343d3` (the report of the test; replaces `REPORT_round3_status.md`, which
  now carries a line "superseded" at its head and is otherwise unchanged).
- `REPORT.md` `4df295efece9f1f423e37f18bb8e0333a66b37ea6f86e5a0321334463b23030e` (new section "Round 3" at its head, one bridge heading, one marked sentence
  in section 7 item 2; the rest is the text of 25 December).
- `results/110_round3_test/exploratory/README.md` `8d468ced3f450a3de38690d94c41462dbbac2f272a4485b2dea553813c7476f5` (exploratory; decides nothing).
- `results/registry.csv` `b8e99a1cffefa1d42d99c5d32f6c3ed9e4cab545ea237cc5626146c54226c347` (eight rows of 27 December appended; the earlier 37 rows are an
  exact prefix). `REPLICATION.md` `88f530c2936dd98d5caf333b96bde5a17e149a3c53f913391b2de9ba9274bbd8` (new section 9; sections 1 to 8 unchanged).
- Owner page: `experiments/099_report_page/index.html` `badf656cdd8c34323ee09b943c5792cfe0ab0ede22192fc5f6af105f79187153`, 733,930 bytes; the private page
  was updated with it at 06:48:34 GMT (version `1798354114-3b31`; it stays private to the
  owner). The builder no longer loads a remote font (it did before, against its own rule).
- `ROUND3_FREEZE_MANIFEST.txt`: 93 of 93 OK.

**Round 3 is closed.** Result: pattern "seen families only" (entry 22). Budget after it: one
iteration round and two openings of sealed data remain. What the test leaves open, in the
report's words: whether the rule can be carried to a family that played no part in building it;
the horizon; how well the text fixes P. A list of every file of the folder with its checksum is
written after this entry as `FOLDER_MANIFEST_round3.sha256` (it covers this logbook, so its own
checksum cannot stand here; it leaves out `.env/`, `data/raw/`, `data/*/sealed/`, caches and
the two manifest lists themselves; `FOLDER_MANIFEST.sha256` of 25 December is kept as the
record of the close of rounds 1 and 2 and no longer matches the files changed since).

## 2026-12-27, entry 24: ROUND 4 OPENED (the fourth and last iteration round); its aims and its rules

Written 2026-12-27 07:05 GMT by the coordinator. (Written after `FOLDER_MANIFEST_round3.sha256`,
SHA-256 `dfc38fb1cf40be441a980979beea1c9659fefcd332ff4638c1605141f78cf6d8`, 5,441 files, which
fixes the folder as round 3 left it; this logbook has changed since by this entry.)

**Why.** The owner's standing instruction is to iterate until the question is answered or shown
to be out of reach (entry 12). Round 3 ended with the pattern "seen families only": the fitted
rule met its registered bars on fresh orbits of the five families it was built on, and the test
says nothing about a family that played no part in building it. That is the question a
predictor has to answer to be of use to the owner, and it is open. One iteration round is left.
I use it. After it the campaign reports what was found, whatever it is (`PROTOCOL.md` section 8).

**Aims of round 4, in order of weight.**
1. *Transfer.* A registered test of a frozen rule on families that are not a branch or a slice
   of any construction measured so far, built so that the set cannot become uninformative in the
   way set U did (exploratory notes E1, E5), with bars that say whether the rule adds to what the
   known parameters of a family already tell.
2. *A rule that the text fixes.* The round-3 radius P is a number of the frozen code (entry 22,
   point 1). The round-4 primary must be defined without reference to a basis that rounding
   decides, with a stated accuracy, and a second code with its own basis must have met the
   recomputation tolerance on development orbits before the freeze.
3. *The horizon.* The owner asks about "forever"; the campaign has measured 2,000 periods, and
   8,000 on 44 orbits as a secondary reading. Round 4 registers a statistic on how the measured
   radius changes when the horizon grows, so that the report can say what the measurements show
   about longer times and what they cannot.

**Rules of the round.**
- All orbits measured in rounds 1 to 3 (the six test sets of round 3 included) are development
  data. The files on `ROUND3_FREEZE_MANIFEST.txt` stay unchanged as the record of round 3; round 4
  gets its own code folder, its own protocol and its own freeze manifest.
- No sealed subset is opened. Two openings remain and each is the owner's decision; I will say
  in the report what an opening could add.
- Before the round-4 freeze nothing is computed on an orbit of a round-4 test family except what
  a "blind" generation needs (the orbit, its linear quantities, its scope flags; no neighbour, no
  candidate radius), as experiment 114 did for round 3; pilots that integrate neighbours are few,
  listed, and excluded from the test sets.
- The discipline of round 3 is kept: hash-locked protocol and code, seals of the predictions
  before any neighbour run, adversarial review before the freeze, independent recomputation
  after the run, fixed sentences, every agent task kept under `notes/workflow_tasks/`.
- Wording rules of protocol 7.10 stay in force for every text.

**First step.** A design run (workflow): three scouts (which new families can be generated and
would count as not seen; a basis-free definition of the radius and what the 512 development
orbits of round 3 say about the form of the rule; what can be registered about the horizon),
two independent designs from their findings, two adversarial judges. Its product is
`notes/19_round4_design.md`. I decide the design after reading it.

## 2026-12-27, entry 25: the design run of round 4; the coordinator's design decisions

Written 2026-12-27 09:58 GMT by the coordinator.

**What was run.** Workflow `wf_118c97b6-0a1` (script under `notes/workflow_tasks/`), 07:06 to
09:55 GMT, seven agents: three scouts, two designers with opposed stances, two adversarial
judges. Documents under `results/130_round4_design/` (SHA-256 at 09:57 GMT):
`families/REPORT.md` `deb07ade79f27ae14860a1b0473c383df83043f48329e217fb444442b9f5355b`;
`rule/REPORT.md` `f446b5567e9267fb8baf08b0343291163f5fc68bb6b3248d687fde31a20bf010`;
`horizon/REPORT.md` `c5581052517b03a51fb80e56aade9397f32d30cb4eb5bc73847fe393b47f6169`;
`design-transfer-first/DESIGN.md` `e2feb36e0afee7c3e1d037ccb873cdf53810f19101b0a56eeca7a0d15685e0bc`;
`design-best-rule/DESIGN.md` `3e1f59ff99b5bd11e2f5f657096081caa81e59c7e1c0ff7d79c1ccb7e4cbb80d`;
`judge-sceptic/JUDGEMENT.md` `431fa7d2c8570758a8beba8dc4c5d458cf0f588c4770bb7c0838840ad8e0461e`;
`judge-owner/JUDGEMENT.md` `a47b255047bceb4b29353b8e6b8ffb351718b918cb78d11d81a14c7624d9ae8c`.
Code under `experiments/130_round4_design/`.

**What the scouts found (all of it hindsight on development data, or blind probes).**
- *Families.* Five constructions probed blind (orbit, linear quantities, scope flags; no
  neighbour, no candidate radius). Usable: co-orbital horseshoe orbits (14 of 32 draws in scope),
  co-orbital orbits of the quasi-satellite type (19 of 40), planetary-type resonant orbits 2:1,
  3:1, 3:2 (5 of 44). Not usable as "not seen": eccentric hierarchical orbits (they branch off
  the family of set U) and a direct search (its 4 linearly stable finds of 400 draws are all of
  the kind of sets H and U). No construction is free of every link to a measured family; 259
  orbits had a stability quantity computed by the scout and are excluded from every test list.
- *Rule.* A definition that names no basis: each direction of the cloud is the projection of a
  text-fixed 12-vector onto the reduced normal space. Four routes agree to 2.6e-12 on 855
  development orbits; a second code from the words agrees to 4.4e-06 on 130. The round-3 form on
  this cloud ("P3*") is the registered P within noise. On set U the level of rho_geo is carried
  by a resonance line on which the two modes can only exchange amplitude (a "sign-definite"
  line); a revised form PU = min(rho_res, 1.41 / E_perp) leaves such lines out and uses one
  fraction 1/4 for every order. In hindsight PU has a mean share of near pairs right of 0.861
  against 0.831 over seven families; it is lower on the opened family and on roadmap_case1.
- *Horizon.* From the stored records: of 511 in-scope radii, 340 are smaller at 2,000 periods
  than at 1,000, 163 equal, 8 larger (median -0.011 dex). A new development run of 16 orbits to
  32,000 periods: 13 radii smaller than at 2,000, 3 equal, none larger; median -0.017 dex,
  largest -0.100; 124 of 125 lost neighbours are lost because the chaos indicator crossed its
  threshold. Whether the losses shrink with the horizon is not decided by 16 orbits.

**Decisions (the judges' open points; I take every "must change" of both judges unless said
otherwise).**
1. *Stance:* the round goes to transfer. Frame of design "transfer first", with the named
   elements of design "best rule" that both judges ask for.
2. *Two registered forms, treated alike.* Form R = the round-3 form on the text-fixed cloud
   (min(rho_geo, 1.41 / E_perp), every constant of round 3). Form V = the revised form PU. Each
   is sealed, read against the same bars and gets its own verdict word; there is one fixed
   sentence for each of the four combinations and one fixed statement that two forms double the
   chance of a word by sampling alone. No sentence calls the same data transfer under one name
   and not under the other. Form R is printed first, because it is the only form fixed before
   set U was measured (the sceptical judge's advice; the other judge advised V). Which form the
   campaign names as its rule at the end is fixed now: if exactly one form reaches the mark for
   transfer, that form; if both, form V (it also repairs the development misfit on set U and has
   a stated reason); if neither, none.
3. *Sets.* N1 horseshoe and N2 quasi-satellite type (hierarchical members measured, reported
   apart, in no verdict; the criterion reads the orbit alone and is fixed before the pilot) are
   the two sets "not seen". N3 (resonant) is run as a full set under the status "extrapolation
   within the construction of set U" and is in no pattern sentence about families that played no
   part. Control K: 32 elliptic Lagrange orbits, read for both forms. Control U4: 32 fresh
   orbits of the prograde family with bar C (form V against form R, at least +0.03); it is the
   first thing cut if time runs short.
4. *Bars:* T1 (size, censored radii as bounds), T2 (order; second form by the ratio of half
   widths for a set whose radii span fewer than 0.5 decades, if the simulation supports it), T3
   (the rule against a fit of the family's own parameters made without the scored orbit; words
   ahead, level, behind), W (linearly unstable orbits). No bar on a residual correlation. No
   condition on any share curve or share of censored radii voids a set. A level stops below an
   undecided bar and names it. Stratum "the cap is the smaller radius" with its clause.
5. *Tolerance:* a bar is decided only if it keeps its side over five evaluations (sealed code,
   sealed second code, all radii times 0.99 and times 1.01, second cloud). The second code is
   written from the text by an agent that has read neither the library nor the scout's second
   code, is run with its own directions on all 855 development orbits and on stand-in orbits
   with light masses before the freeze, and predicts every selected orbit under the seal before
   any neighbour run. One orbit beyond the text tolerance is a flag; more than 5 % of a set is a
   deviation. The tolerance is fixed after that run.
6. *The label is not changed.* Label v2 as frozen, for every set. For the horseshoe family the
   pilot includes an agreement test between the excursion sampled per period and per
   revolution; if they disagree on more than 2 % of the pilot neighbours the set N1 is not run,
   and that is said. No family is admitted or removed by where its pilot radii lie.
7. *Pre-pilot lock.* One file with the rule text and library checksum, regions, generator
   checksums, every bar and value, the T3 opponents, the ladder rule, the gate criteria, the
   order of cuts and the fixed sentences is written and its SHA-256 entered here before the
   first pilot neighbour run. The freeze manifest lists every later difference with its reason.
8. *Allowed before the freeze and logged as such:* counting the in-scope candidates of every
   test list to size the lists (the selection is then not blind in its length; the protocol says
   so); running the prediction code on pilot orbits with every radius discarded inside the
   worker, keeping only "ran / raised an error" and CPU time (precedent: experiment 114).
9. *Horizon part:* 24 orbits each of N2 and N3 to 32,000 periods, 8 of N1 to 8,000; statistics
   H1 to H4 of the scout with conditions per family; the H1 sentence carries the share of orbits
   that changed by more than 0.10 dex and the statement that the label becomes stricter with the
   horizon. No registered sentence extrapolates to unlimited time; an extrapolation under
   assumed laws may stand in an appendix headed as such.
10. *Order of cuts if the machine time overruns* (reads cost and time only): the horizon list of
   N1; control U4; horizon lists to 16 orbits each; quota of N1 from 64 to 48; quota of N3 from
   64 to 48. Wall time is stated at the measured 8.4 CPU hours per wall hour. There is no outside
   deadline; my target for the freeze is the morning of 28 December GMT, and I will not freeze
   before the pre-freeze check says "ready".
11. *Audit:* before the freeze an agent that wrote nothing lists everything seen of each test
   family and every difference between the pre-pilot lock and the manifest.
12. *The report's first page* will name what the rule is silent on (linearly stable orbits out
   of scope, with their count per family; systems without one dominant mass) and what an opening
   of sealed data could add. No opening is planned.

**Next.** Build run 1: the merged design `notes/19_round4_design.md`; the final generators and
candidate lists (records only); the final rule library with its text; then the pre-pilot lock.

## 2026-12-27, entry 26: build run 1 of round 4; the first pre-pilot lock is NOT accepted; the coordinator's decisions on its open points

Written 12:22 GMT, before any pilot neighbour run. No neighbour has been integrated and no
candidate radius computed on any orbit of a test family.

**Run.** Workflow `wf_294c6a31-055` (script copied to `notes/workflow_tasks/`), four agents,
about 10:00 to 12:19 GMT: `merged-design` (`notes/19_round4_design.md`), `generators`
(`experiments/131_round4_families/`, `results/131_round4_families/`), `rule-library`
(`experiments/132_round4_rule/` with `RULE_TEXT_ROUND4.md` and `r4_rule.py`,
`results/132_round4_rule/`), then `prepilot-lock`.

**What the lock agent returned.** `PREPILOT_LOCK_ROUND4.md`, SHA-256
`ab066f1450bdf44e916d5170ba2f0cd436b90ab2ae902004a4e889472bfd6fe3`, with
`PREPILOT_LOCK_ROUND4.sha256` (77 files), SHA-256
`9e5fbfaf6da57ae7ea641395bf303df741c27dc3c31383f22098c14adc70d5de`; the design as corrected by
the lock agent `cbd9f099dba0f4aee5625c1a3f0b1f58c7bf097b69ac46b14502f64cafc0ec7e`. Its verdict:
**not ready for pilots**, because one open point changes which orbits are pilot and test orbits
of N1. **This lock is not the registered lock.** It will be rebuilt after the decisions below;
the checksum of the rebuilt lock will be entered here before the first pilot neighbour run.

**What build run 1 found (counts from stored labels and scope flags only).**

- Lists: N1 320 candidates (267 built, 165 closed, 114 in scope, 19 linearly unstable);
  N2 400 (320 closed, 184 in scope of which 22 hierarchical, 22 linearly unstable, all of them
  hierarchical); N3 1,500 (1,135 closed, 327 in scope, 703 linearly unstable); K 300 (55 in
  scope); U4 200 (182 in scope). All eight lists rebuild byte for byte; 65 tests pass.
- N1 is a selection by numerical closure: 102 of 267 built candidates miss the 1e-12 bound
  (60 of 100 with c below 0.30, 13 of 85 with c above 0.45).
- The rule library reproduces both forms on the 855 development orbits; 21 checks pass. On 12
  light-mass Lagrange stand-ins the cap 1.41 / E_perp is 20 to 40 times below both base radii,
  so forms R and V may be one number on N1.
- The selection of test orbits is blind neither in its length nor in its membership: label rows
  are stored per candidate (`results/131_round4_families/SELECTION_NOT_BLIND.md`).

**Decisions (each taken before any pilot neighbour run, on no measured radius).**

1. *Closure (lock point 1, PL-1).* The designs are followed: a record is used if it closes to
   1e-12 **after the frozen preparation**. The lists as built dropped a record on the generated
   closure, which is a selection the designs did not register and which falls unevenly on small
   c and long periods. No list file changes; the block "not closed" of each list file goes
   through the same blind chain; labels, counts, walks and the pilot selection are formed again.
   No polishing step is added and the bound is not made relative to the period, since either
   would change the generator. What remains of the selection by closure is stated as a limit of
   set N1.
2. *Rule text against library (point 3).* The text governs. The two places of `r4_rule.py` read
   `orb["relative_rotation"]` without a default, so a missing entry makes both forms abstain as
   case 1 of section 4.2 says. It must be shown that no prediction on the 855 development
   orbits and the stand-ins changes.
3. *Bar W on N2 (point 2).* Accepted as the lock agent corrected it: hierarchical members are
   in no verdict (entry 25, decision 3), so W is "not testable" on N2, known now, with its own
   fixed sentence. The linearly unstable orbits are measured and printed apart.
4. *Gate criterion (d) (point 5).* Replaced. Label v2 as frozen calls a neighbour regular only
   with a relative energy error of at most 1e-9; a gate limit of 1e-10 is not part of the label
   and could remove N1 for a reason the registered measure does not share. New criterion (d):
   the gate fails when 1 % or more of the 768 gate neighbours (8 or more) miss the label's
   energy condition while meeting every other condition of "regular". The largest energy error
   of a neighbour labelled regular is printed and decides nothing. No horseshoe neighbour has
   been run, so this is not a reaction to an outcome.
5. *Decisions of the merged design that entry 25 did not cover (point 4).* Accepted: the mark
   for transfer admits one set when the other was not run or is uninformative for a reason no
   form can influence, and the sentence then carries "on one family only" (MD-1); level shifts
   move no rung (MD-5); the ceiling of 200 CPU hours (MD-6); the sealed second-code prediction
   follows the text with seed 1 (MD-7). The thresholds of the simulation rules (MD-9) are read
   by an agent in the role of a statistician **before** the lock is rebuilt. A finding that is
   an error of arithmetic, a contradiction or an undefined case is repaired in the lock with
   the reading that makes a claim harder; a finding that would change a bar value or a set
   comes back to me and is not applied by the lock agent.
6. *Pilot code (point 6).* The pilot copy of the worker (label B, sampled n = 16 x ceil(R)
   times per period), the gate script, the pilot runner, the ladder script and the cost
   projection are built **before** the lock and tested on development orbits only; their
   checksums go into the lock. They are not run on any orbit of a test family before the
   lock's checksum stands here.
7. *The cap on N1 (point 10).* The protocol states beside the stratum that forms R and V are
   expected to be one number on most of N1, and that T1 there tests the constant 1.41 at
   masses far below those it was set on. No bar changes.
8. *N2 hierarchy rule (point 7).* The registered division is the geometric rule as
   implemented; the report shows the division by turning number beside it, with no verdict.
9. *Seal (point 8).* The seal of round 4 covers every input of the prediction: the preparation
   row with `twist.omega`, `twist.sigma`, `twist.tau`, `twist.action_unit`, K and m.
10. *Weakly linearly unstable orbits (point 9).* Bar W stays at 0.10 with every linearly
   unstable orbit counted. A lower limit on the multiplier would be a new constant chosen after
   the multipliers of the lists were seen. The statistician agent gives the development figure
   from the linearly unstable orbits of round 3 by strength of the multiplier; the protocol
   prints it and says what W can and cannot show.
11. *Stand-in draws of experiment 132* are put on the formal exclusion list of experiment 131
   (none coincides with a candidate; nearest 0.020 in the unit box).
12. *Order of cuts.* The ordered list of entry 25, decision 10, governs; "U4 is the first thing
   cut" in decision 3 is read as "the first set cut".
13. *The lock agent's other clarifications* (PL-2, PL-3, PL-5 to PL-13: exclusions by masses,
   blindness statement, the pilot walk order and edge draws, whole-number gate limits, the
   ladder rule in seven steps, the cost formula, the T1 rule over five evaluations, the K and C
   sentences, the continuity figures, the second cloud without a value) are accepted.
14. *Changes after the lock.* The independent second code starts now, in a run of its own, and
   may end after the lock. After the lock the rule text may be changed only (a) by a
   clarification under which `r4_rule.py` is unchanged and its predictions on the 855
   development orbits and the stand-ins are unchanged, or (b) by a repair of the library where
   it departs from the text as locked; each is listed in the freeze manifest with its reason.

**Next.** Two runs side by side. Build run 1b: the closure rework, the library repair, the
pilot code, the statistician's reading, then the rebuilt lock and an adversarial check of it.
Second-code run: an agent that reads neither the library nor the scout's second code writes a
code from `RULE_TEXT_ROUND4.md` alone and predicts the 855 development orbits and the stand-ins;
a second agent compares and fixes the tolerances by the rule of the design.

## 2026-12-27, entry 27: build run 1b and the second-code run; two rebuilt locks NOT registered; decisions on the four statistical findings

Written 15:26 GMT, before any pilot neighbour run. No neighbour has been integrated and no candidate
or predicted radius computed on any orbit of a test family.

**Runs.** `wf_a6c9ea45-468` (build run 1b, seven agents, 12:25 to 15:25 GMT) and
`wf_7885dd31-cda` (second code, five agents, 12:25 to 15:22 GMT); scripts in
`notes/workflow_tasks/`.

**Build run 1b, what was done.**

- *Closure (entry 26, decision 1).* All 155 records above the bound in the eight lists went
  through the frozen preparation; it closed 53; 102 stay "not closed" with no label. N1 test
  list: 204 used (165 + 39), 146 in scope, 63 of 267 built candidates still not closed. No list
  file changed. Membership changed on no measured radius: 11 of 64 deciding and 1 of 8 linearly
  unstable orbits of N1, 1 of 64 in N2 and in N3, 3 of 16 in-scope N1 pilot orbits. The two gate
  orbits are unchanged (`r4n1-E000`, `r4n1-P001`). 99 tests pass.
- *Library (decision 2).* `r4_rule.py` reads the rotation without a default (SHA-256
  `8ea50edb...` to `52fc9363a9b28b1fb09b9caf454e3c99a16af40be70256bd165c4eea74f0b7b6`); stored
  tables on the 855 development orbits and the stand-ins are unchanged.
- *Pilot code (decision 6).* `experiments/133_round4_pilot/`. Label B comes from a second run
  of the same neighbour; the worker checks that the second run equals the frozen record exactly.
  Rehearsal on 5 development orbits (1,920 main runs, 480 re-check runs): the pilot path equals
  the frozen worker on 240 of 240 records; label B at n = 16 equals label A on 1,152 of 1,152;
  labels A and B differ on 0 of 1,920 development neighbours. Nothing was run on a horseshoe
  orbit; cost and behaviour there are unknown.
- *Statistician (decisions 5, 10).* 21 findings: 11 mechanical (applied in the lock), 6 stated
  limits, 4 for me (below). Development figure for bar W on 446 linearly unstable orbits of
  rounds 1 to 3: none of the 286 with a largest multiplier modulus of 1.1 or more had a rung with
  at least half of the neighbours regular (0 of 2,981 pairs); 29 of the 144 from 1.01 to 1.1 had
  one (share of pairs 0.044); 5 of the 16 below 1.01 (0.080). None of them is a horseshoe or a
  resonant orbit, so this gives no chance for N1 or N3.
- *Locks.* The lock agent's file (SHA-256 `a63a6adf...`) and the repaired file after the
  adversarial check (`d9516a625e6466ca00899de5b617257274c93837d1d23e126d470110b4057ff4`,
  127 files covered, 26 of 26 consistency checks) are **not registered**: the check found one
  blocker (the four findings below were undecided), two major and twelve minor points; all
  fifteen were handled in the repair, and the repaired lock holds the four "as written". I
  decide two of the four otherwise, so the lock is rebuilt once more.

**Second-code run, what it showed.** An agent that read only `RULE_TEXT_ROUND4.md` and the
exported input rows wrote `experiments/136_round4_second_code/code/r4second.py`. Its tables were
stored with checksums before any comparison. With the text's directions it agrees with the
library on all 855 development orbits and 24 stand-ins: largest relative difference 3.5e-06 for
a form, 6.9e-06 for any quantity of the cloud (orbit A#025); every flag, carrier line and Krein
sign equal on 879 of 879. With its own directions: median 0.064 %, largest 1.101 % (H#039, an
orbit both codes flag ill-conditioned; two clouds of the text's own generator differ by up to
1.25 % there). Limits: both codes use the same Taylor integrator package; another integrator was
tried on 12 orbits only (1.2e-06). The comparison found places where the text is silent (eight
clarifying sentences proposed, none changes a library value) and where the library departs from
the text on inputs that are not numbers (no prepared row can hold them).

**Decisions (before any pilot neighbour run, on no measured radius of a test family).**

1. *ST-C1, the band of T3.* The statistician's harder reading is adopted. Case (c) alone has
   less than half the scatter of a real difference between form and opponent: on round-3 sets L
   and U a form with no true advantage read "ahead" at the band 0.03 in 0.11 to 0.24 of random
   sign draws. The band rule gets a second null: (d) for each registered form, the difference to
   the opponent with the sign of every orbit's difference drawn at random. The band of a set is
   the smallest of 0.03, 0.04, 0.05, 0.06, 0.08 at which every null reads "level" in at least
   16,000 of 20,000 samples on both stand-in families; if there is none, the words "ahead" and
   "behind" are withdrawn for that set. Stand-in families, opponents, draws and generator are
   those the repair fixed (PL-40: round-3 sets L and U, rule Q with 10 coefficients and rule N,
   the worked-case draws, `default_rng([20270104, 73, f, q])`); both of its choices are
   accepted. Known when this was decided: the worked case suggests a band of 0.05 or 0.06.
2. *ST-C2, the second form of T2.* **Not registered in round 4.** This revises entry 25,
   decision 4, which registered it "if the simulation supports it". Reasons: the rule that was
   to decide its registration can be read to give either answer; under the harder reading the
   worked case gives "not registered"; and a bar whose existence is settled after pilots have
   shown how far the radii of a family spread is a weakness. No simulation and no later decision
   registers it. A set whose measured radii spread over less than 0.5 decades reads "order could
   not be tested" and cannot reach the mark for transfer. If both not-seen sets are narrow, the
   round answers the question of size only; that is accepted.
3. *ST-C3.* Falls away with decision 2.
4. *ST-C4, the orbits of H1.* The statistician's proposal is adopted: an orbit whose radius at
   8,000 or 32,000 periods lies below its lowest planned rung enters H1 with
   log10(lowest planned rung / radius at 2,000 periods), an upper bound of its change, counted
   as "smaller"; one above its top planned rung enters with the corresponding lower bound,
   counted as "larger"; both are scored orbits and the sentence gives their number. A loss can
   then not leave the statistic by being large.
5. *Starts of a pilot entry point (PL-41).* At most three starts that end with the program's own
   exit code. A start ended from outside (signal, machine failure) is logged with its cause and
   not counted; at most three of those. The runs are fixed by their seeds, so a new start can
   fill a missing record and cannot change an existing one. `p4_gate.py` is run once per part.
6. *PL-32 is accepted:* the sentence on two forms reads "at most to twice the chance of one
   form, and not at all where the two forms give the same radius".
7. *Rule amendment 1, made BEFORE the lock is rebuilt* (so that no rule file changes while
   pilots run): the eight clarifying sentences of the comparison go into `RULE_TEXT_ROUND4.md`;
   the library is repaired where it departs from the text on inputs that are not numbers and
   where it supplies a default for an input; new version string `r4_rule 1.1`. It must be shown
   that every stored value on the 855 development orbits and the 24 stand-ins is unchanged. The
   second code is then brought to the amended text by an agent that reads the text alone, and
   the comparison is made again.
8. *Tolerances.* T_text = 1e-4 (the default; largest measured 6.9e-06). T_own = 1.11 % (the
   largest measured difference, 1.101 %, rounded up to the next 0.01 %), set by one
   ill-conditioned orbit; evaluations 3 and 4 use the factors 1 - T_own and 1 + T_own. Both are
   read again after amendment 1 by the same rule.
9. *Not wanted:* the reading of pilot neighbours at 8,000 periods (not built; no rule needs
   it). *Wanted, deciding nothing:* the protocol prints the development chance of bar W for the
   mix of multipliers that each walk takes (stored labels only).
10. *Procedures no code enforces* (they bind me): `shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256`
   from the campaign folder immediately before each start of a pilot entry point, output kept;
   `--stage prep` first, and the stage main only if every selected orbit has a usable
   preparation with the verdict of its group; no entry point started after the gate script or
   the ladder script was run; covered files of experiments 131 and 133 do not change after the
   checksum is entered.

**Next.** Build run 1c: rule amendment 1; the lock rebuilt with decisions 1 to 10 and checked
again; the second code brought to the amended text and compared again. In parallel, the test
pipeline is built (it reads no pilot outcome). The checksum of the lock is entered in the next
entry, and only then is the gate started.

## 2026-12-27, entry 28: build run 1c; the lock of 17:55 GMT is not registered for one reason (the cost ceiling); last decisions before the lock; the owner page updated with an interim status

Written 18:04 GMT, before any pilot neighbour run. No neighbour has been integrated and no candidate
or predicted radius computed on any orbit of a test family. From this entry on, the checksum of a
lock file that is not registered is written with its first 12 digits only (the pilot runner's
guard accepts any lock file whose full checksum stands in this logbook; before each start I
compare the lock's SHA-256 with the registered one).

**Run.** `wf_e7e7c5bf-c56` (build run 1c, six agents, about 15:30 to 18:03 GMT).

- *Rule amendment 1* (entry 27, decision 7), made before the lock: 31 marked places in
  `RULE_TEXT_ROUND4.md` (27 additions, 4 replacements, a section "Amendment 1" that lists each
  with its reason); library `r4_rule 1.1`: no step and no constant changed; no text and no
  truth value is read as a number; no default for K or m; cases 1 to 3 as the text says. Shown:
  0 of 89,775 cells differ from the stored table on the 855 development orbits, 0 of 3,384 on the
  24 stand-ins; 30 tests pass.
- *Second code brought to the amended text* (`r4second 1.2`, by an agent that read the text
  alone) and *compared again* (`results/136_round4_second_code/compare/REPORT_round3.md`):
  both codes give a radius on 879 of 879 orbits; largest difference with the text's directions
  3.5e-06 (A#025); every status, case, flag and carrier equal on 879 of 879; own directions:
  largest 1.1009 % (H#039). On 144 altered or made-up rows the two codes give the same status
  and case on 140. The 4 that differ are of one kind: a row whose stored rotation was replaced
  by 0, so that its stored angles are not eigenvalue angles of its record; rounding then
  decides between "prediction failed" (case 6) and "abstain" (case 4), in either code.
- *Lock.* The build of 16:55 GMT (`bdddcf43892b`) was checked by an agent that wrote nothing:
  no blocker, two major findings (no rule for a gate whose runs do not end; the cost plan by the
  registered formula is 192.5 to 196.2 CPU hours against the ceiling of 200, not "about 166"),
  eight minor ones. All ten were handled in the build of 17:55 GMT (`b31e42afcedd`, 134 files
  covered, 28 of 28 consistency checks, tests of experiments 131, 132, 133: 99, 30, 34 pass).
  That build is ready by its agent's report; I do not register it because of decision 1 below.

**Decisions (before any pilot neighbour run; no pilot cost has been measured).**

1. *Cost ceiling.* 240 CPU hours in place of 200. Entry 26, decision 5, accepted 200 as "the
   plan plus 20 %" on the figure of about 166 CPU hours; by the registered formula the plan is
   192.5 to 196.2, so 200 left 2 to 4 % and a horseshoe run 5 % dearer than estimated would have
   cut part of the test (10 % dearer: control U4 and with it bar C). 240 is 1.2 x 196.2, rounded
   up to the next 10. The formula, the long-run factors and the order of cuts stay. There is no
   outside deadline; the cost is wall time only (about 29 hours at the ceiling).
2. *Starts.* A start with `--stage prep` integrates no neighbour and is not a counted start.
   Otherwise entry 27, decision 5, stands.
3. *Readings of the lock agents, accepted as rules:* a part of the gate whose runs do not end
   within the registered starts is not met, and its result file is written by hand with five
   fixed entries and its SHA-256 entered here before the next start; a pilot of N2 or N3 whose
   main stage has not ended gives the pilot ladder of 24 rungs as the test ladder; a selected
   pilot orbit without a usable preparation is logged and the stage main is started without it
   (for N1 one such in-scope orbit keeps the set out, since its 384 neighbours count as
   differing); no T3 word at all for a set whose words are withdrawn; the three print forms of
   the H1 median with bounds; a T_text above 1e-4 would be rounded up to the next 1e-5.
4. *Case 6 against case 4.* The rule text is not changed. Recorded as a limit: on a row whose
   stored angles are not eigenvalue angles of its record (miss above 1e-4), rounding decides
   between "prediction failed" and "abstain, case 4". The largest miss on the 879 orbits is
   7.0e-07. In the test the library's status decides how an orbit is treated; an orbit on which
   library and second code differ in status is flagged and listed.
5. *Tolerances, read again after amendment 1:* T_text = 1e-4, T_own = 1.11 %; both as before.

**Owner page.** On the owner's request the page was updated at 18:00 GMT with an interim status
of round 4 placed first (`REPORT_round4_status.md`, SHA-256
`19fc52c41435fcf540985ef72fe7c2794c09271537e0f5759c59fc4a862c2bb2`; `index.html`
`1a5903a8e08af935f15901e245558d37936b4eec8cb0eb61dec77fe24bd86b3a`, 745,219 bytes; artifact
version `1798394428-edee`, private). Written and checked by workflow `wf_22de6b13-64d` (writer,
two checkers, repair). It states that nothing has been measured on a round-4 test family.

**Next.** One narrow rebuild of the lock with decisions 1 to 5 and a check of exactly what
changed; then the registering entry; then the gate.

## 2026-12-27, entry 29: THE PRE-PILOT LOCK OF ROUND 4 IS REGISTERED; build run 1d and its check; the coordinator's last points before the pilots

Written 19:29 GMT, before any pilot neighbour run. No neighbour has been integrated and no candidate
or predicted radius computed on any orbit of a test family; `results/133_round4_pilot/pilot/`
does not exist.

**Registered.** The pre-pilot lock of round 4 is the file `PREPILOT_LOCK_ROUND4.md` built at
18:59 GMT (287,854 bytes, 1,069 lines, 136 files covered by `PREPILOT_LOCK_ROUND4.sha256`).
Its SHA-256 is

    dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5

This is the only checksum of a lock that stands in this logbook as registered. The checksum list
`PREPILOT_LOCK_ROUND4.sha256` has SHA-256
`3d83c96bccc58ed83c59fa2287bf910ff6334d7743163b7e2ae7959c7c32a9b8`; the design
`notes/19_round4_design.md` has `f78adb34e44b2ec545f44edd749ca7a79467bd78cf600d355da40d6ed7017d63`.
Checked by me at 19:28:52 GMT: `shasum -a 256` of the three files gives these values, and
`shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256` from the campaign folder gives 136 of 136 OK.

Files that were built earlier and are NOT registered, by their first 12 digits: `ab066f1450bd`
(entry 26), `a63a6adffb5b` and `d9516a625e64` (entry 27), `bdddcf43892b` and `b31e42afcedd`
(entry 28), and the working builds `8932a0cab3ca`, `39bd027399f2`, `1bd9b038da11`,
`26f47863b286`. Entries 26 and 27 hold two of these in full; the file on disk is none of them,
and before each start I compare the SHA-256 of the lock on disk with the registered one.

**Run.** `wf_30775d4b-09e` (build run 1d, two agents, 18:05 to 19:28 GMT).

- *lock-g* applied the five decisions of entry 28 and nothing else (pass g of
  `experiments/135_round4_lock/`: 32 edits of the design, 72 of the template). Lines out / in:
  lock 76 / 97, design 23 / 37, `p4_cost.py` 4 / 11, `test_p4_pilot.py` 4 / 8, README of
  experiment 133 1 / 4, its `SHA256.txt` 3 / 3; the other eleven files of experiment 133 are
  byte-identical. Its checks on the registered build: 136 of 136; `consistency_checks.py` exit 0
  with 29 of 29 lines ok (new part F9 for this pass); tests 99 (131), 30 (132), 34 (133) pass;
  the pilot guard refuses with the logbook as it was and accepts with a copy that holds the
  checksum.
- *lock-g-check* (independent, edited nothing): its own diff agrees with those counts; it read
  every changed sentence of 61 lock hunks and 22 design hunks; every cost figure the lock prints
  was formed again with `p4_cost.project` and agrees (plan 192.48 and 196.18 CPU hours; the
  ceiling of 240 is 24.7 % and 22.3 % above; cuts 1 to 5 from 10.750, 13.106, 13.831, 15.935,
  20.488 CPU seconds per run of N1); `build_lock.py --dry` gives lock and list byte for byte;
  29 of 29 consistency lines; 34 tests of 133; guard refuses; blind rule holds (of 1,689 files
  written in 190 minutes none names a round-4 orbit id with a neighbour, share or radius field).
  **No blocker, no major point, seven minor points**, none of which changes a rule.
  Not checked by it: the files of experiment 135 line by line, the tests of 131 and 132 (run by
  lock-g), `indep_check.py`, the second code, the simulation results, the pipeline against the
  lock, the unchanged text of the lock.

**The coordinator's points, made with the registration.**

1. *Where the ceiling stands.* The ceiling of 240 CPU hours is the constant `CEILING_CPU_HOURS` of
   `p4_cost.py`. The entry `ceiling_cpu_hours` of `p4_lib.COST` still reads 200.0 and is read by
   no pilot or test code (only by the check script of experiment 135, which asserts it). Accepted
   as built; `p4_lib.py` keeps the checksum of the rehearsal. The test pipeline reads 240 from its
   own config.
2. *Correction of a figure of entry 28, decision 1.* "10 % dearer: control U4 and with it bar C"
   is not what the registered formula gives. Under the ceiling of 200, with N1 at 7.2 CPU seconds
   per run, cut 1 would have applied from 4.3 % above the estimate, and cut 2 (control U4, bar C)
   from 12 % when the runs of all three families are dearer by one factor, or from 27 % for N1
   alone. The decision stands with these figures: 200 left 2 to 4 % above the plan, and a
   horseshoe run 4.3 % dearer than estimated would have cut part of the test.
3. *A start with `--stage prep` that is ended from outside* is logged with its cause and is one of
   the at most three starts of its entry point that may be ended from outside. Accepted as the
   lock words it (section 8.3; 14.3, reading 3).
4. *The bullet "Case 6 against case 4"* holds three sentences beyond the words of entry 28,
   decision 4 (a restatement of two unchanged bullets; "the flag changes no statistic"; "whether a
   row of a test family has a miss above 1e-4 is not known; no such row was looked at"). Accepted.
5. *Readings that entry 28 did not name* stay as readings fixed with the file (lock 14.3 says
   which is which).
6. *Statements of state in the lock that were out of date when it was built;* none states a rule.
   (a) The second code is at `r4second 1.2` and was compared again after amendment 1 (entry 28);
   it and its comparison are fixed by the freeze manifest, not by this lock. The comparison report
   (`results/136_round4_second_code/compare/REPORT_round3.md`) carries the verdict
   "agreement_reached: false" because of the 4 of 144 altered or made-up rows of entry 28,
   decision 4, and it also names 5 of 19 exploratory rows (scales multiplied by powers of ten
   beyond the range of double precision) on which the status differs. Protocol and freeze manifest
   will name both beside the recorded limit. (b) Simulations S1 to S8 were run by the pipeline run
   `wf_9f7a8d47-a8a` between 17:57 and 18:29 GMT, on development data only and before this
   registration; they are under adversarial review and are not read here. Lock sections 11 and 15
   still say "to be done". The band rule of T3 is fixed by section 11, row S3, whatever the state.
   (c) "Neither of the two later files": there are four. (d) Design 8.2 "Step 4 was made four
   times": this is the sixth lock file.
7. *Twelve digits.* The lock itself (section 0) and files of experiments 135 and 137 hold in full
   the checksum of the unregistered file that begins `a63a6adffb5b`; this logbook does not, so the
   guard does not accept that file. `experiments/137_round4_test/README_analysis.md` holds one
   more in full and the pipeline config names the lock by `b31e42afcedd`; both are corrected in
   the pipeline's repair (the pipeline is fixed by the freeze manifest).

**Procedures that bind me from now on** (lock 8.4; entry 27, decision 10; entry 28, decision 2):
before each start of a pilot entry point `shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256` with the
output kept, and the SHA-256 of the lock compared with the registered one; `--stage prep` first,
and the stage main only if every selected orbit has a usable preparation with the verdict of its
group; per entry point at most three counted starts and at most three ended from outside;
`p4_gate.py` once per part; no entry point started after its gate script or after the ladder
script has been run; the covered files of experiments 131 and 133 do not change any more. The
kept outputs go to `results/133_round4_pilot/pilot/_starts/`.

**Next.** The horseshoe gate on the two gate orbits (`r4n1-E000`, `r4n1-P001`): preparation,
768 main runs, 192 re-check runs, then the gate script once.

## 2026-12-27, entry 30: THE HORSESHOE GATE IS NOT MET (criterion b); set N1 is not run

Written 19:57 GMT, after the gate script and before the start of any other pilot entry point.

**Starts of the entry point `gate`** (procedure script `experiments/138_round4_pilot_runs/start.sh`,
written by me for the procedures of entry 29; it runs `shasum -c`, compares the lock with the
registered checksum, and keeps both outputs and the console text under
`results/133_round4_pilot/pilot/_starts/`):

| Start (GMT) | Command | Counted | Ended | Exit code |
|---|---|---|---|---|
| 19:30:19 | `p4_run.py gate --stage prep --workers 8` | no (entry 28, decision 2) | 19:30:24, by the program | 0 |
| 19:30:33 | `p4_run.py gate --workers 8` | yes, start 1 of at most 3 | 19:56:29, by the program | 0 |
| 19:56:36 | `p4_gate.py` | the one run of this part | 19:56:37 | 0 |

Before each of the three: 136 of 136 OK and the lock on disk equal to the registered one. No
start was ended from outside. Both gate orbits (`r4n1-E000`, `r4n1-P001`) had a usable
preparation with the verdict of their group (the frozen labeller's code "stable", margins 0.068
and 1.003; closure 6.8e-13 and 5.9e-13). 768 of 768 main runs and 192 of 192 re-check runs have
a usable record (end reasons of the main runs: 469 completed, 289 close approach, 10 escape).

**The gate, read at 2,000 periods** (`results/133_round4_pilot/pilot/N1/GATE_RESULT.md`):

| Criterion | Count | Fails from | Of | Verdict |
|---|---|---|---|---|
| a, records that lack a field that label v2 reads | 0 | 1 | 768 | holds |
| b, neighbours on which label A and label B differ | **19** | 16 | 768 | **fails** |
| c, runs that end at the step limit | 0 | 8 | 768 | holds |
| d, energy condition missed while every other condition of "regular" is met | 0 | 8 | 768 | holds |
| e, re-checked neighbours that change between regular and not regular | 0 | 2 | 192 | holds |

**Verdict, as registered (lock section 8.3): criterion b fails; the gate is not met; set N1 is
not run; nothing is said about the horseshoe family; no part of the label, the scope or a bar
changes.** A form can now reach the mark for transfer on N2 alone, and the sentence then says
"on one family only" (lock section 6). The runner refuses the rest of the N1 pilot; criterion b
on 16 orbits (`--part b16`) is not run, since those orbits are not run.

What the count is. Label A is the frozen label v2 (excursion and linear excursion sampled 16 times
per period). Label B is the same label with both sampled n = 16 x ceil(R) times per period
(n = 544 and 768 on the two orbits, which have 33.28 and 47.34 revolutions of the light bodies
per period). All 19 differing neighbours are of `r4n1-P001` (rungs number 12, 13, 14, 15, 18 of
the 24 pilot rungs), and all 19 go one way: label A "regular_not_near", label B "regular_near".
413 second runs were made; each of them reproduced its first run exactly; label B could be formed
for every neighbour. So the failure is one of the label's sampling on this orbit and not of the
diagnostic: with 16 samples per period on an orbit of 47 revolutions per period, the frozen
label calls 19 neighbours not regular that the same label with dense sampling calls regular.
Printed, deciding nothing: largest relative energy error of a neighbour that label A calls
regular 9.5e-13 (383 such neighbours); no neighbour above 1e-9; no re-checked neighbour changes
its label word at all. Mean CPU time of the frozen worker per main run 6.63 s (the plan assumed
6.9 to 7.2); a second run for label B cost 10.5 s on average.

What this does not show: nothing about whether a registered form would have read the horseshoe
family's radii; no radius of the family was formed or compared, and no share per rung or rho_50
of the two orbits was read by me. The limit of 2 % and the consequence were fixed in the lock
before the run; I change neither. Label v2 stays the label of every set that is run.

**Checksums.** `gate_result.json`
`b6233551954337a996bba9ea064bc125a1b889dc5fb79d6d3da6ef34a15a00ae`; `GATE_RESULT.md`
`2d3a30b71657fbcf9b2b521ee2d3a3012dbed2ba5b54511682a961775c6368c3`; `neighbours.jsonl`
`a39c7b0d746c158a0ab84e7090659bda9fbc3762400c99c6cb46e4836d0824f5`; `recheck_tol.jsonl`
`bed670862141d1dcc29fdba2a5ceb3959d7a0cffc772f9a29bd7b0883a183bd6`.

**Next.** The pilots of N2 and N3, which run whatever the gate says; then the ladder script, the
cost script and the prediction dry run.

## 2026-12-27, entry 31: the pilots of N2 and N3 have ended; test ladders; cost projection; prediction dry run

Written 20:33 GMT. Pilot orbits belong to no test list. No candidate radius and no predicted radius
of any round-4 orbit was computed, printed or stored; the pilot measured neighbours blind.

**Starts** (each through `experiments/138_round4_pilot_runs/start.sh`; before each one 136 of
136 OK and the lock on disk equal to the registered one; outputs kept in
`results/133_round4_pilot/pilot/_starts/`, 11 starts in all since entry 29):

| Start (GMT) | Command | Counted | Ended | Exit code |
|---|---|---|---|---|
| 19:57:18 | `p4_run.py pilot --family N2 --stage prep --workers 8` | no | 19:57:21, by the program | 0 |
| 19:57:30 | `p4_run.py pilot --family N2 --workers 8` | yes, start 1 of at most 3 | 20:13:25, by the program | 0 |
| 20:13:32 | `p4_run.py pilot --family N3 --stage prep --workers 8` | no | 20:13:35, by the program | 0 |
| 20:13:38 | `p4_run.py pilot --family N3 --workers 8` | yes, start 1 of at most 3 | 20:31:49, by the program | 0 |
| 20:32:00 | `p4_ladder.py` | one run | 20:32:00 | 0 |
| 20:32:04 | `p4_cost.py --orbits-n1 72 --orbits-n2 84 --orbits-n3 80` | one run | 20:32:05 | 0 |
| 20:32:05, 20:32:27 | `p4_predict_dryrun.py --family N2 --workers 4`, then `--family N3` | one run each | 20:32:27, 20:32:45 | 0, 0 |

No start was ended from outside. The rest of the N1 pilot was not started (the gate is not met, entry 30), and
neither was `p4_gate.py --part b16` nor the dry run of N1. No pilot entry point was started after
the ladder script.

**Preparation.** Every selected orbit had a usable preparation with the verdict of its group:
N2 8 plain + 8 edge + 2 hierarchical in scope (code "stable") and 2 linearly unstable (code
"unstable"); N3 8 plain + 8 edge (code "stable") and 2 linearly unstable.

**Runs.** N2: 7,680 of 7,680 main runs and 1,920 of 1,920 re-check runs with a usable record
(main: 6,004 completed, 755 close approach, 921 escape; 0.806 CPU s per run). N3: 6,912 of 6,912
and 1,728 of 1,728 (main: 5,639 completed, 821 close approach, 452 escape; 1.033 CPU s per run).
Re-check at tolerance 1e-15, counted by me from the records: 0 of 1,920 (N2) and 0 of 1,728 (N3)
neighbours change between regular and not regular.

**Ladder rule** (`results/133_round4_pilot/pilot/LADDER_RESULT.md`; lock section 9.1; label A at
2,000 periods, 16 neighbours per rung, the 16 in-scope orbits per family that are not hierarchical):

| Family | Pilot radii inside the ladder | Smallest and largest rho_50 | Test ladder |
|---|---|---|---|
| N1 | none: the gate is not met | - | none; set N1 is not run |
| N2 | 16 of 16 (none censored) | 0.0178 and 0.0825 (0.67 decades) | 11 rungs, 0.00178 to 0.562 |
| N3 | 16 of 16 (none censored) | 0.00464 and 0.0681 (1.17 decades) | 14 rungs, 0.000316 to 0.562 |

Printed, moving no rung: the median level shift of the draws first exceeds 0.05 at rung 0.1 (N2)
and 0.0562 (N3).

**Cost projection** (`COST_RESULT.md`; lock section 10; ceiling 240 CPU hours): N1 not run; N2
0.669 CPU s per run on its 11 rungs, 84 orbits; N3 1.066 CPU s per run on its 14 rungs, 80
orbits. Projection **80.1 CPU hours** (main N2 5.5, N3 10.6, K 3.0, U4 6.5; re-check 3.3; long
runs N2 17.8, N3 28.4; stage 1 and second code 5.0). **No cut is triggered.** Wall time at the
measured 8.4 CPU hours per wall hour: about 9.5 hours. The plan of 192.5 to 196.2 CPU hours
assumed N1; without N1 the ceiling decision of entry 28 decides nothing.

**Prediction dry run** (the worker returns id, outcome and CPU seconds, and nothing else): N2 18
of 20 "ran", 2 "not called" (the linearly unstable ones), no error, mean 4.26 CPU s per orbit;
N3 16 of 18 "ran", 2 "not called", no error, mean 4.29 CPU s.

**Counted by me from the pilot shares, deciding nothing** (share per rung is a registered pilot
output; no bar and no rule is changed by it): of the four linearly unstable pilot orbits, three
have no rung with at least half of the neighbours regular; one (`r4n2-P016`) has 5 of 24 such
rungs. The two hierarchical in-scope pilot orbits of N2 have 19 and 20 of 24 such rungs. Bar W
stays as registered (0.10 of the pairs; "not testable" on N2, lock section 6).

**What the pilots show and do not show.** They show that label v2 and the frozen run settings give
a measured radius inside the ladder for every one of the 32 in-scope pilot orbits of N2 and N3,
that the tolerance re-check changes no label there, and what the test costs. They show nothing
about either form of the rule: no radius was predicted and nothing was compared. The pilot radii
of N2 span 0.67 decades and those of N3 1.17 (the order bar T2 needs 0.5 decades on the test
orbits; the pilot does not decide that).

**Consequences for the test.** Sets run: N2 (quota 64, of which the hierarchical members are in
no verdict), N3 (64), K (32), U4 (32). Not run: N1 (gate, criterion b). The mark for transfer can
be reached on N2 alone, "on one family only". Horizon part: N2 and N3 as registered (24 orbits
each to 32,000 periods); none of N1.

**Checksums.** `ladder_result.json`
`19187c76ad20de42ad5b93f4fdf57f2d6b06d4f159562c2df3c5fa26cd59facb`; `cost_result.json`
`d06d5fc6b06a07e51c28fb5c874f9d00cf743e57ab713c7824f95896a8a19cec`; N2 `neighbours.jsonl`
`5dd15a308ba597673acb61c768cb3c09ecf6e08c82d23890e692bc8d6fa20eb3`, `recheck_tol.jsonl`
`678b01946dfd4082511d2f2f97f3b321b1a9f1c54fa8944cadcc28b477bf2c04`; N3 `neighbours.jsonl`
`63b6ff5ad96917f3d278a52faaec0d3235e2f4d003c3098472f37c5900e65410`, `recheck_tol.jsonl`
`cbccaf2d352725a690275189d94f50eeabdf5bedfabfd734e21cddc8152f4a40`.

**Next.** Owner page updated with this state (the owner asked for it at the end of the pilots).
Then: the pipeline's reviews and repair; `PROTOCOL_ROUND4.md`; adversarial reviews; the audit of
entry 25, decision 11; the pre-freeze check; the freeze.

## 2026-12-27, entry 32: the owner page updated with the status after the pilots; one correction to entry 31

Written 21:16 GMT.

**Owner page.** The owner asked for an update of the page when the pilots had ended. At 21:16 GMT
the page was updated: its first part is now the status after the pilots
(`REPORT_round4_status_pilots.md`, SHA-256
`31335b59491b630d2abdc39c055875b3669ad0a3d630705e86860cd98d95d663`, 1,393 words, status line
21:13 GMT) in the place of the status of 17:57 GMT (`REPORT_round4_status.md`, kept unchanged on
disk). `experiments/099_report_page/index.html`: 745,840 bytes, SHA-256
`971be4687b5d2dc9a18219c75fee54d5be46713a2e78bf8efdde26d12f1c30eb`; the served file has the same
checksum (`list_files`); artifact version `1798406184-66ad`, private to the owner. From the
round-3 part to the end the page equals the earlier page byte for byte (724,565 bytes).
`build.py`: `b813ba0f06b7fd0f8c270ef8a8b8e27b1952fb724022fb0a5f338308411bc8de`.
Written and checked by workflow `wf_6fbc03fe-290` (writer; two checkers with 13 and 15 findings,
of which 2 "wrong" and 8 "misleading"; repair, which took every finding but one, declined for
length). I read the repaired text and two screenshots before the update. The status says that no
test has been run and that no predicted radius has been compared with a measurement on any
round-4 orbit; it reports the gate, its registered consequence and what that costs (transfer at
most "on one family only"), and it names a later separate study of horseshoe orbits as possible
new work that is the owner's to ask for and is not started.

**Correction to entry 31.** Entry 31 sets the span of the pilot radii (0.67 decades for N2, 1.17
for N3) beside the 0.5 decades of the order bar T2. The bar reads the spread between the 16 % and
the 84 % point of the measured radii of the test orbits, not the full span; the full span of 16
pilot orbits says less than the sentence suggests. The sentence "the pilot does not decide that"
stands; the comparison is withdrawn.

**Record of the pipeline run** (`wf_9f7a8d47-a8a`), as far as it has come: interface, run stages,
analysis and the joint rehearsal on development stand-in sets are done (every stage at exit code
0; tests 73, 92 and 5 pass); simulations S1 to S8 are run on development data (S3: band 0.06 at
64 and at 48 orbits, the words "ahead" and "behind" are kept; reproduced byte for byte and
recomputed with own code by a reviewer); three adversarial reviews are back with no blocker and
with five major points in all (the freeze manifest's line form; a README point; the S8 summary
row; one fixed sentence filled otherwise than the lock says; the freeze guard accepts a test
config that the manifest does not list); the repair is running. Not read by me in full yet; the
decisions they ask for are made in the entry that follows the repair.

**Added 21:50 GMT (entry 32, continued).** The pipeline run `wf_9f7a8d47-a8a` has ended. Its repair
took 21 of the 31 review findings in code or documents (5 major, 26 minor, no blocker), returned
6 to me without a code change, found 2 to be duplicates, declined 1 as a code change and marked 1
as audit material. Tests with the final files: 83, 98 and 7 pass. The full rehearsal on
development stand-in sets was made again from stage 1 (20:50 to 21:39 GMT, every stage at exit
code 0, five seals equal to the earlier ones, no number of an analysis changed, only sentences),
and the whole test path was tried under phase "test" in a scratch tree on development orbits with
the gate not met (N1 leaves `not_run.json` only). No simulation output changed. No second agent
has read the repair yet. Started at 21:56 GMT: `wf_6ac95d99-46b`, four agents that edit no
pipeline file (a brief of every open decision; an independent check of the repair; the audit of
entry 25, decision 11; the differences between the registered lock and the pipeline). I stopped
four idle worker processes (started 18:04:37 GMT by an earlier rehearsal start of that run, parent
process 1, no CPU use).

## 2026-12-27, entry 33: before the freeze, part 1 (repair check, audit, lock against pipeline, brief); the coordinator's decisions on every open point

Written 22:17 GMT. No test stage has run. No candidate or predicted radius of a round-4 orbit
exists. The lock is the registered one (136 of 136 OK at 22:11 GMT by the audit agent).

**Run.** `wf_6ac95d99-46b` (four agents that edited no pipeline file, 21:56 to 22:14 GMT). Their
full returns are kept in `notes/21_support_freeze_prep/returns_wf_6ac95d99-46b.json`.

- *repair-check* (independent check of the pipeline repair): **no blocker, 3 major, 7 minor.**
  No hunk of the repair changes a bar, a word rule, a selection or a statistic; the 80 fixed
  sentences of `r4_sentences.LOCK` stand in the registered lock letter for letter; `r4_stats.py`
  and `r4_workers.py` are byte-identical to before the repair; tests 83, 98, 7 pass; of the two
  rehearsal records every number that both hold is equal (4,781 of 4,781; the later record adds
  the readings that made-up config entries switch on). The three major points are all of one
  kind: a wrong config entry (ladder checksum, the N1 entry of the ladder file, an entry that
  only the analysis reads) would be found after seals or after every run. Its script
  `prefreeze_config_check.py` (now in `notes/21_support_freeze_prep/`) checks them before the
  freeze without opening a file of a test family.
- *audit-seen* (entry 25, decision 11, first half): **no blocker; the blind rule held in
  everything searched** (`notes/20_round4_audit_seen.md`; scripts and outputs copied to
  `notes/20_support_audit_seen/`). No predicted or candidate radius of a round-4 orbit or of a
  scout orbit was found in the campaign folder, the 12 GB of scratch folders, the transcripts of
  the coordinator and of 52 agents, or the task outputs. Neighbour outcomes exist for pilot
  orbits only (N1: the 2 gate orbits; N2: 20; N3: 18). None of the 56 selected pilot orbits is in
  a test list; none of the 136 stand-in draws equals a K candidate. 3 major, 6 minor (below).
- *lock-vs-pipeline* (`notes/21_round4_lock_vs_pipeline.md`): 86 differences between the
  registered lock and the test as it would be frozen: 12 decided by entries 29 to 32, 11 values
  that a fixed rule has now given, 46 readings where the lock is silent, 12 statements of state
  that are out of date, and **5 departures from the lock's letter that no entry had decided
  (D1 to D5; 3 major, 2 minor). No difference in a bar value, a band value, a quota, a search
  limit, a list or label checksum, a ladder of K or U4, a seed, the order of cuts, the cost
  formula, a fixed sentence, the word table, the pattern table or the mark.** 152 checks of
  `r4_stats.py` at and beside every bar against hand or exact-fraction answers: 0 differ.
- *decisions-brief*: 22 open points with the lock's words, the options and which option makes a
  favourable statement harder. It ran S1, S2, S5 and S8 again (byte-identical outputs) and
  counted the S3 table again from the 240,000 stored samples (60 of 60 counts equal).

**Said for the record (audit, major 1).** Before the registration of the lock an agent
(`lock-verify`, 14:32 to 14:33 GMT) called the pilot entry points without a rehearsal flag to try
the guard: `p4_run.py gate`, `pilot --family N1 / N2 / N3 / K`, `p4_ladder.py`, `p4_cost.py`,
`p4_predict_dryrun.py` (each "REFUSED ... Nothing was computed"), and `p4_gate.py` with and
without `--part b16` (each "NOT READY ... No verdict"). At 16:27 GMT the agent `stages` called
`r4_drive.sh` with `config_round4.json` twice (refused: the freeze does not hold). Nothing was
computed or written. By lock section 8.3 a refused call is no start; the tables of entries 30
and 31 and "`p4_gate.py` once per part" stand. Lock section 13, point 6, says the reader of the
pilot selection was called once before the lock; it was called more than once (stored fields
only).

**Decisions.** None changes a bar, a set, a selection, a ladder, a predicted radius or a fixed
sentence of the lock. Where the lock is silent I take the reading under which a favourable
statement is harder to reach. Each is listed in `ROUND4_FREEZE_NOTES.md`.

1. *S1 clause (T2 close to its bar).* The stand-in families "whose own difference lay between
   0.00 and +0.06" are all five that S1 holds in that window (D form R, D form V, H form V,
   U form R, devH form V); "met the bar" is read as the pipeline reads T2 (a sample whose radii
   spread over less than 0.5 decades did not meet it). Figures: p_lo 0.0 and p_hi 0.35675 at 64
   orbits (0.0 and 0.3553 at 48). The standard deviation printed is the median over the 16
   stand-in cases with a spread of at least 0.5 decades, two-stage samples: 0.04586042613437784
   at 64 (0.05013941243122248 at 48); the protocol gives its range (0.037 to 0.069) and the five
   cases with both shares, and says that the clause window of 0.03 is 0.60 to 0.65 of that
   standard deviation where the lock says "about one". S1 was run on the stored ladder of each
   development set and not "on a ladder built by 3.4" (D2): listed as a difference; the stored
   shares exist on the stored rungs only; no bar or word reads these figures.
2. *D1: the T2 fragment "not decided" must carry the S1 clause (when the window of evaluation 1
   holds) and the S1 standard deviation,* as the lock's letter asks of every T2 sentence of the
   first form of the bar. `r4_sentences.py` is changed for this and for nothing else; its tests,
   the made-up outcomes and the analysis stages of the rehearsal are run again.
3. *S2 clause,* fixed text (the lock names no rule; the simulation took an isotonic fit and
   linear and quadratic least squares): "In simulation S2, on development families, rules that
   read only the labels of a family met the size bar and the order bar in these shares of the
   samples of 64 orbits: rules fitted on another sample of the family (a monotone function of
   one label, or a linear or quadratic fit of the labels), 0.00 to 0.93 over 26 cases and at
   least one half in 10 of them; a monotone function of one label fitted on the scored orbits
   themselves, up to 0.996." The config agent checks every figure against `s2_summary.json`
   before entering it and reports any that differs instead of entering it.
4. *S5.* By the rule of the row neither control sentence carries the lock's figure clause (K
   missed by sampling alone in 9 of 20,000 samples; C met in 18,624 of 20,000). The pipeline's
   own text that states this figure beside a missed control is accepted as an addition (it makes
   a miss harder to put down to sampling). Entered: K 0.00045, C 0.9312; the protocol gives the
   counts and says that 0.931 is an upper figure.
5. *H2 chances (S8).* The protocol states the chances of the four H2 words for each of the three
   models at 48 orbits (and at 32, which applies only after cut 3), and H1 inside its limit in
   0.984 to 1.000 of the lists; it says that the 16 development orbits behind S8 are of seen
   families, none co-orbital or resonant. The lock's sentence that "not decided" is the expected
   word of H2 holds in one of the three models and is not repeated.
6. *Fixed reading "one radius":* the C0 construction of the lock on the union of the rungs of
   all development ladders. The brief's value is 0.1538635759366069 (2,219 of 3,189 near pairs
   right; every radius from 0.133 to below 0.178 gives the same count). A second agent forms it
   with a script of its own before it is entered; script and output go on the manifest.
7. *Fixed reading "label rule fitted on pilot orbits"* (lock section 5, 4.6: "linear in the
   labels, fitted on the 16 pilot orbits of the family, fixed on the manifest"). Decided before
   the fit, by a rule that reads no pilot radius: the labels are the three that rule N of lock
   4.4 takes for the family, with the transforms rule N gives them; ordinary least squares of
   log10 rho_50 with an intercept; the 16 in-scope pilot orbits of the family that entered the
   ladder rule (N2: not hierarchical); rho_50 from `ladder_result.json`; fitted once by a kept
   script that stores the intercept and the three coefficients per family and nothing else: no
   fitted value, no residual, no measure of fit, no evaluation on any test orbit. N1: none.
   This fit is the one use of pilot radii, beside the ladder rule, that the lock registers; it
   is not a comparison of a prediction of a form with an outcome (lock 8.2). The sentence of
   lock section 11 that the fixed readings are formed with "none of it reading a pilot radius"
   is wrong for this reading and is listed as such. The reading has no verdict. Stated plainly:
   the 32 pilot radii were known to me and to the agents named in the audit when this was
   decided; the choice of labels follows rule N and was not fitted to them. A rule with four
   numbers on 16 orbits is the stronger competitor on fresh orbits than one with seven.
8. *T3 band:* 0.06 for N2 and N3 by S3 at 64 orbits, words "ahead" and "behind" kept; the same
   entry for N1, which the config check asks for although the set is not run.
9. *Evaluation 2* (second code): as built. A form that gives no radius for an orbit in an
   evaluation abstains there in that evaluation, in either direction; the 5 % rule is read per
   evaluation, as the lock words it. Entry 28, decision 4, stands for membership.
10. *Texts that the pipeline prints and the lock does not fix* (the 21 texts of the brief's point
    P8, among them the place of "Every set: ...", `H_left_out`, `H2_cut_3`, `S5_no_figure`, the
    cut parts, the family names): accepted as they stand; the protocol prints each in full and
    the notes list them. *Number formats:* accepted; every word is decided in double precision on
    the unrounded statistic, and differences of shares on whole numbers.
11. *Readings the code keeps* (the percentile arithmetic of `r4_stats.percentile`; a half width
    of 0 read in all five evaluations; horizon condition (d) on regular against not regular; the
    further readings of the pipeline's READMEs; the seeds, streams and cell coordinates of the
    intervals as they stand in the config, all written before any pilot neighbour run): accepted
    and stated in the protocol, so that the independent recomputation uses them.
12. *D3: "prediction failed".* An error raised anywhere in the prediction worker of stage 1
    counts as "prediction failed", also one raised after the library returned (level shift, a
    strata column). The lock names the library and the functions that form K and m. Accepted as
    a reading and listed; no neighbour exists at stage 1, so the case cannot depend on an
    outcome; every such orbit is reported with its error text. *D4:* the reasons stand in
    `ROUND4_FREEZE_NOTES.md`, which the manifest lists; that file is the list of differences the
    lock asks for. *D5:* a job stage is over after one start without a job in error or three
    starts that end with jobs in error (as round 3); this is how the provision ST-6 is reached.
13. *The walk.* The stored labels and one calculation of K and m gave the counted walks of lock
    4.2; stage 1 decides with what it computes, in pools, and may prepare a few candidates
    beyond the stop of a walk, whose rows enter nothing. No computation on a test orbit is made
    before the freeze to compare the two.
14. *What the gate changes in the protocol.* For N1: the one registered sentence, in the
    protocol, in each pattern sentence and in the report; no other sentence. Patterns F and G
    remain reachable. Without N1 there are 20 readings (not 27), 4 set words, and **the mark of a
    form rests on two readings (T1 and T2 on N2) and not on four, so it is easier to reach by
    sampling alone than the mark the lock was written for; the protocol says so in these
    words**, and the mark can be stated "on N2, on one family only". The paragraphs of the lock
    that concern only N1 (its expectation, its horizon list, cuts 1 and 4, its T3 band) are
    named as without an object; the expectation is not restated.
15. *Config.* Filled in one edit after the fixed readings exist: gate met false with the text
    "criterion b: 19 of 768, fails from 16"; the ladder checksum of entry 31 for N1, N2, N3; the
    T3 entries; the simulation figures; the fixed readings; out-of-date texts corrected. Then
    `prefreeze_config_check.py` and the check of README step 3.1.2. Before the freeze I read the
    family names and the null ladder of N1 in `ladder_result.json` (its content is reported in
    entry 31).
16. *Procedures for the test.* Step 2 is started by hand as README 3.2 gives it, so that the
    checksums of the cost file and of the plan files stand in the logbook before the first long
    run; the first command after the freeze reads the state of every set; after step 1 and
    before the seals are logged, the label columns of `predictions.csv` are checked by hand
    (repair-check, minor). Registering lines have fixed forms ("ROUND4 FREEZE MANIFEST SHA-256:
    ...", "ROUND4 SEAL <set>: ...", "ROUND4 ANCHOR SHA-256: ..."); every other checksum of a
    manifest, seal or anchor is written with 12 digits; before each start the manifest is
    checked with `shasum -c`, output kept.
17. *The manifest* holds checksum lines only: the 80 paths of `r4_lib.FREEZE_FILES` and the
    files of section 5 of the lock-vs-pipeline note (generators and shared code, simulation
    scripts and reports, the second-code comparison, the pilot result files with
    `gate_result.json`, the rest of the pipeline folder, the lock's checksum list, the scripts
    and outputs of the fixed readings, `experiments/138_round4_pilot_runs/start.sh`).
18. *Left as they are* (each change would cost a repeat of the rehearsal or cut the tie between
    a simulation output and the checksum of its script, and none protects the test further): the
    rehearsal-only relaxation in `check_seal`; two modules named `r4_stats.py`; the docstrings of
    two simulation scripts and of `r4_stats.py`; the logbook guard that accepts a checksum
    anywhere in this file; the unread entry of `p4_lib.COST`.
19. *Stated in the protocol* (audit): which pipeline files changed after the pilot outcomes
    existed (19:56 GMT), that each change answers a named review finding, and that the repair
    agent had read entries 30 and 31 and opened no pilot file; who has read the 32 pilot radii;
    that the label files (linear-stability angles, Krein signs, K, m, turns) were read by at
    least 16 agents and that no file or transcript shows a radius formed from them.

**Next.** `wf_a931615a-650`, freeze preparation, part 2 (started 22:19 GMT): the two fixed readings; the change of decision 2; the
config; `PROTOCOL_ROUND4.md` and `ROUND4_FREEZE_NOTES.md`; adversarial reviews of both and a
check of the config and the fixed readings; repair. Then the manifest, the pre-freeze check and
the freeze.

## 2026-12-28, entry 34: before the freeze, part 2 (fixed readings, config, protocol, freeze notes, four reviews, repair); the 18 open points of the protocol are closed

Written 00:21 GMT on 28 December 2026. No test stage has run; no manifest exists; no candidate or
predicted radius of a round-4 orbit exists.

**Run.** `wf_a931615a-650` (twelve agents, 22:19 GMT on 27 December to 00:18 GMT). Full returns:
`notes/21_support_freeze_prep/returns_wf_a931615a-650.json`.

- *One radius* (entry 33, decision 6): formed by a second agent with a script of its own before
  it opened the first one: 0.1538635759366069, right on 2,219 of 3,189 near pairs over the 855
  in-scope development orbits; the same value, count and plateau as the brief's; three counts
  (pipeline statistics, standard library only, the statistics of experiment 132) agree at each
  of the 39 cuts. `experiments/139_round4_freeze/one_radius.py`
  (`2d7f0c5428060a2316a0e5bee537a887762d40e33be6877c80f53acd8aca9e9a`),
  `results/139_round4_freeze/one_radius.json`
  (`4b1d82746ee7ca240ecadbf65f94f46ad249a6278d357e15b6406b0440662a7c`).
- *Label rule fitted on pilot orbits* (decision 7): fitted once for N2 and for N3 on the 16
  orbits each that entered the ladder rule, labels and transforms of rule N as the config gives
  them (log10 m_in, log10 m_out, eps_in), ordinary least squares with an intercept. The script
  stores the intercept and three coefficients per family and nothing else; the sum of squared
  residuals that the solver returns is discarded unread. `label_rule_fit.py`
  (`e402ec3243b6d7077dc32754347f4ee84bf56052413d37f40dfc9ca910f13150`), `label_rule.json`
  (`8fc73807506bfa1f2f7993ae2c652c6fb77531ab8ac1e64651dc660039349b20`). A reviewer refitted it
  independently under the same restriction and found the same numbers; its files are kept in
  `results/139_round4_freeze/second_computations/`. It read `pilot_selection.json` to refuse
  wrong ids and wrote two keys beyond the task (the script's path; N1 null): accepted.
- *W for the walks' multiplier mix* (entry 27, decision 9; printed, deciding nothing): for N3, K
  and U4 the script `s9_w_development.py --mix` gives a chance of 1.000 that bar W is met when
  each linearly unstable orbit of the walk is drawn from the development orbits of its
  multiplier bin (`results/134_round4_sims/S9_W_development/MIX_for_the_walks.md`). Bar W stays
  0.10.
- *Sentence change* (decision 2): `r4_sentences.py` 1.3
  (`25224d89aa9b57303f0ec193946d0c4750e483af5858028765f655e32c835ca2`): the T2 fragment "not
  decided" carries the S1 clause and the S1 standard deviation; no other sentence changed; no
  number of any rehearsal record changed.
- *Config* (decision 15): filled in one write at 22:52 GMT, 17 entries and 11 texts, every other
  leaf equal; each entry read again in its source by the filling agent and by a reviewer.
  `config_round4.json`: `8907d2e53e57484e45518a88d3c3120cc47d09367e9fa0fcabc29bae02d54268`.
  The config before the filling is kept (`results/139_round4_freeze/config_round4.before_fill.json`).
- *Protocol and freeze notes:* `PROTOCOL_ROUND4.md` (48,980 words; 137 fixed texts in Appendix C)
  and `ROUND4_FREEZE_NOTES.md` (96 numbered rows), each built by a kept builder
  (`experiments/139_round4_freeze/build_documents/`).
- *Four adversarial reviews* (protocol against lock; protocol against code; cold reader; config
  and readings): **no blocker; 17 major and 35 minor findings.** No bar, set, selection, ladder,
  seed, tolerance or fixed sentence of the lock is changed in the protocol; all 80 lock
  sentences and all own texts of Appendix C equal the code letter for letter; Appendix A equals
  the config in 339 leaves. *Repair:* all 52 findings checked and acted on; no pipeline module
  changed (`r4_lib.py`, `r4_run.py`, `r4_workers.py`, `r4_tables.py`, `r4_stats.py`,
  `r4_sentences.py`, `r4_analyse.py`, `r4_conclude.py`, `r4_drive.sh` byte-identical); a test
  helper repaired (5 tests had failed with the filled config because the helper expected null
  entries); a test added that compares the 137 fixed texts of the code with Appendix C in both
  directions (shown to fail on one changed letter). Tests: 83, 102, 7 pass. The repair returned
  18 open points, each with a reading taken in the text; they stand in protocol section 13.7.
- One slip of an agent against its task, without effect: the repair formed the SHA-256 of
  `ladder_result.json` once (its task named no pilot file); nothing of the file was read; the
  value equals entry 31.

**Decisions on the 18 open points of protocol section 13.7** (numbered as there). Every reading
taken in the text is kept; points 7, 10 and 12 get the rule they asked for.

1. *Correction of words of mine.* Entry 27 ("None of them is a horseshoe or a resonant orbit")
   and entry 33, decision 5 ("none co-orbital or resonant") are not exact: 25 of the 446
   linearly unstable development orbits and 3 of the 16 development orbits behind S8 are
   elliptic Lagrange solutions, in which two light bodies share one orbit. The protocol's
   wording stands: none is of the family of N2 or of N3, with the counts of Lagrange solutions.
2. The one radius over all 855 development orbits and the S1 standard deviation as the median of
   16 cases stay as entered. Stated: 37 of the 855 (set devR2b) carry outcomes over 300 or 382
   periods, and that set gives the two largest of the 16 cases.
3. *Cut sentence of cut 1.* The code is not changed. If the projection at the second decision
   point exceeded 240 CPU hours (three times the pilot projection), the conclusion would print
   the cut sentence for the horizon list of N1; the protocol says in advance that the cause is
   the gate and that the report says so beside the sentence.
4. *Pattern F in section 16:* the reduced text stands (the design's row for F, the word restated
   in the terms of its bars). Anything the report says beyond the registered sentences is marked
   there as written after the result.
5. The manifest is checked with `shasum -a 256 -c` before every start of `r4_run.py`; outputs
   are kept in `results/137_round4_test/manifest_checks/`.
6. An empty label cell of a selected orbit stops the run, whether or not the orbit is in a
   verdict.
7. *A conclusion written before the horizon tables or the cost file exist is void.* It is logged
   as a deviation of order, and stage `conclude` is started again after the missing stages; the
   two hand checks of the README block are made before and after the stage.
8. *The pre-freeze check* is step 7 of protocol 13.1, checks (a) to (g), by an agent that wrote
   none of the listed files, on the manifest as written and before its checksum is entered here.
   The same agent reads sections 1, 5.2, 9.3, 13 and 16 of the protocol, the header and the new
   rows of the notes, and the rows of Appendix B for entries 25 to 28 against this logbook.
9. *The trials are repeated with the files as they will be frozen* (started 00:21 GMT:
   `rehearse_made_up.py`, `rehearse_guards.py` with 8 worker processes, `rehearse_test_path.py`);
   their outcome is recorded in the entry of the freeze. The rehearsal on development stand-in
   sets is not repeated from stage 1: no file that its run stages read has changed since
   20:50 GMT on 27 December.
10. *Starts of stage `predict` and stage `second_code` before the seal:* at most three per stage
    and set; each start after the first is logged with its cause before it is made; a row whose
    status changes between attempts is reported. None after the seal.
11. The dated entries of this logbook are the record of deviations; no separate file.
12. A warning that rho_50 formed again by the analysis differs from the table of the stages is a
    deviation; it is recorded here before the analysis of that set is read.
13. *The gate in the protocol:* the narrow text stands (the five criteria with their limits, the
    count of criterion b, "the other four did not fail"). The other counts stand in entry 30 and
    in the gate's result file, which the manifest lists.
14. Both readings as built: the analysis refuses a T3 label that is not a finite number; the S2
    clause is printed with the word "size and order" and not with "met in full".
15. Title and header of the protocol stand. That no outside registry is involved is true:
    "registered" in this campaign means a SHA-256 entered in this logbook before the step it
    binds.
16. *Worker processes:* 4 for stage 1 (as the dry run), 8 for the job stages if the guard trial
    with 8 ends without a fault, otherwise 5. Logged at the first start. It changes no result.
17. *The manifest* lists, beyond entry 33, decision 17: the config check with its output and the
    config before filling; the README of experiment 139; the second computations; the two mix
    files; notes 20 and 21 with their support folders; the two returns files; the builders of
    the protocol and of the notes with their parts; `experiments/138_round4_pilot_runs/start.sh`
    and the kept start records of the pilots. Not this logbook.
18. The two changes of `sentence-fix` that no entry had ordered (module docstrings of
    `r4_analyse.py` and `r4_conclude.py`; a sixth made-up example) stay.

**Next.** Section 13.7 of the protocol and the header of the notes are rewritten as "closed by
entry 34" with these decisions, and the rules of points 7, 10 and 12 are put where they belong
(13.3, 13.4, 13.6); both documents rebuilt; tests. Then I write the manifest; the pre-freeze
check; the freeze.

## 2026-12-28, entry 35: the trials repeated; the decisions of entry 34 written into protocol and notes; an independent read finds 2 major points; decisions

Written 01:03 GMT. No test stage has run; no manifest exists.

**The three trials, repeated with the files as they will be frozen** (started by me at 00:20:09
GMT, ended 00:28:15; entry 34, point 9, says 00:21; development orbits and made-up tables only):
`rehearse_made_up.py` exit code 0, 24 branches reached; `rehearse_guards.py --workers 8` exit
code 0, 17 steps, 11 refusals shown, 768 of 768 fresh neighbour runs equal to the stored round-3
records, 96 re-check runs, no job failed or lost; `rehearse_test_path.py --workers 4` (the whole
test path under phase "test" in a scratch tree with the gate not met) exit code 0, 21 steps, 5
refusals shown, 1,536 main runs and 256 long runs, N1 leaves `not_run.json` alone, the
registered sentence of N1 printed. The guard trial notes that this logbook changed while it ran:
that was entry 34.

**Run.** `wf_a6bedc35-d58` (two agents, 00:22 to 01:02 GMT; returns in
`notes/21_support_freeze_prep/returns_wf_a6bedc35-d58.json`). *close-points* wrote the 18
decisions of entry 34 into both documents (protocol 33 hunks, notes 37; Appendices A and C
byte-identical; tests 83, 102, 7 pass; every point reads as closed). *final-read*, an agent that
wrote none of the files, read the changed parts and checked by its own scripts (Appendix C
against the code, 137 of 137 texts both ways; Appendix A against the config, 339 leaves; the
lock list 136 of 136; the first two freeze manifests): **no blocker, 2 major, 10 minor; "not
ready" until the two major points are decided.**

**Decisions.**

1. *Pre-freeze check (d)* (major). Once the manifest exists, 18 tests of the pipeline skip by
   design and one stage test fails for that reason alone, so "the three test files pass" cannot
   hold on the manifest as written. Decided: the three test files are run on the final files
   immediately before the manifest is written (83, 102 and 7 must pass), and check (d) of the
   pre-freeze agent is that check (a) holds for every file those tests ran on, with the kept
   output of that test run. The agent does not run the test files after the manifest exists.
2. *The driver is not used for the test* (major). Every start of the test is a start of
   `r4_run.py` by the block of README section 3.2, preceded by the manifest check (entry 34,
   point 5). The README paragraph that offers `r4_drive.sh` for steps 1 and 3 is corrected.
3. *The limit of three starts of stage `predict` and `second_code`* (entry 34, point 10): a loop
   that stopped is resumed at the set that stopped; a call that is refused is no start; a start
   beyond the limit, or one not logged beforehand, is a deviation.
4. *Worker processes:* the guard trial with 8 ended without a fault, so the job stages run with
   8; stage `predict` with 4; stage `second_code` with 3, as the block has it.
5. *Check (c)* writes its output to a scratch file, which is compared with the stored output.
6. *A void conclusion* (entry 34, point 7): the two files are copied to
   `results/137_round4_test/void_conclusions/` before stage `conclude` is started again; the
   restart that the rule orders is not "a stage repeated with a different result".
7. *The rho_50 warning* (entry 34, point 12): the console output of every start is kept (in the
   folder of the manifest checks), and before anything else of an analysis file is read, its
   key `rho50_check_against_table` is printed and looked at.
8. *Readings that no entry had named* (notes rows C56, C57, and points 3 to 6 of row C46) are
   accepted as listed.
9. *Further lines of the manifest:* every file under `results/133_round4_pilot/pilot/` (the
   pilot records, results and kept start records) and the three trial records
   (`results/137_round4_test/rehearsal_dev/made_up_outcomes/BRANCHES.json`,
   `_guard_trial/guard_trial.json`, `_test_path_trial/test_path_trial.json`). Nothing of the
   trial records is copied into this logbook.
10. *A listed file that was changed by accident* may be restored to its listed bytes (shown by
    `shasum -c` of the manifest) and the run goes on; the event is logged. After the freeze no
    builder is run and no listed file is opened for writing.
11. Small corrections in the same rebuild: the row "after 22:19" of the protocol's table names
    entries 33 and 34; the config-check output has 155 lines; `test_r4_analysis.py` has 102
    tests; row C51 names the sign check of `eps_in` for N2 as well; README section 3.1 points to
    step 7 of protocol 13.1; the title of section 13.7 stands as the agent wrote it.

**Next.** These decisions are written into the documents (one more narrow edit and rebuild);
the three test files; then I write the manifest; the pre-freeze check; the freeze.

## 2026-12-28, entry 36: THE ROUND-4 FREEZE

Written 01:42 GMT on 28 December 2026, before any stage of the test. No neighbour of a test orbit
has been integrated and no candidate or predicted radius of a round-4 orbit exists. The folder
`results/137_round4_test/test_run/` does not exist.

**What was done between entry 35 and the manifest.**

- `wf_6ac940fd-8e5` (one agent, 01:04 to 01:22 GMT) wrote the 11 decisions of entry 35 into
  `PROTOCOL_ROUND4.md` (built 01:15:24), `ROUND4_FREEZE_NOTES.md` (built 01:17:14), the pipeline
  README (01:15:24) and the README of experiment 139; the pipeline's `SHA256.txt` was written
  again (01:17:04). Appendices A and C of the protocol are byte-identical to before. No pipeline
  module, test file or config changed.
- The three test files were run on the final files from 01:17:49 to 01:19:00 GMT: **83, 102 and
  7 passed.** Output kept: `experiments/139_round4_freeze/tests_before_manifest.out`; the
  checksums of the 44 files of the pipeline, rule and second-code folders and of the protocol,
  taken after the run: `tests_before_manifest.sha256`.
- At 01:23:04 GMT I wrote `ROUND4_FREEZE_MANIFEST.txt` with
  `experiments/139_round4_freeze/write_manifest.py`: **375 checksum lines** (the 80 paths of
  `r4_lib.FREEZE_FILES` and 295 further: the files that entry 33, decision 17, entry 34, point
  17, and entry 35, decision 9, name, with the folders listed file by file).

**The pre-freeze check** (`wf_acfabf5b-227`, two agents that wrote none of the listed files,
01:25 to 01:42 GMT; returns in
`notes/21_support_freeze_prep/returns_wf_acfabf5b-227_prefreeze_check.json`, a file that is not
on the manifest). *prefreeze-check:* checks (a) to (g) of protocol 13.1, step 7, **all hold**:
375 of 375 lines OK, every line of the registered form, no path twice; all 80 paths of
`FREEZE_FILES` listed; the freeze guard's one remaining reason was that the checksum did not
stand in this logbook; the config check gives "Nothing found." and the stored output byte for
byte; the 44 files the tests ran on have the bytes of that run; the lock has its registered
checksum and its list gives 136 of 136; the round-3 manifest 93 of 93; no `test_run` folder;
each of the 18 points of protocol 13.7 is closed by entry 34. Also: the plan the config gives
(N1 not run; N2 64 + 8 and up to 16 hierarchical; N3 64 + 16; K 32 + 8; U4 32 + 8; ladders of
11, 14, 17 and 23 rungs; T3 band 0.06; no cut). *last-read:* all 11 decisions of entry 35 stand
in the four documents in the same sense; the helper functions of the command block, taken from
the README by script and run on a stand-in command in zsh and bash, pass the exit code, stop
the loops, keep the output and start nothing after a failed manifest check; every flag of the
block exists; Appendix C equals the code in 137 of 137 texts. **Both returned "ready": no
blocker, no major point; 13 minor points, none of which needs a change of a listed file.**

**Said with the freeze, for those minor points.**

1. Check (d) is read as check (a) for the 27 files of the kept list that are lines of the
   manifest, with `shasum -c` of the kept list (44 of 44) for the other 17, which are
   development scripts, folder READMEs and check helpers that no stage loads.
2. Five lines of the manifest are named by no decision or stand in no list of the notes:
   `REPORT_round4_status_pilots.md` (the owner's status after the pilots), `write_manifest.py`,
   the two kept files of the test run, and the returns file of `wf_6ac940fd-8e5`. They are
   frozen with the rest: none is written to; `write_manifest.py` is not run in writing mode
   again; a later status for the owner gets a new file name.
3. The rho_50 warning (entry 34, point 12; entry 35, decision 7): the loop of stage `analyse`
   is typed with its console output sent to no screen (the kept file still receives it); the
   key line is typed next and looked at; the kept console output is read after it. A line "no
   key rho50_check_against_table" is no warning; it is noted here before the file is read.
4. The limit of three starts (entry 35, decision 3): a resumed loop of step 1 starts stage
   `predict` of the set that stopped again, which is a start after the first and is logged with
   its cause beforehand; a start of `predict` or `second_code` that is ended from outside counts
   among the three.
5. The kept console output (`results/137_round4_test/manifest_checks/console_output.txt`) holds
   the seals and the anchor with 64 digits; it counts with the files that the pipeline writes.
6. An accidental change of a listed file (entry 35, decision 10) is recorded as a dated
   deviation entry.
7. The older command block and the sentence on the driver in
   `experiments/137_round4_test/README_stages.md` are superseded by section 3.2 of the README.
8. How I run the block: through a non-interactive shell, one group of lines per call; the head
   of the block (variables, `chk`, `r4`) is taken from the listed README by script at every
   call, with M and A set from this logbook; the outputs of the hand checks are copied into the
   entries. Worker processes: 4 for stage `predict`, 3 for `second_code`, 8 for the job stages.
9. The coordinator's target of entry 25 (a freeze on the morning of 28 December GMT) is met.

**What is frozen.** The test of round 4 as `PROTOCOL_ROUND4.md` states it, with the differences
from the registered lock and their reasons in `ROUND4_FREEZE_NOTES.md`: the two forms R and V by
the rule text and library `r4_rule 1.1`; the second code; sets N2, N3, K, U4 with their lists,
quotas and ladders (N1 is not run: entry 30); label v2; the bars, words, patterns, mark and
fixed sentences; the horizon part; the config; the pipeline. From this line on no listed file
changes, and every stage refuses unless the manifest has the checksum below and every listed
file has its listed bytes.

ROUND4 FREEZE MANIFEST SHA-256: 7e341e61272ea61789989f4de301eb7c18dd4dc5f115d2cb0f3b13f32622c211

**Next.** Step 0 of the block (the state of every set); step 1 (stage 1 of every set, the seals,
the anchor); the hand check of the label columns; the seals and the anchor entered here before
any neighbour run.

## 2026-12-28, entry 37: the test has begun: step 0 and the start of step 1

Written 01:43 GMT.

**Step 0** (01:43:00 GMT; the first command after the freeze; it starts no stage and computes on
no orbit). Manifest check before it: 375 of 375 OK. Output, as expected for the gate not met and
no cut:

    {'K': (True, None), 'U4': (True, None), 'N2': (True, None), 'N3': (True, None), 'N1': (False, 'gate')}

**Step 1 started** at 01:43 GMT: for each set in the order K, U4, N2, N3, N1 the stages `predict`
(4 worker processes), `second_code` (3) and `seal`, each start preceded by the manifest check;
first start of each stage and set. Kept: `results/137_round4_test/manifest_checks/`
(`manifest_checks.txt`, `console_output.txt`). No neighbour of any set is run before the seals
and the anchor stand in this logbook.

## 2026-12-28, entry 38: step 1 has ended; THE SEALS AND THE ANCHOR OF THE PREDICTIONS, entered before any neighbour run

Written 01:59 GMT. No neighbour of any test orbit has been integrated. The predictions of both
forms, by the library and by the second code, are fixed by the checksums below.

**Step 1** (01:43:07 to 01:58:33 GMT; one start of each stage and set, each preceded by the
manifest check, 375 of 375 OK each time; every stage ended with exit code 0; no start was ended
from outside; no row in error).

| Set | Candidates of the list | Walked | Selected, by role | Horizon list |
|---|---|---|---|---|
| K | 300 | 195 | {"deciding": 32, "linearly_unstable": 8} | 0 |
| U4 | 200 | 102 | {"deciding": 32, "linearly_unstable": 8} | 0 |
| N2 | 400 | 199 | {"linearly_unstable": 8, "deciding": 64, "hierarchical_in_scope": 12} | 24 |
| N3 | 1500 | 304 | {"linearly_unstable": 16, "deciding": 64} | 24 |

The walks stopped at candidates 195 (K), 102 (U4), 199 (N2) and 304 (N3), where lock section 4.2
counted them from the stored labels. Stage 1 of N1 wrote `not_run.json` and nothing else. Second
code: a radius for every selected linearly stable orbit (32, 32, 76, 64); none beyond T_text;
none where one code alone gives a radius; largest relative difference to the library 3.1e-12
(K), 1.6e-13 (U4), 3.6e-11 (N2), 6.0e-11 (N3). No candidate with "prediction failed".

**Stage `anchor`** (01:58:51 GMT, exit code 0): seals of K, U4, N2, N3; N1 listed as not run
("gate").

**The hand check of the label columns** (01:58:51 GMT; the command of the README block, which
reads the header and the label columns of `predictions.csv` and no other column). Output:

    K: 40 selected orbits; label columns ['beta', 'q', 'e']; missing in the header: []; empty cells: 0, 0, 0
    U4: 40 selected orbits; label columns ['q_in', 'q_out', 'X']; missing in the header: []; empty cells: 0, 0, 0
    N2: 84 selected orbits; label columns ['m_in', 'm_out', 'eps_in']; missing in the header: []; empty cells: 0, 0, 0
       sign column eps_in (sign): values [-1, 1]; all +1 or -1: True
    N3: 80 selected orbits; label columns ['resonance', 'm_in', 'm_out', 'eps_in', 'sign_out', 'side']; missing in the header: []; empty cells: 0 in each
       class column resonance: values ['2:1', '3:1', '3:2']; all among the levels of the config: True
       sign columns eps_in, sign_out, side: all +1 or -1: True
    N1: no predictions.csv (a set that is not run holds not_run.json only)

As expected in every line. I have read no predicted radius: of `predictions.csv` only the label
columns passed through this check, and of the console output the counts above.

**The seals and the anchor** (each equal in the console output, in `predictions.sha256` of the
set and, for the anchor, to `shasum` of `seals_anchor.json`):

ROUND4 SEAL K: eb025852e6826a0440b70640d3a3cfab7fc3346fadf7eac152f6600de313f916
ROUND4 SEAL U4: 1fa0e12b1c646da46d8227ed161120ddcef0e87fa71ef20c671e6dcc8fec6fa9
ROUND4 SEAL N2: c0e9c5b35d2c84d320d349377da2a56864e0571923e198f292fe7eedbafc3650
ROUND4 SEAL N3: 2b25788208bdfbde7e4e3ff2d0cf396de13fac2a65549d0c924c620897136d3b
ROUND4 ANCHOR SHA-256: d864abd7162ce76d781ec64c36244e0629097da980913059e487429288a44fba

**Next.** Step 2 by hand: main runs (8 worker processes), re-check and tables of K, U4, N2, N3;
the horizon plans; stage `cost` (the second decision point); its checksums entered here before
the first long run.

**Added 02:01 GMT (entry 38, continued).** Step 2 was started at 01:59 GMT, after the seals and the
anchor stood above: for K, U4, N2, N3, N1 the stages `neighbours` and `recheck` (8 worker
processes) and `tables`; then `horizon_plan` of N2, N3, N1 and stage `cost`. The script of my
shell call checks first that the anchor of this logbook equals the checksum of
`seals_anchor.json`, and it ends before any long run.

## 2026-12-28, entry 39: the main runs, re-checks and tables have ended; the second decision point; checksums entered before the first long run

Written 05:06 GMT. No long run has been started.

**Step 2, first part** (01:59:22 to 05:05:57 GMT; one start of every stage and set, each preceded
by the manifest check: 375 of 375 OK each time; every stage ended with exit code 0; no job
failed, none was lost, no linear excursion failed; no start was ended from outside).

| Set | Orbits | Main runs | Re-check runs | Complete orbits | Re-checked labels that change | CPU hours of the main runs |
|---|---|---|---|---|---|---|
| K | 40 | 21,760 | 2,720 | 40 of 40 | 0 | 2.29 |
| U4 | 40 | 29,440 | 3,680 | 40 of 40 | 0 | 5.49 |
| N2 | 84 | 29,568 | 3,696 | 84 of 84 | 0 | 5.07 |
| N3 | 80 | 35,840 | 4,480 | 80 of 80 | 1 | 9.42 |
| N1 | not run (gate): each stage wrote nothing but `not_run.json` | | | | | |

Of the tables I have read only what stage `tables` prints: the number of complete orbits, the
re-check counts and the counts of radius codes (inside the ladder / below it: K 32 / 8, U4
32 / 8, N2 75 / 9, N3 64 / 16). No measured radius has been set beside a predicted one by me;
the analysis does that in step 3.

**The record files of the job stages** (`test_run/chain.jsonl`):

| Set | Stage | Records | Ended (GMT) | SHA-256 of the record file |
|---|---|---|---|---|
| K | neighbours | 21760 | 2026-12-28 02:16:41 | `4566909bc2f67e04689d9e4ba263ef474084b7dbb62a94bd4c63c1609681f962` |
| K | recheck | 2720 | 2026-12-28 02:18:41 | `1f1941d724b5ca9f07c4354692e06309d30f49dd2a1d57ba5773122af7c940e8` |
| U4 | neighbours | 29440 | 2026-12-28 03:00:04 | `95a357d705525bc9255035e6128d41f822791232362d6763f40e44743f932fa6` |
| U4 | recheck | 3680 | 2026-12-28 03:04:47 | `783c2de0ef27cb1c74da978490450e80dc9c6f21d58ee64e9f248556963327bc` |
| N2 | neighbours | 29568 | 2026-12-28 03:43:03 | `914a80b09798d04d1eb2004e9116ce84a89ab50b427f287c2b88f2e55976d0e2` |
| N2 | recheck | 3696 | 2026-12-28 03:47:07 | `b2a5778960837d8a74ec281c76cf9caff566848f5a986645ac05fd740ac9045f` |
| N3 | neighbours | 35840 | 2026-12-28 04:58:09 | `f41b633cd57136e4dd9ed57dd851eb58d22ab3df732b27d52a182948c9b602be` |
| N3 | recheck | 4480 | 2026-12-28 05:05:51 | `cc4fecd8d02af95a4333f8ea5dc827100e161e43da0c98b219414d4099415289` |

**Horizon plans** (stage `horizon_plan`, 05:05:54 to 05:05:56 GMT): N2 24 orbits planned, 3,904
long runs; N3 24 orbits planned, 3,840 long runs; no orbit without a plan; N1 not run.

**The second decision point** (stage `cost`, 05:05:56 GMT): projection **66.0 CPU hours** against
the ceiling of 240 (main N2 5.07, N3 9.42, K 2.29, U4 5.49; re-check 2.89; long runs N2 15.20,
N3 20.65; stage 1 and second code 5.0; every N1 term 0). **No cut is applied.** The horizon
lists stay at 24 orbits each.

**Checksums, entered before the first long run:**

- `cost_after_main.json`: `1ff786e5b076860bf447667531aad311a5d0f5bf7942bf99760173ffc4ccba9b`
- `N2/horizon_plan.json`: `756e380021322e032a1d9ad7a22a41ec075b8d231af9b64eb53619987a11cb83`
- `N3/horizon_plan.json`: `56f5c57b7306c79b85cf0c1e361edff4ac0b2106b92e328de878efd3551b4176`

**Next.** The long runs of N2 and N3 (8 worker processes), their re-check and the horizon
tables; then step 3.

**Added 05:07 GMT (entry 39, continued).** The long runs were started at 05:06:30 GMT (my shell call
first checks that the anchor and the three checksums above stand in this logbook). While they
run, `wf_0e807283-5f5` builds the independent recomputation of the analysis from the text of the
protocol (`experiments/141_round4_recompute/`, not on the manifest) and tries it on the
development rehearsal record and on made-up tables only; its agents may open nothing under
`results/137_round4_test/test_run/`, use at most 2 processes, and change no listed file.

## 2026-12-28, entry 40: the independent recomputation, first pass, fixed by checksum before step 3; a raw-record pass is being built

Written 06:15 GMT. Step 3 of the test (the analysis) has not been started; the long runs of N3
are under way (N2: long runs, re-check and horizon tables ended 06:12 GMT, every stage with
exit code 0, 24 of 24 orbits complete, 3,904 long runs, 0 labels at 2,000 periods that differ
from the main runs).

**Run.** `wf_0e807283-5f5` (two agents, 05:08 to 06:14 GMT; returns in
`results/141_round4_recompute/returns_wf_0e807283-5f5.json`). Neither opened anything under
`results/137_round4_test/test_run/`; the manifest still checks on every line.

- *recompute-build* wrote `experiments/141_round4_recompute/recompute.py` from the text of the
  protocol and `INTERFACE.md`, without importing or reading the pipeline's statistics; a first
  version was frozen at 05:17:07 GMT before any analysis file or analysis module of the pipeline
  was opened (`ac77d22892a209dcd38190117f1ce25ce03c68e1b8935bf260d7872574cfba2a`). It recomputes,
  per set and form: rho_50 and its code, x with bounds, the five evaluations, T1, T2, T3 with
  opponents Q and N, the 5 % rule, the uninformative conditions, W, C, the K check, the words,
  classes, patterns F and G, the mark, the combination, and the horizon part H1 to H4.
  *On the development rehearsal record the final version agrees with the pipeline in every
  number, count and word compared (860, 1,317 and 600; 0 differ).* On made-up tables 31 of
  8,257 entries differ, each with a named cause, none of them a word, a bar or a class. Seven
  changes after the freeze of version 1 are listed with their reasons (two were faults of the
  first version; five are readings where the protocol text did not determine a computation).
  Disclosed by the builder: before the first version was frozen it had seen the pipeline's
  verdict words of one development set and of three made-up cases, and no analysis file.
- *recompute-check* (independent): **no blocker; no place where the recomputation departs from
  the protocol text in a bar, a word, a pattern, the mark or the combination, and no place where
  recomputation and pipeline agree with each other and not with the text**; 186 checks with
  hand answers at the edges of every bar, all equal. Two major points, both of procedure:
  (1) the checksums of the files that will be run on the test must stand here before step 3;
  (2) the first pass starts from the stage tables and not from the raw records, and one agent
  built it where protocol 13.5 asks for two. Minor: three places of the first version are
  character-identical to pipeline lines (key names and tables that both took from
  `INTERFACE.md` and the lock); two rules of the final version (the cut lines, the side of T1)
  follow pipeline code read after the freeze and count as a consistency check, not as a second
  reading.

**Findings of the recomputation on the pipeline, recorded now, before any result exists.** None
can change a word or a printed sentence on tables that the file formats allow. (a) The pipeline
stores the factor of T1 only where a side is defined; protocol 8.2 defines it without that
condition. (b) A radius cell of 0 or infinity on a deciding orbit would be scored by the
pipeline as "not regular at every rung" or "regular at every rung", where protocol 8.7 counts
such an orbit as wrong on each near pair; stage 1 gave a radius for every selected linearly
stable orbit (entry 38), and the recomputation lists any such cell per set, to be read first.
(c) The pipeline reads the counts of orbits on which both codes give a radius on form R. (d)
The flag "same radius" is read on the deciding scored orbits where protocol 8.9 says every
deciding orbit.

**Fixed before step 3** (the first pass as it will be run on the test; no change after this
line, and none after the analysis exists):

- `experiments/141_round4_recompute/recompute.py`: `18fc9f33fb8c58eb3094873b728cd5b4002fff33c7e967f5b23eab08a504c2e4`
- `experiments/141_round4_recompute/rc_compare.py`: `70c56e25962498d19ba51170e10e1c5c2094b7e3ecf3762c114c2774ee2a3ad6`

How it is read after the run (README section 4 of that folder, and the check's minor points):
before anything else of its output, the keys for odd radius cells, for a rho_50 that differs
from the table, and every WARNING line; a difference marked "cause known in advance" (the T1
factor without a side) still counts as a difference and is reported.

**For the second major point:** `wf_85807ce2-fbb` (started 06:15 GMT) has a second agent, which
has not read the first pass, build a raw-record pass (`raw_pass.py`): the label formed again
from every neighbour record with the frozen `label_v2.py`, the shares, completeness and rho_50
against the stage tables, the long runs against the horizon tables, and the chain and seals
against the files. It is built and tried on the development rehearsal record only, reads no
predicted radius, and its checksum is entered here before it is run on the test. With it the
recomputation has two passes by two agents; that they are two halves and not two full
recomputations is stated in the report.

**Added 07:02 GMT (entry 40, continued): the raw-record pass, fixed before step 3.**
`wf_85807ce2-fbb` (two agents, 06:15 to 07:02 GMT; returns in
`results/141_round4_recompute/returns_wf_85807ce2-fbb.json`). The builder did not read the first
pass; a first version was fixed at 06:31:28 GMT before it opened the pipeline's table code
(`4a48acdf2bf5e106e7710d681883a8b77965e25305336c04ca31263e4ea94358`). `raw_pass.py` forms the label
again from every record with the frozen `label_v2.py`, then the shares, completeness and rho_50,
the re-check counts, the long runs against the horizon tables, and the chain, the seals and the
anchor against the files. It parses no predicted radius. *On the development rehearsal record:
203,616 record lines labelled; 206,179 cells of shares, counts and completeness, 1,820 of
rho_50, codes and flags (616 radii, all equal to the last digit), 598 of the re-check, 13,545
of the long runs and 173 checksum checks: 0 differ.* The check (independent): no blocker and no
major point; its own reading of the four label conditions, written without `label_v2`, agrees
on 17,207 numbers; 53 of 53 made-up records with hand answers; every one of 21 planted faults
is reported with exit code 1. Ten minor points, none needing a repair before the run. Three of
them I settle by hand after the run and record: that the horizon list of each set is the
earliest deciding orbits in selection order with no hierarchical member; that the columns of
`horizon_table.csv` copied from `predictions.csv` equal it as text; and any note "superseded" of
the chain. One difference between pipeline and protocol is recorded now: the horizon table's
counts of labels compared at 2,000 periods include a neighbour whose label cannot be formed and
count it as differing, where protocol 10.2 leaves it out (no such neighbour on the rehearsal).

- `experiments/141_round4_recompute/raw_pass.py`: `555639f6f6de1d7b3ab7b4b8a1dfbe85b95438dd958d1bf5422d7047c03358b4`

No change of the three recomputation files after this line. Disclosed by the builder: it ran
`shasum -c` of the manifest once, which hashes the pilot and family files it was told not to
open (no content shown), and `shasum -c` of the first pass's checksum list (hash only).

## 2026-12-28, entry 41: the long runs have ended; every run stage of the test is over

Written 08:05 GMT. Step 3 (the analysis) has not been started.

**The long runs** (05:06:30 to 08:05:14 GMT; one start of every stage and set, each preceded by
the manifest check, 375 of 375 OK; every stage with exit code 0; no job failed or was lost; no
start was ended from outside).

| Set | Orbits | Long runs to 32,000 periods | Long re-check runs | Orbits complete | Labels at 2,000 periods that differ from the main runs | CPU hours of the long runs |
|---|---|---|---|---|---|---|
| N2 | 24 | 3,904 | 488 | 24 of 24 | 0 of 3,904 | 7.89 |
| N3 | 24 | 3,840 | 480 | 24 of 24 | 0 of 3,840 | 12.55 |
| N1 | not run (gate) | | | | | |

The long runs cost 20.4 CPU hours against 35.9 in the projection of the second decision point.

**The record files of the long runs** (`test_run/chain.jsonl`, which now has 12 lines):

| Set | Stage | Records | Ended (GMT) | SHA-256 of the record file |
|---|---|---|---|---|
| N2 | long | 3904 | 2026-12-28 06:05:58 | `181d04b953023c6dd295e47509f764aa5eec3a44e44d69399e5ae57732e4e82d` |
| N2 | recheck_long | 488 | 2026-12-28 06:12:30 | `1cd7b1cefc503edcd5d8440f9d4f480f503b2d1cfcea6e5da09aed0141bf2e9b` |
| N3 | long | 3840 | 2026-12-28 07:55:14 | `862a666ecae1e166a123b879bb7c70c75c4265103b4b4f8f5301af7af26bfe74` |
| N3 | recheck_long | 480 | 2026-12-28 08:05:11 | `ebb4a36609b1b6a8e38da81dfabec2fa087c2c1403f9094bc5d5bb9715b28822` |

**The horizon tables** (stage `horizon_tables`):

- `N2/horizon_table.csv`: `387df73cbe937967793628abbc22b634d08d00e7e846d4e07cfc1441ee89870e`
- `N2/horizon_neighbours.csv`: `743141036af8ec140de5971bdc74d35d3ea3f042b8ce9e4ea76c0a630da2e38e`
- `N2/share_curves_long.csv`: `b76cf8dbf8ebb153fa3e3fbf91afd91c1c0836d20dcd11aa8361a867166153ac`
- `N3/horizon_table.csv`: `241bbad9a6f82ff5257d8a2547be87f6ff5c026d66769a8b08cce489a7908318`
- `N3/horizon_neighbours.csv`: `83bd0c4b2230a83936ea847764a1dec71f8525bf0d9515b98c39e569dd19773e`
- `N3/share_curves_long.csv`: `ba82845183632e1d31617a6e1ecc8a432f2de109f1b67f9199bf954baaf8230a`

**Next.** The raw-record pass of the recomputation on the test run (it reads no predicted
radius). Step 3: the analysis of every set with its console output sent to no screen, the key
`rho50_check_against_table` printed and looked at first, the hand check before stage
`conclude`, the conclusion, the hand check after it; then the first pass of the recomputation.

## 2026-12-28, entry 42: THE RESULT OF THE ROUND-4 TEST. Neither form reached the mark for transfer; the campaign names no rule

Written 08:07 GMT, after step 3 and after both passes of the independent recomputation.

**Step 3** (one start of every stage, each preceded by the manifest check; every exit code 0).
Stage `analyse` of K, U4, N2, N3, N1 at 08:05:50 GMT, console output sent to no screen (entry
36, point 3). Read first, and nothing else of an analysis file before it, the key
`rho50_check_against_table`:

    K:  {'n_compared': 40, 'largest_relative_difference': 0.0, 'codes_that_differ': 0, 'consistent': True}
    N2: {'n_compared': 84, 'largest_relative_difference': 0.0, 'codes_that_differ': 0, 'consistent': True}
    N3: {'n_compared': 80, 'largest_relative_difference': 0.0, 'codes_that_differ': 0, 'consistent': True}
    U4: {'n_compared': 40, 'largest_relative_difference': 0.0, 'codes_that_differ': 0, 'consistent': True}

No warning. Hand check before `conclude`: the six horizon tables of N2 and N3 and the cost file
exist. Stage `conclude` at 08:06:04 GMT. Hand check after it:
`{'N1': None, 'N2': True, 'N3': True}`, as expected. The test made 51 manifest checks in all
(375 of 375 OK each time); no stage was started twice; no start was ended from outside; **no
deviation occurred.**

**The independent recomputation** (both programs with the checksums fixed in entry 40 before
step 3; `shasum` of the three files compared before each run).

- *Raw-record pass* (08:05:41 GMT, exit code 0): the label formed again from every record of the
  test (131,184 main and re-check records, 8,712 long and long re-check records) with the
  frozen `label_v2.py`; shares, counts and completeness 152,393 cells; rho_50, codes and flags
  2,144 cells (824 radii, every one equal to the last digit); re-check 504 cells; long runs
  100,832 cells; 173 checksum checks of chain, seals, anchor, manifest and logbook. **0 differ;
  nothing out of place.** Report: `results/141_round4_recompute/raw_pass/test_run/RAW_PASS_REPORT.md`
  (`1d0997fccf4ccd207a50e9cf3e115241ea2ad7cb50dd3076a57febc18ff6b12a`).
- *First pass* (after stage `conclude`, exit code 0): 72 checksum checks, 0 failed; no warning;
  no odd radius cell; no rho_50 that differs from a table; **894 numbers, 1,299 counts and 611
  words compared with the pipeline's analysis files and conclusion: 0 differ.** Comparison:
  `results/141_round4_recompute/test_run/comparison.md`
  (`203ff01763905bef92b8fb3d8788a90c6abac82e9f831837e958fc2523efe82f`).
- By hand, as entry 40 promised: the horizon list of N2 and of N3 is the earliest 24 deciding
  orbits in selection order (roles: deciding only); the three columns of `horizon_table.csv`
  that are copied from `predictions.csv` equal it as text (72 of 72 cells per set); the
  raw-pass report holds no note "superseded".
- After the run: the round-4 manifest 375 of 375 OK; the lock list 136 of 136; the round-3
  manifest 93 of 93; the first manifest names `PROTOCOL.md` alone, as before.

With both passes in agreement the conclusion of the scripts is final, with the limit stated in
entry 40: the two passes are two halves by two agents, not two full recomputations.

**The result** (every sentence below is the registered one or a number of the analysis files;
64 deciding orbits per set on N2 and N3, 32 on each control; over 2,000 periods).

| Set | Form R | Form V |
|---|---|---|
| N2, quasi-satellite type: the one family run that played no part in building the rule | **not met** | **not met** |
| N3, resonant: an extrapolation of round 3's unseen family, in no statement about transfer | size only: order tested and missed | size only: order tested and missed |
| K, Lagrange control | control as expected | control as expected |
| U4, prograde hierarchical control | bar C met (V minus R +0.086; bar +0.03) | |
| N1, horseshoe | not run (gate) | |

- **N2, size (T1):** median x +0.264 for form R and +0.278 for form V in evaluation 1 (bar: at
  most 0.25 in absolute value); over the five evaluations +0.259 to +0.269 and +0.273 to +0.283:
  not met in all five. At the median the predicted radius was too strict (too small) by a
  factor 1.84 and 1.90, where the bar allows 1.78. No radius was censored. The cap term was the
  predicted radius on 54 (R) and 47 (V) of the 64 orbits.
- **N2, order (T2):** could not be tested: the measured radii spread over 0.34 decades, below
  the registered 0.5. Printed with no verdict: against the one best radius of the set the forms
  had -0.129 and -0.145 in the share of near pairs right.
- **N2, against the family's own labels (T3):** "behind" for both forms (-0.114 and -0.129;
  band 0.06).
- **N3:** size met (median x +0.229 and +0.244; over five evaluations +0.224 to +0.234 and
  +0.239 to +0.249); order not met (-0.062 to -0.066 and -0.070 to -0.074 against the one best
  radius; bar +0.03); T3 "behind" (-0.14 and -0.15).
- **Pattern, per form:** F, one set. "Only one set of a family that played no part gave a level
  for form R: N2, where it was given the word 'not met'. Set N1 was not run because the criteria
  of the horseshoe gate were not met (criterion b: 19 of 768, fails from 16); nothing is said
  about its family. A statement about one family is not a statement about families in general."
  The same sentence for form V.
- **Mark for transfer:** not reached by either form. **Combination:** "Neither registered form
  reached the registered mark for transfer (pattern F, one set; pattern F, one set). The
  campaign names no rule."
- **Bar W** (linearly unstable orbits): met on K (0 of 136 pairs), U4 (0 of 184) and N3 (2 of
  224; bar 0.10); not testable on N2, as registered (printed there: 14 of 88 pairs of 8
  hierarchical linearly unstable orbits had at least half of the neighbours regular).
- **Control K:** median x -0.097 (R) and +0.015 (V); bar 0.20: as expected.
- **Horizon part** (48 orbits of N2 and N3 to 32,000 periods; no horizon outcome enters a set
  verdict): the measured radius at 32,000 periods was smaller than at 2,000 for 31 orbits,
  equal for 16 and larger for 1; median change -0.014 dex, inside the registered limit of 0.05;
  2 of 48 changed by more than 0.10 dex. Net loss of regular neighbours 88 between 2,000 and
  8,000 periods and 54 between 8,000 and 32,000 (ratio 0.61, 95 % interval 0.43 to 0.85): "the
  losses shrank over the horizons measured. They did not stop." Of 2,739 neighbours at no more
  than half of the measured radius that were regular at 2,000 periods, 8 were not regular at
  32,000. "Nothing was measured beyond 32,000 periods. No measurement of this campaign bears on
  all time."

**What this says, in my words (written after the result; not a registered sentence).** On the
one family that the rule was not built on, the predicted radius was of the right order of
magnitude and too small by a factor near 1.9, and it missed the registered size bar in every
evaluation, by a small margin (0.014 dex in evaluation 1 for form R). On that family and on the
resonant set the rule did not sort the orbits better than one radius for the whole set, and it
was behind a fit of the measured radii on the family's own parameters. The rule of round 3 is
therefore not shown to carry to a family it was not built on; within this test it does not. The
revised form V did better than form R where it had been found (control U4) and nowhere else.
Nothing measured in any round shows "regular forever".

**Checksums of the result.** `r4_conclusion.json`
`aad4cd18e62116f5a52798aabacb22fca732c6163f12527215a0b2d13aa34504`; `r4_conclusion.md`
`4b2e1ca802719108751a87839525b437c23f195b4d9167e927b8a513b6a56fd5`; analysis files: K
`51bff7943054f41ba3f492fa95c44b545adb05552e0e4cd61b16f767d333cab3`, N2
`191ca5f6424fa29c50cf459148642cc12d3e263513d8d295fc420597323d469a`, N3
`d6f5771c112ccb94e3aa677b05305735de07a95d8f54aa9941d69ff21a49f60e`, U4
`041d3f8df6cc83f4f4d9040a08f9d303e0624efb9e6b05d1d31a2ac7c1f5fbfc`.

**Next.** `REPORT_round4.md` with an adversarial fact check; the front summary of `REPORT.md`;
the owner page; the close-out of the campaign.

## 2026-12-28, entry 43: the report of round 4; the owner page updated with the result; two corrections to entry 42; a part of the recomputation that was not run

Written 09:10 GMT.

**Run.** `wf_d83b39b9-423` (six agents, 08:10 to 09:08 GMT; returns in
`results/141_round4_recompute/returns_wf_d83b39b9-423_report.json`): a report writer, a writer of
the owner's result text with the page build, three independent checks (facts of the report;
facts of the owner text and the page; overclaim, underclaim and the reader: 53 findings, 4
"wrong" and 15 "misleading", every one found to hold), and one repair. No result number changed
in any text. No listed file changed (manifest 375 of 375 OK after all writes).

- `REPORT_round4.md` (`8a02ee72fce7f67d109aed635b16b4d899061e41384ef461dcb3f53b7346b2a8`), about
  27,600 words, generated by script from the result files; Appendix A gives file and key for
  each of 91 numbers of its first section; 40 quoted registered sentences equal the conclusion
  and analysis files letter for letter; Appendix B reproduces `r4_conclusion.md` unchanged.
- `REPORT.md` (`b00c3f0857ccd66ef6e72200b242ef886b4a1f44fd3137661375bbd4de39a0cf`): one new
  section for round 4 above the round-3 section; nothing else changed. `REPLICATION.md`
  (`b953c49bc896b0bfa7bc28553791d24f821bebf01b67462475ee8679c22d875b`): a new section 10.
  `results/registry.csv` (`7610f481eefc4586ac5becfe8106cb80417bbfbc38b4e916925dba1d43532c74`):
  25 new rows.
- `REPORT_round4_result.md` (`b2332316a5a9b6f3fda4e9bafe68c13946dc48ebe55e28cf0c0f35b4d8609c4e`,
  1,398 words), the result for the owner.

**Owner page.** The owner asked for an update of the page when the test had finished. At 09:09
GMT the page was updated: its first part is now the result of round 4
(`REPORT_round4_result.md`) in the place of the status after the pilots, which stays unchanged
on disk. `experiments/099_report_page/index.html`: 746,725 bytes, SHA-256
`f73207e6779ecb9c36d0cf8c071e991c0d581472ab1a8ac5cef5c18114ee1c22`; the served file has the same
checksum; artifact version `1798448974-64c0`, private to the owner. From the round-3 part to
the end the page equals the earlier page byte for byte (724,565 bytes). I read the text and a
screenshot before the update.

**Corrections to entry 42** (found by the report writer and the checks; the entry itself is not
edited).

1. "The revised form V did better than form R where it had been found (control U4) and nowhere
   else" is wrong in its last two words. On control K form V was right on 106 and form R on 104
   of 128 near pairs (+0.016), and its median x was nearer to zero. The differences V minus R
   in the share of near pairs right were +0.086 on U4 (bar C: met), +0.016 on K, -0.016 on N2
   and -0.008 on N3; no bar reads the difference on K, N2 or N3. The same wrong words stood in
   my message to the owner of 08:15 GMT; the page and the reports have the four numbers.
2. "by a small margin" is withdrawn. The number and the bar stand: median x +0.264 against a bar
   of 0.25, not met in all five evaluations.
3. **"With both passes in agreement the conclusion of the scripts is final" was said too
   early.** Protocol 13.5 names four parts of the independent recomputation. The two passes
   cover (a) and (b). Parts (c) and (d) were run by neither: (c) the two sealed prediction
   files against each other (T_text) and the second code with its own directions and its own
   linear stability quantities on every selected orbit (T_own); (d) every bar again with those
   radii. Stage `seal` compared the two sealed files inside the pipeline (none beyond T_text,
   entry 38); that is not the independent comparison the protocol asks for. This is a step of
   the registered procedure that was not carried out before I called the result final; it is
   recorded here as a departure from protocol 13.5, found after the result was known. The
   report, the replication text, the registry and the owner page state the omission. Parts (c)
   and (d) are carried out now, by an agent that wrote neither the pipeline nor the two passes;
   their outcome is logged in the next entry, and the page is corrected in its item on the
   recomputation when they are done. Until then the verdicts are those of the scripts, with
   parts (a) and (b) of the recomputation in agreement.

**Decided.** The orbits of the round-4 test sets and of the pilots are measured data from now
on: any later use of them is development, not a test on fresh orbits.

**Added 09:11 GMT (entry 43, continued).** `wf_1b6d0522-995` carries out parts (c) and (d) of
protocol 13.5: a builder writes `experiments/141_round4_recompute/parts_c_d.py` from the protocol
text and tries it on the development rehearsal record only; a second agent reads it
adversarially before it is run on the test; a third fixes its checksum in a file, runs it on
the test run and reports every bar that falls on the other side of its threshold or changes its
word. All of this is done after the result is known, and every text of it says so.

## 2026-12-28, entry 44: parts (c) and (d) of the independent recomputation, made late; no bar on the other side; the conclusion stands

Written 10:53 GMT. Everything in this entry was done after the result of round 4 was known
(entries 42 and 43).

**Run.** `wf_1b6d0522-995` (three agents, 09:11 to 10:52 GMT; returns in
`results/141_round4_recompute/returns_wf_1b6d0522-995_parts_c_d.json`).

- *Build.* `experiments/141_round4_recompute/parts_c_d.py`, written from the protocol text and
  tried on the development rehearsal record only. Found: the sealed `second_code.csv` of every
  set already holds the second code's radii with its own directions (columns `P_R_own`,
  `P_V_own`; the second code has no option to leave that cloud out, and no pipeline module reads
  those columns), so part (c) needs no new prediction run. Part (d) forms every bar with the
  functions of the first pass (`recompute.py`, unchanged, loaded as a module) after replacing
  the radii in memory, under two readings: the own-direction radii alone, and the own-direction
  radii in the place of evaluation 2.
- *Check* (independent, before the script touched the test): one major finding, which held:
  the script formed nothing of the second code for the linearly unstable selected orbits,
  where protocol 13.5 (c) says "on every selected orbit". Six minor points.
- *Run.* The major finding was repaired (for each linearly unstable orbit the largest
  eigenvalue modulus of the second code's own return map, beside the stored multiplier; no
  tolerance is registered for it; three finding cases were fixed before the run). The script's
  checksum was written to a file at 10:38:42 GMT before it was run on the test
  (`5ca295b9583e5c642e41361895b588b075010b1082ae9b1043434a4b307c0444`); the lines added by the
  repair were read by no second agent. Two runs on the test, 10:38:46 and 10:38:57 to 10:47:30
  GMT (the second with the second code run again on the sealed inputs: it gave the bytes of
  the sealed `second_code.csv` on all four sets). Both: exit code 0, no finding, no note, 19
  checksum checks with none failed. Report:
  `results/141_round4_recompute/parts_c_d/test_run/PARTS_C_D_REPORT.md`
  (`b38b1d9e8971490815c1afb37a0eadda4889a498275801bbc5994b0faa05f084`).

**Part (c).** 244 selected orbits (K 40, U4 40, N2 84, N3 80): 204 with a prediction, 40
linearly unstable.

| Set | Orbits compared | Status differs | Beyond T_text (1e-4), text directions; largest | Beyond T_own (1.11 %), own directions; largest |
|---|---|---|---|---|
| K | 32 | 0 | 0; 3.1e-12 | 0; 0.21 % |
| U4 | 32 | 0 | 0; 1.6e-13 | 0; 0.10 % |
| N2 | 76 (64 deciding, 12 hierarchical) | 0 | 0; 3.6e-11 | 0; 0.17 % |
| N3 | 64 | 0 | 0; 6.0e-11 | 0; 0.27 % |

Both codes give a radius on 204 of 204. These counts equal what stage `seal` recorded. The
second code's own linear stability quantities: 3,468 handed cells compared, none differs; no
sign, K, "on a line" or scope flag differs. For the 40 linearly unstable orbits the second
code's own multiplier differs from the stored one by at most 4.5e-10 in relative terms, and no
orbit changes its bin.

**Part (d).** 13 bars are read for a verdict (K 2, U4 1, N2 4, N3 6). With the second code's
own-direction radii **each of the 13 falls on the registered side; no word, pattern, mark or
combination changes under either reading.** Every own-direction statistic lies inside the range
of the five registered evaluations (largest shift against evaluation 1: 0.0005, on T1 of form
R on N2: +0.2633 against +0.2638; bar 0.25; not met). **The list of bars on the other side,
which protocol 13.5 would make deviations, is empty.**

**Standing of the result.** With parts (a) to (d) made, the verdicts of the scripts are the
result of round 4: on N2 both forms "not met"; on N3 both "size only: order tested and missed";
pattern F for both forms; the mark for transfer reached by neither; the campaign names no rule.
Recorded as a departure from the registered order, and not undone by the outcome: parts (c) and
(d) were made after I had called the result final (entry 42) and after it was known; their
script was changed once after an independent check and fixed by checksum before it was run on
the test data.

**What the recomputation still does not cover** (stated in the reports): the two first passes
are two halves by two agents and not two full recomputations; part (d) uses the arithmetic of
the first pass, so an error shared by it and the pipeline would not show there (the first pass
was checked against the protocol text with 186 hand answers, entry 40); both codes use the same
integrator package and the same preparation rows; m, the twist matrix, the twist status and the
labeller's verdict are not formed again; one own-direction cloud with one seed.

**Next.** The sentence on the owner page and in the reports that says this part was run by
neither pass is replaced; then the close-out of the campaign.

## 2026-12-28, entry 45: the texts brought up to date; the owner page updated; ROUND 4 AND THE CAMPAIGN ARE CLOSED

Written 12:53 GMT.

**Run.** `wf_7852363d-22d`. Its first start (11:00 GMT) ended at once: every agent was refused
by the usage limit of the account, and no file changed. On the owner's word "resume" it was
started again at 12:01 GMT and ran to 12:52: one editor, two independent checks (facts;
wording and the reader: 31 findings, 3 "wrong" and 10 "misleading", every one found to hold),
one repair (29 repaired, 2 minor left). Returns:
`results/141_round4_recompute/returns_wf_7852363d-22d_closeout.json`. No listed file changed
(manifest 375 of 375 OK at 12:53 GMT).

- `REPORT_round4.md` (`f2b78391b825274c39788a979263a15dd9585f8115009b8cf2859409c5c592a9`,
  about 31,200 words): the late parts of the recomputation in section 3.8, the limits and the
  replication section; the corrections of entry 43; a new section 11, "The campaign in one
  page", written by agents under my instruction and read by me.
- `REPORT.md` (`6a545606e75434368a37c60e0e1e7d56072caabc95bd1a4604b347693de73188`), round-4
  section only; `REPLICATION.md` (`75ca4585340e5b9a789c6f2963a90bb82dc2dcebf03e419882fe5ca667ae3ea0`),
  section 10 only; `results/registry.csv`
  (`e7bb89374bdb59910ce2f3c26730e1d875aa49beee0288aecb7104065f8b9539`), round-4 rows only.
- `REPORT_round4_result.md` (`6078bd52f7b0902e6ce27790771f8da945310bf2f920bdec06c9deafaba530f9`,
  1,400 words and a note of 495): item 6 of "How the result was protected" now says that one
  registered part of the check was run late, after the result was known, that no bar changed
  side, and that this stays a recorded departure from the registered order; the note at its
  head gives the account of that step.

**Correction to entry 44.** "The second code's own linear stability quantities: 3,468 handed
cells compared, none differs" names the wrong thing. The 3,468 cells are the 17 values per
orbit that were handed to the second code as its inputs, compared with `predictions.csv`. What
the second code forms itself and what was compared of it (its eigenvalue miss, its signs, its
check of K, the count on a line, the angles of its chosen eigenvalues, and for the linearly
unstable orbits its multiplier) stands in the report of parts (c) and (d) and in section 3.8 of
`REPORT_round4.md`: no sign, K, "on a line" or scope flag differs; largest difference of an
angle 5.0e-11 turns; multipliers within 4.5e-10 in relative terms.

**Owner page.** Updated at 12:53 GMT with this text in the place of the result text of 09:06
GMT: `experiments/099_report_page/index.html`, 749,044 bytes, SHA-256
`7089c649f32ac3bdecd592077bb233a510e10b1c15ab707b3842b29c160246f5`; the served file has the same
checksum; artifact version `1798462389-d380`, private to the owner. From the round-3 part to
the end the page equals the earlier page byte for byte.

**Round 4 is closed, and with it the campaign** (entry 24: round 4 was the fourth and last
iteration round).

*What was asked.* The owner's question: a quantity, described symbolically and computed from a
repeating three-body orbit, that predicts which such orbits stay "regular forever".

*What the four rounds gave, each over 2,000 periods and by bars registered in advance.*

- Rounds 1 and 2 (closed 25 December): a score computed from the orbit alone met its
  registered pass mark for ranking orbits by measured radius on one sealed family; the primary
  statement of that test was not met (`REPORT.md`).
- Round 3 (closed 27 December): a rule that predicts the radius within which at least half of
  an orbit's neighbours are regular met its registered bars on fresh orbits of the five sets
  from families it was built on; the one set from a family that played no part was
  uninformative (`REPORT_round3.md`).
- Round 4 (closed today): on the one family tested that played no part in building the rule,
  both registered forms had the word "not met" (the size bar missed in all five evaluations;
  the order bar not testable there; "behind" a fit on the family's own parameters); on the
  resonant set both had the size and missed the order bar; the controls were as expected. The
  mark for transfer was reached by neither form. **The campaign names no rule**
  (`REPORT_round4.md`).

*What was not found.* No quantity that predicts "regular forever". No measurement of the
campaign bears on all time: nothing was measured beyond 32,000 periods, and over the horizons
measured the losses of regular neighbours shrank and did not stop.

*What this does not show.* That no such quantity exists; anything about families that were not
tested; anything about the family of the set that was not run. The result is one family, one
horizon, registered bars, one solver package, one machine, AI agents throughout, no review by
a mathematician or statistician, and no literature review.

*What a later researcher can take from the folder.* The registered designs and their locks
(`PROTOCOL.md`, `PROTOCOL_ROUND3.md`, `PREPILOT_LOCK_ROUND4.md`, `PROTOCOL_ROUND4.md`,
`ROUND4_FREEZE_NOTES.md`); the outcome label; the generators and lists of the test families;
the rule text with two programs written from it; the test pipeline with its guards; every
neighbour record of the tests and pilots; three recomputation programs; this logbook with
every decision, correction and departure in the order in which it was made; `REPLICATION.md`.

*Departures recorded in round 4* (none changes a verdict): parts (c) and (d) of the
recomputation were made after I had called the result final and after it was known (entries
43 and 44); three statements of mine in entry 42 were wrong or too soft and are corrected in
entry 43; one in entry 44 is corrected above.

**What stays with the owner** (nothing of it is started): whether any further work follows;
the independent human literature review, without which no claim of novelty is made; any
opening of sealed catalogue data (two openings remain; none is planned); commit and push of
the campaign folder (it is untracked in the worktree `wp1-wp4-demo-v1`, branch
`demo/wp1-wp4-efficacy-v1`; pushing results derived from other groups' catalogues to the
public repository needs the owner's explicit yes).

A list of every file of the folder with its checksum is written after this entry as
`FOLDER_MANIFEST_round4.sha256` (it covers this logbook, so its own checksum cannot stand here;
it leaves out `.env/`, `data/raw/`, `data/*/sealed/`, caches and the folder manifest lists
themselves; the two earlier folder manifests are kept as the records of the earlier closes).
