# Fact-check of REPORT.md (top-level report)

Written 25 December 2026 by a fact-checking agent that did not write the report. Units: G = 1.
Checked version: `REPORT.md`, 143 lines, file time 25 December 12:15. Line numbers (L..) refer to that version.

**Method.** Every number, count, interval, comparison and verdict in `REPORT.md` was traced to a machine-written
source and compared. Where a per-orbit table exists the value was recomputed for this note (marked "recomputed").
No report, protocol, logbook, source, data or result file was changed. No sealed subset was loaded,
`RFI_UNSEAL_LOCKBOX` was never set, and git was not used. Paths are relative to `investigations/rf-influence-v1/`.

**Short names for sources.**

| Short name | File |
| --- | --- |
| T080 | `results/080_lockbox/liliao_large__nonhier135445/analysis/tables.md` |
| V080 | `results/080_lockbox/liliao_large__nonhier135445/analysis/verdicts.json` |
| S080 | `results/080_lockbox/liliao_large__nonhier135445/analysis/summary.json` |
| O080 | `results/080_lockbox/liliao_large__nonhier135445/analysis/orbit_table.csv` |
| T090 | `results/090_replication/analysis_amendment3/tables.md` |
| S090 | `results/090_replication/analysis_amendment3/summary.json` |
| C090 | `results/090_replication/analysis_amendment3/check_headline.json` |
| O090 | `results/090_replication/analysis_amendment3/orbit_table_R2b.csv`, `orbit_table_R4.csv`, `orbit_table_R3.csv` |
| R090 | `experiments/090_replication/README.md` |
| C082 | `results/082_opening1_recompute/comparison.md` |
| R083 | `experiments/083_opening1_remeasure/README.md`, `results/083_opening1_remeasure/part1_tables.md`, `part2_tables.md` |
| R084 | `experiments/084_opening1_diagnosis/README.md` |
| Q1 | `results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv` |
| Q3, Q4 | `results/084_opening1_diagnosis/q3_tables.md`, `q4_tables.md` |
| T020, R020 | `results/020_hill_dev/tables.md`, `experiments/020_hill_dev/README.md` |
| T010, A010 | `results/010_label_audit/tables.md`, `results/010_label_audit/audit_records.csv` |
| T011 | `results/011_labeller_b/tables.md` |
| R060 | `experiments/060_twist_dev/README.md` (part 4) |
| NF | `src/rfi/normal_form.py` (functions `scores`, `resonance_action`, `resonances`) |
| PROV | `data/liliao_large/PROVENANCE.md` (read as a document; no catalogue was loaded) |

## Result in brief

- Items checked: **113**. OK: **64**. Not OK: **49** (WRONG 10, OVERSTATED 11, MISSING 14, WORDING 12, UNSUPPORTED 2).
- Every headline number of the sealed test and of the replication was found in its machine-written source.
  Recomputed here from the per-orbit tables: all six rank correlations of the sealed family, the S4 - S0
  difference, the counts 34 of 64 and 0 of 276, the three replication sets, 1.26 and 77%, 20 of 30, 1,210,
  281 of 971, and S2 itself for all 141 orbits. One interval end is wrong by rounding (0.97 should be 0.96).
- The errors are in the words around the numbers: the definition of "sealed", the S2 formula, how fresh and how
  independent the replication was, one sentence about the linear margin that a development result contradicts,
  and several places where a limit stated in `REPORT_part_B.md` was dropped.

## Most important corrections

1. **"Sealed family" is defined wrongly (F14).** The report says nobody looked at its stability data before the
   freeze. PROV and `LOGBOOK.md` entry 3 show that the data-acquisition step read the family's flag count
   (13,315 flagged stable) and checked 50 of its orbits against their flags, before the seal was set.
2. **The S2 formula is wrong as printed (F62, F66).** It omits the absolute value and the restriction to modes
   whose Krein sign allows the shift (R060 part 4; NF `resonance_action`). Recomputed on the 141 sealed-family
   orbits: read literally the printed formula gives a negative number for 134 of them; with absolute values but
   no restriction it changes S2 for 62 of 141 (median factor 4.1, largest 66) and the rank correlation falls
   from 0.894 to 0.766. S2 is also an action (a squared amplitude), not a "displacement".
3. **The replication is described as cleaner than it was (F38, F39, F40, F45, F85, F87, F110).** 25 of the 101
   orbits of the equal-mass set had been measured before the rule was written; the "second mass family" is the
   development family on which the scores were chosen; the rule is the second replication rule, and under the
   first the result is "not replicated"; the frozen protocol's own replication requirement (orbits generated
   after the freeze, independent recomputation) is not met; the equal-mass set is nearly one family (97 of 101)
   and 99 of its 101 orbits were followed for 300 periods.
4. **"The linear margin did not rank the radius in the right direction on any set measured" is false (F77).** On
   the development pilot it ranked it at 0.56 under the frozen label (`PROTOCOL.md` section 5).
5. **"Recomputed all 220 numbers behind the four verdicts" overstates the check (F82).** 210 equal, 4 equal within
   bootstrap noise, 6 with nothing to compare; and the check was made before the outside-the-box orbits were
   scored, so the final H-boundary verdict was not recomputed.
6. **The definition of "regular" in Terms omits the departure condition (F07)** that section 5 then calls a flaw,
   and the "did not work" table blames the failure of the yes/no test on small regular regions when the larger
   cause is that condition (F76).
7. **H-boundary and the post-freeze check (F35, F102):** "too few linearly stable orbits exist" and "the stable
   part of the family does not extend there" rest on 538 of 4,226 planned mass points; the rest were not tried.
8. **Smaller factual errors:** interval end 0.97 should be 0.96 (F42); "recalled formulas" should be "formulas
   read in two papers" (F81); "three amendments" should be four (F99); "machine accuracy" is not supported (F75).

## Table

Verdicts: OK, WRONG, UNSUPPORTED, OVERSTATED, WORDING, MISSING. An empty last column means no change is needed.

