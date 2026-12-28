# Review of the 87 quarantined legacy tests

`tests/legacy_baseline_manifest.json` quarantines 87 tests: 79 strict xfails
and 8 skips. This review gives the cause of each one, says whether a qualified
campaign depends on it, and states the remedy.

- **No qualified WP1-WP4 result comes from the code behind these tests.** See
  "Use by qualified campaigns" below for the evidence and its limits.
- **Three more defects are not named clearly by any quarantined test.** The
  worst is `AdaptiveSymplecticIntegrator`, which returns wrong positions and
  reports success. Do not use it. See "Three defects that no quarantined test
  names clearly".
- **50 of the 87 are real code defects.** Another 22 are wrong tests, where the
  code does what it should.
- **Many reasons in the manifest are wrong.** The manifest is hashed by the WP5
  specification lock, so it was not edited. Read this file instead of its
  `reason` fields.
- **Nothing in the frozen legacy code was changed.** A tested patch for five of
  the files is in `proposed-legacy-fixes.patch`. It is **not applied** and
  needs the owner's decision.

## Counts by cause

| Cause | Entries |
|---|---:|
| Code bug | 50 |
| Test wrong, code right | 22 |
| Too slow, skipped | 8 |
| Ambiguous interface (stored `L`) | 2 |
| Obsolete API or expectation | 2 |
| Undeclared dependency (scikit-learn) | 2 |
| Runtime guard working as intended | 1 |
| **Total** | **87** |

Each entry is counted once, under its main cause.

## All entries by group

"Corrected tests" are in `tests/legacy_corrected/`. "Patch" is
`proposed-legacy-fixes.patch`.

