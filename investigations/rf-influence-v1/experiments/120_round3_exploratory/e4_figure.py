#!/usr/bin/env python
"""E4. Figure for the owner page: predicted radius P against measured radius rho_50.

EXPLORATORY.  Nothing here was registered before the test; the figure shows the registered
radii and the measured radii of the 512 in-scope orbits and decides nothing.  The verdicts
printed in the panel headings are those of the frozen script (r3_conclusion.json).

Form: six small panels (one per set) on common logarithmic axes, one mark per orbit, the
line "measured = predicted" and a band of a factor 2 around it.  One colour (one series);
a radius outside the ladder is a hollow triangle at its coded value.  Colours: slot 1 of
the validated palette of the dataviz skill on the surfaces of the owner page
(light #ffffff, dark #0b1726); inks and hairlines are the page's own tokens.

Writes, under results/110_round3_test/exploratory/:
  fig_predicted_vs_measured_light.svg
  fig_predicted_vs_measured_dark.svg
  fig_predicted_vs_measured_table.csv   the table view of the figure; it holds NO orbit id
                                        (rows are numbered inside each set by predicted radius)
The SVG files hold no orbit id, no script, no external font or image, no <style> element
(presentation attributes only, so that both files can be inlined in one page).
"""
import csv
import math
from xml.sax.saxutils import escape

import numpy as np

import xcommon as xc

W = 900
FONT = "system-ui, -apple-system, 'Segoe UI', sans-serif"
THEMES = {
    "light": {"surface": "#ffffff", "ink": "#10223a", "ink2": "#4d5f75", "grid": "#d5dfe8", "axis": "#b3c0cd", "series": "#257de0"},
    "dark": {"surface": "#0b1726", "ink": "#e8f0f8", "ink2": "#a9b8c8", "grid": "#29405a", "axis": "#3d5673", "series": "#338ced"},
}
FAMILY = {"A": "opened catalogue family", "D": "roadmap_case1 (catalogue)", "C2": "roadmap_case2 (catalogue)",
          "L": "elliptic Lagrange solutions", "H": "retrograde hierarchical orbits", "U": "prograde hierarchical orbits"}
LO, HI = -6.0, 0.0          # common axes: 1e-6 to 1, both ways
ML, MR = 62, 12             # left and right margin
GAP = 20                    # gap between panels
PW = (W - ML - MR - 2 * GAP) / 3.0
PH = PW
TOP = 98                    # title and legend (three rows)
HEAD = 40                   # heading of a panel
ROWGAP = 16
BOTTOM = 46
H = int(TOP + 2 * (HEAD + PH) + ROWGAP + BOTTOM)
SUP = str.maketrans("-0123456789", "\u207b\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079")


def tick_label(e):
    return "1" if e == 0 else "10" + str(e).translate(SUP)


def fmt(v):
    return ("%.3g" % v) if v >= 1e-4 else ("%.2e" % v)


def collect():
    verd = xc.load_verdicts()["verdicts"]
    data, table = {}, []
    for s in xc.SETS:
        tab = xc.orbit_table(s)
        rep = xc.report_json(s)
        ins = tab[(tab["in_scope"] == 1) & (tab["complete"] == 1)].sort_values(["P", "rho50_v2_final"]).reset_index(drop=True)
        P = ins["P"].to_numpy(float); r = ins["rho50_v2_final"].to_numpy(float); c = ins["rho50_code_v2_final"].to_numpy(int)
        assert np.all(np.isfinite(P)) and np.all(P > 0)
        inside = int(((c == 0) & (np.abs(np.log10(r / P)) <= math.log10(2.0))).sum())
        assert inside == rep["candidates"]["PE"]["n_within_factor_2"], s
        data[s] = {"P": P, "rho50": r, "code": c, "rungs": rep["rungs"], "verdict": verd[s], "n": len(ins),
                   "inside": inside, "n_x": int((c == 0).sum())}
        for i in range(len(ins)):
            table.append({"set": s, "verdict_of_the_set": verd[s], "row_in_set_by_predicted_radius": i + 1,
                          "predicted_radius_P": repr(float(P[i])), "measured_radius_rho_50": repr(float(r[i])),
                          "radius_inside_the_ladder": int(c[i] == 0),
                          "censoring_code": int(c[i]),
                          "x_log10_measured_over_predicted": (repr(math.log10(r[i] / P[i])) if c[i] == 0 else ""),
                          "within_a_factor_2": (int(abs(math.log10(r[i] / P[i])) <= math.log10(2.0)) if c[i] == 0 else "")})
    return data, table