| # | Location | What it says | What the source says | Source | Verdict | Exact replacement text |
| --- | --- | --- | --- | --- | --- | --- |
| F01 | L1, title | "What sets the regular region around a repeating three-body orbit" | The evidence is rank correlation between a computed score and a measured radius; no test of cause was made (R060 "Limits": "S2 and S3 are heuristics") | T080; R060 | OVERSTATED | "What ranks the size of the regular region around a repeating three-body orbit" |
| F02 | L3 | Not reviewed by a mathematician; nothing is a proof; no claim of originality | Same in `CHARTER.md` and `PROTOCOL.md` section 8 | `CHARTER.md`; `PROTOCOL.md` | OK | |
| F03 | L5, sentence 1 | "A quantity computed from one repeating orbit alone predicts how large the region of regular motion around that orbit is." | Shown: rank correlations 0.894 (sealed, post hoc for S2), 0.940 and 0.425 (replication). Absolute size is exploratory. Defined only for linearly stable orbits with a computable twist | T080; T090; R084 | OVERSTATED | "A quantity computed from one linearly stable repeating orbit alone ranks orbits by the measured size of the region of regular motion around them." |
| F04 | L5, sentence 3 | "It ranked the measured size ... on a sealed family of orbits and on two further sets, where the standard linear stability margin did not rank it." | Numbers right. On the sealed family S2 was not the registered score (S4 was); S4 failed on one of the two further sets | T080; T090; `PROTOCOL.md` Amendment 3 | MISSING | "On a sealed family the score registered in advance (S4, the smaller of S2 and a second estimate) met its pass mark, and S2, read after the fact, ranked the radius better still. On two further sets S2 met a rule written before they were measured, with the caveats of section 5; S4 met it on one. The standard linear stability margin did not rank the radius on any of these sets." |
| F05 | L5, sentence 4 | Yes/no prediction failed its pre-set bar | H-regular "not met" | V080 | OK | |
| F06 | L5, sentence 5 | No short formula found that replaces the full calculation | H-compress not met (sealed); no compact law on the development family | V080; `experiments/031_boundary_symbolic/README.md` | OK | |
| F07 | L11, Terms "Regular" | "not chaotic, no escape, no near-collision" | The frozen label also requires "not departed" (excursion at most 10 times that of the first period) and energy error below 1e-9. L109 of the report says so itself. Every count under the frozen label uses the fuller definition | `PROTOCOL.md` section 2 "Primary regularity label" | MISSING | "- **Regular:** a neighbour whose motion stays orderly for a stated number of periods: not chaotic, no escape, no near-collision, and, in the frozen test label, no swing out to more than ten times its first-period excursion. Section 5 explains why that last condition turned out to be a flaw. Every measurement here is "regular for N periods at distance ρ", never "forever"." |
| F08 | L11 | Never "forever" for a measurement | Same rule | `PROTOCOL.md` sections 2 and 8 | OK | |
| F09 | L12, Terms | Radius ρ₅₀: distance within which at least half the neighbours are regular | rho_50 = distance at which the share falls to 1/2 | `PROTOCOL.md` section 2 | OK | |
| F10 | L13, Terms "Linearly stable" | "small displacements do not grow exponentially, to first order" | Verdicts are for displacements in the plane only ("Perturbation class: in the plane for planar orbits"; T080 header) | `PROTOCOL.md` section 2; T080 | MISSING | "- **Linearly stable:** small displacements within the orbit's plane do not grow exponentially, to first order. Displacements out of the plane were not tested. The **margin** says by how much." |
| F11 | L14, Terms | Stability angles in turns per period | "stability angles omega_1 <= omega_2 (turns, in (0, 1/2))" | NF module docstring | OK | |
| F12 | L15, Terms | Resonance: whole-number combination that is itself a whole number | "k1 w1 + k2 w2 = k0" | NF `resonances` | OK | |
| F13 | L16, Terms | Twist: how the rhythms change with displacement | Normal form "theta -> theta + omega + tau I" | NF module docstring | OK | |
| F14 | L17, Terms "Sealed family" | "a catalogue family whose stability data nobody on the campaign looked at until the test was frozen" | Before the seal, data acquisition read the family's flags: "`nonhier135445`: 13,315 S, 122,130 U", and a spot check computed multipliers for 50 of its orbits and compared them with the flags (50 agree). `LOGBOOK.md` entry 3 records "135,445 (13,315 flagged stable)". `REPLICATION.md` says these scripts "touch sealed information". The freeze entry reasons with "nine tenths of a family is linearly unstable", which is this family's flag share (122,130 of 135,445), not the development family's (19,156 of 35,895). One orbit of the family (equal masses) is also in an open catalogue | PROV (flag table; "Spot check of the flags"); `LOGBOOK.md` entries 3 and 6; `REPLICATION.md` "Things to know about the data step"; `results/012_canonical/lockbox_orbits_in_open_tiers.csv` | WRONG | "- **Sealed family:** a catalogue family whose stability data were locked away from the campaign's development and test code until the test was frozen. The lock was set after data acquisition: before it, the acquisition step had read the family's count of stability flags (13,315 flagged stable) and checked 50 of its orbits against their flags (`data/liliao_large/PROVENANCE.md`; `LOGBOOK.md` entry 3)." |
| F15 | L21 | Owner's goal, paraphrased | Matches the verbatim goal | `CHARTER.md` | OK | |
| F16 | L23 | Design review: cannot fail as written | Same | `PROTOCOL.md` section 1; `notes/04_red_team_design_review.md` | OK | |
| F17 | L23 | Four statements, pass marks fixed before opening | Bars in section 7 of the frozen protocol; freeze checksum in the logbook | `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md`; `LOGBOOK.md` entry 6 | OK | |
| F18 | L27 | H-regular: distance 1e-4, 2,000 periods | Same | `PROTOCOL.md` sections 1, 2 | OK | |
| F19 | L28 | H-graded statement | Same (S4 against S0) | `PROTOCOL.md` section 1 | OK | |
| F20 | L29 | H-boundary: "A formula fitted to a few orbits of a family" | P1 is a spline through 1,000 anchor orbits (nested sizes 30, 100, 300 reported; the bar is at 1,000) | `PROTOCOL.md` sections 5, 7; V080 `anchor_size_of_the_bar` | WORDING | "A fit through 1,000 of a family's orbits predicts which of its other orbits are linearly stable, inside and just outside the catalogued mass range" |
| F21 | L30 | H-compress statement | Same (K = 16 for the bar) | `PROTOCOL.md` sections 1, 7 | OK | |
| F22 | L32 | 135,445 orbits; m₁ 0.8 to 1.1, m₂ 0.7 to 1.2, m₃ = 1 | Same | `PROTOCOL.md` section 4; T080 | OK | |
| F23 | L32 | "Of these, 13,315 are linearly stable." | 13,315 linearly stable, 121,213 linearly unstable, 917 undecided in double precision | T080 "Family and sample" | MISSING | "Of these, 13,315 are linearly stable, 121,213 linearly unstable and 917 undecided in double precision." |
| F24 | L32 | 417 orbits sampled | 417 | T080; O080 (recomputed: 417 rows) | OK | |
| F25 | L32 | "133,440 neighbour simulations of 2,000 periods" | 133,440 runs; most runs around linearly unstable orbits stop early at a close approach or escape (for example un5: close 5311, escape 773 of 6,144 at the Y distance) | T080 "Horizon flips" and "O1 x O3 by stratum" | WORDING | "ran 133,440 neighbour simulations of up to 2,000 periods (a run stops early at an escape or near-collision)" |
| F26 | L38 | H-regular: Not met | "not met" | V080 | OK | |
| F27 | L38 | Linearly unstable with regular neighbours: 0 of 276 (bar met) | 0 of 276; exact 95% upper bound 0.044, needs at most 0.05; `holds: true`. Recomputed: 0 of 276 | V080; O080 | OK | |
| F28 | L38 | 34 of 64 | 34 of 64; exact lower bound 0.421. Recomputed: 34 of 64; Clopper-Pearson one-sided lower bound 0.4214 | V080; O080 | OK | |
| F29 | L38 | "against a bar of about 60" | Computed here: the smallest count of 64 whose exact one-sided 95% lower bound reaches 0.85 is exactly 60 (59 gives 0.8427, 60 gives 0.8627) | bar: `PROTOCOL.md` section 7; computed with `scipy.stats.beta.ppf(0.05, k, 65 - k)` | OK | optional: "against a bar of 60" |
| F30 | L39 | H-graded: Met | "met" | V080 | OK | |
| F31 | L39 | "linear margin -0.05, registered score S4 0.84, S2 0.89" | S0 -0.048, S4 0.838, S2 0.894 (recomputed: -0.0485, 0.8377, 0.8943). S2 was not registered for the sealed test | T080; O080; `PROTOCOL.md` section 5 | MISSING | "Rank correlation with the measured radius: linear margin -0.05, registered score S4 0.84, S2 (not registered for this test; read after the fact) 0.89." |
| F32 | L39 | "Difference S4 minus margin 0.89, lower bound 0.74 (bar 0.10)" | 0.886, lower bound 0.740 (recomputed difference 0.8861). The bar has two parts: difference at least 0.10, lower bound above 0 | V080; `PROTOCOL.md` section 7 | WORDING | "Difference S4 minus margin 0.89 (bar: at least 0.10), lower bound 0.74 (bar: above 0)" |
| F33 | L40 | H-boundary: Uninformative | "uninformative" | V080 | OK | |
| F34 | L40 | "99.8% against 95.0% for the best label-only model" | Balanced accuracy 0.99815 against 0.94985 (mlp), at 1,000 anchors; 65 against 2,458 wrong verdicts of 133,528 | T080; V080 | OK | optional: add "balanced accuracy" before "99.8%" |
| F35 | L40 | "Outside it too few linearly stable orbits exist to score" | 538 of 4,226 planned mass points were tried (cut for cost, Amendment 2): 139 orbits generated, 4 linearly stable, 135 linearly unstable. The other 3,688 points were not tried | `PROTOCOL.md` Amendment 2; `LOGBOOK.md` entry 8; T080 "Post-freeze orbits"; `REPORT_part_B.md` section 8 item 4 | OVERSTATED | "Outside it the test was cut for cost to 538 of 4,226 planned mass points. These gave 139 orbits, of which only 4 were linearly stable, fewer than the 30 needed to score." |
| F36 | L40 | "on the 139 orbits found the formula does no better than chance" | P1: TP 0, FN 4, FP 2, TN 133; balanced accuracy 0.493; plain accuracy 0.957. The figure rests on 4 linearly stable orbits | V080 `postfreeze` | WORDING | "On those 139 the formula missed all 4 linearly stable orbits (balanced accuracy 0.49, the level of chance; with 4 orbits this settles nothing)." |
| F37 | L41 | H-compress: Not met; no better than a constant guess up to 64 harmonics | Balanced accuracy 0.500 at K = 0, 4, 8, 16, 32, 64. Recomputed: no sampled orbit predicted linearly stable at any K | T080 "H-compress"; O080 | OK | |
| F38 | L43 | Replication "on orbits never measured before" | "25 of the 101 orbits of R2b had been measured in R2, and R2's result was known when the amendment was written". R4: none measured before. On the 76 R2b orbits with no earlier measurement S2 gives 0.512 [0.316, 0.662], conditions met (descriptive) | T090 "Beside the registered analysis of R2b"; R090 section 11.2 item 4 | WRONG | see F39 (one replacement for the whole sentence) |
| F39 | L43 | "with the rule written first" | The rule is Amendment 3's, the second replication rule. Under Amendment 1's rule the result is "not replicated under the rule of Amendment 1 (R1 uninformative)", and Amendment 3 requires that this be reported | T090 "Verdicts"; S090 `overall.under_the_rule_of_amendment_1`; `PROTOCOL.md` Amendment 3 | MISSING | "**Replication of the graded result**, under a rule written before these measurements (Amendment 3). This was the second replication rule: under the first (Amendment 1) the result is "not replicated", because one of its sets could not be built. 25 of the 101 orbits of the second set below had been measured once before, at a shorter horizon, and that result was known when the rule was written; on the other 76 the rank correlation of S2 is 0.51 [0.32, 0.66]." |
| F40 | L47 | Set: "Fresh sample of a second mass family" | R4 is `liliao_large/roadmap_case2`, the development family on which the scores were chosen. In the protocol "second mass family" is R3 (`roadmap_case1`), which was uninformative. R090: "R4 is a fresh sample of the family on which the scores were developed, not a new family" | T090 "Set R4"; `PROTOCOL.md` Amendments 1 and 3; R090 section 11.2 item 1 | WRONG | "Fresh sample of the development mass family (the family on which the scores were chosen; these 48 orbits were not measured before)" |
| F41 | L47 | 48 orbits | 48 | T090; O090 | OK | |
| F42 | L47 | "0.94 [0.88, 0.97]" | 0.940 [0.879, 0.965]; unrounded upper end 0.96473. Recomputed point value 0.9395 | T090; C090 `R4.primary@final...spearman_interval_summary` | WRONG | "0.94 [0.88, 0.96]" |
| F43 | L47 | Linear margin "-0.21 [-0.54, 0.10]" | -0.209 [-0.541, 0.101]. Recomputed -0.2086 | T090; O090 | OK | |
| F44 | L47 | Verdict Met | R4, S2: met | T090 | OK | |
| F45 | L48 | Set: "Distinct equal-mass orbits from another research group's published set" | Right as far as it goes. Not said: the set is the 160 records (of 971) that double precision could label and give a twist for, reduced to 101 distinct orbits; "97 of its 101 orbits have the family `EQ-FIG8`" (the figure-eight and its satellites); 99 of 101 followed for 300 periods | S090 `sets.R2b.selection` (`eligibility_counts`, `horizon_counts`); R090 section 11.2 items 3 and 6 (the 97 was not recomputed here) | MISSING | "Distinct equal-mass orbits from another research group's published set (nearly one family: 97 of 101 are the figure-eight and its satellites; 99 of 101 followed for 300 periods)" |
| F46 | L48 | 101 orbits | 101 | T090; O090 | OK | |
| F47 | L48 | "0.43 [0.23, 0.59]" | 0.425 [0.227, 0.593]. Recomputed 0.4254 | T090; O090 | OK | |
| F48 | L48 | Linear margin "-0.28 [-0.45, -0.11]" | -0.281 [-0.448, -0.107]. Recomputed -0.2807 | T090; O090 | OK | |
| F49 | L48 | Verdict Met | R2b, S2: met | T090 | OK | |
| F50 | L50 | S2 met the rule on both sets; S4 on the first only | "S2: replicated"; "S4: replicated on one further family set" (R4) | T090 | OK | |
| F51 | L56 | Layer 1: the periodic tidal field over the whole period fixes linear stability | Fixed background (Hill, Floquet) | `PROTOCOL.md` section 1 | OK | |
| F52 | L58 | "it reproduces the standard stability calculation exactly" | Numerical agreement to 1e-6 (scaled) at K = 256 for 21 of 21 benchmarks, 1,500 of 1,500 and 300 of 300 development orbits; for long equal-mass orbits K = 256 is too small (22 of 245) | R020 section 5.1 | WORDING | "Written as a table of rhythms with every harmonic kept, it reproduces the standard stability calculation (to 1e-6 on the 1,821 development orbits where enough harmonics were kept). This is a second way of computing the same thing, not a prediction." |
| F53 | L59 | "The time-averaged pull pushes neighbours away." | All four in-plane directions repel for 2,244 of 2,248 records; for the four hierarchical benchmarks three repel and one attracts weakly (eigenvalue -0.002 to -0.010 scaled). R020: ""Repels in every direction" ... is not general" | T020 table Td; R020 section 5.5 | OVERSTATED | "The time-averaged pull pushes neighbours away: in all four in-plane directions for 2,244 of the 2,248 development-catalogue records examined, and in three of the four for the other 4." |
| F54 | L59 | "For all 2,248 orbits examined, the averaged pull alone says "unstable"." | K = 0 verdict linearly unstable for 2,248 of 2,248 (21 + 1,500 + 300 + 100 + 254 + 73). The sentence is exactly true. They are development-tier records, some orbits listed twice | T020 table Td; R020 section 5.0 ("Counts are records, not distinct orbits") | OK | optional: "For all 2,248 the averaged pull alone says "linearly unstable"." |
| F55 | L59 | "Where an orbit is stable, the stability comes entirely from the oscillating part." | Follows from F54 and F52 | T020 | OK | (wording: see F113) |
| F56 | L60 | Rotating triangle: table has two entries; reduces exactly to Routh's criterion | "its table holds only harmonics 0 and +-2"; symbolic derivation gives beta < 1 | `experiments/002_routh_symbolic/routh_from_tidal_table.py`; `LOGBOOK.md` entry 1 | OK | |
| F57 | L62 | Linear stability does not say how far the orderly motion extends | Consistent with F60 | T080 | OK | |
| F58 | L62 | Distance "ranged from below 0.00001 to about 0.01" | Under the frozen label: 28 of 141 below the smallest distance 1e-5, largest 0.0107 (recomputed). With the departure condition off only 4 are below 1e-5 (Q1, recomputed), and R084 says of the 28 that 26 have a radius "undefined by the label and not small by the dynamics" | O080; Q1; R084 section 6.2 | OK | optional: add "(under the frozen label; with its flawed condition off, 4 of 141 are below 0.00001)" |
| F59 | L62 | "1 is roughly the orbit's own size" | Norm divides displacements by the orbit's mean size ell and mean speed u | `src/rfi/neighbourhood.py` docstring | OK | |
| F60 | L62 | "rank correlation -0.05, interval -0.21 to 0.11" | -0.048 [-0.213, 0.111] | T080; S080 `h_graded.primary.spearman.S0` | OK | |
| F61 | L64 | "What carries it is resonance reached through twist. ... At some displacement they hit a resonance, and beyond it orderly motion breaks up." | Stated as fact; it is the idea behind S2, not a tested mechanism. Exploratory, same 141 orbits: size of the twist alone 0.836, distance to the nearest low-order resonance alone 0.225, a quantity of the linearised motion alone 0.848, S2 0.894 | Q4 first table; R084 section 1 item 4; R060 "Limits" | OVERSTATED | "A quantity that tracks it is resonance reached through twist. As a neighbour's displacement grows, its two rhythms shift; S2 marks where the shift first reaches a low-order resonance. Whether that is the cause of the break-up was not tested. In exploratory analysis the size of the twist alone ranked the radius almost as well (0.84), the distance to resonance alone poorly (0.23), and a quantity of the linearised motion alone as well as S4 (0.85)." |
| F62 | L70 to L74, the formula | "S2 = (1 / U) × smallest value, over resonances k of order 4 or less and over the two modes j, of d_k ÷ (τ k)_j", with d_k "the distance" | "(1/U) min over 0 < \|k\| <= q_t, j = 1, 2 of \|d_k / (tau k)_j\|, restricted to sigma_j d_k / (tau k)_j >= 0, with d_k = k0 - k.omega"; code: `if Ij * sigma[j] >= 0 and abs(Ij) < best`. Recomputed on the 141 orbits of Q1 from the stored angles, Krein signs and twist: the README formula reproduces the stored S2 to 3e-16 for all 141. Read literally (distance over signed rate, smallest value) the report's formula is negative for 134 of 141. With absolute values but without the sign restriction S2 changes for 62 of 141 (median factor 4.1, largest 66) and its rank correlation with the radius falls from 0.894 to 0.766 | R060 part 4; NF `resonance_action`, `scores`; Q1 (appendix script) | WRONG | "**S2 = (1 / U) × smallest value of \|d_k ÷ (τ k)_j\|, over resonances k of order 4 or less and the two modes j, counting only the pairs (k, j) for which d_k ÷ (τ k)_j has the sign σ_j**" followed by: "- **d_k** is the signed gap between the combination k of the rhythms (ω₁, ω₂) and the nearest whole number." "- **(τ k)_j** is how fast that gap closes per unit of action in mode j." "- **σ_j** (+1 or -1, the Krein sign of mode j) is the sign that the action of mode j can take. A pair (k, j) counts only if growing motion in mode j moves the rhythms towards the resonance and not away from it." "- **U** is the period times the size of the energy, which makes the result independent of scale." |
| F63 | L73 | "(τ k)_j is how fast that distance closes as the displacement in mode j grows" | Rate per unit of action I_j (action is proportional to the squared amplitude), not per unit of displacement | NF module docstring ("signed actions I_j = 2 pi sigma_j \|z_j\|^2") | WORDING | covered by F62 |
| F64 | L72 | "resonances k of order 4 or less" | q_twist = 4 | NF `scores` | OK | |
| F65 | L74 | "U is the period times the energy" | U = T \|H\| (the energy is negative) | R060 part 4 | WORDING | covered by F62 ("the size of the energy") |
| F66 | L76 | "S2 is the smallest displacement at which the shifted rhythms land on a low-order resonance" | "the smallest single-mode action I_j at which k.(omega + tau I) is an integer"; "A distance in another norm cannot be compared with S2 or S3 without this conversion" | R060 part 4 | WRONG | "In words: S2 is the smallest single-mode action (a squared amplitude of displacement, in units of U) at which the shifted rhythms land on a low-order resonance." |
| F67 | L76 | "computed from one period of the orbit and the first three derivatives of its return map" | "the Taylor expansion to order 3, at the orbit, of the reduced symplectic return map" | NF module docstring; R060 | OK | |
| F68 | L76 | "No simulation of neighbours is used." | `rfi.normal_form` integrates the orbit and its variational equations only | NF | OK | |
| F69 | L80 | Sealed family, 141 orbits: S2 0.89, S4 0.84, margin -0.05 | 0.894, 0.838, -0.048, n = 141 (recomputed). S2 here is post hoc | T080; O080 | MISSING | "- **Ranking, sealed family (141 linearly stable orbits):** rank correlation with the measured radius 0.84 for the registered score S4 and 0.89 for S2 (read after the fact), against -0.05 for the linear margin." |
| F70 | L81 | "0.94 on a second mass family, 0.43 on a mixed set of long equal-mass orbits" | 0.940 on the development family (F40); 0.425 on a set that is nearly one family (F45) | T090; R090 section 11.2 | WORDING | "- **Ranking, further sets (rule written beforehand):** 0.94 on fresh orbits of the development mass family, 0.43 on a published set of long equal-mass orbits that is nearly one family." |
| F71 | L82 | "with no fitted number, the measured radius was 1.26 times the S2 prediction at the median" | Median of rho_50 / rho_S2 = 1.26, frozen label, n = 113 (28 of the 141 with a radius below the tested range are left out). Recomputed from Q1: 1.2611. It needs a conversion from action to distance; the two other conversions tried give medians 0.87 and 0.74. Ratios run from 0.045 to 14 | Q3 "Isotropic draw ... label: primary"; R084 section 6.2; Q1 | MISSING | see F72 (one replacement for the bullet) |
| F72 | L82 | "77% of orbits were within a factor 2 of that" | 0.77 of the 113 (recomputed 0.7699; that is 87 orbits, 62% of all 141) | Q3; Q1 | MISSING | "- **Absolute size (exploratory, found after the test):** after converting S2 to a distance, with no fitted number, the measured radius was 1.26 times the S2 prediction at the median, and 77% of orbits were within a factor 2 of that. This covers the 113 of 141 orbits whose radius lay inside the tested range. Two other conversions that were tried give medians of 0.87 and 0.74." |
| F73 | L86 | Says nothing for a linearly unstable orbit | Twist "not_attempted_linearly_unstable" | T080 "Statuses and cost" | OK | |
| F74 | L87 | A size for a stated time span and distance; not "forever" | Consistent with the wording rule | `PROTOCOL.md` section 2 | OK | |
| F75 | L88 | "It needs the orbit to machine accuracy" | Not shown. Twist values with status "ok" were used for catalogue states closing only to 3.1e-10 (R2b: `closure_used_max`). What limits it in double precision: of 971 published records 761 could not be labelled, 160 gave a twist, 50 were ill-conditioned | S090 `sets.R2b.selection` (`refine`, `eligibility_counts`) | UNSUPPORTED | "- It needs an accurately closed orbit and the third-order derivatives of its return map, and in double precision it cannot always be computed: among the 971 published linearly stable equal-mass records it was obtained for 160 (761 could not be labelled in double precision; 50 gave an ill-conditioned twist). It is a calculation, not a one-line formula in the masses." |
| F76 | L94, row 1 | ""Stable" did not mean "regular nearby": the regular region is often smaller than the test distance" | 63 of 141 sampled linearly stable orbits have Y = 0 under the frozen label and 26 with the departure condition off, so 37 fail only through that condition. Of the 26, the radius is at or below 1e-4 for 15 (recomputed from Q1). Top band: 20 of 30 fail only through the condition. With the condition off, 27 of 276 linearly unstable orbits have Y = 1 | T080 "H-regular" table; Q1; R084 section 1 item 1 | OVERSTATED | "One-sided. "Linearly unstable" meant "not regular nearby" every time under the frozen outcome label (0 of 276; 27 of 276 with the flawed condition of section 5 switched off). "Linearly stable" did not mean "regular nearby": 63 of the 141 sampled linearly stable orbits failed. 37 of them failed only through the flawed condition; of the other 26, the measured radius was at or below the test distance for 15." |
| F77 | L95, row 2 | "Did not rank the radius in the right direction on any set measured: rank correlations -0.05, -0.21, -0.28, and -0.49" | The four numbers are right (sealed -0.048; R4 -0.209; R2b -0.281; R3 -0.491). But on the development pilot (32 orbits of `roadmap_case2`) the margin ranked the radius at 0.56 under the frozen label and 0.83 with the drift test | T080; T090; `PROTOCOL.md` section 5; `experiments/070_regular_pilot/README.md` item 5 | WRONG | "Did not rank the radius in the right direction on the sealed family or on the replication sets: rank correlations -0.05, -0.21 and -0.28, and -0.49 on a set that was otherwise uninformative (the intervals of the first two include 0). On the development pilot (32 orbits spread over the margin bands) it did rank it: 0.56 under the frozen label." |
| F78 | L96, row 3 | "The verdict needs about as many harmonics as the orbit's own motion contains: none of the 141 ... with 64 harmonics" | Second half right and sealed (0 of 141 at K = 64). First half is development evidence: the number needed is 0.35 to 0.47 (one family) and 0.15 to 0.34 (another) of the orbit's harmonic content at 1e-6 | T080 "H-compress"; R020 section 5.3 | WORDING | "Fails. On development data the verdict needs a fixed share, about a fifth to a half, of the harmonics that the orbit's own motion contains. On the sealed family none of the 141 sampled linearly stable orbits is recognised with 64 harmonics" |
| F79 | L97, row 4 | Compact formula not found on the development family; accuracy keeps rising with constants | "2 constants 0.95, 6 constants 0.96, 10 constants 0.97, 18 constants 0.99" | `experiments/031_boundary_symbolic/README.md` | OK | |
| F80 | L98, row 5 | Held only within about 20% in mass; failed across a gap; could not be scored on the sealed family | Within 0.2 in natural-log mass 0.98 to 0.999; across a gap 0.68 to 0.73 against 0.83 to 0.85 for the best label-only model; sealed: uninformative | `experiments/030_boundary_surrogate/README.md`; `bs_lib.py` (natural log); V080 | OK | |
| F81 | L99, row 6 | "As implemented here from recalled formulas, they call every orbit ... unstable, including its 16,739 linearly stable ones" | 16,739 right; 0 orbits on any criterion's favourable side. The formulas are tagged [read] (Georgakarakos 2008 and arXiv:2207.03151), not recalled; only one auxiliary polynomial is tagged recalled. The source adds: "This does not contradict them: they are statements about escape or exchange for generic starting phases, and these orbits are phase-locked" | `experiments/032_boundary_physics/README.md` section 4 | WRONG | "As implemented here from formulas read in two papers (for most of them not the original papers), they place every orbit of the development family on their unstable side, including its 16,739 linearly stable ones. This does not contradict them: they concern escape or exchange for generic starting phases, and these orbits are phase-locked" |
| F82 | L103 | "recomputed all 220 numbers behind them with its own code; none differed" (the four verdicts) | "CONFIRMED: 210, CONFIRMED (MC): 4, NO COUNTERPART: 6"; "DIFFERS: 0". The comparison is against `analysis_before_postfreeze`; "H-boundary verdict (post-freeze part pending) ... NO COUNTERPART ... the post-freeze folder was not touched" | C082 | OVERSTATED | "**Confirmed by the frozen test.** The four verdicts in section 2. An agent that did not write the test recomputed the numbers behind them from the raw files with its own code: of 220 quantities, 210 were equal, 4 were equal within bootstrap noise and 6 had nothing to compare against; none differed. That check was made before the orbits outside the mass box had been scored, so it covers three verdicts and the inside-the-box part of H-boundary, not the 139 outside orbits." |
| F83 | L103 | Re-measuring 24 orbits changed no outcome | Frozen label: Y differs for 0 of 24. With the departure condition off: 1 of 24 | R083 part 1 | OK | optional: add "under the frozen label" |
| F84 | L103 | Running 13 orbits four times longer changed no outcome | 8,000 periods; frozen label: Y changes for 0 of 13. Condition off (exploratory): 1 of 13 | R083 part 2 | OK | optional: add "under the frozen label" |
| F85 | L105 | "**Confirmed by replication, with one caveat.**" | Further limits recorded in the sources: (a) Amendment 1's rule: not replicated; (b) the frozen protocol asks for the same effect "on post-freeze orbits" and "an independent recomputation"; no set is post-freeze, and R090 says of the first replication sets that independent recomputation "has not been done" and lists only its author's own second script for the later ones; (c) R4 is the development family; (d) R2b nearly one family, 300 periods, 0.43; (e) 25 of 101 measured before | `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md` section 8; T090; R090 sections 10, 11.2, 11.12; `REPORT_part_B.md` section 8 item 7 | OVERSTATED | "**Supported by replication under an amended rule, with caveats.** S2 was registered as a candidate only after the sealed result was seen (it had been seen to outrank S4 there), on the ground that the registered score S4 depends on where along the orbit the calculation starts and S2 does not. S2's result on the sealed family is therefore a reading made after the fact. The rule it met on the two further sets (Amendment 3) was written before those sets were measured, except that 25 of the 101 orbits of the equal-mass set had been measured once before at a shorter horizon. Four further limits. (1) Under the first replication rule (Amendment 1) the result is "not replicated", because its set of newly generated orbits could not be built. (2) The frozen protocol asked for replication on orbits generated after the freeze; neither set is of that kind. (3) One set is a fresh sample of the development family, on which the scores were chosen; the other is nearly one family (97 of 101 orbits), followed for 300 periods in 99 of 101 cases, with a moderate rank correlation (0.43). (4) No recomputation of the replication numbers from the raw files by an independent agent is recorded." |
| F86 | L105 | S2 registered after the sealed result, because S4 depends on the starting point and S2 does not | Amendment 3: "S2 ... is registered beside S4, because S3 and therefore S4 depend on the starting state and S2 does not"; seen at the time: S2 0.89, S4 0.84 | `PROTOCOL.md` Amendment 3; `LOGBOOK.md` entry 9 disclosure 2 | OK | |
| F87 | L105 | "Its results on the two replication sets were registered before measurement." | True for R4 and for 76 of the 101 R2b orbits. 25 R2b orbits had been measured in R2 and the result seen | T090; R090 section 11.2 item 4 | WRONG | covered by F85 |
| F88 | L107 | Absolute agreement and the explanations are exploratory | "Status of everything in this folder: exploratory, post-hoc" | R084 | OK | |
| F89 | L109 | Label flaw; ten times first-period excursion; 20 of 30; "34, 52, 54 and 54 of 64" | Departure bound 10; 20 of the 30 have Y = 1 with the bound off (recomputed from Q1: 20 and 10); st4 Y = 1: 34, 52, 54, 54 at bounds 10, 30, 100, off (recomputed from Q1). The finding that the excluded motion is bounded is exploratory | `PROTOCOL.md` section 2; T080 "By stratum" tables; Q1; R083 part 3 | OK | optional: begin the second sentence "Exploratory checks afterwards showed ..." |
| F90 | L111 | "No decided stability verdict disagreed with 1,210 published high-precision values" | 1,210 decided records with published multipliers or angles, all with the published sign (recomputed from A010). Not said: for 7 records where the source gives only a flag, the campaign's verdict (linearly stable, margins 2.0e-55 to 2.2e-34) disagrees with the flag | A010; T010 "Disagreements" | MISSING | add after the sentence: "For 7 further records, where the source gives a flag but no multipliers, the campaign's high-precision verdict (linearly stable, with margins between 2e-55 and 2e-34) differs from the source's flag." |
| F91 | L111 | Second program on 2,417 orbits | 2,000 development orbits (2,000 of 2,000 agree) plus the 417 sampled sealed orbits (417 of 417) | T011; T080 "Labeller B against labeller A" | OK | |
| F92 | L111 | Catalogue flags on 134,528 orbits | "Disagreements among decided verdicts: 0 of 134528" | T080 "Flag audit"; S080 `flag_audit` | OK | |
| F93 | L111 | First labelling rule wrong for 281 of 971; caught before any test | "original version ... 971, decided 562, decided wrongly 281" (recomputed from A010: 281 "unstable" among 971 published linearly stable). Found in logbook entry 5, before the freeze (entry 6) | T010 "Rung 0 rules compared"; A010; `LOGBOOK.md` entry 5 | OK | (wording: see F113) |
| F94 | L115 | One sealed family; replication from two sources, one the development family | R4 `liliao_large/roadmap_case2`; R2b `hristov/stab971` | T090 | OK | |
| F95 | L116 | "2,000 periods (as few as 300 in one replication set)" | R2b horizons: 300 periods for 99 orbits, 382 for 1, 1,000 for 1 (recomputed from O090) | T090 "Horizons of the measured orbits"; O090 | OVERSTATED | "2,000 periods (300 periods for 99 of the 101 orbits of one replication set)" |
| F96 | L116 | Distances 1e-5 to 1e-1; 16 to 64 neighbours; double precision | Nine rungs 1e-5 to 1e-1; 32 per rung and 64 at 1e-4 (sealed), 16 (replication); double precision | `PROTOCOL.md` section 7 and Amendments 1, 3 | OK | |
| F97 | L117 | Planar orbits only; twist not written for three dimensions | "Planar perturbations only ... Spatial orbits are not handled" | R060 "Limits" | OK | optional: "Planar orbits and in-plane displacements only." |
| F98 | L118 | Linearly unstable orbits near a period doubling "can have regular-looking neighbours" | Exploratory and label-dependent: with the departure condition off, 27 of 276 have Y = 1; 26 of the 27 have an index just below -2. "Regular-looking" is not defined in Terms | T080 "no drift test, departure bound off"; R084 section 1 item 2 | WORDING | "- **Linearly unstable orbits near a period doubling (exploratory).** With the flawed label condition switched off, 27 of the 276 sampled linearly unstable orbits had at least 0.9 of their neighbours at distance 1e-4 regular for 2,000 periods; 26 of the 27 sit just past a period doubling. S2 says nothing about them." |
| F99 | L119 | "Three amendments were made after the freeze" | Amendments 0 (clerical), 1, 2, 3. `REPORT_part_B.md` section 8: "Four dated amendments and several other departures" | `PROTOCOL.md` "Amendments" | WRONG | see F100 |
| F100 | L119 | "each written before the data it governs" | Amendment 3 was written after 25 of R2b's orbits had been measured (F38). Amendment 1 was written after the coordinator had looked at the sealed neighbour outputs. The stated times were corrected afterwards (logbook disclosure 1) and the plan files now carry a later file time, so the times "cannot be confirmed" | `PROTOCOL.md` Amendments 1, 3; `LOGBOOK.md` entry 9 disclosure 1; `REPORT_part_B.md` section 8 items 6 and 10 | OVERSTATED | "- **Four amendments were made after the freeze** (one of them clerical), each listed with what had been seen at the time (`REPORT_part_B.md`, section 8). Two qualifications: the second replication plan was written after 25 of its 101 equal-mass orbits had been measured once, and the written times of the amendments were corrected afterwards and cannot be confirmed from the files." |
| F101 | L119 | Pointer to `REPORT_part_B.md`, section 8 | Section 8 is "Deviations from the frozen protocol" | `REPORT_part_B.md` | OK | |
| F102 | L119 | "One planned check, on newly generated orbits outside the catalogue, could not be run because the stable part of the family does not extend there." | It was run on 538 of 4,226 planned mass points (cut for cost) and gave 139 orbits, 4 linearly stable. The replication set built on it was declared uninformative from a projection; the further batches that Amendment 2 prescribed were not run (`results/081_postfreeze_subset/` holds one file, `subset_0_500.json`) | `PROTOCOL.md` Amendments 2, 3; `REPORT_part_B.md` section 8 items 4, 5; T080 "Post-freeze orbits" | OVERSTATED | "The planned check on newly generated orbits outside the catalogue was cut for cost to 538 of 4,226 mass points. It produced 139 orbits, of which 4 were linearly stable: too few to score, and too few to build the replication set planned on them." |
| F103 | L120 | Prior work searched by AI agents; method classical; question of prior use open | Consistent with charter policy | `CHARTER.md` | OK | |
| F104 | L124 | Human literature review required first | Project policy | `CHARTER.md`; `PROTOCOL.md` section 8 | OK | |
| F105 | L125 | "Two of three openings and two of four iteration rounds remain." | Budget: three openings, four rounds. Used: openings 1 of 3; rounds 2 of 4 | `PROTOCOL.md` section 8; `LOGBOOK.md` entries 6, 7, 10; `results/registry.csv` (one lock-box row) | OK | |
| F106 | L126 | Spatial catalogue of 10,059 orbits | `spatial10059`, lock-box | `PROTOCOL.md` section 4 | OK | |
| F107 | L127 | "The campaign folder is uncommitted in the worktree." | Not checked: the task rules forbid git. No file in the folder shows it | none | UNSUPPORTED | none proposed; confirm with `git status` before release |
| F108 | L129 to L143 | File table | All ten entries exist (`data/*/PROVENANCE.md`: four files) | directory listing | OK | |
| F109 | whole report | S4 is used in L39, L50, L80, L105 and never defined | S4 = min(S2, S3); S3 is a second estimate from the same normal form | `PROTOCOL.md` section 5 | MISSING | add to Terms: "- **S4:** the score registered for the sealed test: the smaller of S2 and a second estimate (S3) from the same calculation. S3, and so S4, turned out to depend on where along the orbit the calculation starts." |
| F110 | section 5 | No statement that the frozen protocol's own replication requirement is unmet | Frozen text: "A positive claim needs its bar met on the lock-box and the same sign of effect on post-freeze orbits, and an independent recomputation of its headline numbers". No replication set is post-freeze; for the replication numbers only their author's second script is recorded as a check | `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md` section 8; R090 sections 10, 11.3 and 11.10 | MISSING | covered by F85 points (2) and (4) |
| F111 | L38 | "(bar met)" for 0 of 276, with no word on what carries it | The exact bound 0.044 comes from one band: the 64 sampled orbits of the most unstable stratum, which holds 0.967 of the weight | T080 table "sampling stratum of the linearly unstable orbits" | MISSING | "0 of 276 (bar met; the bound rests on the 64 sampled orbits of the most unstable band, which holds 97% of the linearly unstable orbits)" |
| F112 | section 3 "Layer 1" and L96 | Layer 1 findings carry no tier label | All three are development-phase results (experiments 002 and 020) | R020; `experiments/002_routh_symbolic/` | WORDING | change L56 "Three findings:" to "Three findings, all from the development phase:" |
| F113 | L59, L94, L96, L109, L111, L119 | Unqualified "stable" and "unstable" | Rule: "no unqualified "stable"" | `PROTOCOL.md` section 8 "Wording" | WORDING | L59: "says "linearly unstable". Where an orbit is linearly stable, the stability ..."; L94: see F76; L96: "none of the 141 sampled linearly stable orbits"; L109: "around linearly stable orbits"; L111: "281 of 971 published linearly stable orbits"; L119: see F102 |