| Group (test file) | Entries | True cause | Evidence | Remedy |
|---|---:|---|---|---|
| Yoshida-8 (`test_yoshida8.py`) | 4 | **Code bug** | The kick applies the velocity-dependent Coriolis term, so the stages are not Hamiltonian flows. Measured order falls to 1.07; the step's symplectic defect is 2.9e-2 at h = 0.05. | New module `integrators/yoshida_symplectic.py` with corrected tests. Patch fixes all 4. |
| Translation reduction, energy and `L` (`unit/reduction/test_translation_reduction.py`) | 3 | **Test wrong** | The states have non-zero total momentum P. Moving to the barycentric frame must remove P²/2M and R × P, and it does, to 1e-12. | Corrected tests (Koenig decomposition). |
| Translation reduction, `test_dimension_planar` | 1 | **Test wrong** | The fixture declares a planar state with random z values. The constructor rightly rejects it. | Corrected tests. |
| Translation invariance, planar | 1 | **Code bug** (test helper in `translation_reduction.py`) | The helper shifts a planar state by a random 3-D vector. The reduction itself is right. | Corrected tests use an in-plane shift. Helper not patched. |
| Rotation reduction: composed energy, planar axis fixture, spatial axis alignment, `L` vector (`unit/reduction/test_rotation_reduction.py`) | 4 | **Test wrong** | In order: P ≠ 0 again; random z velocities in a planar state; `ALIGN_AXIS_12` turns about z only, so it cannot align a spatial axis; a rotation keeps \|L\|, not the vector L. | Corrected tests. |
| Rotation invariance, planar | 1 | **Code bug** (test helper in `rotation_reduction.py`) | The helper applies a random 3-D rotation to a planar state. | Corrected tests use an in-plane rotation. Helper not patched. |
| Rotation reduction: shape-space constraint, `L` alignment | 2 | **Ambiguous interface** | The returned `L` is the vector before the rotation. The returned state is aligned with +z correctly. | Corrected tests check the state and record what `L` means. |
| Full reduction (`integration/reduction/test_full_reduction.py`) | 2 | **Test wrong** | P ≠ 0 at the start; the equal-mass case also compares `L` before and after rotation. | Corrected tests. |
| Lagrange triangle (`validation/test_lagrange_equilibrium.py`) | 4 | **Test wrong** | Uses ω² = GM/R³ with the circumradius R; the side √3 R is needed. The start turns 2.28 times too fast. One test also reads summary keys that do not exist. | Corrected tests, equal and unequal masses. |
| MEGNO and Duffing (`validation/test_chaos_indicators.py`) | 4 | **Test wrong** | The harmonic oscillator is isochronous, so its MEGNO is 0, not 2 (3 tests). The "chaotic" Duffing case settles on a stable period-1 orbit with largest exponent -0.050. | Corrected tests with closed-form values and a truly chaotic Duffing case. |
| CR3BP escape (`validation/test_chaos_indicators.py`) | 1 | **Too slow** | It did not finish in 150 s here. The likely reason is noise in the default finite-difference Jacobian, which forces tiny steps at the 1e-12 solver tolerance. | Pass an analytic Jacobian; the same case then takes 0.2 s. Corrected test. |
| Three-body time regularisation (`regularization/test_threebody_time_regularized.py`) | 7 | **Code bug** | The "regularised" Hamiltonian still contains -Gm/\|u\|², so it is singular at u = 0. From the short-integration test's start all three pairs collapse together before s = 1 and the solver stops. | Keep quarantined. Needs a new formulation; use `threebody_flow`. |
| RATTLE energy (`regularization/test_rattle_integrator.py`) | 1 | **Code bug**, and the test is wrong too | The test monitors only ½\|u'\|², which is not conserved. The physical energy is not conserved either: it drifts 11.6% in 500 steps and 3.2% in 2000. | Keep quarantined. |
| RATTLE warning, round trip | 2 | **Test wrong** | The solver meets the tolerance, so there is nothing to warn about. Relative coordinates cannot store the centre of mass, and the 0.577 "drift" is its starting offset. | None needed. No counterpart written. |
| Symbolic KS identities (`symbolic_lifts/test_ks_symbolic.py`) | 2 | **Code bug** | The matrix gives \|L(u)u\|² - \|u\|⁴ = -4u₀²u₃². It is not another sign convention. | Patch fixes both. |
| Symbolic KS structure | 2 | **Test wrong** | The tests build symbols without `real=True`, so they never match the module's symbols. | Fix the tests if the file is revived. |
| Diagram lint (`test_phase1_diagrams.py`) | 1 | **Obsolete expectation** | The rule forbids audit columns that the diagram now has on purpose. | Drop the rule or the columns. |
| Kovacic: Airy, infinity (`validation/test_kovacic.py`) | 2 | **Code bug** | Airy: a power series cut off at O(t⁶) is accepted as a closed form and labelled "finite". Infinity: a polynomial routine is applied to a term in s⁻². | Keep quarantined. Do not use for conclusions. |
| Kovacic and Morales-Ramis | 7 | **Too slow** | With a 150 s limit each, 2 finished in about 36 s and passed; 5 did not finish. The cost was not traced further. | Keep skipped. |
| Elliptic basis (`wp3/test_elliptic_basis.py`) | 5 | **Code bug** | `{i+1,x}` in two f-strings raises `NameError`. | Patch fixes all 5. |
| Interpretability (`wp3/test_interpretability.py`) | 12 | **Code bug** | Uses `sympy.log10`, which does not exist; calls `any()` on a bool; returns a SymPy integer, taken from an arbitrary variable, as the degree. | Patch fixes all 12. |
| Multi-stage pipeline (`wp3/test_multi_stage_pipeline.py`) | 10 | **Code bug** | A required argument, `state_dim`, is missing; `len()` is called on an object without a length. | Patch fixes all 10, but see the warning below. |
| Specialised search, spinor integral (`wp3/test_specialized_search.py`) | 1 | **Code bug** | `validate_candidate_integral` is called without the Hamiltonian, in `spinor_search.py` (2 places) and `elliptic_search.py` (2 places). | Not patched: the callers have no Hamiltonian to pass, so the interface has to change. |
| Specialised search, others | 2 | **Undeclared dependency** | scikit-learn is imported but not declared. | Declare it or remove the use. |
| Enhanced validation (`wp3/test_enhanced_validation.py`) | 2 | **Code bug** | Returns a NumPy bool where a bool is promised. The frequency test calls ratios √2, √3 and the golden ratio rational, because it accepts any p/q within 0.01. | Not patched. |
| Zero initial state (`wp3/test_end_to_end_known_cases.py`) | 1 | **Code bug** | A one-sided difference gives a small false force at the origin, and drift is judged only relative to an energy of 0. | Not patched. |
| Connection strength (`wp3/test_lifted_jm_metric.py`) | 1 | **Code bug** | `connection_form.py` returns exactly 0 for every planar shape, static or moving. See below. | Not patched; the method is wrong, not a line. |
| Spinor norm (`wp3/test_spinor_basis.py`) | 1 | **Obsolete API** | The test passes a 24-component spinor state; the function takes an 18-component Cartesian one, hides the error and returns 0. With the right input it is correct. | Fix the test if the file is revived. |
| WP3-UP-v3 runtime (`wp3_upstairs_campaign_v3/test_contract_v3.py`) | 1 | **Runtime guard** | The campaign is sealed to Python 3.13.2 and correctly refuses 3.11. | None. This is intended. |

