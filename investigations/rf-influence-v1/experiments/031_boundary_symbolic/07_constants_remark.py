"""Step 7: remarks on constants (never claims).

Lagrange: for each split, does the selected P2 formula depend on sigma2 alone, and where is its
zero? (Routh: sigma2 = 1/27 = 0.037037...). This calibrates how well a constant is recovered
when the law is exact.
Development family: every constant of the selected formulas, the nearest fraction with
denominator <= 12 and the relative distance to it, next to the same constant's spread between
splits where the same form recurs (it mostly does not).

Outputs: results/031_boundary_symbolic/constants_lagrange.csv, constants_dev.csv
"""
from common import *  # noqa: F401,F403
import json
import re
from fractions import Fraction

from scipy.optimize import brentq

import p2lib as L
import p2_procedure as P

P2 = RES / "p2"
NUM = re.compile(r"(?<![A-Za-z_0-9.])-?\d+\.?\d*(?:[eE][-+]?\d+)?")


def main():
    rows = []
    for sp in P.SPLITS:
        f = json.loads((P2 / f"lagrange__{sp}__formula.json").read_text())
        part = f["parts"]["y_D"]
        if not part["active"]:
            continue
        eq = part["equation"]
        cols = L.FROZEN["variables"]

        def g(s2):
            X = pd.DataFrame({c: [np.nan] for c in cols})
            X["sigma2"] = s2
            return float(L.evaluate(eq, X)[0])
        only = bool(np.isfinite(g(0.03)) and np.isfinite(g(0.045)))
        root = brentq(g, 0.03, 0.045, xtol=1e-14) if only and g(0.03) * g(0.045) < 0 else float("nan")
        rows.append(dict(split=sp, size=part["size"], depends_on_sigma2_only=only, zero_sigma2=root,
                         routh=1 / 27, relative_difference=(root - 1 / 27) * 27, equation=eq))
    t = pd.DataFrame(rows)
    t.to_csv(RES / "constants_lagrange.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 150)
    print(t.to_string(float_format=lambda x: f"{x:.7g}"))

    rows = []
    for sp in P.SPLITS + ("S1",):
        fp = P2 / f"dev_roadmap_case2__{sp}__formula.json"
        if not fp.exists():
            continue
        f = json.loads(fp.read_text())
        for name, part in f["parts"].items():
            if not part["active"]:
                continue
            for c in NUM.findall(re.sub(r"[A-Za-z_]+\d+", "v", part["equation"])):
                x = float(c)
                fr = Fraction(x).limit_denominator(12)
                rows.append(dict(split=sp, target=name, constant=x, nearest_fraction=str(fr),
                                 relative_distance=abs(x - float(fr)) / abs(x) if x else 0.0, equation=part["equation"]))
    d = pd.DataFrame(rows)
    d.to_csv(RES / "constants_dev.csv", index=False)
    print(d.drop(columns="equation").to_string(float_format=lambda x: f"{x:.6g}"))
    print("constants within 0.1 % of a fraction with denominator <= 12:", int((d.relative_distance < 1e-3).sum()), "of", len(d))


if __name__ == "__main__":
    main()
