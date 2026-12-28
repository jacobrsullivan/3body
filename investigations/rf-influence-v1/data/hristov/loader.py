"""Loader for the Sofia three-body databases (I. Hristov, R. Hristova and co-authors),
https://db2.fmi.uni-sofia.bg/ .  See PROVENANCE.md in this folder for what every file is.

Reads ONLY from data/raw/hristov/ (never the network).  Units: G = 1, all masses 1, planar.

    from loader import load, load_all, SUBSETS
    recs = load("stab971")          # list of dict records
    recs = load_all()               # every primary subset except the 421,562-row one

Record keys (the campaign-wide schema):
    id                 unique and stable: "hristov-<subset>-<row, 1-based, zero padded>"
    source             "hristov"
    subset, subsite    loader subset name (e.g. "stab971") and sub-site folder (e.g. "3bodystab971")
    dim                2
    masses             [1.0, 1.0, 1.0]
    q0, v0             3 x 2 nested lists of floats; centre of mass at the origin and at rest
    period             full period T as given by the source (float)
    relative_rotation  0.0 (every orbit here closes in the inertial frame; angular momentum 0)
    ic_strings         the ORIGINAL decimal strings of the row, plus "parametrisation"
    given              everything else the source provides (strings kept at full precision)
    derived            convenience values computed HERE from the given strings (not source data):
                       energy, tstar_key (T* rounded to 40 significant digits: equal keys in two
                       subsets = same orbit), ic_key (vx|vy rounded to 25 digits: equal keys =
                       same starting state), same_tstar_ids (other rows of the same file with
                       exactly the same T* = the other starting state of the same solution),
                       stability_class / linearly_stable / max_abs_multiplier (from the given
                       multipliers, when the source gives them)

Two parametrisations occur (PROVENANCE.md, section "Parametrisation"):

  "euler_half_twist"  bodies on a line, parameters (vx, vy):
        q = (-1,0), (1,0), (0,0);  v = (vx,vy), (vx,vy), (-2vx,-2vy)
        (record body index 0, 1, 2; the body at the origin is index 2)
  "free_fall"         bodies at rest, parameters (x, y) = position of the free vertex P:
        subset free24582 / free_selfdual236 : body 0 at P, body 1 at (-1/2,0), body 2 at (1/2,0)
        subset sym4860_free                 : body 0 at (-1/2,0), body 1 at (1/2,0), body 2 at P
        then every position is shifted by -(P/3) so that the centre of mass is at the origin.

`highprec_state(record, dps)` rebuilds q0, v0, T with mpmath at any precision from ic_strings.
"""
from __future__ import annotations

import html as _html
import os
import re
from decimal import Decimal, getcontext, localcontext

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.normpath(os.path.join(HERE, "..", "raw", "hristov"))
SOURCE = "hristov"

getcontext().prec = 80

# --------------------------------------------------------------------------------------
# Body-label conventions of the syzygy sequences (symbol = label of the body that lies
# between the other two at a collinear configuration).  Each map sends the SOURCE symbol to
# the record body index (row of q0).  All four maps were fixed by integrating orbits and
# comparing with the published sequences (crosscheck.py, section "syzygy").
# --------------------------------------------------------------------------------------
SYZYGY_SYMBOL_TO_BODY_INDEX = {
    # Euler files: symbol 2 is the middle body (record index 2); symbol 1 is the body that
    # starts at x = -1 (index 0); symbol 3 the body that starts at x = +1 (index 1).
    "stab971": {"1": 0, "2": 2, "3": 1},
    "euler12431": {"1": 0, "2": 2, "3": 1},
    # free-fall files: symbols are the paper's own body numbers = record index + 1.
    "sym4860_free": {"1": 0, "2": 1, "3": 2},
    "free24582": {"1": 0, "2": 1, "3": 2},
}

_NUM = r"[+-]?\d*\.?\d+(?:[eE][+-]?\d+)?|[+-]?\d+\.(?:[eE][+-]?\d+)?"


def _p(*parts):
    return os.path.join(RAW, *parts)


def _lines(*parts):
    path = _p(*parts)
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"{path} is missing. Run data/hristov/download.sh (and extract_pdf_text.sh) first."
        )
    with open(path, "r", encoding="ascii", errors="replace") as fh:
        for line in fh:
            yield line.rstrip("\r\n")


