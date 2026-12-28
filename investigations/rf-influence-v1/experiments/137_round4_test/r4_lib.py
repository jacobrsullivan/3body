"""Experiment 137: shared code of the run stages of the round-4 test pipeline.

STATUS ON 27 DECEMBER 2026: DEVELOPMENT PHASE of round 4. Nothing in this folder is frozen. Written
by an AI research agent (task label `stages`) for the coordinator, from INTERFACE.md of this
folder, PREPILOT_LOCK_ROUND4.md and LOGBOOK.md entries 24 to 27; repaired after three adversarial
reviews by another AI agent (task label `pipeline-repair`) against LOGBOOK.md entries 24 to 30 and
the registered lock (SHA-256 beginning dfea75e3eefc, LOGBOOK.md entry 29). Not reviewed by a
person. The code has been run on development orbits only (config_rehearsal.json and scratch trees).

What is here (INTERFACE.md, sections 2, 3, 4, 7)
    guards         1 the freeze guard: with phase "test" every stage refuses unless
                     ROUND4_FREEZE_MANIFEST.txt exists, lists every file of FREEZE_FILES with its
                     present SHA-256, has the SHA-256 given with --manifest-sha256, that SHA-256
                     stands in the text of LOGBOOK.md, and the config in use is the file TEST_CONFIG
                     with the checksum that the manifest lists for it (`check_freeze`);
                   2 the blind guard, whatever the config says: no file under
                     results/131_round4_families/, results/133_round4_pilot/pilot/ or
                     results/130_round4_design/families/ is opened and nothing is computed for an
                     id that begins r4n1, r4n2, r4n3, r4k or r4u4 unless guard 1 holds
                     (`refuse_blind_path`, `refuse_r4_ids`, `worker_guard`);
                   3 the rehearsal guard: only development stand-in lists from the round-3 test
                     record, only the rehearsal root as output (`check_rehearsal`);
                   4 RFI_UNSEAL_LOCKBOX set: the module stops; no catalogue is loaded here;
                   5 a folder started under one config, manifest or anchor refuses another
                     (`open_run_folder`).
    the plan       `effective_plan(cfg)`: quotas, the limit of condition 1, the horizon lists and
                   which sets are run, from the one key cost_rule.cuts_applied_before_the_freeze
                   and from the gate of N1.
    ladders        `ladder_of`.
    the seal       nine checksum lines per set (`seal_checksums`, `seal_of`, `check_seal`), the
                   anchor of the run (`check_anchor`), the chain of record files (`append_chain`).
    logs           one line per start and one per end of a stage; in a rehearsal every line
                   carries the words "rehearsal on development orbits".

Frozen modules (src/rfi, experiments/080_lockbox, experiments/100_label_repair/label_v2.py and the
round-3 modules r3_predict.py, r3_workers.py with what they import) are imported read-only and are
never edited. The modules of the analysis (r4_stats, r4_sentences, r4_analyse, r4_conclude) are
not imported here, and they import nothing from here.
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"      # inherited by the worker processes
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"                         # one thread per process
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Round 4 opens no sealed subset. Nothing was read.")

import csv  # noqa: E402
import hashlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402
import platform  # noqa: E402
import time  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DIR080 = ROOT / "experiments" / "080_lockbox"
DIR100 = ROOT / "experiments" / "100_label_repair"
DIR110 = ROOT / "experiments" / "110_round3_test"
DIR131 = ROOT / "experiments" / "131_round4_families"
DIR132 = ROOT / "experiments" / "132_round4_rule"
for _p in (str(ROOT / "src"), str(DIR080), str(DIR100), str(DIR110), str(DIR132), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

RESULTS = ROOT / "results" / "137_round4_test"
REHEARSAL_ROOT = RESULTS / "rehearsal_dev"
TEST_ROOT = RESULTS / "test_run"
#: the one config of a test run. A stage of phase "test" refuses every other file, also one that
#: says phase "test" and lies beside it: quotas, ladders, cuts, the ceiling, the T3 bands and the
#: gate are registered through this file, and the manifest fixes this file and no other.
TEST_CONFIG = "experiments/137_round4_test/config_round4.json"
MANIFEST = ROOT / "ROUND4_FREEZE_MANIFEST.txt"       # written by the coordinator at the freeze; absent now
LOGBOOK = ROOT / "LOGBOOK.md"
HARD_MAX_WORKERS = 12                                # the machine has 14 cores

PHASE_DEV = "development_rehearsal"
PHASE_TEST = "test"
REHEARSAL_WORDS = "rehearsal on development orbits"

RULE_LIBRARY = "experiments/132_round4_rule/r4_rule.py"
RULE_TEXT = "experiments/132_round4_rule/RULE_TEXT_ROUND4.md"
SECOND_CODE = "experiments/136_round4_second_code/code/r4second.py"

#: id prefixes of the round-4 lists (test and pilot lists; lock section 4.2)
R4_ID_PREFIXES = ("r4n1", "r4n2", "r4n3", "r4k", "r4u4")
#: folders that hold lists, labels or outcomes of orbits of a round-4 test family
BLIND_DIRS = ("results/131_round4_families", "results/133_round4_pilot/pilot", "results/130_round4_design/families")
#: where a development stand-in may come from (INTERFACE.md section 8)
STAND_IN_SOURCE = "results/110_round3_test/test_run"

N_NEIGHBOURS = 32
N_PERIODS = 2000
MID = 1000

#: PROPOSED by the agents `stages` and `pipeline-repair`; the coordinator fixes the list at the
#: freeze (INTERFACE.md section 2, guard 1). Every file whose content can change a prediction, a
#: selection, a neighbour run, a table or a sentence of the test. A test run is refused while a
#: file of FREEZE_FILES is not on the manifest. The manifest may list more files than these; it
#: holds checksum lines and nothing else (`manifest_entries`).
ROUND4_FILES = (
    "experiments/137_round4_test/r4_lib.py",
    "experiments/137_round4_test/r4_workers.py",
    "experiments/137_round4_test/r4_run.py",
    "experiments/137_round4_test/r4_tables.py",
    # the four modules of the analysis (moved here from PROPOSED_LATER by the task `pipeline-repair`)
    "experiments/137_round4_test/r4_stats.py",
    "experiments/137_round4_test/r4_sentences.py",
    "experiments/137_round4_test/r4_analyse.py",
    "experiments/137_round4_test/r4_conclude.py",
    TEST_CONFIG,
    "experiments/137_round4_test/INTERFACE.md",
    # the rule: text, library, second code (the seal carries their checksums as lines 7 to 9)
    RULE_LIBRARY, RULE_TEXT, SECOND_CODE,
    # lists, label files and the code that serves them; the N2 hierarchy rule
    "experiments/131_round4_families/r4f_lists.py",
    "experiments/131_round4_families/r4f_lib.py",
    "experiments/131_round4_families/n2_hierarchy.py",
    "experiments/131_round4_families/N2_HIERARCHY_RULE.md",
    "results/131_round4_families/LISTS_SHA256.txt",
    "results/131_round4_families/lists/N1_test_records.json",
    "results/131_round4_families/lists/N2_test_records.json",
    "results/131_round4_families/lists/N3_test_records.json",
    "results/131_round4_families/lists/K_test_records.json",
    "results/131_round4_families/lists/U4_test_records.json",
    "results/131_round4_families/labels/N1_test_labels.jsonl",
    "results/131_round4_families/labels/N2_test_labels.jsonl",
    "results/131_round4_families/labels/N3_test_labels.jsonl",
    "results/131_round4_families/labels/K_test_labels.jsonl",
    "results/131_round4_families/labels/U4_test_labels.jsonl",
    # frozen code of round 3 that the stages import (K and m, scope flags, level shifts, the
    # neighbour worker with the linear excursion) and the label
    "experiments/110_round3_test/r3_lib.py",
    "experiments/110_round3_test/r3_predict.py",
    "experiments/110_round3_test/r3_candidates.py",
    "experiments/110_round3_test/r3_caps.py",
    "experiments/110_round3_test/r3_workers.py",
    "experiments/100_label_repair/label_v2.py",
    "experiments/080_lockbox/FREEZE_MANIFEST.txt",
    "PREPILOT_LOCK_ROUND4.md",
    "notes/19_round4_design.md",
    "env/environment.yml",
    # simulation S3, whose output gives the T3 band of every set (lock section 11: "Each change is
    # listed in the freeze manifest with its reason and the checksum of the simulation output")
    "experiments/134_round4_sims/s3_t3_band.py",
    "experiments/134_round4_sims/stat_review_cases.py",
    "results/134_round4_sims/S3/s3_band.json",
    "results/134_round4_sims/S3/s3_samples.csv",
    "results/134_round4_sims/S3/s3_run_log.json",
)
#: Files that do not exist on 27 December 2026 and that a test run needs on the manifest: the
#: protocol of round 4, and the notes of the freeze. The lock asks that the manifest list every
#: difference from the lock and every change made by a simulation "with its reason"; the manifest
#: itself holds checksum lines only, so the reasons stand in ROUND4_FREEZE_NOTES.md, which is a
#: line of the manifest. A test run is refused while one of the two is not listed. If the
#: coordinator gives a file another name, this tuple is edited before the freeze and the
#: rehearsal is repeated.
REQUIRED_AT_THE_FREEZE = (
    "PROTOCOL_ROUND4.md",
    "ROUND4_FREEZE_NOTES.md",
)
PROPOSED_LATER = ()          # kept as a name; every file that it held stands in the two tuples above
#: the files of the freeze of protocol 1.0, PROTOCOL.md left out (as round 3 pinned them again)
FIRST_FREEZE_FILES = tuple(ln.split("  ", 1)[1] for ln in (DIR080 / "FREEZE_MANIFEST.txt").read_text().splitlines()
                           if ln.strip() and ln.split("  ", 1)[1] != "PROTOCOL.md")
FREEZE_FILES = ROUND4_FILES + REQUIRED_AT_THE_FREEZE + FIRST_FREEZE_FILES


# ---------------------------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------------------------
def require_sealed():
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Round 4 opens no sealed subset.")


def be_nice(level):
    try:
        cur = os.nice(0)
        if cur < level:
            os.nice(level - cur)
        return os.nice(0)
    except OSError:
        return None


def n_workers(cfg, asked=None):
    w = int(asked if asked is not None else cfg.get("workers", 1))
    cap = min(HARD_MAX_WORKERS, int(cfg.get("max_workers", HARD_MAX_WORKERS)))
    if w < 1 or w > cap:
        raise SystemExit(f"REFUSED: {w} workers; this config allows 1 to {cap} worker processes")
    return w


def is_rehearsal(cfg):
    return cfg["phase"] == PHASE_DEV


def banner(cfg, what):
    if is_rehearsal(cfg):
        return f"REHEARSAL ON DEVELOPMENT ORBITS (nothing here is a test result): {what}"
    return f"ROUND 4 TEST RUN (frozen files checked against {MANIFEST.name}): {what}"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for buf in iter(lambda: fh.read(1 << 22), b""):
            h.update(buf)
    return h.hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode()).hexdigest()


def rel(path):
    """The path relative to the campaign folder when it lies there, otherwise as it is."""
    p = pathlib.Path(path).resolve()
    try:
        return str(p.relative_to(ROOT.resolve()))
    except ValueError:
        return str(p)


def utc_now():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def jsonable(o):
    """Plain Python for JSON. A NaN becomes None (no value); an infinite number stays."""
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        o = float(o)
        return None if math.isnan(o) else o
    if isinstance(o, complex):
        return [o.real, o.imag]
    return o


def json_text(obj):
    """The text of a JSON file of this pipeline (indent 1, final newline)."""
    return json.dumps(jsonable(obj), indent=1) + "\n"


def stamp(cfg, obj):
    """In a rehearsal every JSON file carries the words of the rehearsal as its first key."""
    if is_rehearsal(cfg):
        return {"what_this_is": REHEARSAL_WORDS, **{k: v for k, v in obj.items() if k != "what_this_is"}}
    return obj


def write_json(path, obj, cfg=None):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json_text(stamp(cfg, obj) if cfg is not None else obj))


def read_json(path):
    return json.loads(pathlib.Path(path).read_text())


def read_jsonl(path):
    path = pathlib.Path(path)
    if not path.exists():
        return []
    out = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:        # a line cut by an interrupted run
                    pass
    return out


def drop_error_lines(path, key="status", bad="error"):
    """Remove lines whose `key` equals `bad`, and lines cut by an interrupted run, so that a
    resumed stage runs them again. Returns the number of dropped error lines. The file is written
    beside itself and renamed (as round 3)."""
    path = pathlib.Path(path)
    if not path.exists():
        return 0
    rows = read_jsonl(path)
    keep = [r for r in rows if r.get(key) != bad]
    with open(path) as fh:
        n_lines = sum(1 for _ in fh)
    if len(keep) != len(rows) or len(rows) != n_lines:
        tmp = path.with_name(path.name + ".rewrite_tmp")
        with open(tmp, "w") as fh:
            fh.write("".join(json.dumps(r) + "\n" for r in keep))
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    return len(rows) - len(keep)


def finite(x):
    return x is not None and isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


# ---------------------------------------------------------------------------------------------
# CSV (INTERFACE.md section 5: header line, comma, numbers as %.17g, empty cell = no value)
# ---------------------------------------------------------------------------------------------
def csv_cell(v):
    if v is None:
        return ""
    if isinstance(v, (bool, np.bool_)):
        return "1" if v else "0"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        v = float(v)
        if math.isnan(v):
            return ""
        if math.isinf(v):
            return "inf" if v > 0 else "-inf"
        return "%.17g" % v
    return str(v)


def csv_text(columns, rows):
    """CSV text of rows (dicts); a key that a row lacks is an empty cell."""
    buf = io.StringIO()
    wr = csv.writer(buf, lineterminator="\n")
    wr.writerow(list(columns))
    for r in rows:
        wr.writerow([csv_cell(r.get(c)) for c in columns])
    return buf.getvalue()


def read_csv_rows(path):
    """(columns, rows) of a CSV file with every cell as text (nothing is converted)."""
    with open(path, newline="") as fh:
        rd = csv.reader(fh)
        cols = next(rd)
        return cols, [dict(zip(cols, r)) for r in rd]


def num(cell):
    """A CSV cell as a number; None for an empty cell."""
    if cell is None or cell == "":
        return None
    return float(cell)


# ---------------------------------------------------------------------------------------------
# guard 1: the freeze
# ---------------------------------------------------------------------------------------------
def manifest_entries(path=None):
    """({path: SHA-256}, malformed lines). A line counts only in the form
    "<SHA-256 of 64 hexadecimal characters><two spaces><path>"; an empty line is passed over.
    Every other line (a heading, a comment that begins with "#", a reason) is malformed and makes
    the freeze guard refuse: the reasons that the lock asks for stand in ROUND4_FREEZE_NOTES.md,
    which is itself a line of the manifest."""
    want, bad = {}, []
    for ln in pathlib.Path(path or MANIFEST).read_text().splitlines():
        if not ln.strip():
            continue
        sha, sep, rel = ln.partition("  ")
        if not sep or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha) or not rel.strip() or rel in want:
            bad.append(ln)
            continue
        want[rel] = sha
    return want, bad


def stands_in_logbook(sha):
    """True when the 64 hexadecimal characters stand in the text of LOGBOOK.md."""
    sha = str(sha or "").strip().lower()
    if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
        return False
    return LOGBOOK.exists() and sha in LOGBOOK.read_text()


_FREEZE_CACHE = {}


def freeze_state(manifest_sha_given=None, use_cache=False):
    """Does guard 1 hold now? Returns {"holds", "why" (list of reasons when it does not),
    "manifest_sha256", "n_files", "entries"}; raises nothing. Holds when the manifest exists, every
    line has the form of `manifest_entries`, every file of FREEZE_FILES is listed, every listed
    file has the listed SHA-256 now, the SHA-256 of the manifest equals the one given, and that
    SHA-256 stands in LOGBOOK.md."""
    key = str(manifest_sha_given)
    if use_cache and key in _FREEZE_CACHE:
        return _FREEZE_CACHE[key]
    why = []
    out = {"holds": False, "why": why, "manifest_sha256": None, "n_files": 0, "entries": {}}
    if not MANIFEST.exists():
        why.append(f"{MANIFEST.name} does not exist in the campaign folder")
        return out
    out["manifest_sha256"] = sha256(MANIFEST)
    want, bad = manifest_entries()
    out["n_files"], out["entries"] = len(want), want
    if bad:
        why.append(f"{len(bad)} lines of the manifest do not have the form '<SHA-256><two spaces><path>' or name a file twice "
                   "(the manifest holds checksum lines only; reasons, comments and headings belong in ROUND4_FREEZE_NOTES.md, "
                   f"which is a line of the manifest; the first such line begins {bad[0][:40]!r})")
    missing = [rel for rel in FREEZE_FILES if rel not in want]
    if missing:
        why.append(f"not listed on the manifest: {missing}")
    diff = [rel for rel, sha in want.items() if not (ROOT / rel).exists() or sha256(ROOT / rel) != sha]
    if diff:
        why.append(f"files that differ from the manifest: {diff}")
    given = str(manifest_sha_given or "").strip().lower()
    if not given:
        why.append("no --manifest-sha256 was given")
    elif given != out["manifest_sha256"]:
        why.append("the manifest does not have the SHA-256 given with --manifest-sha256")
    if not stands_in_logbook(out["manifest_sha256"]):
        why.append(f"the SHA-256 of the manifest does not stand in {LOGBOOK.name}")
    out["holds"] = not why
    if use_cache:
        _FREEZE_CACHE[key] = out
    return out


def config_is_the_listed_one(cfg_path, cfg_sha, entries):
    """None when the config in use is the file TEST_CONFIG of the campaign folder and has the
    SHA-256 that the manifest lists for that path; otherwise the reason as text."""
    if cfg_path is None or cfg_sha is None:
        return "the path and the SHA-256 of the config in use were not handed to the freeze guard"
    if rel(cfg_path) != TEST_CONFIG:
        return f"the config in use is {rel(cfg_path)}, not {TEST_CONFIG}"
    if entries.get(TEST_CONFIG) != cfg_sha:
        return f"the config in use does not have the SHA-256 that the manifest lists for {TEST_CONFIG}"
    return None


def check_freeze(cfg, manifest_sha_given=None, cfg_path=None, cfg_sha=None):
    """Guard 1 for a config of phase 'test'; guard 3 for a rehearsal. Returns a dict for
    config_used.json: {"phase", "holds", "manifest_sha256", "n_files"}. `holds` is true only in a
    test run whose manifest holds; a rehearsal never touches a round-4 list, whatever the state
    of the manifest. cfg_path, cfg_sha: the path and the SHA-256 of the config as `load_config`
    returned them; a test run needs both, because the manifest fixes the config by its path."""
    if is_rehearsal(cfg):
        check_rehearsal(cfg)
        return {"phase": PHASE_DEV, "holds": False, "manifest_sha256": None, "n_files": 0,
                "note": "rehearsal on development orbits: no manifest is needed and none was checked"}
    st = freeze_state(manifest_sha_given)
    if not st["holds"]:
        raise SystemExit("REFUSED: phase 'test' and the round-4 freeze does not hold: " + "; ".join(st["why"])
                         + ". No orbit of a round-4 list is labelled, prepared, predicted or measured before the "
                           "round-4 freeze. Nothing was computed.")
    why = config_is_the_listed_one(cfg_path, cfg_sha, st["entries"])
    if why:
        raise SystemExit(f"REFUSED: the config in use is not the config that the manifest lists: {why}. Quotas, ladders, "
                         "cuts, the cost ceiling, the T3 bands and the gate are registered through that one file. "
                         "Nothing was computed.")
    check_test_config(cfg)
    return {"phase": PHASE_TEST, "holds": True, "manifest_sha256": st["manifest_sha256"], "n_files": st["n_files"],
            "manifest": MANIFEST.name, "config": TEST_CONFIG}


# ---------------------------------------------------------------------------------------------
# guard 2: the blind guard (independent of the phase that a config states)
# ---------------------------------------------------------------------------------------------
def is_blind_path(path):
    p = pathlib.Path(path)
    p = (p if p.is_absolute() else ROOT / p).resolve()
    for d in BLIND_DIRS:
        base = (ROOT / d).resolve()
        if p == base or base in p.parents:
            return True
    return False


def refuse_blind_path(path, freeze):
    """Stop before a file under one of BLIND_DIRS is opened, unless guard 1 holds (`freeze` is the
    dict of `check_freeze`). Returns the path."""
    if is_blind_path(path) and not (freeze or {}).get("holds"):
        raise SystemExit(f"REFUSED to open {path}: it lies in a folder of lists, labels or pilot outcomes of a round-4 test "
                         "family, and the round-4 freeze does not hold. Nothing was read.")
    return path


def is_r4_id(i):
    return str(i).lower().startswith(R4_ID_PREFIXES)


def refuse_r4_ids(ids, freeze, what="compute on"):
    """Stop before anything is computed for an id of a round-4 list, unless guard 1 holds.
    Returns the number of such ids."""
    hit = [i for i in ids if is_r4_id(i)]
    if hit and not (freeze or {}).get("holds"):
        raise SystemExit(f"REFUSED to {what} {len(hit)} orbits of a round-4 list (ids beginning r4n1, r4n2, r4n3, r4k, r4u4): "
                         "the round-4 freeze does not hold. Nothing was computed.")
    return len(hit)


def worker_guard(item_id, manifest_sha=None):
    """The blind guard inside a worker process: an id of a round-4 list is worked on only when
    the freeze holds for the manifest checksum that the job carries. Raises RuntimeError."""
    if is_r4_id(item_id) and not freeze_state(manifest_sha, use_cache=True)["holds"]:
        raise RuntimeError("REFUSED: an id of a round-4 list reached a worker while the round-4 freeze does not hold")


# ---------------------------------------------------------------------------------------------
# guard 3: the rehearsal; and what a test config must not hold
# ---------------------------------------------------------------------------------------------
def _strings(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            yield from _strings(v)
    elif isinstance(o, str):
        yield o


def out_root_of(cfg):
    out = (ROOT / cfg["out_root"]).resolve()
    want = (REHEARSAL_ROOT if is_rehearsal(cfg) else TEST_ROOT).resolve()
    if out != want:
        raise SystemExit(f"REFUSED: out_root of the config ({cfg['out_root']}) is not the "
                         f"{'rehearsal' if is_rehearsal(cfg) else 'test'} root {rel(want)}. "
                         "Nothing was computed.")
    return out


def check_rehearsal(cfg):
    """Guard 3. Only lists with source = development_stand_in whose source_run lies under
    results/110_round3_test/test_run/; ladders from the config; the output root is the rehearsal
    root; no entry of the sets names a blind folder or a round-4 id."""
    out_root_of(cfg)
    if cfg.get("what_this_is") != REHEARSAL_WORDS:
        raise SystemExit(f"REFUSED: a rehearsal config must say what_this_is = '{REHEARSAL_WORDS}'")
    base = (ROOT / STAND_IN_SOURCE).resolve()
    for name, sc in cfg["sets"].items():
        ls = sc.get("list") or {}
        if ls.get("source") != "development_stand_in":
            raise SystemExit(f"REFUSED: set {name} of a rehearsal config does not have list.source = development_stand_in")
        run = (ROOT / str(ls.get("source_run", ""))).resolve()
        if base not in run.parents:
            raise SystemExit(f"REFUSED: the stand-in of set {name} does not come from {STAND_IN_SOURCE}/")
        # the stand-in list is a file that stage standins writes under the rehearsal root, and no other
        lf = (ROOT / str(ls.get("file", ""))).resolve()
        if not ls.get("file") or REHEARSAL_ROOT.resolve() not in lf.parents:
            raise SystemExit(f"REFUSED: list.file of set {name} of a rehearsal config does not lie under {rel(REHEARSAL_ROOT)}/")
        if (sc.get("ladder") or {}).get("source") != "config":
            raise SystemExit(f"REFUSED: set {name} of a rehearsal config must hold its ladder (ladder.source = config)")
        for reuse_file in (sc.get("reuse") or {}).values():
            if isinstance(reuse_file, str) and base not in (ROOT / reuse_file).resolve().parents:
                raise SystemExit(f"REFUSED: a reuse file of set {name} does not lie under {STAND_IN_SOURCE}/")
        for s in _strings(sc):
            if any(d in s for d in BLIND_DIRS) or any((p + "-") in s.lower() for p in R4_ID_PREFIXES):
                raise SystemExit(f"REFUSED: set {name} of a rehearsal config names a folder or an id of a round-4 test family")
            # the same after the path is resolved ("results/./131_round4_families/..." names the folder too)
            if "/" in s and len(s) < 1024 and "\n" not in s:
                try:
                    blind = any(is_blind_path(w) for w in s.split() if "/" in w)
                except (OSError, ValueError):
                    blind = False
                if blind:
                    raise SystemExit(f"REFUSED: set {name} of a rehearsal config names a path that resolves into a folder of a "
                                     "round-4 test family")
    return True


#: the gate in whole numbers (lock section 8.3): criterion letter -> (of, fails from)
GATE_LIMITS = {"a": (768, 1), "b": (768, 16), "c": (768, 8), "d": (768, 8), "e": (192, 2)}
GATE_B16 = (6144, 123)
GATE_RUNS_DID_NOT_END = "the gate runs did not end within the registered number of starts"


def gate_criterion_text_problem(text):
    """None when `text` has one of the three forms that lock section 6 fixes for the slot
    {criterion}; otherwise what is wrong with it. The forms: (1) for each gate criterion that
    failed, in the order a, b, c, d, e, "criterion {letter}: {count} of {768 or 192}, fails from
    {limit}", joined by "; "; (2) "criterion b on the 16 in-scope pilot orbits: {count} of 6,144,
    fails from 123"; (3) "the gate runs did not end within the registered number of starts". The
    totals and limits are those of the gate table of lock section 8.3, and a criterion that
    failed has a count of at least its limit and at most its total."""
    import re
    if not isinstance(text, str) or not text:
        return "it is not entered"
    if text == GATE_RUNS_DID_NOT_END:
        return None
    m = re.fullmatch(r"criterion b on the 16 in-scope pilot orbits: (\d{1,3}(?:,\d{3})*) of 6,144, fails from 123", text)
    if m:
        k = int(m.group(1).replace(",", ""))
        return None if GATE_B16[1] <= k <= GATE_B16[0] else f"the count {k} is not from {GATE_B16[1]} to {GATE_B16[0]}"
    last = ""
    for part in text.split("; "):
        m = re.fullmatch(r"criterion ([a-e]): (\d+) of (\d+), fails from (\d+)", part)
        if not m:
            return f"the part {part[:60]!r} does not have the form 'criterion {{letter}}: {{count}} of {{768 or 192}}, fails from {{limit}}'"
        letter, k, of, lim = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
        if letter <= last:
            return "the criteria do not stand in the order a, b, c, d, e, each once"
        last = letter
        if (of, lim) != GATE_LIMITS[letter]:
            return f"criterion {letter} is read on {GATE_LIMITS[letter][0]} and fails from {GATE_LIMITS[letter][1]} (lock section 8.3)"
        if not lim <= k <= of:
            return f"the count {k} of criterion {letter} is not from {lim} to {of}: a criterion that failed has at least its limit"
    return None


def simulation_entries_problems(cfg, plan):
    """What a config of phase 'test' still lacks of the figures that fixed sentences carry (lock
    section 11, rows S1, S2 and S5) and of the fixed readings of lock section 5 (4.6). A list of
    texts; empty when nothing is missing. `plan`: r4_lib.effective_plan(cfg).

    Lock section 11: "Every T2 sentence of the first form carries the standard deviation of the
    difference in simulation S1 at the size of the set"; the clause "within 0.03 of the bar ...";
    row S2: "a fixed clause with that share in every 'size and order' sentence"; row S5: the
    figure of a control that sampling alone can miss; section 5 (4.6): "the single radius ...
    fixed on the manifest" and "A label rule fitted on pilot orbits ... fixed on the manifest"."""
    sim = cfg.get("simulation_figures") or {}
    fixed = cfg.get("fixed_readings") or {}
    bad = []
    run = {ps["plays"]: ps for ps in plan["sets"].values() if ps["run"]}
    s1 = sim.get("S1")
    for plays in ("N1", "N2", "N3"):
        if plays not in run:
            continue
        q = str(int(run[plays]["quota"]["deciding"]))
        e = ((s1 or {}).get("by_quota") or {}).get(q) if isinstance(s1, dict) else None
        if not isinstance(e, dict) or not finite(e.get("sd")):
            bad.append(f"simulation_figures.S1.by_quota.{q}.sd (the deciding quota in force of the set that plays {plays})")
        elif (e.get("p_lo") is None) != (e.get("p_hi") is None) or not all(v is None or finite(v) for v in (e.get("p_lo"), e.get("p_hi"))):
            bad.append(f"simulation_figures.S1.by_quota.{q}: p_lo and p_hi are both numbers, or both null when S1 holds no stand-in "
                       "family in the clause window")
    s2 = sim.get("S2")
    if any(p in run for p in ("N1", "N2", "N3")) and not (isinstance(s2, dict) and isinstance(s2.get("clause"), str) and s2["clause"].strip()):
        bad.append("simulation_figures.S2.clause (a text)")
    s5 = sim.get("S5")
    no_figure = (s5.get("no_figure_by_the_rule_of_row_S5") or {}) if isinstance(s5, dict) else {}
    for key, plays in (("K", "K"), ("C", "U4")):
        if plays not in run:
            continue
        clause = s5.get("clause_" + key) if isinstance(s5, dict) else None
        if not ((isinstance(clause, str) and clause.strip()) or finite(no_figure.get(key))):
            bad.append(f"simulation_figures.S5: clause_{key} (a text), or no_figure_by_the_rule_of_row_S5.{key} (the chance that "
                       "simulation S5 gave, when by the rule of row S5 the sentence carries no figure)")
    if any(p in run for p in ("N1", "N2", "N3", "K", "U4")) and not finite(fixed.get("one_radius_from_all_development_families")):
        bad.append("fixed_readings.one_radius_from_all_development_families (a number)")
    lr = fixed.get("label_rule_fitted_on_pilot_orbits") or {}
    for plays in ("N1", "N2", "N3"):
        if plays not in run:
            continue
        e = lr.get(plays)
        ok = (isinstance(e, dict) and finite(e.get("intercept")) and isinstance(e.get("x"), list) and isinstance(e.get("coefficients"), list)
              and len(e["x"]) == len(e["coefficients"]) and all(finite(c) for c in e["coefficients"]))
        if not ok:
            bad.append(f"fixed_readings.label_rule_fitted_on_pilot_orbits.{plays} ({{x, intercept, coefficients}})")
    return bad


