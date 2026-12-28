# Source `liliao_large`: the large catalogues of the Li & Liao group

Acquired 24 December 2026 from the public repository <https://github.com/sjtu-liao/three-body>
(branch `main`, head commit `b96b0193579a9952299d710ed616f529bb7cf898` of 15 Feb 2026).
Units everywhere: G = 1.

## README: counts

| what | number |
|---|---|
| files downloaded (MANIFEST.json) | 23: 5 orbit tables, 2 classification tables, 1 topological-sequence table, 3 code files, 2 small trained classifiers (5.4 MB each, not used), 2 paper PDFs, the repository README, 7 metadata snapshots (arXiv, Crossref, GitHub API) |
| files skipped | 2 trained regression models of 84 MB each (`roadmap/Model/case{1,2}_model.h5`, over the 20 MB limit) |
| distinct starting states, `load()` | **210,549** |
| `nonhier135445` | 135,445 planar, inertially periodic |
| `roadmap_case1` | 29,150 planar, periodic up to a rotation by 0.383160887655628 rad |
| `roadmap_case2` | 35,895 planar, periodic up to a rotation by 0.0105056462558377 rad |
| `spatial10059` | 10,059 three-dimensional, inertially periodic |
| `pianotrio` | 273, a view: every row is also in `spatial10059` (same ids) |

Stability information, by kind:

| kind | records |
|---|---|
| linear-stability flag S/U (letter in the file) | `nonhier135445`: 13,315 S, 122,130 U. `spatial10059`: 1,996 S, 8,063 U (`pianotrio` view: 97 S, 176 U) |
| linear-stability flag 1/0 (9th column) | `roadmap_case2`: 16,739 stable, 19,156 unstable |
| stability stated only collectively | `roadmap_case1`: no flag column; the paper says all are linearly stable and the classification table marks all 29,150 mass points `[1,0,0]`; the loader sets `linearly_stable = True` from that table |
| class "non-periodic" (no orbit, so no record) | 3,128 mass points (case 1) and 5,900 (case 2), only in `load_roadmap_classification(case)` |
| multipliers, eigenvalues, stability angles, Lyapunov exponents | **none in any file** |
| scale-invariant period, free-group word per record | none in any file (one word, `bABabaBAba`, is stated in the 2021 paper for the whole `nonhier135445` family and copied into `given`) |
| topological symbol sequence | `spatial10059`: 10,056 of 10,059 (3 are `NULL`); reduced sequence 10,051 (8 `NULL`). The meaning of the symbols 1, 2, 3 is not documented in anything I could read |
| names | `spatial10059`: `O_{n}(m3)`. 273 flagged `piano_trio`, 21 flagged `choreography_tableS2` |

The parametrisation of all five subsets is **CONFIRMED** numerically: every one of the
210,549 records closes after one stated period (details in "Numerical confirmation").

Things a user of these tables must know (each is explained below):

1. Digits printed are not digits correct: the roadmap tables print 16 digits but the orbits
   are converged only to a return distance of about 6e-11.
2. Double precision is not enough for the 3-D catalogue: round-off is amplified along the orbit
   so strongly that 190 orbits miss closure by more than 1e-6 (worst 5.7e-3) in double precision
   while closing to better than 5e-11 in 128-bit arithmetic, and a double-precision monodromy
   matrix can show a spurious unstable multiplier (12 of 99 sampled orbits contradicted their
   flag in double precision, none in 128-bit; worst spurious multiplier 2.23).
3. The flags of the planar catalogues refer to perturbations **in the plane** only.
4. In `roadmap_case1` and in the 3-D catalogue most orbits flagged stable have a multiplier
   pair extremely close to +1 (stability index within 1e-3 of the boundary value 2 in 21 of 50
   and 14 of 15 checked orbits; in 10 of the 15 three-dimensional ones equal to 2 within the
   accuracy of the data). The flag then rests on a tolerance that the authors do not state.
   `nonhier135445` and `roadmap_case2` are cleanly separated in the sample.
5. `spatial10059` lists 381 orbits more than once (379 twice, 2 three times: the same orbit
   from another starting phase and scale; 764 records, 383 of them redundant). In 3 of the 381
   groups the copies carry different flags.
6. `roadmap_case1` orbits are, to within 2e-9 ... 5e-5, three traversals of a shorter relative
   periodic orbit (period T/3, rotation (theta + 2 pi)/3).
7. In `spatial10059` the stated T is not always the minimal period: for 101 records the state
   has already returned at T/2 (86), T/3 (12) or T/4 (3).

## Files