## Checks against the wording rules (item 11 of the task)

| Rule | Result | Where |
| --- | --- | --- |
| No "proves" | None found. L3 uses "proof" only to deny one | counted in F02 |
| No "forever" for a measured quantity | Three uses (L11, L21, L87): the owner's goal and two denials. None for a measurement | counted in F08, F15, F74 |
| No unqualified "stable" | Six places | F113 |
| No novelty words | None found. "originality" appears only in denials (L3, L124); "first" and "newly" are used in their plain sense | counted in F02, F104 |
| Every "regular" defined by Terms or given with N and ρ | The Terms definition leaves out the departure condition (F07). "regular-looking" (L118) is not defined (F98). Other uses fall under Terms or the hypothesis table | F07, F98 |

## Answers to the task's numbered questions

1. **Bar of "about 60".** Exactly 60 of 64. The exact one-sided 95% lower bound is 0.8427 at 59 and 0.8627 at
   60. The pipeline's bound for 34 of 64 (0.421) equals the Clopper-Pearson value 0.4214, so the same formula
   applies (F28, F29).
2. **Rank correlations and intervals.** All correct to the digits printed, except the upper end for R4, which
   is 0.9647 and rounds to 0.96 (F42). Recomputed point values: sealed S0 -0.0485, S2 0.8943, S4 0.8377,
   S4 - S0 0.8861; R4 S0 -0.2086, S2 0.9395; R2b S0 -0.2807, S2 0.4254; R3 S0 -0.4906.