def check_test_config(cfg):
    """What a config of phase 'test' must not hold, and what it must hold before a test run:
    no rehearsal key; every list a served list; for a set with a T3 block the band or the
    withdrawal of the words (INTERFACE.md 6.2); the gate of N1 entered, with the slot {criterion}
    in one of the forms of lock section 6 when the gate is not met; the figures of simulations
    S1, S2 and S5 and the fixed readings of lock section 5 (4.6), for the sets that are run.
    It opens no file, so the coordinator can call it on the filled config before the manifest
    is written."""
    out_root_of(cfg)
    if "rehearsal" in cfg or "what_this_is" in cfg:
        raise SystemExit("REFUSED: a config of phase 'test' holds rehearsal keys. Nothing was computed.")
    for name, sc in cfg["sets"].items():
        if (sc.get("list") or {}).get("source") != "served_list":
            raise SystemExit(f"REFUSED: set {name} of a test config is not a served list. Nothing was computed.")
        if "reuse" in sc or "stand_in" in (sc.get("hierarchy") or {}) or "stand_in_labels" in (sc.get("list") or {}):
            raise SystemExit(f"REFUSED: set {name} of a test config holds rehearsal entries (reuse, stand-in labels or a stand-in "
                             "hierarchy flag). Nothing was computed.")
        t3 = sc.get("t3")
        if t3 is not None:
            wd = t3.get("words_ahead_and_behind_withdrawn")
            if wd is None or (wd is False and t3.get("band") is None):
                raise SystemExit(f"REFUSED: the band of T3 of set {name}, or the withdrawal of its words, is not entered in the "
                                 "config (LOGBOOK.md entry 27, decision 1). Nothing was computed.")
        if "gate" in sc and sc["gate"].get("met") not in (True, False):
            raise SystemExit(f"REFUSED: the gate of set {name} is not entered in the config (met = true or false). "
                             "Nothing was computed.")
        if "gate" in sc and sc["gate"].get("met") is False:
            why = gate_criterion_text_problem(sc["gate"].get("criterion_text"))
            if why:
                raise SystemExit(f"REFUSED: the gate of set {name} is not met and sets.{name}.gate.criterion_text does not have a "
                                 f"form that lock section 6 fixes for the slot {{criterion}}: {why}. Nothing was computed.")
    missing = simulation_entries_problems(cfg, effective_plan(cfg))
    if missing:
        raise SystemExit("REFUSED: the config of the test lacks entries that fixed sentences and fixed readings of the lock need "
                         "(lock section 11, rows S1, S2, S5; section 5, 4.6): " + "; ".join(missing) + ". Nothing was computed.")
    return True