Paths are relative to `data/raw/liliao_large/` (git-ignored; `python fetch.py` re-downloads
them from commit-pinned URLs and checks size and sha256 against MANIFEST.json).

| file | bytes | what it is |
|---|---|---|
| `non-hierarchical-3b-supplementary_data.txt` | 14,222,440 | 7 header lines, then 135,445 rows `m_1 m_2 m_3 x_1 v_1 v_2 T stability` |
| `roadmap/Data/case1_periodic_orbit.dat` | 3,935,250 | 29,150 rows, 8 columns, no header, CRLF line ends |
| `roadmap/Data/case2_periodic_orbit.dat` | 4,911,554 | 35,895 rows, 9 columns, no header, CRLF line ends |
| `roadmap/Data/case1_classification.dat` | 703,508 | 32,278 rows `m1 m2 c1 c2 c3` (one-hot class), shuffled by the authors |
| `roadmap/Data/case2_classification.dat` | 868,874 | 41,795 rows, same layout |
| `roadmap/Code/ANN_3body.py`, `Classify_orbit.py`, `Eval_3body.py` | 1,269 / 2,470 / 903 | the authors' Keras scripts; read as documentation of the columns, never executed |
| `roadmap/Model/case{1,2}_classify_model.h5` | 5,355,912 / 5,355,936 | trained classifiers; downloaded because under 20 MB; **not opened** |
| `initial-condition-of-3D-periodic-orbits.txt` | 1,469,464 | 6 header lines, then 10,059 rows `O_{n}(m3) z_0 v_x v_y v_z T stability` |
| `initial-condition-of-piano-trio-orbits-of-3D-three-body-problem.txt` | 40,724 | 6 header lines, then 273 rows, same layout |
| `topological-sequences-of-3D-periodic-orbits.txt` | 3,216,615 | 3 header lines, then 10,059 tab-separated rows `name, sequence, reduced sequence` |
| `paper/2021-SCPMA-3body.pdf`, `paper/2022-NA-3body.pdf` | 1,752,117 / 6,434,149 | the journal PDFs as distributed in the repository (primary sources read for this note) |
| `README.md` | 26,782 | the repository's description of all its data sets |
| `metadata/*` | | arXiv HTML of 2508.08568v1 (primary source for the 3-D sets), arXiv API record, three Crossref records, GitHub tree and commit listings |

Dates the files entered the repository (GitHub API, file history): the non-hierarchical table
26 May 2022, the roadmap data 5 May 2022, the 3-D table 13 Aug 2025, the topological sequences
15 Feb 2026.

## Papers (each checked against the page named)

1. **XiaoMing Li, XiaoChen Li, ShiJun Liao**, "One family of 13315 stable periodic orbits of
   non-hierarchical unequal-mass triple systems", *Science China Physics, Mechanics & Astronomy*
   **64**(1), 219511 (2021), published online 3 Dec 2020. DOI `10.1007/s11433-020-1624-7`
   (Crossref record and the PDF's own header agree). arXiv:2007.10184v1 (15 Jul 2020; the arXiv
   title reads "... of the non-hierarchical unequal-mass triple system"). Read in full from the
   repository PDF. Belongs to `nonhier135445`.
2. **Shijun Liao, Xiaoming Li, Yu Yang**, "Three-body problem - From Newton to supercomputer
   plus machine learning", *New Astronomy* **96**, 101850 (2022). DOI
   `10.1016/j.newast.2022.101850` (Crossref; arXiv record gives the same DOI).
   arXiv:2106.11010v2 (5 May 2022). Read in full from the repository PDF. Belongs to
   `roadmap_case1`, `roadmap_case2`.
