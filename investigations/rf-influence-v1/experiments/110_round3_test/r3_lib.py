"""Experiment 110: shared code of the test pipeline of iteration round 3.

STATUS ON 26 DECEMBER 2026: DEVELOPMENT PHASE. Nothing in this folder is frozen. Repaired the
same day after three adversarial reviews (notes/15_round3_review_response.md) and once more after
the last check before the freeze (notes/17_prefreeze_response.md). The pipeline has
been run on development orbits only (config_rehearsal.json). It refuses to prepare, predict or
measure an orbit of a test set (A, D, C2, L, H, U) until the round-3 manifest
ROUND3_FREEZE_MANIFEST.txt exists in the campaign folder and every listed file matches it
(`check_freeze`, `refuse_unfrozen`). The coordinator writes that file; nothing here does.

What is here
    paths, the seal guard, one thread per process, no bytecode beside frozen files;
    reading of the two config files and of the frozen config of the first freeze
    (experiments/080_lockbox/config_lockbox.json, checked against its SHA-256 and against
    FREEZE_MANIFEST.txt), from which the integrator settings, the refinement settings and the
    twist settings are taken unchanged;
    the list of files that a round-3 freeze must cover, and the check against a manifest;
    small file helpers.

Frozen modules of the first freeze (src/rfi, experiments/080_lockbox/lockbox_lib.py and
run_regular_test.py) are imported read-only and never edited. The label of experiment 100
(experiments/100_label_repair/label_v2.py) is imported read-only; it is on the list of files that
the round-3 freeze must cover.
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"      # inherited by the worker processes
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"                         # one thread per process
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Round 3 uses no lock-box opening. Nothing was read.")

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402
import platform  # noqa: E402
import time  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DIR080 = ROOT / "experiments" / "080_lockbox"
DIR100 = ROOT / "experiments" / "100_label_repair"
for _p in (str(ROOT / "src"), str(DIR080), str(DIR100), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

RESULTS = ROOT / "results" / "110_round3_test"
MANIFEST = ROOT / "ROUND3_FREEZE_MANIFEST.txt"       # written by the coordinator at the freeze; absent now
HARD_MAX_WORKERS = 12                                # the machine has 14 cores

PHASE_DEV = "development_rehearsal"
PHASE_TEST = "test"

#: Files of round 3 that the round-3 freeze must cover: every file whose content can change a
#: prediction, a selection, a neighbour run or the per-orbit table. r3_analyse.py (the statistics
#: agent's script) and the generator of set L (experiment 111) are listed although this agent
#: does not write them.
ROUND3_FILES = (
    "experiments/110_round3_test/r3_lib.py",
    "experiments/110_round3_test/r3_candidates.py",
    "experiments/110_round3_test/r3_caps.py",
    "experiments/110_round3_test/r3_predict.py",
    "experiments/110_round3_test/r3_sets.py",
    "experiments/110_round3_test/r3_run.py",
    "experiments/110_round3_test/r3_workers.py",
    "experiments/110_round3_test/r3_tables.py",
    "experiments/110_round3_test/r3_analyse.py",
    "experiments/110_round3_test/config_round3.json",
    "src/rfi_r3/__init__.py",
    "src/rfi_r3/catalog_round3.py",
    "experiments/100_label_repair/label_v2.py",
    "experiments/080_lockbox/FREEZE_MANIFEST.txt",
    # the lists of the catalogue sets A, D, C2 and what they were drawn from
    "results/102_round3_sets/A_candidates.json",
    "results/102_round3_sets/D_candidates.json",
    "results/110_round3_test/sets/C2_candidates.json",
    "results/080_lockbox/liliao_large__nonhier135445/labels.jsonl",
    "data/derived/orbit_index.parquet",
    # the generated sets L, H, U: generator modules, stored copies of the lists, exclusion lists
    "experiments/111_lagrange_rehearsal/lagrange_family.py",
    "experiments/114_unseen_family/unseen_family.py",
    "experiments/114_unseen_family/unseen_family_pro.py",
    "results/114_unseen_family/test_list_records.json",
    "results/114_unseen_family/prograde/test_list_records.json",
    "results/113_lagrange_dev/dev_exclusion_list.json",
    "results/116_hier_dev/dev_exclusion_list.json",
    # comparator C3: one radius per set, fixed from development data before the freeze
    "results/110_round3_test/sets/C3_radii.json",
    # added by the protocol agent on 26 December 2026 (PROTOCOL_ROUND3.md section 8.3): the protocol
    # text, the list file of the freeze, the documents the protocol and the config cite for
    # definitions and statistics, and the unpinned definition of the environment (its two lock
    # files are among the files of the freeze of protocol 1.0 below). No test run starts unless
    # the manifest pins these as well.
    "PROTOCOL_ROUND3.md",
    "experiments/110_round3_test/FREEZE_FILES.txt",
    "notes/13_round3_statistics.md",
    "results/118_cap_judge/frozen_candidates_v2.md",
    "results/106_refine_judge/frozen_candidates.md",
    "env/environment.yml",
    # added by the repair agent on 26 December 2026 after the adversarial reviews
    # (notes/15_round3_review_response.md, findings leakage-2 and leakage-3): the five raw
    # catalogue files from which the frozen loader builds the records of sets A, D and C2 (the
    # loader counts their rows and computes no checksum, so the manifest pins them here), and the
    # table of measured development orbits behind the reported comparator NN.
    "data/raw/liliao_large/non-hierarchical-3b-supplementary_data.txt",
    "data/raw/liliao_large/roadmap/Data/case1_periodic_orbit.dat",
    "data/raw/liliao_large/roadmap/Data/case2_periodic_orbit.dat",
    "data/raw/liliao_large/roadmap/Data/case1_classification.dat",
    "data/raw/liliao_large/roadmap/Data/case2_classification.dat",
    "results/110_round3_test/sets/NN_reference.json",
    # added on 26 December 2026 after the last check before the freeze
    # (notes/17_prefreeze_response.md, finding repairs-R12): the two stored files of opening 1
    # from which stage 1 of set A rebuilds its candidate list (r3_sets.rerun_A reads them).
    "results/080_lockbox/liliao_large__nonhier135445/config_used.json",
    "results/080_lockbox/liliao_large__nonhier135445/sample.json",
)
#: The files of the freeze of protocol 1.0, PROTOCOL.md left out (it carries the amendments and
#: round 3 gets a protocol text of its own). The pipeline imports several of them; the round-3
#: manifest pins all of them again, so that one check covers everything a test run executes.
FIRST_FREEZE_FILES = tuple(ln.split("  ", 1)[1] for ln in (DIR080 / "FREEZE_MANIFEST.txt").read_text().splitlines()
                           if ln.strip() and ln.split("  ", 1)[1] != "PROTOCOL.md")
FREEZE_FILES = ROUND3_FILES + FIRST_FREEZE_FILES


# ---------------------------------------------------------------------------------------------
# guards and process rules
# ---------------------------------------------------------------------------------------------
def require_sealed():
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Round 3 uses no lock-box opening.")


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


def banner(cfg, what):
    """First line of every console summary: which phase this run belongs to."""
    if cfg["phase"] == PHASE_DEV:
        return (f"DEVELOPMENT PHASE (rehearsal on development orbits; nothing here is a test result): {what}")
    return f"ROUND 3 TEST RUN (frozen files checked against {MANIFEST.name}): {what}"


# ---------------------------------------------------------------------------------------------
# files
# ---------------------------------------------------------------------------------------------
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for buf in iter(lambda: fh.read(1 << 22), b""):
            h.update(buf)
    return h.hexdigest()


def _default(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return str(o)


def write_json(path, obj):
    """Same writer as experiments 080, 090 and 102 (indent 1, final newline)."""
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, default=_default) + "\n")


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
    resumed stage retries them. Returns the number of dropped error lines."""
    path = pathlib.Path(path)
    if not path.exists():
        return 0
    rows = read_jsonl(path)
    keep = [r for r in rows if r.get(key) != bad]
    with open(path) as fh:
        n_lines = sum(1 for _ in fh)
    if len(keep) != len(rows) or len(rows) != n_lines:
        # written beside the file and renamed, so that an interruption during the rewrite cannot
        # lose finished lines (review finding code-11)
        tmp = path.with_name(path.name + ".rewrite_tmp")
        with open(tmp, "w") as fh:
            fh.write("".join(json.dumps(r) + "\n" for r in keep))
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    return len(rows) - len(keep)