def _rows(*parts, ncol=None):
    """Whitespace separated rows; a leading 'N)' counter is dropped."""
    out = []
    for line in _lines(*parts):
        toks = line.split()
        if not toks:
            continue
        if toks[0].endswith(")") and toks[0][:-1].isdigit():
            toks = toks[1:]
        if ncol is not None and len(toks) != ncol:
            raise ValueError(f"{parts}: expected {ncol} columns, got {len(toks)}: {line[:80]!r}")
        out.append(toks)
    return out


_CPLX = re.compile(r"^(\S+)\s+([+-])\s+(\S+)i$")


def _parse_eig_token(line):
    """'a  +  bi' -> [a, b];  'a  -  bi' -> [a, '-b'];  'a' -> [a, '0']  (strings)."""
    m = _CPLX.match(line.strip())
    if m:
        re_s, sign, im_s = m.groups()
        if sign == "-":
            im_s = im_s[1:] if im_s.startswith("-") else "-" + im_s
        return [re_s, im_s]
    return [line.strip(), "0"]


def _eig_blocks(*parts):
    """Parse the 'i.c. N' blocks of the eigenvalue files.

    Returns {N: {"eigenvalues": [[re, im] x4], "abs": [str x4] or None, "angles": [str x2] or None}}.
    Layouts met: (a) 4 eigenvalue lines; (b) 4 eigenvalue lines, blank, 4 absolute values;
    (c) 'eigenvalues:' 4 lines, 'stability angles:' 2 lines.
    """
    out = {}
    cur = None
    section = "eig"
    for line in _lines(*parts):
        s = line.strip()
        if not s:
            if cur is not None and section == "eig" and len(cur["eigenvalues"]) == 4:
                section = "abs"
            continue
        if s.startswith("i.c."):
            n = int(re.search(r"\d+", s).group())
            cur = {"eigenvalues": [], "abs": [], "angles": []}
            out[n] = cur
            section = "eig"
            continue
        if s.startswith("eigenvalues"):
            section = "eig"
            continue
        if s.startswith("stability angles"):
            section = "angles"
            continue
        if section == "eig" and len(cur["eigenvalues"]) < 4:
            cur["eigenvalues"].append(_parse_eig_token(s))
        elif section == "angles":
            cur["angles"].append(s)
        else:
            cur["abs"].append(s)
    for n, b in out.items():
        if len(b["eigenvalues"]) != 4:
            raise ValueError(f"{parts}: i.c. {n} has {len(b['eigenvalues'])} eigenvalues")
        b["abs"] = b["abs"] or None
        b["angles"] = b["angles"] or None
    return out


def _html_rows(*parts):
    """Rows of the first HTML table of an index page as lists of cell texts."""
    text = "\n".join(_lines(*parts))
    rows = []
    for tr in re.findall(r"<tr>(.*?)</tr>", text, flags=re.S | re.I):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S | re.I)
        if not cells:
            continue
        rows.append([_html.unescape(re.sub(r"<[^>]+>", " ", c)).strip() for c in cells])
    return rows, text


def _angle_table(name):
    """Rows 'N[(m)][ o|O]  a  b' of a pdftotext'ed table -> list of (N, m, mark, a, b) strings.

    Returns None if the text file is missing (extract_pdf_text.sh not run)."""
    path = _p("_derived", name)
    if not os.path.exists(path):
        return None
    rows = []
    pat = re.compile(r"^(\d+)(?:\((\d+)\))?\s*([oO])?\s+(%s)\s+(%s)\s*$" % (_NUM, _NUM))
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = pat.match(line.strip())
            if m:
                rows.append(m.groups())
    return rows


def _old_marks(name):
    """'N[ o|O]  vx vy T T* k ...' rows of a pdftotext'ed table_all -> {N: mark or ''}."""
    path = _p("_derived", name)
    if not os.path.exists(path):
        return None
    out = {}
    pat = re.compile(r"^(\d+)\s*([oO])?\s+(%s)\s+(%s)\s+(%s)\s+(%s)\s+(\d+)\b(.*)$" % ((_NUM,) * 4))
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = pat.match(line.strip())
            if m:
                out[int(m.group(1))] = {
                    "mark": m.group(2) or "",
                    "k": int(m.group(7)),
                    "flags": m.group(8).split(),
                }
    return out


