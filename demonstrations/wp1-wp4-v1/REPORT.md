# Do the WP1–WP4 results hold? A test report

Date: 23 December 2026. Commit tested: `5835f65`, plus the fixes listed here.
Machine: Apple M4 Pro, macOS. The decisions made under Python 3.13 (all but
`WP1Q-v1`) came from a different Mac. `WP1Q-v1` may have been decided on this
one: its source data were fetched here and its record names no host. Earlier
parity runs also used this Mac, so it is not an outside machine.

## Short answer

**Yes, within the limits each result states for itself.** No qualified WP1–WP4
conclusion was overturned. Every replayed campaign reached its original
decision, and checks written separately from the project's code agree with it.

The work also found defects. The important ones concern how the evidence was
packaged and described, plus one flaw in the WP3 search logic. That flaw could
not have caused a false null result. It did mean that an exactly conserved
quantity, had one existed, would have been reported as "invalid" instead of
"candidate".

| | What is claimed | Outcome |
|---|---|---|
| **WP1** | Accurate orbit propagation, checked against NASA/JPL data, and a family of 169 periodic three-body orbits | Holds. Two corpus labelling faults found. The holdout still passes after its 8 duplicated rows are removed, and six wrong stability labels change no gate result |
| **WP2** | Changes of variables (Jacobi and Kustaanheimo–Stiefel, "KS") that reproduce Newtonian motion and pass smoothly through a two-body collision | Holds on every case tested |
| **WP3** | Searching a fixed list of functions finds no new conserved quantity | Holds. The final search, over 285 functions, is now confirmed in exact arithmetic. Its logic had a flaw |
| **WP4** | No *complete* set of commuting meromorphic integrals exists near one particular orbit (the parabolic Lagrange solution) at fixed, nonzero angular momentum | Computation confirmed by a different route. Relies on a published theorem that we did not test |

**This does not show** that the three-body problem has no further integrals,
that it is non-integrable everywhere, or that any orbit is stable over long
times. The project does not claim these either.

**Who did this.** The tests were designed, written and reviewed by AI agents
(Claude) working for the project's owner, on the owner's computer. The checks
are independent of the project's *code*, not of the project. This report does
not replace the external human review and outside replay that the project still
lists as open.

## How it was tested

1. **Integrity.** Re-hash every file pinned by every WP1–WP4 lock.
2. **Replay.** Re-run the project's own campaigns from a clean copy and compare
   every number with the frozen result.
3. **Independent checks.** Recompute the claims with code written from the
   mathematics. Project code appears only as the thing being tested.
4. **Controls.** Feed in wrong physics, planted integrals and altered files, to
   show that the tests can fail and the search can succeed.
5. **Adversarial review.** Separate reviewers re-ran each check and injected
   faults. Their findings were fixed and reviewed a second time. The last
   changes, made after that second review, were not reviewed again.

Some project terms: a *campaign* is one of the project's test runs. A *lock* is
a file of hashes that fixes a campaign's inputs and code. A *gate* is one
pass/fail condition. A *corpus* is the set of test cases, and the *holdout* is
the part kept until last.

## Results

### Integrity

45 locks pin 1,748 file hashes. 44 verify at the tested commit. The exception
is `WP1Q-v1`, the first WP1 lock, which verifies at its release tag
`v0.1.0-wp1` (finding 1).

### Replay

| Environment | Stages completed | Gates passed | Decisions changed |
|---|---:|---:|---:|
| Python 3.11.15, the project's supported environment | 45 of 45 | 1,022 of 1,025 | 0 |
| Python 3.13.2, with the versions used for the original decisions | 40 of 40 | 827 of 830 | 0 |

- The 3 remaining gates in each row assert "same computer as the original". That
  is untrue here, so they are counted as waived, not passed.
- `WP1Q-v1` was decided under Python 3.11, so its stages run only there.
- Gate counts are not counts of independent tests. Many gates check file
  integrity or repeat across data splits, and `WP1Q-v1` development and
  calibration run twice under 3.11, at the tested commit and at its release tag.