# ---------------------------------------------------------------------------------------------
# configs, the frozen config, the plan in force
# ---------------------------------------------------------------------------------------------
def load_config(path):
    """(config, absolute path, SHA-256). The config must name its phase."""
    path = pathlib.Path(path)
    path = (path if path.is_absolute() else (pathlib.Path.cwd() / path)).resolve()
    cfg = json.loads(path.read_text())
    if cfg.get("phase") not in (PHASE_DEV, PHASE_TEST):
        raise SystemExit(f"REFUSED: {path.name} must say phase = '{PHASE_DEV}' or '{PHASE_TEST}'")
    return cfg, path, sha256(path)


def frozen_config(cfg):
    """The frozen configuration of the first freeze, refused when its SHA-256 differs from the one
    in the config or from its entry in experiments/080_lockbox/FREEZE_MANIFEST.txt. Round 4 takes
    from it, unchanged: labels, refine, scores (the twist) and o3.run (the neighbour runs)."""
    f = ROOT / cfg["frozen_config"]["file"]
    sha = sha256(f)
    if sha != cfg["frozen_config"]["sha256"]:
        raise SystemExit(f"REFUSED: {f} has SHA-256 {sha}, not the one written in the config")
    if sha not in (DIR080 / "FREEZE_MANIFEST.txt").read_text().split():
        raise SystemExit(f"REFUSED: {f} is not the file listed in experiments/080_lockbox/FREEZE_MANIFEST.txt")
    return json.loads(f.read_text())


