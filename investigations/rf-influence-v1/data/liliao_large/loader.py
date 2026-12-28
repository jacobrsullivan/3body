"""Loader for the source "liliao_large" (Li & Liao group, github.com/sjtu-liao/three-body).

Reads ONLY the files under ``data/raw/liliao_large/`` (see MANIFEST.json); never touches the
network. Standard library only (no numpy, no pandas). See PROVENANCE.md for what every column
means and how each convention was confirmed numerically (validate.py, validation.json).

Subsets
-------
``nonhier135445``  135,445 planar orbits, m3 = 1, (m1, m2) on a 0.001 grid; S/U flag (13,315 S).
                   Li, Li & Liao 2021. Periodic in the inertial frame (relative_rotation = 0).
``roadmap_case1``  29,150 planar orbits, theta = 0.383160887655628; all reported linearly stable.
``roadmap_case2``  35,895 planar orbits, theta = 0.0105056462558377; 0/1 flag (16,739 stable).
                   Liao, Li & Yang 2022. RELATIVE periodic: the state at t = T equals the state
                   at t = 0 rotated counter-clockwise by ``relative_rotation`` = +theta about the
                   centre of mass.
``spatial10059``   10,059 three-dimensional orbits, m1 = m2 = 1, m3 = 0.1 ... 2.0; S/U flag
                   (1,996 S). Li & Liao 2025/2026. Periodic in the inertial frame.
``pianotrio``      the 273 rows of the separate "piano-trio" file. Every row is also a row of
                   ``spatial10059`` (identical strings); the records carry THE SAME ids as there.
                   It is a view, so ``load()`` with no argument does not include it again.

Record layout (one dict per starting state)
-------------------------------------------
id                 str, unique within a subset and within ``load()``; built from the source's own
                   labels (mass strings / orbit names), so it does not depend on row order.
source             "liliao_large"
dim                2 or 3
masses             [m1, m2, m3] floats (G = 1)
q0, v0             3 x dim nested lists of floats, body order 1, 2, 3 as in the source, in the
                   CENTRE-OF-MASS frame (the source puts body 3, or the midpoint of bodies 1 and 2,
                   at the origin; the loader subtracts the centre of mass; total momentum is
                   zero in the source convention already).
period             float, the source's T (a period in the inertial frame; for the roadmap
                   subsets the relative period, i.e. the time after which the configuration
                   recurs up to rotation). Not always minimal: 101 records of spatial10059
                   are 2, 3 or 4 traversals of a shorter orbit (see PROVENANCE.md).
relative_rotation  float, radians; x(T) = R(+relative_rotation) x(0), R counter-clockwise in
                   the x-y plane, about the centre of mass. 0.0 for inertially periodic orbits.
ic_strings         dict of the ORIGINAL decimal strings (m1, m2, m3, the free parameters, T and
                   theta where present) plus "convention" naming the parametrisation; enough to
                   rebuild the state at any precision with ``rebuild_state``.
given              dict with everything else the source provides (stability flag, classes,
                   names, topological sequences, ...), plus "subset" and "row" (0-based data row
                   in the raw file).

Memory use (measured 24 Dec 2026, CPython 3.x on arm64 macOS, peak resident size): about
2.6 kB per record as a dict; ``load("nonhier135445")`` takes about 2.5 s and 0.35 GB,
``load()`` (all 210,549 records) about 5 s and 0.9 GB. Use ``iter_records(subset)`` to stream
records one at a time in constant memory (the roadmap subsets first read their small
classification table, the spatial subsets the 3 MB topological-sequence table).
"""
from __future__ import annotations

import os
import re
from typing import Callable, Dict, Iterator, List, Optional

SOURCE = "liliao_large"
SUBSETS = ("nonhier135445", "roadmap_case1", "roadmap_case2", "spatial10059", "pianotrio")
#: subsets returned by load() with no argument ("pianotrio" is a view of "spatial10059")
DEFAULT_SUBSETS = ("nonhier135445", "roadmap_case1", "roadmap_case2", "spatial10059")

_HERE = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.normpath(os.path.join(_HERE, "..", "raw", SOURCE))

