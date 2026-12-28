# Sources of the development table of campaign 2

*Built by `experiments/001_dev_table/build_table.py` from the text of `experiments/001_dev_table/SOURCES_TEMPLATE.md` and the files it read; edit the template, not this file. Written 28 December 2026 by an AI agent (Claude, task label `dev-table`) for the coordinator of campaign 2. Not reviewed by a mathematician or a statistician. No claim of novelty is made.*

**Status: DEVELOPMENT DATA.** Every orbit in the three tables was measured in campaign 1 (`../rf-influence-v1/`, a closed, read-only record). Nothing found on these tables is a test result. All measured quantities are "regular over N periods" under label v2 of campaign 1, with N in column `n_periods` (2,000 except for set devR2b); none bears on all time.

## 1. What the tables hold

- `dev_orbits.csv`: {{N_ROWS}} rows, one per measured orbit of a set: every orbit of campaign 1 for which a share curve under label v2 is stored at 2,000 periods, and the 101 orbits of set devR2b, which were measured over 300 to 1,000 periods (section 5, point 1). Columns: `COLUMNS.md`.
- `dev_share_curves.csv`: per orbit, measurement, horizon and distance, the number of neighbours and the number regular.
- `dev_horizon.csv`: per orbit followed beyond 2,000 periods, rho_50 at each stored horizon and the counts.

{{ROWS_TABLE}}

The 855 rows marked "of the 855" are the in-scope development orbits of rounds 1 to 3 of `results/132_round4_rule/dev_per_orbit.csv` (loader `experiments/132_round4_rule/r4_dev.py`), which alone among the rows of rounds 1 to 3 carry the round-4 rule columns. The loader names an orbit by a key `<set>#<row>` and writes no record id; the build re-forms the order of the loader from the stored tables (in-scope rows of the frozen `orbit_table.csv` for the round-3 sets; for the development sets the order of the master table of experiment 104, of `results/113_lagrange_dev/dev_orbit_table.csv` and of `results/116_hier_dev/dev_orbit_table.csv`, with the scope flags formed as `experiments/112_round3_stats/st_lib.py` forms them). The check that the order is right: for all 855 keys the stored `rho50`, its code, `reg_P` and `reg_E_perp` of `dev_per_orbit.csv` equal the values of the joined row bit for bit (`checks.json`).

## 2. Set names

Names of campaign 1: A, D, C2, L, H, U (round-3 test sets); K, U4, N2, N3 (round-4 test sets); devA, devD, devC2, devC2p, devR2b, devL, devH (the development sets of `r4_dev.py`; here each also carries the measured orbits of its source that are not in scope, with their role). Names given here, for measured orbits that are in no set of `r4_dev.py`:

- `devDp`: "pilot1" of experiment 070 (roadmap_case1; 31 linearly stable orbits and 1 undecided; ladder of 5 distances from 1e-4 to 1e-2, and all 31 radii lie above it).
- `devUp`: the blind pilot of the prograde hierarchical family of experiment 114 (hpro114-P0 to P5; 16 neighbours).
- `pN1`, `pN2`, `pN3`: the gate orbits of N1 and the pilots of N2 and N3 of round 4 (experiment 133; 24 distances, 16 neighbours; no predicted radius was computed or stored for them: `prediction_dryrun.jsonl` holds an id, an outcome word and a CPU time).

## 3. Families and family groups

`family_group` joins the sets of one construction, so that leaving a group out leaves out every measured orbit of that kind. Formed from the generator or catalogue subset that the records of campaign 1 name for each set:

{{GROUP_TABLE}}

| Group | Construction, as campaign 1 records it |
|---|---|
| G01_opened | catalogue subset `liliao_large/nonhier135445`, the family opened in opening 1 (417 sampled orbits) and its fresh sample in round 3 (set A) |
| G02_case1 | catalogue subset `liliao_large/roadmap_case1`: replication set R3, pilot1, round-3 set D |
| G03_case2 | catalogue subset `liliao_large/roadmap_case2`: replication set R4, pilot2, round-3 set C2 |
| G04_equal_mass | catalogue subset `hristov/stab971` (equal masses): replication set R2b |
| G05_lagrange | elliptic Lagrange solutions generated in closed form: experiments 111 and 113, round-3 set L, round-4 control K |
| G06_hier_retro | retrograde hierarchical family `hier114`: experiment 116 (which holds the six pilot orbits of experiment 114), round-3 set H |
| G07_hier_pro | prograde hierarchical family `hpro114`: pilot of experiment 114, round-3 set U, round-4 control U4 |
| G08_quasi_satellite | co-orbital orbits of the quasi-satellite type (`fam_n2_quasisatellite.py`): round-4 set N2 and its pilot |
| G09_resonant | resonant orbits 2:1, 3:1, 3:2 (`fam_n3_resonant.py`): round-4 set N3 and its pilot |
| G10_horseshoe | co-orbital horseshoe orbits (`fam_n1_horseshoe.py`): the two gate orbits; set N1 was not run |