def run_cfg_for(frozen, n_periods, horizons, **over):
    """Run settings of one neighbour job: o3.run of the frozen config with the horizons of the stage."""
    c = dict(frozen["o3"]["run"])
    c["n_periods"] = int(n_periods)
    c["horizons"] = [int(h) for h in horizons]
    c.update(over)
    return c


CUT_PLAYS = {1: ("N1",), 2: ("U4",), 3: ("N2", "N3"), 4: ("N1",), 5: ("N3",)}


def cuts_before_the_freeze(cfg):
    """The cuts of cost_rule.cuts_applied_before_the_freeze as a list of whole numbers. They stand
    in the registered order: cut i needs every cut before it (lock section 10)."""
    raw = (cfg.get("cost_rule") or {}).get("cuts_applied_before_the_freeze") or []
    cuts = [int(c["cut"]) for c in raw]
    if cuts != list(range(1, len(cuts) + 1)) or len(cuts) > 5:
        raise SystemExit(f"REFUSED: cost_rule.cuts_applied_before_the_freeze must hold the cuts 1, 2, ... in the registered "
                         f"order without a gap; it holds {cuts}. Nothing was computed.")
    for c in raw:
        if not finite(c.get("projected_cpu_hours")):
            raise SystemExit("REFUSED: a cut of the config has no projected_cpu_hours. Nothing was computed.")
    return cuts