- Under 3.13, all WP2 and WP4 results and every WP1 orbit are **identical to the
  last bit**. The appendix lists what differs.

All campaigns in the README's WP1–WP4 release table were replayed. Older,
superseded campaigns (`WP3-UP-CAND` v1–v3, `WP4-UP-READY` v1–v3,
`WP1Q-N3BP-SPATIAL-v1`, `WP3-MULTI-CAND-v2` resolution v1) were not; only their
locks were checked. `WP4-MR-NI-v1` and `WP4-LIFT-NI-v1` were withdrawn before
they were run.

### Independent checks

| | Passed | Added or changed after first results | Run time |
|---|---:|---:|---:|
| WP1 | 46 of 48 | 25 | 66 s |
| WP1, live NASA query | 4 of 4 | 4 | 3 s |
| WP2 | 64 of 64 | 29 | 24 s |
| WP3 | 25 of 25 | 9 | 68 s |
| WP4 | 40 of 40 | 16 | 49 s |

**Read the middle column.** Many criteria were added or changed after first
results were seen, mostly in response to reviewers. Every change, with the
outcome before it, is recorded in the `criteria_changes` field of the result
files. These checks are therefore regression tests, not pre-registered
experiments. On their first runs WP2 passed 41 of 45, WP3 19 of 20 and WP4 30
of 32; in WP1 six checks missed their first limits and one crashed. Most of
these were faults in our tests. One original WP3 criterion (`C8`) is still not
met and is shown as such in the output. The two WP1 failures are findings 3 and 4 and were left as
failures on purpose.

**WP1.** A separately written Taylor integrator returned all 400 JPL corpus rows
to their starting point after one period (largest miss 3.8e-7, median 2.7e-13,
in units where the two main bodies are 1 apart).
It did the same for all 159 Earth–Moon orbits generated by the project and all 169 three-body
orbits (largest miss 1.7e-9, limit 2e-8). All 169 stability labels agree. The
169-member family was regenerated from its single published starting orbit to
1.7e-10. The published parameters agree to 4.2e-11.

- Two limits had to be relaxed, and two other tests (`A6`, `C11`) were
  redesigned after missing their first limit. Nine JPL orbits exceed the first closure limit;
  34-digit arithmetic gives the same miss, so it comes from the published data.
  Four orbits exceed the first limit on the stability index (worst 1.8e-3); up
  to 2.4e-4 of that difference remains unexplained.
- 71 of the 400 rows pass below the surface of the smaller body, and 10 start
  there. They are solutions for point masses only.

**WP2.** The coordinate identities were proved symbolically. The regularised
Hamiltonian was checked exactly at 8 random rational points, not proved. The project's
equations match a separate derivation to rounding error, and its trajectories
follow REBOUND's IAS15 integrator to 1.9e-8 over 12 systems, including 30
switches between coordinate systems in mid-flight. Collisions in each of the
three pairs, one mass set and one geometry each, pass at bounded speed with
energy conserved. The outcome agrees to 5e-7 with averaged near-miss Newtonian
orbits. Those come from our own integrator, which was checked only by its energy.

**WP3.** In exact arithmetic the library of 285 declared functions contains only
75 independent ones, and exactly one combination of them is conserved: the
square of the total angular momentum, which is already known. The slowest
rate of change among all other combinations, scaled to unit spread (0.0506,
0.00817 and 0.186 on the three data sets), was reproduced. These values are at least 100,000 times larger than their numerical
uncertainty. That uncertainty, up to 7e-8, is the real detection limit, not the
stated threshold of 1e-10. Integrals planted as a test were flagged by the search's decision
functions; wrong force laws were not.

**WP4.** Starting from Newton's equations instead of the project's reduced
Hamiltonian, two loops around the orbit's singular points were followed in about
50-digit arithmetic for ten sets of masses. The resulting matrices do not
commute, by at least 10^37 times the estimated error. The step from Newton's
equations to the four equations used is a hand derivation, checked numerically
at those ten mass sets and not proved for all masses. That is the obstruction
WP4 claims. The same obstruction appears directly in the 18-dimensional spatial
equations and in the equations written in KS coordinates, for two sets of masses. Integrable comparison systems
raised no false alarm, though they are limited tests.

