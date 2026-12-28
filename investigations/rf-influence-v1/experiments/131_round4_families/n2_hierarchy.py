"""Round 4, set N2: the criterion "hierarchical member". Fixed 27 December 2026, before any
pilot of round 4 and before any neighbour of an orbit of the family was integrated. The words
are in N2_HIERARCHY_RULE.md; this module is their implementation. It reads the orbit alone:
the masses, the starting state, the period. No stability quantity, no neighbour, no radius.

Definition. Bodies 1 and 2 are the two light bodies and body 3 is the heavy body (the order of
every record of fam_n2_quasisatellite.py). The orbit is integrated over one relative period T
and sampled at the N_SAMPLES + 1 = 4097 equally spaced times t_k = k T / 4096, k = 0 .. 4096
(rfi.dynamics.propagate, tolerance 1e-18). At each sampled time
    d_in(t)  = |r_1(t) - r_2(t)|                 the separation of the two light bodies,
    d_out(t) = |r_3(t) - c_12(t)|                the distance of the heavy body from the centre
                                                 of mass c_12 of the two light bodies.
h = the smallest value of d_out(t_k) / d_in(t_k) over the samples.
The member is HIERARCHICAL when both hold:
    (a) the two light bodies are the close pair: of the three pairs of bodies, the pair (1, 2)
        has the smallest value of its largest sampled separation;
    (b) h > THRESHOLD = 1: at every sampled time the heavy body is farther from the centre of
        mass of the light pair than the two light bodies are from each other.
Otherwise it is NOT hierarchical.

Reported beside the flag, deciding nothing: h itself; the flag "near the threshold"
(|h - 1| < NEAR = 0.05); the turning number of the light pair about each other relative to the
rotating frame of the record (whole number; 0 for an orbit of the quasi-satellite type whose
relative vector swings, -1 or another non-zero number when the light pair revolves as a pair);
whether the light pair and the heavy body turn in opposite senses in the inertial frame.
"""
from __future__ import annotations

import math

import numpy as np

import r4f_lib as F

N_SAMPLES = 4096
THRESHOLD = 1.0
NEAR = 0.05
LIGHT = (0, 1)          # indices of the two light bodies in a record of set N2
HEAVY = 2


def hierarchy(rec, n=N_SAMPLES):
    """The hierarchy flag of one record of set N2 and the quantities it is formed from."""
    m = np.asarray(rec["masses"], dtype=float)
    T, theta = float(rec["period"]), float(rec["relative_rotation"])
    state = F.dyn.flatten(rec["q0"], rec["v0"])
    grid = np.linspace(0.0, T, n + 1)
    arr = np.asarray(F.dyn.propagate(state, list(m), T, 2, grid=grid))
    q = arr[:, :6].reshape(-1, 3, 2)
    i, j = LIGHT
    r_in = q[:, i] - q[:, j]
    r_out = q[:, HEAVY] - (m[i] * q[:, i] + m[j] * q[:, j]) / (m[i] + m[j])
    d_in, d_out = np.linalg.norm(r_in, axis=1), np.linalg.norm(r_out, axis=1)
    h = float((d_out / d_in).min())
    dmax = {(a, b): float(np.linalg.norm(q[:, a] - q[:, b], axis=1).max()) for a, b in ((0, 1), (0, 2), (1, 2))}
    close = min(dmax, key=lambda k: dmax[k])
    light_pair_is_close = close == LIGHT
    a_in = np.unwrap(np.arctan2(r_in[:, 1], r_in[:, 0]))
    a_out = np.unwrap(np.arctan2(r_out[:, 1], r_out[:, 0]))
    turns_in = float((a_in[-1] - a_in[0]) / (2 * math.pi))
    turns_out = float((a_out[-1] - a_out[0]) / (2 * math.pi))
    th = theta / (2 * math.pi)
    return {
        "hierarchical": bool(light_pair_is_close and h > THRESHOLD),
        "h_min_outer_over_inner": h,
        "light_pair_is_close_pair": bool(light_pair_is_close),
        "near_threshold": bool(abs(h - THRESHOLD) < NEAR),
        "light_pair_separation_range": [float(d_in.min()), float(d_in.max())],
        "heavy_body_distance_range": [float(d_out.min()), float(d_out.max())],
        # the stricter reading "the heavy body stays farther than the LARGEST separation of the pair"
        # (reported; it is not the criterion)
        "min_outer_over_max_inner": float(d_out.min() / d_in.max()),
        "light_pair_turns_inertial": turns_in,
        "heavy_body_turns_inertial": turns_out,
        "light_pair_turns_in_rotating_frame": int(round(turns_in - th)),
        "light_pair_swings_only": bool(int(round(turns_in - th)) == 0),
        "opposite_senses_inertial": bool(turns_in * turns_out < 0),
        "n_samples": int(n), "threshold": THRESHOLD,
    }
