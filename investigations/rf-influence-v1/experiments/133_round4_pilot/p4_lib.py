"""Round 4, experiment 133 (pilot code): shared helpers of the pilot worker, the pilot runner, the
gate script, the ladder script, the cost script and the prediction dry run.

STATUS ON 27 DECEMBER 2026: DEVELOPMENT PHASE of round 4, before the round-4 freeze. Written by a
research agent (task label `pilot-code`) for the coordinator, as LOGBOOK.md entry 26, decisions 6
and 4, ask. Nothing here is frozen and nothing here is a test result. This code has been run on
development orbits of rounds 1 to 3 only.

What this module holds
    paths, one thread per process, no bytecode beside frozen files, the seal guard;
    the numbers of the pilot as the first pre-pilot lock states them (sections 3.3, 3.4, 8, 9, 10)
    with the one change of LOGBOOK.md entry 26, decision 4 (gate criterion d);
    the LOCK GUARD: no pilot stage starts unless the SHA-256 of PREPILOT_LOCK_ROUND4.md as it is
    now stands in LOGBOOK.md, is not the checksum of the first lock (which entry 26 did not
    accept), and the lock (or the checksum file of this folder that the lock names) covers the
    code that is about to run;
    the two modes: "pilot" (orbits of the pilot selection of experiment 131, read at run time) and
    "rehearsal" (development orbits; every file name and every record says so; an orbit id that
    begins with r4 is refused);
    how the pilot selection and the records are read (nothing of them is written into this code);
    label A (label v2 as frozen) and the diagnostic label B read from a pilot record; the fields
    that label v2 reads; share per rung; rho_50 with its code;
    the journal and the stage log.

The blind rule (LOGBOOK.md entry 24; first lock section 8.2)
    A pilot may compute and store: the blind quantities of the orbit (the orbit, its closure, its
    linear stability label, its scales, mu), the level shift of every draw, neighbour runs with
    every part of label v2, share per rung, rho_50, CPU time, and for N1 the labels a second time
    with the excursion sampled per revolution. Nothing in this folder computes a candidate radius
    (rho_geo, rho_res, E_perp, rho_S2, form R, form V or another), a score built on the twist, or
    a comparison of a prediction with an outcome. The prediction dry run (p4_predict_dryrun.py)
    calls the rule library inside a worker that keeps only "ran" or the error text and CPU time.

Frozen modules (src/rfi, experiments/080_lockbox, experiments/100_label_repair/label_v2.py,
experiments/110_round3_test/r3_workers.py and r3_lib.py) and experiment 114's u_lib.py are
imported read-only and never edited. RFI_UNSEAL_LOCKBOX is never set; no file under data/ is
opened by this folder.
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"      # inherited by the worker processes
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"                         # one thread per process
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 133 never unseals. Nothing was read.")

import collections  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402
import time  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DIR080 = ROOT / "experiments" / "080_lockbox"
DIR100 = ROOT / "experiments" / "100_label_repair"
DIR110 = ROOT / "experiments" / "110_round3_test"
DIR114 = ROOT / "experiments" / "114_unseen_family"
DIR131 = ROOT / "experiments" / "131_round4_families"
DIR132 = ROOT / "experiments" / "132_round4_rule"
for _p in (ROOT / "src", DIR080, DIR100, DIR110, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402

RESULTS = ROOT / "results" / "133_round4_pilot"
LOCK = ROOT / "PREPILOT_LOCK_ROUND4.md"
LOCK_LIST = ROOT / "PREPILOT_LOCK_ROUND4.sha256"
LOGBOOK = ROOT / "LOGBOOK.md"
OWN_SHA_FILE = HERE / "SHA256.txt"
SELECTION = ROOT / "results" / "131_round4_families" / "pilot_selection.json"
LISTS_SHA = ROOT / "results" / "131_round4_families" / "LISTS_SHA256.txt"
REHEARSAL_SELECTION = HERE / "rehearsal_dev_selection.json"

#: SHA-256 of the FIRST pre-pilot lock. LOGBOOK.md entry 26 names it and says "This lock is not
#: the registered lock". The guard refuses it although its checksum stands in the logbook.
FIRST_LOCK_SHA256 = "ab066f1450bdf44e916d5170ba2f0cd436b90ab2ae902004a4e889472bfd6fe3"
#: the frozen configuration of the first freeze (first lock, section 3.4)
FROZEN_CONFIG = DIR080 / "config_lockbox.json"
FROZEN_CONFIG_SHA256 = "ca2bcb71238e4f7229af1fdd873e8f8b5671f0801e2685abe0547d90c7442c92"
LABEL_V2_SHA256 = "461b7ceca9630bbf043be6a8d9a024ac53eb2a0d5c8b932e316de9b81d0095ce"

MODE_PILOT = "pilot"
MODE_REHEARSAL = "rehearsal"
REHEARSAL_WORDS = "rehearsal on development orbits"
REHEARSAL_PREFIX = "rehearsal_on_development_orbits__"
PILOT_WORDS = ("pilot of round 4, before the round-4 freeze: a blind measurement of neighbours on orbits of the "
               "pilot selection, which belong to no test list")
PILOT_FAMILIES = ("N1", "N2", "N3")              # K and U4 have no pilot (first lock, section 8.1)
REHEARSAL_FAMILY = "DEV"
HARD_MAX_WORKERS = 12                            # the machine has 14 cores

# ---------------------------------------------------------------------------------------------
# the numbers of the pilot (first lock, sections 3.3, 3.4, 8.2, 8.3, 9.1, 10; entry 26, decision 4)
# ---------------------------------------------------------------------------------------------
#: grid of section 9.1, step 1: g_j = 10^(-j/4) rounded to three significant digits, j = 1 .. 24,
#: as the lock prints it (going down from 0.562)
GRID_AS_LOCKED = (0.562, 0.316, 0.178, 0.1, 0.0562, 0.0316, 0.0178, 0.01, 0.00562, 0.00316, 0.00178, 0.001,
                  0.000562, 0.000316, 0.000178, 0.0001, 5.62e-05, 3.16e-05, 1.78e-05, 1e-05, 5.62e-06, 3.16e-06,
                  1.78e-06, 1e-06)
#: the pilot ladder, written as the round-3 ladders are written: going up, rung number 0 first.
#: The rung number of the sampler seed is the position in this list, counted from 0.
PILOT_LADDER = tuple(sorted(GRID_AS_LOCKED))
N_NEIGHBOURS = 16                                # per rung in a pilot
N_PERIODS = 2000                                 # horizon of the label
MID_PERIODS = 1000                               # the second horizon that every round-3 run reads
RECHECK_STEP = 4                                 # pilot re-check: every neighbour index that is a multiple of 4
RECHECK_TOL = 1e-15
BASE_SEED = 20261224                             # frozen sampler seed (checked against the frozen config)
N_IN_SCOPE_PILOT = 16                            # in-scope pilot orbits per family (8 plain, 8 edge)
N_UNSTABLE_PILOT = 2
N_GATE_ORBITS = 2
SAMPLES_A = 16                                   # label A: excursion samples per period

#: the gate (first lock, section 8.3; criterion d as replaced by entry 26, decision 4)
GATE_NEIGHBOURS = N_GATE_ORBITS * len(PILOT_LADDER) * N_NEIGHBOURS            # 768
GATE_RECHECKED = GATE_NEIGHBOURS // RECHECK_STEP                              # 192
GATE_LIMITS = {
    "a": {"fails_from": 1, "of": GATE_NEIGHBOURS, "text": "a record lacks a field that label v2 reads"},
    "b": {"fails_from": 16, "of": GATE_NEIGHBOURS, "text": "label A and label B differ on more than 2 % of the neighbours"},
    "c": {"fails_from": 8, "of": GATE_NEIGHBOURS, "text": "1 % or more of the runs end at the step limit"},
    "d": {"fails_from": 8, "of": GATE_NEIGHBOURS,
          "text": "1 % or more of the neighbours miss the energy condition of the label (relative energy error above "
                  "1e-9) while meeting every other condition of 'regular' (entry 26, decision 4)"},
    "e": {"fails_from": 2, "of": GATE_RECHECKED,
          "text": "1 % or more of the neighbours run again at integrator tolerance 1e-15 change label"},
}
B16_NEIGHBOURS = N_IN_SCOPE_PILOT * len(PILOT_LADDER) * N_NEIGHBOURS           # 6,144
B16_FAILS_FROM = 123


def fails_from_more_than(share, n):
    """Smallest whole count that is MORE than `share` of n (criterion b: "more than 2 %")."""
    return int(math.floor(share * n + 1e-9)) + 1


def fails_from_at_least(share, n):
    """Smallest whole count that is `share` of n OR MORE (criteria c, d, e: "1 % or more")."""
    return max(1, int(math.ceil(share * n - 1e-9)))


def gate_limits(n_gate, n_rechecked):
    """The whole-number limits of the gate for a plan with n_gate gate neighbours of which
    n_rechecked are run again. For the registered plan (768 and 192) these are the numbers of the
    lock (16, 8, 8, 2), which `check_limits` asserts; for a reduced rehearsal plan they are formed
    from the same percentages and are not registered numbers."""
    return {"a": 1, "b": fails_from_more_than(0.02, n_gate), "c": fails_from_at_least(0.01, n_gate),
            "d": fails_from_at_least(0.01, n_gate), "e": fails_from_at_least(0.01, n_rechecked)}


def check_limits():
    got = gate_limits(GATE_NEIGHBOURS, GATE_RECHECKED)
    want = {k: v["fails_from"] for k, v in GATE_LIMITS.items()}
    if got != want or GATE_NEIGHBOURS != 768 or GATE_RECHECKED != 192:
        raise RuntimeError(f"gate limits by percentage {got} are not the whole numbers of the lock {want}")
    if fails_from_more_than(0.02, B16_NEIGHBOURS) != B16_FAILS_FROM or B16_NEIGHBOURS != 6144:
        raise RuntimeError("the limit of criterion b on 16 orbits is not 123 of 6,144")
    return True


def registered_plan():
    """The plan of a pilot as the lock fixes it (sections 3.4, 8.2, 8.3)."""
    return {"ladder": list(PILOT_LADDER), "n_neighbours": N_NEIGHBOURS, "n_periods": N_PERIODS, "mid_periods": MID_PERIODS,
            "recheck_step": RECHECK_STEP, "recheck_tol": RECHECK_TOL, "registered_size": True}


def reduced_rehearsal_plan():
    """A small plan for the tests of this folder (rehearsal on development orbits only): every
    fourth rung of the pilot ladder, 4 neighbours per rung, 200 periods."""
    return {"ladder": list(PILOT_LADDER[3::4]), "n_neighbours": 4, "n_periods": 200, "mid_periods": 100,
            "recheck_step": RECHECK_STEP, "recheck_tol": RECHECK_TOL, "registered_size": False}
LARGE_SHIFT = 0.05                               # level shift above which a rung is named (section 9.1; P3 6.8)

#: cost rules (first lock, section 10; entry 26, decision 12)
COST = {
    "ceiling_cpu_hours": 200.0,
    "neighbours_per_rung_test": 32,
    "main_K_cpu_hours": 3.0,
    "main_U4_cpu_hours": 6.5,
    "recheck_factor": 0.13,
    "long_rungs": 6,
    "long_factor_N2_N3": 16 * 1.3,
    "long_factor_N1": 4 * 1.3,
    "stage1_and_second_code_cpu_hours": 5.0,
    # orbits that the walk takes by the stored labels, as the FIRST lock counts them (section 10);
    # p4_cost.py takes other numbers on the command line when the rebuilt lock states others
    "orbits_measured_first_lock": {"N1": 72, "N2": 84, "N3": 80},
    "horizon_list_orbits": {"N1": 8, "N2": 24, "N3": 24},
    "horizon_list_orbits_after_cut_3": 16,
    "orbits_fewer_after_a_quota_cut": 16,          # quota 64 -> 48
    "cuts": ("1: the horizon list of N1", "2: control U4",
             "3: the horizon lists of N2 and N3 from 24 to 16 orbits each",
             "4: the quota of N1 from 64 to 48", "5: the quota of N3 from 64 to 48"),
}


def check_grid():
    """The locked grid is 10^(-j/4) rounded to three significant digits, j = 1 .. 24."""
    made = tuple(float("%.3g" % (10.0 ** (-j / 4.0))) for j in range(1, 25))
    if made != GRID_AS_LOCKED:
        raise RuntimeError("the grid written in p4_lib.py is not 10^(-j/4) rounded to three significant digits")
    if len(PILOT_LADDER) != 24 or PILOT_LADDER[0] != 1e-06 or PILOT_LADDER[-1] != 0.562:
        raise RuntimeError("the pilot ladder does not run from 1e-06 to 0.562 in 24 rungs")
    return True


check_grid()
check_limits()


# ---------------------------------------------------------------------------------------------
# small file helpers
# ---------------------------------------------------------------------------------------------
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for buf in iter(lambda: fh.read(1 << 22), b""):
            h.update(buf)
    return h.hexdigest()


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, pathlib.Path):
        return str(o)
    return o


def write_json(path, obj):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(jsonable(obj), indent=1) + "\n")


def write_text(path, text):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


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


def append_jsonl(path, obj):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as fh:
        fh.write(json.dumps(jsonable(obj)) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def drop_unusable_lines(path, bad=lambda r: r.get("status") == "error"):
    """Remove lines for which `bad` holds and lines cut by an interrupted run, so that a resumed
    stage runs those jobs again. The file is written beside itself and renamed. Returns the number
    of complete lines removed."""
    path = pathlib.Path(path)
    if not path.exists():
        return 0
    rows = read_jsonl(path)
    keep = [r for r in rows if not bad(r)]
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


def utc_now():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()) + " GMT"


def n_workers(asked):
    w = int(asked)
    if w < 1 or w > HARD_MAX_WORKERS:
        raise SystemExit(f"REFUSED: {w} workers; 1 to {HARD_MAX_WORKERS} worker processes are allowed")
    return w


# ---------------------------------------------------------------------------------------------
# modes, folders, file names, the stamp of a record
# ---------------------------------------------------------------------------------------------
class Mode:
    """Where a run writes and what every record says. `out_root` may be given only for a
    rehearsal (the tests write to a scratch folder)."""

    def __init__(self, rehearsal, out_root=None):
        self.rehearsal = bool(rehearsal)
        self.name = MODE_REHEARSAL if self.rehearsal else MODE_PILOT
        if out_root is not None and not self.rehearsal:
            raise SystemExit("REFUSED: the output folder of a pilot is fixed (results/133_round4_pilot/pilot)")
        self.root = pathlib.Path(out_root) if out_root is not None else RESULTS / ("rehearsal_dev" if self.rehearsal else "pilot")

    def families(self):
        return (REHEARSAL_FAMILY,) if self.rehearsal else PILOT_FAMILIES

    def fam_dir(self, family):
        if family not in self.families():
            raise SystemExit(f"REFUSED: family {family!r} is not one of {self.families()} in mode {self.name}")
        return self.root / family

    def fname(self, base):
        return (REHEARSAL_PREFIX + base) if self.rehearsal else base

    def path(self, family, base):
        return self.fam_dir(family) / self.fname(base)

    def top(self, base):
        return self.root / self.fname(base)

    def words(self):
        return REHEARSAL_WORDS if self.rehearsal else PILOT_WORDS

    def stamp(self, obj):
        """Put the words of the mode into a record (dict). In a rehearsal every record says
        "rehearsal on development orbits"."""
        obj["what_this_is"] = self.words()
        return obj

    def md_head(self, title):
        if self.rehearsal:
            return (f"# {title}: REHEARSAL ON DEVELOPMENT ORBITS\n\n*This file is a rehearsal on development orbits of rounds 1 to 3. "
                    "No orbit of a round-4 family was used. No number here says anything about a round-4 family, about a "
                    "ladder of the test or about the cost of the test.*\n\n")
        return (f"# {title}\n\n*Round 4, pilot stage, before the round-4 freeze. Written by a script of "
                "experiments/133_round4_pilot/; purely mechanical. Pilot orbits belong to no test list. No candidate "
                "radius and no prediction was computed or compared.*\n\n")


def refuse_r4_in_rehearsal(ids):
    hit = [i for i in ids if str(i).lower().startswith("r4")]
    if hit:
        raise SystemExit(f"REFUSED: --rehearsal-dev and an orbit id that begins with r4 ({hit[0]}). A rehearsal runs on "
                         "development orbits of rounds 1 to 3 only. Nothing was computed.")


# ---------------------------------------------------------------------------------------------
# the lock guard
# ---------------------------------------------------------------------------------------------
def own_sha_table():
    """{file name: SHA-256} as SHA256.txt of this folder states it ({} when the file is absent)."""
    out = {}
    if OWN_SHA_FILE.exists():
        for line in OWN_SHA_FILE.read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                sha, name = line.split(None, 1)
                out[name.strip()] = sha.strip()
    return out


def lock_guard(executed, lock=None, logbook=None, lock_list=None, own_sha_file=None):
    """Stop unless all of these hold; returns a dict for the journal.
    1. PREPILOT_LOCK_ROUND4.md exists, and its SHA-256 (computed now) stands in the text of
       LOGBOOK.md.
    2. That SHA-256 is not the checksum of the first lock, which LOGBOOK.md entry 26 names as
       not accepted.
    3. Every file of `executed` (code of this folder that the run is about to execute) is covered
       by the lock: its SHA-256 stands in the lock or in PREPILOT_LOCK_ROUND4.sha256, or the
       SHA-256 of this folder's SHA256.txt stands there and SHA256.txt states the file's SHA-256.
    The paths can be replaced in tests."""
    lock = pathlib.Path(lock or LOCK)
    logbook = pathlib.Path(logbook or LOGBOOK)
    lock_list = pathlib.Path(lock_list or LOCK_LIST)
    own_sha_file = pathlib.Path(own_sha_file or OWN_SHA_FILE)
    if not lock.exists():
        raise SystemExit(f"REFUSED: {lock.name} does not exist. No pilot neighbour is run without the pre-pilot lock. "
                         "Nothing was computed.")
    sha = sha256(lock)
    if sha == FIRST_LOCK_SHA256:
        raise SystemExit(f"REFUSED: {lock.name} is the first pre-pilot lock (SHA-256 {sha}), which LOGBOOK.md entry 26 did "
                         "not accept. No pilot neighbour is run before the rebuilt lock exists and its checksum stands "
                         "in LOGBOOK.md. Nothing was computed.")
    if not logbook.exists() or sha not in logbook.read_text():
        raise SystemExit(f"REFUSED: the SHA-256 of {lock.name} as it is now ({sha}) does not stand in {logbook.name}. "
                         "The coordinator enters the checksum of the pre-pilot lock in the logbook before the first "
                         "pilot neighbour run. Nothing was computed.")
    text = lock.read_text() + ("\n" + lock_list.read_text() if lock_list.exists() else "")
    own = {}
    if own_sha_file.exists():
        for line in own_sha_file.read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                s, name = line.split(None, 1)
                own[name.strip()] = s.strip()
    own_listed = own_sha_file.exists() and sha256(own_sha_file) in text
    covered, not_covered = {}, []
    for f in executed:
        f = pathlib.Path(f)
        s = sha256(f)
        rel = str(f.resolve().relative_to(ROOT)) if str(f.resolve()).startswith(str(ROOT)) else f.name
        if s in text:
            covered[rel] = {"sha256": s, "by": "the lock"}
        elif own_listed and (own.get(rel) == s or own.get(f.name) == s):
            covered[rel] = {"sha256": s, "by": "SHA256.txt of experiments/133_round4_pilot, whose checksum stands in the lock"}
        else:
            not_covered.append(rel)
    if not_covered:
        raise SystemExit(f"REFUSED: the pre-pilot lock does not cover the code that would run: {not_covered}. The lock (or "
                         f"{lock_list.name}) must state the SHA-256 of each of these files as it is now, or the SHA-256 of "
                         "experiments/133_round4_pilot/SHA256.txt, which then must state them. Nothing was computed.")
    return {"lock_file": lock.name, "lock_sha256": sha, "lock_sha256_stands_in_logbook": True,
            "is_the_first_lock_that_entry_26_did_not_accept": False, "code_covered": covered}


def guard(mode, executed, orbit_ids=()):
    """The guard of every entry point. Pilot: the lock guard. Rehearsal (the flag --rehearsal-dev):
    the lock guard is not applied, and any orbit id that begins with r4 is refused."""
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set.")
    if mode.rehearsal:
        refuse_r4_in_rehearsal(orbit_ids)
        return {"rehearsal": True, "lock_guard": "not applied: " + REHEARSAL_WORDS,
                "code_sha256": {str(pathlib.Path(f).name): sha256(f) for f in executed}}
    info = lock_guard(executed)
    info["rehearsal"] = False
    return info


# ---------------------------------------------------------------------------------------------
# the frozen run settings
# ---------------------------------------------------------------------------------------------
def frozen_config():
    """The frozen configuration of the first freeze, refused unless it has the SHA-256 that the
    lock states and stands in FREEZE_MANIFEST.txt of experiment 080."""
    sha = sha256(FROZEN_CONFIG)
    if sha != FROZEN_CONFIG_SHA256:
        raise SystemExit(f"REFUSED: {FROZEN_CONFIG} has SHA-256 {sha}, not {FROZEN_CONFIG_SHA256}")
    if sha not in (DIR080 / "FREEZE_MANIFEST.txt").read_text().split():
        raise SystemExit(f"REFUSED: {FROZEN_CONFIG} is not the file listed in FREEZE_MANIFEST.txt")
    cfg = json.loads(FROZEN_CONFIG.read_text())
    if int(cfg["o3"]["run"]["base_seed"]) != BASE_SEED:
        raise SystemExit("REFUSED: the base seed of the frozen config is not 20261224")
    if sha256(DIR100 / "label_v2.py") != LABEL_V2_SHA256:
        raise SystemExit("REFUSED: experiments/100_label_repair/label_v2.py does not have the SHA-256 of the lock")
    return cfg


def run_cfg(frozen, n_periods=N_PERIODS, mid=MID_PERIODS, **over):
    """Run settings of one neighbour job: section o3.run of the frozen config with the horizon
    (the same construction as experiments/110_round3_test/r3_lib.run_cfg_for)."""
    c = dict(frozen["o3"]["run"])
    c["n_periods"] = int(n_periods)
    c["horizons"] = [int(mid), int(n_periods)]
    c.update(over)
    return c


# ---------------------------------------------------------------------------------------------
# the pilot selection and the records, read at run time
# ---------------------------------------------------------------------------------------------
def samples_b(revolutions_per_period):
    """n of label B: 16 times the smallest whole number that is at least R (first lock, 8.3)."""
    r = float(revolutions_per_period)
    if not math.isfinite(r) or r <= 0:
        raise ValueError(f"revolutions per period must be a positive finite number, got {revolutions_per_period!r}")
    return SAMPLES_A * int(math.ceil(r))


def _registered_sha(path):
    rel = str(pathlib.Path(path).relative_to(ROOT))
    for line in LISTS_SHA.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            sha, name = line.split(None, 1)
            if name.strip() == rel:
                return sha
    raise SystemExit(f"REFUSED: {LISTS_SHA.name} states no SHA-256 for {rel}")


def pilot_family(family):
    """The pilot orbits of one family as experiment 131 serves them NOW (nothing of the selection
    is written in this code): results/131_round4_families/pilot_selection.json for the ids and
    their groups, the pilot list file for the walk order, r4f_lists.served_checked (or
    records_checked) for the records, with the SHA-256 that LISTS_SHA256.txt states.

    Groups of `taken`: "plain" and "edge" are the in-scope pilot orbits (N2: not hierarchical);
    "unstable" the linearly unstable ones; a group whose name contains "hier" is measured as well
    and enters no rule (N2, first lock 8.2). Any other group name stops the run.
    The gate orbits of N1 are the two in-scope pilot orbits that come earliest in the order of the
    list file; if the selection file names gate orbits itself, they must be the same two."""
    if family not in PILOT_FAMILIES:
        raise SystemExit(f"REFUSED: {family!r} has no pilot. Pilots exist for N1, N2 and N3; no neighbour of a K or U4 "
                         "candidate is run before the freeze. Nothing was computed.")
    for p in (DIR114, DIR131):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import r4f_lists as L4
    sel_all = json.loads(SELECTION.read_text())
    sel = sel_all["sets"][family]
    taken = sel["taken"]
    roles = {}
    for group, ids in taken.items():
        if group in ("plain", "edge"):
            role = "in_scope"
        elif group == "unstable":
            role = "unstable"
        elif "hier" in group.lower():
            role = "hierarchical_in_scope"
        else:
            raise SystemExit(f"REFUSED: the pilot selection of {family} has a group {group!r} that this runner does not "
                             "know. Nothing was computed.")
        for i in ids:
            if i in roles:
                raise SystemExit(f"REFUSED: {i} stands in two groups of the pilot selection")
            roles[i] = (role, group)
    lp = L4.list_path(family, "pilot")
    list_sha = _registered_sha(lp)
    if hasattr(L4, "served_checked"):
        served = L4.served_checked(family, "pilot", list_sha)
    else:
        served = [{"record": r, "closed_by_preparation": False} for r in L4.records_checked(family, "pilot", list_sha)]
    by_id = {s["record"]["id"]: s for s in served}
    order = [c["id"] for c in L4.load(family, "pilot")["candidates"]]
    prefix = "r4%s-" % family.lower()
    orbits = []
    for i in sorted(roles, key=order.index):
        if not (i.startswith(prefix) and i[len(prefix)] in "PE"):
            raise SystemExit(f"REFUSED: {i} is not an id of the pilot list of {family} (ids {prefix}P... and {prefix}E...). "
                             "Nothing was computed.")
        if i not in by_id:
            raise SystemExit(f"REFUSED: experiment 131 serves no record for the selected pilot orbit {i}")
        rec = by_id[i]["record"]
        role, group = roles[i]
        o = {"id": i, "role": role, "group": group, "walk_position": order.index(i), "record": rec,
             "closed_by_preparation": bool(by_id[i].get("closed_by_preparation")), "label_b_n": None,
             "revolutions_per_period": None}
        if family == "N1":
            r = ((rec.get("given") or {}).get("build") or {}).get("revolutions_per_period")
            if r is None:
                raise SystemExit(f"REFUSED: the record of {i} has no given.build.revolutions_per_period")
            o["revolutions_per_period"] = float(r)
            o["label_b_n"] = samples_b(r)
        orbits.append(o)
    in_scope = [o["id"] for o in orbits if o["role"] == "in_scope"]
    gate = in_scope[:N_GATE_ORBITS] if family == "N1" else []
    named = sel.get("gate_orbits") or sel_all.get("gate_orbits")
    if family == "N1" and named is not None:
        named = named.get("N1", named) if isinstance(named, dict) else named
        named_ids = [g["id"] if isinstance(g, dict) else g for g in named]
        if sorted(named_ids) != sorted(gate):
            raise SystemExit(f"REFUSED: the selection file names the gate orbits {named_ids}; the rule of the lock (the two "
                             f"in-scope pilot orbits earliest in the order of the list file) gives {gate}")
    return {"family": family, "mode": MODE_PILOT, "orbits": orbits, "gate_orbits": gate, "label_b": family == "N1",
            "sources": {"pilot_selection.json": sha256(SELECTION), str(lp.relative_to(ROOT)): list_sha,
                        "LISTS_SHA256.txt": sha256(LISTS_SHA)}}


def rehearsal_family(selection_file=None):
    """The development stand-in family of a rehearsal: rehearsal_dev_selection.json of this folder
    names development orbits of rounds 1 to 3 by id, with the stored preparation file each comes
    from, a group (plain, edge, unstable) and the number of revolutions per period (written by
    p4_rehearsal_setup.py). The record of an orbit is the field `work` of its stored preparation
    row: the state that the frozen preparation of the earlier round used."""
    f = pathlib.Path(selection_file or REHEARSAL_SELECTION)
    sel = json.loads(f.read_text())
    if REHEARSAL_WORDS not in sel.get("what_this_is", ""):
        raise SystemExit(f"REFUSED: {f.name} does not say '{REHEARSAL_WORDS}'")
    refuse_r4_in_rehearsal([o["id"] for o in sel["orbits"]])
    cache = {}
    orbits = []
    for pos, o in enumerate(sel["orbits"]):
        src = ROOT / o["prep_file"]
        if src not in cache:
            cache[src] = {r["id"]: r for r in read_jsonl(src) if r.get("status") == "ok"}
        row = cache[src][o["id"]]
        rec = dict(row["work"])
        rec["given"] = {"build": {"revolutions_per_period": o["revolutions_per_period"]},
                        "what_this_is": REHEARSAL_WORDS, "prep_file": o["prep_file"]}
        role = "unstable" if o["group"] == "unstable" else "in_scope"
        orbits.append({"id": o["id"], "role": role, "group": o["group"], "walk_position": pos, "record": rec,
                       "closed_by_preparation": False, "revolutions_per_period": float(o["revolutions_per_period"]),
                       "label_b_n": samples_b(o["revolutions_per_period"])})
    in_scope = [o["id"] for o in orbits if o["role"] == "in_scope"]
    return {"family": REHEARSAL_FAMILY, "mode": MODE_REHEARSAL, "orbits": orbits, "gate_orbits": in_scope[:N_GATE_ORBITS],
            "label_b": True, "sources": {f.name: sha256(f)}}


def family_of(mode, family, selection_file=None):
    if mode.rehearsal:
        if family != REHEARSAL_FAMILY:
            raise SystemExit(f"REFUSED: a rehearsal runs the development stand-in family {REHEARSAL_FAMILY} only")
        return rehearsal_family(selection_file)
    return pilot_family(family)


def refuse_unselected(fam, ids):
    """Stop when an id is not an orbit of the pilot selection (pilot) or of the rehearsal
    selection (rehearsal)."""
    known = {o["id"] for o in fam["orbits"]}
    bad = [i for i in ids if i not in known]
    if bad:
        raise SystemExit(f"REFUSED: {bad[0]} is not in the selection of family {fam['family']}. A pilot runs neighbours of "
                         "the orbits of the pilot selection and of no other orbit. Nothing was computed.")


# ---------------------------------------------------------------------------------------------
# labels read from a pilot record
# ---------------------------------------------------------------------------------------------
def missing_label_fields(rec, horizon=N_PERIODS):
    """The fields that label v2 (experiments/100_label_repair/label_v2.py, `base_label` and `near`)
    reads at one horizon and that the record lacks. An empty list: the record carries all of them.
    A record with status "error", or without the block of the horizon, lacks the block."""
    key = str(int(horizon))
    if rec is None:
        return ["the record itself"]
    miss = []
    if "status" not in rec:
        miss.append("status")
    h = (rec.get("horizons") or {}).get(key)
    if rec.get("status") == "error" or h is None:
        return miss + [f"horizons[{key}]"]
    if "alive" not in h:
        return miss + [f"horizons[{key}].alive"]
    if not h["alive"]:
        return miss
    for k in ("energy_err", "megno"):
        if not isinstance(h.get(k), (int, float)):
            miss.append(f"horizons[{key}].{k}")
    if miss:
        return miss
    import label_v2 as V2
    if V2.base_label(rec, horizon) == "regular":
        if not isinstance(h.get("excursion"), (int, float)):
            miss.append(f"horizons[{key}].excursion")
        lin = (rec.get("linear") or {}).get(key)
        if not lin or not isinstance(lin.get("excursion"), (int, float)) or "span" not in lin:
            miss.append(f"linear[{key}]")
    return miss


def label_a(rec, mu, horizon=N_PERIODS):
    """Label v2 as frozen, from the record of the frozen worker: `label_v2.label` with the linear
    excursion stored in the record. Returns the label word, or "no_label" when the record lacks a
    field that the label reads."""
    import label_v2 as V2
    if missing_label_fields(rec, horizon):
        return "no_label"
    return V2.label(rec, horizon, {"mu": float(mu)})


def label_b(rec, horizon=N_PERIODS):
    """The diagnostic label B as the pilot worker stored it (block `label_b`), or "no_label_b" when
    the worker could not form it (an error, or a second run that did not reproduce the first)."""
    b = rec.get("label_b") or {}
    h = (b.get("labels") or {}).get(str(int(horizon)))
    return h if h is not None else "no_label_b"


def is_regular(label_word):
    return label_word == "regular_near"


def share_curve(recs, ladder, mu, horizon=N_PERIODS):
    """Share per rung of ONE orbit under label A: the number of regular neighbours of the rung
    divided by the number sampled. Also the count of every label word and the median level shift
    of the rung's draws. `recs`: the neighbour records of the orbit (status "error" left out by
    the caller)."""
    import label_v2 as V2
    by = collections.defaultdict(list)
    for r in recs:
        by[int(r["rho_index"])].append(r)
    out = []
    for j, rho in enumerate(ladder):
        rs = by.get(j, [])
        labs = [label_a(r, mu, horizon) for r in rs]
        cnt = collections.Counter(labs)
        shifts = [float(r["level_shift"]) for r in rs if r.get("level_shift") is not None]
        out.append({"rho_index": j, "rho": float(rho), "n": len(rs), "n_regular": cnt.get("regular_near", 0),
                    "share": (cnt.get("regular_near", 0) / len(rs)) if rs else None,
                    "labels": {k: cnt.get(k, 0) for k in V2.LABELS + ("no_label",) if cnt.get(k, 0)},
                    "level_shift_median": float(np.median(shifts)) if shifts else None})
    return out


def rho50_coded(rhos, shares, censor_factor=3.0):
    """(value, code) of rho_50 by the frozen rfi.neighbourhood.regular_radius (first lock, 3.4):
    the lowest downward crossing of 1/2, interpolated in log rho, code 0; smallest rung / 3 with
    code -1 when the share is below 1/2 at the smallest rung; largest rung x 3 with code +1 when
    the share never falls through 1/2. The same reading as experiments/110_round3_test/
    r3_tables.rho50_coded."""
    from rfi import neighbourhood as nb
    rows = [{"rho": float(r), "share": float(s)} for r, s in zip(rhos, shares)]
    r50 = nb.regular_radius(rows, 0.9)["rho_50"]
    if r50 is None:
        return float(rhos[-1]) * censor_factor, 1
    if r50 == 0.0:
        return float(rhos[0]) / censor_factor, -1
    return float(r50), 0


def planned_ids(orbit_id, tag, ladder=PILOT_LADDER, n=N_NEIGHBOURS, k_step=1):
    """Job ids of the planned neighbours of one orbit, in the form of rfi.neighbourhood.make_jobs."""
    return [f"{orbit_id}|{tag}|r{j}|k{k}" for j in range(len(ladder)) for k in range(n) if k % k_step == 0]


def records_by_id(path):
    """{job id: record} of a neighbour file; of two lines with one id the later one holds."""
    return {r["id"]: r for r in read_jsonl(path) if "id" in r}


# ---------------------------------------------------------------------------------------------
# journal and stage log
# ---------------------------------------------------------------------------------------------
def journal(mode, family, event):
    """One line per event of a run in journal.jsonl of the family folder (start and end of every
    stage, the guard that held, the plan). A resumed run reads it to say what it resumes."""
    e = dict(event)
    e["time"] = utc_now()
    append_jsonl(mode.path(family, "journal.jsonl"), mode.stamp(e))
    return e


def stage_log(mode, family, entry_point, stage, t_start, info, workers):
    """One line per ENDED stage in stage_log.jsonl: start and end times, wall seconds, workers,
    load, and the counts of the stage."""
    e = {"entry_point": entry_point, "stage": stage, "started": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t_start)) + " GMT",
         "ended": utc_now(), "wall_seconds": time.time() - t_start, "workers": workers,
         "load_average": list(os.getloadavg()), "info": info}
    append_jsonl(mode.path(family, "stage_log.jsonl"), mode.stamp(e))
    return e


def stage_ended(mode, family, entry_point, stage):
    """The stage-log lines of one stage of one entry point (the last one is the latest end)."""
    return [r for r in read_jsonl(mode.path(family, "stage_log.jsonl"))
            if r.get("stage") == stage and r.get("entry_point") == entry_point]