3. **"99.8% against 95.0%" and "no better than chance".** Balanced accuracy 0.99815 against 0.94985: correct.
   Outside the box 0.493 on 4 linearly stable and 135 linearly unstable orbits: correct as a number, but it
   rests on 4 orbits and on 538 of 4,226 planned points (F34, F35, F36).
4. **The 2,248 sentence.** "For all 2,248 orbits examined, the averaged pull alone says unstable" is exactly
   true (2,248 of 2,248 in T020 table Td). The sentence before it is loose: in 4 of the 2,248 one in-plane
   direction attracts weakly (F53, F54).
5. **The S2 formula.** "First three derivatives of its return map" is accurate. The printed formula is wrong:
   it leaves out the absolute value and the Krein-sign restriction, and the omission changes the value for 62
   of 141 orbits (F62, F66, F67).
6. **"1.26 times" and "77%".** Both correct, frozen label, labelled exploratory. They cover 113 of the 141
   orbits and depend on one of three conversions tried (F71, F72).
7. **Label-audit counts.** 1,210, 2,417 (2,000 + 417), 134,528 and 281 of 971 are all correct. Seven
   flag-only disagreements are not mentioned (F90 to F93).
8. **Openings and rounds.** Correct: 1 of 3 openings and 2 of 4 rounds used (F105).
9. **"What was tried and did not work".** Row 1 overstated (F76); row 2 wrong in "any set measured" (F77);
   row 3 supported, tiers mixed without saying so (F78); rows 4 and 5 supported with the tier stated (F79,
   F80); row 6 wrong on "recalled" (F81).
