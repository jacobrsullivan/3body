"""Experiment 110: the deterministic selection rules of the round-3 sets.

STATUS ON 26 DECEMBER 2026: DEVELOPMENT PHASE. Nothing here is frozen. This module reads, of an
orbit of a test set, only its id, its masses, its starting state and, for a generated family, the
three family parameters from which the generator built the record (and, for the opened family,
the rung-0 label that opening 1 stored for every orbit of the family, from which the list of set
A was drawn). It integrates nothing. It never prints an orbit id.

One entry of the config key `sets` describes one set. Kinds:

    opened_family_stratified   set A. The exclusion scan and the seeded draw of
                               experiments/102_round3_sets/s01_A_sampling.py are run again here
                               (`rerun_A`: a copy of its steps 1 to 3), so that every orbit named
                               in any result file up to now is excluded. The rebuilt candidate
                               file must have the SHA-256 written in the config; if it has not,
                               the reason is worked out and the new list is written beside the old.
    candidate_walk             sets D and C2. A list of candidates in draw order (a file with a
                               SHA-256 in the config). Stage 1 of r3_run.py walks it.
                               `draw_C2` writes the list of C2 (seed 20261229).
    generated_walk             sets L, H and U. The candidates are the records returned by a
                               generator module, in list order, after every candidate with the
                               parameters of an entry of the set's exclusion list is dropped
                               (`generated_entries`). For hier114 and hpro114 the generator
                               must serve its stored snapshot of the records.
    development_list           rehearsal only: named development orbits. Each must be a row of
                               results/104_dev_master/dev_orbits.parquet and must not be a
                               candidate of a test set.
    development_walk           rehearsal only: the walk of `candidate_walk` on named development
                               orbits.
    development_generated_list, development_generated_walk
                               rehearsal only: named development orbits of a generated family,
                               read from the stored preparation rows of experiments 113 and 116
                               (fields `work` and `given`). An id of a test list is refused, and
                               so is every id of the family hpro114 (decision U4: nothing is
                               computed on that family before the freeze).

Terms. Linearly stable / linearly unstable: verdict of labeller A (src/rfi/labels.py); the codes
`stable`, `unstable`, `undecided` in files are that labeller's codes. Stratum: a band of the
signed linear-stability margin (PROTOCOL.md section 7): st1 to st4 linearly stable, un1 to un5
linearly unstable. Grid step: 0.001 in m1 or m2 of the opened family.
"""
from __future__ import annotations

import collections
import json
import math
import re
import zlib

import numpy as np

import r3_lib as RL
from r3_lib import ROOT

SETS_DIR = RL.RESULTS / "sets"
RUN080 = ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445"
MASTER = ROOT / "results" / "104_dev_master" / "dev_orbits.parquet"

ID_PATTERNS = {
    "liliao_large/nonhier135445": rb"liliao_large:nonhier135445:\d\.\d{3}_\d\.\d{3}",
    "liliao_large/roadmap_case1": rb"liliao_large:roadmap_case1:\d+\.\d{4}_\d+\.\d{4}",
    "liliao_large/roadmap_case2": rb"liliao_large:roadmap_case2:\d+\.\d{4}_\d+\.\d{4}",
}

# ---- set A: constants of experiments/102_round3_sets/s01_A_sampling.py and r3lib.py (copied) ----
A_FAMILY = "liliao_large:nonhier135445"
A_LIST_MAX = 512
A_WHOLE_FAMILY = ("labels.jsonl", "flags.json", "hboundary_predictions.npz", "hboundary.json",
                  "family_labels.npz", "flag_undecided.csv")
A_OWN = "102_round3_sets"
A_STRATA_ORDER_NOTE = "st1, st2, st3, st4, un1, un2, un3, un4, un5, undecided"


# ---------------------------------------------------------------------------------------------
# helpers (copies of experiments/102_round3_sets/r3lib.py and of the frozen lockbox_lib.py)
# ---------------------------------------------------------------------------------------------
def stratum_of(margin, strata):
    """Copy of lockbox_lib.stratum_of."""
    if margin is None or not math.isfinite(margin) or margin == 0.0:
        return None
    for s in strata:
        lo, hi = s["lo"], s["hi"]
        ok_lo = True if lo is None else (margin >= lo if s["lo_closed"] else margin > lo)
        ok_hi = True if hi is None else (margin <= hi if s["hi_closed"] else margin < hi)
        if ok_lo and ok_hi:
            return s["name"]
    return None


def stable_rng(seed, text, *ints):
    """Copy of lockbox_lib.stable_rng: a generator that depends only on (seed, text, ints)."""
    return np.random.default_rng(np.random.SeedSequence([int(seed), zlib.crc32(str(text).encode())]
                                                        + [int(i) for i in ints]))


def quantiles(x, qs=(0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0)):
    x = np.asarray([v for v in x if v is not None and math.isfinite(v)], dtype=float)
    if x.size == 0:
        return None
    return {("q%02d" % round(100 * q)): float(np.quantile(x, q)) for q in qs} | {"n": int(x.size)}


def scan_ids(path, regex):
    """Every match of a compiled bytes pattern in a file, read in pieces of 16 MiB."""
    ids = set()
    with open(path, "rb") as f:
        tail = b""
        while True:
            buf = f.read(1 << 24)
            if not buf:
                break
            buf = tail + buf
            ids.update(m.group(0).decode() for m in regex.finditer(buf))
            tail = buf[-64:]
    return ids


