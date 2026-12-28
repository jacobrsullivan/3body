"""Round 4, experiment 131 (families): the list stage. DEVELOPMENT PHASE, before the round-4
freeze. For every candidate of a list ONLY THE ORBIT is built here: the member of the family
(the generator module of its set), the closure error over the full period, the period. No
stability quantity, no scope flag, no neighbour, no radius (labels and scope flags are a separate
step, label_lists.py).

A list file `results/131_round4_families/lists/<set>_<test|pilot>_records.json` holds, with keys
sorted and no time stamp (so that a second build on the same machine gives the same bytes):
    status, set, list, family, source, seed (the two words of the stream), region, generator,
    n_candidates, closure_bound,
    candidates   one row per draw, in draw order: id, the labels of the draw, and
                 state = "closed" | "not_closed" | "not_built", closure, period, relative_rotation
    records      the records of the closed candidates, in draw order, in the campaign format that
                 the frozen preparation takes (id, source, dim, masses, q0, v0, period,
                 relative_rotation, ic_strings, given); given["closure_full_period"] is the closure
    not_closed   the records of the candidates whose GENERATED closure error is above the bound
                 1e-12 of the frozen preparation. Since LOGBOOK.md entry 26, decision 1, such a
                 record goes through the blind chain like the others (label_lists.py) and is used
                 if the frozen preparation's own refinement brings it to the bound; the list file
                 and its state "not_closed" (the generated closure) are unchanged
What is served to a later stage: `served_checked` / `records_checked` (the records that close to
1e-12 after the frozen preparation, in draw order, with the flag `closed_by_preparation`).
    rejected     id and reason of the draws for which the generator found no member
"""
from __future__ import annotations

import importlib
import time

import r4f_lib as F

MODULES = {"N1": "fam_n1_horseshoe", "N2": "fam_n2_quasisatellite", "N3": "fam_n3_resonant",
           "K": "fam_k_lagrange", "U4": "fam_u4_prograde"}
SETS = tuple(MODULES)
LIST_KINDS = {"N1": ("test", "pilot"), "N2": ("test", "pilot"), "N3": ("test", "pilot"), "K": ("test",), "U4": ("test",)}


def module(key):
    return importlib.import_module(MODULES[key])


def all_lists():
    return [(s, k) for s in SETS for k in LIST_KINDS[s]]


def list_path(key, kind, folder=None):
    return (F.LISTS if folder is None else folder) / ("%s_%s_records.json" % (key, kind))


def build_one(item):
    """Build the member of one draw. Returns a dict with the candidate row, the record (or None),
    the reason when there is none, and the CPU time (which is kept out of the list file)."""
    mod = module(item["set"])
    d = item["d"]
    t0 = time.process_time()
    out = {"id": d["id"], "draw": d, "state": "not_built", "closure": None, "period": None,
           "relative_rotation": None, "record": None, "info": None}
    try:
        if hasattr(mod, "record_of"):
            rec, info = mod.record_of(d)
        else:
            masses, y, info = mod.solve(d)
            rec = None if y is None else F.make_record(d["id"], mod.SOURCE, masses, y, mod.given_of(d, info))
        if rec is None:
            out["info"] = info
        else:
            clo = F.closure(rec)
            rec["given"]["closure_full_period"] = clo
            out.update({"state": "closed" if clo <= F.CLOSURE_MAX else "not_closed", "closure": clo,
                        "period": rec["period"], "relative_rotation": rec["relative_rotation"], "record": rec})
    except Exception as exc:  # noqa: BLE001
        out["info"] = {"route": None, "error": "exception: " + repr(exc)[:300]}
    out = F.plain(out)
    out["cpu_build"] = time.process_time() - t0
    return out


def assemble(key, kind, rows):
    """The content of a list file from the build rows, in draw order."""
    mod = module(key)
    k = mod.STREAM_TEST if kind == "test" else mod.STREAM_PILOT
    cand = [dict(r["draw"], state=r["state"], closure=r["closure"], period=r["period"],
                 relative_rotation=r["relative_rotation"]) for r in rows]
    return {"status": F.BANNER, "set": key, "list": kind, "family": mod.TEXT, "source": mod.SOURCE,
            "seed": [F.SEED, k], "region": mod.REGION, "generator": "experiments/131_round4_families/%s.py" % MODULES[key],
            "n_candidates": len(rows), "closure_bound": F.CLOSURE_MAX,
            "candidates": cand,
            "records": [r["record"] for r in rows if r["state"] == "closed"],
            "not_closed": [r["record"] for r in rows if r["state"] == "not_closed"],
            "rejected": [{"id": r["id"], "info": r["info"]} for r in rows if r["state"] == "not_built"]}


def build(key, kind, workers=1, n=None, progress=None, reuse=None):
    """(text of the list file, build rows). `reuse`: a dict id -> build row of an earlier build of
    the same list; a draw whose labels are equal to the stored ones is not built again (used when
    a list is lengthened; rebuild_check.py builds every list from nothing and compares the bytes)."""
    mod = module(key)
    ds = mod.draws(kind, n)
    reuse = reuse or {}
    todo = [d for d in ds if not (d["id"] in reuse and F.plain(reuse[d["id"]]["draw"]) == F.plain(d))]
    new = {r["id"]: r for r in F.run_pool(build_one, [{"set": key, "d": d} for d in todo], workers, progress)}
    rows = [new[d["id"]] if d["id"] in new else reuse[d["id"]] for d in ds]
    return F.dump_compact(assemble(key, kind, rows)), rows


