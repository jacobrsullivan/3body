"""Re-label the sampled orbits of experiment 070 with the rfi/labels.py that is on disk NOW and
compare with the labels stored in prep.jsonl (made by the version whose SHA-256 is in
config_used.json). Needed because the shared labeller can be replaced by its owner while a
campaign runs.

    .env/bin/python experiments/070_regular_pilot/check_labels_version.py RUN_DIR [RUN_DIR ...]

Writes results/070_regular_pilot/labels_version_check.json. Single process, a few seconds.
"""
import json
import pathlib
import sys

import pilot_lib as pl

import numpy as np  # noqa: E402

from rfi import labels  # noqa: E402

if __name__ == "__main__":
    now = pl.sha256(pl.ROOT / "src" / "rfi" / "labels.py")
    out = {"labels_py_sha256_now": now, "runs": {}}
    for d in sys.argv[1:]:
        d = pathlib.Path(d)
        used = json.loads((d / "config_used.json").read_text())
        lc = used["config"]["labels"]
        rows = []
        for p in pl.read_jsonl(d / "prep.jsonl"):
            if p.get("status") != "ok":
                continue
            lab = labels.label_record(p["work"], max_rung=int(lc["max_rung"]), tol_pair=tuple(lc["tol_pair"]))
            rows.append({"id": p["id"], "verdict_then": p["label"]["verdict"], "verdict_now": lab.get("verdict"),
                         "margin_then": p["label"]["margin"], "margin_now": lab.get("margin"),
                         "margin_err_then": p["label"]["margin_err"], "margin_err_now": lab.get("margin_err")})
        dm = np.array([abs(r["margin_then"] - r["margin_now"]) for r in rows])
        out["runs"][d.name] = {
            "labels_py_sha256_then": used["code_sha256"]["rfi/labels.py"], "same_file": used["code_sha256"]["rfi/labels.py"] == now,
            "n": len(rows), "verdict_changed": [r for r in rows if r["verdict_then"] != r["verdict_now"]],
            "sign_changed": [r["id"] for r in rows if (r["margin_then"] > 0) != (r["margin_now"] > 0)],
            "margin_abs_diff_max": float(dm.max()), "rows": rows}
        print(d.name, "then", used["code_sha256"]["rfi/labels.py"][:12], "now", now[:12], "n", len(rows),
              "verdicts changed", len(out["runs"][d.name]["verdict_changed"]), "signs changed",
              len(out["runs"][d.name]["sign_changed"]), "largest margin difference", float(dm.max()))
    pl.write_json(pl.ROOT / "results" / "070_regular_pilot" / "labels_version_check.json", out)