# --------------------------------------------------------------------------------------
# derived quantities
# --------------------------------------------------------------------------------------
def _key25(s):
    """A number string rounded to 25 significant digits (used to match equal starting states)."""
    d = Decimal(s)
    return format(d.normalize(), ".24e") if d != 0 else "0"


def _key40(s):
    """A number string rounded to 40 significant digits (used to match equal T* across files).

    40 and not fewer: the databases contain distinct orbits (a linearly stable one and its
    hyperbolic-elliptic twin) whose T* agree to 22-30 digits.  See PROVENANCE.md, "Overlap".
    """
    d = Decimal(s)
    return format(d.normalize(), ".39e") if d != 0 else "0"


def classify_multipliers(eigs, tol=Decimal("1e-15")):
    """Classify four characteristic multipliers given as [[re, im] strings].

    Returns (class name, linearly_stable bool, max |lambda| float).
    'elliptic-elliptic' (all four non-real and on the unit circle) is the only stable class.
    """
    n_circle = n_real = n_other = 0
    max_abs2 = Decimal(0)
    for re_s, im_s in eigs:
        a, b = Decimal(re_s), Decimal(im_s)
        abs2 = a * a + b * b
        max_abs2 = max(max_abs2, abs2)
        if b == 0:
            n_real += 1
        elif abs(abs2 - 1) < tol:
            n_circle += 1
        else:
            n_other += 1
    if n_circle == 4:
        cls = "elliptic-elliptic"
    elif n_circle == 2 and n_real == 2:
        cls = "hyperbolic-elliptic"
    elif n_real == 4:
        cls = "hyperbolic-hyperbolic"
    elif n_other == 4:
        cls = "loxodromic"
    else:
        cls = "mixed"
    return cls, cls == "elliptic-elliptic", float(max_abs2.sqrt())


def _energy_euler(vx, vy):
    return -2.5 + 3.0 * (vx * vx + vy * vy)


def _energy_free(x, y):
    return -1.0 - 1.0 / ((x + 0.5) ** 2 + y * y) ** 0.5 - 1.0 / ((x - 0.5) ** 2 + y * y) ** 0.5


def _rec(subset, row, width, q0, v0, toks, param, file, energy):
    a, b, Ts, Tss = toks
    names = ("vx", "vy") if param == "euler_half_twist" else ("x", "y")
    return {
        "id": f"{SOURCE}-{subset}-{row:0{width}d}",
        "source": SOURCE,
        "subset": subset,
        "subsite": file.split("/")[0],
        "dim": 2,
        "masses": [1.0, 1.0, 1.0],
        "q0": q0,
        "v0": v0,
        "period": float(Ts),
        "relative_rotation": 0.0,
        "ic_strings": {"parametrisation": param, names[0]: a, names[1]: b, "T": Ts, "T_star": Tss},
        "given": {"file": file, "row": row, "T_star": float(Tss)},
        "derived": {"energy": energy, "tstar_key": _key40(Tss)},
    }


def _euler(subset, row, width, toks, file):
    vx, vy = float(toks[0]), float(toks[1])
    q0 = [[-1.0, 0.0], [1.0, 0.0], [0.0, 0.0]]
    v0 = [[vx, vy], [vx, vy], [-2.0 * vx, -2.0 * vy]]
    r = _rec(subset, row, width, q0, v0, toks, "euler_half_twist", file, _energy_euler(vx, vy))
    r["derived"]["ic_key"] = _key25(toks[0]) + "|" + _key25(toks[1])
    return r


def _free(subset, row, width, toks, file, free_vertex_index):
    x, y = float(toks[0]), float(toks[1])
    cx, cy = x / 3.0, y / 3.0
    fixed = [[-0.5 - cx, -cy], [0.5 - cx, -cy]]
    p = [x - cx, y - cy]
    q0 = [p] + fixed if free_vertex_index == 0 else fixed + [p]
    v0 = [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0]]
    r = _rec(subset, row, width, q0, v0, toks, "free_fall", file, _energy_free(x, y))
    r["ic_strings"]["free_vertex_body_index"] = str(free_vertex_index)
    return r


def _add_eigs(rec, block, tol, digits):
    g, d = rec["given"], rec["derived"]
    g["eigenvalues"] = block["eigenvalues"]
    g["eigenvalues_digits"] = digits
    if block.get("abs"):
        g["eigenvalue_abs"] = block["abs"]
    cls, stable, mx = classify_multipliers(block["eigenvalues"], tol)
    d["stability_class"] = cls
    d["linearly_stable"] = stable
    d["max_abs_multiplier"] = mx