### Can the tests fail?

Yes. Seven kinds of tampering were tried on the replay tools, from one extra
space in a source file to one flipped gate verdict; all seven were refused,
while four untampered control runs were accepted. Reviewers also injected
dozens of faults into the independent checks. Most were caught. Most of those
that were not led to added or stricter checks; a few were judged harmless.

## Findings

Severity is judged by effect on an outside reader. **None changes a qualified
conclusion.**

| # | Finding | Severity | Status |
|---:|---|---|---|
| 1 | README said all locks verify. `WP1Q-v1` does not: seven legacy files changed after its release. A trace shows its calculation never loads them | Major | README corrected; automatic lock test added |
| 2 | Key campaigns refused to run on any computer but the author's (home folder and system build are compared). No outsider could repeat them | Major | Portable replay tool added; it changes no numerical test |
| 3 | 20 WP1 corpus rows labelled "southern" are northern orbits listed twice, so the corpus holds 380 orbits, not 400, and 8 of 80 holdout rows repeat orbits from the other splits. The project's saved copy of the NASA file already contains the duplicates | Major | Holdout re-scored without them: still passes 39 of 39 gates. The 20 true southern orbits, built by mirror symmetry, close to 5e-10; this adds little beyond the northern test |
| 4 | Six corpus orbits labelled "weakly unstable" are stable. The label follows noise in JPL's published index | Minor | Reported; no gate result changes |
| 5 | If WP3's search had met a true integral, a faulty consistency gate would have ended it as "invalid" | Major | Demonstrated. Corrected rule supplied and tested: planted integrals become candidates, the real data still give the null. The frozen campaign is unchanged |
| 6 | README credited WP1 with `dd_real`/`qd_real` integrators that do not exist. WP1's high-precision integrator is heyoka, at 224 bits | Major | Corrected |
| 7 | README's install steps left out JAX, so the project's own verification would fail (3 tests need it). The fuller install script had also stopped working: a newer `libc++` broke `numba` | Major | README corrected, library version pinned; tested from an empty environment |
| 8 | One paper needed by WP4 is no longer at its recorded address | Minor | Archived copies with the exact recorded hash are now used |
| 9 | Two WP3 tests passed only when other tests ran first | Minor | Fixed |
| 10 | Two legacy integrators are broken but were recommended: `Yoshida8Integrator` (neither symplectic nor high-order) and `AdaptiveSymplecticIntegrator` (wrong positions, reports success). No WP1–WP4 campaign uses either | Major | Correct replacement with tests added; guides now warn. Old files kept because they are hash-locked |
| 11 | Of 87 old tests that the project marks as known failures, 50 fail through real bugs in unused prototype code and 22 because the test itself is wrong. Several recorded reasons are incorrect | Minor | [Full review](legacy/QUARANTINE_REVIEW.md); corrected tests added; a patch is offered but **not applied** |
| 12 | Some WP3 and WP4 gates cannot fail, and some WP4 "theorem obligations" are fixed values or text searches, not calculations | Minor | Reported. The calculations behind them were checked independently; the group-theory and theorem steps were only read, by AI reviewers |
| 13 | User guides made superseded claims and contained code that does not run | Minor | Marked as historical |
| 14 | The WP1 propagator reports success even if its force function raises an error | Minor | **Open**: file is hash-locked. The final states of all 400 corpus rows were checked independently |
| 15 | WP4's definition of an admissible lifted family is stricter than its proof needs, so the KS-atlas statement covers a narrower class than a reader might assume. We know of no example of such a family, even for an integrable system, so the class may be empty | Minor | **Open**: needs a new campaign version. The spatial result is unaffected |
| 16 | "Holdout" data here are public or built by the project, and are not blind. For nine campaigns the lock and the holdout result first appear in the same commit, so the order rests on the project's own timestamps | Minor | Stated in README |
| 17 | WP2's own collision test covers only about 4e-11 time units and is never compared with a Newtonian orbit across the collision | Minor | The independent checks supply that comparison, over ±0.15 time units |
| 18 | The WP1 record understates how far the 169 orbits miss closure (scaled velocity 1.5e-10 recorded, 9.7e-10 found) | Minor | Reported; the limit is 2e-8 |
| 19 | WP2 code refuses some valid states because of a fixed 1e-12 tolerance: 9 of 12 after integration at a relative tolerance of 1e-10. It stops with an error and gives no wrong number | Minor | **Open**: file is hash-locked |
| 20 | A paper cited by WP4 (Boucher–Weil, author-hosted manuscript) appears to have a misprint: one matrix entry lacks a factor (m1+1). With it restored, the paper and the project agree | Note | Reported; the project uses only the paper's conclusion |