def scan_results(regex, n_family, skip_folders=(), skip_files=(), whole_family_names=()):
    """Text search of every file under results/ for ids of one family.
    Returns (rows, named, skipped): rows = [{"file", "ids": set}] for files that name at least one
    id; `named` = union; `skipped` = files not counted (a name of whole_family_names, or a file
    that names more than half of the family: a row for every orbit is not a use of an orbit).
    Folders of skip_folders (names directly under results/) and files of skip_files (paths
    relative to the campaign folder) are not opened."""
    rows, named, skipped = [], set(), []
    for d in sorted(x for x in (ROOT / "results").iterdir() if x.is_dir() and x.name not in set(skip_folders)):
        for p in sorted(d.rglob("*")):
            if not p.is_file():
                continue
            rel = str(p.relative_to(ROOT))
            if rel in set(skip_files):
                continue
            if p.name in whole_family_names:
                skipped.append(rel)
                continue
            ids = scan_ids(p, regex)
            if len(ids) > n_family // 2:
                skipped.append(rel + f" (names {len(ids)} ids)")
                continue
            if ids:
                rows.append({"file": rel, "ids": ids})
                named |= ids
    return rows, named, skipped


def grid(oid):
    a, b = oid.rsplit(":", 1)[1].split("_")
    return int(round(float(a) * 1000)), int(round(float(b) * 1000))


def block(oid, m1_edges=(0.9, 1.0), m2_edges=(0.95,)):
    a, b = grid(oid)
    return f"b{int(np.searchsorted(m1_edges, a / 1000, side='right'))}{int(np.searchsorted(m2_edges, b / 1000, side='right'))}"


def pair_close(ids, k=2):
    if len(ids) < 2:
        return 0
    g = np.array([grid(o) for o in ids])
    d = np.abs(g[:, None, :] - g[None, :, :]).max(axis=2)
    np.fill_diagonal(d, 10 ** 6)
    return int((d.min(axis=1) <= k).sum())


#: id prefixes of the candidates of the generated test lists (lagrange_family.test_list,
#: unseen_family.test_list, unseen_family_pro.test_list) and of the family that stays blind
GENERATED_TEST_PREFIXES = ("lag111-T", "hier114-T", "hpro114-T")
BLIND_FAMILY_PREFIXES = ("hpro114",)


def is_test_or_blind_id(oid) -> bool:
    """True for an id of a generated test list and for every id of the blind family hpro114
    (pilot orbits and grid points included)."""
    oid = str(oid)
    return oid.startswith(GENERATED_TEST_PREFIXES) or oid.startswith(BLIND_FAMILY_PREFIXES)


def test_candidate_ids(cfg_sets=None):
    """Ids named in the candidate files of the test sets (A and D of experiment 102, and C2 of this
    experiment if it exists). The files are searched as text for id strings; nothing else of them
    is parsed here. Used only to assert that a development orbit is not a test orbit."""
    files = [ROOT / "results/102_round3_sets/A_candidates.json", ROOT / "results/102_round3_sets/D_candidates.json",
             SETS_DIR / "C2_candidates.json", SETS_DIR / "A_candidates_rerun.json"]
    ids = set()
    for p in files:
        if p.exists():
            ids |= set(re.findall(r'"((?:liliao_large|hristov)[:\-][A-Za-z0-9_:\-]*[0-9._]+)"', p.read_text()))
    return ids