def effective_plan(cfg):
    """The plan in force, from the config alone (INTERFACE.md section 3, "Where the cuts enter"):
    per set whether it is run, the quotas, the search limits, the limit of condition 1 of
    "uninformative", and the horizon list. A cut changes what it names and nothing else:
        1  the horizon list of the set that plays N1 is removed
        2  the set that plays U4 is not run
        3  the horizon lists of the sets that play N2 and N3 hold at most 16 orbits
        4  the deciding quota of the set that plays N1 is 48
        5  the deciding quota of the set that plays N3 is 48
    The gate of N1 (sets.<S>.gate.met = false) means the set is not run."""
    cuts = cuts_before_the_freeze(cfg)
    lim = (cfg.get("uninformative") or {}).get("condition_1_min_deciding_scored") or {}
    plan = {"cuts_applied_before_the_freeze": cuts,
            "cuts": [{"cut": int(c["cut"]), "projected_cpu_hours": float(c["projected_cpu_hours"])}
                     for c in (cfg.get("cost_rule") or {}).get("cuts_applied_before_the_freeze") or []],
            "sets": {}}
    for name in cfg.get("order_of_sets") or list(cfg["sets"]):
        sc = cfg["sets"][name]
        plays = sc["plays"]
        quota = {k: int(v) for k, v in sc["quota"].items()}
        limits = {k: int(v) for k, v in (sc.get("search_limits") or {}).items()}
        if set(limits) - set(quota):
            raise SystemExit(f"REFUSED: search_limits of set {name} names a group that has no quota")
        if (4 in cuts and plays == "N1") or (5 in cuts and plays == "N3"):
            if quota.get("deciding") != 64:
                raise SystemExit(f"REFUSED: a quota cut of set {name} needs a deciding quota of 64 in the config")
            quota["deciding"] = 48
        run, why = True, None
        if 2 in cuts and plays == "U4":
            run, why = False, "cut 2"
        gate = sc.get("gate")
        if gate is not None and gate.get("met") is False:
            run, why = False, "gate"
        hz = sc.get("horizon")
        first_n = int(hz["first_n"]) if hz else 0
        if 1 in cuts and plays == "N1":
            first_n = 0
        if 3 in cuts and plays in ("N2", "N3"):
            first_n = min(first_n, 16)
        if plays in ("K", "U4"):
            c1 = lim.get("K_and_U4")
        else:
            c1 = lim.get({64: "quota_64", 48: "quota_48"}.get(quota.get("deciding")))
        if c1 is None:
            raise SystemExit(f"REFUSED: no limit of condition 1 is registered for the deciding quota {quota.get('deciding')} "
                             f"of set {name}")
        plan["sets"][name] = {
            "plays": plays, "run": bool(run), "why_not_run": why, "quota": quota, "search_limits": limits,
            "condition_1_min_deciding_scored": int(c1),
            "horizon_first_n": first_n if hz else 0,
            "n_periods_long": int(hz["n_periods"]) if hz and first_n else None,
            "horizons": [int(h) for h in hz["horizons"]] if hz and first_n else None}
    return plan


