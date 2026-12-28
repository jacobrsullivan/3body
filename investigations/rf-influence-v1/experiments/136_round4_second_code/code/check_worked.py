#!/usr/bin/env python
"""Compare the second code with the worked numbers of section 7 of the rule text.

The worked numbers are read from the text file itself (regular expressions on
sections 7.1, 7.2, 7.3 and the check values of step R4-6), so that nothing is
copied by hand.  The inputs of orbits A and B are the rows devL#047 and
devH#008 of dev_prep.jsonl; they are compared with the input tables of the
text first.

    python -B check_worked.py RULE_TEXT_ROUND4.md dev_prep.jsonl out.json out.txt

Written 27 December 2026 by an AI research agent (label "second-code").
"""
import json
import math
import re
import sys

import numpy as np

import r4second as r

NUM = r"[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?"
ROWS = []          # every comparison


def rel(a, b):
    a = float(a)
    b = float(b)
    if a == b:
        return 0.0
    if b == 0.0:
        return abs(a)
    return abs(a / b - 1.0)


def add(orbit, step, name, text, mine, kind="rel", digits=17):
    """kind 'rel': relative difference |mine / text - 1|; 'exact': equality."""
    if kind == "exact":
        ok = (text == mine)
        ROWS.append(dict(orbit=orbit, step=step, quantity=name, text=str(text), mine=str(mine),
                         kind="exact", equal=bool(ok)))
    else:
        row = dict(orbit=orbit, step=step, quantity=name, text=repr(float(text)),
                   mine=repr(float(mine)), kind="rel", reldiff=rel(mine, text),
                   printed_digits=digits)
        if digits < 17:
            # a number printed with fewer digits: is the second code's number
            # within half a unit of the last printed digit?
            row["equal_as_printed"] = bool(abs(float(mine) - float(text)) <= 0.5 * last_place(float(text)) * (1 + 1e-6))
        ROWS.append(row)


def last_place(x):
    """One unit of the last digit of x as its shortest decimal text writes it."""
    s = repr(float(x))
    mant, ex = s.split("e") if "e" in s else (s, "0")
    dec = len(mant.split(".")[1]) if "." in mant else 0
    return 10.0 ** (int(ex) - dec)


def nums(s):
    return [float(x) for x in re.findall(NUM, s)]


def after(sec, label, count=1, stop=None):
    """The first `count` numbers after `label` in sec."""
    i = sec.index(label) + len(label)
    chunk = sec[i:i + 1200]
    if stop is not None and stop in chunk:
        chunk = chunk[:chunk.index(stop)]
    v = nums(chunk)[:count]
    if len(v) != count:
        raise RuntimeError("cannot read %d numbers after %r" % (count, label))
    return v if count > 1 else v[0]


def table_after(sec, label):
    """Rows (lists of cell strings) of the first table after label."""
    i = sec.index(label)
    lines = sec[i:].split("\n")
    rows = []
    started = False
    for ln in lines[1:] if not lines[0].startswith("|") else lines:
        if ln.startswith("|"):
            started = True
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            rows.append(cells)
        elif started:
            break
    return [rw for rw in rows[2:]]          # drop the header and the rule


def cplx(s):
    return complex(s.replace("i", "j"))


