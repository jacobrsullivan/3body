# Amendment 3 (plan): replication of the graded result, extended

Written 25 December 2026, 09:26 GMT (file time), before any orbit of the two sets below was measured with
the neighbourhood tool. Copied into `PROTOCOL.md` with Amendments 1 and 2.

## What had been seen

- Opening 1, frozen analysis: H-graded met on the sealed family (S4 - S0 = 0.886, lower bound
  0.740, 141 orbits). Rank correlations with the regular radius there: S0 -0.05, S2 0.89,
  S3 0.78, S4 0.84 (the coordinator's preliminary numbers; the frozen analysis is the record).
- Amendment 1's sets: R2 (40 Sofia records) met the bar, weakly: S4's own correlation was 0.22
  with an interval containing 0, the 40 records were 25 distinct orbits, 32 were followed for
  only 100 periods, and S3 turned out to depend on the starting state of the orbit (factor 1.2
  to 222 between the two listed starting states of one orbit) while S0 and S2 do not. R3 (second
  mass family) was uninformative: 33 of 48 orbits censored above the ladder.
- R1 cannot be run: the 538 post-freeze targets tried gave 139 orbits, of which 4 are linearly
  stable (the linearly stable part of the opened family does not continue outside its catalogue
  box). Amendment 2's rule would stop at 1,500 targets with about 12, below the minimum of 30.
  **R1 is declared uninformative.**

## Consequence for Amendment 1's rule

Amendment 1 called H-graded replicated when its bar was met on R1 and on one of R2, R3. With R1
impossible that rule cannot be satisfied, whatever the data say. It is replaced, before the new
measurements, by the rule below. The verdict under the old rule is reported as well:
"not replicated under the rule of Amendment 1 (R1 uninformative)".

## New sets

| Set | Orbits | Selection (uses no outcome) |
| --- | --- | --- |
| R2b Sofia, distinct orbits | `hristov/stab971`: all 160 records with a rung-0 verdict "linearly stable" and twist status "ok" in experiment 061, reduced to distinct orbits with the orbit index of experiment 012 (first record by id of each orbit). The 40 records of R2 are re-measured under the new horizon rule | none beyond the reduction to distinct orbits |
| R4 development mass family, fresh sample | `liliao_large/roadmap_case2`: 48 linearly stable orbits with a computable twist, drawn with seed 20261226 from the sorted ids, excluding every orbit measured in the pilot (experiment 070) or the smoke test (experiment 080) | seeded draw |

## Measurement

As Amendment 1 (nine-rung ladder, 16 neighbours per rung, frozen thresholds and primary label,
the label with the departure bound off beside it), except the horizon of R2b:
N = max(300, round(9,238 / T*)) periods, mid horizon N/2. R4: 2,000 periods.

## Candidates and bars

S2 (twist reach) is registered beside S4, because S3 and therefore S4 depend on the starting
state and S2 does not. For each set and for each of S2 and S4:

- (a) Spearman(score, rho_50) minus Spearman(S0, rho_50) at least 0.10 with its 95% bootstrap
  lower bound above 0; **and**
- (b) the 95% bootstrap lower bound of Spearman(score, rho_50) itself above 0.

Uninformative with fewer than 30 orbits or more than one third censored.

**H-graded is called replicated for a score** when (a) and (b) hold for that score on both R2b
and R4. If they hold on one of the two, it is "replicated on one further family set". Otherwise
"not replicated".

## Budget

Still iteration round 2 of 4 (replication). No lock-box opening is used.