def sets_in_order(cfg):
    return list(cfg.get("order_of_sets") or list(cfg["sets"]))


# ---------------------------------------------------------------------------------------------
# ladders (INTERFACE.md section 7)
# ---------------------------------------------------------------------------------------------
def ladder_of(cfg, name, freeze):
    """{"rho_ladder": [...] or None, "source", "file", "sha256"} of one set. From the config, or
    (test run only, guard 1 holding) from the ladder file of the pilot: of that file only
    families[i].family and families[i].ladder are read, after its SHA-256 was compared with the
    one in the config. A null ladder means the set is not run."""
    lad = cfg["sets"][name]["ladder"]
    if lad["source"] == "config":
        out = {"rho_ladder": [float(r) for r in lad["rho_ladder"]], "source": "config", "file": None, "sha256": None}
    elif lad["source"] == "pilot_ladder_file":
        if is_rehearsal(cfg):
            raise SystemExit("REFUSED: a rehearsal reads no ladder file of a pilot")
        if not lad.get("sha256"):
            raise SystemExit(f"REFUSED: the SHA-256 of the ladder file of set {name} is not entered in the config. Nothing was computed.")
        f = ROOT / lad["file"]
        refuse_blind_path(f, freeze)
        if sha256(f) != lad["sha256"]:
            raise SystemExit(f"REFUSED: {lad['file']} does not have the SHA-256 written in the config. Nothing was computed.")
        fams = [x for x in json.loads(f.read_text())["families"] if x.get("family") == lad["family"]]
        if len(fams) != 1:
            raise SystemExit(f"REFUSED: {lad['file']} holds {len(fams)} entries for the family {lad['family']}")
        rungs = fams[0].get("ladder")
        out = {"rho_ladder": None if rungs is None else [float(r) for r in rungs], "source": "pilot_ladder_file",
               "file": lad["file"], "sha256": lad["sha256"]}
    else:
        raise SystemExit(f"REFUSED: unknown ladder source {lad['source']!r} of set {name}")
    r = out["rho_ladder"]
    if r is not None and (len(r) < 2 or any(not (b > a > 0) for a, b in zip(r[:-1], r[1:]))):
        raise SystemExit(f"REFUSED: the ladder of set {name} is not a list of at least two positive rungs going up")
    return out


def set_state(cfg, name, freeze, plan=None):
    """(run?, why not, ladder dict). A set is not run under cut 2 or when the gate of N1 is not
    met. A null ladder with the gate met, or a ladder with the gate not met, refuses; a null
    ladder of another set refuses as well (lock section 9.1 gives such a set the pilot ladder)."""
    plan = plan or effective_plan(cfg)
    ps = plan["sets"][name]
    gate = cfg["sets"][name].get("gate")
    if not ps["run"] and ps["why_not_run"] == "cut 2":
        return False, "cut 2", None
    lad = ladder_of(cfg, name, freeze)
    if gate is not None:
        if gate.get("met") is False and lad["rho_ladder"] is not None:
            raise SystemExit(f"REFUSED: the gate of set {name} is not met and its ladder file holds a ladder. Nothing was computed.")
        if gate.get("met") is True and lad["rho_ladder"] is None:
            raise SystemExit(f"REFUSED: the gate of set {name} is met and its ladder file holds no ladder. Nothing was computed.")
        if gate.get("met") is False:
            return False, "gate", None
    elif lad["rho_ladder"] is None:
        raise SystemExit(f"REFUSED: the ladder file holds no ladder for set {name}, which has no gate. Nothing was computed.")
    return True, None, lad


NOT_RUN_TEXT = {"gate": "the criteria of the horseshoe gate were not met (lock section 8.3); the set is not run",
                "cut 2": "cut 2 of the registered order of cuts was applied before the freeze (lock section 10); the set is not run"}


def write_not_run(cfg, out, name, why):
    """<set>/not_run.json, and no other file in the folder of a set that is not run."""
    out = pathlib.Path(out)
    f = out / "not_run.json"
    obj = stamp(cfg, {"set": name, "why": why, "text": NOT_RUN_TEXT[why]})
    others = [p.name for p in out.iterdir() if p.name != "not_run.json"] if out.exists() else []
    if others:
        raise SystemExit(f"REFUSED: set {name} is not run ({why}) and its folder holds other files: {others[:5]}")
    if f.exists():
        if read_json(f) != jsonable(obj):
            raise SystemExit(f"REFUSED: {f} exists and says something else than the config now")
    else:
        write_json(f, obj)
    return obj


# ---------------------------------------------------------------------------------------------
# the seal of a set (INTERFACE.md section 4)
# ---------------------------------------------------------------------------------------------
SEAL_NAMES = ("predictions.csv", "selection.json", "prediction_inputs_of_selected_orbits", "second_input.jsonl",
              "second_code.csv", "ladder", RULE_LIBRARY, SECOND_CODE, RULE_TEXT)
SEAL_FILES_IN_FOLDER = ("predictions.csv", "selection.json", "second_input.jsonl", "second_code.csv")
ORB_TIMING_KEYS = ("cpu_per_period",)
TWIST_INPUT_KEYS = ("status", "omega", "sigma", "tau", "action_unit")


def ladder_text(set_name, rho_ladder, n_neighbours=N_NEIGHBOURS, n_periods=N_PERIODS, mid=MID):
    """The text behind line 6 of the seal."""
    return json.dumps({"set": set_name, "rho_ladder": [float(r) for r in rho_ladder], "n_neighbours": int(n_neighbours),
                       "n_periods": int(n_periods), "mid": int(mid)}, sort_keys=True) + "\n"