def safe_name(text):
    import re
    return re.sub(r"[^A-Za-z0-9._-]", "_", str(text))


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, complex):
        return [o.real, o.imag]
    return o


# ---------------------------------------------------------------------------------------------
# configs
# ---------------------------------------------------------------------------------------------
def load_config(path):
    """(config, absolute path, SHA-256). The config must name its phase."""
    path = pathlib.Path(path)
    path = path if path.is_absolute() else (pathlib.Path.cwd() / path)
    path = path.resolve()
    cfg = json.loads(path.read_text())
    if cfg.get("phase") not in (PHASE_DEV, PHASE_TEST):
        raise SystemExit(f"REFUSED: {path.name} must say phase = '{PHASE_DEV}' or '{PHASE_TEST}'")
    return cfg, path, sha256(path)


def frozen_config(cfg):
    """The frozen configuration of the first freeze, refused when its SHA-256 differs from the one
    written in the round-3 config or from its entry in FREEZE_MANIFEST.txt. Round 3 takes from it,
    unchanged: labels (labeller A at rung 0), refine, scores (the twist calculation), o3.run (the
    neighbour runs) and analysis.censor_factor."""
    f = ROOT / cfg["frozen_config"]["file"]
    sha = sha256(f)
    if sha != cfg["frozen_config"]["sha256"]:
        raise SystemExit(f"REFUSED: {f} has SHA-256 {sha}, not the one written in the round-3 config")
    if sha not in (DIR080 / "FREEZE_MANIFEST.txt").read_text().split():
        raise SystemExit(f"REFUSED: {f} is not the file listed in FREEZE_MANIFEST.txt")
    return json.loads(f.read_text())