def _partners(recs):
    """Rows of one file whose T* strings are the SAME NUMBER (all printed digits) are the two
    starting states of one solution (the sources state this; type II symmetry / dual i.c.)."""
    by = {}
    for r in recs:
        by.setdefault(Decimal(r["ic_strings"]["T_star"]), []).append(r["id"])
    for r in recs:
        ids = by[Decimal(r["ic_strings"]["T_star"])]
        r["derived"]["same_tstar_ids"] = [i for i in ids if i != r["id"]]
    return recs


# --------------------------------------------------------------------------------------
# subsets
# --------------------------------------------------------------------------------------
def _load_stab971():
    sub, d = "stab971", "3bodystab971"
    rows = _rows(d, "ics_971_100.txt", ncol=4)
    eig = _eig_blocks(d, "res_eig_angles.txt")
    syz = _rows(d, "syzygies971.txt", ncol=2)
    region = {}
    for fname, label in (
        ("Shubart_S_num.txt", "Schubart-S"),
        ("Intermediate_Moth_num.txt", "Intermediate-Moth"),
        ("Eight_num.txt", "Figure-8"),
        ("Broucke_num.txt", "Broucke"),
    ):
        for k, t in enumerate(_rows(d, fname, ncol=4), 1):
            region[(t[0], t[1])] = (label, k, fname)
    recs = []
    for i, t in enumerate(rows, 1):
        r = _euler(sub, i, 4, t, f"{d}/ics_971_100.txt")
        g = r["given"]
        _add_eigs(r, eig[i], Decimal("1e-30"), 40)
        g["stability_angles"] = eig[i]["angles"]  # omega_j, lambda = exp(+-2 pi i omega_j)
        g["stability_angles_unit"] = "turns (lambda = exp(2*pi*i*omega))"
        g["linearly_stable"] = True
        g["linearly_stable_origin"] = "the whole file is the list of 971 linearly stable i.c.s"
        g["syzygy_sequence"] = syz[i - 1][0]
        g["syzygy_length"] = int(syz[i - 1][1])
        g["syzygy_symbol_to_body_index"] = SYZYGY_SYMBOL_TO_BODY_INDEX["stab971"]
        g["syzygy_note"] = "full period; t=0 syzygy counted once (not repeated at t=T)"
        lab = region.get((t[0], t[1]))
        g["stability_region"] = lab[0] if lab else None
        g["stability_region_row"] = lab[1] if lab else None
        g["stability_region_file"] = f"{d}/{lab[2]}" if lab else None
        recs.append(r)
    return _partners(recs)


def _sym4860_common(i, r, eig, expo, syz, d):
    g = r["given"]
    _add_eigs(r, eig[i], Decimal("1e-22"), 30)
    g["max_abs_eigenvalue"] = expo[i - 1][0]
    g["ln_max_abs_eigenvalue"] = expo[i - 1][1]  # the source calls this the max Lyapunov exponent
    g["linearly_stable"] = False
    g["linearly_stable_origin"] = "paper: 'All of them are unstable' (4860 orbits)"
    g["syzygy_sequence"] = syz[i - 1][0]
    g["syzygy_half_length"] = int(syz[i - 1][1])
    g["syzygy_unswapped_body"] = int(syz[i - 1][2])
    g["syzygy_note"] = (
        "computed by the source for the FREE-FALL starting state with the free-fall body "
        "numbers (1 at (-1/2,0), 2 at (1/2,0), 3 at P); full period, n = 2 * half_length symbols"
    )
    g["syzygy_symbol_to_body_index_free_fall"] = SYZYGY_SYMBOL_TO_BODY_INDEX["sym4860_free"]
    g["central_symmetry"] = True