FILES = {
    "nonhier135445": "non-hierarchical-3b-supplementary_data.txt",
    "roadmap_case1": os.path.join("roadmap", "Data", "case1_periodic_orbit.dat"),
    "roadmap_case2": os.path.join("roadmap", "Data", "case2_periodic_orbit.dat"),
    "roadmap_case1_classification": os.path.join("roadmap", "Data", "case1_classification.dat"),
    "roadmap_case2_classification": os.path.join("roadmap", "Data", "case2_classification.dat"),
    "spatial10059": "initial-condition-of-3D-periodic-orbits.txt",
    "pianotrio": "initial-condition-of-piano-trio-orbits-of-3D-three-body-problem.txt",
    "spatial_topology": "topological-sequences-of-3D-periodic-orbits.txt",
}

EXPECTED_COUNTS = {
    "nonhier135445": 135445,
    "roadmap_case1": 29150,
    "roadmap_case2": 35895,
    "spatial10059": 10059,
    "pianotrio": 273,
}

#: The 21 three-dimensional choreographies (all three bodies on one closed curve, m3 = 1.0)
#: named in Table S2 of arXiv:2508.08568v1 (transcribed from the arXiv HTML, 24 Dec 2026; the
#: repository itself has no file for them). Used only to set given["choreography_tableS2"].
_CHOREO_INDICES = (62, 64, 231, 264, 468, 524, 574, 609, 617, 623, 735, 793, 941, 1034, 1062,
                   1114, 1172, 1265, 1414, 1488, 1497)
CHOREOGRAPHIES_TABLE_S2 = tuple("O_{%d}(1.0)" % i for i in _CHOREO_INDICES)
_CHOREO_NAMES = frozenset(CHOREOGRAPHIES_TABLE_S2)

_NAME_RE = re.compile(r"^O_\{(\d+)\}\(([0-9.]+)\)$")
_NUM_RE = re.compile(r"^[+-]?\d+(\.\d*)?([eE][+-]?\d+)?$")

_ONE_HOT_CLASS = {
    ("1.0", "0.0", "0.0"): "stable_periodic",
    ("0.0", "1.0", "0.0"): "unstable_periodic",
    ("0.0", "0.0", "1.0"): "non_periodic",
}


def _path(key: str) -> str:
    p = os.path.join(RAW_DIR, FILES[key])
    if not os.path.isfile(p):
        raise FileNotFoundError(
            f"{p} is missing. data/raw/ is git-ignored: re-download the files listed in "
            f"MANIFEST.json (see PROVENANCE.md) and check their sha256."
        )
    return p


def _data_rows(key: str, ncols) -> Iterator[List[str]]:
    """Yield whitespace-split data rows; header/ruler lines are skipped by a strict test:
    a data row has the expected number of columns and numeric fields where expected."""
    with open(_path(key), "r", encoding="ascii", newline=None) as fh:
        for line in fh:
            parts = line.split()
            if len(parts) not in ncols:
                continue
            yield parts


# --------------------------------------------------------------------------------------------
# state construction (works for float, fractions.Fraction, mpmath.mpf, decimal.Decimal, ...)
# --------------------------------------------------------------------------------------------
def rebuild_state(rec_or_strings, num: Callable = float, com_frame: bool = True):
    """Rebuild (masses, q0, v0, period, relative_rotation) from the original strings.

    ``rec_or_strings`` is a record or its ``ic_strings`` dict. ``num`` converts a decimal string
    to a number (float, fractions.Fraction, mpmath.mpf, decimal.Decimal, ...); all arithmetic is
    done with that type (only + - * /), so the result has the precision of the type.
    ``com_frame=False`` returns the positions exactly as the source places them.
    """
    s = rec_or_strings.get("ic_strings", rec_or_strings)
    conv = s["convention"]
    m = [num(s["m1"]), num(s["m2"]), num(s["m3"])]
    zero = num("0")
    one = num("1")
    if conv == "planar_collinear_x1_v1_v2":
        # r1=(x1,0), r2=(1,0), r3=(0,0); v1=(0,v1), v2=(0,v2), v3=(0,-(m1 v1+m2 v2)/m3)
        x1, v1, v2 = num(s["x1"]), num(s["v1"]), num(s["v2"])
        q = [[x1, zero], [one, zero], [zero, zero]]
        v = [[zero, v1], [zero, v2], [zero, -(m[0] * v1 + m[1] * v2) / m[2]]]
    elif conv == "spatial_isosceles_z0_vx_vy_vz":
        # r1=(-1,0,0), r2=(1,0,0), r3=(0,0,z0); v1=(vx,vy,vz), v2=(vx,vy,-vz),
        # v3=(-(m1+m2)vx/m3, -(m1+m2)vy/m3, 0)
        z0, vx, vy, vz = num(s["z0"]), num(s["vx"]), num(s["vy"]), num(s["vz"])
        q = [[-one, zero, zero], [one, zero, zero], [zero, zero, z0]]
        v = [[vx, vy, vz], [vx, vy, -vz],
             [-(m[0] + m[1]) * vx / m[2], -(m[0] + m[1]) * vy / m[2], zero]]
    else:
        raise ValueError(f"unknown convention {conv!r}")
    if com_frame:
        mt = m[0] + m[1] + m[2]
        dim = len(q[0])
        for k in range(dim):
            c = (m[0] * q[0][k] + m[1] * q[1][k] + m[2] * q[2][k]) / mt
            for i in range(3):
                q[i][k] = q[i][k] - c
    period = num(s["T"])
    rot = num(s["theta"]) if "theta" in s else zero
    return m, q, v, period, rot


