# Experiment 000: prototype on the figure-eight orbit

Written 25 December 2026 from the three scripts, `LOGBOOK.md` entry 1 and a run of two of the
scripts on that day (`notes/11_completeness_review.md`, finding 7). Units: G = 1. Commands are
run from the campaign folder `investigations/rf-influence-v1`.

**Purpose.** A first check, on one orbit, that Hill's matrix gives the same answer as the
standard calculation. The orbit is the figure-eight: three equal masses that follow one planar
curve; its starting values are written in each script. No catalogue is loaded.

Terms used below:

- **Multipliers:** the eigenvalues of the matrix that carries a small displacement of the orbit
  over one period. An orbit is **linearly stable** when all of them lie on the unit circle. The
  codes `stable` and `unstable` in the outputs mean linearly stable and linearly unstable for
  displacements in the plane.
- **Stability index:** the sum of a multiplier and its inverse; the figure-eight has two.
- **Tidal table:** the Fourier coefficients of the tidal matrix K(t), where a neighbour of the
  orbit obeys xi'' = K(t) xi. **Hill's matrix** is built from that table, cut at h harmonics.

| Script | Command | Run time | Output |
| --- | --- | --- | --- |
| `proto.py`: multipliers from the linearised equations, and the same exponents from Hill's matrix at 2 to 60 harmonics | `.env/bin/python experiments/000_prototype_figure8/proto.py` | not recorded; not run again on 25 December because it overwrites its own output file | `experiments/000_prototype_figure8/proto_results.json` (closure, multipliers, error of Hill's matrix per harmonic count, size of each tidal harmonic). More is printed than stored: see "Not stored" |
| `check_lib.py`: the library modules of `src/rfi/` on the figure-eight and on nine circular Lagrange orbits (three bodies on a rotating equilateral triangle) | `.env/bin/python experiments/000_prototype_figure8/check_lib.py` | 7 s on 25 December 2026 | printed; stored copy `results/000_prototype_figure8/stdout_check_lib.txt` |
| `proto_mp.py`: cost of one period in double precision and at 113 and 200 bits | `.env/bin/python experiments/000_prototype_figure8/proto_mp.py` | 8 s on 25 December 2026 | printed; stored copy `results/000_prototype_figure8/stdout_proto_mp.txt` |

The first line of each stored copy gives the command, the date, the wall time and the load
average. The scripts write no other file.

**Numbers to compare** (`LOGBOOK.md` entry 1 reports this experiment).

| Quantity | Value | File |
| --- | --- | --- |
| Closure of the orbit after one period | 3.3e-15 | `proto_results.json`, key `closure` |
| Error of Hill's matrix at 14, 20, 30, 40 harmonics | 2.1e-4, 1.6e-6, 8.3e-11, 4.0e-14 | `proto_results.json`, key `hill` |
| Angles of the two multiplier pairs, in turns | 0.008422724708 and 0.298092529005 | `stdout_check_lib.txt`, first line of output |
| Difference between the two routes at 40 harmonics | 6.1e-13 (the logbook says 6e-13; the review of the same day measured 4.7e-13, so the last digit is not reproducible) | `stdout_check_lib.txt` |
| Lagrange orbits | linearly stable at beta = 0.7686; linearly unstable at beta = 1.1237 and at the seven larger values, by both routes. beta = 27 (m1 m2 + m2 m3 + m3 m1) / (m1 + m2 + m3)^2; Routh's criterion puts the change at beta = 1 | `stdout_check_lib.txt` |
| One period with linearised equations | 5.18 ms in double precision, 1.06 s at 113 bits, 6.38 s at 200 bits | `stdout_proto_mp.txt` |

**Not stored.** `proto.py` prints the eigenvalues of the constant term K0 of the tidal table and
its trace, and does not write them to `proto_results.json`. `LOGBOOK.md` entry 1 gives them as
0, 0, 1.2565, 1.2565, 1.5020, 1.5020. To store them, run `proto.py` with its output redirected
to a file; this replaces `proto_results.json`.