# ---------------------------------------------------------------------------------------------
# set A: steps 1 to 3 of experiments/102_round3_sets/s01_A_sampling.py, run again
# ---------------------------------------------------------------------------------------------
def rerun_A(sc, skip_folders=None):
    """Rebuild A_exclusions and A_candidates exactly as s01_A_sampling.py does, with the scan
    extended to every folder under results/ that exists now, this experiment's own folders left
    out (`exclusion_scan.skip_folders` of the set config). Returns (candidates object, exclusions
    object). The candidates object is, key for key, the object that s01 writes."""
    RL.require_sealed()
    from rfi_r3 import catalog_round3 as cat3
    skip = tuple(skip_folders if skip_folders is not None else sc["exclusion_scan"]["skip_folders"])
    assert A_OWN in skip, "the folder of experiment 102 holds the candidate list itself and must be skipped"
    regex = re.compile(ID_PATTERNS["liliao_large/nonhier135445"])
    cfg080 = json.loads((RUN080 / "config_used.json").read_text())["config"]
    strata = cfg080["sample"]["strata"]
    names = [s["name"] for s in strata] + ["undecided"]
    sample_file = json.loads((RUN080 / "sample.json").read_text())
    sample = sample_file["sample"]
    sampled = {s["id"] for s in sample}
    lab = {}
    with open(cat3.OPENED_LABELS) as f:
        for line in f:
            r = json.loads(line)
            lab[r["id"]] = {"verdict": r["verdict"], "margin": r["margin"], "nsteps": r.get("nsteps"),
                            "cpu_seconds": r.get("cpu_seconds")}

    def sampling_stratum(row):
        v = row["verdict"]
        if v == "undecided":
            return "undecided"
        if v not in ("stable", "unstable"):
            return None
        return stratum_of(row["margin"], strata)

    by = collections.defaultdict(list)
    for oid, row in lab.items():
        s = sampling_stratum(row)
        if s:
            by[s].append(oid)
    pop = {n: len(by[n]) for n in names}

    # ---- check: reproduce the frozen draw of the 417 orbits
    def n_for(name):
        over = cfg080["sample"].get("n_per_stratum_override") or {}
        if name in over:
            return int(over[name])
        kind = "undecided" if name == "undecided" else ("stable" if name.startswith("st") else "unstable")
        return int(cfg080["sample"]["n_per_stratum"][kind])
    redraw = {}
    for i, name in enumerate(names):
        ids = sorted(by[name])
        take = min(n_for(name), len(ids))
        rng = stable_rng(cfg080["seed"], A_FAMILY, i)
        redraw[name] = [ids[j] for j in rng.choice(len(ids), take, replace=False)] if take else []
    stored = collections.defaultdict(list)
    for s in sorted(sample, key=lambda s: s["draw"]):
        stored[s["stratum_sampling"]].append(s["id"])
    check = {"population_equals_sample_json": pop == sample_file["population"],
             "frozen_draw_reproduced": all(redraw[n] == stored[n] for n in names),
             "n_redrawn": int(sum(len(v) for v in redraw.values()))}
    if not (check["population_equals_sample_json"] and check["frozen_draw_reproduced"]):
        raise SystemExit(f"check failed: {check}")

    # ---- exclusion list
    rows, excl, skipped = scan_results(regex, len(lab), skip_folders=skip, whole_family_names=A_WHOLE_FAMILY)
    per_file = [{"file": r["file"], "ids_named": len(r["ids"]), "not_among_the_417": len(r["ids"] - sampled)} for r in rows]
    scan_dirs = sorted("results/" + d.name for d in (ROOT / "results").iterdir() if d.is_dir() and d.name not in skip)
    excl = set(excl) | sampled
    unknown = sorted(i for i in excl if i not in lab)
    excl_in_family = sorted(i for i in excl if i in lab)
    not_sampled = sorted(set(excl_in_family) - sampled)
    excl_by_stratum = collections.Counter(sampling_stratum(lab[i]) for i in excl_in_family)
    extra_by_stratum = collections.Counter(sampling_stratum(lab[i]) for i in not_sampled)
    exclusions = {
        "status": "development-phase design work; no outcome of an unsampled orbit was computed",
        "rule": "every id of the family (pattern liliao_large:nonhier135445:d.ddd_d.ddd) found in a file under "
                + "results/ (every experiment folder except results/" + ", results/".join(skip) + "), except files named "
                + ", ".join(A_WHOLE_FAMILY)
                + " (one row per orbit of the family: labels, flags, predictions), plus the 417 ids of sample.json",
        "folders_scanned": scan_dirs, "folders_skipped": list(skip), "files_with_ids": per_file,
        "files_not_scanned_whole_family": skipped,
        "n_excluded": len(excl_in_family), "n_sampled_in_opening_1": len(sampled),
        "n_excluded_not_among_the_417": len(not_sampled),
        "ids_found_that_are_not_family_records": unknown,
        "excluded_by_stratum": dict(excl_by_stratum), "excluded_not_among_the_417_by_stratum": dict(extra_by_stratum),
        "excluded_ids": excl_in_family}

    # ---- strata of the remaining orbits, the seeded order, the proposed sample
    proposed, guard_a, spacing_a = sc["orbits_per_stratum"], int(sc["guard_grid_steps"]), int(sc["spacing_grid_steps"])
    exempt = tuple(sc["guard_not_applied_to"])
    seed, stream = int(sc["seed"]), sc["stream_text"]
    dev_grid = np.array([grid(i) for i in sorted(sampled)])
    excl_set = set(excl_in_family)
    out_strata = {}
    taken = []
    for i, name in enumerate(names):
        ids = sorted(o for o in by[name] if o not in excl_set)
        rng = stable_rng(seed, stream, i)
        order = [ids[j] for j in rng.permutation(len(ids))] if ids else []
        g = np.array([grid(o) for o in order]).reshape(-1, 2)
        dist = (np.abs(g[:, None, :] - dev_grid[None, :, :]).max(axis=2).min(axis=1) if len(order) else np.array([]))
        guard = {f"at_least_{k}_grid_steps_from_every_sampled_orbit": int((dist >= k).sum()) for k in (1, 2, 3, 5)}
        rows_ = [{"draw": k, "id": o, "margin": lab[o]["margin"], "verdict_rung0": lab[o]["verdict"],
                  "label_nsteps": lab[o]["nsteps"], "grid_steps_to_nearest_orbit_of_the_417": int(dist[k])}
                 for k, o in enumerate(order[:A_LIST_MAX])]
        n_take = proposed.get(name, 0)
        ok = [k for k in range(len(order)) if name in exempt or dist[k] >= guard_a]
        chosen = []
        for k in ok:
            if len(chosen) == n_take:
                break
            gk = grid(order[k])
            if name not in exempt and any(max(abs(gk[0] - c[0]), abs(gk[1] - c[1])) < spacing_a for c in taken):
                continue
            chosen.append(order[k]); taken.append(gk)
        if len(chosen) < n_take:
            raise SystemExit(f"{name}: only {len(chosen)} orbits pass the guard and the spacing, {n_take} wanted")
        m = np.array([lab[o]["margin"] for o in order], dtype=float)
        ns = np.array([lab[o]["nsteps"] or np.nan for o in order], dtype=float)
        out_strata[name] = {
            "text": next((s["text"] for s in strata if s["name"] == name), "undecided at rung 0 (double precision)"),
            "population_family": pop[name], "excluded": int(excl_by_stratum.get(name, 0)),
            "eligible": len(order), "eligible_by_guard_distance": guard,
            "margin_quantiles_eligible": quantiles(m), "label_nsteps_quantiles_eligible": quantiles(ns),
            "proposed_n": n_take, "guard_applied": name not in exempt,
            "eligible_passing_the_guard": len(ok),
            "proposed_sample": chosen,
            "proposed_sample_draw_positions": [order.index(o) for o in chosen],
            "proposed_sample_margin_quantiles": quantiles([lab[o]["margin"] for o in chosen]) if chosen else None,
            "proposed_sample_blocks": dict(collections.Counter(block(o) for o in chosen)),
            "proposed_sample_orbits_within_2_grid_steps_of_another_proposed_orbit": pair_close(chosen),
            "n_listed": len(rows_), "candidates_in_draw_order": rows_}
    candidates = {
        "status": "development-phase proposal for round 3; not frozen; no outcome of a listed orbit was computed",
        "family": "liliao_large/nonhier135445 (opened in opening 1)", "n_family": len(lab),
        "labels_file": "results/080_lockbox/liliao_large__nonhier135445/labels.jsonl (rung 0, double precision)",
        "strata_definition": "PROTOCOL.md section 7 / experiments/080_lockbox/config_lockbox.json key sample.strata; "
                             "the stratum of an orbit is that of its rung-0 margin when its rung-0 verdict is decided, "
                             "'undecided' otherwise",
        "seed": seed, "stream_text": stream,
        "order_rule": "per stratum i (position in the list st1, st2, st3, st4, un1, un2, un3, un4, un5, undecided): "
                      "sort the eligible ids as strings; rng = numpy.random.default_rng(numpy.random.SeedSequence("
                      "[seed, zlib.crc32(stream_text), i])); order = ids[rng.permutation(len(ids))]. A sample of n "
                      "orbits of a stratum is the first n of its order.",
        "exclusion_file": "results/102_round3_sets/A_exclusions.json", "n_excluded": len(excl_in_family),
        "proposal": {"orbits_per_stratum": proposed, "guard_grid_steps": guard_a, "spacing_grid_steps": spacing_a,
                     "guard_not_applied_to": list(exempt),
                     "rule": "strata in the order st1, st2, st3, st4, un1, ..., un5; per stratum walk the draw order and take an orbit "
                             "when (i) its distance to the nearest of the 417 orbits sampled in opening 1 is at least guard_grid_steps "
                             "and (ii) its distance to every orbit already taken, of any stratum, is at least spacing_grid_steps, until n "
                             "orbits are taken. Distance: the larger of |m1 - m1'| and |m2 - m2'|, in units of 0.001. Neither condition "
                             "in the strata named in guard_not_applied_to (all eligible orbits of st2 are taken).",
                     "n_orbits": int(sum(proposed.values()))},
        "checks": check, "list_max_per_stratum": A_LIST_MAX, "strata": out_strata}
    return candidates, exclusions