3. **Xiaoming Li, Shijun Liao**, "Discovery of 10,059 new three-dimensional periodic orbits of
   general three-body problem", arXiv:2508.08568v1 (12 Aug 2025), read in full (arXiv HTML).
   The arXiv record gives the journal reference *Science China Physics, Mechanics & Astronomy*
   **69**(11), 119515 (2026) and DOI `10.1007/s11433-026-3056-8`; Crossref has that DOI under
   the title "Discovery of massive three-dimensional periodic orbits for the general three-body
   problem", same two authors, dated 23 Sep 2026. **The published version was not read**
   (the publisher's site answered HTTP 503 on 24 Dec 2026), so anything it adds, in particular
   a definition of the topological sequences, is unknown to this note. Belongs to
   `spatial10059`, `pianotrio`.

## Licence and terms of use

- The repository has **no licence file** (GitHub API: `license: null`) and its README states
  no terms of use. None stated.
- Paper 2 carries, on its first page: "This is an open access article under the CC BY license
  (http://creativecommons.org/licenses/by/4.0/)", and its data availability statement says:
  "The data and the code related to this paper can be seen in the website
  (https://github.com/sjtu-liao/three-body), including the trained ANN models of the two cases,
  all the periodic orbits found (also including those reported in Li and Liao (2017), Li et al.
  (2018, 2021)), the code to train the ANN and use the ANN to predict the periodic orbits, and
  the code to train the ANN for classifying the orbits."
- Paper 1's PDF carries "(c) Science China Press and Springer-Verlag GmbH Germany, part of
  Springer Nature 2020"; its arXiv version is under arXiv's non-exclusive distribution licence.
- Paper 3: arXiv v1 is marked CC BY 4.0 on its abstract page; Crossref lists CC BY-NC-ND 4.0
  for the published version.
- Consequence for this project: the raw files are kept out of git (`data/raw/` is ignored) and
  are re-fetched from the authors' repository by `fetch.py`; cite the three papers when the
  data are used.

## Parametrisation of the starting states

Body order is the source's (1, 2, 3) throughout. The source frames have zero total momentum but
the centre of mass is not at the origin; **the loader subtracts the centre of mass**, so
`q0`, `v0` are in the centre-of-mass frame with the centre of mass at rest at the origin.
(`rebuild_state(rec, num, com_frame=False)` returns the source's own placement.) The shift is a
pure translation and changes nothing else. `ic_strings` keeps every original decimal string.

### `nonhier135445` (convention tag `planar_collinear_x1_v1_v2`)

File header, verbatim: "The initial conditions and periods T of periodic orbits for the
non-hierarchical three-body problem in the case of r_1(0) = (x_1, 0), r_2(0) = (1, 0),
r_3(0) = (0, 0), r_1'(0) = (0, v_1), r_2'(0) = (0, v_2), r_3'(0) = (0, -(m_1*v_1 + m_2*v2)/m_3)
with the gravitational constant G = 1. The stability of periodic orbits can be linear stable (S)
or linear unstable (U)."

- Collinear start on the x axis, all velocities along y. Three free numbers x_1, v_1, v_2.
- Masses: m_3 = 1.000 always; m_1 from 0.800 to 1.100, m_2 from 0.700 to 1.200, step 0.001
  (135,445 of the grid points have an orbit; every (m_1, m_2) pair occurs once).
- T is the full period in the inertial frame (`relative_rotation = 0`; in 3,000 random records
  the state at T/k, k = 2..6, is never closer than 0.96 to the starting state). The paper remarks that
  "the periodic orbits might have nonzero angular momentum"; measured |L| ranges from 0 (equal
  masses) to 0.040. All energies are negative (-2.54 ... -1.92).
- Digits: 15 significant (`%.14e`) for x_1, v_1, v_2, T; masses are exact 3-decimal numbers.
- All orbits belong to one family; the paper gives its free-group word as `bABabaBAba`
  (10 letters) for the equal-mass seed x_1 = -0.372008640907423, v_1 = 1.21800411067968,
  v_2 = 0.4531080538336022, T = 7.53971451331772. The file's row for (1.000, 1.000) agrees with
  these to 12-13 digits (file: v_2 = 0.453108053833604, T = 7.53971451331775), and the three
  orbits of the paper's Table 1 agree with their file rows to about 1e-13. So the last two
  printed digits are not reproducible between the paper and the file.
- Records with m_2 = m_3 = 1.000 have an extra symmetry (the configuration recurs at T/2 with
  bodies 2 and 3 exchanged); no other sub-period was found in 3,000 random records.

### `roadmap_case1`, `roadmap_case2` (same tag, plus `theta`)

The data files have no header. Columns were identified from the authors' scripts
(`ANN_3body.py`: columns 0-1 are the inputs (m_1, m_2), columns 3-6 the four outputs) and from
the paper ("we should determine four unknown physical variables x_1, v_1, v_2 and the period
T"), and confirmed by the paper's two seed orbits, which are rows of the files to all 16 digits:

| column | meaning |
|---|---|
| 1, 2, 3 | m_1, m_2, m_3 (m_3 = 1.0000 always) |
| 4, 5, 6 | x_1, v_1, v_2 in the same collinear convention as above: r_1 = (x_1, 0), r_2 = (1, 0), r_3 = (0, 0), velocities (0, v_1), (0, v_2), (0, -(m_1 v_1 + m_2 v_2)/m_3) |
| 7 | T, the (relative) period |
| 8 | theta, the rotation angle of the frame over one period: 0.3831608876556280 in every row of case 1, 0.01050564625583770 in every row of case 2 |
| 9 (case 2 only) | stability flag: 1 = linearly stable (16,739 rows), 0 = unstable (19,156 rows) |

- **Periodic only up to a rotation.** The paper: "these orbits are periodic in a rotating frame
  of reference, say, the frame of coordinates rotates an angle theta_T in the corresponding
  period T", and in its appendix "x(T, y) - P(theta) y = 0, where P(theta) is the rotation
  matrix". What the paper does not say, and the numerics settle: the rotation is
  **counter-clockwise by +theta about the centre of mass**,
  `x_i(T) - c = R(+theta) (x_i(0) - c)`, `v_i(T) = R(+theta) v_i(0)`,
  `R(a) = [[cos a, -sin a], [sin a, cos a]]`. (About the source's origin, body 3, the relation
  cannot hold: the centre of mass is at rest and not at the origin.) The loader sets
  `relative_rotation = +theta`. Alternatives fail by many orders of magnitude, see below.
- Masses: case 1, m_1 0.10 ... 1.19 and m_2 0.23 ... 3.87 in steps of 0.01; case 2,
  m_1 0.1 ... 27.4 and m_2 0.1 ... 37.9 in steps of 0.1. One orbit per (m_1, m_2).
- Digits: 16 significant (`%.15e`); masses 4 decimals. **Accuracy is lower than the digits:**
  the authors accept an orbit when its return distance is below 1e-10, and that is what the
  files contain (closure 4e-11 ... 9e-11 for every row, the same in 128-bit arithmetic).
- Family: the paper calls both seeds "BHH satellite" orbits of the equal-mass problem and says
  all continued orbits "have the same family name". No word or sequence is given.
- The flag in column 9 is joined to the classification table by (m_1, m_2): the 16,739 rows
  with flag 1 are exactly the rows classed `[1,0,0]` and the 19,156 with flag 0 exactly those
  classed `[0,1,0]`; the paper defines `[1,0,0]`, `[0,1,0]`, `[0,0,1]` as "stable periodic
  orbits, unstable periodic orbits and non-periodic orbits". "Non-periodic" means a mass point
  where the authors' search produced no periodic orbit of this family; such points have no
  starting state and are not records.
- Angular momentum is non-zero (|L| up to 1.37 in case 1, up to 47 in case 2). Energies negative.
- **Case 1 is nearly a triple cover.** In 29,149 of the 29,150 case-1 records the state at T/3
  equals the state at 0 up to a rotation (for the 97 rows with m_2 = m_3 already at T/6 with
  bodies 2 and 3 exchanged), with a mismatch between 2e-9 and 5e-5 (median 2e-8); the rotation
  angle at T/3 is (theta + 2 pi)/3 = 2.2221 rad. The match is not exact to the accuracy of the
  data (closure at T is 6e-11), so either these are genuine satellites lying very close to
  three traversals of a shorter orbit, or the shorter orbit is the true one and the published
  starting state is off by about 1e-8 in the direction that the closure condition at T hardly
  constrains. I did not decide between the two. Either way the multipliers over T are close to
  cubes of the multipliers of the shorter orbit, and one multiplier pair over T sits very close
  to +1 (see below). Case 2 shows no sub-period (3,000 random records).

### `spatial10059`, `pianotrio` (convention tag `spatial_isosceles_z0_vx_vy_vz`)

File header, verbatim (TeX markup as in the file): "The initial positions of the three bodies
are as follow: $\bm{r}_1 = (-1, 0, 0)$, $\bm{r}_2=(1, 0, 0)$ and $\bm{r}_3 = (0, 0, z_0)$. Their
initial velocities are as follow: $\bm{v}_1 = (v_x, v_y, v_z)$, $\bm{v}_2 = (v_x, v_y, -v_z)$
and $\bm{v}_3 = (-(m_1+m_2)v_x/m_3, -(m_1+m_2)v_y/m_3, 0)$, where $m_1=m_2=1$. Linear stability
of periodic orbits: S (linearly stable), U (linearly unstable)."

- Isosceles start: bodies 1 and 2 at (-1, 0, 0) and (+1, 0, 0), body 3 on the z axis at height
  z_0. Four free numbers z_0, v_x, v_y, v_z. Total momentum zero.
- Masses: m_1 = m_2 = 1; m_3 is read from the name `O_{n}(m3)`, one decimal, 0.1 ... 2.0
  (20 values; 1,504 orbits have m_3 = 1.0). n numbers the orbits of one m_3 by increasing T.
- T is a period in the inertial frame; the paper defines a periodic orbit by
  `|X(T) - X(0)| = 0` with X all positions and velocities, accepted below 1e-10.
  `relative_rotation = 0`. T ranges from 3.95 to 206.2.
- **T is not always the minimal period.** For 101 of the 10,059 records the state has already
  returned to the starting state (same frame, same labels, to better than 1e-5 in double
  precision) at T/2 (86 records), T/3 (12) or T/4 (3): the row describes two, three or four
  traversals of a shorter orbit. For 13 of them the once-traversed orbit is itself another row
  of the table; in one such pair the flags conflict (`O_{401}(0.9)`, the multiple cover, is S
  while `O_{35}(0.9)` is U, which cannot both be right). Ids and multiplicities:
  `extra_checks.json` (`ids_with_T_a_multiple_of_a_shorter_inertial_period`). The loader
  reports T as given. Over a k-fold cover the multipliers are k-th powers of those of the
  shorter orbit.
- Digits: 15 significant. The paper's Table S2 prints the same numbers to 11 digits; its 21
  rows agree with the file (values and flags).
- Angular momentum is non-zero (|L| from 6e-5 to 2.38) and lies in the x-y plane of the
  starting frame. Energies negative.
- `pianotrio`: the 273 rows of the second file are, string for string, rows of the first file.
  The paper describes piano-trio orbits as having m_3 != 1, but 38 of the 273 rows have
  m_3 = 1.0; they are kept as the file gives them. `given["piano_trio"]` marks the 273 in
  `spatial10059`.
- `given["choreography_tableS2"]` marks the 21 orbits named in Table S2 of the arXiv paper
  (all three bodies on one curve, m_3 = 1.0; 12 flagged S, 9 U). The names are typed into
  `loader.py`; the repository has no file for them.
- Symmetry census (extra_checks.json): 2,950 of the 10,059 orbits repeat their configuration,
  up to a rotation or reflection and possibly with equal bodies exchanged, already at T/k for
  some k in 2..6 (double precision, tolerance 1e-4; T/2 with bodies 1, 2 exchanged: 1,563;
  T/2 unexchanged: 823). All 21
  choreographies show a cyclic exchange at T/3 or T/6 and 268 of the 273 piano-trios the 1-2
  exchange at T/2 or T/6, which supports those two labels.
- **Duplicates.** Apart from the multiple covers, 381 groups (379 pairs, 2 triples; 764 records) share T|E|^(3/2),
  |L||E|^(1/2), <I>E^2 and <r_12>|E| (relative spread: median 1e-11, worst 2e-6, double
  precision; <.> is the average over one period, I the moment of inertia). This is what one
  expects if the same orbit (or its mirror image) was entered from two different instants at
  which it has the isosceles form, each time rescaled to r_12 = 2. So the catalogue
  holds at most 9,676 distinct orbits by this test (9,663 if the 13 multiple covers of listed
  orbits are also discounted), not 10,059. Lists: `validation_full.json`
  (`scale_invariant_duplicate_groups`) and `duplicate_check.json`. The loader keeps all rows.
- Topological sequences: strings over the symbols 1, 2, 3 (length up to 546) and a "reduced"
  form such as `(12)^2`. The arXiv version says that the topological classification of 3-D
  orbits is an open question and does not define these sequences; the table was added to the
  repository in Feb 2026. Copies of the same orbit (previous item) have identical reduced
  sequences in only 224 of 381 groups, so the reduced form is not a canonical invariant of the
  orbit as it stands (it depends at least on the starting phase).

## What "stable" means in each paper

| subset | criterion as stated by the authors | what is not stated |
|---|---|---|
| `nonhier135445` | "We employ a theorem proved by Kapela and Simo [Nonlinearity 20, 1241 (2007)] to determine the linear stability of periodic orbits of the three-body problem through the monodromy matrix": with the centre of mass fixed the planar problem has an 8 x 8 monodromy matrix A; alpha = trace A, beta = sum_{i<j} (a_ii a_jj - a_ij a_ji); T_1, T_2 are the roots of T^2 - (alpha - 4) T + beta - 4 alpha + 8 = 0; if the discriminant is positive and \|T_1\| < 2, \|T_2\| < 2 "then all eigenvalues of the monodromy matrix A are on the unit circle". | precision of the variational integration; any tolerance on \|T\| < 2; and the paper says "the periodic orbits and the stability analysis we have reported here are two-dimensional", i.e. **perturbations out of the plane are not tested** |
| `roadmap_case1/2` | "We employ a theorem given by Kapela and Simo (2007) to determine the linear stability of periodic orbits of three-body problem through the monondromy matrix" (same test; for these relative periodic orbits presumably in the rotating frame). "all relatively periodic orbits for the first case ... are linearly stable. For the second case ... there are 16 739 linearly stable periodic orbits among the 35 895". | as above; planar perturbations only |
| `spatial10059` | "The linear stability of periodic orbits is evaluated by Floquet theory. To compute the monodromy matrix, we integrate the variational equations along periodic orbit. When all eigenvalues of the monodromy matrix lie on the unit circle, the periodic orbit is linearly stable." | precision; the tolerance on "on the unit circle" (some tolerance is unavoidable: 12 of the 18 multipliers are exactly 1 with Jordan blocks) |

So every flag in this source is **linear (Floquet) stability at an unstated precision and
tolerance**; none is a statement about invariant tori or long-time behaviour, and the planar
ones are silent about the third dimension.

### Spot check of the flags (validate.py, pass B; not a ground-truth labeller)

Method: monodromy matrix M from the first-order variational equations in 128-bit arithmetic
(tolerance 1e-26), state rebuilt from the original strings; for relative periodic orbits
R(-theta) M. The trivial multipliers are removed analytically through power sums (planar:
1 four times and exp(+-i theta) twice each from the centre of mass; spatial: 1 twelve times),
which leaves 2 (planar) or 3 (spatial) indices T_k = lambda_k + 1/lambda_k. "Computed stable"
means all T_k real and strictly inside (-2, 2); the margin is min(2 - |T_k|).

Results on the sample of `validation.json` (seed 20261224). A comparison is called
"undecided" when |margin| <= 1e-7, which is finer than the published digits can resolve.

| subset | orbits with a 128-bit monodromy matrix | agree with flag | disagree | undecided | margin of orbits flagged stable | margin of orbits flagged unstable |
|---|---|---|---|---|---|---|
| `nonhier135445` | 50 (6 S, 44 U) | 50 | 0 | 0 | 0.068 ... 0.54 | -15 ... -0.22 |
| `roadmap_case1` | 50 (all stable) | 50 | 0 | 0 | 1.5e-7 ... 1.9e-2 (21 of 50 below 1e-3) | - |
| `roadmap_case2` | 50 (22 stable, 28 unstable) | 50 | 0 | 0 | 1.9e-3 ... 2.6e-2 | -14 ... -1.9e-3 |
| `spatial10059` + `pianotrio` | 28 distinct (15 S, 13 U) | 18 | 0 | 10 | -1.3e-8 ... 5.0e-3 (14 of 15 below 1e-3) | -37 ... -4.7e-6 |

- The planar flags are reproduced on all 150 sampled orbits (also in double precision).
- 3-D: the 28 orbits are every 6th sampled record plus all 12 sampled orbits for which the
  double-precision result contradicted the flag, so they are **not a random sample** (they
  over-represent delicate cases). All 13 flagged U have an index outside (-2, 2). Of the 15
  flagged S, 5 are stable with margins between 1.6e-7 and 5.0e-3 and 10 have one index equal to
  2 to within 1.3e-8 (9 of them to within 5e-10), which is at the accuracy of the published
  data: undecidable. No decided contradiction was found.
- In **all 28** three-dimensional orbits one of the three indices lies within 0.42 of +2, in 16
  within 1e-3 and in 9 within 1e-9. I have no explanation for this; it means one multiplier
  pair sits at or next to +1, and for at least a third of the catalogue the S/U decision rests
  on a tolerance. From the cases above, the authors' effective tolerance on | |lambda| - 1 |
  would lie between about 1e-4 (largest excess still flagged S: index 2 + 1.3e-8) and 2e-3
  (smallest excess flagged U: index 2 + 4.7e-6). That is my inference from 28 orbits, not a
  statement by the authors.
- **Double precision misleads for the 3-D set.** With the same method in double precision 12 of
  the 99 distinct sampled 3-D orbits (all flagged S) came out unstable, one with a multiplier
  of 2.23 (`O_{371}(0.8)`; in 128-bit arithmetic its indices are -0.111, 1.786 and 2 to within
  5e-10). All 12 are stable or undecided in 128-bit arithmetic.
- Independent consistency test of the 3-D flags: the catalogue lists 381 orbits more than once
  (see "Duplicates"); the copies must have the same stability. In 3 of the 381 groups they do
  not (`O_{221}(0.4)` S / `O_{191}(0.4)` U; `O_{287}(0.4)` S / `O_{314}(0.4)` U;
  `O_{45}(1.8)` S / `O_{61}(1.8)` U), and one multiple cover is flagged S while its
  once-traversed orbit is flagged U (`O_{401}(0.9)` / `O_{35}(0.9)`). So at least 4 flags of
  the 3-D table are wrong or tolerance-dependent; which member is right was not determined.

## Numerical confirmation of the parametrisation (validate.py)

Integrator: heyoka `taylor_adaptive`, tolerance 1e-18, double precision (pass A); the same in
128-bit reals with tolerance 1e-26 (pass B and the re-checks). Closure error = largest absolute
difference over all position and velocity components between the state at T, rotated back by
`relative_rotation` about the centre of mass, and the state at 0.

**What "small" means here.** The tables give 15 or 16 significant digits, so the starting state
and T are rounded at about 5e-16 ... 5e-15. One period maps a starting error e to about
||M|| e, with ||M|| the 2-norm of the monodromy matrix (measured on the sample: 30 ... 120 for
the roadmap sets, 5e2 ... 2.4e4 for `nonhier135445`, 1e2 ... 2.3e4 for the spatial set). On top of the rounding
comes the authors' own stopping rule for Newton's method (return distance below 1e-12 in paper
1, below 1e-10 in papers 2 and 3). A correctly read table must therefore close to roughly
1e-13 ... 1e-9. A wrongly read table (wrong sign or centre of the rotation, wrong column order,
half period, wrong velocity of body 3) misses by 1e-3 ... 1. The pass threshold is 1e-6, in
128-bit arithmetic where double precision is not enough. In double precision a third effect
enters for the long spatial orbits: round-off made during a close approach is amplified by the
rest of the orbit, by far more than ||M||.

Sample (first 5, last 5 and 40 random records per subset, seed 20261224; `validation.json`):

| subset | sampled | closure, double: median / max | closure, 128-bit: median / max | energy drift, double (max) | angular-momentum drift, double (max) |
|---|---|---|---|---|---|
| `nonhier135445` | 50 | 3.7e-12 / 1.9e-9 | 5.8e-13 / 8.1e-12 | 2e-11 | 5e-15 |
| `roadmap_case1` | 50 | 6.1e-11 / 8.5e-11 | 6.1e-11 / 8.5e-11 | 3e-15 | 2e-15 |
| `roadmap_case2` | 50 | 7.4e-11 / 9.1e-11 | 7.4e-11 / 9.1e-11 | 2e-13 | 4e-14 |
| `spatial10059` | 50 | 6.0e-10 / 3.4e-7 | 2.7e-13 / 2.9e-11 | 4e-9 | 4e-14 |
| `pianotrio` | 50 | 6.9e-11 / 4.2e-7 | 2.4e-13 / 3.1e-11 | 5e-9 | 5e-14 |

All five subsets: **CONFIRMED**. In 128-bit arithmetic the closure error of `nonhier135445`
and of the spatial orbits is 0.05 times (median; at most 6 times) the rounding estimate
5e-15 (||M|| + 1), i.e. the published digits are all that limits it. For the two roadmap sets
it is 120 to 420 times that estimate and the same in both arithmetics: there the authors'
stopping rule (1e-10) is the limit, not the 16 printed digits.

Whole catalogue (`python validate.py --only-all`; `validation_full.json`), double precision,
then 128-bit re-integration of every record above 1e-6:

| subset | records | median | 99th pct | max (double) | above 1e-6 (double) | max of those in 128-bit | not closing |
|---|---|---|---|---|---|---|---|
| `nonhier135445` | 135,445 | 3.8e-12 | 3.8e-9 | 5.6e-6 | 41 | 7.1e-12 | **0** |
| `roadmap_case1` | 29,150 | 6.0e-11 | 7.8e-11 | 8.7e-11 | 0 | - | **0** |
| `roadmap_case2` | 35,895 | 7.2e-11 | 9.0e-11 | 9.2e-11 | 0 | - | **0** |
| `spatial10059` | 10,059 | 4.3e-10 | 2.1e-6 | 5.7e-3 | 190 | 4.7e-11 | **0** |
| `pianotrio` | 273 | 7.0e-11 | 1.6e-7 | 3.8e-7 | 0 | - | **0** |

- No record fails to close. The 41 + 190 records that miss 1e-6 in double precision are
  round-off cases: in 128-bit arithmetic, from the same 15 digits, they close to 6e-14 ... 5e-11.
  Example: `O_{119}(1.2)` 5.7e-3 in double, 1.1e-13 in 128-bit. In `nonhier135445` they are all
  flagged U (stable orbits there close to 1.7e-10 or better in double).
- The two roadmap sets close to a narrow band just under 1e-10, the authors' stopping rule.
- Energy over one period in double precision is conserved to 9e-8 (`nonhier135445`, worst),
  6e-15 and 4e-13 (roadmap), 9e-5 (`spatial10059`, worst, a round-off case); angular momentum
  to 1e-13 or better in the sample.
- Rotation convention of the roadmap sets, sample of 50 each, closure error under the
  alternatives (min / median / max):

  | convention | case 1 | case 2 |
  |---|---|---|
  | adopted: +theta about the centre of mass | 3.6e-11 ... 8.7e-11 (all records) | 3.7e-11 ... 9.2e-11 (all records) |
  | +theta about the source's origin (body 3) | 5.3e-3 / 8.7e-2 / 0.24 | 1.6e-4 / 7.9e-3 / 2.8e-2 |
  | no rotation | 0.47 / 0.54 / 0.73 | 1.4e-2 / 3.4e-2 / 4.4e-2 |
  | -theta about the centre of mass | 0.87 / 1.00 / 1.35 | 2.8e-2 / 6.9e-2 / 8.7e-2 |

- Minimality of T (`extra_checks.json`): `nonhier135445` and `roadmap_case2`, none of 3,000
  random records returns at T/k (k = 2..6); `spatial10059`, 101 records do (see above), the
  other 9,958 do not; shorter *relative* periods exist as described above (case 1; symmetric
  spatial orbits; rows with two equal masses).

## Loader

`loader.py` (standard library only, no network): `load(subset)` for `nonhier135445`,
`roadmap_case1`, `roadmap_case2`, `spatial10059`, `pianotrio`; `load()` returns the four
disjoint subsets (210,549 records); `iter_records(subset)` streams; `rebuild_state(rec, num)`
rebuilds masses, positions, velocities, T and theta from the original strings with any number
type (`fractions.Fraction`, `mpmath.mpf`, heyoka `real`, ...); `load_roadmap_classification(case)`
returns the mass-plane classification including the non-periodic points.
Ids: `liliao_large:<subset>:<m1>_<m2>` with the mass strings of the file, or
`liliao_large:spatial10059:O<n>_m3=<m3>`; `pianotrio` records carry the `spatial10059` id.
Memory: about 2.6 kB per record; `load("nonhier135445")` 0.35 GB, `load()` 0.9 GB.

## Reproduce

```
python data/liliao_large/fetch.py              # raw files, checked against MANIFEST.json
python data/liliao_large/loader.py             # counts per subset
python data/liliao_large/validate.py --only-all   # every record, closure   -> validation_full.json
python data/liliao_large/validate.py           # sample, passes A and B     -> validation.json
python data/liliao_large/extra_checks.py       # sub-periods, multiple covers -> extra_checks.json
python data/liliao_large/duplicate_check.py    # duplicate groups (needs validation_full.json)
```

Environment used: the investigation's `.env` (Python with heyoka 7.15.0, numpy 2.5.5, mpmath
1.4.1), Apple M4 Pro. The 128-bit passes need heyoka built with multiprecision (`heyoka.real`).

## Not done, not verified

- The published (2026) version of paper 3 was not read.
- The meaning of the symbols in the topological sequences is unknown.
- The flags were spot-checked on a sample, not recomputed for the catalogue; out-of-plane
  stability of the planar orbits was not computed.
- The trained models were not opened; the authors' scripts were not run.
- Whether case-1 orbits are exact triple covers or close satellites was not decided.

## Note added 25 December 2026: sealed files

Added without changing the text above (`notes/11_completeness_review.md`, finding 2).
`validation.json`, `validation_full.json` and `extra_checks.json` were moved to `data/liliao_large/sealed/`, because they hold stability data of lock-box subsets (tier
`"lockbox"` in `rfi.catalog.TIERS`). At the old paths lie stripped copies: every record and
every summary of a lock-box subset is removed, the rest is unchanged. A key cited above that
belongs to a lock-box subset now exists only in the sealed original, which may not be opened
before the opening of that subset. Some lines above state stability results of lock-box
subsets in words; `data/SEALED_FILES.md` section 6 lists the line numbers known so far. The
table of sealed files, the rule and the state of the scripts are in `data/SEALED_FILES.md`.
`duplicate_check.json` has been in `data/liliao_large/sealed/` since 24 December; its open counterpart,
record ids only, is `data/liliao_large/duplicate_groups_ids.json`. `validate.py` now covers the
development-tier subsets only, `extra_checks.py` no longer reads the source's flag, and
`duplicate_check.py` refuses to start outside an authorised opening.
