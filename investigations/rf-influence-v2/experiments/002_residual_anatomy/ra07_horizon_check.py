"""T17: is the miss on N2 and N3 a matter of the 2,000-period horizon? x of the orbits followed to
32,000 periods, by set, by the binding term and by the turns of the slower rhythm.
DEVELOPMENT DATA; nothing here is a test result."""
import numpy as np
import pandas as pd
from ra_common import load_orbits, analysis_sample, write, DEV
import os

u = analysis_sample(load_orbits())
h = pd.read_csv(os.path.join(DEV, "dev_horizon.csv"))
h = h[h.run == "round-4 test, horizon part"].merge(
    u[["uid", "x_R", "x_V", "turns_min_2000", "cap_binds_R", "cap_binds_V"]], on="uid")
h["turns_band"] = np.where(h.turns_min_2000 <= 40, "20 to 40 turns", "more than 40 turns")
h["binding_R"] = np.where(h.cap_binds_R == 1, "cap", "rho_geo")
h["x_R_32000"] = h.x_R + h.dlog_2000_32000
h["x_V_32000"] = h.x_V + h.dlog_2000_32000
rows = []
for split in ("all", "turns_band", "binding_R"):
    keys = ["set"] if split == "all" else ["set", split]
    for k, t in h.groupby(keys):
        k = k if isinstance(k, tuple) else (k,)
        rows.append(dict(set=k[0], split=split, value=k[1] if len(k) > 1 else "all", n=len(t),
                         median_change_log10_rho50_2000_to_32000=float(t.dlog_2000_32000.median()),
                         largest_fall=float(t.dlog_2000_32000.min()),
                         median_x_R_at_2000=float(t.x_R.median()), median_x_R_at_32000=float(t.x_R_32000.median()),
                         median_x_V_at_2000=float(t.x_V.median()), median_x_V_at_32000=float(t.x_V_32000.median())))
t17 = pd.DataFrame(rows)
write(t17, "T17_x_at_32000_periods_N2_N3.csv")
print(t17.round(3).to_string())