def json_text(obj):
    """The bytes that r3lib.write_json of experiment 102 writes for an object."""
    return json.dumps(obj, indent=1, default=RL._default) + "\n"


def build_A(sc, write=True):
    """Run the exclusion logic again, compare the rebuilt candidate file with the SHA-256 of the
    config, and return the entries of set A. When the SHA-256 differs the reason is put into
    `info["why_changed"]` and the new list is written beside the old one; the entries are then
    those of the NEW list and `info["unchanged"]` is False (r3_run.py refuses to go on in that
    case unless the config is changed)."""
    import hashlib
    cand, excl = rerun_A(sc)
    text = json_text(cand)
    sha = hashlib.sha256(text.encode()).hexdigest()
    old_file = ROOT / sc["candidates_file"]
    info = {"candidates_file": sc["candidates_file"], "sha256_expected": sc["candidates_sha256"],
            "sha256_of_the_stored_file": RL.sha256(old_file), "sha256_of_the_rerun": sha,
            "unchanged": bool(sha == sc["candidates_sha256"] == RL.sha256(old_file)),
            "n_excluded_rerun": excl["n_excluded"], "n_excluded_not_among_the_417_rerun": excl["n_excluded_not_among_the_417"],
            "folders_scanned": len(excl["folders_scanned"]), "folders_skipped": excl["folders_skipped"],
            "files_with_ids": len(excl["files_with_ids"])}
    if not info["unchanged"]:
        old = json.loads(old_file.read_text())
        old_ex_file = ROOT / "results/102_round3_sets/A_exclusions.json"
        old_ex = set(json.loads(old_ex_file.read_text())["excluded_ids"]) if old_ex_file.exists() else set()
        new_ex = set(excl["excluded_ids"])
        added = new_ex - old_ex
        why = {"ids_newly_excluded": len(added), "ids_no_longer_excluded": len(old_ex - new_ex),
               "files_that_name_a_newly_excluded_id": [], "strata_whose_proposed_sample_changed": []}
        regex = re.compile(ID_PATTERNS["liliao_large/nonhier135445"])
        for row in excl["files_with_ids"]:
            if row["not_among_the_417"]:
                n_new = len(scan_ids(ROOT / row["file"], regex) & added)
                if n_new:
                    why["files_that_name_a_newly_excluded_id"].append({"file": row["file"], "newly_excluded_ids_named": n_new})
        for name, s in cand["strata"].items():
            if s["proposed_sample"] != old["strata"][name]["proposed_sample"]:
                why["strata_whose_proposed_sample_changed"].append(
                    {"stratum": name, "proposed_orbits_that_differ": len(set(s["proposed_sample"]) ^ set(old["strata"][name]["proposed_sample"]))})
        info["why_changed"] = why
    if write:
        SETS_DIR.mkdir(parents=True, exist_ok=True)
        (SETS_DIR / "A_candidates_rerun.json").write_text(text)
        RL.write_json(SETS_DIR / "A_exclusions_rerun.json", excl)
    from rfi_r3 import catalog_round3 as cat3
    lab = cat3.opened_family_labels()
    entries, k = [], 0
    for name, s in cand["strata"].items():
        for oid, pos in zip(s["proposed_sample"], s["proposed_sample_draw_positions"]):
            entries.append({"id": oid, "lin_seed_index": k, "stratum": name, "draw_position_in_stratum": int(pos),
                            "stored_label": {"verdict": lab[oid]["verdict"], "margin": lab[oid]["margin"]}})
            k += 1
    info["n_entries"] = len(entries)
    info["entries_by_stratum"] = dict(collections.Counter(e["stratum"] for e in entries))
    info["entries_by_stored_verdict"] = dict(collections.Counter(str(e["stored_label"]["verdict"]) for e in entries))
    return entries, info