def check_orbit(tag, sec, row):
    # ---------------- inputs ----------------
    t = {rw[0]: rw[1] for rw in table_after(sec, "| Input | Value |")}
    orb, tw = row["orb"], row["twist"]
    pairs = [("masses", nums(t["masses m_1, m_2, m_3"]), orb["masses"]),
             ("state0 q", nums(t["state0: q_1 (x, y), q_2, q_3"]), orb["state0"][:6]),
             ("state0 v", nums(t["state0: v_1 (x, y), v_2, v_3"]), orb["state0"][6:]),
             ("period", nums(t["period T"]), [orb["period"]]),
             ("theta", nums(t["relative_rotation theta"]), [orb["relative_rotation"]]),
             ("ell", nums(t["ell"]), [orb["ell"]]), ("u", nums(t["u"]), [orb["u"]]),
             ("omega", nums(t["omega_1, omega_2"]), tw["omega"]),
             ("sigma", nums(t["sigma_1, sigma_2"]), tw["sigma"]),
             ("tau", nums(t["tau_11, tau_12, tau_21, tau_22"]), tw["tau"][0] + tw["tau"][1]),
             ("action_unit", nums(t["action_unit A_u"]), [tw["action_unit"]]),
             ("K, m", nums(t["K; m_1, m_2"]), [row["K"]] + list(row["m"]))]
    for name, a, b in pairs:
        add(tag, "inputs", name + " (text table against the row of dev_prep.jsonl)",
            [float(x) for x in a], [float(x) for x in b], kind="exact")

    res = r.predict(row, keep=True)
    assert res["status"] == "radius", res
    wk = res["_work"]
    inp, geo, shp, lines = wk["inp"], wk["geo"], wk["shp"], wk["lines"]
    c1 = wk["cloud_s1"]
    ph = geo["phase_info"]

    # ---------------- R4-1, R4-2 ----------------
    add(tag, "R4-1", "M", after(sec, "M = "), float(np.sum(inp["masses"])), digits=10)
    wd = after(sec, "position places of body 1, 2, 3: ", 3) + after(sec, "velocity places: ", 3)
    mine = [geo["wdiag"][0], geo["wdiag"][2], geo["wdiag"][4], geo["wdiag"][6], geo["wdiag"][8],
            geo["wdiag"][10]]
    for i in range(6):
        add(tag, "R4-1", "W diagonal %d" % i, wd[i], mine[i], digits=10)
    add(tag, "R4-2", "g_0", after(sec, "g_0 = "), ph["g0"])
    add(tag, "R4-2", "g_1", after(sec, "g_1 = "), ph["g1"])
    add(tag, "R4-2", "sigma_1", after(sec, "sigma_1 = "), ph["sigma1"])
    add(tag, "R4-2", "s_1", after(sec, ", s_1 = "), ph["s1"])
    add(tag, "R4-2", "s_N", after(sec, "s_N = "), ph["sN"])
    add(tag, "R4-2", "sum of g over the phases", after(sec, "over the 2,048 phases: "), geo["gsum"])
    for rw in table_after(sec, "| Phase g | stretched time"):
        g = int(rw[0])
        add(tag, "R4-2", "phase %d: step j" % g, int(rw[2]), int(ph["j"][g]), kind="exact")
        add(tag, "R4-2", "phase %d: S_g" % g, float(rw[1]), ph["S"][g])
        add(tag, "R4-2", "phase %d: f_g" % g, float(rw[3]), ph["f"][g])
        add(tag, "R4-2", "phase %d: t_g" % g, float(rw[4]), geo["t"][g])
        add(tag, "R4-2", "phase %d: w_g" % g, float(rw[5]), geo["w"][g])

    # ---------------- R4-3 ----------------
    i = sec.index("**R4-3.**")
    para = sec[i:sec.index("**R4-4.**")]
    q = nums(para[para.index("q = ("):para.index("), v = (")])
    v = nums(para[para.index("v = ("):para.index("). First row")])
    st = np.array(q[-6:] + v[-6:])
    for k in range(12):
        add(tag, "R4-3", "state at phase 1000, entry %d" % k, st[k], geo["X"][1000, k])
    fr = nums(para[para.index("First row of Phi at that phase: "):para.index(". Trace of that Phi")])
    for k in range(12):
        add(tag, "R4-3", "Phi at phase 1000, first row, entry %d" % k, fr[k], geo["Phi"][1000, 0, k],
            digits=10)
    add(tag, "R4-3", "trace of Phi at phase 1000", after(para, "Trace of that Phi: "),
        float(np.trace(geo["Phi"][1000])), digits=9)
    add(tag, "R4-3", "trace of M_T", after(para, "Phi_T: "), geo["trace_MT"], digits=10)

    # ---------------- R4-4 ----------------
    i = sec.index("**R4-4.**")
    para = sec[i:sec.index("**R4-5, R4-6.**")]
    ch = para[para.index("Eigenvalues chosen: "):para.index("; largest distance")]
    cz = [cplx(x.strip()) for x in ch.replace("Eigenvalues chosen: ", "").split(";")]
    for jm in range(2):
        ROWS.append(dict(orbit=tag, step="R4-4", quantity="eigenvalue chosen for mode %d" % (jm + 1),
                         text=str(cz[jm]), mine=str(geo["eig_chosen"][jm]), kind="rel",
                         reldiff=abs(geo["eig_chosen"][jm] - cz[jm]), printed_digits=12))
    miss_text = after(para, "largest distance ")
    ROWS.append(dict(orbit=tag, step="R4-4", quantity="eigenvalue miss (absolute values; both are rounding)",
                     text=repr(miss_text), mine=repr(geo["eig_miss"]), kind="info"))
    sg = [int(x) for x in re.findall(r"[-+]1", para[para.index("Signs of Omega"):para.index("The mode vectors")])]
    add(tag, "R4-4", "signs of Omega(Re v, Im v)", sg, list(geo["krein_map"]), kind="exact")
    tab = table_after(para, "| Place | v_1 | v_2 |")
    for jm in range(2):
        vt = np.array([cplx(rw[1 + jm]) for rw in tab])
        vm = geo["v"][jm].copy()
        k = int(np.argmax(np.abs(vt)))
        vm = vm * (abs(vm[k]) / vm[k])
        ROWS.append(dict(orbit=tag, step="R4-4",
                         quantity="mode vector v_%d: largest |difference| of an entry over largest |entry|" % (jm + 1),
                         text="12 complex entries", mine="12 complex entries", kind="rel",
                         reldiff=float(np.max(np.abs(vm - vt)) / np.max(np.abs(vt))), printed_digits=12))

    # ---------------- R4-5, R4-6 ----------------
    add(tag, "R4-5", "smallest singular-value ratio of A", after(sec, "(rows divided by their lengths): "),
        geo["sv_ratio"], digits=4)
    for (g, k) in ((0, 0), (1000, 5)):
        label = "*Ray (g = %d, k = %d).*" % (g, k)
        tab = table_after(sec, label)
        cc, zz, uu = r.uniform_numbers(1, [g], [k])
        nn = r.normal_numbers(uu)[0, 0]
        cc, zz, uu = cc[0, 0], zz[0, 0], uu[0, 0]
        Pi = geo["Pi"][g]
        y = Pi @ nn
        d = (y / math.sqrt(float(y @ y))) / geo["wdiag"]
        add(tag, "R4-6", "ray (%d,%d): 12 counters c" % (g, k), [int(rw[1]) for rw in tab],
            [int(x) for x in cc], kind="exact")
        add(tag, "R4-6", "ray (%d,%d): 12 values z" % (g, k), [int(rw[2]) for rw in tab],
            [int(x) for x in zz], kind="exact")
        add(tag, "R4-6", "ray (%d,%d): 12 numbers u_a, as doubles" % (g, k), [float(rw[3]) for rw in tab],
            [float(x) for x in uu], kind="exact")
        for a in range(12):
            add(tag, "R4-6", "ray (%d,%d): n_%d" % (g, k, a), float(tab[a][4]), nn[a])
            add(tag, "R4-6", "ray (%d,%d): Pi_%d%d" % (g, k, a, a), float(tab[a][5]), Pi[a, a])
            add(tag, "R4-6", "ray (%d,%d): y_%d" % (g, k, a), float(tab[a][6]), y[a])
            add(tag, "R4-6", "ray (%d,%d): d_%d" % (g, k, a), float(tab[a][7]), d[a])
        i = sec.index(label)
        para = sec[i:]
        para = para[para.index("|y| = "):]
        para = para[:para.index("\n")]
        ir = g * r.N_DIR + k
        add(tag, "R4-6", "ray (%d,%d): |y|" % (g, k), after(para, "|y| = "), math.sqrt(float(y @ y)))
        add(tag, "R4-6", "ray (%d,%d): trace of Pi" % (g, k), after(para, "trace of Pi = "), float(np.trace(Pi)),
            digits=1)
        add(tag, "R4-6", "ray (%d,%d): s_1" % (g, k), after(para, "; s_1 = "), c1["s1"][ir])
        add(tag, "R4-6", "ray (%d,%d): s_2" % (g, k), after(para, ", s_2 = "), c1["s2"][ir])
        add(tag, "R4-6", "ray (%d,%d): weight" % (g, k), after(para, "w_g / 1,024 = "), c1["wr"][ir])
        add(tag, "R4-8", "ray (%d,%d): a_1" % (g, k), after(para, " a_1 = "), c1["a1"][ir])
        add(tag, "R4-8", "ray (%d,%d): a_2" % (g, k), after(para, ", a_2 = "), c1["a2"][ir])
        add(tag, "R4-8", "ray (%d,%d): level in form R" % (g, k), after(para, "Level in form R: "), c1["lev_R"][ir])
        add(tag, "R4-8", "ray (%d,%d): level in form V" % (g, k), after(para, "in form V: "), c1["lev_V"][ir])
        ln_t = re.findall(r"\(line (-?\d+),(-?\d+),(-?\d+)\)", para)
        for name, lt in zip(("R", "V"), ln_t):
            ln = lines[int(c1["arg_" + name][ir])]
            add(tag, "R4-8", "ray (%d,%d): line of the level, form %s" % (g, k, name),
                [int(x) for x in lt], [ln["k1"], ln["k2"], ln["n"]], kind="exact")
        add(tag, "R4-9", "ray (%d,%d): excursion A" % (g, k), after(para, "Excursion A = "), c1["E"][ir])
    ms = after(sec, "over the 2,097,152 rays: ", 2)
    add(tag, "R4-6", "weighted mean of s_1 over the cloud", ms[0], c1["mean_s1"], digits=10)
    add(tag, "R4-6", "weighted mean of s_2 over the cloud", ms[1], c1["mean_s2"], digits=10)

    # ---------------- R4-7 ----------------
    i = sec.index("**R4-7.**")
    para = sec[i:sec.index("**R4-8.**")]
    cnt = [int(x) for x in re.findall(r"(\d+) lines, (\d+) of them", para)[0]]
    add(tag, "R4-7", "number of lines; sign-definite among them", cnt,
        [len(lines), sum(1 for ln in lines if ln["cls"] == "sign-definite")], kind="exact")
    tab = table_after(para, "| No. | k_1 | k_2 | n | d | order | class | g_1 | g_2 |")
    add(tag, "R4-7", "lines (k_1, k_2, n, order, class), in order",
        [(int(rw[1]), int(rw[2]), int(rw[3]), int(rw[5]), rw[6]) for rw in tab],
        [(ln["k1"], ln["k2"], ln["n"], ln["order"], ln["cls"]) for ln in lines], kind="exact")
    if len(tab) == len(lines):
        worst = dict(d=0.0, g1=0.0, g2=0.0)
        for rw, ln in zip(tab, lines):
            worst["d"] = max(worst["d"], rel(ln["d"], float(rw[4])))
            worst["g1"] = max(worst["g1"], rel(ln["g1"], float(rw[7])))
            worst["g2"] = max(worst["g2"], rel(ln["g2"], float(rw[8])))
        for key, dg in (("d", 17), ("g1", 10), ("g2", 10)):
            ROWS.append(dict(orbit=tag, step="R4-7", quantity="lines: largest relative difference of %s over the list" % key,
                             text="%d values" % len(tab), mine="%d values" % len(lines), kind="rel",
                             reldiff=worst[key], printed_digits=dg))

    # ---------------- R4-8 ----------------
    i = sec.index("**R4-8.**")
    para = sec[i:sec.index("**R4-9.**")]
    lr = after(para, "0.5, 0.45, 0.55 = ", 3)
    pv = para[para.index("Form V: lambda = "):]
    lv = after(pv, "Form V: lambda = ", 3)
    for nm, tx, key in (("0.5", lr[0], "lambda_R"), ("0.45", lr[1], "lambda_R_045"), ("0.55", lr[2], "lambda_R_055")):
        add(tag, "R4-8", "form R: lambda at the share " + nm, tx, c1[key])
    for nm, tx, key in (("0.5", lv[0], "lambda_V"), ("0.45", lv[1], "lambda_V_045"), ("0.55", lv[2], "lambda_V_055")):
        add(tag, "R4-8", "form V: lambda at the share " + nm, tx, c1[key])
    add(tag, "R4-8", "rho_geo", after(para, "rho_geo = "), c1["rho_geo"])
    add(tag, "R4-8", "rho_res", after(para, "rho_res = "), c1["rho_res"])
    pw = after(para, "positive level: ", 2)
    add(tag, "R4-8", "weight of the rays with a positive level, form R", pw[0], c1["posweight_R"], digits=1)
    add(tag, "R4-8", "weight of the rays with a positive level, form V", pw[1], c1["posweight_V"], digits=1)

    # ---------------- R4-9 ----------------
    i = sec.index("**R4-9.**")
    para = sec[i:sec.index("**R4-10.")]
    add(tag, "R4-9", "turning points", int(after(para, "Turning points: ")), shp["n_turn"], kind="exact")
    sp = int(re.findall(r"shape points: ([\d,]+)", para)[0].replace(",", ""))
    add(tag, "R4-9", "shape points", sp, shp["n_shape"], kind="exact")
    hv = int(after(para, "upper convex hull: "))
    ROWS.append(dict(orbit=tag, step="R4-9", quantity="vertices of the upper convex hull (count; see README, text point on the hull)",
                     text=str(hv), mine=str(int(shp["hull"].shape[0])), kind="info"))
    add(tag, "R4-9", "largest h_1 over all points", after(para, "largest h_1 over all points "), shp["h1max"])
    add(tag, "R4-9", "largest h_2", after(para, ", largest h_2 "), shp["h2max"])
    hh2 = after(para, "hull vertex of largest h_2 is (", 2)
    hh1 = after(para, "that of largest h_1 is (", 2)
    V = shp["hull"]
    add(tag, "R4-9", "hull vertex of largest h_2: h_1", hh2[0], V[-1, 0], digits=10)
    add(tag, "R4-9", "hull vertex of largest h_2: h_2", hh2[1], V[-1, 1], digits=10)
    add(tag, "R4-9", "hull vertex of largest h_1: h_1", hh1[0], V[0, 0], digits=10)
    add(tag, "R4-9", "hull vertex of largest h_1: h_2", hh1[1], V[0, 1], digits=10)
    det = shp["detail"]
    kept = np.flatnonzero(det["keep"])
    p = int(np.searchsorted(kept, 1000))
    assert kept[p] == 1000
    tt = after(para, "At phase 1000: t = (", 3)
    e1 = after(para, "e_1 = (", 3)
    e2 = after(para, "e_2 = (", 3)
    for k in range(3):
        add(tag, "R4-9", "phase 1000: t entry %d" % k, tt[k], det["t"][1000, k], digits=10)
    for k in range(3):
        ROWS.append(dict(orbit=tag, step="R4-9", quantity="phase 1000: e_1 entry %d (absolute difference)" % k,
                         text=repr(e1[k]), mine=repr(float(det["e1"][p, k])), kind="rel",
                         reldiff=abs(det["e1"][p, k] - e1[k]), printed_digits=10))
        ROWS.append(dict(orbit=tag, step="R4-9", quantity="phase 1000: e_2 entry %d (absolute difference)" % k,
                         text=repr(e2[k]), mine=repr(float(det["e2"][p, k])), kind="rel",
                         reldiff=abs(det["e2"][p, k] - e2[k]), printed_digits=10))
    p0 = after(para, "point for k = 0: (", 2)
    p90 = after(para, "for k = 90: (", 2)
    add(tag, "R4-9", "phase 1000: shape point k = 0, h_1", p0[0], det["h"][p, 0, 0])
    add(tag, "R4-9", "phase 1000: shape point k = 0, h_2", p0[1], det["h"][p, 0, 1])
    add(tag, "R4-9", "phase 1000: shape point k = 90, h_1", p90[0], det["h"][p, 90, 0])
    add(tag, "R4-9", "phase 1000: shape point k = 90, h_2", p90[1], det["h"][p, 90, 1])
    ep = after(para, "E_perp at the shares 0.5, 0.45, 0.55 = ", 3)
    add(tag, "R4-9", "E_perp at the share 0.5", ep[0], c1["E_perp"])
    add(tag, "R4-9", "E_perp at the share 0.45", ep[1], c1["E_perp_045"])
    add(tag, "R4-9", "E_perp at the share 0.55", ep[2], c1["E_perp_055"])
    add(tag, "R4-9", "1.41 / E_perp", after(para, "1.41 / E_perp = "), c1["cap"])

    # ---------------- R4-10 ----------------
    i = sec.index("**R4-10.")
    para = sec[i:sec.index("**R4-11.**")]
    add(tag, "R4-10", "P_R", after(para, "P_R = "), c1["P_R"])
    add(tag, "R4-10", "P_V", after(para, "P_V = "), c1["P_V"])
    fl = re.findall(r"form R (yes|no), form V (yes|no)", para)[0]
    add(tag, "R4-10", "flag: the cap is the smaller radius (form R, form V)",
        [1 if x == "yes" else 0 for x in fl], [c1["flag_cap_R"], c1["flag_cap_V"]], kind="exact")

    # ---------------- R4-11 ----------------
    i = sec.index("**R4-11.**")
    para = sec[i:sec.index("**R4-12.**")]
    add(tag, "R4-11", "kappa_1", after(para, "kappa_1 = "), geo["kappa"][0])
    add(tag, "R4-11", "kappa_2", after(para, "kappa_2 = "), geo["kappa"][1])
    add(tag, "R4-11", "kappa_exact", after(para, "kappa_exact = "), geo["kappa_exact"])
    r2, best = r.rho_s2(inp["omega"], inp["sigma"], inp["tau"], geo["kappa_exact"])
    add(tag, "R4-11", "smallest |d / a|", after(para, "Smallest |d / a| = "), best[0])
    kk = [int(x) for x in re.findall(r"for k = \((-?\d+), (-?\d+)\), nearest whole number (-?\d+), mode j = (\d)", para)[0]]
    add(tag, "R4-11", "k, nearest whole number and mode of the smallest |d / a|", kk, list(best[1:5]), kind="exact")
    add(tag, "R4-11", "d of that pair", after(para, "(d = "), best[5])
    add(tag, "R4-11", "a of that pair", after(para, ", a = "), best[6])
    add(tag, "R4-11", "rho_S2", after(para, "rho_S2 = "), r2)

    # ---------------- R4-12 ----------------
    i = sec.index("**R4-12.**")
    para = sec[i:sec.index("**Second cloud (seed 2).**")]
    fr = para[para.index("Form R at the shares"):para.index("Form V:")]
    fv = para[para.index("Form V:"):para.index("Carrier of the level of rho_geo")]
    x = nums(fr[fr.index(": "):])
    add(tag, "R4-12", "form R at the share 0.45", x[0], c1["P_R_045"])
    add(tag, "R4-12", "form R at the share 0.55", x[1], c1["P_R_055"])
    add(tag, "R4-12", "form R: factor", x[2], c1["ratio_R"], digits=10)
    add(tag, "R4-12", "form R: ill-conditioned", 1 if "ill-conditioned: yes" in fr else 0, c1["flag_ill_R"], kind="exact")
    x = nums(fv[fv.index(": "):])
    add(tag, "R4-12", "form V at the share 0.45", x[0], c1["P_V_045"])
    add(tag, "R4-12", "form V at the share 0.55", x[1], c1["P_V_055"])
    add(tag, "R4-12", "form V: factor", x[2], c1["ratio_V"], digits=10)
    add(tag, "R4-12", "form V: ill-conditioned", 1 if "ill-conditioned: yes" in fv else 0, c1["flag_ill_V"], kind="exact")
    cg = para[para.index("Carrier of the level of rho_geo"):para.index("Carrier of the level of rho_res")]
    cr = para[para.index("Carrier of the level of rho_res"):]
    m1 = re.findall(r"= \((-?\d+,-?\d+,-?\d+)\), ([a-z-]+), with ([\d.]+) of the weight", cg)[0]
    add(tag, "R4-12", "carrier of rho_geo: line and class", [m1[0], m1[1]], [c1["carrier_R"], c1["carrier_class_R"]], kind="exact")
    add(tag, "R4-12", "carrier of rho_geo: share of the weight in the band", float(m1[2]), c1["carrier_share_R"], digits=4)
    add(tag, "R4-12", "flag: a sign-definite line carries the level of rho_geo",
        1 if re.search(r'rho_geo": yes', cg) else 0, c1["flag_signdef_carrier"], kind="exact")
    m2 = re.findall(r"\((-?\d+,-?\d+,-?\d+)\), ([a-z-]+), (\d+\.\d{4})", cr)[0]
    add(tag, "R4-12", "carrier of rho_res: line and class", [m2[0], m2[1]], [c1["carrier_V"], c1["carrier_class_V"]], kind="exact")
    add(tag, "R4-12", "carrier of rho_res: share of the weight in the band", float(m2[2]), c1["carrier_share_V"], digits=4)

    # ---------------- second cloud, smaller cloud ----------------
    i = sec.index("**Second cloud (seed 2).**")
    para = sec[i:sec.index("**A smaller cloud")]
    _, _, u2 = r.uniform_numbers(2, [0], [0])
    add(tag, "R4-13", "second cloud: u_0 of ray (0, 0), as doubles", [after(para, "u_0 of ray (0, 0): ")],
        [float(u2[0, 0, 0])], kind="exact")
    c2 = wk["cloud_s2"]
    for key, lab in (("rho_geo", "rho_geo = "), ("rho_res", "rho_res = "), ("E_perp", "E_perp = "),
                     ("P_R", "P_R = "), ("P_V", "P_V = ")):
        add(tag, "R4-13", "second cloud: " + key, after(para, lab), c2[key])
    para = sec[sec.index("**A smaller cloud"):]
    c3 = r.cloud(geo, shp, inp, lines, "text", 1, n_dir=256)
    c3["rho_geo"], c3["rho_res"] = c3["base_R"], c3["base_V"]
    for key, lab in (("rho_geo", "rho_geo = "), ("rho_res", "rho_res = "), ("E_perp", "E_perp = "),
                     ("P_R", "P_R = "), ("P_V", "P_V = ")):
        add(tag, "7 (256 directions)", "first 256 directions: " + key, after(para, lab), c3[key])

    # brute-force check of my own shortcut for the excursion (not a worked number)
    pts = shp["points"]
    rs = np.random.Generator(np.random.PCG64(7)).integers(0, c1["s1"].shape[0], 2000)
    bf = np.array([2.0 * np.max(math.sqrt(c1["s1"][i]) * pts[:, 0] + math.sqrt(c1["s2"][i]) * pts[:, 1]) for i in rs])
    ROWS.append(dict(orbit=tag, step="own check", quantity="excursion by the hull against the largest over all shape points, 2,000 rays",
                     text="brute force", mine="hull", kind="rel",
                     reldiff=float(np.max(np.abs(c1["E"][rs] / bf - 1.0))), printed_digits=17))
    return res