`family_supergroup` is coarser. It joins into `S5_hierarchical` the four groups that campaign 1 itself links:

- G02_case1 with G06_hier_retro: `LOGBOOK.md` entry 16 of campaign 1 says that all 64 prepared records of roadmap_case1 "are three circuits of a member [of hier114] at nominal period ratio X = 1.8276" (`results/114_unseen_family/identity_roadmap.json`, key `R3`). In this table K = 3 for every row of D, devD and devDp with a stored K.
- G07_hier_pro with G06_hier_retro: the same entry calls prograde and retrograde orbits "two branches of one construction".
- G09_resonant with G07_hier_pro: `PROTOCOL_ROUND4.md` calls N3 "an extrapolation within the construction of set U of round 3 (for two of its three resonances the recipe of set U at much smaller masses and smaller period ratios)".

**What is uncertain about the groups.**

1. Which grouping is the right one for leaving groups out is a judgement. With `family_group` a formula scored on G02 has seen G06, and one scored on G09 has seen G07; with `family_supergroup` the four are left out together, which leaves six groups with a predicted radius and removes most of the hierarchical orbits at once. I recommend that every score be given under both.
2. The identity of roadmap_case1 with hier114 was shown by campaign 1 for the 64 records of R3; for the fresh records of set D it is an inference from K = 3 and was not checked here.
3. `identity_roadmap.json` (key `R4`) also describes the 64 records of roadmap_case2 examined there as a close pair with a distant third body turning the other way. Campaign 1 does not call them members of hier114, and G03_case2 is kept apart in both groupings. It may belong with the hierarchical groups.
4. G01_opened (masses between 0.8 and 1) and G04_equal_mass (masses 1, 1, 1) come from catalogues of different authors and are kept apart; whether their orbits are of one kind was not examined.
5. The 12 hierarchical members of N2 and the 2 of its pilot (role `hierarchical_in_scope`) stay in G08. Whether they resemble G06 or G07 was not examined.
6. G10 has two orbits and no predicted radius; G04 has no measurement at 2,000 periods. Neither can serve as a left-out group for a radius at 2,000 periods. That leaves eight groups (five supergroups) with in-scope orbits measured at 2,000 periods and a stored predicted radius.
7. Column `round` gives `1-2` for the catalogue sets measured before round 3; the records read here do not separate rounds 1 and 2 for them.

## 4. What was computed here (arithmetic on stored columns only)

No orbit was integrated, no library of campaign 1 was imported, and no label was formed again. Formed here:

- `uid`, set names, `family`, groups, `round`, `stage`, `role`, `c1_source`, flags `in_855`, `linearly_stable`.
- Mass shares: `m_total`, `heavy_share`, `mid_share`, `light_share`.
- `angle_min`, `angle_distance_min`, `turns_min` = `n_periods` x `angle_min`, `turns_min_2000`, `krein_signs`, `binding_R`, `binding_V`.
- `x_R`, `x_V`, `x_r3` = log10(rho50 / radius).
- Scope flags of the catalogue development sets (devA, devD, devDp, devC2, devC2p, devR2b), from the stored angles and horizon with the thresholds of campaign 1 (0.003; 20 turns), as `st_lib.py` forms them; "off a line" is taken as true for every such row because `results/112_round3_stats/standins/scope_counts.md` counts no orbit on a line. The counts per set equal that file's.
- `r3_PE_binds` of the development sets: 1 when the stored PE is below the stored rho_geo.
- Counts of regular neighbours from stored shares (share x n, rounded; the build stops if a product is not whole within the tolerance), where a source stores shares and not counts.
- **rho_50 from stored counts, for 325 rows with no stored value** (`rho50_origin` = `computed_here_from_stored_counts`): the 276 linearly unstable sampled orbits of devA, the 40 of devC2p and the 1 undecided orbit of devDp (shares of `results/100_label_repair/label_v2_outcomes.csv`), and 8 round-4 pilot orbits outside `ladder_result.json` (2 of pN1, 4 of pN2, 2 of pN3; label words per neighbour counted from `neighbours.jsonl`). `rho50_half` of all 40 round-4 pilot orbits is formed the same way. The rule is that of campaign 1 (`rfi.neighbourhood.regular_radius`, censor factor 3), written again in `build_table.py`; on every row with a stored rho_50 and stored counts the rule gives the stored value (`checks.json`, key `rho50_recomputed_from_the_share_counts_against_the_stored_value`).
- `dlog_*` of `dev_horizon.csv`, and its `n_regular_<h>` as sums of counts.

## 5. Points a reader should know (found while building)