def _record(rid: str, dim: int, ic: Dict[str, str], given: Dict) -> Dict:
    m, q, v, period, rot = rebuild_state(ic, float, True)
    return {
        "id": rid,
        "source": SOURCE,
        "dim": dim,
        "masses": m,
        "q0": q,
        "v0": v,
        "period": period,
        "relative_rotation": float(rot),
        "ic_strings": ic,
        "given": given,
    }


# --------------------------------------------------------------------------------------------
# subset readers
# --------------------------------------------------------------------------------------------
def _iter_nonhier() -> Iterator[Dict]:
    row = 0
    for p in _data_rows("nonhier135445", (8,)):
        if p[7] not in ("S", "U") or not all(_NUM_RE.match(x) for x in p[:7]):
            continue
        ic = {"convention": "planar_collinear_x1_v1_v2", "m1": p[0], "m2": p[1], "m3": p[2],
              "x1": p[3], "v1": p[4], "v2": p[5], "T": p[6]}
        given = {
            "subset": "nonhier135445",
            "row": row,
            "stability": p[7],                     # "S" / "U" exactly as in the file
            "linearly_stable": p[7] == "S",
            "stability_kind": "linear (Kapela-Simo trace criterion on the monodromy matrix)",
            "free_group_word": "bABabaBAba",       # one family; stated in the paper, not in the file
            "free_group_word_length": 10,
        }
        yield _record(f"{SOURCE}:nonhier135445:{p[0]}_{p[1]}", 2, ic, given)
        row += 1


def _mass_key(a: str, b: str):
    return (round(float(a) * 10000), round(float(b) * 10000))


def load_roadmap_classification(case: int) -> List[Dict]:
    """The classification table of the 2022 paper for case 1 or 2: one dict per (m1, m2) grid
    point with keys m1, m2 (original strings), one_hot (the 3 original strings) and
    cls in {"stable_periodic", "unstable_periodic", "non_periodic"}. Includes the mass points
    where NO periodic orbit was found ("non_periodic"), which are not in ``load()``.
    Row order is the source's (shuffled by the authors)."""
    out = []
    for p in _data_rows(f"roadmap_case{case}_classification", (5,)):
        oh = tuple(p[2:5])
        out.append({"m1": p[0], "m2": p[1], "one_hot": list(oh), "cls": _ONE_HOT_CLASS[oh]})
    return out


def _iter_roadmap(case: int) -> Iterator[Dict]:
    subset = f"roadmap_case{case}"
    cls = {_mass_key(c["m1"], c["m2"]): c["cls"] for c in load_roadmap_classification(case)}
    ncol = 8 if case == 1 else 9
    row = 0
    for p in _data_rows(subset, (ncol,)):
        ic = {"convention": "planar_collinear_x1_v1_v2", "m1": p[0], "m2": p[1], "m3": p[2],
              "x1": p[3], "v1": p[4], "v2": p[5], "T": p[6], "theta": p[7]}
        c = cls.get(_mass_key(p[0], p[1]))
        given = {
            "subset": subset,
            "row": row,
            "theta": p[7],
            "classification": c,                   # from caseN_classification.dat, joined on (m1, m2)
            "stability_kind": "linear (Kapela-Simo trace criterion on the monodromy matrix)",
            "family": "BHH satellite (as named in the paper)",
        }
        if case == 2:
            given["stability_flag"] = p[8]         # "1" stable, "0" unstable (9th column)
            given["linearly_stable"] = p[8] == "1"
        else:
            # case-1 file has no flag column; the paper states that all case-1 orbits are
            # linearly stable and the classification file marks all 29,150 as [1,0,0].
            given["stability_flag"] = None
            given["linearly_stable"] = (c == "stable_periodic") if c is not None else None
        yield _record(f"{SOURCE}:{subset}:{p[0]}_{p[1]}", 2, ic, given)
        row += 1


