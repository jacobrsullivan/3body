# liliao_planar: provenance

Planar periodic orbits of the Newtonian three-body problem found by Xiaoming Li, Shijun Liao and
co-workers (Shanghai Jiao Tong University), taken from their public repository
<https://github.com/sjtu-liao/three-body>, pinned to commit
`b96b0193579a9952299d710ed616f529bb7cf898` (head of `main` on the day of retrieval; commit dated
2026-02-15). Retrieved 2026-12-24. Units: G = 1.

## At a glance

| Item | Count |
|---|---|
| Files downloaded (see `MANIFEST.json`) | 14: 6 catalogue tables, 1 README, 3 repository listings, 3 journal PDFs, 1 arXiv source archive |
| Records (starting states) | **2,360** = 695 (`equal695`) + 1,349 (`unequal1349`) + 316 (`freefall316`) |
| Records with a free-group word | 2,360 |
| Records with class label and word length L_f | 2,044 (not given for free-fall orbits) |
| Records with scale-invariant period T\* = T\|E\|^(3/2) | 2,044, three decimals (not given for free-fall orbits) |
| Records with syzygy sequence | 0 |
| Records with a stability class **in the repository** | **0** |
| Records with monodromy eigenvalues (Floquet multipliers) | 0 |
| Records with stability class S/M/U, typed in from Table 1 of the 2018 paper | 6 (1 S, 3 M, 2 U), all in `unequal1349` |
| ... of these with a winding number ν1 / ν2 / exponent μ | 4 / 1 / 5 |
| Records whose stability exists in a file that is **not** in this folder | 1,349 (`unequal1349`): 23 S, 545 M, 781 U; see "Stability information" |
| Records integrated in `validation.json` | 120 (40 per subset); all 120 confirmed periodic |

Main points for users of this source:

1. The numbers live in the `*-pictures.md` files of the repository, not in the
   `*-free-group-word.md` files (those hold only the words). The directories `data/`,
   `unequal-mass-data/` and `free-fall-data/` hold only PNG pictures (1,390 + 2,698 + 632), so
   nothing was downloaded from them.
2. The repository gives **no stability information** for these three catalogues. The only
   stability data for them are in the journal supplement of the unequal-mass paper, which is not in
   the repository and is not in this folder.
3. Every number has 10 decimals, but for `equal695` and `unequal1349` the last digits are **not**
   all those of the exact periodic orbit. The published state returns to itself within about 2e-8
   to 4e-8 (median; worst seen 1.4e-5). The exact orbit is typically within one unit of the 10th
   decimal in v1 and v2 (up to 1e-7 away in a minority) but typically 4e-9, and up to 1e-5, away
   in T. Refine with Newton's method before any high-precision work. `freefall316` is good to all
   ten decimals.
4. **Double precision is not enough** to integrate many of these orbits: they pass through very
   close approaches. Use multiprecision (or a regularised formulation).

## Files

All under `data/raw/liliao_planar/` (git-ignored). `MANIFEST.json` has URL, bytes, SHA-256 and UTC
retrieval time of each. `fetch.sh` downloads them again and rebuilds the manifest.

| File | What it is |
|---|---|
| `three-body-pictures.md` | `equal695`: HTML table, one row per orbit: class and number, v1, v2, T, T\*, L_f, two picture links |
| `three-body-free-group-word.md` | `equal695`: class and number, free-group word |
| `three-body-unequal-mass-pictures.md` | `unequal1349`: class, number and m3, v1, v2, T, T\*, L_f, two picture links |
| `three-body-unequal-mass-free-group-word.md` | `unequal1349`: class, number and m3, free-group word |
| `free-fall-3b-pictures.md` | `freefall316`: F_i(m1,m2,m3), x, y, T, two picture links |
| `free-fall-3b-free-group-word.md` | `freefall316`: F_i(m1,m2,m3), free-group word |
| `README.md` | repository README: description, list of papers, links |
| `repo_tree_recursive.json` | GitHub listing of every file at the pinned commit (4,807 entries, not truncated) |
| `repo_commits_main.json`, `repo_metadata.json` | last commits of `main`; repository metadata (licence field) |
| `papers/2017-SCPMA-3body.pdf`, `papers/2018-PASJ-3body.pdf`, `papers/2019-NA-3body.pdf` | the three journal papers, as distributed by the authors in the same repository (folder `paper/`) |
| `arxiv/arXiv-1709.04775v1.tar.gz` | TeX source of the arXiv version of the unequal-mass paper; holds an independent copy of the tables (used by `crosscheck_arxiv.py`) |