Frozen files were never edited. Fixes to them are offered separately or left
open for the owner.

## What remains untested or open

- **Not proofs.** WP1 and WP2 checks are numerical and finite: one period, and
  selected masses and collision geometries. WP4's error sizes are estimates, not
  rigorous bounds.
- **WP4 rests on the published Morales–Ramis theorem** and on written reasoning
  that should be read by a human expert.
- **WP1 components not checked independently:** the high-precision integrator,
  the project's own stability and correction code, and its catalogue
  generators. These were replayed only.
- **Replayed but not checked independently:** the first WP3 search (1,520
  functions; only its detection power was tested) and the older one-channel WP2
  campaigns (`WP2-UP` v1 and v2).
- **WP3's corrected rule** was written after the result was known. It is a
  repair, not a pre-registered campaign.
- **One hardware type.** All runs in this test used Apple silicon.
- **External review.** Two human reviewers and a replay on hardware outside the
  project are still needed.

## Final retest of the fixes

All fixes were applied to a new clone and tested in an environment built from
nothing with the README's instructions.

| Test | Before the fixes | After |
|---|---|---|
| Full test suite, slow tests included | 1,328 passed, 2 test files could not load, 79 known failures, 12 skipped | 1,529 passed, 0 failed, 79 known failures, 12 skipped |
| `reproduce.sh full`, Python 3.11 and 3.13 | not available | every outcome as published in this report |
| Setup check in a newly built environment | failed | passes |
| Frozen WP5 manuscript package, fast check | not run | passes |

- The first clean installation exposed one more fault (added to finding 7). After
  that fix, and after the new code was reformatted, the full suite, the `quick`
  mode in both environments, the tamper controls and 28 of the 40 replay stages
  were run again and passed. The other stages were not repeated.
- The 79 known failures are the expected failures of finding 11. They are still
  failures.
- Test files ran in separate processes to save time, not in one session.

## Appendix: numbers that differ on replay

| Where | Change | Why it does not matter |
|---|---|---|
| Three-body family, stability details | up to 1.5e-4 | Orbits are identical to the last bit; only an eigenvalue diagnostic moves with the linear-algebra library. All labels are unchanged |
| First WP3 search | one diagnostic 0.779 → 0.806; about 114,000 other values by less than 1e-6 relative | For the diagnostic, a cut-off falls inside a continuous run of values. Not used in the decision |
| Second WP3 search (superseded) | large, everywhere except the one candidate | That search let rounding noise into every value after the first (check `B7`). The candidate itself agrees as a function to 1.9e-14 |
| Final WP3 search | up to 4.4e-9 on values near 7,700 | Rounding. Same null, all gates unchanged |
| WP3 resolution, fitted scale | −7.498 → +7.498 | The overall sign of a solution is arbitrary |
| WP1 file hashes | differ | Two hashes cover a file container and one covers the changed stability diagnostics; the orbits are identical |
| WP1 and WP2 comparisons with REBOUND, Python 3.11 only | below 5e-11 | Different REBOUND version |

Machine-readable results are in [`results/`](results/).