def _load_sym4860(kind):
    d = "3bodysym4860"
    eig = _eig_blocks(d, "res_eigen.txt")
    expo = _rows(d, "res_exponents.txt", ncol=2)
    syz = _rows(d, "syzygies.txt", ncol=3)
    if kind == "euler":
        sub, fname = "sym4860_euler", "euler_100_4860.txt"
    else:
        sub, fname = "sym4860_free", "free_100_4860.txt"
    recs = []
    for i, t in enumerate(_rows(d, fname, ncol=4), 1):
        if kind == "euler":
            r = _euler(sub, i, 4, t, f"{d}/{fname}")
            r["given"]["twin_id"] = f"{SOURCE}-sym4860_free-{i:04d}"
        else:
            r = _free(sub, i, 4, t, f"{d}/{fname}", free_vertex_index=2)
            r["given"]["twin_id"] = f"{SOURCE}-sym4860_euler-{i:04d}"
        r["given"]["twin_note"] = "same orbit, same row, other parametrisation (differs by scale, time shift T/4, isometry and body labels)"
        _sym4860_common(i, r, eig, expo, syz, d)
        recs.append(r)
    return _partners(recs)


def _load_euler12431():
    sub, d = "euler12431", "3bodyeuler"
    rows = _rows(d, "100_12431.txt", ncol=4)
    eig = _eig_blocks(d, "eigenvalues_12431.txt")
    syz = _rows(d, "syz_12431.txt", ncol=2)
    free35 = {(t[0], t[1]): k for k, t in enumerate(_rows(d, "100_free.txt", ncol=4), 1)}
    stab8 = {(t[0], t[1]): k for k, t in enumerate(_rows(d, "100_stable.txt", ncol=4), 1)}
    recs = []
    for i, t in enumerate(rows, 1):
        r = _euler(sub, i, 5, t, f"{d}/100_12431.txt")
        g = r["given"]
        _add_eigs(r, eig[i], Decimal("1e-15"), 20)
        g["syzygy_sequence"] = syz[i - 1][0]
        g["syzygy_length"] = int(syz[i - 1][1])
        g["syzygy_symbol_to_body_index"] = SYZYGY_SYMBOL_TO_BODY_INDEX["euler12431"]
        g["syzygy_note"] = "full period; both the t=0 and the t=T syzygy are written, length counts one of them"
        k = stab8.get((t[0], t[1]))
        g["in_100_stable"] = k is not None
        g["row_in_100_stable"] = k
        g["linearly_stable"] = k is not None
        g["linearly_stable_origin"] = "membership in 3bodyeuler/100_stable.txt (the 8 stable i.c.s)"
        k = free35.get((t[0], t[1]))
        g["in_100_free"] = k is not None
        g["row_in_100_free"] = k
        recs.append(r)
    return _partners(recs)


def _load_plain_euler(sub, d, fname, width):
    return _partners(
        [_euler(sub, i, width, t[:4], f"{d}/{fname}") for i, t in enumerate(_rows(d, fname), 1)]
    )


def _load_free24582():
    sub, d = "free24582", "3bodyfree"
    rows = _rows(d, "sol_80.txt", ncol=4)
    eig = _eig_blocks(d, "res_eigen.txt")
    expo = _rows(d, "res_exponents.txt", ncol=2)
    sd = {(t[0], t[1]): k for k, t in enumerate(_rows(d, "sd_80.txt", ncol=4), 1)}
    table, _ = _html_rows(d, "index.html")
    sdinfo = {}
    for c in table:
        if len(c) >= 6 and c[0].isdigit():
            sdinfo[int(c[0])] = (c[3], int(c[4]), c[5])
    recs = []
    for i, t in enumerate(rows, 1):
        r = _free(sub, i, 5, t, f"{d}/sol_80.txt", free_vertex_index=0)
        g = r["given"]
        _add_eigs(r, eig[i], Decimal("1e-22"), 30)
        g["max_abs_eigenvalue"] = expo[i - 1][0]
        g["ln_max_abs_eigenvalue"] = expo[i - 1][1]
        g["linearly_stable"] = False
        g["linearly_stable_origin"] = "J. Phys. Conf. Ser. 2910 012030: all 24,582 i.c.s unstable"
        k = sd.get((t[0], t[1]))
        g["self_dual"] = k is not None
        g["self_dual_row"] = k
        if k is not None and k in sdinfo:
            g["half_symbolic_sequence"] = sdinfo[k][0]
            g["half_length"] = sdinfo[k][1]
            g["permutation"] = sdinfo[k][2]
            g["syzygy_symbol_to_body_index"] = SYZYGY_SYMBOL_TO_BODY_INDEX["free24582"]
        recs.append(r)
    return _partners(recs)