The first task description named the `*-free-group-word.md` files as the catalogues. They contain
no numbers. The three `*-pictures.md` files were added because they are the only place in the
repository where the starting values and periods of these orbits are written.

## Papers

Bibliographic data below were confirmed on 2026-12-24 against the Crossref API
(`api.crossref.org/works/<doi>`) and the arXiv API (`export.arxiv.org/api/query`), not recalled.

| Subset | Paper |
|---|---|
| `equal695` | XiaoMing Li and ShiJun Liao, "More than six hundred new families of Newtonian periodic planar collisionless three-body orbits", *Science China Physics, Mechanics & Astronomy* **60** (12), 129511 (published 2017-09-11). DOI 10.1007/s11433-017-9078-5. arXiv:1705.00527 (latest version v4). |
| `unequal1349` | Xiaoming Li, Yipeng Jing and Shijun Liao, "Over a thousand new periodic orbits of a planar three-body system with unequal masses", *Publications of the Astronomical Society of Japan* **70** (4), 64 (published 2018-05-21). DOI 10.1093/pasj/psy057. arXiv:1709.04775 (v1 only; its title is "The 1223 new periodic orbits of planar three-body problem with unequal mass and zero angular momentum"). |
| `freefall316` | Xiaoming Li and Shijun Liao, "Collisionless periodic orbits in the free-fall three-body problem", *New Astronomy* **70**, 22-26 (issue date 2019-07; online 2019-02-01 according to the PDF). DOI 10.1016/j.newast.2019.01.003. arXiv:1805.07980 (v1; its abstract reports 234 orbits, the journal version and the repository 316). |

## Licence and terms of use

- Repository: **none stated.** There is no LICENSE file in the listing, the GitHub API reports
  `"license": null`, and the README contains no licence, copyright or terms-of-use statement.
  Without a licence the default is that the authors keep all rights; the tables are used here as
  published scientific data, with citation, and are not redistributed (the raw folder is
  git-ignored).
- Journal PDFs (first-page statements, quoted): "© Science China Press and Springer-Verlag Berlin
  Heidelberg 2017"; "© The Author(s) 2018. Published by Oxford University Press on behalf of the
  Astronomical Society of Japan. All rights reserved. For permissions, please e-mail:
  journals.permissions@oup.com"; "© 2019 Published by Elsevier B.V."

## Parametrisation of the starting states

Derived from the header of each table file and from the papers, then confirmed numerically (next
section).

### `equal695` and `unequal1349` ("isosceles collinear configuration")

Header of the table files (quoted): "Body mass: m1 = m2 = 1", "Newton's gravitational constant:
G = 1", "Initial positions: (-1, 0), (1, 0), (0, 0)", "Initial velocities: (v1, v2), (v1, v2),
(-2v1/m3, -2v2/m3)" (for the equal-mass file: "m1 = m2 = m3 = 1" and "(-2v1, -2v2)").
Paper (PASJ 2018, eq. 2): r1(0) = (x1, x2) = -r2(0), r3(0) = (0, 0), ṙ1(0) = ṙ2(0) = (v1, v2),
ṙ3(0) = -(m1 + m2)/m3 ṙ1(0).

So, with body index k = 1, 2, 3:

| | position | velocity | mass |
|---|---|---|---|
| body 1 | (-1, 0) | (v1, v2) | 1 |
| body 2 | (+1, 0) | (v1, v2) | 1 |
| body 3 | (0, 0) | (-2 v1/m3, -2 v2/m3) | m3 |

- **The columns `v1`, `v2` are the x and y components of the velocity of body 1** (which is also
  the velocity of body 2). They are not the speeds of two different bodies.
