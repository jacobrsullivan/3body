"""Step 4b: how many constants does each boundary piece need? In-sample (all crossing points, no
held-out block): least-squares polynomials g(x1) = poly_d(f(x2)) for f, g in {identity, sqrt, log},
degree d = 1..5; residual = root-mean-square distance in x1, in grid steps (0.1).

Pieces: "T active" (rho_hi = +2 where it bounds the linearly stable region, 0.4 <= m2 <= 11.4),
"PD active" (rho_lo = -2 where it bounds it, 11.5 <= m2 <= 37.6), and the full curves.

Output: results/031_boundary_symbolic/curve_complexity.csv
"""
from common import *  # noqa: F401,F403


def main():
    bp = pd.read_csv(RES / "boundary_points.csv")
    tr = {"id": (lambda x: x, lambda y: y), "sqrt": (np.sqrt, np.square), "log": (np.log, np.exp)}
    rows = []
    for piece, cond in (("T active", (bp.piece == "T") & bp.active), ("PD active", (bp.piece == "PD") & bp.active),
                        ("T full curve", bp.piece == "T"), ("PD full curve", bp.piece == "PD")):
        q = bp[cond]
        for fx in tr:
            for fy in tr:
                r = dict(piece=piece, n_points=len(q), x1_transform=fy, x2_transform=fx)
                for deg in (1, 2, 3, 4, 5):
                    x, y = tr[fx][0](q.m2.values), tr[fy][0](q.m1.values)
                    pred = tr[fy][1](np.polyval(np.polyfit(x, y, deg), x))
                    r[f"rms_steps_deg{deg}"] = float(np.sqrt(np.mean((pred - q.m1.values) ** 2)) / 0.1)
                rows.append(r)
    t = pd.DataFrame(rows)
    t.to_csv(RES / "curve_complexity.csv", index=False, float_format="%.3f")
    pd.set_option("display.width", 200)
    print(t.to_string(float_format=lambda v: f"{v:.2f}"))
    best = t.loc[t.groupby("piece").rms_steps_deg3.idxmin()]
    print("\nbest transform per piece at degree 3:\n", best.to_string(float_format=lambda v: f"{v:.2f}"))


if __name__ == "__main__":
    main()