## Use by qualified campaigns

No qualified WP1-WP4 campaign takes a number from a function in the table.

- **Static check.** I followed the imports of every campaign folder in
  `validation-external/`. Only WP1Q-v1 and WP1-CAT-v1 import legacy packages.
  WP4-MR-NI-v2 names `kovacic.py` only to check that it is not loaded. A static
  check cannot see names assembled at run time.
- **Run-time check, WP1Q-v1 only.** The recorded import trace of its runners
  (`demonstrations/wp1-wp4-v1/results/wp1_import_trace.json`) shows that they
  load `kovacic.py`, because `src/python/validation/__init__.py` imports it.
  They do not load the Yoshida, adaptive symplectic, reduction, symbolic,
  RATTLE or time-regularisation modules, or `chaos_indicators.py`.
- **WP5 and WP6.** The same static check found no import of a legacy package
  there. I did not trace those campaigns at run time.
- `validation-external/wp1-validation/scripts/generate_chaos_maps.py` does use
  the MEGNO code. It is an optional plotting step (`--include-chaos-maps`), off
  by default.
- The WP3-UP-v3 entry is a check on a sealed campaign, not legacy code.

No campaign folder, WP1 to WP6, leads to `adaptive_symplectic.py` or
`yoshida8.py`. A test now checks this. Two other files do import the adaptive
class:

- `scripts/run_tests.sh`, the WP1 acceptance gate, runs its two tests in
  `tests/test_integrators.py`. They check only that a run to t = 0.05 completes
  and that very small tolerances are refused. No WP1Q-v1 result uses them.
- `Snakefile` has a branch for it that cannot be reached: the file sets the
  integrator to IAS15 for Tier 1 and HeyokaTaylor for Tier 2.

## Three defects that no quarantined test names clearly

All three files are hashed by the WP1Q-v1 lock and were left as they are. The
tests in `tests/legacy_corrected/test_unlisted_legacy_defects.py` record the
present behaviour.

### `AdaptiveSymplecticIntegrator` returns the state for the wrong time

**Do not use `src/python/integrators/adaptive_symplectic.py`.** Use IAS15 for
adaptive steps, or `src/python/integrators/yoshida_symplectic.py` for a
symplectic method.

I ran it to t = 1 with mu = 0.01215 and a step limit of `ds` = 0.001. The
reference is a DOP853 solution in the inertial frame, which IAS15 matches to
4e-13. Every run reported `success=True`. For scale, the primaries are 1 apart
and the true displacement is 0.73 (prograde) and 0.91 (spatial):

| Start | Order | Error, tolerance 1e-6 | Tolerance 1e-10 | Tolerance 1e-14 |
|---|---:|---:|---:|---:|
| Prograde | 4 | 0.26 | 0.27 | 0.27 |
| Prograde | 6 | 0.60 | 0.58 | 0.58 |
| Spatial | 4 | 0.59 | 0.59 | 0.59 |
| Spatial | 6 | 0.41 | 0.44 | 0.44 |

There are four separate faults:

1. **The clock and the state disagree.** A step moves the state by `ds` but the
   clock by `Omega * ds`, with `Omega` = r1 + r2 by default. As the step
   shrinks, the result converges to a point on the true orbit at another time.
   For the prograde start, the state labelled t = 1 belongs to t = 0.71 at
   order 4 and to t = 1.48 at order 6.
2. **The order-6 weights sum to 2.315, not 1**, because the central weight is
   listed twice. An order-6 step therefore covers 2.315 times its nominal time.
3. **The kick contains the Coriolis term**, as in Yoshida8. With the first two
   faults allowed for, the measured order is 1.0 to 1.1 at both settings. The
   step is not symplectic either: its defect is 3.3e-2 (order 4) and 3.9e-2
   (order 6) at h = 0.05 near L4.
4. **Outputs are not interpolated.** The state after the step that passes an
   output time is stored under that output time.

**The Jacobi constant does not reveal the main error**, because every point of
the true orbit has the right value. It was right to 1.5e-3 or better in the
runs at tolerance 1e-10.

The existing test starts elsewhere and runs to t = 0.05. There the true
displacement is 0.025, the error is 0.020, and the test passes.

### The legacy mechanical connection is zero

`src/python/geometry/connection_form.py` returns (0, 0, 0) for every planar
shape, moving or static. It differences two angular momenta, but
`shape_distances_to_cartesian_canonical` sets all velocities to zero, whatever
shape rates are given. Both angular momenta are therefore zero.