def check_73(sec):
    i = sec.index("step R4-7 gives 33 lines")
    para = sec[i:]
    lst = para[para.index("\n\n") + 2:]
    lst = lst[:lst.index("\n")]
    items = re.findall(r"\((-?\d+), (-?\d+), (-?\d+); (-?[\d.]+)\)", lst)
    lines, on = r.resonance_lines([0.12, 0.37], 3, (2, 1), sigma=[1, 1])
    add("7.3", "R4-7", "K = 3, m = (2, 1): the 33 lines (k_1, k_2, n) in order",
        [(int(a), int(b), int(c)) for a, b, c, _ in items], [(l["k1"], l["k2"], l["n"]) for l in lines], kind="exact")
    add("7.3", "R4-7", "K = 3: d rounded to two decimals",
        [float(x[3]) for x in items], [round(l["d"], 2) for l in lines], kind="exact")
    add("7.3", "R4-7", "K = 3: sign-definite lines with the signs (+1, +1)", 11,
        sum(1 for l in lines if l["cls"] == "sign-definite"), kind="exact")
    add("7.3", "R4-7", "K = 3, signs (+1, +1): the sign-definite lines are those with k_1 k_2 < 0", True,
        all((l["cls"] == "sign-definite") == (l["k1"] * l["k2"] < 0) for l in lines), kind="exact")
    l2, _ = r.resonance_lines([0.12, 0.37], 3, (2, 1), sigma=[1, -1])
    add("7.3", "R4-7", "K = 3: sign-definite lines with the signs (+1, -1)", 11,
        sum(1 for l in l2 if l["cls"] == "sign-definite"), kind="exact")
    add("7.3", "R4-7", "K = 3, signs (+1, -1): the sign-definite lines are those with k_1 k_2 > 0", True,
        all((l["cls"] == "sign-definite") == (l["k1"] * l["k2"] > 0) for l in l2), kind="exact")
    tail = para[para.index("the list also has 33 lines and begins "):]
    tail = tail[:tail.index("\n")]
    it1 = re.findall(r"\((-?\d+), (-?\d+), (-?\d+); (-?[\d.]+)\)", tail)
    l1, _ = r.resonance_lines([0.12, 0.37], 1, (0, 0), sigma=[1, 1])
    add("7.3", "R4-7", "K = 1: number of lines", 33, len(l1), kind="exact")
    add("7.3", "R4-7", "K = 1: the first 8 lines (k_1, k_2, n; d to two decimals)",
        [(int(a), int(b), int(c), float(d)) for a, b, c, d in it1],
        [(l["k1"], l["k2"], l["n"], round(l["d"], 2)) for l in l1[:len(it1)]], kind="exact")


