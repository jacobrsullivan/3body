#!/usr/bin/env python
"""Successor decision rule for the WP3 known-quotient search (post-hoc).

THE DEFECT
    The frozen campaign (validation-external/wp3-multi-candidate-v2-known-
    quotient/scripts/run_search.py) runs its spectrum with three SVD backends
    and demands, as a readiness gate, that the three smallest values agree to
    a RELATIVE spread of 1e-6.  For a function that is exactly conserved the
    smallest value is zero plus rounding noise (1e-13 to 1e-11), and relative
    agreement between noise values is meaningless: the spread is close to 1.
    The gate then fails and the campaign ends as INVALID_SEARCH_NOT_READY
    although all three backends flag the same function.  Each integral planted
    in verify_wp3.py (check D1) ends that way instead of as
    CANDIDATE_SUBSPACE_REQUIRES_RESOLUTION.

THE CORRECTION (one change)
    In a domain where the smallest value of EVERY backend is at or below that
    backend's own rounding guard (its "generalized_spectral_uncertainty"), the
    relative-spread gate is not applied.  The backends then agree in the only
    sense available: each value is indistinguishable from zero.  Everywhere
    else the gate applies as frozen.  All other gates, the candidate rule, the
    1e-10 threshold and the order of the status decisions are unchanged.

WHY THE DEFECT COULD NOT PRODUCE A FALSE NULL
    1. The gate is only ever combined with AND.  A gate that fails when it
       should pass can turn a result into INVALID, never into a null.
    2. A null separately requires every guarded lower bound, value minus guard
       floored at zero, to exceed 1e-10 in every domain.  Where the correction
       waives the gate that bound is exactly 0, so the waiver itself excludes
       a null.  Hence this rule returns COMPLETE_BOUNDED_NULL_RESULT for
       exactly the same inputs as the frozen rule.
    Point 2 is enforced here, not assumed: check_consistency() recomputes the
    bound, the spread and the null flag of every domain from the recorded
    values and guards, and a file that contradicts itself is refused with an
    error under both rules.  An earlier version trusted the recorded flag and
    returned a null for an edited file; the campaign cannot write such a file.
    The other gates cannot be recomputed from the file.  They are taken as
    recorded, by both rules alike.

WHAT IT DOES NOT CHANGE
    The frozen campaign, its specification, its locks and its result are left
    as they are.  This file was written after that result was known; it is not
    preregistered and has no qualification status.  A function whose smallest
    value lies above the guard but is still small enough for noise to exceed
    1e-6 of it ends as INVALID (inconclusive) under both rules.

USE
    decide(results) takes the dictionary the campaign writes to
    results/search_results.json.  From the command line:
        python wp3_corrected_decision.py path/to/search_results.json
    Standard library only; nothing is written.
"""

from __future__ import annotations

import json
import math
import sys

INVALID = "INVALID_SEARCH_NOT_READY"
CANDIDATE = "CANDIDATE_SUBSPACE_REQUIRES_RESOLUTION"
NULL = "COMPLETE_BOUNDED_NULL_RESULT"
DOMAINS = ("development", "calibration", "challenge")
DRIVERS = ["gesdd", "gesvd", "numpy"]
THRESHOLD = 1e-10  # the frozen candidate threshold
SPREAD_GATE = "{}_backend_smallest_generalized_relative_spread"


def values_and_guards(summary):
    """[(smallest value, rounding guard)] for each SVD backend of one domain."""
    return [
        (
            float(fit["generalized_singular_values"][0]),
            float(fit["generalized_spectral_uncertainty"]),
        )
        for fit in summary["fits"]
    ]


