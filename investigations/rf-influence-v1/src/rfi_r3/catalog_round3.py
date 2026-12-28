"""Guarded access to catalogue data for iteration round 3 of the campaign rf-influence-v1.

Every round-3 script loads catalogue records through this module and through nothing else.

    from rfi_r3 import catalog_round3 as cat3
    recs = cat3.load("liliao_large", "roadmap_case2")          # development tier
    recs = cat3.load("liliao_large", "nonhier135445")          # the opened family, flags stripped
    labs = cat3.opened_family_labels()                         # its rung-0 labels (opening 1)

Terms
    Lock-box subset   a catalogue subset whose tier in `rfi.catalog.TIERS` is "lockbox".
    Sealed subset     a lock-box subset that no opening has used. On 25 December 2026 these are
                      `liliao_large/spatial10059`, `liliao_large/pianotrio`,
                      `liliao_planar/unequal1349`, `hristov/free24582`, `hristov/free_selfdual236`.
    Opened family     `liliao_large/nonhier135445`, used by opening 1 on 25 December 2026.
    Stability field   a field of a record whose key names a stability quantity (flag, multiplier,
                      angle, exponent, class); the list of key fragments is that of the frozen
                      `rfi.catalog._STABILITY_KEYS`.

What the module does
    1. It refuses to be imported, and every function refuses to run, while the environment
       variable RFI_UNSEAL_LOCKBOX is set to any non-empty value. Round 3 uses no opening.
    2. `load` refuses every lock-box subset other than the opened family, before anything is read.
    3. `load` returns the opened family with its stability fields stripped. It calls the frozen
       `rfi.catalog.load` (which strips them while the variable is unset), strips again with its
       own copy of the rule and then checks that no stability field is left.
    4. `opened_family_labels` reads the rung-0 labels that opening 1 stored for every orbit of the
       opened family. That file is a result of the opening (`data/SEALED_FILES.md` section 5).
    5. `load_generated` returns the records of a generator module (a family made in closed form)
       after the same stripping. Inside the campaign folder it executes only the three generator
       modules named in `GENERATOR_MODULES`, and never a module under a folder named `data` or
       `sealed`.

Why this is a new file
    Two repairs of the seal waited for a freeze (`data/SEALED_FILES.md` section 8): the frozen
    `rfi.catalog.load` accepts any non-empty value of the variable and then opens every lock-box
    subset, and `data/liliao_large/loader.py`, run as a program, prints flag counts of lock-box
    subsets. Both files belong to the first freeze and are not edited. This module makes the two
    repairs for round 3 from the outside: no value of the variable opens anything here (item 1),
    no sealed subset can be asked for (item 2), and the loader is only ever called as a function,
    never run as a program.

This module computes nothing. It never prints a record.
"""
from __future__ import annotations

import importlib.util
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

UNSEAL_VARIABLE = "RFI_UNSEAL_LOCKBOX"

#: the one lock-box subset that round 3 may load (opened by opening 1)
OPENED_FAMILY = ("liliao_large", "nonhier135445")
#: rung-0 labels of every orbit of the opened family, written by the frozen run of opening 1
OPENED_LABELS = ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445" / "labels.jsonl"
#: copy of rfi.catalog._STABILITY_KEYS (frozen file); `self_check` compares the two
STABILITY_KEYS = ("stab", "eigen", "multiplier", "linearly", "angle", "lyap", "classification",
                  "max_abs", "ln_max", "winding", "exponent")
#: tiers that this module serves without stripping
OPEN_TIERS = ("dev", "validation")
#: the generator modules that `load_generated` may execute inside the campaign folder
GENERATOR_MODULES = ("experiments/111_lagrange_rehearsal/lagrange_family.py",
                     "experiments/114_unseen_family/unseen_family.py",
                     "experiments/114_unseen_family/unseen_family_pro.py")


class SealRefusal(RuntimeError):
    """Raised when a call would touch sealed data or when the unseal variable is set."""