10. **Confirmatory, replication, exploratory.** Section 5 labels them correctly in principle. The label is
    missing where S2's sealed-family 0.89 is first quoted (F04, F31, F69); the replication is described as
    fresher and firmer than the sources allow (F38, F39, F85, F87, F110); two exploratory statements are not
    marked (F61, F98).
11. **Wording rules.** See the table above.
12. **Other points a careful reader would be misled by.** F14 (sealed), F40 ("second mass family"), F45
    (nearly one family), F75 (how often S2 can be computed), F82 (what was recomputed), F109 (S4 undefined).

## Appendix: recomputation of S2 from stored data (F62)

Input: Q1 (141 rows; columns `omega1`, `omega2`, `sigma`, `tau_hat_11`, `tau_hat_12`, `tau_hat_22`, `S2`,
`rho50_primary`). Because tau_hat = tau × U, S2 = min over (k, j) of |d_k / (tau_hat k)_j| under the restriction.
Run with `.env/bin/python`; reads one result file and writes nothing.

```python
import math, numpy as np, pandas as pd
from scipy.stats import spearmanr
q = pd.read_csv("results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv")

def gaps(om, order=4):                      # same list as rfi.normal_form.resonances
    for k1 in range(0, order + 1):
        for k2 in range(-order, order + 1):
            o = abs(k1) + abs(k2)
            if o == 0 or o > order or (k1 == 0 and k2 < 0):
                continue
            x = k1 * om[0] + k2 * om[1]
            yield (k1, k2), round(x) - x    # d_k = k0 - k.omega

def s2(row, restrict=True, literal=False):
    sg = [int(s) for s in row.sigma.split("/")]
    tau = np.array([[row.tau_hat_11, row.tau_hat_12], [row.tau_hat_12, row.tau_hat_22]])
    best, lit = math.inf, math.inf
    for k, d in gaps((row.omega1, row.omega2)):
        a = tau.T @ np.array(k, float)
        for j in range(2):
            if a[j] == 0.0:
                continue
            I = d / a[j]
            lit = min(lit, abs(d) / a[j])   # "distance divided by rate, smallest value"
            if (not restrict or I * sg[j] >= 0) and abs(I) < best:
                best = abs(I)
    return lit if literal else best

a = q.apply(s2, axis=1)                                  # README formula
b = q.apply(lambda r: s2(r, restrict=False), axis=1)     # absolute value, no sign restriction
c = q.apply(lambda r: s2(r, literal=True), axis=1)       # the report's formula read literally
print((a / q.S2 - 1).abs().max())                        # 3.3e-16
print((b < q.S2 * (1 - 1e-6)).sum())                     # 62 of 141
print((q.S2 / b)[b < q.S2 * (1 - 1e-6)].median(), (q.S2 / b).max())   # 4.05, 66.3
print((c < 0).sum())                                     # 134 of 141
print(spearmanr(a, q.rho50_primary).correlation,         # 0.894
      spearmanr(b, q.rho50_primary).correlation)         # 0.766
```

## Limits of this fact-check

- The replication values were recomputed from the per-orbit tables (O090), not from the raw neighbour files.
- The count "97 of 101 in one family" (F45) and the pilot's 0.56 (F77) were read in R090, `PROTOCOL.md` and the
  070 README, not recomputed.
- `data/` was not loaded. PROV, a text file, was read for F14.
- F107 was not checked (git is outside the task rules).
- Replacement texts use only numbers that the named sources show. They were not checked against each other for
  length or flow in the report.
