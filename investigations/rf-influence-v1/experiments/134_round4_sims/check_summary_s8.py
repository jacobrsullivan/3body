"""Round 4, experiment 134: a check that the S8 row of SUMMARY.md and section 4 of S8/REPORT.md
state the chances of ALL THREE cases of row S8 of the lock (PREPILOT_LOCK_ROUND4.md section 11:
"H1 and H2 for lists of 48 and of 32 orbits with the share of orbits below 40 turns that the
probes show, and with one family that loses no neighbour").

STATUS: DEVELOPMENT PHASE of round 4, 27 December 2026. Written by an AI research agent (task
label `pipeline-repair`) after an adversarial review found that the summary row gave the ranges
of models A and B only. It reads two Markdown files and s8_summary.json (figures from
development data; no orbit, no list, label or pilot file of a round-4 family) and computes
nothing else. Run from the campaign folder:

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/134_round4_sims/check_summary_s8.py

Exit code 0 and a last line "S8 summary: ... ok" mean that every figure checked stands in both
texts as s8_summary.json gives it.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
S8 = ROOT / "results" / "134_round4_sims" / "S8"
WORDS = ("shrinking", "not shrinking", "not decided", "not read")
MODELS = ("A", "B", "C")


def main():
    fig = json.loads((S8 / "s8_summary.json").read_text())["figures_for_the_protocol"]
    summary = (ROOT / "results" / "134_round4_sims" / "SUMMARY.md").read_text()
    row = next(ln for ln in summary.splitlines() if ln.startswith("| S8 | \"the protocol sentences that state these chances\""))
    report = (S8 / "REPORT.md").read_text()
    sec4 = report.split("## 4. What the lock says S8 may change")[1].split("## 5.")[0]
    sec2 = report.split("## 2. What it shows")[1].split("**H1 is a guard.**")[0]
    checked = 0
    for n in ("48", "32"):
        assert set(fig[n]) == set(MODELS), fig[n].keys()
        # per model, as the row prints it: shrinking / not shrinking / not decided / not read
        for m in MODELS:
            cell = f"{m} " + " / ".join(f"{fig[n][m]['H2'][w]:.2f}" for w in WORDS)
            assert cell in row, (n, cell)
            checked += 4
        # the ranges over the three models, in the row and in section 2 of the report
        parts = []
        for w in WORDS:
            v = [fig[n][m]["H2"][w] for m in MODELS]
            parts.append(f"{w} {min(v):.2f} to {max(v):.2f}")
        text = f"at {n} orbits " + ", ".join(parts)
        assert text in row and text in sec2, (n, text)
        checked += 8
        # the most frequent word per model
        for m in MODELS:
            h = fig[n][m]["H2"]
            assert abs(sum(h.values()) - 1.0) < 1e-9
    top48 = {m: max(WORDS, key=lambda w: fig["48"][m]["H2"][w]) for m in MODELS}
    top32 = {m: max(WORDS, key=lambda w: fig["32"][m]["H2"][w]) for m in MODELS}
    assert top48 == {"A": "shrinking", "B": "shrinking", "C": "not decided"}, top48
    assert top32["B"] == "not decided" and top32["C"] == "not decided", top32
    a32 = fig["32"]["A"]["H2"]
    assert abs(a32["shrinking"] - a32["not decided"]) < 0.01
    for text in (row, sec4):
        assert "holds in one of the three cases" in text and "does not hold for lists of 48 orbits" not in text
        assert "one family that loses no neighbour" in text
    assert "0.52 against 0.42" in sec4 and "0.57 against 0.40" in sec4 and "0.49 against 0.47" in sec4
    assert f"{fig['48']['C']['H2']['not decided']:.2f}" == "0.52" and f"{fig['48']['C']['H2']['shrinking']:.2f}" == "0.42"
    print(f"S8 summary: {checked} figures of s8_summary.json compared with SUMMARY.md and S8/REPORT.md; ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
