# Support files of note 14 (adversarial review of the round-3 statistics)

**Status: DEVELOPMENT PHASE. Development orbits only. Nothing here is a test result and nothing here is frozen.** Written 26 December 2026 by an AI research agent (label "redteam-statistics"). The review itself is `notes/14_round3_redteam_statistics.md`.

## Purpose

To recompute, with code that shares no function with `experiments/110_round3_test/r3_analyse.py`, the probabilities that the deciding bars of `PROTOCOL_ROUND3.md` are met by the primary candidate P and by rules that know nothing of the single orbit, and to run the checks behind the findings of note 14.

## Terms

As in `PROTOCOL_ROUND3.md` section 2 and in section 1 of note 14. A **rung** is one measured distance; the **share** of a rung is the number of regular neighbours divided by the number sampled; **rho_50** is the lowest distance at which the share falls through 1/2; a **near pair** is an (orbit, rung) pair with the rung within half a decade of rho_50; **x** = log10(rho_50 / predicted radius); **C0** is one radius refitted on the scored sample; **C3** is one radius fixed from development data.

## What was read, and what was not

- Read: `results/112_round3_stats/standins/*.parquet` (development orbits: the 417 orbits sampled by opening 1 of the opened family, sets R3 and R4, the Lagrange and hier114 development sets), `results/112_round3_stats/dev_reports/*.json`, the two exclusion lists, and, of the test lists of sets L and H, the three family parameters of the candidates (`rt06`, blocks 5 and 6).
- Not read: any orbit of test sets A, D or C2; anything of the family hpro114 (set U); any sealed file. `RFI_UNSEAL_LOCKBOX` was never set. No orbit was integrated, prepared or predicted.

## How to run

From the campaign folder, one process, fixed seeds:

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
for n in rt01_bars_D_C2_L_H rt02_bars_A rt03_D_test_ladder rt04_D2_relative_form rt05_oracle_on_half_decade_ladders rt06_other_checks; do
  .env/bin/python -B notes/14_support/$n.py > notes/14_support/console_${n%%_*}.log; done
```

Run times on the campaign's machine: rt01 17 s, rt02 4 s, rt03 53 s, rt04 5 s, rt05 38 s, rt06 10 s.

## Results

See note 14, sections 2 to 5. In brief: the protocol's headline probabilities come out again within 0.02; on the test ladder of set D one radius for every orbit meets both D bars with probability 0.91 when the centre of each share curve is fitted again (finding F1).

## Limits

The stand-in tables were built by experiment 112 and were not rebuilt from the neighbour records. The share-curve model of `rt03` (one exponent for the family, one centre per orbit) is an assumption. Pools are small (26 in-scope orbits for set D).

## Files

| File | Content |
|---|---|
| `rt.py` | reader of rho_50, near pairs, x, C0 |
| `rt01_bars_D_C2_L_H.py` | bar probabilities for D, set C2, L, H |
| `rt02_bars_A.py` | bar probabilities for A, with the orbit-level bar |
| `rt03_D_test_ladder.py` | set D on the test ladder under two share-curve models |
| `rt04_D2_relative_form.py` | a paired form of bar D2 |
| `rt05_oracle_on_half_decade_ladders.py` | a good rule on the ladders of A and set C2 |
| `rt06_other_checks.py` | the other checks of note 14 |
| `console_rt01.log` to `console_rt06.log` | console output of the six scripts |
