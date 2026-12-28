"""Loader for source "liliao_planar": the planar periodic-orbit catalogues of Li, Liao and
co-workers, as published in the public repository github.com/sjtu-liao/three-body.

Subsets
-------
"equal695"     695 families, m1 = m2 = m3 = 1, zero angular momentum   (Li & Liao 2017)
"unequal1349"  1349 families, m1 = m2 = 1, m3 in {0.5, 0.75, 2, 4, 5, 8, 10}, zero angular
               momentum                                                  (Li, Jing & Liao 2018)
"freefall316"  316 free-fall (zero initial velocity) orbits, several mass triples
                                                                         (Li & Liao 2019)

Usage
-----
    from loader import load, load_all
    recs = load("equal695")          # list of dict, one per starting state
    recs = load_all()                # all three subsets, 2360 records

Everything is read from data/raw/liliao_planar/ (see MANIFEST.json and fetch.sh). No network.
Only the Python standard library is used. Units: G = 1.

Starting-state conventions (see PROVENANCE.md; confirmed numerically by validate.py)
------------------------------------------------------------------------------------
equal695 / unequal1349 ("isosceles collinear" start):
    r1 = (-1, 0), r2 = (1, 0), r3 = (0, 0)
    v1 = v2 = (v_1, v_2),  v3 = (-2 v_1 / m3, -2 v_2 / m3)        (m1 = m2 = 1)
    The two table columns "v1", "v2" are the x and y components of the velocity of body 1
    (and of body 2). Centre of mass at rest at the origin; total angular momentum zero.
freefall316:
    r1 = (-0.5, 0), r2 = (0.5, 0), r3 = (x, y), all velocities zero.
    The source frame does NOT have the centre of mass at the origin. q0 returned here is
    shifted so that it does (pass com_frame=False to keep the source frame). The unshifted
    decimal strings are kept in ic_strings.
The period column T is the full period in an inertial frame; relative_rotation = 0.0 for
every record.
"""
from __future__ import annotations

import html
import os
import re

SOURCE = "liliao_planar"
SUBSETS = ("equal695", "unequal1349", "freefall316")
EXPECTED_COUNTS = {"equal695": 695, "unequal1349": 1349, "freefall316": 316}

_HERE = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.normpath(os.path.join(_HERE, "..", "raw", SOURCE))

_FILES = {
    "equal695": ("three-body-pictures.md", "three-body-free-group-word.md"),
    "unequal1349": ("three-body-unequal-mass-pictures.md", "three-body-unequal-mass-free-group-word.md"),
    "freefall316": ("free-fall-3b-pictures.md", "free-fall-3b-free-group-word.md"),
}

_PAPER = {
    "equal695": "Li & Liao 2017, Sci. China-Phys. Mech. Astron. 60, 129511, doi:10.1007/s11433-017-9078-5",
    "unequal1349": "Li, Jing & Liao 2018, Publ. Astron. Soc. Japan 70(4), 64, doi:10.1093/pasj/psy057",
    "freefall316": "Li & Liao 2019, New Astronomy 70, 22-26, doi:10.1016/j.newast.2019.01.003",
}