def check_r46(text):
    i = text.index("Check values (seed 1, g = 0, k = 0): ")
    para = text[i:i + 300]
    _, _, u = r.uniform_numbers(1, [0], [0])
    n = r.normal_numbers(u)
    add("R4-6 check values", "R4-6", "u_0, as doubles", [after(para, "u_0 = ")], [float(u[0, 0, 0])], kind="exact")
    add("R4-6 check values", "R4-6", "u_1, as doubles", [after(para, "u_1 = ")], [float(u[0, 0, 1])], kind="exact")
    add("R4-6 check values", "R4-6", "n_0", after(para, "n_0 = "), n[0, 0, 0], digits=9)
    add("R4-6 check values", "R4-6", "n_1", after(para, "n_1 = "), n[0, 0, 1], digits=7)
    # the claim "exact in double precision": count, on one phase, the numbers
    # for which floor(z / 2^11) + 1/2 is not a double
    _, z, _ = r.uniform_numbers(1, [0], np.arange(r.N_DIR))
    big = int(np.sum((z >> np.uint64(11)) >= np.uint64(1 << 52)))
    ROWS.append(dict(orbit="R4-6 check values", step="R4-6",
                     quantity="phase 0, seed 1: numbers with floor(z / 2^11) >= 2^52, where floor + 1/2 is not a double (of 12,288)",
                     text="amended text [A1.11]: the sum is rounded to the nearest double", mine=str(big), kind="info"))


