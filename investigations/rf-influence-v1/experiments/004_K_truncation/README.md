# Experiment 004: how many tidal harmonics the verdict needs, on the figure-eight orbit

Written 25 December 2026 from the script, `LOGBOOK.md` entry 2 and a run of the script on that
day (`notes/11_completeness_review.md`, finding 7). Units: G = 1. The command is run from the
campaign folder `investigations/rf-influence-v1`.

**Purpose.** To separate two cuts that experiment 000 made together. The tidal table is the
list of Fourier coefficients of the tidal matrix K(t), where a neighbour of the orbit obeys
xi'' = K(t) xi. Here the table is cut at harmonic K (0 to 32), while Hill's matrix keeps a
fixed size of 48 harmonics of the unknown. The verdict (linearly stable or linearly unstable)
is taken from the two stability indices, computed from traces; a stability index is the sum of
a multiplier and its inverse. The run is made in plain time and with the slowed clock of
experiment 001 at p = 1.5. The orbit is the figure-eight (three equal masses on one planar
curve), which is linearly stable. No catalogue is loaded. The codes `stable` and `unstable` in
the output mean linearly stable and linearly unstable for displacements in the plane.

| Item | Value |
| --- | --- |
| Command | `.env/bin/python experiments/004_K_truncation/k_trunc_fig8.py` |
| Needs | `experiments/001_clock/clock_proto.py`, which it imports |
| Run time | 132 s on 25 December 2026 (load average 10 at the start, 20 during the run); 54 s in the review of the same day at load average about 5; 18 minutes on 24 December on a heavily loaded machine (`LOGBOOK.md` entry 2). The script does not limit the threads of the linear algebra: on 25 December it had used 15 minutes of CPU time after 2 minutes of wall time |
| Output | printed only; stored copy `results/004_K_truncation/stdout_k_trunc_fig8.txt`, whose first line gives the command, the date, the wall time and the load average |
| Reported in | `LOGBOOK.md` entry 2, "Experiment 004, information truncation" |

**Numbers to compare** (reference indices -0.59519334 and 1.99719996).

| K | Plain time: verdict, error of the indices | Clock p = 1.5: verdict, error |
| --- | --- | --- |
| 0, 2, 4, 6, 8 | linearly unstable, which is wrong | linearly unstable, which is wrong |
| 10 | linearly stable, 5.0e-1 | linearly stable, 1.7e-1 |
| 12 | linearly stable, 2.7e-1 | linearly stable, 7.1e-2 |
| 14 | linearly stable, 7.1e-2 | linearly stable, 1.1e-2 |
| 16 | linearly stable, 9.2e-3 | linearly stable, 5.9e-4 |
| 20 | linearly stable, 4.0e-4 | linearly stable, 9.4e-6 |
| 24 | linearly stable, 7.7e-6 | linearly stable, 4.1e-8 |
| 32 | linearly stable, 7.0e-9 | not run |

The verdicts and the rounded errors equal the table of `LOGBOOK.md` entry 2, which has no rows
for K = 14 and K = 32.