def run_cfg_for(frozen, n_periods, mid, **over):
    """Run settings of one neighbour job: o3.run of the frozen config with the horizon of the set."""
    c = dict(frozen["o3"]["run"])
    c["n_periods"] = int(n_periods)
    c["horizons"] = [int(mid), int(n_periods)]
    c.update(over)
    return c


def first_freeze_state():
    """Which of the 36 files of the first freeze equal their checksum now. PROTOCOL.md carries the
    amendments and is expected to differ (LOGBOOK.md entry 11)."""
    rows = [ln.split("  ", 1) for ln in (DIR080 / "FREEZE_MANIFEST.txt").read_text().splitlines() if ln.strip()]
    diff = [rel for sha, rel in rows if not (ROOT / rel).exists() or sha256(ROOT / rel) != sha]
    return {"n_files": len(rows), "n_equal": len(rows) - len(diff), "differ": diff}


# ---------------------------------------------------------------------------------------------
# the round-3 freeze (the manifest is the coordinator's act; nothing here writes it by default)
# ---------------------------------------------------------------------------------------------
def freeze_lines(files=FREEZE_FILES):
    out = []
    for rel in files:
        p = ROOT / rel
        out.append(f"{sha256(p) if p.exists() else 'MISSING' + ' ' * 57}  {rel}")
    return out


def manifest_entries():
    """({path: SHA-256}, malformed lines) of the round-3 manifest. A line counts only in the form
    "<SHA-256 of 64 hexadecimal characters><two spaces><path>"; an empty line is passed over; any
    other line is returned as malformed, and the manifest then does not hold (findings
    testpath-TP-9 and repairs-R13 of the last check before the freeze)."""
    want, bad = {}, []
    for ln in MANIFEST.read_text().splitlines():
        if not ln.strip():
            continue
        sha, sep, rel = ln.partition("  ")
        if not sep or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha) or not rel.strip() or rel in want:
            bad.append(ln)
            continue
        want[rel] = sha
    return want, bad


def manifest_state():
    """{"exists", "holds", "missing", "differ"} of the round-3 manifest; raises nothing."""
    if not MANIFEST.exists():
        return {"exists": False, "holds": False, "missing": list(FREEZE_FILES), "differ": []}
    want, bad = manifest_entries()
    if bad:
        return {"exists": True, "holds": False, "missing": [rel for rel in FREEZE_FILES if rel not in want], "differ": [],
                "malformed_lines": len(bad), "n_files": len(want)}
    missing = [rel for rel in FREEZE_FILES if rel not in want]
    diff = [rel for rel, sha in want.items() if not (ROOT / rel).exists() or sha256(ROOT / rel) != sha]
    return {"exists": True, "holds": not missing and not diff, "missing": missing, "differ": diff, "n_files": len(want)}


def _test_list_ids():
    """Ids named in the candidate files of the catalogue test sets (text search of the files)."""
    import re
    ids = set()
    for rel in ("results/102_round3_sets/A_candidates.json", "results/102_round3_sets/D_candidates.json",
                "results/110_round3_test/sets/C2_candidates.json"):
        f = ROOT / rel
        if f.exists():
            ids |= set(re.findall(r'"(liliao_large:[A-Za-z0-9_]+:[0-9._]+)"', f.read_text()))
    return ids