def rows_from_file(key, kind, folder=None):
    """Build rows (without CPU times) read back from a stored list file, for `reuse`."""
    import json
    p = list_path(key, kind, folder)
    if not p.exists():
        return {}
    snap = json.loads(p.read_text())
    recs = {r["id"]: r for r in snap["records"] + snap["not_closed"]}
    rej = {r["id"]: r["info"] for r in snap["rejected"]}
    out = {}
    for c in snap["candidates"]:
        d = {k: v for k, v in c.items() if k not in ("state", "closure", "period", "relative_rotation")}
        out[c["id"]] = {"id": c["id"], "draw": d, "state": c["state"], "closure": c["closure"], "period": c["period"],
                        "relative_rotation": c["relative_rotation"], "record": recs.get(c["id"]), "info": rej.get(c["id"]),
                        "cpu_build": None}
    return out


def load(key, kind, folder=None):
    import json
    return json.loads(list_path(key, kind, folder).read_text())


def labels_file(key, kind):
    return F.LABELS / ("%s_%s_labels.jsonl" % (key, kind))


def registered_sha256(path):
    """The SHA-256 that results/131_round4_families/LISTS_SHA256.txt states for a file of this
    experiment; None when the file is not named there."""
    rel = str(path.relative_to(F.ROOT))
    f = F.OUT / "LISTS_SHA256.txt"
    if not f.exists():
        return None
    for line in f.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            sha, name = line.split(None, 1)
            if name.strip() == rel:
                return sha
    return None


def served_checked(key, kind, sha256, labels_sha256=None):
    """What a later stage is served of a stored list: one row per record that is USED, in draw
    order. A record is used if it closes to 1e-12 after the frozen preparation (LOGBOOK.md entry
    26, decision 1): the records of the block `records` (closed as generated) and those records of
    the block `not_closed` that the frozen preparation's own refinement brought to the bound
    (label row with closure_state "closed_by_preparation").

    Each row is a dict:
        record                 the record AS STORED in the list file, unchanged (for a record
                               closed by the preparation this is the generated state, whose
                               closure error is above the bound; the frozen preparation of the
                               later stage refines it again, by the same frozen code)
        closed_by_preparation  True for a record of the block `not_closed`
        closure_generated      closure error of the stored record
        closure_after_preparation   closure error of the state that the frozen preparation used

    Refused unless the list file has the SHA-256 `sha256`, and unless the label file has the
    SHA-256 `labels_sha256` (when None: the one that LISTS_SHA256.txt states for the label file).
    Refused when a label row is not the row of the stored record. Nothing is computed here."""
    p = list_path(key, kind)
    have = F.sha256_file(p)
    if have != sha256:
        raise RuntimeError("REFUSED: %s has SHA-256 %s, not %s" % (p, have, sha256))
    lp = labels_file(key, kind)
    want = labels_sha256 if labels_sha256 is not None else registered_sha256(lp)
    if want is None:
        raise RuntimeError("REFUSED: no SHA-256 given or registered in LISTS_SHA256.txt for %s" % lp)
    have = F.sha256_file(lp)
    if have != want:
        raise RuntimeError("REFUSED: %s has SHA-256 %s, not %s" % (lp, have, want))
    snap = load(key, kind)
    rows = F.read_jsonl(lp)
    if [r["id"] for r in rows] != [c["id"] for c in snap["candidates"]]:
        raise RuntimeError("REFUSED: the label file of %s %s does not list the candidates of the list file" % (key, kind))
    recs = {r["id"]: r for r in snap["records"] + snap["not_closed"]}
    out = []
    for c, r in zip(snap["candidates"], rows):
        cs = r.get("closure_state")
        if c["state"] != r["state"] or (c["state"] == "closed") != (cs == "closed_as_generated") \
                or (c["state"] == "not_built") != (cs == "not_built"):
            raise RuntimeError("REFUSED: state of %s in the label file is not that of the list file" % c["id"])
        if cs not in ("closed_as_generated", "closed_by_preparation"):
            continue
        rec = recs[c["id"]]
        if r.get("record_sha256") != F.sha256_text(F.dump_compact(rec)):
            raise RuntimeError("REFUSED: the label row of %s is not of the stored record" % c["id"])
        if r.get("status") == "ok" and r.get("meets_closure_bound") is not True:
            raise RuntimeError("REFUSED: %s is served and does not meet the closure bound" % c["id"])
        out.append({"record": rec, "closed_by_preparation": bool(cs == "closed_by_preparation"),
                    "closure_generated": rec["given"]["closure_full_period"],
                    "closure_after_preparation": r.get("closure_used")})
    return out


def records_checked(key, kind, sha256, labels_sha256=None):
    """The records of a stored list that are USED, in draw order: closed as generated, or closed by
    the frozen preparation (see `served_checked`, which gives the same records with the flag
    `closed_by_preparation`). Each record is the stored one, unchanged. Refused unless the list
    file and the label file have the stated SHA-256 (results/131_round4_families/LISTS_SHA256.txt).
    For a pipeline that must serve the stored copy and never build the records again."""
    return [s["record"] for s in served_checked(key, kind, sha256, labels_sha256)]