- m3 = 1 in `equal695`; m3 is one of 0.5, 0.75, 2, 4, 5, 8, 10 in `unequal1349` (565, 401, 237, 85,
  35, 17, 9 orbits), written in brackets after the orbit name.
- Centre of mass at the origin, total momentum zero, angular momentum zero: all exact by
  construction (checked on all records, `static_checks.json`).
- `T` is the full period in the inertial frame. The orbit closes without any rotation:
  `relative_rotation = 0.0`.
- `T*` = T |E|^(3/2), E = kinetic + potential energy (table header). Printed with 3 decimals.
- `L_f` = number of letters of the free-group word.
- Class label, e.g. `I.A`: I or II = geometric symmetry of the curve on the shape sphere (I:
  reflection symmetries about two orthogonal axes; II: central symmetry about one point);
  A, B, C, D = symmetry of the word under letter exchanges (A: a↔A and b↔B; B: a↔b and A↔B;
  D, new in the 2018 paper: a↔B and b↔A; C: none of these). The superscript "i.c." means
  "isosceles collinear". The number is a running index inside the class (and inside m3).
- How the authors found the orbits (2017 paper, section 2; 2018 paper, section 2): grid search
  over (v1, v2) in [0,1]², then Newton-Raphson, with the position of body 1 allowed to move away
  from (-1, 0); "A periodic orbit is found when the level of the return proximity function is
  less than 10^-6", where that function measures only body 1's position and velocity. The result
  was then rescaled and rotated so that body 1 sits at (-1, 0). This is why the published 10
  decimals are not all exact (see "Numerical confirmation").

### `freefall316` (zero initial velocities)

Header of the table files (quoted): "Body mass: m1, m2, m3", "G = 1", "Initial positions:
(-0.5, 0), (0.5, 0), (x, y)", "Initial velocities: (0,0), (0,0), (0,0)", "T is the period".

| | position (source frame) | velocity | mass |
|---|---|---|---|
| body 1 | (-0.5, 0) | (0, 0) | m1 |
| body 2 | (+0.5, 0) | (0, 0) | m2 |
| body 3 | (x, y) | (0, 0) | m3 |

- The masses are written in the orbit name F_i(m1,m2,m3). Nine mass triples: (1,1,1) 30 orbits,
  (1,0.8,0.8) 29, (1,0.8,0.6) 69, (1,0.8,0.4) 44, (1,0.8,0.2) 32, (0.6,0.8,1) 30,
  (1,0.412,0.267) 15, (0.393,0.288,0.662) 19, (1,0.1,0.01) 48. Same counts as Table 1 of the paper.
- **The source frame does not have the centre of mass at the origin** (it is at rest, somewhere
  inside the triangle). `loader.py` shifts the positions so that it is; the unshifted values are
  kept in `ic_strings` and in `given["q0_source_frame"]`; `load(..., com_frame=False)` keeps the
  source frame.
- `T` is the full period. These are "brake" orbits: paper, section 3: "All bodies of these
  periodic orbits have zero velocities at time t = T/2 ... After t = T/2, the three bodies will go
  back to the initial positions along the original trajectories." Confirmed numerically: at T/2
  the largest speed is below 1.4e-7 in every tested orbit and the positions differ from the
  starting ones, so T is one period, not two.
- Angular momentum is zero (all velocities zero). `relative_rotation = 0.0`.
- No T\*, no L_f, no class label in the free-fall tables.

### Free-group words

Letters a, b, A, B. Papers (2017, section 3; same wording 2018, 2019): the curve on the shape
sphere is projected stereographically from one two-body-collision point onto a plane with two
punctures; "a (a clockwise around right-hand side puncture), b (a counter-clockwise around
left-hand side puncture) and their inverses" A, B. Words are stored exactly as printed.

## Record schema (`loader.py`)

`load(subset)` with subset `"equal695"`, `"unequal1349"` or `"freefall316"`; `load_all()` returns
all 2,360. Standard library only, no network, reads only `data/raw/liliao_planar/`.