#: id prefixes of the generated test lists; every id of the family hpro114 is blind (decision U4)
TEST_ID_PREFIXES = ("lag111-T", "hier114-T", "hpro114")


def refuse_unfrozen(ids, what="compute on"):
    """Second lock, independent of the phase a config states: stop when any of `ids` is an orbit
    of a test set (a candidate of A, D or C2; a member of the test list of L or H; any orbit of
    the family hpro114) and the round-3 manifest does not exist or does not hold. Called before
    every label, preparation, prediction and neighbour job. Returns the number of test ids."""
    ids = [str(i) for i in ids]
    hit = [i for i in ids if i.startswith(TEST_ID_PREFIXES)]
    if not hit:
        listed = _test_list_ids()
        hit = [i for i in ids if i in listed]
    if hit:
        st = manifest_state()
        if not st["holds"]:
            raise SystemExit(f"REFUSED to {what} {len(hit)} orbits of a test set: {MANIFEST.name} "
                             + ("does not exist" if not st["exists"] else "does not hold")
                             + " in the campaign folder. No orbit of A, D, C2, L, H or U is prepared, predicted or "
                               "measured before the round-3 freeze. Nothing was computed.")
    return len(hit)


def check_freeze(cfg):
    """For a config of phase 'test': stop unless ROUND3_FREEZE_MANIFEST.txt exists and every file
    it lists has the listed SHA-256, and every file of FREEZE_FILES is listed. For the development
    rehearsal: return a note and stop nothing. Returns a dict for config_used.json."""
    if cfg["phase"] == PHASE_DEV:
        return {"phase": PHASE_DEV, "manifest": None,
                "note": "development rehearsal: no manifest is needed and none was checked"}
    if not MANIFEST.exists():
        raise SystemExit(f"REFUSED: phase 'test' and {MANIFEST.relative_to(ROOT)} does not exist in the campaign folder. "
                         "No orbit of a test set (A, D, C2, L, H, U) is prepared, predicted or measured before the "
                         "round-3 freeze. Nothing was computed.")
    want, bad = manifest_entries()
    if bad:
        raise SystemExit(f"REFUSED: the round-3 manifest does not hold: {len(bad)} of its lines do not have the form "
                         "'<SHA-256><two spaces><path>' or name a file twice. The manifest holds one such line per file "
                         "and nothing else. Nothing was computed.")
    missing = [rel for rel in FREEZE_FILES if rel not in want]
    diff = [rel for rel, sha in want.items() if not (ROOT / rel).exists() or sha256(ROOT / rel) != sha]
    if missing or diff:
        raise SystemExit(f"REFUSED: the round-3 manifest does not hold: not listed {missing}; differ {diff}. "
                         "Nothing was computed.")
    return {"phase": PHASE_TEST, "manifest": str(MANIFEST.relative_to(ROOT)), "manifest_sha256": sha256(MANIFEST),
            "n_files": len(want)}


# ---------------------------------------------------------------------------------------------
# the fixed predictions of one set (review findings leakage-1, leakage-15, leakage-16, code-4)
# ---------------------------------------------------------------------------------------------
#: the three things that predictions.sha256 fixes, in the order of its lines
SEALED_NAMES = ("predictions.csv", "selection.json", "prep_rows_of_selected_orbits")


#: keys of the stored reference orbit that hold a run time, not a property of the orbit
ORB_TIMING_KEYS = ("cpu_per_period",)


def prep_digest(run_dir, selected_ids=None):
    """SHA-256 over what stage 2 takes from prep.jsonl for the selected orbits of a set, in
    selection order: for each orbit the JSON text (sorted keys) of {"id", "orb"}, where `orb` is
    the reference state with the scales that every neighbour draw and every neighbour run of the
    orbit starts from. predictions.csv does not hold these numbers; this digest fixes them with
    the predictions, before any neighbour run. The one run-time field of `orb` (cpu_per_period,
    which no later step reads) is left out, so that the digest, and with it the seal, is a
    function of the orbits alone and comes out the same when stage 1 is run again from nothing
    on the same machine and environment."""
    run_dir = pathlib.Path(run_dir)
    if selected_ids is None:
        selected_ids = [e["id"] for e in json.loads((run_dir / "selection.json").read_text())["entries"] if e["selected"]]
    prep = {r["id"]: r for r in read_jsonl(run_dir / "prep.jsonl") if r.get("status") == "ok"}
    h = hashlib.sha256()
    for i in selected_ids:
        if i not in prep:
            raise SystemExit(f"REFUSED: a selected orbit of {run_dir.name} has no preparation row with status ok in prep.jsonl")
        orb = {k: v for k, v in prep[i]["orb"].items() if k not in ORB_TIMING_KEYS}
        h.update((json.dumps({"id": i, "orb": orb}, sort_keys=True) + "\n").encode())
    return h.hexdigest()


