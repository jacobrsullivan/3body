# Family rules (frozen)

Written 24 December 2026, before any stability field of any subset (development subsets
included) was read by the agent that built the index. Implemented in
`02_build_index.py` (`assign_families`). The SHA-256 of this file is recorded in `README.md`;
`04_flags_by_family.py`, the only script of this experiment that reads stability flags, was run
after that.

Inputs used: masses, starting states, periods, relative rotation, orbit names, free-group words,
syzygy sequences, topological powers, the subset a record belongs to (except the view
`euler_stable8`, whose membership is a stability statement and is ignored). Nothing else.

## What a family is

A family is the unit that must stay on one side of every split and that is resampled as a whole
for intervals (notes/04 section 4). Every orbit (`orbit_id`) has exactly one family. Records of
the same orbit therefore always share a family, whatever subset they come from.

## Rules, in order of precedence

An orbit takes the family of the highest rule that applies to any of its records. If two
families of the same rule meet in one orbit, the two families are merged.

| # | `family_rule` | applies to | `family_id` |
|---|---|---|---|
| 1 | `mass_sheet` | `liliao_large` planar mass continuations: `nonhier135445`, `roadmap_case1`, `roadmap_case2` | one family per continuation sheet: `LL-NH`, `LL-RM1`, `LL-RM2` |
| 2 | `spatial_name` | `liliao_large/spatial10059` (and its view `pianotrio`) | one family per orbit name `O_n` across all m3: `LL3D-O<n>`. Names that share an orbit (the same orbit listed twice, or a listed multiple cover of a listed orbit) are merged, and so are names linked by a twin pair (two distinct orbits whose scale-free period and time-averaged fingerprint agree within tolerance while their extrema differ; README, "Twins") |
| 3 | `bench_construction` | `benchmarks` built from a closed form | `BENCH-lagrange`, `BENCH-euler`, `BENCH-hierarchical_circular` |
| 4 | `fig8_source` | equal masses, planar, zero angular momentum: any orbit with a record in `fig8sat821`, `chor462` or `chor164_triv259` (the source names it a satellite of the figure-eight and gives its topological power or the kind "trivial choreography"), and the benchmark figure-eight | `EQ-FIG8` (progenitor: the figure-eight) |
| 5 | `fig8_topology` | same class of orbits: any orbit for which a source gives a free-group word or a full-period syzygy sequence whose reduced cyclic class is a power of `123` (the class of the figure-eight; `rfi.canonical.topological_class`) | `EQ-FIG8` |
| 6 | `euler_cell` | same class of orbits, any other orbit with at least one listed Euler ("isosceles collinear") starting state (vx, vy) | region of the Euler plane: `EQ-E-r<i>p<j>`, i = band of rho = (vx^2 + vy^2) / (5/6) in 4 equal bands of [0, 1], j = sector of phi = atan2(vy, vx) in 6 sectors of 15 degrees. The state used is the listed Euler state of the orbit with the shortest period T (an orbit of symmetry type II has two) |
| 7 | `freefall_cell` | same class of orbits, listed only by free-fall starting states | region of the free-fall plane (Sofia convention, third body at (x, y), the other two at (-1/2, 0), (1/2, 0)): `EQ-F-x<i>y<j>`, x bands [0, 0.25), [0.25, 0.5]; y bands [0, 0.3), [0.3, 0.6), [0.6, 1]. The state used is the listed stop triangle with the shortest period T |
| 8 | `unequal_word_link` | `liliao_planar/unequal1349`: masses (1, 1, m3) | the family of the `equal695` orbit whose free-group word has the same reduced cyclic class, when exactly one `equal695` orbit has that class |
| 9 | `unequal_word` | `liliao_planar/unequal1349`, otherwise | one family per reduced cyclic class of the word, across m3: `LLU-W-<hash>` |
| 10 | `freefall_mass_triple` | `liliao_planar/freefall316`, unequal masses | one family per mass triple: `LLF-m<m1>_<m2>_<m3>` |

Why "equal masses, planar, zero angular momentum" is treated as one class: it is the common
class of all Sofia subsets, of `liliao_planar/equal695` and of the 30 equal-mass rows of
`liliao_planar/freefall316`.

## Reasons and known weaknesses (stated before looking at any flag)

- Rule 1. All rows of one table were obtained by continuation in (m1, m2) from one seed, and
  stability varies smoothly along a continuation. One family each is the conservative choice;
  it leaves only three planar mass families, of which two are development and one lock-box.
- Rule 2 is the rule given in the task. **It does not follow continuation lineages:** in the
  source table n numbers the orbits of one m3 by increasing period (checked: for each of the 20
  values of m3 the names run 1..N without gaps and T increases with n), so `O_5(0.4)` and
  `O_5(0.5)` are the fifth-shortest orbits of two different mass slices and need not be related.
  The column `family_alt` gives a second grouping for this subset that does not depend on the
  names: one family per canonical topological sequence of the source (all relabellings of the
  three symbols, rotation, reversal, stutters removed), merged over orbits listed twice. Which of
  the two is used for the lock-box is a protocol decision; neither is a verified lineage.
- Rules 4 and 5 put the figure-eight and everything that is topologically a power of it into one
  family, however high the power. "When in doubt, merge."
- Rules 6 and 7 are a grid, not a dynamical classification. Two orbits on either side of a cell
  border are in different families although they may be neighbours; a split "by region" should
  therefore leave a gap between training and test cells (notes/04 section 4). The grid was fixed
  from the ranges of the starting-state parameters only.
- `subfamily_id` refines rules 6 and 7 by the primitive root of the reduced cyclic syzygy class
  where a source gives a word or a syzygy sequence (`?` where none is given; `0` for the trivial
  class). It is offered for stratified reporting. It is NOT a safe unit for splitting: most orbits
  have no word or sequence, and a class is known only for orbits that some source singled out.
- Rule 8 assumes that an unequal-mass orbit with the same word as an equal-mass orbit is its
  continuation in m3. The 2018 paper is recalled to describe a continuation from the equal-mass
  orbits; that was not re-read for this experiment, and an equal word does not prove a common
  lineage. The assumption only ever merges.
- Rule 10 merges all free-fall orbits of one mass triple. No lineage information is given.
- Orbits whose identity could not be established (no usable fingerprint, no source statement)
  are kept as their own orbit and still receive a family from the rule of their subset.
- Twin candidates (column `twin_group`) are merged into one family only by rule 2. Under the other
  rules the two members of a twin pair usually fall into the same family anyway; the pairs that do
  not are listed in `results/012_canonical/index_summary.json`
  (`twin_pairs_in_different_families`). A split should keep a `twin_group` on one side.