# The ONLY per-orbit stability information found for these catalogues outside the publisher's
# supplementary file: Table 1 of Li, Jing & Liao 2018 (PASJ 70, 64), read from
# data/raw/liliao_planar/papers/2018-PASJ-3body.pdf and typed in by hand (6 rows).
# class: S = linearly stable, M = marginal (largest Lyapunov exponent mu <= 0.05), U = linearly
# unstable (mu > 0.05), as defined in Sect. 4 of that paper. nu1, nu2: "two largest winding
# numbers", multipliers lambda_j = exp(2 pi i nu_j). mu: lambda = exp(+-mu). None = dash in the
# table. v1/v2/T are the values printed in that table (9-10 digits) and are used only to check
# that the row is the same orbit as the repository row.
_PASJ2018_TABLE1 = {
    ("I.A", 34, "0.5"): {"class": "S", "nu1": "0.347100", "nu2": "0.000669", "mu": None,
                         "v1": "0.2668455153", "v2": "0.0138391891", "T": "63.2419174415"},
    ("I.A", 68, "0.5"): {"class": "M", "nu1": "0.407680", "nu2": None, "mu": "0.001088",
                         "v1": "0.213841083", "v2": "0.054293840", "T": "83.847290765"},
    ("I.B", 59, "0.75"): {"class": "U", "nu1": None, "nu2": None, "mu": "2.719062",
                          "v1": "0.410137872", "v2": "0.134189417", "T": "121.097636144"},
    ("I.A", 1, "2"): {"class": "M", "nu1": "0.459173", "nu2": None, "mu": "0.000668",
                      "v1": "0.664910758", "v2": "0.832416786", "T": "12.648906151"},
    ("II.D", 2, "2"): {"class": "U", "nu1": None, "nu2": None, "mu": "7.849260",
                       "v1": "0.305722433", "v2": "0.521512426", "T": "8.823706765"},
    ("I.A", 2, "4"): {"class": "M", "nu1": "0.439114", "nu2": None, "mu": "0.001243",
                      "v1": "0.991198122", "v2": "0.711947212", "T": "17.650780784"},
}

# Optional: text layer of the PASJ supplementary-data PDF (Tables S I-LXXXVI of Li, Jing & Liao 2018),
# the only place where stability (S/M/U, nu1, nu2, mu) of all 1349 unequal-mass orbits is recorded.
# The file is NOT part of the repository and is NOT fetched by fetch.sh (see PROVENANCE.md, "Stability").
# If the owner places   pdftotext -layout psy057_supplement_files.pdf   output at this path, load()
# attaches the stability columns to the unequal1349 records; otherwise given["stability"] is None.
PASJ_SUPPLEMENT_TXT = os.path.join(RAW_DIR, "papers", "psy057_supplement_files.layout.txt")
_SUPP_TAIL = (r"\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.?\d*)\s+(\d+)"
              r"\s+([SMU])\s+(\S+)\s+(\S+)\s+(\S+)\s*$")
_RE_SUPP_CLS = re.compile(r"^\s*(I{1,2}\.[A-D])i\.c\.\s*$")
_RE_SUPP_A = re.compile(r"^\s*(\d+)\s*\(([\d.]+)\)" + _SUPP_TAIL)                       # label split over two lines
_RE_SUPP_B = re.compile(r"^\s*(I{1,2}\.[A-D])(\d+)i\.c\.\s*\(([\d.]+)\)" + _SUPP_TAIL)  # label on one line


def parse_pasj_supplement(path: str) -> dict:
    """{(class, number, m3 string): row dict} from the pdftotext -layout text of the PASJ supplement."""
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    num = lambda t: None if t in ("-", "\u2013", "\u2014", "\u2212") else _dec(t, "stability column")
    out = {}
    for i, line in enumerate(lines):
        mb = _RE_SUPP_B.match(line)
        ma = None if mb else _RE_SUPP_A.match(line)
        if mb:
            key, rest = (mb.group(1), int(mb.group(2)), mb.group(3)), mb.groups()[3:]
        elif ma:
            mc = _RE_SUPP_CLS.match(lines[i - 1]) if i else None
            if not mc:
                raise ValueError(f"PASJ supplement line {i + 1}: data row without a class line above it")
            key, rest = (mc.group(1), int(ma.group(1)), ma.group(2)), ma.groups()[2:]
        else:
            continue
        if key in out:
            raise ValueError(f"PASJ supplement: duplicate row {key}")
        v1, v2, T, Tstar, Lf, cls, nu1, nu2, mu = rest
        out[key] = {"v1": v1, "v2": v2, "T": T, "Tstar": Tstar, "Lf": int(Lf),
                    "class": cls, "nu1": num(nu1), "nu2": num(nu2), "mu": num(mu), "line": i + 1}
    return out


def _decimals(s: str) -> int:
    return len(s.split(".")[1]) if "." in s else 0


_DEC = re.compile(r"^[+-]?\d+(\.\d+)?$")