def seal_of(shas):
    """The one checksum that stands for the fixed predictions of a set: SHA-256 of the three
    lines "<SHA-256><two spaces><name>" of SEALED_NAMES. It is printed by stage 1, written into
    LOGBOOK.md, and asked for by every later stage of a test run (option --seal)."""
    text = "".join(f"{shas[n]}  {n}\n" for n in SEALED_NAMES)
    return hashlib.sha256(text.encode()).hexdigest()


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


def check_predictions_fixed(run_dir, seal=None):
    """Stop unless predictions.sha256 exists in the folder of a set and equals predictions.csv,
    selection.json and the preparation rows of the selected orbits as they are now. With `seal`
    (the checksum logged after stage 1): stop unless it is the seal of the file. Returns
    {name: SHA-256, "seal": seal}. Called before every neighbour run, before the tables are
    built and by the analysis."""
    run_dir = pathlib.Path(run_dir)
    got = read_sealed(run_dir)
    if got is None:
        raise SystemExit(f"REFUSED: {run_dir / 'predictions.sha256'} does not exist. Stage 1 (predict) must write the predictions "
                         "and their SHA-256 before any neighbour run of the set.")
    for fname in SEALED_NAMES:
        if fname not in got:
            raise SystemExit(f"REFUSED: predictions.sha256 in {run_dir} records no SHA-256 for {fname}")
    for fname in ("predictions.csv", "selection.json"):
        if not (run_dir / fname).exists() or sha256(run_dir / fname) != got[fname]:
            raise SystemExit(f"REFUSED: {run_dir / fname} does not have the SHA-256 recorded in predictions.sha256")
    if prep_digest(run_dir) != got["prep_rows_of_selected_orbits"]:
        raise SystemExit(f"REFUSED: the preparation rows of the selected orbits in {run_dir / 'prep.jsonl'} do not have the "
                         "SHA-256 recorded in predictions.sha256")
    out = {n: got[n] for n in SEALED_NAMES}
    out["seal"] = seal_of(out)
    if seal is not None and str(seal).strip().lower() != out["seal"]:
        raise SystemExit(f"REFUSED: the seal given (--seal) is not the seal of the fixed predictions in {run_dir}. "
                         "The seal is the checksum that stage 1 printed and that was written into LOGBOOK.md.")
    return out


def check_all_sets_predicted(cfg, out_root=None):
    """Stop unless the predictions of EVERY set of the config's `order_of_sets` are fixed
    (predictions.sha256 exists and holds). Stage 2 of a test run calls this: no neighbour of any
    set is integrated before the predictions of all sets are written (PROTOCOL_ROUND3.md section
    8.4, step 1). Returns {set: seal}."""
    root = pathlib.Path(out_root) if out_root is not None else ROOT / cfg["out_root"]
    seals, missing = {}, []
    for name in cfg.get("order_of_sets") or list(cfg["sets"]):
        if read_sealed(root / name) is None:
            missing.append(name)
            continue
        seals[name] = check_predictions_fixed(root / name)["seal"]
    if missing:
        raise SystemExit(f"REFUSED: no predictions.sha256 yet for the sets {missing}. In a test run the predictions of all sets "
                         "are written, and their seals logged, before any neighbour run of any set. Nothing was computed.")
    return seals


# ---------------------------------------------------------------------------------------------
# run folders
# ---------------------------------------------------------------------------------------------
def code_sha256():
    # the files of this folder that a run executes (those of the freeze list); the development-only scripts are left out
    code = {f"110/{f.name}": sha256(f) for f in sorted(HERE.glob("r3_*.py")) if f"experiments/110_round3_test/{f.name}" in ROUND3_FILES}
    code.update({f"110/{f.name}": sha256(f) for f in sorted(HERE.glob("config_*.json"))})
    code.update({f"rfi_r3/{f.name}": sha256(f) for f in sorted((ROOT / "src" / "rfi_r3").glob("*.py"))})
    code.update({f"rfi/{f.name}": sha256(f) for f in sorted((ROOT / "src" / "rfi").glob("*.py"))})
    code.update({f"080/{n}": sha256(DIR080 / n) for n in ("run_regular_test.py", "lockbox_lib.py", "config_lockbox.json")})
    code["100/label_v2.py"] = sha256(DIR100 / "label_v2.py")
    return code