def prediction_input(prep_row, predict_row):
    """The object of one selected orbit behind line 3 of the seal: every input of the prediction
    and of the neighbour runs. `orb` without its one timing key; the twist entries that the row
    holds (for a twist that was not attempted, the status alone); K, m and mu as predict.jsonl
    holds them, which are the values handed to the two codes and to the neighbour worker."""
    tw = prep_row.get("twist") or {}
    m1, m2 = predict_row.get("m_1"), predict_row.get("m_2")
    return {"id": prep_row["id"],
            "orb": {k: v for k, v in prep_row["orb"].items() if k not in ORB_TIMING_KEYS},
            "twist": {k: tw[k] for k in TWIST_INPUT_KEYS if k in tw},
            "K": predict_row.get("K"),
            "m": None if m1 is None or m2 is None else [m1, m2],
            "mu": predict_row.get("mu")}


def orb_digest(orb):
    """SHA-256 of the sorted-keys JSON of a reference orbit without its timing key."""
    return sha256_text(json.dumps({k: v for k, v in orb.items() if k not in ORB_TIMING_KEYS}, sort_keys=True))


def selected_entries(run_dir):
    return [e for e in read_json(pathlib.Path(run_dir) / "selection.json")["entries"] if e["selected"]]


def prediction_inputs_digest(run_dir, selected_ids=None):
    """Line 3 of the seal: SHA-256 over one line json.dumps(obj, sort_keys=True) + "\\n" per
    selected orbit, in selection order."""
    run_dir = pathlib.Path(run_dir)
    if selected_ids is None:
        selected_ids = [e["id"] for e in selected_entries(run_dir)]
    prep = {r["id"]: r for r in read_jsonl(run_dir / "prep.jsonl") if r.get("status") == "ok"}
    pred = {r["id"]: r for r in read_jsonl(run_dir / "predict.jsonl") if r.get("status") == "ok"}
    h = hashlib.sha256()
    for i in selected_ids:
        if i not in prep or i not in pred:
            raise SystemExit(f"REFUSED: a selected orbit of {run_dir.name} has no preparation row or no prediction row with status ok")
        h.update((json.dumps(prediction_input(prep[i], pred[i]), sort_keys=True) + "\n").encode())
    return h.hexdigest()


def rule_file_checksums():
    return {rel: sha256(ROOT / rel) for rel in (RULE_LIBRARY, SECOND_CODE, RULE_TEXT)}


def seal_checksums(run_dir, set_name):
    """The nine checksums of a set as the files are now, in the order of SEAL_NAMES."""
    run_dir = pathlib.Path(run_dir)
    sel = read_json(run_dir / "selection.json")
    out = {n: sha256(run_dir / n) for n in SEAL_FILES_IN_FOLDER}
    out["prediction_inputs_of_selected_orbits"] = prediction_inputs_digest(run_dir, [e["id"] for e in sel["entries"] if e["selected"]])
    out["ladder"] = sha256_text(ladder_text(set_name, sel["ladder"]["rho_ladder"]))
    out.update(rule_file_checksums())
    return {n: out[n] for n in SEAL_NAMES}


def seal_lines(shas):
    return "".join(f"{shas[n]}  {n}\n" for n in SEAL_NAMES)


def seal_of(shas):
    """The seal: SHA-256 of the nine lines "<SHA-256><two spaces><name>" as text."""
    return sha256_text(seal_lines(shas))


def read_sealed(run_dir):
    """{name: SHA-256} as predictions.sha256 records it, or None when the file does not exist."""
    f = pathlib.Path(run_dir) / "predictions.sha256"
    if not f.exists():
        return None
    got = {}
    for line in f.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            sha, fname = line.split("  ", 1)
            got[fname.strip()] = sha.strip()
    return got


_NOTED = set()


def check_seal(run_dir, set_name, cfg, freeze=None, in_logbook=None):
    """Stop unless predictions.sha256 exists in the folder of the set and its nine lines equal the
    files as they are now (lines 1, 2, 4 to 9 against the files, line 3 against prep.jsonl and
    predict.jsonl; in a test run lines 7 to 9 also against the manifest). With `in_logbook` true
    (every stage from 2 on in a test run): stop unless the seal stands in LOGBOOK.md. Returns
    {name: SHA-256, ..., "seal": seal}."""
    run_dir = pathlib.Path(run_dir)
    got = read_sealed(run_dir)
    if got is None:
        raise SystemExit(f"REFUSED: {run_dir / 'predictions.sha256'} does not exist. The stages predict, second_code and seal must "
                         "write the predictions and their seal before any neighbour run of the set. Nothing was computed.")
    if list(got) != list(SEAL_NAMES):
        raise SystemExit(f"REFUSED: predictions.sha256 in {run_dir} does not hold the nine lines of the seal in their order")
    now = seal_checksums(run_dir, set_name)
    differ = [n for n in SEAL_NAMES if got[n] != now[n]]
    changed_rule_files = []
    if differ and is_rehearsal(cfg) and set(differ) <= {RULE_LIBRARY, SECOND_CODE, RULE_TEXT}:
        # REHEARSAL ONLY: on 27 December 2026 the three rule files are still being amended by other
        # tasks (rule amendment 1). A rehearsal goes on with a note when nothing but lines 7 to 9
        # differs from the files; a test run refuses (the branch below).
        changed_rule_files, differ = differ, []
        if (str(run_dir), tuple(changed_rule_files)) not in _NOTED:
            _NOTED.add((str(run_dir), tuple(changed_rule_files)))
            print(f"NOTE (rehearsal only): rule files changed since the seal of set {set_name}: {changed_rule_files}. A test run "
                  "refuses here; the rehearsal goes on with the sealed predictions.", flush=True)
    if differ:
        raise SystemExit(f"REFUSED: in {run_dir} these no longer have the SHA-256 recorded in predictions.sha256: {differ}. "
                         "Nothing was computed.")
    if not is_rehearsal(cfg):
        entries = (freeze or {}).get("entries") or freeze_state((freeze or {}).get("manifest_sha256"))["entries"]
        bad = [rel for rel in (RULE_LIBRARY, SECOND_CODE, RULE_TEXT) if entries.get(rel) != got[rel]]
        if bad:
            raise SystemExit(f"REFUSED: lines 7 to 9 of the seal of set {set_name} are not the checksums of the manifest: {bad}")
    out = dict(got)
    out["seal"] = seal_of(got)
    if changed_rule_files:
        out["rule_files_changed_since_the_seal"] = changed_rule_files
    if in_logbook is None:
        in_logbook = not is_rehearsal(cfg)
    if in_logbook and not is_rehearsal(cfg) and not stands_in_logbook(out["seal"]):
        raise SystemExit(f"REFUSED: the seal of set {set_name} ({out['seal']}) does not stand in {LOGBOOK.name}. The coordinator "
                         "logs the seals and the checksum of the anchor before any neighbour run. Nothing was computed.")
    return out


# ---------------------------------------------------------------------------------------------
# the anchor of the run, the chain of record files
# ---------------------------------------------------------------------------------------------
def anchor_file(root):
    return pathlib.Path(root) / "seals_anchor.json"