def _load_topology() -> Dict[str, List[str]]:
    topo = {}
    with open(_path("spatial_topology"), "r", encoding="ascii") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) == 3 and _NAME_RE.match(parts[0].strip()):
                topo[parts[0].strip()] = [parts[1].strip(), parts[2].strip()]
    return topo


def _spatial_id(name: str) -> str:
    n, m3 = _NAME_RE.match(name).groups()
    return f"{SOURCE}:spatial10059:O{n}_m3={m3}"


def _iter_spatial(key: str) -> Iterator[Dict]:
    topo = _load_topology()
    if key == "spatial10059":
        piano = {p[0] for p in _data_rows("pianotrio", (7,)) if _NAME_RE.match(p[0])}
    row = 0
    for p in _data_rows(key, (7,)):
        mt = _NAME_RE.match(p[0])
        if not mt or p[6] not in ("S", "U"):
            continue
        n, m3 = mt.groups()
        ic = {"convention": "spatial_isosceles_z0_vx_vy_vz", "m1": "1", "m2": "1", "m3": m3,
              "z0": p[1], "vx": p[2], "vy": p[3], "vz": p[4], "T": p[5]}
        ts = topo.get(p[0])
        given = {
            "subset": key,
            "row": row,
            "name": p[0],                          # O_{n}(m3): n-th shortest period at that m3
            "index_n": int(n),
            "stability": p[6],
            "linearly_stable": p[6] == "S",
            "stability_kind": "linear (all eigenvalues of the monodromy matrix on the unit circle)",
            "topological_sequence": None if ts is None or ts[0] == "NULL" else ts[0],
            "reduced_topological_sequence": None if ts is None or ts[1] == "NULL" else ts[1],
            "topological_strings_raw": ts,
            "choreography_tableS2": p[0] in _CHOREO_NAMES,
        }
        if key == "spatial10059":
            given["piano_trio"] = p[0] in piano
        else:
            given["piano_trio"] = True
            given["view_of"] = "spatial10059"
        yield _record(_spatial_id(p[0]), 3, ic, given)
        row += 1


# --------------------------------------------------------------------------------------------
# public API
# --------------------------------------------------------------------------------------------
def iter_records(subset: Optional[str] = None) -> Iterator[Dict]:
    """Lazily yield records of one subset (or of all DEFAULT_SUBSETS if subset is None)."""
    if subset is None:
        for s in DEFAULT_SUBSETS:
            yield from iter_records(s)
        return
    if subset == "nonhier135445":
        yield from _iter_nonhier()
    elif subset == "roadmap_case1":
        yield from _iter_roadmap(1)
    elif subset == "roadmap_case2":
        yield from _iter_roadmap(2)
    elif subset in ("spatial10059", "pianotrio"):
        yield from _iter_spatial(subset)
    else:
        raise ValueError(f"unknown subset {subset!r}; choose one of {SUBSETS}")


def load(subset: Optional[str] = None, check_counts: bool = True) -> List[Dict]:
    """Return a list of dict records (see module docstring).

    ``subset`` is one of SUBSETS. With ``subset=None`` the four disjoint subsets in
    DEFAULT_SUBSETS are concatenated (210,549 records, about 0.9 GB of Python objects);
    "pianotrio" is left out because its 273 records are already in "spatial10059".
    ``check_counts`` raises if the number of parsed rows differs from the count the papers
    state (a cheap guard against truncated downloads).
    """
    if subset is None:
        out = []
        for s in DEFAULT_SUBSETS:
            out.extend(load(s, check_counts))
        return out
    recs = list(iter_records(subset))
    if check_counts and len(recs) != EXPECTED_COUNTS[subset]:
        raise RuntimeError(
            f"{subset}: parsed {len(recs)} records, expected {EXPECTED_COUNTS[subset]}; "
            f"check data/raw/{SOURCE} against MANIFEST.json"
        )
    return recs


if __name__ == "__main__":  # small self-report, no network
    import collections
    import json
    import sys

    summary = {}
    for s in SUBSETS:
        n = 0
        ids = set()
        flags = collections.Counter()
        for r in iter_records(s):
            n += 1
            ids.add(r["id"])
            flags[str(r["given"].get("linearly_stable"))] += 1
        summary[s] = {"records": n, "unique_ids": len(ids), "linearly_stable": dict(flags)}
    json.dump(summary, sys.stdout, indent=1)
    print()