| Key | Content |
|---|---|
| `id` | `liliao_planar:equal695:I.A-1`, `liliao_planar:unequal1349:I.A-1_m3=0.5`, `liliao_planar:freefall316:F1_m=1,0.8,0.8`. Built from the authors' own labels; unique (checked). |
| `source`, `dim` | `"liliao_planar"`, 2 |
| `masses` | [m1, m2, m3] floats |
| `q0`, `v0` | 3 × 2 nested lists of floats, centre of mass at rest at the origin |
| `period` | T as given |
| `relative_rotation` | 0.0 for every record |
| `ic_strings` | the original decimal strings: `m1`, `m2`, `m3`, and `v1`, `v2`, `T` (or `x`, `y`, `T`), plus a one-line statement of the convention, so that the state can be rebuilt at any precision |
| `given` | `subset`, `name`, `class`, `number`, `table_row`, `free_group_word`, `word_length_Lf`, `word_length_computed`, `word_length_consistent`, `scale_invariant_period_Tstar` (+ `_str`), `angular_momentum` (0.0), picture file names, `paper`, `stability` (None unless the supplement is supplied), and for six records `stability_pasj2018_table1`; free-fall records also `q0_source_frame`, `com_of_source_frame`, `q0_is_com_frame` |

## Numerical confirmation

Three scripts, all re-runnable:

**1. `check_static.py` → `static_checks.json` (all 2,360 records, no integration).**
For all 2,044 isosceles records, T\* recomputed as T |E|^(3/2) from the reconstructed state
agrees with the published T\* column to its three decimals (largest difference 0.000499; zero
records above 0.00051). The energy contains m3 and the speed of body 3, so this checks the
velocity rule v3 = -2 (v1, v2)/m3 and the mass assignment on every record, independently of any
integration. Centre of mass, total momentum and angular momentum are zero to rounding (≤ 2.3e-16)
for all 2,360; every energy is negative.

**2. `crosscheck_arxiv.py` → `crosscheck_arxiv.json` (`unequal1349`).**
The TeX source of arXiv:1709.04775v1 holds a separate copy of the tables. 1,347 of the 1,349
number rows were found there and all agree with the repository as decimal strings (v1, v2, T, T\*,
L_f); 1,345 word rows were found and all are identical. Not found in the TeX: the number rows of
I.C-1 and I.C-2 (m3 = 2) and the words of I.C-1, I.C-2, II.D-1, II.D-2 (m3 = 2).

**3. `validate.py` → `validation.json` (integration of a sample).**
Sample per subset: the first 5, the last 5 and 30 drawn with `random.Random(20261224)`; 120
records in all. Each is integrated for one stated period twice:

- in double precision (heyoka `taylor_adaptive`, tol 1e-18, with first-order variational
  equations), from the loader's floats;
- in multiprecision (heyoka `real`, 128 bits, tol 1e-30), from the original decimal strings in
  the source's own frame, followed by one Gauss-Newton step on the three published numbers
  (v1, v2, T or x, y, T) and a fresh integration of the corrected state.

The closure error is the largest absolute difference, over all 12 position and velocity
components, between the state at t = T and at t = 0, in the inertial frame, nothing undone.

**What "small" means here.** Two things limit how well a published state can close. (a) Rounding
to 10 decimals: an error of up to 5e-11 in each published number, multiplied by the orbit's
sensitivity to it. `rounding_bound` in `validation.json` is that product, with the sensitivity
measured by finite differences in multiprecision; it ranges from 8e-10 to 2.4e-5 over the sample.
(b) The authors' own acceptance threshold, 1e-6 on body 1's return distance. So a closure error
up to roughly 1e-6 (more for the most sensitive orbits) is what the source promises. The stronger
test used for the verdict: if one Newton step on the published numbers makes the closure error
collapse (at least 100-fold, or below 1e-12), an exactly periodic orbit sits right next to the
published numbers and the parametrisation is right. A wrong convention would leave an O(1) error
that no small correction removes.

Results (multiprecision unless marked; closure errors in the units of the data, positions O(1)):

