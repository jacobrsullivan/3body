# Experiment 001: a slowed clock on the figure-eight orbit

Written 25 December 2026 from the script, `LOGBOOK.md` entry 1 and a run of the script on that
day (`notes/11_completeness_review.md`, finding 7). Units: G = 1. The command is run from the
campaign folder `investigations/rf-influence-v1`.

**Purpose.** To see whether a clock that runs slower when two bodies are close shortens the
tidal table. The clock is dt = g dtau with g = (sum over the three pairs of 1 / r_ij)^(-p);
p = 0 is plain time. The tidal table is the list of Fourier coefficients of the tidal matrix
K(t), where a neighbour of the orbit obeys xi'' = K(t) xi. The multipliers over one full period
do not depend on the clock. The script compares, for p = 0, 1, 1.5 and 2, the error of the two
stability indices of the figure-eight (three equal masses on one planar curve) when Hill's
matrix is cut at 6 to 30 harmonics. A stability index is the sum of a multiplier and its
inverse. No catalogue is loaded.

| Item | Value |
| --- | --- |
| Command | `.env/bin/python experiments/001_clock/clock_proto.py` |
| Run time | 14 s on 25 December 2026 at load average 9; 5 s in the review of the same day (`notes/11_completeness_review.md`, section 2) |
| Output | printed only; stored copy `results/001_clock/stdout_clock_proto.txt`, whose first line gives the command, the date, the wall time and the load average |
| Reported in | `LOGBOOK.md` entry 1, "Experiment 001, clock" |

**Numbers to compare.** Error of the stability indices at 20 harmonics: 1.2e-5 in plain time,
2.1e-7 for p = 1, 2.4e-7 for p = 1.5, 9.7e-8 for p = 2 (the logbook rounds them to 1e-5, 2e-7,
2e-7 and 1e-7). Reference indices: -0.59519334 and 1.99719996.

`experiments/004_K_truncation/k_trunc_fig8.py` imports this script for its two functions
`clock_tables` and `hill_clock`.