def _load_fig8sat821():
    sub, d = "fig8sat821", "3body821"
    rows = _rows(d, "datafiles", "all_150_digits.txt", ncol=4)
    table, _ = _html_rows(d, "index.html")
    info = {}
    for c in table:
        if len(c) >= 6 and c[0].isdigit():
            info[int(c[0])] = c
    ang = {int(m[0]): m for m in (_angle_table("3body821_table_ls.txt") or [])}
    pairs = _angle_table("3body821_table_2n.txt") or []
    pair_of = {}
    for a, b in zip(pairs[0::2], pairs[1::2]):
        for me, other, kind in ((a, b, "stable member"), (b, a, "hyperbolic-elliptic member")):
            ns = [int(me[0])] + ([int(me[0][:-1] + me[1])] if me[1] else [])
            for n in ns:
                pair_of[n] = {
                    "role": kind,
                    "partner_label": other[0] + (f"({other[1]})" if other[1] else ""),
                    "nu1": me[3],
                    "second_value": me[4],
                    "second_value_kind": "stability angle nu2" if kind == "stable member" else "hyperbolic eigenvalue lambda > 1",
                }
    old = _old_marks("3body821_table_all.txt") or {}
    recs = []
    for i, t in enumerate(rows, 1):
        r = _euler(sub, i, 4, t, f"{d}/datafiles/all_150_digits.txt")
        g = r["given"]
        c = info[i]
        g["topological_power"] = int(c[3])
        g["free_group_word"] = "(abAB)^%d" % int(c[3])
        g["linearly_stable"] = c[4].strip().lower() == "yes"
        g["linearly_stable_origin"] = "column isStable of 3body821/index.html"
        g["is_choreography"] = c[5].strip().lower() == "yes"
        g["old_solution"] = "(old)" in c[1]
        if i in old:
            g["table_all_flags"] = old[i]
        if i in ang:
            g["stability_angles"] = [ang[i][3], ang[i][4]]
            g["stability_angles_unit"] = "turns (lambda = exp(2*pi*i*nu))"
            g["stability_angles_origin"] = "3body821/pdffiles/table_ls.pdf via pdftotext"
        if i in pair_of:
            g["special_pair"] = pair_of[i]
        recs.append(r)
    return _partners(recs)


def _load_chor164(kind):
    d = "3bodychor164"
    if kind == "nontriv":
        sub, fname, wname, ename = "chor164_nontriv", "nontriv_180.txt", "words_nontriv.txt", "eig_nt.txt"
    else:
        sub, fname, wname, ename = "chor164_triv259", "triv_180.txt", "words_triv.txt", "eig_t.txt"
    rows = _rows(d, fname, ncol=4)
    words = _rows(d, wname, ncol=2)
    eig = _eig_blocks(d, ename)
    stable = None
    if kind == "triv":
        _, text = _html_rows(d, "index.html")
        m = re.search(r"initial conditions:\s*([\d,\s]+)", text)
        stable = {int(x) for x in m.group(1).replace(",", " ").split()}
    recs = []
    for i, t in enumerate(rows, 1):
        r = _euler(sub, i, 4, t, f"{d}/{fname}")
        g = r["given"]
        _add_eigs(r, eig[i], Decimal("1e-18"), 25)
        g["free_group_word"] = words[i - 1][0]
        g["free_group_word_length"] = int(words[i - 1][1])
        g["is_choreography"] = True
        g["choreography_kind"] = "nontrivial" if kind == "nontriv" else "trivial (satellite of the figure-eight)"
        if stable is not None:
            g["linearly_stable"] = i in stable
            g["linearly_stable_origin"] = "footnote ** of 3bodychor164/index.html (list of 13 i.c.s)"
        recs.append(r)
    return _partners(recs)