# ---------------------------------------------------------------------------------------------
# sets D and C2: candidate lists in draw order
# ---------------------------------------------------------------------------------------------
def read_candidate_file(sc):
    """Candidates of a `candidate_walk` set, in draw order, from the file of the config, after its
    SHA-256 was checked. Entries: id, lin_seed_index = position in the list."""
    f = ROOT / sc["candidates_file"]
    if not f.exists():
        raise SystemExit(f"REFUSED: candidate file {sc['candidates_file']} does not exist")
    sha = RL.sha256(f)
    if sc.get("candidates_sha256") in (None, "", "TO_BE_SET"):
        raise SystemExit(f"REFUSED: the config holds no SHA-256 for {sc['candidates_file']} (the file has {sha})")
    if sha != sc["candidates_sha256"]:
        raise SystemExit(f"REFUSED: {sc['candidates_file']} has SHA-256 {sha}, the config says {sc['candidates_sha256']}")
    ids = json.loads(f.read_text())["candidates_in_draw_order"]
    return [{"id": i, "lin_seed_index": k} for k, i in enumerate(ids)], {"candidates_file": sc["candidates_file"],
                                                                         "sha256": sha, "n_candidates": len(ids)}


def check_candidates_not_named(sc, family_key, ids):
    """How many candidates of a list are named in a result file (must be 0 for a fresh set)."""
    regex = re.compile(ID_PATTERNS[family_key])
    sk = sc.get("exclusion_scan") or {}
    rows, named, skipped = scan_results(regex, int(sc["n_family"]), skip_folders=sk.get("skip_folders", ()),
                                        skip_files=sk.get("skip_files", ()))
    hit = set(ids) & named
    return {"candidates": len(ids), "candidates_named_in_a_result_file": len(hit),
            "files_that_name_a_candidate": sorted(r["file"] for r in rows if r["ids"] & hit),
            "files_with_ids": len(rows), "whole_family_files_not_counted": skipped}


def draw_C2(sc, write=True):
    """The seeded draw of set C2 (liliao_large/roadmap_case2), by the rule of set D:
    every record id of the family named in a file under results/ is excluded (files that name more
    than half of the family are not counted and are listed; this experiment's own folder is not
    scanned), and so is every record with the same orbit as one of them
    (data/derived/orbit_index.parquet, column orbit_id). The eligible ids, sorted as strings, are
    put in the order of numpy.random.default_rng(SeedSequence([seed, crc32(stream_text), 0]))
    .permutation; the first record of each orbit is kept; the first `list_max` are listed.
    Only ids are read: no label, no starting state. Returns (candidates object, exclusions object)."""
    RL.require_sealed()
    import pandas as pd
    from rfi_r3 import catalog_round3 as cat3
    source, subset = sc["source"], sc["subset"]
    if cat3.tier(source, subset) != "dev":
        raise SystemExit("REFUSED: C2 must be a development-tier subset")
    ids = sorted(r["id"] for r in cat3.load(source, subset))
    ix = pd.read_parquet(ROOT / sc["orbit_index"], columns=["record_id", "subset", "is_view", "orbit_id"])
    ix1 = ix[(ix.subset == subset) & (~ix.is_view)]
    oid = dict(zip(ix1.record_id, ix1.orbit_id))
    regex = re.compile(ID_PATTERNS[f"{source}/{subset}"])
    sk = sc.get("exclusion_scan") or {}
    rows, named, whole = scan_results(regex, len(ids), skip_folders=sk.get("skip_folders", ()),
                                      skip_files=sk.get("skip_files", ()))
    named &= set(ids)
    bad_orbits = {oid[i] for i in named if i in oid}
    same_orbit = sorted(i for i in ids if i not in named and oid.get(i) in bad_orbits)
    elig = [i for i in ids if i not in named and oid.get(i) not in bad_orbits]
    rng = stable_rng(int(sc["seed"]), sc["stream_text"], 0)
    order = [elig[j] for j in rng.permutation(len(elig))]
    seen, out_order = set(), []
    for i in order:
        key = oid.get(i, i)
        if key in seen:
            continue
        seen.add(key); out_order.append(i)
        if len(out_order) == int(sc["list_max"]):
            break
    cand = {
        "status": "development-phase proposal; development-tier family; nothing was computed on a listed orbit and no "
                  "label of a listed orbit was read: the draw uses record ids and the orbit index only",
        "family": f"{source}/{subset}", "n_records": len(ids), "seed": int(sc["seed"]), "stream_text": sc["stream_text"],
        "exclusion": "every record id of the family named in a file under results/ (any experiment except the folders "
                     + ", ".join(sk.get("skip_folders", ())) + "; files that name more than half of the family are not "
                     "counted and are listed), and every record with the same orbit_id (data/derived/orbit_index.parquet) "
                     "as one of them",
        "exclusion_file": "results/110_round3_test/sets/C2_exclusions.json",
        "n_ids_named": len(named), "n_records_of_the_same_orbit_as_a_named_record": len(same_orbit), "n_eligible": len(elig),
        "order_rule": "sorted eligible ids -> numpy.random.default_rng(SeedSequence([seed, crc32(stream_text), 0])).permutation; "
                      "walk the order and keep the first record of each orbit_id; the first list_max are listed. Stage 1 of "
                      "r3_run.py walks this list and takes an orbit when its stored rung-0 label is 'stable' (linearly stable), "
                      "its preparation is ok and it is in scope, until the wanted number is reached.",
        "list_max": int(sc["list_max"]), "n_listed": len(out_order), "candidates_in_draw_order": out_order}
    excl = {"status": cand["status"], "family": cand["family"],
            "files_with_ids": [{"file": r["file"], "ids_named": len(r["ids"])} for r in rows],
            "whole_family_files_not_counted": whole, "folders_skipped": list(sk.get("skip_folders", ())),
            "n_ids_named": len(named), "named_ids": sorted(named),
            "records_of_the_same_orbit_as_a_named_record": same_orbit,
            "orbit_index": sc["orbit_index"], "orbit_index_sha256": RL.sha256(ROOT / sc["orbit_index"])}
    if write:
        SETS_DIR.mkdir(parents=True, exist_ok=True)
        (SETS_DIR / "C2_candidates.json").write_text(json_text(cand))
        RL.write_json(SETS_DIR / "C2_exclusions.json", excl)
    return cand, excl