| | `equal695` | `unequal1349` | `freefall316` |
|---|---|---|---|
| records tested / in subset | 40 / 695 | 40 / 1349 | 40 / 316 |
| closure at published values: median | 1.9e-08 | 3.6e-08 | 6.4e-07 |
| ... 90th percentile | 3.2e-07 | 6.5e-07 | 4.5e-06 |
| ... largest | 7.4e-07 | 1.4e-05 | 1.4e-05 |
| ... records below 1e-8 / 1e-7 / 1e-6 / 1e-5 / 1e-4 | 15 / 31 / 40 / 40 / 40 | 10 / 28 / 37 / 39 / 40 | 3 / 10 / 24 / 39 / 40 |
| closure / rounding bound: median, largest | 0.61, 42.7 | 0.97, 30.6 | 0.35, 0.9 |
| records with closure within the rounding bound | 29 | 20 | 40 |
| closure after one Newton step: median | 1.6e-16 | 5.1e-16 | 1.9e-13 |
| ... largest | 3.9e-12 | 1.8e-10 | 8.1e-11 |
| Newton correction of 1st number (v1 or x), units of 1e-10: median, largest | 0.45, 1078.7 | 0.50, 81.8 | 0.23, 0.5 |
| Newton correction of 2nd number (v2 or y): median, largest | 0.48, 273.1 | 0.45, 76.9 | 0.27, 0.5 |
| Newton correction of T: median, largest | 39.20, 103486.2 | 47.72, 59047.9 | 0.32, 1.4 |
| verdict: periodic, published digits within 1 unit | 1 | 1 | 39 |
| verdict: periodic, digits need a larger correction | 39 | 39 | 1 |
| verdict: **not confirmed** | **0** | **0** | **0** |
| smallest pair distance (step ends): median, smallest | 2.2e-04, 1.8e-08 | 1.4e-04, 3.4e-06 | 1.6e-05, 1.0e-06 |
| ... records below 1e-5 / 1e-4 / 1e-3 | 9 / 17 / 27 | 4 / 14 / 30 | 18 / 29 / 37 |
| double precision: closure median, 90th pct, largest | 4.4e-07, 7.0e-04, 8.0e+00 | 6.1e-07, 1.3e-04, 1.8e-03 | 6.3e-06, 2.0e-02, 4.7e-02 |
| double precision: relative energy drift median, largest | 8.9e-10, 8.5e-02 | 1.2e-09, 7.9e-06 | 2.5e-08, 1.7e-05 |
| angular momentum at t = 0, largest | 0.0e+00 | 0.0e+00 | 0.0e+00 |
| free-fall: speed at T/2, largest; position change at T/2, smallest | n/a | n/a | 1.3e-07; 4.7e-02 |

"Units of 1e-10" = units of the last published decimal. "Smallest pair distance" is sampled at the
ends of integration steps, so the true minimum is a little smaller still.

**Verdict: the parametrisation of all three subsets is CONFIRMED.** No sampled record fails to
close. Also confirmed: T is the full period, no rotation has to be undone, and (free-fall) the
orbit is at rest again at T/2.

**How many published digits are good.**

- `freefall316`: all ten. The Newton correction is at most half a unit of the 10th decimal in 39
  of 40 records (one needs 1.4 units in T), and the closure error at the published values never
  exceeds the rounding bound.
- `equal695`, `unequal1349`: v1 and v2 are typically good to about one unit of the 10th decimal
  (median correction 0.45 to 0.50 units; both within one unit in 29 and 28 of the 40 records) but
  need more in a minority of orbits (up to 1,079 units, i.e. 1.1e-7, for `equal695:I.B-24`).
  T typically needs a correction of some tens of units (median 39 and 48 units, i.e. 3.9e-9 and
  4.8e-9), and up to 103,486 units (1.0e-5) for `equal695:I.B-24` and 59,048 units for
  `unequal1349:II.C-168_m3=0.5`. The large corrections go together with small closure errors:
  these orbits have a direction in (v1, v2, T) along which the return error barely changes, and
  the published point sits somewhere along it. Only the first record of each of these two subsets
  is within one unit in all three numbers. The Newton-corrected values
  (about 16 more digits) are stored per record in `validation.json` under
  `newton_corrected_strings`; they come from a single step and have not been iterated further.