def _load_chor462():
    sub, d = "chor462", "3bodychor462"
    rows = _rows(d, "datafiles", "digits180.txt", ncol=4)
    table, _ = _html_rows(d, "index.html")
    info = {int(c[0]): c for c in table if len(c) >= 5 and c[0].isdigit()}
    ang = {int(m[0]): m for m in (_angle_table("3bodychor462_table_eig.txt") or [])}
    old = _old_marks("3bodychor462_table_all.txt") or {}
    pairs = _angle_table("3bodychor462_table_pairs.txt") or []
    pair_of = {}
    for a, b in zip(pairs[0::2], pairs[1::2]):
        for me, other, kind in ((a, b, "stable member"), (b, a, "hyperbolic-elliptic member")):
            ns = [int(me[0])] + ([int(me[0][:-1] + me[1])] if me[1] else [])
            for n in ns:
                pair_of[n] = {
                    "role": kind,
                    "partner_label": other[0] + (f"({other[1]})" if other[1] else ""),
                    "nu1": me[3],
                    "second_value": me[4],
                    "second_value_kind": "stability angle nu2" if kind == "stable member" else "hyperbolic eigenvalue lambda > 1",
                }
    recs = []
    for i, t in enumerate(rows, 1):
        r = _euler(sub, i, 3, t, f"{d}/datafiles/digits180.txt")
        g = r["given"]
        c = info[i]
        g["topological_power"] = int(c[3])
        g["free_group_word"] = "(abAB)^%d" % int(c[3])
        g["linearly_stable"] = c[4].strip().lower() == "yes"
        g["linearly_stable_origin"] = "column isStable of 3bodychor462/index.html"
        g["is_choreography"] = True
        g["choreography_kind"] = "trivial (satellite of the figure-eight)"
        if i in old:
            g["table_all_flags"] = old[i]
        if i in ang:
            g["stability_angles"] = [ang[i][3], ang[i][4]]
            g["stability_angles_unit"] = "turns (lambda = exp(2*pi*i*nu))"
            g["stability_angles_origin"] = "3bodychor462/pdffiles/table_eig.pdf via pdftotext"
        if i in pair_of:
            g["special_pair"] = pair_of[i]
        recs.append(r)
    return _partners(recs)


def _load_new123():
    sub, d = "new123", "3body123"
    rows = _rows(d, "datafiles", "all_150_digits_123.txt", ncol=4)
    table, _ = _html_rows(d, "index.html")
    info = {int(c[0]): c for c in table if len(c) >= 6 and c[0].isdigit()}
    recs = []
    for i, t in enumerate(rows, 1):
        r = _euler(sub, i, 3, t, f"{d}/datafiles/all_150_digits_123.txt")
        g = r["given"]
        c = info[i]
        g["family_number"] = int(c[1])
        g["free_group_word"] = c[4]
        g["free_group_word_length"] = int(c[5])
        g["stability_note"] = "no eigenvalues published; paper: non-rigorous tests suggest all unstable"
        recs.append(r)
    return _partners(recs)


def _view(base, pred):
    return lambda: [r for r in SUBSETS[base]["loader"]() if pred(r)]


SUBSETS = {
    # name: loader, number of records, parametrisation, large?, view of another subset?
    "stab971": {"loader": _load_stab971, "n": 971, "param": "euler_half_twist"},
    "sym4860_euler": {"loader": lambda: _load_sym4860("euler"), "n": 4860, "param": "euler_half_twist"},
    "sym4860_free": {"loader": lambda: _load_sym4860("free"), "n": 4860, "param": "free_fall"},
    "euler12431": {"loader": _load_euler12431, "n": 12431, "param": "euler_half_twist"},
    "euler_add332": {
        "loader": lambda: _load_plain_euler("euler_add332", "3bodyeuler", "add_332_100.txt", 3),
        "n": 332, "param": "euler_half_twist",
    },
    "free24582": {"loader": _load_free24582, "n": 24582, "param": "free_fall"},
    "fig8sat821": {"loader": _load_fig8sat821, "n": 821, "param": "euler_half_twist"},
    "chor164_nontriv": {"loader": lambda: _load_chor164("nontriv"), "n": 164, "param": "euler_half_twist"},
    "chor164_triv259": {"loader": lambda: _load_chor164("triv"), "n": 259, "param": "euler_half_twist"},
    "chor462": {"loader": _load_chor462, "n": 462, "param": "euler_half_twist"},
    "new123": {"loader": _load_new123, "n": 123, "param": "euler_half_twist"},
    # large: 421,562 rows with 60 digits, no stability information
    "euler421562": {
        "loader": lambda: _load_plain_euler("euler421562", "3bodyeuler", "60digits.txt", 6),
        "n": 421562, "param": "euler_half_twist", "large": True,
    },
    # views (same ids as the parent subset; never part of load_all)
    "euler_stable8": {"loader": None, "n": 8, "param": "euler_half_twist", "view_of": "euler12431"},
    "euler_free35": {"loader": None, "n": 35, "param": "euler_half_twist", "view_of": "euler12431"},
    "free_selfdual236": {"loader": None, "n": 236, "param": "free_fall", "view_of": "free24582"},
}
SUBSETS["euler_stable8"]["loader"] = _view("euler12431", lambda r: r["given"]["in_100_stable"])
SUBSETS["euler_free35"]["loader"] = _view("euler12431", lambda r: r["given"]["in_100_free"])
SUBSETS["free_selfdual236"]["loader"] = _view("free24582", lambda r: r["given"]["self_dual"])