# ---------------------------------------------------------------------------------------------
# development orbits (rehearsal)
# ---------------------------------------------------------------------------------------------
def development_entries(sc):
    """Entries of a rehearsal set. Every id must be a row of the development master table for the
    named development set, and must not be a candidate of a test set. The seed index of L is the
    orbit's position in the full list of its development set (column index_in_set), so that the
    rehearsal can be compared with the stored development values."""
    import pandas as pd
    df = pd.read_parquet(MASTER, columns=["set", "orbit_id", "index_in_set", "n_final", "n_half", "stratum"])
    df = df[df["set"] == sc["development_set"]].set_index("orbit_id")
    banned = test_candidate_ids()
    # Added 26 December 2026 (review finding code-7): the master table holds linearly stable orbits
    # only. A rehearsal of the opened family may also name orbits that opening 1 sampled and
    # measured and that the master table leaves out (the 276 linearly unstable ones): development
    # data since round 3 opened. They are taken from the sample file of opening 1.
    sampled = {}
    if sc.get("also_sampled_by_opening_1"):
        if (sc.get("source"), sc.get("subset")) != ("liliao_large", "nonhier135445"):
            raise SystemExit("REFUSED: also_sampled_by_opening_1 is for a rehearsal on the opened family only")
        for k, e in enumerate(json.loads((RUN080 / "sample.json").read_text())["sample"]):
            sampled[e["id"]] = (k, e.get("stratum"))
    entries = []
    for oid in sc["orbit_ids"]:
        if oid in banned:
            raise SystemExit("REFUSED: a rehearsal orbit is listed as a candidate of a test set")
        if oid in df.index:
            entries.append({"id": oid, "lin_seed_index": int(df.loc[oid, "index_in_set"]), "stratum": df.loc[oid, "stratum"]})
        elif oid in sampled:
            entries.append({"id": oid, "lin_seed_index": int(sampled[oid][0]), "stratum": sampled[oid][1]})
        else:
            raise SystemExit(f"REFUSED: a rehearsal orbit is not a development orbit of set {sc['development_set']}")
    return entries, {"development_set": sc["development_set"], "n_entries": len(entries),
                     "entries_from_the_sample_of_opening_1_outside_the_master_table": int(sum(e["id"] not in df.index for e in entries)),
                     "test_candidate_ids_checked_against": len(banned)}


# ---------------------------------------------------------------------------------------------
# reported comparator NN: the measured radius of the nearest measured development orbit
# (review finding leakage-3; catalogue sets A, D and C2, whose orbits lie on a mass grid)
# ---------------------------------------------------------------------------------------------
NN_NEAR, NN_FAR = "near (at most 10 grid steps)", "far (more than 10 grid steps)"


def id_key(oid):
    """A short fingerprint of an orbit id (the reference table of NN names no id in plain text)."""
    import hashlib
    return hashlib.sha256(str(oid).encode()).hexdigest()[:12]


def masses_of_id(oid):
    """(mass of body 1, mass of body 2) as the id of a catalogue record of A, D or C2 spells them."""
    a, b = str(oid).rsplit(":", 1)[1].split("_")
    return float(a), float(b)


_NN_CACHE = {}


def nn_reference(cfg):
    """The table behind comparator NN, checked against the SHA-256 of the config: per test set the
    grid steps of the family and, for every development orbit of the family with a measured
    radius inside its ladder, [mass 1, mass 2, measured rho_50, fingerprint of the id]. Written
    before the freeze from development data only (r3_dev_checks.py nn)."""
    nn = (cfg["candidates"].get("reported_no_bar") or {}).get("NN")
    if not nn:
        return None
    key = (nn["file"], nn["sha256"])
    if key not in _NN_CACHE:
        f = ROOT / nn["file"]
        if not f.exists():
            raise SystemExit(f"REFUSED: the reference table of comparator NN, {nn['file']}, does not exist")
        if RL.sha256(f) != nn["sha256"]:
            raise SystemExit(f"REFUSED: {nn['file']} does not have the SHA-256 written in the config")
        _NN_CACHE[key] = json.loads(f.read_text())
    return _NN_CACHE[key]