**Double precision is not enough.** In the double-precision runs the closure error is much larger
than in multiprecision for every orbit with a close approach, up to 8.0 (i.e. the orbit is lost)
for `equal695:II.C-300`, and the relative energy drift reaches 8.5e-2. The cause is the loss of
digits in the difference of two nearby positions: that orbit brings two bodies within 1.8e-8 of
each other, and 9 of the 40 sampled equal-mass orbits come closer than 1e-5. The multiprecision
run of the same record closes to 8.7e-9. The Floquet multipliers that come out of the double-precision variational
equations are therefore not reliable for such orbits and are kept in `validation.json` only as an
unvetted diagnostic (`monodromy_spectral_radius_double_unvetted`). Any later stability labelling
of this source has to use multiprecision or regularised equations.

**Not done.** Only 120 of 2,360 records were integrated (`validate.py --all` exists but was not
run: the multiprecision test took 105 CPU-minutes for the 120 sampled records on a busy machine,
up to 3.5 minutes for one long orbit). The minimal period was
not tested (whether a shorter time than T already closes the orbit), except through the T/2 check
for free-fall orbits.

## Stability information: where it is, and where it is not

- **Repository:** none for these three catalogues. No stability column in any of the six table
  files, nothing in the README sections 1 to 3. (The README does mention stability for two other
  data sets that are outside this source: the 135,445-orbit family in
  `non-hierarchical-3b-supplementary_data.txt`, "13315 among them are stable", and the 10,059
  three-dimensional orbits, "1,996 (about 20%) are linearly stable".)
- **2017 equal-mass paper:** no stability results (the word occurs only in the literature review).
- **2019 free-fall paper:** no stability results.
- **2018 unequal-mass paper (PASJ):** section 4 "Stability" and Table 1. Quoted: "We list the two
  largest winding numbers ν1, ν2 and the largest Lyapunov exponent μ of these 1349 families of
  periodic orbits in the supplementary data. Here, the periodic orbits are regarded to be
  marginally stable if the largest Lyapunov exponent μ ≤ 0.05 and unstable if μ > 0.05. Among
  these 1349 families of periodic orbits, there are 23 linearly stable orbits, 545 marginally
  stable orbits, and 781 linearly unstable orbits". Definitions (Table 1 footnote): multipliers
  λ_j = exp(2πi ν_j); λ = exp(±μ); classes S (linearly stable), M (marginal), U (linearly
  unstable). Note that "marginal" in this paper is a numerical category (μ ≤ 0.05), not the
  textbook meaning (multiplier exactly ±1).
  - Table 1 of the paper lists six orbits with their class, ν1, ν2, μ. These six rows were typed
    by hand from `papers/2018-PASJ-3body.pdf` into `loader.py` (constant `_PASJ2018_TABLE1`) and
    appear as `given["stability_pasj2018_table1"]` on: I.A-34 (0.5) S; I.A-68 (0.5) M;
    I.B-59 (0.75) U; I.A-1 (2) M; II.D-2 (2) U; I.A-2 (4) M. The loader checks that v1, v2, T of
    each typed row match the repository row.
  - The full table (all 1,349 orbits) is in the journal's supplementary data, "Table S
    I-LXXXVI", a PDF named `psy057_supplement_files.pdf`. **It is not in the GitHub repository and
    it is not in this folder.** What happened: the publisher's article page returned HTTP 403 to
    the scripted client; the authors' own site (`numericaltank.sjtu.edu.cn`) reset the connection;
    the arXiv version (v1 only) predates the stability analysis and its tables have no stability
    columns (checked in the TeX source). A copy of the PDF archived by the Internet Archive
    (capture of 2022-05-26) was found and opened once in a temporary area to see what it contains;
    when the download was to be added to `fetch.sh`, the session's permission system refused it as
    unauthorised access, so the file was left out and nothing from it is stored here. **Owner
    decision needed:** obtain the supplement through a route you are content with (the
    "Supplementary data" link on the article page of doi:10.1093/pasj/psy057) and place it as
    described in `fetch.sh`.
  - What was seen in that copy (so that a later copy can be recognised; SHA-256 of the inspected
    PDF `0e800304e84b0915c43ce8a3716a5d7fa6d71f5f8f93487e3e5b83affa35d191`, 314,515 bytes, 85
    pages): Tables S I-XXIX give, for every one of the 1,349 orbits, v1, v2, T, T\*, L_f, the
    class S/M/U, ν1, ν2 and μ. Counts 23 S, 545 M, 781 U, as in the paper. S rows carry ν1 and ν2
    and no μ; M rows carry ν1 and μ; U rows carry only μ. v1, v2, T agree with the repository to
    the 9 or 10 decimals printed there. No eigenvalues of the monodromy matrix are printed.
  - `loader.py` contains a parser (`parse_pasj_supplement`) for the text layer of that PDF. It was
    exercised once against the temporary copy (1,349 rows recognised, every row matched to a
    repository record). It is inactive unless the file exists at
    `data/raw/liliao_planar/papers/psy057_supplement_files.layout.txt`; then
    `given["stability"] = {"class", "nu1", "nu2", "mu", "provenance"}` is filled for all
    `unequal1349` records.