I computed the connection directly in the module's own gauge. For equal masses
at the equilateral shape it is (0, 0.577, -0.577). The module gives zero there
and for two other triangles with masses 1, 2 and 3, each with and without shape
rates. Figures or statements built on this function should not be used. The
qualified WP2 packages do not import it.

### `OrientationConvention.PRINCIPAL_AXES` does not align the principal axes

It applies the eigenvector matrix where the transpose is needed, so the inertia
tensor is not diagonal afterwards. In one random case an off-diagonal entry of
1.29 remained, against a largest entry of 6.87. The tensor also stayed
non-diagonal in all 10 random cases of the new test, while the transposed
matrix makes it diagonal to rounding.

## The proposed patch

The patch changes `yoshida8.py`, `interpretability.py`, `elliptic_basis.py`,
`multi_stage_pipeline.py` and `ks_symbolic.py`. It also changes one assertion in
`tests/symbolic_lifts/test_ks_symbolic.py`, which had fixed a wrong matrix entry
in place. The new symbolic KS matrix is the one already used by the numerical
`regularization/levi_civita.py`.

I tested it in a scratch copy with Python 3.11.15, with quarantine marks removed
so that every test ran:

| | Before | After |
|---|---:|---:|
| Quarantined xfails that pass | 0 of 79 | 33 of 79 |
| Quarantined xfails that fail | 79 of 79 | 46 of 79 |
| Yoshida-8, WP3, symbolic, integrator, integration and KS-transform files (262 tests): passed / failed / skipped | 217 / 44 / 1 | 249 / 12 / 1 |

No test in those files went from passing to failing. The 8 skipped entries were
run only without the patch, which does not touch their code.

**The pipeline tests pass without testing discovery.** `pysindy` is not
installed or declared. Stage 1 then fails, the pipeline catches the error and
returns "No suitable integral form discovered". The 10 tests accept that. After
the patch the pipeline runs, but nothing shows that it can find an integral.

**The symbolic KS Hamiltonian is still not a regularised one after the patch.**
It keeps |u'|²/r and μ/r, which are singular at r = 0. Its kinetic term is half
of the correct 2|u'|²/r for unit reduced mass.

### What applying it involves

1. The five source files are hashed by the WP1Q-v1 lock. That lock already
   fails at HEAD because of seven other files, and verifies at tag
   `v0.1.0-wp1`. The patch adds five more mismatches at HEAD.
2. The xfails are strict, so each repaired test then fails the suite as an
   unexpected pass. The 33 entries listed below have to leave
   `tests/legacy_baseline_manifest.json`, which the WP5 specification lock
   hashes, and the count in `tests/test_legacy_baseline_contract.py` has to
   change from 79 to 46.
3. The class `TestLegacyClassLacksTheseProperties` in
   `tests/legacy_corrected/test_yoshida_symplectic.py` describes the present
   defect. It fails once the patch is applied and should then be deleted.

To check it without applying it, run this from the repository root:

```bash
git apply --check demonstrations/wp1-wp4-v1/legacy/proposed-legacy-fixes.patch
```

### Entries that the patch repairs

- `tests/symbolic_lifts/test_ks_symbolic.py` (2):
  - `TestBilinearRelation::test_verify_bilinear_relation`
  - `TestSymbolicIdentities::test_bilinear_identity_general_u`
- `tests/test_yoshida8.py` (4):
  - `TestOptimalTimestep::test_find_optimal_timestep_basic`
  - `TestYoshida8Comparison::test_compare_with_ias15_short`
  - `TestYoshida8Performance::test_very_long_integration`
  - `TestYoshida8Timestep::test_small_timestep_more_accurate`
- `tests/wp3/test_elliptic_basis.py` (5):
  - `TestEllipticBasisConstruction::test_basis_construction_basic`
  - `TestEllipticBasisConstruction::test_basis_evaluation`
  - `TestEllipticBasisConstruction::test_basis_multiple_m_values`
  - `TestEllipticBasisConstruction::test_basis_sn_function`
  - `TestEllipticBasisIntegration::test_basis_library_matrix`
- `tests/wp3/test_interpretability.py` (12):
  - `TestFunctionTypeClassification::test_exponential_classification`
  - `TestFunctionTypeClassification::test_mixed_classification`
  - `TestFunctionTypeClassification::test_polynomial_classification`
  - `TestFunctionTypeClassification::test_radical_classification`
  - `TestFunctionTypeClassification::test_rational_classification`
  - `TestFunctionTypeClassification::test_trigonometric_classification`
  - `TestIntegrationWithRanking::test_full_scoring_workflow`
  - `TestIntegrationWithRanking::test_score_comparison`
  - `TestInterpretabilityScoring::test_elliptic_interpretability`
  - `TestInterpretabilityScoring::test_polynomial_interpretability`
  - `TestInterpretabilityScoring::test_spinor_interpretability`
  - `TestInterpretabilityScoring::test_theta_interpretability`