PRIMARY_SUBSETS = [k for k, v in SUBSETS.items() if not v.get("view_of") and not v.get("large")]


def load(subset=None):
    """Records of one subset (see SUBSETS); load() with no argument is load_all()."""
    if subset is None:
        return load_all()
    if subset not in SUBSETS:
        raise KeyError(f"unknown subset {subset!r}; choose from {sorted(SUBSETS)}")
    recs = SUBSETS[subset]["loader"]()
    n = SUBSETS[subset]["n"]
    if len(recs) != n:
        raise ValueError(f"{subset}: expected {n} records, parsed {len(recs)}")
    return recs


def load_all(include_large=False):
    """All primary subsets (no views).  The 421,562-row subset only if include_large=True."""
    out = []
    for name in PRIMARY_SUBSETS + (["euler421562"] if include_large else []):
        out.extend(load(name))
    return out


def highprec_state(record, dps=60):
    """(q0, v0, T) rebuilt with mpmath at `dps` digits from ic_strings (centre of mass at 0)."""
    import mpmath as mp

    with mp.workdps(dps):
        s = record["ic_strings"]
        T = mp.mpf(s["T"])
        if s["parametrisation"] == "euler_half_twist":
            vx, vy = mp.mpf(s["vx"]), mp.mpf(s["vy"])
            q0 = [[mp.mpf(-1), mp.mpf(0)], [mp.mpf(1), mp.mpf(0)], [mp.mpf(0), mp.mpf(0)]]
            v0 = [[vx, vy], [vx, vy], [-2 * vx, -2 * vy]]
        else:
            x, y = mp.mpf(s["x"]), mp.mpf(s["y"])
            cx, cy = x / 3, y / 3
            half = mp.mpf(1) / 2
            fixed = [[-half - cx, -cy], [half - cx, -cy]]
            p = [x - cx, y - cy]
            q0 = [p] + fixed if s["free_vertex_body_index"] == "0" else fixed + [p]
            v0 = [[mp.mpf(0), mp.mpf(0)] for _ in range(3)]
        return q0, v0, T


def state_strings(record):
    """Exact decimal strings of the 12 state components + T (for heyoka.real etc.).

    Free-fall positions are returned UNSHIFTED (source frame: fixed bodies at (-0.5,0), (0.5,0));
    the centre of mass is then at (x/3, y/3), at rest.  Order: x,y per body then vx,vy per body.
    """
    s = record["ic_strings"]
    if s["parametrisation"] == "euler_half_twist":
        vx, vy = s["vx"], s["vy"]
        with localcontext() as ctx:
            ctx.prec = 400  # exact: the strings have at most 180 digits
            v3x, v3y = str(-2 * Decimal(vx)), str(-2 * Decimal(vy))
        return ["-1", "0", "1", "0", "0", "0", vx, vy, vx, vy, v3x, v3y], s["T"]
    fixed = ["-0.5", "0", "0.5", "0"]
    p = [s["x"], s["y"]]
    pos = p + fixed if s["free_vertex_body_index"] == "0" else fixed + p
    return pos + ["0"] * 6, s["T"]


if __name__ == "__main__":
    import json
    import sys

    names = sys.argv[1:] or list(SUBSETS)
    for name in names:
        recs = load(name)
        g = recs[0]["given"]
        print(f"{name:18s} n={len(recs):6d}  first id={recs[0]['id']}  given keys={sorted(g)}")
    if len(names) == 1:
        # Key names only, no values (notes/11_completeness_review.md, finding 2b). Until
        # 25 December 2026 this printed the first record in full, which for a lock-box subset
        # shows its stability fields. To see values, use rfi.catalog.load("hristov", name) from
        # src/rfi/catalog.py: it strips the stability fields of lock-box subsets.
        print(json.dumps({k: sorted(v) if isinstance(v, dict) else type(v).__name__
                          for k, v in recs[0].items()}, indent=1))