def check_consistency(results):
    """Raise ValueError unless every quantity a null rests on follows from the recorded fits.

    The formulas are those of the campaign's _domain_summary, so on a file the
    campaign wrote the recorded and recomputed numbers are equal bit for bit.
    """
    search, observed = results["search"], {
        g["name"]: g["observed"] for g in results["readiness_gates"]
    }
    same = lambda a, b: a == b or (math.isnan(a) and math.isnan(b))
    for name in DOMAINS:
        summary = search["domains"][name]
        fits, pairs = summary["fits"], values_and_guards(summary)
        if sorted(fit["driver"] for fit in fits) != DRIVERS:
            raise ValueError(
                f"{name}: expected one fit from each of the three SVD backends"
            )
        values = [value for value, _ in pairs]
        lower = min(max(0.0, value - guard) for value, guard in pairs)
        spread = (max(values) - min(values)) / max(max(values), sys.float_info.min)
        ranks_agree = all(
            len({fit[key] for fit in fits}) == 1 for key in ("value_rank", "mode_count")
        )
        for what, holds in (
            (
                "candidate threshold",
                summary["candidate_threshold"]
                == search["candidate_threshold"]
                == THRESHOLD,
            ),
            (
                "negative value or guard",
                not any(value < 0 or guard < 0 for value, guard in pairs),
            ),
            (
                "order of the singular values",
                not any(
                    q < value
                    for fit, value in zip(fits, values)
                    for q in fit["generalized_singular_values"]
                ),
            ),
            (
                "guarded lower bound",
                same(summary["backend_guarded_lower_bound"], lower),
            ),
            (
                "backend spread",
                same(summary["backend_smallest_generalized_relative_spread"], spread)
                and same(observed[SPREAD_GATE.format(name)], spread),
            ),
            (
                "null flag",
                summary["certifies_no_eligible_direction"]
                is (ranks_agree and lower > THRESHOLD),
            ),
        ):
            if not holds:
                raise ValueError(
                    f"{name}: the file contradicts its own singular values ({what})"
                )


def indistinguishable_from_zero(summary):
    """True if every backend's smallest value is within its own rounding guard."""
    pairs = values_and_guards(summary)
    return bool(pairs) and all(
        math.isfinite(value) and math.isfinite(guard) and 0 <= value <= guard
        for value, guard in pairs
    )


def gate_passes(gate):
    """Re-evaluate a recorded gate; NaN never passes."""
    seen, limit = gate["observed"], gate["threshold"]
    holds = {"<=": seen <= limit, ">=": seen >= limit, "==": seen == limit}[
        gate["comparator"]
    ]
    return bool(holds) and gate["passed"] is True


def decide(results, corrected=True):
    """Campaign status under the corrected rule, or the frozen one if corrected=False.

    Raises ValueError for a file that is incomplete or contradicts itself.
    """
    search, gates = results["search"], results["readiness_gates"]
    domains = search["domains"]
    names = [gate["name"] for gate in gates]
    if set(domains) != set(DOMAINS) or any(
        names.count(SPREAD_GATE.format(d)) != 1 for d in DOMAINS
    ):
        raise ValueError("not a complete known-quotient search result")
    check_consistency(results)
    waivable = {
        SPREAD_GATE.format(d)
        for d in DOMAINS
        if corrected and indistinguishable_from_zero(domains[d])
    }
    failed = [gate["name"] for gate in gates if not gate_passes(gate)]
    blocking = [name for name in failed if name not in waivable]
    null_certified = all(
        domains[d]["certifies_no_eligible_direction"] is True for d in DOMAINS
    )
    if blocking:
        status = INVALID
    elif search["candidate_subspace_count"]:
        status = CANDIDATE
    elif null_certified:
        status = NULL
    else:
        status = INVALID
    return {
        "rule": "corrected" if corrected else "frozen",
        "status": status,
        "blocking_gates": blocking,
        "waived_gates": sorted(waivable),
        "candidate_subspace_count": search["candidate_subspace_count"],
        "guarded_lower_bounds": {
            d: domains[d]["backend_guarded_lower_bound"] for d in DOMAINS
        },
    }


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: wp3_corrected_decision.py search_results.json")
    with open(sys.argv[1], encoding="utf-8") as handle:
        results = json.load(handle)
    try:
        frozen, corrected = decide(results, corrected=False), decide(results)
    except ValueError as error:
        raise SystemExit(f"refused, no status given: {error}") from None
    print(
        json.dumps(
            {
                "status_in_file": results["status"],
                "frozen_rule": frozen,
                "corrected_rule": corrected,
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    main()