- `tests/wp3/test_multi_stage_pipeline.py` (10):
  - `TestMultiStagePipeline::test_pipeline_polynomial_stage`
  - `TestMultiStagePipeline::test_pipeline_recommendation_exists`
  - `TestMultiStagePipeline::test_pipeline_returns_result`
  - `TestMultiStagePipeline::test_pipeline_verbose_output`
  - `TestMultiStagePipeline::test_pipeline_with_candidates`
  - `TestMultiStagePipeline::test_pipeline_with_elliptic_stage`
  - `TestMultiStagePipeline::test_pipeline_with_spinor_stage`
  - `TestPipelineEdgeCases::test_pipeline_with_short_trajectory`
  - `TestPipelineIntegration::test_pipeline_completes_without_error`
  - `TestPipelineIntegration::test_pipeline_with_close_encounters`

## Corrected tests

`tests/legacy_corrected/` holds 191 test cases. They are not quarantined, use
fixed seeds and take about 17 seconds:

```bash
python -m pytest tests/legacy_corrected -q
```

| File | Cases | What it checks |
|---|---:|---|
| `test_yoshida_symplectic.py` | 26 | Order six against an inertial-frame reference at four mass ratios; symplectic flow map; bounded Jacobi error; inertial output; failure reports; the legacy class's defects |
| `test_reduction_identities.py` | 111 | Koenig decomposition, translation and rotation invariance |
| `test_lagrange_relative_equilibrium.py` | 14 | Correct Lagrange motion for three mass sets |
| `test_chaos_indicator_expectations.py` | 9 | MEGNO closed forms, regular and chaotic Duffing, CR3BP escape, default Jacobian |
| `test_unlisted_legacy_defects.py` | 31 | The three defects above; no campaign imports `adaptive_symplectic.py` or `yoshida8.py` |

Measured for the corrected integrator:

| Quantity | Corrected | Legacy |
|---|---|---|
| Order under step halving, near L4 | 5.99, 5.99 | 1.15, 1.07 |
| Order, two other orbits | 5.96, 5.99 and 5.78, 5.94 | not measured in the tests |
| Order at mass ratio 0.001, 0.1 and 0.5, spatial start | 5.93, 5.98; 5.97, 5.99; 5.97, 5.99 | not measured in the tests |
| Symplectic defect of one step, h = 0.05 | 1.8e-10 (limit of the difference quotient) | 2.9e-2 |
| Largest relative Jacobi error, orbit around the larger primary, 200 periods, h = 0.02 | 8.5e-9, same in first and last quarter | not run |
| Largest relative Jacobi error, near L4, 1000 periods, h = 0.05 | 1.5e-13 | NaN, reported as success |

The near-L4 start is almost an equilibrium, so its 1000-period result is a weak
test. The 200-period orbit is the more demanding one.

All acceptance limits in these tests were chosen on 23 December 2026, after the
earlier audit had shown the defects and after trial runs of the new code. They
are post-hoc regression limits, not pre-registered criteria. One test was
tightened after its first version passed: the legacy order test did not detect
the patched class, so it now also compares error sizes.

### Post-hoc additions after the second review

38 cases were added on 23 December 2026 to the 153 that existed then. No
existing test or limit was loosened. 31 of them record the three defects above.
The other 7 cover four faults that a reviewer put into scratch copies of the
code and that no test here caught:

| Fault put in | Before | Test added | After |
|---|---|---|---|
| mu fixed at 0.01215 in the kick | 21 of 21 passed | Order at mu = 0.001, 0.1 and 0.5 | 3 failures |
| Inertial output replaced by the co-rotating one | 21 of 21 passed | Values compared with an explicit rotation | 1 failure |
| Check for non-finite output removed | 21 of 21 passed | A start that overflows without raising an exception | 1 failure |
| Default finite-difference Jacobian set to zero | not caught | Default compared with an analytic Jacobian | 2 failures |

The existing overflow test now also checks the failure message.

The shipped integrator passed all of the additions without a change. In the
first draft of the new tests, five cases failed because of the draft itself:

- Four adaptive-integrator cases used the class's default step limits. The
  larger steps overshot t = 1 by up to 0.006, and one error was 0.66 instead of
  0.58. The step is now limited to 0.001, as in the review.
- The overflow case used the start suggested in the review, which stays finite
  over a single step of 0.05. It was replaced by a start that does overflow.