def main():
    text_path, prep_path, out_json, out_txt = sys.argv[1:5]
    text = open(text_path).read()
    s71 = text[text.index("### 7.1"):text.index("### 7.2")]
    s72 = text[text.index("### 7.2"):text.index("### 7.3")]
    s73 = text[text.index("### 7.3"):text.index("## 8.")]
    rows = {}
    for ln in open(prep_path):
        o = json.loads(ln)
        if o["id"] in ("devL#047", "devH#008"):
            rows[o["id"]] = o
    check_r46(text)
    check_orbit("A (devL#047)", s71, rows["devL#047"])
    check_orbit("B (devH#008)", s72, rows["devH#008"])
    check_73(s73)
    n_exact = sum(1 for x in ROWS if x["kind"] == "exact")
    n_exact_ok = sum(1 for x in ROWS if x["kind"] == "exact" and x["equal"])
    rels = [x for x in ROWS if x["kind"] == "rel"]
    full = [x for x in rels if x["printed_digits"] >= 17]
    short = [x for x in rels if x["printed_digits"] < 17]
    short_num = [x for x in short if "equal_as_printed" in x]
    summary = dict(code=r.VERSION, comparisons=len(ROWS), exact=n_exact, exact_equal=n_exact_ok,
                   relative=len(rels),
                   largest_reldiff_17_digit_numbers=max(x["reldiff"] for x in full),
                   largest_reldiff_17_digit_quantity=max(full, key=lambda x: x["reldiff"])["orbit"] + ": " +
                   max(full, key=lambda x: x["reldiff"])["quantity"],
                   short_numbers=len(short_num),
                   short_numbers_equal_as_printed=sum(1 for x in short_num if x["equal_as_printed"]),
                   short_numbers_not_equal_as_printed=[x["orbit"] + ": " + x["quantity"] for x in short_num
                                                       if not x["equal_as_printed"]],
                   vector_comparisons=len(short) - len(short_num),
                   largest_reldiff_17_digit_by_orbit={
                       o: max(x["reldiff"] for x in full if x["orbit"] == o) for o in sorted(set(x["orbit"] for x in full))},
                   largest_reldiff_short_numbers=max(x["reldiff"] for x in short),
                   largest_reldiff_short_quantity=max(short, key=lambda x: x["reldiff"])["orbit"] + ": " +
                   max(short, key=lambda x: x["reldiff"])["quantity"])
    json.dump(dict(summary=summary, rows=ROWS), open(out_json, "w"), indent=1)
    with open(out_txt, "w") as fo:
        fo.write("Second code against the worked numbers of section 7 of RULE_TEXT_ROUND4.md\n")
        fo.write("orbit | step | quantity | text | second code | relative difference or equal\n")
        for x in ROWS:
            if x["kind"] == "exact":
                tx = x["text"] if len(x["text"]) < 60 else x["text"][:57] + "..."
                mi = x["mine"] if len(x["mine"]) < 60 else x["mine"][:57] + "..."
                last = "equal" if x["equal"] else "NOT EQUAL"
            elif x["kind"] == "info":
                tx, mi, last = x["text"], x["mine"], "(not a comparison of a number)"
            else:
                tx, mi, last = x["text"], x["mine"], "%.3g" % x["reldiff"]
            fo.write("%s | %s | %s | %s | %s | %s\n" % (x["orbit"], x["step"], x["quantity"], tx, mi, last))
        fo.write("\n" + json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))
    bad = [x for x in ROWS if x["kind"] == "exact" and not x["equal"]]
    for x in bad:
        print("NOT EQUAL:", x["orbit"], x["quantity"], x["text"][:200], x["mine"][:200])
    for x in sorted(rels, key=lambda x: -x["reldiff"])[:25]:
        print("%.3g" % x["reldiff"], x["orbit"], "|", x["quantity"], "|", x["text"], x["mine"], x["printed_digits"])


if __name__ == "__main__":
    main()
