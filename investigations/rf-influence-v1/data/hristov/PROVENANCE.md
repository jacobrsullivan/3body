# Source "hristov": the Sofia three-body databases (Hristov, Hristova and co-authors)

## README: counts at a glance

Retrieved 24 December 2026 (15:18 to 15:25 UTC) from `https://db2.fmi.uni-sofia.bg/`.
Units: G = 1, all three masses 1, planar motion, zero total angular momentum.

**Files.** 1,695 files, 156,621,284 bytes, every request HTTP 200 (`MANIFEST.json`):
9 index pages (root + 8 sub-sites), 33 main text data files, 11 small PDFs, and 1,642
one-orbit text files that duplicate rows of the main files. 10 text files were made locally
from the PDFs (`extract_pdf_text.sh`). Pictures, plots and animations were not downloaded.

**Records.** One record = one starting state (one row of a source file).

| subset (loader name) | sub-site | records | distinct orbits | parametrisation | digits |
|---|---|---:|---:|---|---:|
| `stab971` | 3bodystab971 | 971 | 685 | Euler | 100 |
| `sym4860_euler` | 3bodysym4860 | 4,860 | 4,860 | Euler | 100 |
| `sym4860_free` | 3bodysym4860 | 4,860 | the same 4,860 | free-fall | 100 |
| `euler12431` | 3bodyeuler | 12,431 | 6,333 | Euler | 100 |
| `euler_add332` | 3bodyeuler | 332 | 332 | Euler | 100 |
| `free24582` | 3bodyfree | 24,582 | 12,409 | free-fall | 80 |
| `fig8sat821` | 3body821 | 821 | 614 | Euler | 150 |
| `chor164_nontriv` | 3bodychor164 | 164 | 129 | Euler | 180 |
| `chor164_triv259` | 3bodychor164 | 259 | 196 | Euler | 180 |
| `chor462` | 3bodychor462 | 462 | 347 | Euler | 180 |
| `new123` | 3body123 | 123 | 114 | Euler | 150 |
| **total of the 11 primary subsets** | | **49,865** | **25,684 after removing overlap** | | |
| `euler421562` (large, not in `load_all()` by default) | 3bodyeuler | 421,562 | 211,524 | Euler | 60 |