## Oddities in the published data (kept as published)

- `unequal1349:I.B-33_m3=2`: L_f = 138 but the printed word has 137 letters. The same string is
  in the repository, in the arXiv TeX and in the journal supplement; one letter seems to be
  missing near "...BABABabaaBABAB...". Flag: `given["word_length_consistent"] = False`.
- `unequal1349:II.D-1_m3=2` and `II.D-2_m3=2` have the words `BbaA` and `BAbBababAaBA`, which
  cancel to the empty word. All other isosceles words are freely and cyclically reduced.
- `freefall316`: 311 of 316 words have the form h·h⁻¹ (second half = first half reversed with
  case swapped), as expected for an orbit that retraces its path; as group elements they are
  trivial. The other five, all with masses (1, 0.8, 0.6) (F16, F27, F40, F41, F52), have an odd
  number of letters: the same form plus one trailing "A".
- Within `equal695` all 695 words are distinct. Within `unequal1349` there are 1,327 distinct
  words (the same word occurs at different m3, as the paper says). Within `freefall316` there
  are 241 distinct words.
- The arXiv abstract of the free-fall paper says 234 orbits; the journal paper, the README and
  the tables say 316.

## In the repository but outside this source (not downloaded)

`non-hierarchical-3b-supplementary_data.txt` (14.2 MB; the 135,445-orbit family, with stability),
`initial-condition-of-3D-periodic-orbits.txt` (1.5 MB), `initial-condition-of-piano-trio-orbits-of-3D-three-body-problem.txt`,
`topological-sequences-of-3D-periodic-orbits.txt` (3.2 MB), `roadmap/` (data and neural-network
models of the 2022 paper), `paper/2021-SCPMA-3body.pdf`, `paper/2022-NA-3body.pdf`, pictures and
animations.

## How to reproduce

```
bash   data/liliao_planar/fetch.sh               # downloads, rebuilds MANIFEST.json (needs curl, shasum, python3)
python data/liliao_planar/loader.py              # prints counts and one record per subset
python data/liliao_planar/check_static.py        # static_checks.json
python data/liliao_planar/crosscheck_arxiv.py    # crosscheck_arxiv.json
python data/liliao_planar/validate.py            # validation.json (sample; add --all for everything)
```

Python used: `.env/bin/python` of this investigation (Python 3.12, heyoka 7.15.0, NumPy 2.5.5).
`validate.py` needs heyoka built with multiprecision (`heyoka.real`); the other scripts use only
the standard library.

## Note added 25 December 2026: sealed files

Added without changing the text above (`notes/11_completeness_review.md`, finding 2).
`validation.json` was moved to `data/liliao_planar/sealed/validation.json`, because it holds stability data of lock-box subsets (tier
`"lockbox"` in `rfi.catalog.TIERS`). At the old path lies a stripped copy: every record and
every summary of a lock-box subset is removed, the rest is unchanged. A key cited above that
belongs to a lock-box subset now exists only in the sealed original, which may not be opened
before the opening of that subset. Some lines above state stability results of lock-box
subsets in words; `data/SEALED_FILES.md` section 6 lists the line numbers known so far. The
table of sealed files, the rule and the state of the scripts are in `data/SEALED_FILES.md`.
The stability data in question is the key `monodromy_spectral_radius_double_unvetted` of the 40
sampled records of the lock-box subset. `validate.py` now covers the development-tier subsets only.