def open_run_folder(out, cfg, cfg_path, cfg_sha, set_name, script, freeze_info):
    """Create the folder of one set, or refuse when it was started with another config."""
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    code = code_sha256()
    used = {"set": set_name, "phase": cfg["phase"], "config": cfg, "config_file": str(cfg_path), "config_sha256": cfg_sha,
            "frozen_config_sha256": cfg["frozen_config"]["sha256"], "freeze": freeze_info, "code_sha256": code,
            "python": sys.version.split()[0], "platform": platform.platform(), "script": script,
            "unseal_variable_set": bool(os.environ.get("RFI_UNSEAL_LOCKBOX"))}
    prev = out / "config_used.json"
    if prev.exists():
        old = json.loads(prev.read_text())
        if old.get("config_sha256") != cfg_sha:
            raise SystemExit(f"REFUSED: {out} holds results made with another config "
                             f"({old.get('config_sha256', '?')[:12]}); use a new output folder.")
        m_old, m_new = (old.get("freeze") or {}).get("manifest_sha256"), (freeze_info or {}).get("manifest_sha256")
        if m_old != m_new:
            # review finding leakage-16: one manifest for every stage of a set
            raise SystemExit(f"REFUSED: {out} was started under another freeze manifest (SHA-256 {str(m_old)[:12]}...) than the one "
                             f"that holds now ({str(m_new)[:12]}...). Nothing was computed.")
        changed = sorted(k for k, v in code.items() if old.get("code_sha256", {}).get(k) != v)
        if changed:
            print(f"WARNING: code changed since this folder was started: {changed}", flush=True)
            used["code_changed_during_run"] = sorted(set(old.get("code_changed_during_run", []) + changed))
        elif old.get("code_changed_during_run"):
            used["code_changed_during_run"] = old["code_changed_during_run"]
    write_json(prev, used)
    return used


def log_stage(out, script, stage, t0, info, workers=None):
    entry = {"script": script, "stage": stage, "workers": workers, "wall_seconds": time.time() - t0,
             "started": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)),
             "load_average": list(os.getloadavg()), "nice": os.nice(0), "info": jsonable(info)}
    with (pathlib.Path(out) / "stages.jsonl").open("a") as fh:
        fh.write(json.dumps(entry, default=str) + "\n")
    return entry


def log_start(out, script, stage, workers=None):
    """One line per START of a stage in stage_starts.jsonl, with the number of worker processes of
    that start. stages.jsonl gets a line only when a stage ends (without an error, or with jobs
    in error), so a stage that was killed and resumed shows as a start without an end here
    (review finding code-11)."""
    with (pathlib.Path(out) / "stage_starts.jsonl").open("a") as fh:
        fh.write(json.dumps({"script": script, "stage": stage, "workers": workers,
                             "started": time.strftime("%Y-%m-%d %H:%M:%S")}) + "\n")


#: A job stage (neighbours, second, recheck) that ends with jobs in error is started again; after
#: this number of starts that ENDED with jobs in error it is over, and an orbit that still lacks a
#: neighbour is a technical failure (PROTOCOL_ROUND3.md sections 7.7 and 8.4).
MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR = 3
JOB_STAGES = ("neighbours", "second", "recheck")


def job_stage_state(out, stage):
    """How the starts of one job stage of a set ended, read from stages.jsonl. A start that ended
    writes one line there: without the mark `ended_with_jobs_in_error` when every planned job has
    a usable record, with it when a job was lost, ended with status 'error' or lacks its linear
    excursion. A start that was killed writes no line and is not counted. The stage is `over`
    when one start ended without the mark, or when MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR starts
    ended with it (findings testpath-TP-5 and coldread-F1, -F3 of the last check before the
    freeze)."""
    rows = [r for r in read_jsonl(pathlib.Path(out) / "stages.jsonl") if r.get("stage") == stage]
    n_err = sum(1 for r in rows if (r.get("info") or {}).get("ended_with_jobs_in_error"))
    clean = len(rows) - n_err
    return {"stage": stage, "ended_without_error": clean, "ended_with_jobs_in_error": n_err,
            "over": bool(clean > 0 or n_err >= MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR)}


def finite(x):
    return x is not None and isinstance(x, (int, float)) and math.isfinite(x)