def nearest_development_orbit(cfg, sc, oid):
    """Columns of comparator NN for one orbit of a catalogue set, from its id alone: the distance
    in grid steps (the larger of the two mass differences, each divided by the grid step of the
    family) to the nearest development orbit of the family with a measured radius inside its
    ladder, that orbit's measured rho_50, and the stratum "near" / "far" (more than
    `far_above_grid_steps` steps). Ties: the smaller sum of the two step differences, then the
    smaller mass of body 1, then of body 2. A development orbit with the id of the orbit itself is
    left out (a rehearsal runs on development orbits). {} for a set without the key NN_key."""
    key = sc.get("NN_key")
    ref = nn_reference(cfg) if key else None
    if not key or ref is None:
        return {}
    fam = ref["sets"][key]
    step = [float(v) for v in fam["grid_step"]]
    m1, m2 = masses_of_id(oid)
    me = id_key(oid)
    best = None
    for a, b, r50, fid in fam["orbits"]:
        if fid == me:
            continue
        d1, d2 = abs(a - m1) / step[0], abs(b - m2) / step[1]
        cand = (round(max(d1, d2), 6), round(d1 + d2, 6), a, b, r50)
        if best is None or cand < best:
            best = cand
    if best is None:
        return {}
    far = float(ref["far_above_grid_steps"])
    return {"NN": float(best[4]), "NN_grid_steps": float(best[0]), "NN_band": NN_FAR if best[0] > far else NN_NEAR}


# ---------------------------------------------------------------------------------------------
# generated families: sets L, H, U (decision U3) and their development stand-ins
# ---------------------------------------------------------------------------------------------
def family_parameters(sc, rec):
    """{name: value} of the three family parameters of one record, read from its field `given`
    with the keys of the set config (`parameters.given_keys`). These are the numbers from which
    the generator built the record; nothing is computed."""
    par = sc["parameters"]
    g = rec.get("given") or {}
    return {n: float(g[k]) for n, k in zip(par["names"], par["given_keys"])}


def read_exclusion_list(sc):
    """(rows, info) of the exclusion list of a generated set: a file written by the development
    experiment of the family (columns id, three parameters, masses, origin, kept), checked against
    the SHA-256 of the config. rows: [{name: value}] in the parameter names of the set."""
    ex = sc.get("exclusion_list")
    if not ex:
        return [], None
    f = ROOT / ex["file"]
    sha = RL.sha256(f)
    if sha != ex["sha256"]:
        raise SystemExit(f"REFUSED: {ex['file']} has SHA-256 {sha}, the config says {ex['sha256']}")
    d = json.loads(f.read_text())
    cols = d["columns"]
    names = sc["parameters"]["names"]
    rows = [{n: float(r[cols.index(n)]) for n in names} for r in d["orbits"]]
    return rows, {"file": ex["file"], "sha256": sha, "n_entries": len(rows)}


def generated_entries(sc):
    """Candidates of a `generated_walk` set in draw order: the records of the generator's list,
    every candidate dropped whose three parameters equal those of an entry of the exclusion list
    (each within a relative 1e-9). The position of a candidate in the generator's list
    (`lin_seed_index`, `draw_index`) is kept, so that dropping an entry renumbers nothing.
    Returns (entries, records by id, info). Only ids, masses, starting states and the three family
    parameters are read."""
    RL.require_sealed()
    from rfi_r3 import catalog_round3 as cat3
    g = sc["generator"]
    recs_list = cat3.load_generated(g["module"], g["function"], require_snapshot=bool(g.get("snapshot_file")),
                                    snapshot_sha256=g.get("snapshot_sha256"))
    if sc.get("n_candidates_expected") is not None and len(recs_list) != int(sc["n_candidates_expected"]):
        raise SystemExit(f"REFUSED: the generator returned {len(recs_list)} records, the config says {sc['n_candidates_expected']}")
    excl, ex_info = read_exclusion_list(sc)
    names = sc["parameters"]["names"]
    ex_arr = np.array([[e[n] for n in names] for e in excl], dtype=float).reshape(-1, len(names))
    entries, recs, dropped, d_min = [], {}, 0, math.inf
    for k, r in enumerate(recs_list):
        par = family_parameters(sc, r)
        v = np.array([par[n] for n in names], dtype=float)
        if len(ex_arr):
            rel = np.max(np.abs(ex_arr - v[None, :]) / np.maximum(np.abs(v)[None, :], 1e-300), axis=1)
            d_min = min(d_min, float(rel.min()))
            if rel.min() <= 1e-9:
                dropped += 1
                continue
        entries.append({"id": r["id"], "lin_seed_index": k, "draw_index": k, **{f"par_{n}": par[n] for n in names}})
        recs[r["id"]] = r
    info = {"generator": g, "generator_sha256": RL.sha256(ROOT / g["module"]), "n_records_of_the_generator": len(recs_list),
            "exclusion_list": ex_info, "candidates_dropped_by_the_exclusion_list": dropped,
            "smallest_relative_parameter_distance_to_an_exclusion_entry": None if math.isinf(d_min) else d_min,
            "n_candidates": len(entries), "ids_unique": len({e["id"] for e in entries}) == len(entries)}
    return entries, recs, info


def band_of(value, edges, last_closed=True):
    """Label "a to b" of the band [a, b) that holds the value (the last band also holds its upper
    edge), or "outside"."""
    for i in range(len(edges) - 1):
        lo, hi = float(edges[i]), float(edges[i + 1])
        if lo <= value < hi or (last_closed and i == len(edges) - 2 and value == hi):
            return "%g to %g" % (lo, hi)
    return "outside"


