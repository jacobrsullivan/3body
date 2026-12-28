"""Stage F of experiments/080_lockbox: candidate C1-K (H-compress).

Definition: experiments/020_hill_dev/README.md section 6, with src/rfi/hill.py as it is.
  1. input: masses, starting state, period and relative rotation of ONE CATALOGUE RECORD;
  2. coordinates: hill.com_basis, frame turning at theta / T (frame_turns = 0, the default);
  3. clock exponent p from the config (1.5);
  4. table: hill.table_auto with its defaults; a table that does not converge is recorded
     (table_converged = false) and is scored as a failure of the candidate by the analysis;
  5. K from the config (registered: 4, 8, 16, 32, 64; K = 0 is the constant-field baseline);
  6. prediction: hill.floquet_ode(tab, K) with its defaults (tolerance 1e-15, 64 segments);
  7. verdict rule: predicted linearly stable exactly when margin > 0; an overflow counts as
     linearly unstable (hill.floquet_ode returns margin = -inf then). The band |margin| <= 1e-6
     is recorded as `marginal`.
No label, flag or outcome is read here.
"""
from __future__ import annotations

import math
import time

import lockbox_lib as pl  # noqa: F401  (sets the thread variables and sys.path)

import numpy as np  # noqa: E402

from rfi import dynamics as dyn, hill  # noqa: E402

MARGINAL_BAND = 1e-6          # 020 README section 6, item 7 (reported separately, never used to decide)


def _num(x):
    """JSON-safe float: non-finite values become strings."""
    x = float(x)
    if math.isnan(x):
        return "nan"
    if math.isinf(x):
        return "inf" if x > 0 else "-inf"
    return x


def work(item):
    rec, hc = item["rec"], item["cfg"]
    out = {"id": rec["id"], "clock_p": float(hc["clock_p"])}
    t0 = time.process_time()
    try:
        dim = int(rec["dim"])
        s0 = dyn.flatten(rec["q0"], rec["v0"])
        m = [float(x) for x in rec["masses"]]
        T, th = float(rec["period"]), float(rec.get("relative_rotation") or 0.0)
        tab = hill.table_auto(s0, m, T, dim, th, float(hc["clock_p"]))
        out.update({"ns": int(tab.ns), "table_err": _num(tab.meta["table_err"]),
                    "table_converged": bool(tab.meta["table_converged"]), "table_closure": _num(tab.meta["closure"]),
                    "norms_0_64": [float(x) for x in tab.norms(64)]})
        res = {}
        for K in hc["K"]:
            r = hill.floquet_ode(tab, int(K))
            mg = float(r["margin"])
            res[str(int(K))] = {"margin": _num(mg), "predicted_stable": bool(mg > 0), "overflow": bool(r["overflow"]),
                                "marginal": bool(abs(mg) <= MARGINAL_BAND), "verdict_hill": r["verdict"],
                                "coeffs": [_num(c) for c in r["coeffs"]], "log_norm": _num(r["log_norm"])}
        out["K"] = res
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:300]
    out["cpu_seconds"] = time.process_time() - t0
    return out