# ----------------------------------------------------------------------------- parsing
def _read(name: str) -> str:
    path = os.path.join(RAW_DIR, name)
    if not os.path.isfile(path):
        raise FileNotFoundError(f"{path} is missing; run data/{SOURCE}/fetch.sh")
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _table_rows(text: str) -> list[list[str]]:
    """Cells (raw inner HTML) of every table row. The files open rows with <tr> but often
    do not close them, so rows are split on <tr>."""
    rows = []
    for chunk in text.split("<tr>")[1:]:
        cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", chunk, flags=re.S)
        if cells:
            rows.append(cells)
    return rows


def _plain(cell: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", cell)).replace("\xa0", " ").strip()


def _href_file(cell: str) -> str | None:
    m = re.search(r'href="[^"]*/([^"/]+)"', cell)
    return m.group(1) if m else None


_RE_IC = re.compile(r"^\s*(I{1,2}\.[A-D])<sup>.*?</sup>\s*(?:<sub>)?\s*<sub[^>]*>\s*(\d+)\s*</sub>"
                    r"(?:\s*&nbsp;\s*\(([\d.]+)\))?\s*$", re.S)
_RE_FF = re.compile(r"^\s*F<sub>\s*(\d+)\s*</sub>\s*\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*\)\s*$")


def _key_ic(cell: str, want_m3: bool):
    m = _RE_IC.match(cell)
    if not m:
        raise ValueError(f"cannot parse orbit label: {cell!r}")
    cls, num, m3 = m.group(1), int(m.group(2)), m.group(3)
    if want_m3 and m3 is None:
        raise ValueError(f"label without m3: {cell!r}")
    if not want_m3 and m3 is not None:
        raise ValueError(f"unexpected m3 in label: {cell!r}")
    return (cls, num, m3)


def _key_ff(cell: str):
    m = _RE_FF.match(cell)
    if not m:
        raise ValueError(f"cannot parse free-fall label: {cell!r}")
    return (int(m.group(1)), m.group(2), m.group(3), m.group(4))


def _dec(s: str, what: str) -> str:
    s = s.strip()
    if not _DEC.match(s):
        raise ValueError(f"not a plain decimal for {what}: {s!r}")
    return s


def _words(subset: str, keyfun) -> dict:
    rows = _table_rows(_read(_FILES[subset][1]))[1:]          # drop header row
    out = {}
    for i, cells in enumerate(rows):
        if len(cells) != 2:
            raise ValueError(f"{subset} word table row {i}: expected 2 cells, got {len(cells)}")
        key = keyfun(cells[0])
        word = _plain(cells[1])
        if not re.fullmatch(r"[abAB]+", word):
            raise ValueError(f"{subset} word table row {i}: bad word {word!r}")
        if key in out:
            raise ValueError(f"{subset} word table: duplicate label {key}")
        out[key] = (i, word)
    return out


# ----------------------------------------------------------------------------- subsets
def _load_isosceles(subset: str) -> list[dict]:
    unequal = subset == "unequal1349"
    keyfun = lambda c: _key_ic(c, unequal)
    words = _words(subset, keyfun)
    rows = _table_rows(_read(_FILES[subset][0]))[1:]
    supp = parse_pasj_supplement(PASJ_SUPPLEMENT_TXT) if unequal and os.path.isfile(PASJ_SUPPLEMENT_TXT) else None
    recs, seen = [], set()
    for i, cells in enumerate(rows):
        if len(cells) != 8:
            raise ValueError(f"{subset} row {i}: expected 8 cells, got {len(cells)}")
        key = keyfun(cells[0])
        if key in seen:
            raise ValueError(f"{subset}: duplicate label {key}")
        seen.add(key)
        cls, num, m3s = key
        if key not in words:
            raise ValueError(f"{subset}: no free-group word for {key}")
        wrow, word = words[key]
        if wrow != i:
            raise ValueError(f"{subset}: row order differs between the two files at {key}")
        v1s, v2s, Ts = (_dec(_plain(c), n) for c, n in zip(cells[1:4], ("v1", "v2", "T")))
        Tstar_s = _dec(_plain(cells[4]), "T*")
        Lf = int(_plain(cells[5]))
        m3s = m3s if unequal else "1"
        m3 = float(m3s)
        v1, v2 = float(v1s), float(v2s)
        if unequal:
            rid = f"{SOURCE}:{subset}:{cls}-{num}_m3={m3s}"
            name = f"{cls}^{{i.c.}}_{num}({m3s})"
        else:
            rid = f"{SOURCE}:{subset}:{cls}-{num}"
            name = f"{cls}^{{i.c.}}_{num}"
        given = {
            "subset": subset,
            "name": name,
            "class": cls,                      # geometric (I/II) . algebraic (A/B/C/D) symmetry class
            "number": num,                     # running number inside (class[, m3])
            "table_row": i,                    # 0-based row in the source table
            "free_group_word": word,
            "word_length_Lf": Lf,              # column L_f of the source
            "word_length_computed": len(word),
            # False for exactly one record, I.B-33 (m3=2): L_f = 138 but the printed word has 137
            # letters in the repository, in arXiv:1709.04775v1 and in the journal supplement alike
            "word_length_consistent": Lf == len(word),
            "scale_invariant_period_Tstar": float(Tstar_s),   # T* = T |E|^(3/2), 3 decimals in source
            "scale_invariant_period_Tstar_str": Tstar_s,
            "angular_momentum": 0.0,           # by construction of the starting state
            "picture_real_space": _href_file(cells[6]),
            "picture_shape_sphere": _href_file(cells[7]),
            "paper": _PAPER[subset],
            "stability": None,                 # the repository itself gives no stability information
        }
        if supp is not None:
            if (cls, num, m3s) not in supp:
                raise ValueError(f"PASJ supplement has no row for {cls}-{num}({m3s})")
            st = supp[(cls, num, m3s)]
            for k, mine in (("v1", v1s), ("v2", v2s), ("T", Ts)):
                # the supplement prints 9 or 10 decimals and drops trailing zeros
                if abs(float(st[k]) - float(mine)) > 0.51 * 10.0 ** -_decimals(st[k]) + 1e-13:
                    raise ValueError(f"PASJ supplement row {cls}-{num}({m3s}): {k} differs from the repository")
            given["stability"] = {
                "class": st["class"],          # S linearly stable, M marginal (mu <= 0.05), U unstable (mu > 0.05)
                "nu1": st["nu1"], "nu2": st["nu2"],      # winding numbers, lambda_j = exp(2 pi i nu_j); None = dash
                "mu": st["mu"],                           # largest Lyapunov exponent, lambda = exp(+-mu)
                "provenance": "PASJ 70, 64 (2018) supplementary data, Tables S I-XXIX; text line %d" % st["line"]}
        if unequal and (cls, num, m3s) in _PASJ2018_TABLE1:
            st = dict(_PASJ2018_TABLE1[(cls, num, m3s)])
            for k, mine in (("v1", v1), ("v2", v2), ("T", float(Ts))):
                if abs(float(st[k]) - mine) > 6e-9 * max(1.0, abs(mine)):
                    raise ValueError(f"PASJ Table 1 row {cls}-{num}({m3s}) does not match the repository row")
            given["stability_pasj2018_table1"] = {
                "class": st["class"], "nu1": st["nu1"], "nu2": st["nu2"], "mu": st["mu"],
                "provenance": "hand-typed from Table 1 of Li, Jing & Liao 2018 (PASJ 70, 64)"}
        recs.append({
            "id": rid,
            "source": SOURCE,
            "dim": 2,
            "masses": [1.0, 1.0, m3],
            "q0": [[-1.0, 0.0], [1.0, 0.0], [0.0, 0.0]],
            "v0": [[v1, v2], [v1, v2], [-2.0 * v1 / m3, -2.0 * v2 / m3]],
            "period": float(Ts),
            "relative_rotation": 0.0,
            "ic_strings": {
                "m1": "1", "m2": "1", "m3": m3s,
                "v1": v1s, "v2": v2s, "T": Ts,
                "convention": "r1=(-1,0), r2=(1,0), r3=(0,0); v_body1=v_body2=(v1,v2); "
                              "v_body3=(-2*v1/m3,-2*v2/m3); G=1",
            },
            "given": given,
        })
    if set(words) != seen:
        raise ValueError(f"{subset}: word table and number table list different orbits")
    return recs


def _load_freefall(com_frame: bool = True) -> list[dict]:
    subset = "freefall316"
    words = _words(subset, _key_ff)
    rows = _table_rows(_read(_FILES[subset][0]))[1:]
    recs, seen = [], set()
    for i, cells in enumerate(rows):
        if len(cells) != 6:
            raise ValueError(f"{subset} row {i}: expected 6 cells, got {len(cells)}")
        key = _key_ff(cells[0])
        if key in seen:
            raise ValueError(f"{subset}: duplicate label {key}")
        seen.add(key)
        num, m1s, m2s, m3s = key
        if key not in words:
            raise ValueError(f"{subset}: no free-group word for {key}")
        wrow, word = words[key]
        if wrow != i:
            raise ValueError(f"{subset}: row order differs between the two files at {key}")
        xs, ys, Ts = (_dec(_plain(c), n) for c, n in zip(cells[1:4], ("x", "y", "T")))
        m = [float(m1s), float(m2s), float(m3s)]
        q_src = [[-0.5, 0.0], [0.5, 0.0], [float(xs), float(ys)]]
        M = sum(m)
        com = [sum(m[k] * q_src[k][j] for k in range(3)) / M for j in range(2)]
        q0 = [[q_src[k][j] - com[j] for j in range(2)] for k in range(3)] if com_frame else q_src
        recs.append({
            "id": f"{SOURCE}:{subset}:F{num}_m={m1s},{m2s},{m3s}",
            "source": SOURCE,
            "dim": 2,
            "masses": m,
            "q0": q0,
            "v0": [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0]],
            "period": float(Ts),
            "relative_rotation": 0.0,
            "ic_strings": {
                "m1": m1s, "m2": m2s, "m3": m3s,
                "x": xs, "y": ys, "T": Ts,
                "convention": "source frame: r1=(-0.5,0), r2=(0.5,0), r3=(x,y); all velocities zero; G=1 "
                              "(centre of mass NOT at the origin in this frame)",
            },
            "given": {
                "subset": subset,
                "name": f"F_{num}({m1s},{m2s},{m3s})",
                "class": None,
                "number": num,
                "table_row": i,
                "free_group_word": word,
                "word_length_Lf": None,        # the free-fall table has no L_f column
                "word_length_computed": len(word),
                "word_length_consistent": None,
                "scale_invariant_period_Tstar": None,   # not given for free-fall orbits
                "angular_momentum": 0.0,
                "q0_source_frame": q_src,
                "com_of_source_frame": com,
                "q0_is_com_frame": bool(com_frame),
                "picture_real_space": _href_file(cells[4]),
                "picture_shape_sphere": _href_file(cells[5]),
                "paper": _PAPER[subset],
                "stability": None,
            },
        })
    if set(words) != seen:
        raise ValueError(f"{subset}: word table and number table list different orbits")
    return recs