def refuse_if_unseal_set():
    """Stop when RFI_UNSEAL_LOCKBOX is set. Round 3 never unseals."""
    if os.environ.get(UNSEAL_VARIABLE):
        raise SealRefusal(f"REFUSED: the environment variable {UNSEAL_VARIABLE} is set. Round 3 uses no "
                          "lock-box opening; unset the variable. Nothing was loaded.")


refuse_if_unseal_set()          # at import

from rfi import catalog as _catalog  # noqa: E402  (frozen file, imported read-only)


def tier(source: str, subset: str | None) -> str:
    return _catalog.tier(source, subset or "*")


def allowed(source: str, subset: str | None) -> bool:
    """True when round 3 may load the subset: development tier, validation tier, or the opened family."""
    t = tier(source, subset)
    return t in OPEN_TIERS or (t == "lockbox" and (source, subset) == OPENED_FAMILY)


def _is_stability_key(key) -> bool:
    return any(s in str(key).lower() for s in STABILITY_KEYS)


def strip_stability_fields(rec: dict) -> dict:
    """Remove every stability field from `given` and `derived` of one record, in place."""
    for part in ("given", "derived"):
        d = rec.get(part)
        if isinstance(d, dict):
            rec[part] = {k: v for k, v in d.items() if not _is_stability_key(k)}
    return rec


def stability_keys_left(rec: dict) -> list:
    return sorted(k for part in ("given", "derived") for k in (rec.get(part) or {}) if _is_stability_key(k))


def load(source: str, subset: str | None = None):
    """Records of one subset. Development and validation tiers: as `rfi.catalog.load` returns
    them. The opened family: stability fields stripped, every record marked `sealed`. Any other
    lock-box subset, and any subset without a tier: refused before anything is read."""
    refuse_if_unseal_set()
    t = tier(source, subset)
    if t == "unassigned":
        raise SealRefusal(f"REFUSED: {source}/{subset} has no tier in rfi.catalog.TIERS. Nothing was loaded.")
    if not allowed(source, subset):
        raise SealRefusal(f"REFUSED: {source}/{subset} is a sealed lock-box subset. Round 3 may load only "
                          f"development-tier and validation-tier subsets and the opened family "
                          f"{OPENED_FAMILY[0]}/{OPENED_FAMILY[1]}. Nothing was loaded.")
    recs = _catalog.load(source, subset)
    refuse_if_unseal_set()
    if t == "lockbox":
        for r in recs:
            strip_stability_fields(r)
            r["sealed"] = True
        left = sum(1 for r in recs if stability_keys_left(r))
        if left:
            raise SealRefusal(f"REFUSED: {left} records of {source}/{subset} still hold a stability field "
                              "after stripping. Nothing is returned.")
    return recs


def opened_family_labels(path=None) -> dict:
    """{orbit id: {"verdict", "margin", "nsteps"}} for every orbit of the opened family: the
    rung-0 labels (double precision, catalogue state) that the frozen run of opening 1 stored.
    The codes `stable`, `unstable`, `undecided` are labeller A's codes for "linearly stable",
    "linearly unstable" and "not decided in double precision"."""
    refuse_if_unseal_set()
    path = pathlib.Path(path) if path is not None else OPENED_LABELS
    out = {}
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            out[r["id"]] = {"verdict": r["verdict"], "margin": r["margin"], "nsteps": r.get("nsteps")}
    return out