def strata_from_parameters(sc, par):
    """The strata of decision U3 that follow from the family parameters alone (the stratum "large
    displacement" needs the predicted radius and is computed with the predictions, in
    r3_predict.level_shift_at). par: {name: value} or the entry of `generated_entries`.
        X_band      sets H and U: band of the nominal period ratio X (edges in the config)
        beta_band   set L: "0.08 to 0.12" (both ends included) against "rest"
    Returns the columns to add to the prediction row (the parameters themselves are added by
    r3_run.py under their own names: beta, q, e or q_in, q_out, X)."""
    st = sc.get("strata") or {}
    out = {}

    def get(name):
        return par.get(name, par.get("par_" + name))
    if "X_band_edges" in st and get("X") is not None:
        out["X_band"] = band_of(float(get("X")), st["X_band_edges"])
    if "beta_band" in st and get("beta") is not None:
        lo, hi = (float(v) for v in st["beta_band"])
        out["beta_band"] = ("%g to %g" % (lo, hi)) if lo <= float(get("beta")) <= hi else "rest"
    return out


def development_generated_entries(sc):
    """Entries and records of a rehearsal set on a generated family: the named orbits must be rows
    of the stored preparation file of the development experiment of the family (experiment 113 or
    116); the record is the field `work` of the row with its field `given`. Ids of a test list and
    every id of the blind family hpro114 are refused before a file is opened."""
    RL.require_sealed()
    bad = [i for i in sc["orbit_ids"] if is_test_or_blind_id(i)]
    if bad:
        raise SystemExit(f"REFUSED: {len(bad)} rehearsal ids belong to a test list or to the blind family hpro114. "
                         "Nothing was read.")
    rows = {}
    for f in sc["records_from"]:
        if "prograde" in str(f) or "hpro" in str(f):
            raise SystemExit("REFUSED: a file of the blind family hpro114 is named as a source of rehearsal records")
        for k, r in enumerate(RL.read_jsonl(ROOT / f)):
            rows.setdefault(r["id"], (k, r))
    entries, recs = [], {}
    for oid in sc["orbit_ids"]:
        if oid not in rows:
            raise SystemExit("REFUSED: a rehearsal orbit is not a row of the stored development preparation files")
        k, r = rows[oid]
        rec = dict(r["work"], given=dict(r.get("given") or {}), tier="generated")
        par = family_parameters(sc, rec)
        entries.append({"id": oid, "lin_seed_index": k, "draw_index": k, **{f"par_{n}": v for n, v in par.items()}})
        recs[oid] = rec
    return entries, recs, {"development_family": sc.get("development_family"), "records_from": list(sc["records_from"]),
                           "n_entries": len(entries)}


# ---------------------------------------------------------------------------------------------
# one door for r3_run.py
# ---------------------------------------------------------------------------------------------
def build_set(cfg, name):
    """(entries, records by id, info) of one set of the config. entries: dicts with id,
    lin_seed_index and, where the rule gives them, stratum and stored_label. records: the record of
    each entry in the format of rfi.catalog (id, dim, masses, q0, v0, period, relative_rotation)."""
    RL.require_sealed()
    RL.check_freeze(cfg)        # phase 'test': no list of a test set is built for a stage that computes before the freeze
    from rfi_r3 import catalog_round3 as cat3
    sc = cfg["sets"][name]
    kind = sc["kind"]
    if cfg["phase"] == RL.PHASE_TEST and kind.startswith("development"):
        raise SystemExit("REFUSED: a development set in a config of phase 'test'")
    if cfg["phase"] == RL.PHASE_DEV and not kind.startswith("development"):
        raise SystemExit("REFUSED: the rehearsal config may hold development sets only")
    if kind == "opened_family_stratified":
        entries, info = build_A(sc)
        if not info["unchanged"]:
            raise SystemExit("REFUSED: the rerun of the exclusion logic changed the candidate list of set A "
                             f"(see results/110_round3_test/sets/A_candidates_rerun.json): {info.get('why_changed')}")
        recs = {r["id"]: r for r in cat3.load(sc["source"], sc["subset"])}
    elif kind == "candidate_walk":
        entries, info = read_candidate_file(sc)
        if cat3.tier(sc["source"], sc["subset"]) != "dev":
            raise SystemExit(f"REFUSED: {name} must be a development-tier subset")
        info["not_named_check"] = check_candidates_not_named(sc, f"{sc['source']}/{sc['subset']}", [e["id"] for e in entries])
        if info["not_named_check"]["candidates_named_in_a_result_file"]:
            raise SystemExit(f"REFUSED: candidates of {name} are named in result files: "
                             f"{info['not_named_check']['files_that_name_a_candidate']}")
        recs = {r["id"]: r for r in cat3.load(sc["source"], sc["subset"])}
    elif kind == "generated_walk":
        entries, recs, info = generated_entries(sc)
    elif kind in ("development_generated_list", "development_generated_walk"):
        entries, recs, info = development_generated_entries(sc)
    elif kind in ("development_list", "development_walk"):
        entries, info = development_entries(sc)
        recs = {r["id"]: r for r in cat3.load(sc["source"], sc["subset"])}
    else:
        raise SystemExit(f"unknown set kind {kind}")
    missing = [e["id"] for e in entries if e["id"] not in recs]
    if missing:
        raise SystemExit(f"{len(missing)} entries of set {name} have no record")
    if len({e["id"] for e in entries}) != len(entries):
        raise SystemExit(f"set {name}: an id occurs twice")
    info.update({"set": name, "kind": kind, "n_entries": len(entries)})
    return entries, {e["id"]: recs[e["id"]] for e in entries}, info