"Distinct orbits" counts rows with exactly the same T* once (the sources state that such rows
are two starting states of one solution; confirmed numerically for one pair, see "Two starting
states of one orbit"). Across subsets orbits were matched by T* rounded to 40 digits, which
gives 25,683 keys; one pair of distinct orbits is known to share a key (caveat 4), hence 25,684.
With the large file the union has 230,449 keys. Views (same ids as their parent): `euler_stable8`
(8), `euler_free35` (35), `free_selfdual236` (236).

**Records with stability information, by kind.**

| kind | where | records |
|---|---|---:|
| the 4 characteristic multipliers ("eigenvalues") | `stab971` 971 (40 digits); `sym4860_*` 4,860 orbits, attached to both parametrisations = 9,720 records (30 digits); `euler12431` 12,431 (20 digits); `free24582` 24,582 (30 digits); `chor164_*` 423 (25 digits) | 48,127 |
| stability angles | `stab971` 971 (40 digits, text file); `fig8sat821` 82 and `chor462` 150 (about 30 digits, published only as PDF) | 1,203 |
| stable / not-stable flag from the source | `stab971` 971 stable; `euler12431` 8 stable, 12,423 not; `fig8sat821` 82 stable, 739 not; `chor164_triv259` 13 stable, 246 not; `chor462` 150 stable, 312 not; `sym4860_*` and `free24582` all not stable (papers) | 49,246 |
| max modulus of the multipliers and its logarithm | `sym4860_*`, `free24582` | 34,302 |
| no stability information at all | `euler_add332` 332, `new123` 123, `euler421562` (except rows that also sit in another subset) | |

`chor164_nontriv` carries multipliers but no flag; from the multipliers none of its 164 is stable.
Rows flagged linearly stable by the source: 1,224 (971 + 150 + 82 + 13 + 8); they are 1,067
distinct starting states and 758 distinct orbits (685 in `stab971`, plus 73 choreographies of
`chor462`, 96 rows, all with T* > 812, outside the T* < 800 range of the 971 search).

**Other given data.** Syzygy sequences: `stab971` 971, `euler12431` 12,431, `sym4860_*` 4,860
orbits, 236 self-dual rows of `free24582` (half sequence). Free-group words: `chor164_*` 423,
`new123` 123; topological power k (word (abAB)^k) for `fig8sat821` 821 and `chor462` 462.

**Validation verdict.** Parametrisation CONFIRMED for every subset: T* = T |E|^(3/2) is
reproduced to the full printed precision for all 471,427 rows, and all 480 sampled orbits close
after one stated period (135 in double precision below 1e-10, the other 345 in multiprecision
below 1e-20). Details in "Validation".

**Things a user must know** (details in "Caveats"):

1. Most unstable orbits here cannot be followed for one period in double precision.
2. Many of the 971 "linearly stable" orbits are marginal: 278 have a stability angle below 1e-6
   turns, 149 below 1e-10, 12 below 1e-20. The sign of such a margin rests on the authors'
   40-digit computation and was not re-derived here.
3. Two starting states are flagged stable in `stab971` and not stable in `fig8sat821`.
4. T* alone is not a safe orbit key below about 30 digits: stable/unstable twin orbits share
   T* to 22 to 30 digits, and one pair of distinct orbits shares it to 50 digits.

## Files in this folder

| file | purpose |
|---|---|
| `download.sh` | re-downloads everything with curl (User-Agent `research-client/1.0`) into `data/raw/hristov/` and logs url, path, HTTP code, UTC time |
| `extract_pdf_text.sh` | `pdftotext -layout` of the 10 small PDFs into `data/raw/hristov/_derived/` (needs poppler; version used: 26.07.0) |
| `build_manifest.py` | writes `MANIFEST.json` (url, path, bytes, sha256, UTC retrieval time, HTTP status) |
| `loader.py` | `load(subset)`, `load_all()`, `highprec_state()`, `state_strings()`; reads only `data/raw/hristov/` |
| `nbody_util.py` | equations of motion, integration (double and multiprecision), syzygies, monodromy |
| `validate.py` -> `validation.json` | T* test on all rows; closure test on the sample |
| `validation_checkpoint.jsonl` | per-record results of the closure test (lets an interrupted run resume) |
| `crosscheck.py` -> `crosscheck.json` | file correspondence, stability counts, overlap, syzygy, monodromy, twin tests |

To rebuild from nothing: `bash download.sh; bash extract_pdf_text.sh; python build_manifest.py;
python validate.py; python crosscheck.py` (Python of `.env/`: heyoka 7.15.0, numpy 2.5.5,
mpmath 1.4.1). `data/raw/` is git-ignored.

## Licence and terms of use

**None stated.** None of the nine index pages contains the words licence, copyright, terms,
permission or a citation request (searched in the downloaded HTML), and the server has no
`robots.txt` (HTTP 404). The pages only name the paper each database belongs to. Treat the data
as published scientific supplementary material: cite the papers below; redistribution rights
are not granted in writing anywhere on the site. Crossref lists a CC BY 4.0 licence URL for
five of the journal articles (marked below); that concerns the articles, not the data files.

## Papers

How each entry was confirmed: "page" = stated on the sub-site's index page; "arXiv" = arXiv API
record read on 24 Dec 2026; "Crossref" = Crossref API record read on 24 Dec 2026; "source read"
= the arXiv TeX source was downloaded and the relevant sections read. Nothing below is from
memory.

1. **3bodystab971.** I. Hristov, R. Hristova, K. Tanikawa, "An extensive search for stable
   periodic orbits of the equal-mass zero angular momentum three-body problem", New Astronomy
   125 (July 2026) 102528, DOI 10.1016/j.newast.2026.102528 (Crossref, found by title; the page
   links the same article by its ScienceDirect id S1384107626000114, which Crossref lists as
   the alternative id). arXiv:2510.22802 (page, arXiv, source read). Crossref licence: CC BY 4.0.
2. **3bodysym4860.** I. Hristov, R. Hristova, T. Puzynina, Z. Sharipov, Z. Tukhliev, "Numerical
   search for three-body periodic free-fall orbits with central symmetry", Communications in
   Nonlinear Science and Numerical Simulation 151 (December 2025) 109066,
   DOI 10.1016/j.cnsns.2025.109066 (Crossref by title; ScienceDirect id S1007570425004770 as on
   the page). arXiv:2503.00432 (page, arXiv, source read). Crossref licence: CC BY 4.0.
3. **3bodyeuler.** I. Hristov, R. Hristova, "An efficient approach for searching three-body
   periodic orbits passing through Eulerian configuration", Astronomy and Computing 49
   (October 2024) 100880, DOI 10.1016/j.ascom.2024.100880 (page, Crossref, arXiv).
   arXiv:2404.16526 (source read). Crossref licence: CC BY 4.0. The 421,562-row file belongs to
   an unrefereed supplementary note on the site, "Over 400000 Euler i.c.s with T* < 200 and
   their distribution in the initial velocities' plane", Hristov and Hristova, December 2024
   (`400_thousand.pdf`, read).
4. **3bodyfree.** (a) I. Hristov, R. Hristova, V. Dmitrašinović, K. Tanikawa, "Three-body
   periodic collisionless equal-mass free-fall orbits revisited", Celestial Mechanics and
   Dynamical Astronomy 136, 7 (2024), DOI 10.1007/s10569-023-10177-w (page, Crossref, arXiv).
   arXiv:2308.16159 (source read). Crossref licence: CC BY 4.0. (b) Same authors, "Instability
   of three-body periodic collisionless equal-mass free-fall orbits", Journal of Physics:
   Conference Series 2910 (2024) 012030, DOI 10.1088/1742-6596/2910/1/012030 (page, Crossref;
   only the Crossref abstract was read, not the article). Crossref licence: CC BY 4.0.
5. **3body821.** I. Hristov, R. Hristova, I. Puzynin, T. Puzynina, Z. Sharipov, Z. Tukhliev,
   "Hundreds of new satellites of figure-eight orbit computed with high precision",
   arXiv:2203.02793 (page, arXiv, v4 source read), DOI 10.1063/5.0177835 (arXiv, Crossref).
   Journal reference **inconsistent between sources**: arXiv gives "AIP Conf. Proc. 2953,
   070003 (2023)"; Crossref gives AIP Conference Proceedings volume 2968, page 070003, 2023,
   and names the event "CIIS 2022" (Brunei Darussalam). Not resolved here; cite by DOI.
6. **3bodychor164.** Same six authors, "Searching for New Nontrivial Choreographies for the
   Planar Three-Body Problem", Physics of Particles and Nuclei 55 (3), 495-497 (2024),
   DOI 10.1134/S1063779624030444 (page, Crossref). No arXiv version is named on the page and the
   article was not read (the page links a view-only copy, https://rdcu.be/dJ8Ou, not fetched).
   The supplementary `stability.pdf` on the site was read.
7. **3bodychor462.** Same six authors, "A database of high precision trivial choreographies for
   the planar three-body problem", in Numerical Methods and Applications (NMA 2022), Lecture
   Notes in Computer Science 13858, pp. 171-180, Springer 2023,
   DOI 10.1007/978-3-031-32412-3_15 (arXiv, Crossref). arXiv:2210.00594 (page, source read).
8. **3body123.** Same six authors, "New families of periodic orbits for the planar three-body
   problem computed with high precision", arXiv:2205.14709 (page, arXiv, source read); arXiv
   journal reference "CEUR Workshop Proceedings, vol-3191, pp. 45-50 (2022)". No DOI is given by
   arXiv and none was found on Crossref.

## What each file is

Paths are relative to `data/raw/hristov/`. "Row" = four whitespace-separated decimal numbers in
the form `0.ddd...e±k`. Some files have CRLF line ends; some rows start with a counter `N)`.

### 3bodystab971 (971 linearly stable starting states, T* < 800)

- `ics_971_100.txt`: 971 rows `vx vy T T*`, 100 digits, sorted by T*.
- `ics_971_100_num.txt`: the same rows with a counter (checked identical).
- `res_eig_angles.txt`: for each "i.c. N": the 4 multipliers (two conjugate pairs, 40 digits)
  and 2 stability angles ω (multiplier = exp(±2πiω), 0 < ω < 0.5, in turns). The k-th angle
  belongs to the k-th pair (checked: |arg/2π − ω| < 6e-41 for all 971).
- `syzygies971.txt`: `N) sequence length`, full period, initial syzygy counted once.
- `Shubart_S_num.txt` (377), `Intermediate_Moth_num.txt` (147), `Eight_num.txt` (346),
  `Broucke_num.txt` (101): the same rows split by stability region and **renumbered inside
  each region**. Checked: the four files are a partition of the 971 rows and keep the T* order.
  The loader stores region and in-region row number.

### 3bodysym4860 (4,860 free-fall orbits with central symmetry, T* < 120)

- `euler_100_4860.txt`: rows `vx vy T T*` (Euler starting state).
- `free_100_4860.txt`: rows `px py T T*` (free-fall starting state of the **same orbit in the
  same row**; T differs because the two states have different size, T* is identical).
- `res_eigen.txt`: per "i.c. N -->": 4 multipliers (30 digits), blank line, their 4 moduli.
- `res_exponents.txt`: `N) max|multiplier|  ln(max|multiplier|)`. The site calls the second
  number "maximum Lyapunov exponent"; it is per period, not per unit time.
- `syzygies.txt`: `sequence half_length unswapped_body`, for the free-fall state, full period.
- `syzygies.pdf`: one-page explanation of the sequences (read; summarised under "Syzygy").

### 3bodyeuler (12,431 Euler starting states, T* < 70; plus additions)

- `100_12431.txt`: 12,431 rows `vx vy T T*`, 100 digits, sorted by T*.
- `eigenvalues_12431.txt`: per "i.c. N -->": 4 multipliers, 20 digits (no moduli).
- `syz_12431.txt`: `sequence length`; the sequence starts and ends with `2` because both the
  t = 0 and the t = T syzygy are written; `length` counts one of them (length = symbols − 1).
- `100_stable.txt`: the 8 linearly stable rows (7 solutions); all 8 are rows of `100_12431.txt`.
- `100_free.txt`: the 35 rows that are also free-fall orbits; all are rows of `100_12431.txt`.
- `add_332_100.txt`: 332 more rows close to the E = 0 curve (periods 940 to 9,057). No
  stability data. 78 of them reappear in the 421,562 file, 1 in `sym4860`.
- `60digits.txt` (112 MB): 421,562 rows, 60 digits, T* up to 211.4, from the December 2024
  supplementary search. It contains all 12,431 rows above (agreement to 5e-60). No stability
  data, no syzygies. Loader subset `euler421562`.
- `400_thousand.pdf`: the 3-page note describing that file (read).

### 3bodyfree (24,582 free-fall starting states, T* < 80)

- `sol_80.txt`: 24,582 rows `x y T T*`, 80 digits, sorted by T*.
- `sd_80.txt`: the 236 self-dual rows; all are rows of `sol_80.txt`.
- `table/data1.txt` ... `data236.txt`: one self-dual row each (identical to `sd_80.txt`).
- `index.html`: holds the table of the 236 self-dual solutions: half symbolic sequence, half
  length, permutation of body labels between the two stop triangles. Parsed by the loader.
- `res_eigen.txt`, `res_exponents.txt`: as in 3bodysym4860, for all 24,582 rows, 30 digits.
- `supplement.pdf` (368 pages): the same 24,582 rows printed with 35 digits. Not used.

### 3body821 (821 satellites of the figure-eight)

- `datafiles/all_150_digits.txt`: 821 rows `vx vy T T*`, 150 digits, sorted by T*.
- `datafiles/sol1.txt` ... `sol821.txt`: one row each (four lines), identical to the above.
- `index.html`: table with topological power k, `isStable`, `isChoreography`, and the mark
  "(old)" for previously known solutions. Parsed by the loader.
- `pdffiles/table_all.pdf`: all 821 with 17 digits plus k and flags (agrees with the text file).
- `pdffiles/table_ls.pdf`: stability angles ν1, ν2 of the 82 stable rows (about 30 digits).
  **Only published as PDF**; the loader reads the `pdftotext` copy.
- `pdffiles/table_2n.pdf`: 11 "special pairs" (a stable orbit and a hyperbolic-elliptic twin
  with nearly the same T*): ν1 and ν2 or the hyperbolic multiplier.

### 3bodychor164 (164 nontrivial and 259 trivial choreographies)

- `nontriv_180.txt` (164 rows), `triv_180.txt` (259 rows): `vx vy T T*`, 180 digits.
- `words_nontriv.txt`, `words_triv.txt`: `free-group word  length`, same row order.
- `eig_nt.txt`, `eig_t.txt`: per "i.c. N -->": 4 multipliers (25 digits), blank, 4 moduli.
- `index.html`: footnote listing the 13 linearly stable trivial rows: 1, 7, 8, 143, 146, 147,
  148, 149, 173, 174, 177, 238, 244 (agrees with the multipliers).
- `stability.pdf`: two-page description of the linear stability computation (read).

### 3bodychor462 (462 trivial choreographies)

- `datafiles/digits180.txt`: 462 rows, 180 digits; `datafiles/solN.txt`: one row each.
- `index.html`: topological power and `isStable` (150 rows = 108 choreographies).
- `pdffiles/table_all.pdf` (17 digits, marks o/O for old solutions), `table_eig.pdf`
  (stability angles of the 150 stable rows, PDF only), `table_pairs.pdf` (13 special pairs).

### 3body123 (123 solutions of 105 new families)

- `datafiles/all_150_digits_123.txt`: 123 rows, 150 digits; `datafiles/solN.txt`: one each.
- `index.html`: family number, free-group word, word length. Parsed by the loader.
- `pdffiles/table.pdf`: the same with 17 digits. No stability data ("most possibly unstable"
  according to the paper, from non-rigorous tests).

### Not downloaded

Picture and animation material only: `*_pic.zip`, `pic_euler.zip`, `pic_freefall.zip`,
`animations.zip`, `pictures_*.zip`, `pictures_*.tar.gz`, `imgfiles.zip` (340 MB, 542 MB and
1.6 GB), `pdffiles.zip` (figures of two papers), `3body123/pdffiles/figure.pdf`, the PNG maps,
and the per-orbit plots (`table/symN.pdf|png`, `imgfiles/aN.gif`, `imgfiles_min/aN.gif`,
`imgfiles/pN.pdf`).

## Parametrisation of the starting states (exact)

Equations of motion in all papers: r_i'' = Σ_{j≠i} m_j (r_j − r_i)/|r_i − r_j|³ with G = 1 and
m_1 = m_2 = m_3 = 1, planar. All orbits have zero linear and zero angular momentum and are
periodic in the inertial frame: **`relative_rotation` is 0.0 for every record** and column 3 is
the **full period** T (the sources use half- and quarter-period properties only to find the
orbits). Checked numerically, see "Validation".

### "Euler half-twist" starting state (columns `vx vy T T*`)

Source (arXiv:2404.16526 eq. (3); the same in 2503.00432, 2203.02793, 2210.00594, 2205.14709):

    r1 = (−1, 0),  r2 = (1, 0),  r3 = (0, 0)
    v1 = v2 = (vx, vy),  v3 = −2 (vx, vy)

The bodies are on a line, the middle one at the centre of mass; the two outer bodies have the
same velocity and the middle one balances the momentum. Energy E = −5/2 + 3 (vx² + vy²); only
E < 0 occurs, so vx² + vy² < 5/6, with vx ≥ 0, vy ≥ 0.

Loader convention for **all** Euler subsets: record body index 0 at (−1, 0), index 1 at (1, 0),
index 2 at (0, 0). Centre of mass at the origin and at rest, exactly.

For 3bodychor164 the article was not read: the Euler form is taken from the column names on
the page ("vx, vy, T, T*") and from the authors' other papers, and is confirmed by the T* test
(all 423 rows) and the closure test (80 rows).

One paper numbers the bodies differently: arXiv:2510.22802 (the 971 orbits) writes
r1 = (−1, 0), r2 = (0, 0), r3 = (1, 0), middle body number 2. This is the same state; only the
labels differ, and the loader keeps one labelling for all subsets so that the same orbit has the
same `q0`, `v0` everywhere. The labels matter only for syzygy sequences (below).

### "Free-fall" starting state (columns `x y T T*` or `px py T T*`)

All velocities are zero. Two bodies sit at (−1/2, 0) and (1/2, 0); the third at P = (x, y) in
the Agekyan-Anosova region x ≥ 0, y ≥ 0, (x + 1/2)² + y² ≤ 1.
Energy E = −1 − 1/|P − (−1/2, 0)| − 1/|P − (1/2, 0)|.

The two free-fall papers label the bodies differently and the loader follows each paper:

- `free24582` (arXiv:2308.16159, section 2.2): body 1 at P, body 2 at (−1/2, 0), body 3 at
  (1/2, 0). Record index 0 = P, 1 = left, 2 = right.
- `sym4860_free` (arXiv:2503.00432, eq. (4)): body 1 at (−1/2, 0), body 2 at (1/2, 0), body 3
  at P. Record index 0 = left, 1 = right, 2 = P.

In the source frame the centre of mass is at P/3, not at the origin. **The loader subtracts
P/3 from every position**, so `q0` has its centre of mass at the origin (to rounding, 4e-17);
`ic_strings` keeps the original x, y. `state_strings()` returns the unshifted source-frame
state as exact decimal strings; `highprec_state()` returns the shifted state at any precision.

### The same orbit in both parametrisations

A free-fall orbit stops at two "stop triangles" (t = 0 and t = T/2) and retraces its path. An
Euler orbit passes an Euler configuration again at T/2. The class in both families is the
free-fall orbits with central symmetry (arXiv:2503.00432): they alternate free-fall state,
Euler state, free-fall state, Euler state every quarter period. Hence:

- `sym4860_euler` row N and `sym4860_free` row N are the same orbit (record field `twin_id`).
  They differ by a time shift T/4, a similarity (scale α = E_euler/E_free, lengths ×α, times
  ×α^(3/2), speeds ×α^(−1/2)), an isometry and a relabelling. Checked for rows 1, 2, 3, 7, 14,
  28: the Euler state integrated to T/4 (368-bit arithmetic) is at rest to 2e-94 and its
  triangle, scaled by α, has the side lengths of the free-fall triangle to 6e-15 (comparison
  done in double); α^(3/2) T_euler equals T_free to 8e-15.
- Outside that class an orbit is in one family only. Counted by equal T* (40 digits): 35 orbits
  are in both `euler12431` and `sym4860`, 53 in both `free24582` and `sym4860`, 22 in both
  `euler12431` and `free24582`; 35 + 53 − 22 = 66, the number the paper states for previously
  known orbits of the class.

### Two starting states of one orbit inside one file

In every Euler file a solution of "symmetry type II" appears twice: the Euler configuration at
T/2 has a different size, and rescaling it gives a second (vx, vy) with a different T and the
same T*. In the free-fall file the two stop triangles of an orbit give two rows ("dual" i.c.s)
unless they are congruent ("self-dual", 236 rows). The record field
`derived.same_tstar_ids` lists the other row. Checked: integrating `fig8sat821` row 603 for T/2
and rescaling reproduces row 604 (vx, vy, T) to 1e-99.

## Definitions used by the source

**T\*, scale-invariant period.** T* = T |E|^(3/2), E the total energy of the starting state
(stated in arXiv:2203.02793, 2205.14709, 2308.16159, 2404.16526, 2503.00432, 2510.22802).
Scaling lengths by α scales T by α^(3/2) and E by 1/α, so T* does not depend on the size of the
orbit. All files are sorted by T*. Recomputed here for every row: see "Validation".

**Multipliers ("the 4 eigenvalues which determine the linear stability").** Eigenvalues of the
12×12 monodromy matrix of the full period in Cartesian coordinates. Eight of them equal 1; the
other four are published (`stability.pdf`; arXiv:2510.22802 section 4). They are invariant
under scaling. Types used by the source: elliptic (on the unit circle, exp(±2πiν)), hyperbolic
(real, ±exp(±μ)), loxodromic (exp(±μ ± iν)). "Linearly stable" means both pairs elliptic; the
971 paper notes that "spectrally stable" would be the more exact term.

**Stability angle** ν or ω: multiplier = exp(±2πi ν), given in turns, 0 < ν < 1/2.

**Syzygy sequence.** A syzygy is an instant when the three bodies are collinear; its symbol is
the label (1, 2 or 3) of the body between the other two (`syzygies.pdf`; method of Tanikawa and
Mikkola as cited by the papers). Conventions differ by file, all fixed here by integration:

| subset | covers | symbol → record body index | start/end |
|---|---|---|---|
| `stab971` | full period | 1→0 (starts at x=−1), 2→2 (middle), 3→1 (starts at x=+1) | t=0 syzygy written once |
| `euler12431` | full period | the same | t=0 and t=T both written; `length` = symbols − 1 |
| `sym4860_*` | full period of the **free-fall** state | 1→0, 2→1, 3→2 in `sym4860_free` | no syzygy at t=0 |
| `free24582` (236 self-dual rows) | first half period | 1→0, 2→1, 3→2 | no syzygy at t=0 |

For `sym4860` the file also gives the half length l = n/2 and the "unswapped" body (the one in
the middle at T/4; according to the paper it is the body at the centre of mass of the Euler
state, not re-checked here beyond the sequence symmetries). The properties listed in
`syzygies.pdf` hold for all 4,860 rows (palindrome, l odd, swap symmetry of the first half).
`sym4860_euler` records carry the same sequence, which refers to the free-fall labels.

**Free-group word.** Word in a, b, A = a⁻¹, B = b⁻¹ read from the orbit on the shape sphere with
the algorithm of Šuvakov and Dmitrašinović (American Journal of Physics 82, 609 (2014), as cited
on the 3bodychor164 page). Satellites of the figure-eight have the word (abAB)^k; k is the
"topological power". The loader stores the word where a file gives it and "(abAB)^k" where only
k is given.

## How rows of different files correspond

Every multi-file sub-site uses **the same row order in all its files** (row N of the data file,
block "i.c. N" of the multiplier file, row N of the syzygy or word file). Evidence
(`crosscheck.json`):

- Multipliers are properties of the orbit, so the two rows of one solution must have the same
  four numbers. All such pairs agree exactly: 286 pairs in `stab971`, 6,098 in `euler12431`,
  12,173 in `free24582`, 35 and 63 in the two choreography files. A shifted file would break this.
- The same orbit in two sub-sites has the same multipliers: 7 orbits `euler12431`/`stab971`,
  35 `euler12431`/`sym4860`, 53 `free24582`/`sym4860`, 9 `stab971`/trivial choreographies; and
  the same stability angles: 62 orbits `fig8sat821`/`stab971`, 35 `chor462`/`stab971`.
- `res_exponents.txt` row N equals the largest modulus of block N of `res_eigen.txt` (4,860 of
  4,860 and 24,582 of 24,582), and its second column is the logarithm of the first.
- Multipliers recomputed here from variational equations (double precision, only orbits that
  close below 1e-8 in double were scored; 40 rows tried per subset): 20 of 21 scored `stab971`
  rows, 12 of 13 `euler12431`, 26 of 26 trivial and 5 of 5 nontrivial choreographies and 1 of 1
  `free24582` agree with the published values to better than 1e-5. The two outliers agree to
  all published digits when redone in multiprecision (caveat 5). None of the 40 `sym4860_euler`
  rows tried closes in double, so that file was not recomputed.
- Syzygy sequences recomputed here agree with the files: 39 of 39 scored `stab971` rows and 24 of
  24 `euler12431` rows (double precision; rows that do not close in double were not scored),
  16 of 16 `sym4860_free` rows and 16 of 16 self-dual rows (multiprecision).
- One-orbit files equal the corresponding aggregate rows: 821, 462, 123 and 236 of each.
- The PDF tables agree with the text files to the printed digits (821, 462 and 123 rows).

## Overlap between sub-sites

Orbits shared by two subsets (equal T* to 40 digits) and identical starting states (equal vx,
vy to 25 digits), from `crosscheck.json`:

| pair | shared orbits | identical starting states |
|---|---:|---:|
| `stab971` and `fig8sat821` | 64 | 84 |
| `stab971` and `chor462` | 35 | 54 |
| `stab971` and `chor164_triv259` | 9 | 13 |
| `stab971` and `euler12431` | 7 | 8 |
| `stab971` and `euler421562` | 47 | 56 |
| `euler12431` and `euler421562` | 6,333 (all) | 12,431 (all) |
| `euler12431` and `sym4860` | 35 | 35 |
| `euler12431` and `free24582` | 22 | different parametrisations |
| `euler12431` and `fig8sat821` | 22 | 33 |
| `euler12431` and `new123` | 26 | 30 |
| `euler12431` and `chor462` / `chor164_triv259` / `chor164_nontriv` | 6 / 6 / 4 | 8 / 8 / 7 |
| `sym4860` and `free24582` | 53 | not compared (body labels differ) |
| `euler_add332` and `free24582` | 1 | different parametrisations |
| `sym4860` and `euler421562` / `euler_add332` | 76 / 1 | 76 / 1 |
| `fig8sat821` and `chor462` | 49 | 65 |
| `fig8sat821` and `chor164_triv259` | 49 | 65 |
| `chor164_triv259` and `chor462` | 50 | 69 |
| `fig8sat821` / `new123` / `euler_add332` and `euler421562` | 195 / 111 / 78 | 278 / 120 / 78 |
| `chor164_nontriv` / `chor164_triv259` / `chor462` / `free24582` and `euler421562` | 13 / 21 / 14 / 27 | 21 / 35 / 19 / n.a. |

590 of the 685 stable orbits of `stab971` occur in no other subset (leaving the large file
aside). Use `derived.tstar_key` (T* to 40 digits) to join orbits across subsets and
`derived.ic_key` to join identical Euler starting states. `load_all()` does **not** remove
duplicates.

## Validation (`validation.json`, `crosscheck.json`)

Run on 24 December 2026 with heyoka 7.15.0 (adaptive Taylor), numpy 2.5.5, mpmath 1.4.1.

### 1. T* test, every row

T |E|^(3/2) was recomputed with mpmath from the starting state the loader builds (E formulas
above) and compared with column 4. A row passes if the relative difference is below
10^-(d−3), d = number of digits printed.

| subset | rows | digits (min) | largest relative difference | failures |
|---|---:|---:|---:|---:|
| `stab971` | 971 | 97 | 7.1e-100 | 0 |
| `sym4860_euler` | 4,860 | 97 | 2.5e-98 | 0 |
| `sym4860_free` | 4,860 | 97 | 1.0e-99 | 0 |
| `euler12431` | 12,431 | 96 | 4.2e-99 | 0 |
| `euler_add332` | 332 | 98 | 1.1e-98 | 0 |
| `free24582` | 24,582 | 76 | 9.8e-80 | 0 |
| `fig8sat821` | 821 | 147 | 8.6e-150 | 0 |
| `chor164_nontriv` | 164 | 177 | 1.0e-179 | 0 |
| `chor164_triv259` | 259 | 178 | 6.9e-180 | 0 |
| `chor462` | 462 | 178 | 5.9e-180 | 0 |
| `new123` | 123 | 148 | 8.5e-150 | 0 |
| `euler421562` | 421,562 | 54 | 8.0e-59 | 0 |

("digits (min)" is lower than the nominal count where a number ends in zeros.) Because E uses
the masses, all positions and the velocity rule, this fixes the meaning of columns 1 to 4 for
all 471,427 rows. It does not by itself prove periodicity; the closure test does.

### 2. Closure test, sample of 40 per subset (480 records)

Sample: first 5, last 5, and 30 rows drawn with `random.Random(20261224).sample` from the rest.
Closure error = largest absolute difference of the 12 position and velocity components between
t = T and t = 0; nothing is rotated back.

Stage (a): double precision, tolerance 1e-18, from the floats the loader returns.
Stage (b), only if (a) gives 1e-10 or more: MPFR arithmetic (`heyoka.real`) from the original
decimal strings, tolerance 1e-30 at 128 bits, then 1e-40 at 168 bits, 1e-70 at 268 bits (and
higher if needed), starting at the rung suggested by the error growth seen in (a) or by the
published multiplier, and going up while the closure is 1e-20 or more.

What "small" means. A correct starting state with d good digits closes to about
(10^-d or the integration tolerance) × A, where A is the growth of a small error over one
period. A is at least the largest multiplier and is often much larger (close approaches; the
monodromy matrix is far from normal). A wrong parametrisation gives an error of order 1 at any
precision. So: below 1e-10 in double, or below 1e-20 in multiprecision while the double run
fails, is a confirmation; the published digits (60 to 180) would allow far smaller values; at the
tolerances used the 345 multiprecision runs end between 4e-64 and 4e-21.

| subset | confirmed | closed in double (<1e-10) | closed in multiprecision (<1e-20) | double closure: median / max | multiprecision closure: median / max |
|---|---:|---:|---:|---|---|
| `stab971` | 40/40 | 17 | 23 | 3.3e-07 / 3.8e-01, 1 not finite | 1.1e-35 / 4.7e-24 |
| `sym4860_euler` | 40/40 | 0 | 40 | 5.1 / 2.4e+03 | 1.3e-29 / 4.1e-21 |
| `sym4860_free` | 40/40 | 1 | 39 | 1.4 / 26, 6 not finite | 4.6e-30 / 1.1e-21 |
| `euler12431` | 40/40 | 7 | 33 | 4.0e-07 / 25 | 1.6e-33 / 9.2e-25 |
| `euler_add332` | 40/40 | 0 | 40 | 2.2e-04 / 53 | 1.4e-34 / 5.2e-31 |
| `free24582` | 40/40 | 0 | 40 | 1.3 / 12, 4 not finite | 5.9e-29 / 2.2e-22 |
| `fig8sat821` | 40/40 | 37 | 3 | 1.8e-12 / 1.2e-09 | 2.6e-27 / 2.0e-26 |
| `chor164_nontriv` | 40/40 | 0 | 40 | 3.8e-04 / 2.5 | 5.1e-31 / 3.2e-25 |
| `chor164_triv259` | 40/40 | 18 | 22 | 3.1e-10 / 4.1e-02 | 1.1e-31 / 1.0e-26 |
| `chor462` | 40/40 | 40 | 0 (not needed) | 5.8e-12 / 5.0e-11 | - |
| `new123` | 40/40 | 11 | 29 | 7.5e-09 / 5.7e-02 | 9.5e-36 / 1.8e-26 |
| `euler421562` | 40/40 | 4 | 36 | 1.1e-02 / 7.6 | 1.9e-48 / 9.2e-25 |
| **all** | **480/480** | **135** | **345** | | |

No sampled record failed to close. "Not finite" means the double-precision trajectory left the
true orbit and ran into a near-collision; the same records close in multiprecision. Three
records needed a second rung (stab971-0884, sym4860_free-1034, sym4860_free-1908).

Energy and angular momentum (multiprecision runs): largest |E(T) − E(0)| over all runs 3.5e-26;
largest |L(T)| 8.8e-31 (L(0) = 0 exactly). In double precision
the angular momentum stays below 1e-9 and the linear momentum is exactly 0 for Euler states.
Longest sampled period 9,057 (`euler_add332`); largest step count of one multiprecision run
38,298. Double closure against the published largest multiplier, sampled records:
median 6e-12 for |λ|max < 1e4; 7e-8 for 1e4 to 1e8; 6e-2 for 1e8 to 1e12; of order 1 above.

### 3. Other confirmations

See "How rows correspond" (multipliers, syzygies) and "The same orbit in both parametrisations"
(quarter- and half-period images).

## Caveats and anomalies found

1. **Double precision is not enough for most of these orbits.** Largest multipliers reach
   1e32 (`sym4860`, ln up to 73.4), 3e17 (`free24582`), 9e13 (`euler12431`), 2e21 (trivial
   choreographies). Even some linearly stable orbits of `stab971` (long, hundreds of syzygies,
   close approaches) lose 6 to 12 digits in one period: 23 of 40 sampled did not close below
   1e-10 in double, and row 884 reached only 5e-18 at tolerance 1e-30 (7e-30 at 1e-40).
   Rebuild states from `ic_strings` and integrate in extended precision.

2. **Many "linearly stable" orbits are marginal.** In `stab971` the smaller stability angle is
   below 1e-3 turns for 541 rows, below 1e-6 for 278, below 1e-10 for 149, below 1e-15 for 63
   and below 1e-20 for 12 (smallest 1.9e-21, row 206). Such a multiplier pair lies within
   about 1e-19 of +1. The authors state that they verified these with 40 correct digits and
   discarded cases they could not decide; this was not re-derived here. No angle is close to
   1/2 (largest 0.49995). The 971 paper states that all rows satisfy the non-resonance condition
   of order ≤ 4 (no integers with k1 ω1 + k2 ω2 = k0, 0 < |k1| + |k2| ≤ 4). Recomputed here
   with 45-digit arithmetic (`crosscheck.json`, `stability.stab971_distance_to_resonances_of_order_le_4`):
   no row is exactly resonant, but the distance of k1 ω1 + k2 ω2 from the nearest integer is
   below 1e-3 for 553 rows, below 1e-6 for 278 and below 1e-10 for 149. Almost all of that is
   the small second angle (order-1 resonance ω ≈ 0); for combinations that involve both angles
   60 rows are within 1e-3 and 4 within 1e-6 (rows 910/911 at 1.9e-7 and 853/854 at 9.7e-7,
   both ω1 − 3 ω2). Any use of these rows as "stable" or "non-resonant" examples should set its
   own margin. In `fig8sat821` 12 of 82 and in `chor462` 22 of 150 stable rows have an angle
   below 1e-6.

3. **Two flag conflicts between sub-sites for the same starting state.** `stab971` rows 197
   and 354 (stable, second angle 2.9e-19 and 2.4e-18) are the same starting states as
   `fig8sat821` rows 648 and 766, which the 2022 table does not mark stable. The newer paper
   used more digits; the loader reports each source's own flag.

4. **Equal T\* to 25 digits does not prove the same orbit.** 39 pairs of rows in `fig8sat821`
   (14), `chor462` (24) and `chor164_triv259` (1) have different T* that agree to better than
   1e-12 relative. In 28 of them exactly one row is flagged stable (the "special pairs" of the
   papers: a stable orbit and its hyperbolic-elliptic twin); their gaps run from 5.5e-13 down
   to 9.1e-31. In the other 11 neither row is flagged stable. `fig8sat821` rows 607 and 608
   agree in T* to 50 digits (relative gap 1.8e-50) and are nevertheless two different orbits:
   each one closes to 1e-138 at 500-bit precision and each is its own half-period image, while
   their (vx, vy) differ in the second digit. `derived.tstar_key` uses 40 digits, so it merges
   exactly this one pair; `derived.same_tstar_ids` uses all printed digits and does not.

5. **Multipliers recomputed in double precision can be wrong in the third digit, the published
   ones are right.** In the double-precision recheck `stab971` row 92 gave one pair that
   differs from the published one by 3.7e-3, and `euler12431` row 3179 (largest multiplier 8e8)
   by 3.6e-5, although both orbits close to 9e-9 and 3e-9 in double. Redone with 268-bit
   arithmetic (tolerance 1e-70, eigenvalues with mpmath at 70 digits) the recomputed
   multipliers agree with the published ones to 1.9e-41 and 3.5e-21, that is to all 40 and all
   20 printed digits. The monodromy matrices are strongly non-normal; do not classify
   stability of these orbits from a double-precision monodromy matrix.

6. **Stability angles of the 821 and 462 databases come from PDF tables** converted with
   `pdftotext`. All 82 and 150 rows were parsed and they agree with the 40-digit angles of
   `stab971` for the 62 and 35 shared orbits, but the path is more fragile than a text file.
   Without `_derived/*.txt` the loader still works and omits these angles.

7. **Counts that differ from the page titles.** The root page says "164 nontrivial
   choreographies"; the sub-site also holds 259 trivial ones (subset `chor164_triv259`), 69 of
   which are rows of `chor462`. The 3bodyeuler page describes the large file as "T* < 200";
   its last rows have T* up to 211.4 (the paper says the method can return slightly larger T*).

8. **Journal reference of the 821 paper** differs between arXiv and Crossref (see "Papers").

9. **Not verified here:** the published multipliers of orbits that double precision cannot
   follow (all sampled rows of `sym4860`, nearly all of `free24582`) were checked only for internal
   consistency (pairs, cross-site equality, class counts 4 loxodromic / 198 hyperbolic-elliptic
   / 4,658 hyperbolic-hyperbolic as stated in the paper), not recomputed. The free-group words
   and the choreography flags were not recomputed. The articles behind sub-sites 3bodychor164
   and 3bodyfree (b) were not read.

## Record layout (loader)

`id` = `hristov-<subset>-<row>` (row is 1-based and zero padded; it is the row of the main data
file, which is the source's own numbering). `source` = `"hristov"`; two extra keys `subset`
(loader subset name) and `subsite` (folder of the sub-site) say where the row comes from. `ic_strings` holds `parametrisation`, the two
parameters (`vx`, `vy` or `x`, `y`), `T`, `T_star` exactly as printed, and for free-fall
`free_vertex_body_index`. `given` holds what the source provides; multipliers are kept as
`[real, imaginary]` strings. `derived` holds values computed in the loader: `energy`,
`tstar_key`, `ic_key`, `same_tstar_ids`, and where multipliers exist `stability_class`
(`elliptic-elliptic`, `hyperbolic-elliptic`, `hyperbolic-hyperbolic`, `loxodromic`),
`linearly_stable` and `max_abs_multiplier`. Where the source gives both a flag and multipliers
the two agree for every row (0 mismatches in `stab971`, `euler12431`, `chor164_triv259`).

## Note added 25 December 2026: sealed files

Added without changing the text above (`notes/11_completeness_review.md`, finding 2).
`validation.json`, `validation_checkpoint.jsonl` and `crosscheck.json` were moved to `data/hristov/sealed/`, because they hold stability data of lock-box subsets (tier
`"lockbox"` in `rfi.catalog.TIERS`). At the old paths lie stripped copies: every record and
every summary of a lock-box subset is removed, the rest is unchanged. A key cited above that
belongs to a lock-box subset now exists only in the sealed original, which may not be opened
before the opening of that subset. Some lines above state stability results of lock-box
subsets in words; `data/SEALED_FILES.md` section 6 lists the line numbers known so far. The
table of sealed files, the rule and the state of the scripts are in `data/SEALED_FILES.md`.
`validate.py` and `crosscheck.py` no longer read or recompute stability data of the lock-box
subsets, and `python loader.py <subset>` prints key names only.