def check_anchor(cfg, cfg_sha, root, given, freeze=None):
    """Stop unless seals_anchor.json exists in the root, has the SHA-256 given with --anchor,
    belongs to this config and manifest and, in a test run, its SHA-256 stands in LOGBOOK.md.
    Returns the anchor with the key "sha256"."""
    f = anchor_file(root)
    if not f.exists():
        raise SystemExit(f"REFUSED: {f} does not exist. The stage anchor writes it after the seals of every set that is run. "
                         "Nothing was computed.")
    given = str(given or "").strip().lower()
    if not given:
        raise SystemExit("REFUSED: this stage needs --anchor with the SHA-256 of seals_anchor.json. Nothing was computed.")
    sha = sha256(f)
    if sha != given:
        raise SystemExit("REFUSED: seals_anchor.json does not have the SHA-256 given with --anchor. Nothing was computed.")
    anc = read_json(f)
    if anc.get("config_sha256") != cfg_sha:
        raise SystemExit("REFUSED: seals_anchor.json was written under another config. Nothing was computed.")
    if not is_rehearsal(cfg):
        if anc.get("manifest_sha256") != (freeze or {}).get("manifest_sha256"):
            raise SystemExit("REFUSED: seals_anchor.json was written under another manifest. Nothing was computed.")
        if not stands_in_logbook(sha):
            raise SystemExit(f"REFUSED: the SHA-256 of seals_anchor.json does not stand in {LOGBOOK.name}. Nothing was computed.")
    anc["sha256"] = sha
    return anc


def check_set_in_anchor(anchor, name, seal=None):
    """A set that is run stands in the anchor with its seal; a set that is not run stands there
    with the reason."""
    if seal is None:
        if name not in (anchor.get("sets_not_run") or {}):
            raise SystemExit(f"REFUSED: set {name} is not run by the config, and the anchor does not list it as not run")
        return True
    if (anchor.get("seals") or {}).get(name) != seal:
        raise SystemExit(f"REFUSED: the seal of set {name} is not the one in seals_anchor.json. Nothing was computed.")
    return True


def append_chain(cfg, root, set_name, stage, path):
    """One line of <root>/chain.jsonl when a job stage ends: the SHA-256 of its record file."""
    path = pathlib.Path(path)
    entry = {"set": set_name, "stage": stage, "file": path.name, "sha256": sha256(path) if path.exists() else None,
             "n_records": len(read_jsonl(path)), "ended": utc_now()}
    if is_rehearsal(cfg):
        entry["what_this_is"] = REHEARSAL_WORDS
    with (pathlib.Path(root) / "chain.jsonl").open("a") as fh:
        fh.write(json.dumps(entry) + "\n")
    return entry


# ---------------------------------------------------------------------------------------------
# run folders and stage logs
# ---------------------------------------------------------------------------------------------
def code_sha256():
    code = {f"137/{f.name}": sha256(f) for f in sorted(HERE.glob("r4_*.py"))}
    code.update({f"137/{f.name}": sha256(f) for f in sorted(HERE.glob("config_*.json"))})
    code.update({rel: sha256(ROOT / rel) for rel in (RULE_LIBRARY, SECOND_CODE, RULE_TEXT)})
    code.update({f"110/{n}": sha256(DIR110 / n) for n in ("r3_lib.py", "r3_predict.py", "r3_candidates.py", "r3_caps.py", "r3_workers.py")})
    code.update({f"rfi/{f.name}": sha256(f) for f in sorted((ROOT / "src" / "rfi").glob("*.py"))})
    code.update({f"080/{n}": sha256(DIR080 / n) for n in ("run_regular_test.py", "lockbox_lib.py", "config_lockbox.json")})
    code["100/label_v2.py"] = sha256(DIR100 / "label_v2.py")
    return code


def open_run_folder(out, cfg, cfg_path, cfg_sha, set_name, script, freeze, anchor_sha=None):
    """Create the folder of one set (or the root, set_name None), or refuse when it was started
    under another config, manifest or anchor (guard 5)."""
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    code = code_sha256()
    used = {"set": set_name, "phase": cfg["phase"], "config": cfg, "config_file": str(cfg_path), "config_sha256": cfg_sha,
            "frozen_config_sha256": cfg["frozen_config"]["sha256"],
            "freeze": {k: v for k, v in (freeze or {}).items() if k != "entries"},
            "anchor_sha256": anchor_sha, "code_sha256": code,
            "python": sys.version.split()[0], "platform": platform.platform(), "script": script,
            "unseal_variable_set": bool(os.environ.get("RFI_UNSEAL_LOCKBOX"))}
    prev = out / "config_used.json"
    if prev.exists():
        old = json.loads(prev.read_text())
        if old.get("config_sha256") != cfg_sha:
            raise SystemExit(f"REFUSED: {out} holds results made with another config ({str(old.get('config_sha256'))[:12]}); "
                             "use a new output folder. Nothing was computed.")
        m_old, m_new = (old.get("freeze") or {}).get("manifest_sha256"), (freeze or {}).get("manifest_sha256")
        if m_old != m_new:
            raise SystemExit(f"REFUSED: {out} was started under another freeze manifest. Nothing was computed.")
        a_old = old.get("anchor_sha256")
        if a_old is not None and anchor_sha is not None and a_old != anchor_sha:
            raise SystemExit(f"REFUSED: {out} was started under another anchor. Nothing was computed.")
        if anchor_sha is None:
            used["anchor_sha256"] = a_old
        changed = sorted(k for k, v in code.items() if old.get("code_sha256", {}).get(k) != v)
        if changed:
            print(f"WARNING: code changed since this folder was started: {changed}", flush=True)
            used["code_changed_during_run"] = sorted(set(old.get("code_changed_during_run", []) + changed))
        elif old.get("code_changed_during_run"):
            used["code_changed_during_run"] = old["code_changed_during_run"]
    write_json(prev, used, cfg)
    return used


def log_start(cfg, out, script, stage, workers=None, set_name=None):
    """One line per START of a stage in stage_starts.jsonl."""
    entry = {"script": script, "stage": stage, "set": set_name, "workers": workers, "started": utc_now()}
    if is_rehearsal(cfg):
        entry["what_this_is"] = REHEARSAL_WORDS
    with (pathlib.Path(out) / "stage_starts.jsonl").open("a") as fh:
        fh.write(json.dumps(entry) + "\n")
    return entry


def log_stage(cfg, out, script, stage, t0, info, workers=None, set_name=None):
    """One line per END of a stage in stages.jsonl (a start that is killed or refused writes none)."""
    entry = {"script": script, "stage": stage, "set": set_name, "workers": workers, "wall_seconds": time.time() - t0,
             "started": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t0)), "load_average": list(os.getloadavg()),
             "nice": os.nice(0), "info": jsonable(info)}
    if is_rehearsal(cfg):
        entry["what_this_is"] = REHEARSAL_WORDS
    with (pathlib.Path(out) / "stages.jsonl").open("a") as fh:
        fh.write(json.dumps(entry, default=str) + "\n")
    return entry


#: A job stage that ends with jobs in error is started again; after this number of starts that
#: ENDED with jobs in error it is over (PROTOCOL_ROUND3.md 8.4, kept by INTERFACE.md section 3).
MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR = 3
JOB_STAGES = ("neighbours", "recheck", "long", "recheck_long")
RECORD_FILE = {"neighbours": "neighbours.jsonl", "recheck": "recheck_tol.jsonl", "long": "neighbours_long.jsonl",
               "recheck_long": "recheck_long.jsonl"}
ID_TAG = {"neighbours": "iso", "recheck": "tol", "long": "long", "recheck_long": "longtol"}


def job_stage_state(out, stage):
    """How the starts of one job stage of a set ended, read from stages.jsonl. The stage is `over`
    when one start ended without the mark `ended_with_jobs_in_error`, or when
    MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR starts ended with it."""
    rows = [r for r in read_jsonl(pathlib.Path(out) / "stages.jsonl") if r.get("stage") == stage]
    n_err = sum(1 for r in rows if (r.get("info") or {}).get("ended_with_jobs_in_error"))
    clean = len(rows) - n_err
    return {"stage": stage, "ended_without_error": clean, "ended_with_jobs_in_error": n_err,
            "over": bool(clean > 0 or n_err >= MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR)}