# ----------------------------------------------------------------------------- public API
def load(subset: str = "equal695", com_frame: bool = True) -> list[dict]:
    """Records of one subset: "equal695", "unequal1349" or "freefall316".

    com_frame only matters for "freefall316": True (default) shifts positions so the centre of
    mass is at the origin; False keeps the source frame.
    """
    if subset in ("equal695", "unequal1349"):
        recs = _load_isosceles(subset)
    elif subset == "freefall316":
        recs = _load_freefall(com_frame)
    else:
        raise ValueError(f"unknown subset {subset!r}; choose from {SUBSETS}")
    if len(recs) != EXPECTED_COUNTS[subset]:
        raise ValueError(f"{subset}: parsed {len(recs)} records, expected {EXPECTED_COUNTS[subset]}")
    ids = [r["id"] for r in recs]
    if len(set(ids)) != len(ids):
        raise ValueError(f"{subset}: ids are not unique")
    return recs


def load_all(com_frame: bool = True) -> list[dict]:
    """All three subsets, in the order equal695, unequal1349, freefall316 (2360 records)."""
    out = []
    for s in SUBSETS:
        out.extend(load(s, com_frame=com_frame))
    return out


if __name__ == "__main__":
    import json
    for s in SUBSETS:
        rs = load(s)
        print(s, len(rs))
        print(json.dumps(rs[0], indent=1)[:1200])