def load_generated(module_path, function: str = "test_list", require_snapshot: bool = False, snapshot_sha256=None):
    """Records of a family generated in closed form: `function()` of the module at `module_path`
    (a path relative to the campaign folder or absolute). The records must be in the record
    format of `rfi.catalog` (keys id, dim, masses, q0, v0, period, relative_rotation). Stability
    fields of `given` and `derived` are stripped. An id that names a lock-box subset is refused.

    require_snapshot (added 26 December 2026, for the families hier114 and hpro114 of experiment
    114, whose members are built by a Newton refinement): the generator must hold a stored copy of
    its list (`SNAPSHOT`, `SNAPSHOT_SHA256`, `_snapshot_ok`), its own check of that copy must
    pass, and its checksum must be `snapshot_sha256`. Without this the generator would silently
    build the records again, and a different build of the numerical libraries could change their
    last digits. The file is opened by the generator's own check and by nothing here."""
    refuse_if_unseal_set()
    p = pathlib.Path(module_path)
    p = p if p.is_absolute() else ROOT / p
    refuse_module_that_is_not_a_generator(p)
    if not p.exists():
        raise FileNotFoundError(f"generator module {p} not found")
    spec = importlib.util.spec_from_file_location(f"rfi_r3_generated_{p.stem}", p)
    mod = importlib.util.module_from_spec(spec)
    old = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = old
    if require_snapshot:
        if not (hasattr(mod, "_snapshot_ok") and hasattr(mod, "SNAPSHOT_SHA256")):
            raise SealRefusal(f"REFUSED: {p.name} has no stored copy of its list, and one is required")
        if snapshot_sha256 is None or str(mod.SNAPSHOT_SHA256) != str(snapshot_sha256):
            raise SealRefusal(f"REFUSED: the checksum of the stored list in {p.name} is not the one of the config")
        if not mod._snapshot_ok():
            raise SealRefusal(f"REFUSED: the stored list of {p.name} is missing or does not have its checksum; "
                              "the records are not built again. Nothing was loaded.")
    recs = [dict(r) for r in getattr(mod, function)()]
    lock_names = [s for (_, s), t in _catalog.TIERS.items() if t == "lockbox"]
    for r in recs:
        missing = [k for k in ("id", "dim", "masses", "q0", "v0", "period") if k not in r]
        if missing:
            raise ValueError(f"generated record lacks {missing}")
        if any(name in str(r["id"]) for name in lock_names):
            raise SealRefusal("REFUSED: a generated record carries the name of a lock-box subset in its id")
        r.setdefault("relative_rotation", 0.0)
        strip_stability_fields(r)
        r["tier"] = "generated"
    return recs


def refuse_module_that_is_not_a_generator(path):
    """Added 26 December 2026 (review finding leakage-13). `load_generated` executes the module
    it is given, so it must not be handed a loader of catalogue data. Inside the campaign folder
    only the three generator modules of `GENERATOR_MODULES` are executed; and no module is
    executed, wherever it lies, whose path has a folder named `data` or `sealed` in it. The
    refusal comes before the file is opened."""
    rp = pathlib.Path(path).resolve()
    parts = {x.lower() for x in rp.parts[:-1]}
    inside = ROOT.resolve() in rp.parents
    rel_parts = {x.lower() for x in rp.relative_to(ROOT.resolve()).parts[:-1]} if inside else parts
    if rel_parts & {"data", "sealed"}:
        raise SealRefusal("REFUSED: a module under a folder named data or sealed is not a generator of a family made in "
                          "closed form. Nothing was executed.")
    if inside and str(rp.relative_to(ROOT.resolve())) not in GENERATOR_MODULES:
        raise SealRefusal("REFUSED: inside the campaign folder only the generator modules "
                          f"{', '.join(GENERATOR_MODULES)} are executed by load_generated. Nothing was executed.")


def self_check() -> dict:
    """Facts that the tests assert: the copied key list equals the frozen one, and the list of
    subsets this module refuses."""
    refused = sorted(f"{s}/{u}" for (s, u), t in _catalog.TIERS.items() if t == "lockbox" and (s, u) != OPENED_FAMILY)
    return {"stability_keys_equal_frozen": tuple(STABILITY_KEYS) == tuple(_catalog._STABILITY_KEYS),
            "opened_family": "/".join(OPENED_FAMILY), "refused_subsets": refused,
            "unseal_variable_set": bool(os.environ.get(UNSEAL_VARIABLE))}