1. **Set devR2b was not measured over 2,000 periods.** Its 101 orbits have horizons of 300 (99 orbits), 382 and 1,000 periods; of its 37 orbits among the 855, 36 were measured over 300 periods and 1 over 382. Their `rho50`, `x_R` and `x_V` are radii over those horizons. Filter on `n_periods` when a statement is about 2,000 periods: 818 of the 855 are at 2,000 periods.
2. **Replication set R2 is left out**: its 40 records are 25 orbits that are all in R2b, measured over 100 to 1,000 periods.
3. **31 orbits of devA** have the verdict `unstable` in the tables of campaign 1 (`label_v2_outcomes.csv`; they are counted among the 276 linearly unstable sampled orbits) and `undecided` in their preparation row (`verdict_prep_state`). Their stored largest multiplier modulus is 15 to 23 and their stored margin is negative. The table follows the tables of campaign 1.
4. **Set A**: the preparation rows of set A hold the word `sealed` in the place of the labeller's verdict (the catalogue loader of campaign 1 still lists the opened family as a lock-box subset). Verdict, margin and multiplier of set A come from the frozen `orbit_table.csv`; the stability indices are empty.
5. **The six pilot orbits hier114-P0 to P5** of experiment 114 were measured again by experiment 116 with 32 neighbours and are rows of devH (`lab_origin` = `pilot`). Their 16-neighbour pilot curves are in `dev_share_curves.csv` as `pilot114:<stage>` and give no row of their own. With this the linearly unstable rows of rounds 1 to 3 number 446, as `results/134_round4_sims/S9_W_development/REPORT.md` counts them.
6. **The eight orbits lag111-P0 to P7** of devL are the Lagrange pilot orbits of experiment 111; seven of them are among the 855. Their share curves, as experiments 113 and 118 store them, have 32 neighbours on the 13 distances from 1e-4 to 0.1 and 16 on the others. Their 16-neighbour long run of experiment 111 is in `dev_horizon.csv`.
7. **Neighbours per distance** (columns `n_per_rung_min`, `n_per_rung_max`): 32 in the test sets and in devA (64 at 1e-4), devC2p, devDp, devH and the 56 draws of devL; 16 in devD, devC2, devR2b, devUp and the round-4 pilots.
8. **devD** uses the merged ladder of experiments 090 and 102 (13 distances for 33 orbits, 9 for the others), as `dev_per_orbit.csv` does.
9. **Linearly unstable orbits have no predicted radius.** The round-4 tables store 0 for them with the status `not_regular`; those cells are empty here and `prediction_kind` keeps the status. No orbit of any set has an abstention.
10. **Stored but not in the tables**, because no neighbour was measured: the 24 Lagrange stand-in orbits with light masses of `results/132_round4_rule/standin_per_orbit.csv` (both forms computed; "no neighbour was integrated"), and the walked candidates of the round-3 and round-4 test lists that were not selected (`predict.jsonl` and `prep.jsonl` of each set hold their orbit quantities and predicted radii; for example 172 prepared candidates of N2 against 84 measured).
11. **Stored and not used**: the rehearsals of the pipelines on development orbits (`results/110_round3_test/rehearsal_dev*/`; the main records of `results/137_round4_test/rehearsal_dev/`, which are the stored round-3 records of sets L, D, H and U; only its four long runs to 32,000 periods are taken into `dev_horizon.csv`); `results/115_lagrange_verify/horizon_8000.csv` (12 orbits that the horizon file of experiment 113 also holds; not compared here); the runs of experiment 071 at one distance to 8,000 periods; the neighbour records under labels other than v2 of rounds 1 and 2.
12. **In `dev_horizon.csv`** rho_50 at each horizon is read on the planned distances of the long run, not on the whole ladder; `rho50_main_2000` is the value of the main measurement. For the second measurement of round 3 (sets D and U) the counts at 1,000 and 2,000 periods are those of the main run on the same distances.

## 6. What was not opened

No file under `data/` of campaign 1 (no catalogue, no `sealed/` folder, no raw file); no stability data of the sealed lock-box subsets (`spatial10059`, `pianotrio`, `unequal1349`, `free24582`, `free_selfdual236`); `RFI_UNSEAL_LOCKBOX` was not set (the script stops if it is). The script refuses any path outside `results/` of campaign 1. Of the opened family only the 417 orbits sampled by opening 1 and the 208 orbits of set A occur. `labels.jsonl` and `flags.json` of `results/080_lockbox/` were not opened. No file of campaign 1 was written, moved or rebuilt, no pipeline, builder or test of campaign 1 was run, and no git command was run. The literature review of campaign 1 was not read for this task; nothing here is a statement about the literature.

## 7. The {{N_SOURCES}} source files and their SHA-256

Each row of `dev_orbits.csv` names its own files in the columns `src_*` with their checksums in `sha_*`.

{{SOURCE_TABLE}}
