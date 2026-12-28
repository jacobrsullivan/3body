# Experiment 002: Routh's criterion from the tidal table

Written 25 December 2026 from the script, `LOGBOOK.md` entry 1 and a run of the script on that
day (`notes/11_completeness_review.md`, finding 7). Units: G = 1. The command is run from the
campaign folder `investigations/rf-influence-v1`.

**Purpose.** To derive Routh's criterion exactly, with SymPy, from the tidal table of the
circular Lagrange orbit: three bodies of masses m1, m2, m3 on a rotating equilateral triangle
(side 1 in the script, so the squared angular velocity is w^2 = m1 + m2 + m3). The tidal table
is the list of Fourier coefficients of the tidal matrix K(t), where a neighbour of the orbit
obeys xi'' = K(t) xi; for this orbit it holds only the harmonics 0 and +-2, and the problem
becomes a system with constant coefficients. Routh's criterion says that the orbit is linearly
stable exactly when beta = 27 (m1 m2 + m2 m3 + m3 m1) / (m1 + m2 + m3)^2 is below 1. No
catalogue is loaded and no number is rounded.

| Item | Value |
| --- | --- |
| Command | `.env/bin/python experiments/002_routh_symbolic/routh_from_tidal_table.py` |
| Run time | 6 s on 25 December 2026 |
| Output | printed only; stored copy `results/002_routh_symbolic/stdout_routh_from_tidal_table.txt`, whose first line gives the command, the date, the wall time and the load average |
| Reported in | `LOGBOOK.md` entry 1, "Experiment 002, Routh's criterion from the tidal table" |

**What to compare.** The stored copy must show:

- the characteristic polynomial
  `s**2*(m1 + m2 + m3 + s**2)**3*(27*m1*m2 + 27*m1*m3 + 4*m1*s**2 + 27*m2*m3 + 4*m2*s**2 + 4*m3*s**2 + 4*s**4)/4`,
  which is the logbook's s^2 (s^2 + w^2)^3 (s^4 + w^2 s^2 + (beta / 4) w^4);
- remainder 0 on division by s^4 + w^2 s^2 + (beta / 4) w^4, with quotient
  `s**2*(m1 + m2 + m3 + s**2)**3`;
- eigenvalues of the time-averaged table entry K_0, divided by w^2: 1/2 and 0.

`notes/11_completeness_review.md`, finding 7, lists the statements of the reports that rest on
this output.