def svg(mode, data):
    t = THEMES[mode]
    o = []
    a = o.append
    n_all = sum(d["n"] for d in data.values())
    a('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" '
      'aria-labelledby="pvm-%s-t pvm-%s-d" font-family="%s">' % (W, H, W, H, mode, mode, FONT))
    a('<title id="pvm-%s-t">Predicted radius P against measured radius rho_50 for the %d in-scope orbits of round 3, one panel per set</title>' % (mode, n_all))
    a('<desc id="pvm-%s-d">Six panels on common logarithmic axes from 0.000001 to 1. One dot per orbit; the dashed line is '
      'measured = predicted; the band, a factor 2 either way, is a reading aid and not a bar of the test. Measured over '
      '2,000 periods. Sets A, D, C2, L and H met their registered bars (on H the one bar tests the size of the radius at '
      'the median and nothing more; on D the bars test its size and the spread of its error). The verdict of set U is '
      'uninformative: no verdict met or not met attaches to its panel. The table view is the file '
      'fig_predicted_vs_measured_table.csv.</desc>' % mode)
    a('<defs><clipPath id="pvm-%s-clip"><rect x="0" y="0" width="%.2f" height="%.2f"/></clipPath></defs>' % (mode, PW, PH))
    # title
    a('<text x="%d" y="22" font-size="15" font-weight="600" fill="%s">Predicted radius P against measured radius rho_50: '
      '%d in-scope orbits, measured over 2,000 periods</text>' % (ML - 50, t["ink"], n_all))
    # legend, three rows
    y1, y2, y3 = 46, 66, 86
    x = ML - 50
    a('<circle cx="%d" cy="%d" r="4" fill="%s" stroke="%s" stroke-width="1"/>' % (x + 5, y1 - 4, t["series"], t["surface"]))
    a('<text x="%d" y="%d" font-size="12" fill="%s">one orbit, measured radius inside the ladder</text>' % (x + 15, y1, t["ink2"]))
    x2 = x + 290
    a('<path d="M%d %d l5 -9 l-10 0 z" fill="none" stroke="%s" stroke-width="1.6" stroke-linejoin="round"/>' % (x2 + 5, y1 + 1, t["series"]))
    a('<text x="%d" y="%d" font-size="12" fill="%s">measured radius below the ladder: at a coded value, not counted in the band (1 orbit, set L)</text>' % (x2 + 16, y1, t["ink2"]))
    a('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.5" stroke-dasharray="6 4"/>' % (x - 2, y2 - 4, x + 24, y2 - 4, t["ink2"]))
    a('<text x="%d" y="%d" font-size="12" fill="%s">measured = predicted</text>' % (x + 31, y2, t["ink2"]))
    x3 = x + 168
    a('<rect x="%d" y="%d" width="24" height="12" fill="%s" fill-opacity="0.16"/>' % (x3, y2 - 10, t["ink2"]))
    a('<text x="%d" y="%d" font-size="12" fill="%s">within a factor 2 either way: a reading aid, not a bar of the test</text>' % (x3 + 31, y2, t["ink2"]))
    x4 = x + 9
    a('<rect x="%d" y="%d" width="4" height="14" rx="2" fill="%s"/>' % (x4, y3 - 11, t["axis"]))
    a('<text x="%d" y="%d" font-size="12" fill="%s">ladder of the set (the distances measured), right of its panel</text>' % (x + 31, y3, t["ink2"]))
    a('<text x="%d" y="%d" font-size="12" fill="%s">above the dashed line: P too strict; below it: too generous</text>' % (x + 420, y3, t["ink2"]))

    def sx(v):
        return (math.log10(v) - LO) / (HI - LO) * PW

    def sy(v):
        return PH - (math.log10(v) - LO) / (HI - LO) * PH

    for k, s in enumerate(xc.SETS):
        d = data[s]
        col, row = k % 3, k // 3
        x0 = ML + col * (PW + GAP)
        y0 = TOP + row * (HEAD + PH + ROWGAP) + HEAD
        a('<g transform="translate(%.2f %.2f)">' % (x0, y0))
        # heading
        a('<text x="0" y="-23" font-size="13" font-weight="600" fill="%s">Set %s \u00b7 %s</text>' % (t["ink"], s, escape(FAMILY[s])))
        if d["verdict"] == "met":
            # the qualifiers of the fixed pattern sentence: H size only; D size and spread of the error
            words = {"H": "met its registered bar (size only)", "D": "met its registered bars (size and spread)"}.get(s, "met its registered bars")
            a('<text x="0" y="-7" font-size="12" fill="%s">%s</text>' % (t["ink2"], words))
        else:
            assert d["verdict"] == "uninformative" and s == "U"
            a('<text x="0" y="-7" font-size="12" fill="%s"><tspan font-weight="600" fill="%s">verdict: uninformative</tspan></text>'
              % (t["ink2"], t["ink"]))
        # grid
        for e in range(int(LO), int(HI) + 1):
            p = (e - LO) / (HI - LO)
            a('<line x1="%.2f" y1="0" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="1"/>' % (p * PW, p * PW, PH, t["grid"]))
            a('<line x1="0" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="1"/>' % (PH - p * PH, PW, PH - p * PH, t["grid"]))
        a('<rect x="0" y="0" width="%.2f" height="%.2f" fill="none" stroke="%s" stroke-width="1"/>' % (PW, PH, t["axis"]))
        a('<g clip-path="url(#pvm-%s-clip)">' % mode)
        # band of a factor 2 and the line measured = predicted
        f2 = math.log10(2.0) / (HI - LO) * PH
        a('<path d="M0 %.2f L%.2f %.2f L%.2f %.2f L0 %.2f z" fill="%s" fill-opacity="0.16"/>' % (PH - f2, PW, -f2, PW, f2, PH + f2, t["ink2"]))
        a('<line x1="0" y1="%.2f" x2="%.2f" y2="0" stroke="%s" stroke-width="1.5" stroke-dasharray="6 4"/>' % (PH, PW, t["ink2"]))
        # marks
        for P, r, c in zip(d["P"], d["rho50"], d["code"]):
            cx, cy = sx(P), sy(r)
            if c == 0:
                tip = "Set %s: predicted P %s, measured rho_50 %s, x %+.2f" % (s, fmt(P), fmt(r), math.log10(r / P))
                a('<circle cx="%.2f" cy="%.2f" r="3.1" fill="%s" stroke="%s" stroke-width="0.9"><title>%s</title></circle>'
                  % (cx, cy, t["series"], t["surface"], escape(tip)))
        for P, r, c in zip(d["P"], d["rho50"], d["code"]):
            if c != 0:
                cx, cy = sx(P), sy(r)
                up = c > 0
                tip = "Set %s: predicted P %s, measured radius %s the ladder (drawn at the coded value %s)" % (s, fmt(P), "above" if up else "below", fmt(r))
                dy = -5.5 if up else 5.5
                a('<path d="M%.2f %.2f L%.2f %.2f L%.2f %.2f z" fill="%s" stroke="%s" stroke-width="1.6" stroke-linejoin="round"><title>%s</title></path>'
                  % (cx, cy + dy, cx - 5.2, cy - dy * 0.64, cx + 5.2, cy - dy * 0.64, t["surface"], t["series"], escape(tip)))
        a('</g>')
        # ladder: the range of the rungs on the measured (vertical) axis, drawn just right of the frame
        # so that it covers neither the line "measured = predicted" nor a mark
        a('<rect x="%.2f" y="%.2f" width="4" height="%.2f" rx="2" fill="%s"><title>Ladder of set %s: %d rungs from %s to %s</title></rect>'
          % (PW + 4, sy(d["rungs"][-1]), sy(d["rungs"][0]) - sy(d["rungs"][-1]), t["axis"], s, len(d["rungs"]), fmt(d["rungs"][0]), fmt(d["rungs"][-1])))
        # direct label: orbits inside the band (number printed by the frozen report); a second line where one is needed
        lab = "%d of %d orbits inside the band" % (d["inside"], d["n"])
        second = {"U": "(no verdict attaches)"}.get(s)
        if int((d["code"] != 0).sum()) > 0:
            assert s == "L" and int((d["code"] != 0).sum()) == 1
            second = "(the triangle is not counted)"
        if second:
            a('<text x="%.2f" y="%.2f" font-size="11.5" text-anchor="end" fill="%s">%s</text>' % (PW - 8, PH - 24, t["ink2"], lab))
            a('<text x="%.2f" y="%.2f" font-size="11.5" text-anchor="end" fill="%s">%s</text>' % (PW - 8, PH - 9, t["ink2"], second))
        else:
            a('<text x="%.2f" y="%.2f" font-size="11.5" text-anchor="end" fill="%s">%s</text>' % (PW - 8, PH - 9, t["ink2"], lab))
        # ticks
        for e in range(int(LO), int(HI) + 1, 2):
            p = (e - LO) / (HI - LO)
            if row == 1:
                anchor = "start" if e == int(LO) else ("end" if e == int(HI) else "middle")
                a('<text x="%.2f" y="%.2f" font-size="11.5" text-anchor="%s" fill="%s">%s</text>' % (p * PW, PH + 16, anchor, t["ink2"], tick_label(e)))
            if col == 0:
                a('<text x="-7" y="%.2f" font-size="11.5" text-anchor="end" fill="%s">%s</text>' % (PH - p * PH + 4, t["ink2"], tick_label(e)))
        a('</g>')
    # axis titles
    a('<text x="%.2f" y="%d" font-size="12.5" text-anchor="middle" fill="%s">predicted radius P (scale-free distance; 1 is roughly the size of the orbit)</text>'
      % (ML + (3 * PW + 2 * GAP) / 2, H - 10, t["ink2"]))
    ymid = TOP + HEAD + PH + ROWGAP / 2 + HEAD / 2
    a('<text transform="translate(16 %.2f) rotate(-90)" font-size="12.5" text-anchor="middle" fill="%s">measured radius rho_50 (same distance)</text>' % (ymid, t["ink2"]))
    a('</svg>')
    return "\n".join(o) + "\n"


def main():
    data, table = collect()
    with open(xc.OUT + "/fig_predicted_vs_measured_table.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0].keys()))
        w.writeheader(); w.writerows(table)
    for mode in ("light", "dark"):
        text = svg(mode, data)
        for bad in ("hpro114", "hier114", "lag111", "roadmap_case1:", "roadmap_case2:", "nonhier135445", "<script", "<style", "http://", "https://"):
            assert bad not in text.replace("http://www.w3.org/2000/svg", ""), bad
        xc.write_text("fig_predicted_vs_measured_%s.svg" % mode, text)
    print("E4 written:", {s: (d["n"], d["inside"], int((d["code"] != 0).sum())) for s, d in data.items()}, "height", H)


if __name__ == "__main__":
    main()
