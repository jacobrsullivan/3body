"""Round 4, experiment 135 (the pre-pilot lock): consistency checks of the rebuilt lock.

DEVELOPMENT PHASE of round 4, before the round-4 freeze. Reads files and compares; integrates
nothing; computes nothing on an orbit. No neighbour, no sampler draw, no radius. Opens nothing
under data/ (the search of part E leaves that folder out).

Parts:
 A  the stored checksum lists of experiments 131, 132 and 133 hold
 B  the two earlier freeze manifests hold (experiment 080: all but PROTOCOL.md, as LOGBOOK.md records)
 C  the exclusion check of experiment 131, run without writing, gives the stored exclusions.json
 D  no JSON, JSONL or CSV file under experiments/ or results/ 131 to 137 that names an orbit of a
    round-4 test family holds a radius-like field
 E  no neighbour record of an orbit of a round-4 test family, or of one of the 259 scout probe
    orbits, under the campaign folder (data/ and .env/ left out) or under the session scratch
    folder; the rehearsal records of experiment 133 belong to development orbits
 F  (needs the lock) constants of the lock = RULE_TEXT_ROUND4.md = r4_rule.py; limits of the gate,
    ladder and cost scripts = the lock; pilot selection and gate orbits of the lock =
    pilot_selection.json; walk positions and counts of the lock = indep_check.json; the lock's
    table of files = PREPILOT_LOCK_ROUND4.sha256, and every file of it has the stated SHA-256;
    F6 (added by the agent `lock-repair` after the adversarial check of the rebuilt lock): the
    sentences that left a rule open after registration are gone from the lock and the design, the
    sentences of the repair are in the lock, the pilot runner leaves out an orbit whose verdict
    is not that of its group (made-up rows), and four figures that the repair wrote into the
    lock (140 records and their largest closure error; 6 of 24 stand-ins; 34 tests; 127 files)
    F7 (added by the agent `lock-final` for the lock built after LOGBOOK.md entry 27 and rule
    amendment 1): the sentences that entry 27 or the amendment replaced are gone from the lock
    and the design, the sentences that carry the ten decisions are in the lock, section 0 names
    the three earlier lock files by checksum, the lock is none of them, the words that the
    wording rules exclude are absent, and the lock covers 132 files, of experiment 136 the
    three input files only. Part D now reads the folders 131 to 137. The guard of the pilot
    code is called with a copy of LOGBOOK.md to which the checksum of the lock is added.
    F8 (added by the agent `lock-final-repair` for the repair after the adversarial check of
    the lock of 16:55 GMT): the sentences that the repair replaced are gone from the lock and
    the design, the sentences of the repair are in the lock, the figures of the cost plan
    (PL-60) are formed again with p4_cost.project and searched as written, the limit of
    criterion b on the 16 pilot orbits against the 384 neighbours of one orbit, the made-up
    case of reading (vi) of H1, the stored second largest difference of the second code, the
    field `horizon_reading_orbits` named by no code but the script that writes it, the lock
    of 16:55 GMT named by 12 digits and its full checksum in neither lock, design nor
    LOGBOOK.md, and 134 files covered (F7 counted 132 for the lock of 16:55 GMT).
    F9 (added by the agent `lock-g` for the rebuild after LOGBOOK.md entry 28): the sentences
    that entry 28 replaced are gone from the lock and the design (three sentences of F7 and
    three of F8 among them, taken out of those lists), the sentences that carry the five
    decisions are in the lock and in the design, the paragraph "What waits for the
    coordinator" leaves nothing to look at, the ceiling of the cost script is 240 (F2 now
    reads it from p4_cost.py; the entry of p4_lib.COST, which no code reads, is 200.0), the
    figures under the ceiling of 240 are formed again with p4_cost.project and searched as
    written (F8 keeps the figures under the ceiling of 200 that the lock still names), the
    figures of the comparison after amendment 1 are searched in its report, the lock of
    17:55 GMT is named by 12 digits and its full checksum stands in neither lock, design
    nor LOGBOOK.md, the README of experiment 133 states the rule on a start with
    --stage prep, and 136 files are covered. The checksum of the lock itself is written
    into consistency_checks.json with its first 12 digits only.

Run from the campaign folder, with PYTHONDONTWRITEBYTECODE=1 exported:
    .env/bin/python -B experiments/135_round4_lock/consistency_checks.py [--no-lock]
Writes experiments/135_round4_lock/consistency_checks.json (not covered by the lock: it is
written after the lock and reads it). Exit status 1 when a check fails.
"""
import csv, hashlib, importlib.util, io, json, os, pathlib, re, subprocess, sys, contextlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCRATCH = pathlib.Path("/private/tmp/claude-501/s/728465154207/scratchpad")
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set")
NO_LOCK = "--no-lock" in sys.argv
out, fail = {}, []
R4ID = r"r4(n[123]|k|u4)-[TPE][0-9]{3,4}"


def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def check_list(path, base=ROOT):
    ok, bad, n = 0, [], 0
    for line in pathlib.Path(path).read_text().splitlines():
        if not line.strip() or line.startswith("#"): continue
        s, name = line.split(None, 1); name = name.strip(); n += 1
        f = base / name
        if f.exists() and sha(f) == s: ok += 1
        else: bad.append(name)
    return {"lines": n, "ok": ok, "not_ok": bad}


def say(key, value, ok=True):
    out[key] = value
    print(("ok   " if ok else "FAIL ") + key + ": " + json.dumps(value, default=str)[:900])
    if not ok: fail.append(key)


# ---------------------------------------------------------------- A
for key, p in (("A_lists_sha256_131", "results/131_round4_families/LISTS_SHA256.txt"),
               ("A_sha256_132", "experiments/132_round4_rule/SHA256.txt"),
               ("A_sha256_133", "experiments/133_round4_pilot/SHA256.txt")):
    r = check_list(ROOT / p); say(key, r, not r["not_ok"])

# ---------------------------------------------------------------- B
r = check_list(ROOT / "ROUND3_FREEZE_MANIFEST.txt"); say("B_round3_freeze_manifest", r, not r["not_ok"])
r = check_list(ROOT / "experiments/080_lockbox/FREEZE_MANIFEST.txt")
say("B_freeze_manifest_080", r, r["not_ok"] in ([], ["PROTOCOL.md"]))

# ---------------------------------------------------------------- C
sys.path.insert(0, str(ROOT / "experiments/131_round4_families"))
spec = importlib.util.spec_from_file_location("check_exclusions_131", ROOT / "experiments/131_round4_families/check_exclusions.py")
ce = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(ce)
    ok_c, res = ce.run()
stored = json.loads((ROOT / "results/131_round4_families/exclusions.json").read_text())
same = json.loads(json.dumps(res, sort_keys=True, default=str)) == json.loads(json.dumps(stored, sort_keys=True, default=str))
sd = stored["standin_draws_of_experiment_132"]
say("C_exclusions_run_again_without_writing", {"all_checks_hold": bool(ok_c), "equal_to_stored_exclusions_json": bool(same),
                                              "keys_of_the_stand_in_block": sorted(sd.keys())[:12]}, bool(ok_c) and bool(same))

# ---------------------------------------------------------------- D
RADIUS = re.compile(r"radius|radii|rho|e_perp|share|neighbour|megno|excursion|^p_r$|^p_v$|^pu$|level_shift|sampler", re.I)
#: key names that contain one of the search words and are no radius-like quantity; each was read:
#: mass shares and shared masses of the exclusion checks, the share of deciding candidates of a
#: list with its interval, and the scout's CPU estimate per neighbour run from step counts
NOT_A_RADIUS = {
    "nearest_by_mass_shares", "candidates_with_the_mass_shares_of_a_standin_draw", "nearest_relative_distance_of_mass_shares",
    "shared_light_mass_pairs", "shared_mass_triples", "shared_single_light_masses",
    "share_deciding_of_candidates", "share_deciding_wilson95",
    "estimated_cpu_s_per_neighbour_run_of_2000_periods_at_the_median",
}


def keys_of(o, acc):
    if isinstance(o, dict):
        for k, v in o.items():
            acc.add(k); keys_of(v, acc)
    elif isinstance(o, list):
        for v in o: keys_of(v, acc)


def strings_of(o, acc):
    if isinstance(o, dict):
        for v in o.values(): strings_of(v, acc)
    elif isinstance(o, list):
        for v in o: strings_of(v, acc)
    elif isinstance(o, str): acc.append(o)


def names_r4(text): return re.search(R4ID, text) is not None


dfiles, with_r4, hits, allowed = 0, [], {}, {}
for top in ("experiments", "results"):
    for d in sorted((ROOT / top).glob("13[1-7]_*")):
        for p in sorted(d.rglob("*")):
            if not p.is_file() or p.suffix not in (".json", ".jsonl", ".csv"): continue
            if d.name == "135_round4_lock" and p.name == "consistency_checks.json": continue
            dfiles += 1
            text = p.read_text(errors="replace")
            if not names_r4(text): continue
            rel = str(p.relative_to(ROOT)); with_r4.append(rel)
            keys = set()
            if p.suffix == ".csv":
                keys = set(next(csv.reader(io.StringIO(text)), []))
            elif p.suffix == ".json":
                keys_of(json.loads(text), keys)
            else:
                for line in text.splitlines():
                    if line.strip(): keys_of(json.loads(line), keys)
            h = sorted(k for k in keys if RADIUS.search(k))
            for k in h:
                if k in NOT_A_RADIUS: allowed.setdefault(rel, []).append(k)
            h = [k for k in h if k not in NOT_A_RADIUS]
            if h: hits[rel] = h
# the only radius-like key names allowed in a file that names a test-family orbit: the status line of
# the lists ("no neighbour and no candidate radius") is a VALUE, not a key; indep_check.json has no such key
say("D_files_read", {"json_jsonl_csv_files_under_131_to_137": dfiles, "of_them_naming_a_round4_test_family_orbit": len(with_r4)})
say("D_key_names_with_a_search_word_that_are_no_radius_like_quantity", allowed)
say("D_radius_like_field_in_a_file_that_names_a_test_family_orbit", hits, not hits)

# ---------------------------------------------------------------- E
MARK = r'"megno"|"rho_index"|"excursion"|\|pilot\|r[0-9]|\|tol\|r[0-9]|"label_a"|"label_b"|"alive"'


def grep_l(pattern, where, extra=()):
    cmd = ["grep", "-rlE", "--exclude-dir=.env", "--exclude-dir=.git", "--exclude-dir=__pycache__", *extra, pattern, str(where)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return sorted(set(l for l in r.stdout.splitlines() if l.strip()))


def neighbour_files(where, extra=()):
    named = grep_l(R4ID, where, extra)
    both = []
    for f in named:
        r = subprocess.run(["grep", "-cE", MARK, f], capture_output=True, text=True)
        if r.stdout.strip() not in ("", "0"): both.append(f)
    return named, both


named_root, both_root = neighbour_files(ROOT, ("--exclude-dir=data",))
named_scr, both_scr = neighbour_files(SCRATCH)
# a file may name an id and hold one of the marker words without being a neighbour record (code and texts that
# describe the pilot): keep only data files, and show the others by name
DATA_SUFFIX = (".json", ".jsonl", ".csv", ".npz", ".npy", ".pkl", ".h5", ".parquet")
rec_root = [f for f in both_root if f.endswith(DATA_SUFFIX)]
rec_scr = [f for f in both_scr if f.endswith(DATA_SUFFIX)]
say("E_files_naming_a_round4_orbit", {"campaign_folder_without_data_and_env": len(named_root), "scratch_folder": len(named_scr)})
say("E_texts_and_code_that_name_a_round4_orbit_and_a_word_of_a_neighbour_record",
    {"campaign_folder": [str(pathlib.Path(f).relative_to(ROOT)) for f in both_root if f not in rec_root],
     "scratch_folder": [f.replace(str(SCRATCH) + "/", "") for f in both_scr if f not in rec_scr]})
say("E_data_files_with_a_neighbour_record_of_a_round4_orbit", {"campaign_folder": rec_root, "scratch_folder": rec_scr}, not rec_root and not rec_scr)
# pilot output folder of experiment 133 must not exist yet
pilot_dir = ROOT / "results/133_round4_pilot/pilot"
say("E_pilot_output_folder_exists", pilot_dir.exists(), not pilot_dir.exists())
# rehearsal of experiment 133: orbit ids of every record
reh = ROOT / "results/133_round4_pilot/rehearsal_dev"
ids, nrec = set(), 0
for p in sorted(reh.rglob("*.jsonl")):
    for line in p.read_text().splitlines():
        if not line.strip(): continue
        r = json.loads(line); nrec += 1
        i = r.get("id") or r.get("orbit_id") or ""
        ids.add(str(i).split("|")[0])
sel = json.loads((ROOT / "experiments/133_round4_pilot/rehearsal_dev_selection.json").read_text())
sel_strings = []; strings_of(sel, sel_strings)
ids.discard("")
r4_in_reh = sorted(i for i in ids if i.startswith("r4"))
not_in_sel = sorted(i for i in ids if i not in sel_strings)
say("E_rehearsal_133_orbit_ids", {"records_read": nrec, "orbit_ids": sorted(ids), "ids_that_begin_with_r4": r4_in_reh,
                                  "ids_not_in_rehearsal_dev_selection_json": not_in_sel}, not r4_in_reh and not not_in_sel and len(ids) > 0)
# the 259 scout probe orbits: no neighbour record names one of them
with open(ROOT / "results/130_round4_design/families/all_orbits_with_stability_computed.csv", newline="") as fh:
    scout_ids = [r["id"] for r in csv.DictReader(fh)]
marked = [f for f in grep_l(MARK, ROOT / "results", ("--exclude-dir=data", "--include=*.json", "--include=*.jsonl", "--include=*.csv"))
          if any(s in f for s in ("/13", "/14"))]
marked += [f for f in grep_l(MARK, SCRATCH / "r4design") + grep_l(MARK, SCRATCH / "r4build") + grep_l(MARK, SCRATCH / "r4build1b") + grep_l(MARK, SCRATCH / "r4build1c") + grep_l(MARK, SCRATCH / "r4second")
           if f.endswith(DATA_SUFFIX)]
scout_hit = []
for f in sorted(set(marked)):
    try: text = pathlib.Path(f).read_text(errors="replace")
    except Exception: continue
    if any(('"' + s + '"') in text or (s + "|") in text for s in scout_ids): scout_hit.append(f)
say("E_neighbour_record_files_of_round4_work_read", sorted(f.replace(str(ROOT) + "/", "").replace(str(SCRATCH) + "/", "scratch: ") for f in set(marked)))
say("E_neighbour_record_files_that_name_a_scout_probe_orbit", scout_hit, not scout_hit)

# ---------------------------------------------------------------- F
if not NO_LOCK:
    lock = (ROOT / "PREPILOT_LOCK_ROUND4.md").read_text()
    rule_text = (ROOT / "experiments/132_round4_rule/RULE_TEXT_ROUND4.md").read_text()
    sys.path.insert(0, str(ROOT / "experiments/132_round4_rule"))
    import r4_rule as RR
    # F1 constants: value in the library; how the lock writes it; how the rule text writes it
    CONST = [
        ("phases", RR.G, 2048, "2,048", "2,048"), ("fine time steps", RR.N_FINE, 32768, "32,768", "32,768"),
        ("integrator tolerance", RR.TOL, 1e-18, "1e-18", None), ("directions per phase", RR.N_DIR, 1024, "1,024", "1,024"),
        ("seed", RR.SEED, 1, "1,024; 1; 2", "1,024; 1"), ("seed of the second cloud", RR.SEED_SECOND, 2, "1,024; 1; 2", "| seed of the second cloud | 2 |"),
        ("share of a level", RR.SHARE, 0.5, "1/2; (1 - 1e-12)", "| the share that defines a level | 1/2 |"),
        ("shares of the flag", (RR.SHARE_LOW, RR.SHARE_HIGH), (0.45, 0.55), "0.45 and 0.55; 1.5", "| shares of the flags | 0.45 and 0.55 |"),
        ("factor of the flag", RR.ILL_FACTOR, 1.5, "0.45 and 0.55; 1.5", '| factor of the flag "ill-conditioned" | 1.5 |'),
        ("largest order", RR.ORDER_CAP, 4, "| largest order of a line | 4 |", "| largest order of a line | 4 |"),
        ("fractions of form R", tuple(RR.F_R[k] for k in (1, 2, 3, 4)), (0.25, 0.25, 0.5, 1.0), "| 0.25, 0.25, 0.5, 1 | 0.25, 0.25, 0.25, 0.25 |", "0.25, 0.25, 0.5, 1 for the orders 1 to 4"),
        ("fractions of form V", tuple(RR.F_V[k] for k in (1, 2, 3, 4)), (0.25, 0.25, 0.25, 0.25), "| 0.25, 0.25, 0.5, 1 | 0.25, 0.25, 0.25, 0.25 |", "0.25 for every order"),
        ("cap constant", RR.C_E, 1.41, "| cap constant | 1.41 |", "| cap constant | 1.41 |"),
        ("shape directions", RR.N_ANGLE, 180, "180; 1e-6; 8", "180; 1e-6"), ("turning-point floor", RR.TANGENT_FLOOR, 1e-6, "180; 1e-6; 8", "180; 1e-6"),
        ("turning points reported apart", RR.TURN_MAX, 8, "180; 1e-6; 8", "| reported apart above this many turning points | 8 |"),
        ("eigenvalue miss", RR.EIG_TOL, 1e-4, "1e-4; smallest singular value at most 1e-9 times the largest", "| largest admitted eigenvalue miss | 1e-4 |"),
        ("rank rule", RR.RANK_TOL, 1e-9, "1e-4; smallest singular value at most 1e-9 times the largest", "smallest singular value at most 1e-9 times the largest"),
        ("generator constants", (hex(RR._GOLDEN), hex(RR._M1), hex(RR._M2)), ("0x9e3779b97f4a7c15", "0xbf58476d1ce4e5b9", "0x94d049bb133111eb"),
         "9E3779B97F4A7C15, BF58476D1CE4E5B9, 94D049BB133111EB and the shifts 30, 27, 31", "9E3779B97F4A7C15, BF58476D1CE4E5B9, 94D049BB133111EB; shifts 30, 27, 31"),
        ("version string", RR.VERSION, "r4_rule 1.1 (27 December 2026)", 'version string "r4_rule 1.1 (27 December 2026)"', None),
    ]
    bad = []
    for name, lib, want, in_lock, in_text in CONST:
        e = []
        if lib != want: e.append("library has %r" % (lib,))
        if in_lock not in lock: e.append("not in the lock: %r" % in_lock)
        if in_text is not None and in_text not in rule_text: e.append("not in the rule text: %r" % in_text)
        if e: bad.append((name, e))
    src = (ROOT / "experiments/132_round4_rule/r4_rule.py").read_text()
    if "(1.0 - 1e-12)" not in src: bad.append(("factor of the level rule", ["(1.0 - 1e-12) not in the library source"]))
    if "| the factor (1 - 1e-12) of the level rule |" not in rule_text: bad.append(("factor of the level rule", ["not in the rule text"]))
    # version 1.1 (rule amendment 1): the rotation is read without a default in the input check and in the
    # computation, and predict, primitive_lines and sits_on_a_line have no default for K and m
    import inspect
    if '.get("relative_rotation"' in src or 'orb["relative_rotation"]' not in src or 'float(orb["relative_rotation"])' not in src:
        bad.append(("rotation read without a default", ["the library does not read orb[\"relative_rotation\"] without a default"]))
    for fn in (RR.predict, RR.primitive_lines, RR.sits_on_a_line):
        par = inspect.signature(fn).parameters
        if any(par[k].default is not inspect.Parameter.empty for k in ("K", "m")):
            bad.append(("no default for K and m", [fn.__name__]))
    say("F1_constants_lock_rule_text_library", {"constants_compared": len(CONST) + 2, "differences": bad}, not bad)
    for f in ("experiments/132_round4_rule/RULE_TEXT_ROUND4.md", "experiments/132_round4_rule/r4_rule.py", "experiments/132_round4_rule/test_r4_rule.py",
              "experiments/100_label_repair/label_v2.py", "experiments/080_lockbox/config_lockbox.json", "notes/19_round4_design.md",
              "results/131_round4_families/pilot_selection.json", "experiments/133_round4_pilot/SHA256.txt"):
        if sha(ROOT / f) not in lock: bad.append(f)
    say("F1_checksums_quoted_in_the_text_of_the_lock", {"missing": [b for b in bad if isinstance(b, str)]}, not [b for b in bad if isinstance(b, str)])

    # F2 limits of the gate, ladder and cost scripts
    sys.path.insert(0, str(ROOT / "experiments/133_round4_pilot"))
    import p4_lib as PL
    PL.check_limits()
    G = PL.GATE_LIMITS
    want = {"a": (1, 768), "b": (16, 768), "c": (8, 768), "d": (8, 768), "e": (2, 192)}
    b2 = []
    for k, (n, of) in want.items():
        if (G[k]["fails_from"], G[k]["of"]) != (n, of): b2.append("gate %s: script %r" % (k, (G[k]["fails_from"], G[k]["of"])))
    for s_ in ("1 or more of 768", "16 or more of 768", "8 or more of 768", "2 or more of 192", "123 or more of 6,144",
               "above 1e-9", "n = 16 x ceil(R)", "integrator tolerance 1e-15"):
        if s_ not in lock: b2.append("not in the lock: " + s_)
    if (PL.B16_FAILS_FROM, PL.B16_NEIGHBOURS) != (123, 6144): b2.append("b16")
    if (PL.N_NEIGHBOURS, PL.N_PERIODS, PL.MID_PERIODS, PL.RECHECK_STEP, PL.RECHECK_TOL, PL.BASE_SEED, PL.SAMPLES_A, PL.N_GATE_ORBITS, PL.N_IN_SCOPE_PILOT, PL.N_UNSTABLE_PILOT) != \
       (16, 2000, 1000, 4, 1e-15, 20261224, 16, 2, 16, 2): b2.append("plan numbers of the pilot")
    grid_lock = "0.562, 0.316, 0.178, 0.1, 0.0562, 0.0316, 0.0178, 0.01, 0.00562, 0.00316, 0.00178, 0.001, 0.000562, 0.000316, 0.000178, 0.0001, 5.62e-05, 3.16e-05, 1.78e-05, 1e-05, 5.62e-06, 3.16e-06, 1.78e-06, 1e-06"
    if grid_lock not in lock: b2.append("grid not in the lock")
    if tuple(float(x) for x in grid_lock.split(", ")) != tuple(PL.GRID_AS_LOCKED): b2.append("grid of the script")
    if [round(10 ** (-j / 4), 12) for j in range(1, 25)] and any(float("%.3g" % 10 ** (-j / 4)) != g for j, g in zip(range(1, 25), PL.GRID_AS_LOCKED)): b2.append("grid is not 10^(-j/4) to three digits")
    if PL.LARGE_SHIFT != 0.05: b2.append("level shift limit")
    import p4_ladder as LD
    # the ladder function on made-up numbers (no orbit): the worked case of the lock and the three special cases
    t1 = LD.ladder_rule([0.001, 0.0005], [0, 0]); t2 = LD.ladder_rule([0.001], [-1]); t3 = LD.ladder_rule([0.001, 0.5], [0, 1]); t4 = LD.ladder_rule([0.001, 3e-7], [0, -1])
    if not (t1["top_rung"] == 0.01 and t1["lowest_rung"] == 3.16e-05 and t2["ladder"] == list(LD.GRID) and t3["top_rung"] == 0.562 and t4["lowest_rung"] == 1e-06):
        b2.append("ladder rule on made-up radii: %r" % ([t1["lowest_rung"], t1["top_rung"]],))
    import p4_cost as CO
    C = CO.C                    # the cost numbers as the cost script applies them: those of p4_lib.COST with the ceiling of p4_cost.py (E28-1)
    if PL.COST["ceiling_cpu_hours"] != 200.0 or CO.CEILING_CPU_HOURS != 240.0: b2.append("the ceiling: p4_cost.py %r, the entry of p4_lib.COST that no code reads %r" % (CO.CEILING_CPU_HOURS, PL.COST["ceiling_cpu_hours"]))
    if {k: v for k, v in C.items() if k != "ceiling_cpu_hours"} != {k: v for k, v in PL.COST.items() if k != "ceiling_cpu_hours"}: b2.append("a cost number of p4_cost.py other than the ceiling is not that of p4_lib.COST")
    if (C["ceiling_cpu_hours"], C["neighbours_per_rung_test"], C["main_K_cpu_hours"], C["main_U4_cpu_hours"], C["recheck_factor"], C["long_rungs"],
        C["long_factor_N2_N3"], C["long_factor_N1"], C["stage1_and_second_code_cpu_hours"], C["orbits_measured_first_lock"], C["horizon_list_orbits"],
        C["horizon_list_orbits_after_cut_3"], C["orbits_fewer_after_a_quota_cut"]) != \
       (240.0, 32, 3.0, 6.5, 0.13, 6, 16 * 1.3, 4 * 1.3, 5.0, {"N1": 72, "N2": 84, "N3": 80}, {"N1": 8, "N2": 24, "N3": 24}, 16, 16): b2.append("cost numbers of the script")
    for s_ in ("- **Ceiling:** 240 CPU hours", "`CEILING_CPU_HOURS = 240.0`", "still holds 200.0", "K 3 and U4 6.5 CPU hours", "Re-check: 0.13 of the main runs", "16 x 1.3", "4 x 1.3", "Stage 1 and second code: 5",
               "72 for N1", "84 for N2", "80 for N3", "(1) the horizon list of N1; (2) control U4; (3) the horizon lists of N2 and N3 from 24 to 16 orbits each; (4) the quota of N1 from 64 to 48; (5) the quota of N3 from 64 to 48"):
        if s_ not in lock: b2.append("not in the lock: " + s_)
    # the projection formula of the lock on made-up numbers, against the script
    c = {"N1": 7.0, "N2": 1.2, "N3": 1.3}; rg = {"N1": 14, "N2": 13, "N3": 12}; nb = {"N1": 72, "N2": 84, "N3": 80}
    main = {F: nb[F] * rg[F] * 32 * c[F] / 3600 for F in c}; mk, mu = 3.0, 6.5
    longs = {"N1": 8 * 6 * 32 * c["N1"] * 4 * 1.3 / 3600, "N2": 24 * 6 * 32 * c["N2"] * 16 * 1.3 / 3600, "N3": 24 * 6 * 32 * c["N3"] * 16 * 1.3 / 3600}
    proj = sum(main.values()) + mk + mu + 0.13 * (sum(main.values()) + mk + mu) + sum(longs.values()) + 5.0
    got = CO.project(c, rg, nb)["projection_before_any_cut"]
    if abs(got - proj) > 1e-9 * proj: b2.append("projection: script %.6f, formula of the lock %.6f" % (got, proj))
    say("F2_limits_of_gate_ladder_cost_scripts_equal_the_lock", {"differences": b2, "projection_on_made_up_numbers": [got, proj]}, not b2)
    if PL.FIRST_LOCK_SHA256 != "ab066f1450bdf44e916d5170ba2f0cd436b90ab2ae902004a4e889472bfd6fe3" or PL.FIRST_LOCK_SHA256 not in lock:
        say("F2_first_lock_checksum", "differs", False)

    # F3 pilot selection and gate orbits of the lock against pilot_selection.json
    ps = json.loads((ROOT / "results/131_round4_families/pilot_selection.json").read_text())["sets"]
    par = [l for l in lock.split("\n") if l.startswith("- **The pilot orbits as formed again")]
    b3 = []
    if len(par) != 1: b3.append("paragraph of the pilot orbits not found once")
    else:
        text = par[0]
        def ids_after(label, fam):
            m = re.search(re.escape(label) + r"(.*?)(?:;|\.)(?= |$)", text)
            raw = re.findall(r"`(r4n\d)?-([PE]\d{3})`", m.group(1))
            return [fam + "-" + b for a, b in raw]
        seg = {"N1": text.split("N2, plain:")[0], "N2": "N2, plain:" + text.split("N2, plain:")[1].split("N3, plain:")[0], "N3": "N3, plain:" + text.split("N3, plain:")[1]}
        def grp(s, key):
            m = re.search(key + r":? ?((?:`(?:r4n\d)?-[PE]\d{3}`(?:, )?)+)", s)
            return ["%s-%s" % (fam, x) for x in re.findall(r"-([PE]\d{3})`", m.group(1))] if m else None
        for fam_key, fam in (("N1", "r4n1"), ("N2", "r4n2"), ("N3", "r4n3")):
            s = seg[fam_key]; t = ps[fam_key]["taken"]
            got = {"plain": grp(s, "plain(?: draws)?"), "edge": grp(s, "edge(?: draws)?"), "unstable": grp(s, "linearly unstable")}
            if fam_key == "N2": got["hierarchical_in_scope"] = grp(s, "measured as well")
            for k in t:
                if got.get(k) != t[k]: b3.append("%s %s: lock %r, file %r" % (fam_key, k, got.get(k), t[k]))
        gate = [g["id"] for g in ps["N1"]["gate_orbits"]]
        for g in gate:
            if ("`%s`" % g) not in lock: b3.append("gate orbit " + g)
        if "`r4n1-E000` and `r4n1-P001`" not in lock or gate != ["r4n1-E000", "r4n1-P001"]: b3.append("gate orbits")
        if [ps[k]["candidates_walked"] for k in ("N1", "N2", "N3")] != [41, 40, 74] or "after 41 (N1), 40 (N2) and 74 (N3) candidates" not in lock: b3.append("pilot walk lengths")
    say("F3_pilot_selection_and_gate_orbits_of_the_lock_equal_pilot_selection_json", {"differences": b3}, not b3)

    # F4 counts and walk positions of the lock against indep_check.json (formed by other code from the label files)
    ic = json.loads((HERE / "indep_check.json").read_text()); cn = ic["counts"]; b4 = []
    row = lambda name: next((l for l in lock.split("\n") if l.startswith("| " + name + " |")), "")
    def cells(name): return [c.strip() for c in row(name).split("|")[2:-1]]
    order = ("N1", "N2", "N3", "K", "U4")
    if cells("Candidate at which the walk stops") != [str(cn[s]["walk_stops_at"]) for s in order]: b4.append("walk stops: " + row("Candidate at which the walk stops"))
    if cells("Candidate at which the deciding quota is full") != [str(cn[s]["deciding_quota_full_at"]) for s in order]: b4.append("deciding quota full")
    if cells("Candidate at which the linearly unstable quota is full") != [str(cn[s]["unstable_quota_full_at"]) for s in order]: b4.append("unstable quota full")
    dec = cells("Deciding orbits in the list; ratio to the quota")
    if [d.split(";")[0].strip() for d in dec] != [str(cn[s]["deciding"]) for s in order]: b4.append("deciding: %r" % dec)
    un = cells("Linearly unstable in the list")
    if [re.match(r"[\d,]+", u).group(0).replace(",", "") for u in un] != [str(cn[s]["unstable"]) for s in order]: b4.append("unstable: %r" % un)
    us = cells("Used: closed after the frozen preparation (closed as generated + closed by the preparation)")
    if [u.split("(")[0].strip().replace(",", "") for u in us] != [str(cn[s]["used"]) for s in order]: b4.append("used: %r" % us)
    if ic.get("failed"): b4.append("indep_check.json reports a failed check")
    say("F4_counts_and_walks_of_the_lock_equal_indep_check_json", {"differences": b4}, not b4)

    # F5 the table of files of the lock, the .sha256 file, and the files
    lst = ROOT / "PREPILOT_LOCK_ROUND4.sha256"
    r = check_list(lst)
    tab = re.findall(r"^\| `([0-9a-f]{64})` \| `([^`]+)` \|$", lock, flags=re.M)
    lines = [tuple(l.split(None, 1)) for l in lst.read_text().splitlines() if l.strip()]
    same_table = [(a, b.strip()) for a, b in lines] == tab
    m = re.search(r"^(\d+) files\. The same list", lock, flags=re.M)
    say("F5_files_covered", {"lines": r["lines"], "ok": r["ok"], "not_ok": r["not_ok"], "table_of_the_lock_equals_the_sha256_file": same_table,
                             "number_stated_in_the_lock": int(m.group(1)) if m else None,
                             "lock_or_its_list_in_the_list": [b for a, b in tab if "PREPILOT_LOCK_ROUND4" in b]},
        not r["not_ok"] and same_table and m is not None and int(m.group(1)) == r["lines"] and not [b for a, b in tab if "PREPILOT_LOCK_ROUND4" in b])
    # the guard of the pilot code: what it would say now (the function reads files only; nothing is run)
    try:
        info = PL.lock_guard([PL.HERE / n for n in ("p4_lib.py", "p4_worker.py", "p4_run.py", "p4_gate.py", "p4_ladder.py", "p4_cost.py", "p4_predict_dryrun.py")])
        g = "accepted: " + json.dumps(sorted(set(v["by"] for v in info["code_covered"].values())))
    except SystemExit as exc:
        g = str(exc)[:200]
    # the message of the guard quotes the checksum of the lock in full; it is printed and stored with its first 12 digits (PL-65)
    g = g.replace(sha(ROOT / "PREPILOT_LOCK_ROUND4.md"), sha(ROOT / "PREPILOT_LOCK_ROUND4.md")[:12] + " (the first 12 digits)")
    say("F5_what_the_lock_guard_of_the_pilot_code_says_now", g, g.startswith("REFUSED") or sha(ROOT / "PREPILOT_LOCK_ROUND4.md") in (ROOT / "LOGBOOK.md").read_text())
    # the same guard with a copy of LOGBOOK.md, made in a temporary folder, to which one line with the
    # checksum of the lock is added (LOGBOOK.md is not edited; nothing is run): would the guard accept once
    # the checksum stands in the logbook, and does the lock cover the code that would run?
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        stand_in = pathlib.Path(td) / "copy_of_LOGBOOK.md"
        stand_in.write_text((ROOT / "LOGBOOK.md").read_text() + "\nchecksum of the pre-pilot lock (a line added to a copy, for a check): " + sha(ROOT / "PREPILOT_LOCK_ROUND4.md") + "\n")
        try:
            info = PL.lock_guard([PL.HERE / n for n in ("p4_lib.py", "p4_worker.py", "p4_run.py", "p4_gate.py", "p4_ladder.py", "p4_cost.py", "p4_predict_dryrun.py")],
                                 logbook=stand_in)
            by = sorted(set(v["by"] for v in info["code_covered"].values()))
            say("F5_lock_guard_with_a_copy_of_the_logbook_that_holds_the_checksum", {"accepted": True, "files_covered": len(info["code_covered"]), "covered_by": by})
        except SystemExit as exc:
            say("F5_lock_guard_with_a_copy_of_the_logbook_that_holds_the_checksum", {"accepted": False, "message": str(exc)[:300]}, False)
    first = "ab066f1450bdf44e916d5170ba2f0cd436b90ab2ae902004a4e889472bfd6fe3"
    say("F5_this_lock_is_not_the_first_lock", sha(ROOT / "PREPILOT_LOCK_ROUND4.md") != first, sha(ROOT / "PREPILOT_LOCK_ROUND4.md") != first)

    # F6 the texts and figures of the repair after the adversarial check (agent `lock-repair`)
    design = (ROOT / "notes/19_round4_design.md").read_text()
    GONE = ["Until ST-C2 is decided the second form is not registered", "**Not registered as this file stands:**",
            "and whether the second form of T2 is registered", "until it is decided the second form is not registered",
            "is not registered until this is decided", "unregistered until that is decided",
            "the closure errors lie within a factor 4 of the bound before the preparation", "{...} for form V",
            "a seed fixed in the simulation script", "The 33 tests of the folder"]
    # two sentences of the repair that were in this list ("the second form is not registered in round 4; no
    # simulation and no later decision registers it"; "three starts at most") were replaced by LOGBOOK.md
    # entry 27 (decisions 2 and 5) and are searched for in part F7 as sentences that must be gone or reworded
    THERE = ["shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256", "numpy.random.default_rng([20270104, 73, f, q])",
             "the round-3 test sets L and U", "A set has a level for a form when its class for that form is X, O-, O? or O+",
             "The 5 % rule is read first (PL-45)", "Standardising (PL-46)", "The second decision point as a formula (PL-48)",
             "abs(P of the second code / P of the library - 1)", "`r4standin-medium-08`, `-38`, `-51`, `-52`, `-109`, `-121`",
             "largest 3.9e-12", "as far as the files show (section 13)", "Cases that the plan left open (PL-47)",
             "a63a6adffb5b46ab7f95f0df496a1a4a91fd6449df645099777f4ec49239d49d"]
    b6 = ["still in the lock: " + s for s in GONE if s in lock] + ["still in the design: " + s for s in GONE if s in design]
    b6 += ["not in the lock: " + s for s in THERE if s not in lock]
    # the pilot runner on made-up preparation rows (nothing is run): only an orbit with a row of status "ok" whose
    # verdict is that of its group is taken into the neighbour runs
    import p4_run as RUN
    orbs = [{"id": "x1", "role": "in_scope"}, {"id": "x2", "role": "in_scope"}, {"id": "x3", "role": "unstable"},
            {"id": "x4", "role": "unstable"}, {"id": "x5", "role": "in_scope"}]
    prows = {"x1": {"verdict": "stable"}, "x2": {"verdict": "unstable"}, "x3": {"verdict": "unstable"}, "x4": {"verdict": "stable"}}
    use, left = RUN.usable_orbits(orbs, prows)
    if [o["id"] for o in use] != ["x1", "x3"] or left != ["x2", "x4", "x5"]: b6.append("usable_orbits of the pilot runner")
    # figures of section 4.2: the records above the bound as generated, from the label files (closure errors only)
    lab = ROOT / "results/131_round4_families/labels"
    n1, others = [], []
    for name in ("N1_test", "N1_pilot", "N2_test", "N2_pilot", "N3_test", "N3_pilot", "K_test", "U4_test"):
        for line in (lab / (name + "_labels.jsonl")).read_text().splitlines():
            if not line.strip(): continue
            r = json.loads(line)
            if r.get("closure_state") in ("closed_by_preparation", "not_closed_after_preparation"):
                (n1 if name.startswith("N1") else others).append((float(r["closure_prep"]), r["id"], r["closure_state"]))
    fig = {"records_above_the_bound_N1_lists": len(n1), "largest_closure_error_of_the_stored_state_N1": max(n1)[0],
           "records_above_the_bound_other_lists": len(others), "largest_other_closed_by_preparation": max(o for o in others if o[2] == "closed_by_preparation")[:2],
           "largest_other_not_closed": max(o for o in others if o[2] != "closed_by_preparation")[:2]}
    if not (len(n1) == 140 and len(others) == 15 and 3.85e-12 < max(n1)[0] < 4e-12 and fig["largest_other_closed_by_preparation"][1] == "r4n3-T0155"
            and abs(fig["largest_other_closed_by_preparation"][0] - 1.03e-11) < 5e-14 and abs(fig["largest_other_not_closed"][0] - 1.19e-10) < 5e-13):
        b6.append("closure figures of section 4.2: %r" % (fig,))
    # figure of section 13, point 5: stand-ins with predictions that lie inside the region of K (labels and scope flag only)
    import math
    sp = json.loads((ROOT / "results/132_round4_rule/standin_parameters.json").read_text())
    in_k = lambda o: 0.08 <= o["beta"] <= 1.25 and -1.5 <= math.log10(o["q"]) <= 0 and 0.10 <= o["e"] <= 0.60
    kept_k = [o["id"] for o in sp["kept"] if in_k(o)]
    fig["standins_with_predictions"] = len(sp["kept"]); fig["of_them_inside_the_region_of_K"] = kept_k
    fig["of_them_in_scope"] = sum(int(o["in_scope"]) for o in sp["kept"] if in_k(o)); fig["draws_inside_the_region_of_K"] = sum(in_k(o) for o in sp["every_draw_examined"])
    if not (len(sp["kept"]) == 24 and kept_k == ["r4standin-medium-%s" % s for s in ("08", "38", "51", "52", "109", "121")]
            and fig["of_them_in_scope"] == 6 and fig["draws_inside_the_region_of_K"] == 66 and len(sp["every_draw_examined"]) == 136):
        b6.append("stand-in figures of section 13")
    n_tests = len(re.findall(r"^def test_", (ROOT / "experiments/133_round4_pilot/test_p4_pilot.py").read_text(), flags=re.M))
    fig["test_functions_of_experiment_133"] = n_tests      # 27 functions, one of them with 8 cases: 34 tests
    if n_tests != 27 or "34 since the correction" not in lock: b6.append("number of tests of experiment 133: %d functions" % n_tests)
    say("F6_texts_and_figures_of_the_repair", {"differences": b6, "figures": fig}, not b6)

    # F7 the lock built after LOGBOOK.md entry 27 and rule amendment 1 (agent `lock-final`)
    GONE7 = ["as this text stands, and S1 does not register it", "not registered in round 4 as this text stands",
             "**not registered in round 4 by this file**", "What registering this file decides (PL-39)",
             "decides the four by registering", "decides the four \"as written here\"", "is made by registering",
             "the choice is the coordinator's and is made by registering", "As written here",
             "keeps case (c) alone", "that rule keeps case (c) alone", "case (c) alone, with", "ST-C1 not applied", "ST-C4 not applied",
             "returned to the coordinator: 10.4", "was returned to the coordinator and is not changed here",
             "an orbit that leaves its planned rungs is not scored", "is not scored, so that H1 is read over orbits chosen by their outcome",
             "planned orbits are not in the median because their radius left the planned rungs",
             "is started at most three times", "three starts at most", "Each entry point of the runner is started at most three times",
             "A start is a call of the entry point that begins a stage, whatever ends it", "the gate runs did not end within three starts",
             "(version string \"r4_rule 1.0 (27 December 2026)\"; entry point", "(unchanged since the first lock)", "Its 24 checks",
             "by its 24 checks", "have no value yet", "is under way and is not covered by this lock", "which is under way (entry 26, decision 14)",
             "which section 8.2 allows, is not built", "the chance that W is met for that mix was not computed", "for this was not done",
             "(3) library radii times 0.99; (4) times 1.01", "shift a median x by 0.0044 dex", "140_round4_test",
             "it still says \"33 tests\"", "The pipeline of round 4 is not written yet", "with its own integrator, projector and generator",
             "`predict` has the defaults K = 1 and m = (0, 0) for a caller that hands over none"]
    THERE7 = ["numpy.random.default_rng([20270104, 73, f, q, g])", "numpy.random.default_rng([20270104, 73, f, q])",
              "the stream of PL-40 extended by one further index", "for each registered form, the difference to the opponent with the sign of every orbit's difference drawn at random",
              "at least 16,000 of 20,000 samples on both stand-in families",
              "It is not registered in round 4. This is the coordinator's decision (E27-2), which revises entry 25, decision 4",
              "enters H1 with log10(lowest planned rung / radius at 2,000 periods), an upper bound of its change, counted as \"smaller\"",
              "counts as changed by more than 0.10 dex, whatever the size of its bound",
              "at most three starts that end with the program's own exit code. A start ended from outside (signal, machine failure) is logged with its cause and not counted; at most three of those",
              "`p4_gate.py` is run once per part", "at most to twice the chance of one form, and not at all where the two forms give the same radius",
              "version string \"r4_rule 1.1 (27 December 2026)\"", "Rule amendment 1 was made before this lock",
              "T_text = 1e-4", "T_own = 1.11 %", "0.9889 and 1.0111",
              "No pilot neighbour is read at 8,000 periods (E27-9", "in 0.996 of the sets with plain draws and 0.992 with two-stage draws",
              "`--stage prep` first", "The covered files of experiments 131 and 133 do not change after the checksum of the lock is entered",
              "results/136_round4_second_code/inputs/", "fixed by the freeze manifest, not by this lock"]
    # three sentences that stood in this list ("Both are read again after amendment 1, by the same rule (E27-8)"; "the
    # protocol carries the values read after the amendment"; "Nothing waits that can change ... the ladder rule, a bar, a
    # set ...") were replaced by LOGBOOK.md entry 28 (decision 5; the cost rule named among what cannot change) and are
    # searched for in part F9 as sentences that must be gone or reworded
    EARLIER = ["ab066f1450bdf44e916d5170ba2f0cd436b90ab2ae902004a4e889472bfd6fe3", "a63a6adffb5b46ab7f95f0df496a1a4a91fd6449df645099777f4ec49239d49d",
               "d9516a625e6466ca00899de5b617257274c93837d1d23e126d470110b4057ff4"]
    b7 = ["still in the lock: " + s for s in GONE7 if s in lock] + ["still in the design: " + s for s in GONE7 if s in design]
    b7 += ["not in the lock: " + s for s in THERE7 if s not in lock]
    for pat in (r"until[^.|]{0,60}decided", r"[Uu]ntil then every file of predictions"):
        for name, text in (("lock", lock), ("design", design)):
            for m_ in re.finditer(pat, text): b7.append("%s: %r" % (name, text[max(0, m_.start() - 60):m_.end() + 20]))
    sec0 = lock.split("## 0. What this file is")[1].split("## 1. Terms and source tags")[0]
    b7 += ["section 0 does not name the earlier lock " + s for s in EARLIER if s not in sec0]
    this = sha(ROOT / "PREPILOT_LOCK_ROUND4.md")
    if this in EARLIER: b7.append("this file is one of the earlier lock files")
    # the words that the wording rules of the campaign exclude (protocol 7.10; the task of this build)
    words = {}
    for name, text in (("lock", lock), ("design", design)):
        for pat in (r"\bforever\b", r"\bproves?\b", r"\bproved\b", r"\bvalidated?\b", r"\bconfirm(s|ed)?\b", r"\bmostly\b", r"\blargely\b", r"\bpartly\b",
                    r"\bnovel\b", r"\bworks\b", r"(?<!linearly )(?<!un)\bstable\b"):
            hit = [text[max(0, m_.start() - 50):m_.end() + 30].replace("\n", " ") for m_ in re.finditer(pat, text)]
            if hit: words["%s %s" % (name, pat)] = hit
    # "linearly stable" split by a line break or a table cell, the verdict word "stable" of a label row in quotation
    # marks, and "Linearly stable" at the head of a sentence are no breach; everything else is listed and fails
    real = {k: [h for h in v if not re.search(r'[Ll]inearly\s+stable|"stable"|stable and out of scope|stable by|stable; in scope|stable candidates|stable orbits? out of scope', h)]
            for k, v in words.items()}
    real = {k: v for k, v in real.items() if v}
    if real: b7.append("excluded words: %r" % real)
    cov = [l.split(None, 1)[1].strip() for l in (ROOT / "PREPILOT_LOCK_ROUND4.sha256").read_text().splitlines() if l.strip()]
    of136 = sorted(f for f in cov if "136_round4_second_code" in f)
    if of136 != ["results/136_round4_second_code/inputs/" + n for n in ("README.md", "dev_prep.jsonl", "standin_prep.jsonl")]: b7.append("files of experiment 136 in the list: %r" % of136)
    if len(cov) != 136: b7.append("files covered: %d" % len(cov))      # 132 for the lock of 16:55 GMT; two edit files more for the repair (134), two more for the rebuild after entry 28
    if any("137_round4_test" in f for f in cov): b7.append("a file of experiment 137 is in the list")
    say("F7_texts_of_the_lock_built_after_entry_27", {"differences": b7, "replaced_sentences_searched": len(GONE7), "sentences_of_entry_27_searched": len(THERE7),
                                                      "files_of_experiment_136_covered": of136, "files_covered": len(cov), "wording_hits_listed": words}, not b7)

    # F8 the repair after the adversarial check of the lock of 16:55 GMT (agent `lock-final-repair`)
    GONE8 = ["(the plan is about 166)", "200 is the plan plus 20 %", "the difference was at most 0.64 %.", "by the pre-pilot lock, in three passes",
             "a case for which this text has no rule", "a case for which this file has no rule",
             "what is missing after their last start is read by 3.4 and 3.5 as they read any missing record",
             "When one of the middle values of a median", "A median with a bound below among its middle values",
             "This lock replaces three earlier files", "No adversarial check of this build was made before it was returned",
             "say that the three earlier files", "**This build was checked by its own scripts and by nobody else.**"]
    THERE8 = ["the test ladder of that family is the pilot ladder of 24 rungs", "`\"written_by_hand\"`, true",
              "the gate runs did not end within the registered number of starts",
              "gives 192.5 CPU hours with 6.9 CPU seconds per run of N1 and 196.2 with 7.2",
              "which the orbits entered as bounds limit on neither side", "an orbit that enters below has a bound that is not smaller than L",
              "the words 'ahead', 'level' and 'behind' are not read on this set, because no registered band met the rule of simulation S3",
              "{t} is \"not read\"", "has 384 planned neighbours without a record", "below 0.65 %",
              "The field `horizon_reading_orbits` of the selection file", "is written with its first 12 digits only",
              "With {k} below 2 the words",
              "### 14.6 The adversarial check of the lock of 16:55 GMT"]
    THERE8_DESIGN = ["**Fifth pass (PL-59 onward).**"]
    # three sentences that stood in these lists ("One point to look at before registering (PL-60)"; "This lock replaces
    # four earlier files"; "in five passes" of the design) were replaced by LOGBOOK.md entry 28 or by the rebuild after it
    # and are searched for in part F9 as sentences that must be gone
    b8 = ["still in the lock: " + s for s in GONE8 if s in lock] + ["still in the design: " + s for s in GONE8 if s in design]
    b8 += ["not in the lock: " + s for s in THERE8 if s not in lock] + ["not in the design: " + s for s in THERE8_DESIGN if s not in design]
    # the figures of PL-60, formed again with the projection function of the cost script on the inputs of the
    # budget table of design 8.1 (estimates from step counts; no orbit is read)
    ORB, R14 = {"N1": 72, "N2": 84, "N3": 80}, {"N1": 14, "N2": 14, "N3": 14}
    # Changed for the rebuild after entry 28: this part forms the figures under the ceiling of 200, which stood when the
    # check of the lock of 16:55 GMT was made and which the lock still names beside the new ones (section 14.6, finding 2;
    # sections 10 and 14.3, "under the ceiling of 200"); part F9 forms the figures under the ceiling of 240.
    def proj(c1, c23, rungs=R14, ceiling=200.0): return CO.project({"N1": c1, "N2": c23, "N3": c23}, rungs, ORB, ceiling=ceiling)
    def starts(k, f):
        lo, hi = 0.0, 100.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if len(f(mid)["cuts_triggered"]) >= k: hi = mid
            else: lo = mid
        return hi
    p69, p72 = proj(6.9, 1.2), proj(7.2, 1.2)
    t69, t72 = p69["steps"][0]["terms"], p72["steps"][0]["terms"]
    def savings(c1):
        st = {"c": {"N1": c1, "N2": 1.2, "N3": 1.2}, "rungs": dict(R14), "orbits": dict(ORB), "horizon": dict(CO.C["horizon_list_orbits"]),
              "main_K": CO.C["main_K_cpu_hours"], "main_U4": CO.C["main_U4_cpu_hours"], "run": {F: True for F in ORB}}
        prev, out_ = CO.terms_of(st)["projection"], []
        for i in range(1, 6):
            st = CO.apply_cut(st, i); now = CO.terms_of(st)["projection"]; out_.append(prev - now); prev = now
        return out_
    s69, s72 = savings(6.9), savings(7.2)
    p15_69, p15_72 = proj(6.9, 1.2, {"N1": 15, "N2": 14, "N3": 14}), proj(7.2, 1.2, {"N1": 15, "N2": 14, "N3": 14})
    n2_24 = [proj(c, 1.2, {"N1": 14, "N2": 24, "N3": 14}) for c in (6.9, 7.2)]
    n3_24 = [proj(c, 1.2, {"N1": 14, "N2": 14, "N3": 24}) for c in (6.9, 7.2)]
    n1_200 = [starts(k, lambda c: proj(c, 1.2)) for k in range(1, 6)]
    n23_200 = [starts(k, lambda c: proj(7.2, c)) for k in (1, 2)]
    cost_strings = [
        "gives 192.5 CPU hours with 6.9 CPU seconds per run of N1 and 196.2 with 7.2" if ("%.1f %.1f" % (p69["projection_before_any_cut"], p72["projection_before_any_cut"])) == "192.5 196.2" else None,
        "(%.1f CPU hours for N2 and N3 together, %.1f to %.1f for N1)" % (t69["long_N2"] + t69["long_N3"], t69["long_N1"], t72["long_N1"]),
        # the figures of the check under the ceiling of 200, as section 14.6 (finding 2) still names them
        "cut 1 from about %.2f CPU seconds per run of N1 (the check wrote 7.6), cut 2 from %.2f, cut 3 from %.2f, cut 4 from %.2f; with N1 at 7.2, cut 1 from about %.2f for N2 and N3 (the check wrote 1.26) and cut 2 from %.2f" % (
            n1_200[0], n1_200[1], n1_200[2], n1_200[3], n23_200[0], n23_200[1]),
        "One rung more in the ladder of N1 adds %.1f to %.1f CPU hours: with 15 rungs the projection is %.1f at 6.9 and %.1f at 7.2" % (
            p15_69["projection_before_any_cut"] - p69["projection_before_any_cut"], p15_72["projection_before_any_cut"] - p72["projection_before_any_cut"],
            p15_69["projection_before_any_cut"], p15_72["projection_before_any_cut"]),
        "(N1 main %.1f to %.1f; the long runs of N2 and N3 %.1f; the long runs of N1 %.1f to %.1f; re-check %.1f to %.1f), which is %.1f to %.1f hours of wall time" % (
            t69["main_N1"], t72["main_N1"], t69["long_N2"] + t69["long_N3"], t69["long_N1"], t72["long_N1"], t69["recheck"], t72["recheck"],
            p69["projection_before_any_cut"] / 8.4, p72["projection_before_any_cut"] / 8.4),
        "192.48 and 196.18" if ("%.2f %.2f" % (p69["projection_before_any_cut"], p72["projection_before_any_cut"])) == "192.48 196.18" else None,
    ]
    for s in cost_strings:
        if s is None: b8.append("a figure of the cost plan differs")
        elif s not in lock: b8.append("cost figure not in the lock as formed again: " + s)
    # design 8.1 is not copied into the lock: the savings of the cuts by the formula are searched in the design
    s_sav = "Savings of the cuts by the formula, in order: %.1f to %.1f; %.1f; %.1f; %.1f to %.1f; %.1f CPU hours" % (s69[0], s72[0], s69[1], s69[2], s69[3], s72[3], s69[4])
    if s_sav not in design: b8.append("cost figure not in the design as formed again: " + s_sav)
    if "`results/133_round4_pilot/pilot/N1/`" not in lock or str(PL.Mode(False).path("N1", "gate_result.json").relative_to(ROOT)) != "results/133_round4_pilot/pilot/N1/gate_result.json":
        b8.append("the folder of the hand-written gate result")
    if p69["cuts_triggered"] or p72["cuts_triggered"] or p15_69["cuts_triggered"] or p15_72["cuts_triggered"] != [1]: b8.append("cuts at the inputs of the plan")
    room = [100 * (200 / p["projection_before_any_cut"] - 1) for p in (p72, p69)]
    if [round(x) for x in room] != [2, 4]: b8.append("room under the ceiling: %r" % room)
    if any(p["cuts_triggered"] != [1] for p in n2_24 + n3_24) or not all(9.0 < p["projection_before_any_cut"] - q["projection_before_any_cut"] < 10.5 for p, q in zip(n2_24 + n3_24, (p69, p72, p69, p72))):
        b8.append("the pilot ladder of 24 rungs for N2 or N3: cost and cut")
    # criterion b on the 16 pilot orbits: the planned neighbours of one orbit against the limit
    per_orbit = len(PL.PILOT_LADDER) * PL.N_NEIGHBOURS
    if per_orbit != 384 or PL.B16_FAILS_FROM != 123 or per_orbit < PL.B16_FAILS_FROM or 16 * per_orbit != PL.B16_NEIGHBOURS: b8.append("384 against the limit of 123")
    # reading (vi) of H1 on the made-up case of the text: changes and which of them are bounds below (-1), above (+1)
    def reading_vi(vals, kinds):
        import statistics
        srt = sorted(vals); n = len(srt); L, U = srt[(n - 1) // 2], srt[n // 2]
        below = any(k == -1 and v >= L for v, k in zip(vals, kinds)); above = any(k == 1 and v <= U for v, k in zip(vals, kinds))
        M = statistics.median(vals)
        form = "neither side" if below and above else "at most" if below else "at least" if above else "as it is"
        return M, form, ("beyond" if form in ("at most", "neither side") or M < -0.05 else "inside")
    case = reading_vi([-0.10, -0.06, -0.04, -0.02, 0.00], [0, 0, 0, -1, 0])
    if case != (-0.04, "at most", "beyond"): b8.append("made-up case of reading (vi): %r" % (case,))
    if reading_vi([-0.10, -0.06, -0.04, -0.02, 0.00], [0, -1, 0, 0, 0])[1:] != ("as it is", "inside"): b8.append("reading (vi), a bound below the median")
    if reading_vi([-0.03, -0.02, 0.01, 0.02], [0, -1, 1, 0])[1] != "neither side": b8.append("reading (vi), both conditions")
    if "a bound below of -0.02 and 0.00, the first wording printed -0.04 and \"inside\", and this wording prints \"at most -0.04\" and \"beyond\"" not in lock: b8.append("the made-up case in the lock")
    # the stored second largest difference of the second code with its own directions (a report on development orbits and stand-ins)
    rep136 = ROOT / "results/136_round4_second_code/compare/REPORT_round1.md"
    if not rep136.is_file() or "devH#008 (P_R 0.644 %" not in rep136.read_text(): b8.append("0.644 % on devH#008 not found in the comparison report of experiment 136")
    # the field horizon_reading_orbits: named by no code of experiments 131, 133 and 137 but the script that writes it
    names_field = sorted(str(p.relative_to(ROOT)) for d in ("experiments/131_round4_families", "experiments/133_round4_pilot", "experiments/137_round4_test")
                         for p in (ROOT / d).glob("*.py") if "horizon_reading" in p.read_text())
    if names_field != ["experiments/131_round4_families/counts.py"]: b8.append("code that names horizon_reading_orbits: %r" % names_field)
    if "which section 8.2 allows." in (ROOT / "experiments/133_round4_pilot/README.md").read_text(): b8.append("the README of experiment 133 still has the corrected sentence")
    # the lock of 16:55 GMT: named by 12 digits in section 0; its 64 digits in neither lock, design nor LOGBOOK.md
    full4 = re.compile(r"bdddcf43892b[0-9a-f]{52}")
    logbook = (ROOT / "LOGBOOK.md").read_text()
    if "`bdddcf43892b` (the first 12 digits)" not in sec0: b8.append("section 0 does not name the lock of 16:55 GMT by 12 digits")
    for name, text in (("lock", lock), ("design", design), ("LOGBOOK.md", logbook)):
        if full4.search(text): b8.append("the checksum of the lock of 16:55 GMT stands in full in the " + name)
    if this.startswith("bdddcf43892b"): b8.append("this file is the lock of 16:55 GMT")
    in_logbook = {"first": EARLIER[0] in logbook, "second": EARLIER[1] in logbook, "third": EARLIER[2] in logbook, "this_file": this in logbook}
    if (in_logbook["first"], in_logbook["second"], in_logbook["third"]) != (True, False, True): b8.append("earlier lock checksums in LOGBOOK.md: %r" % in_logbook)
    if not all(("experiments/135_round4_lock/" + n) in cov for n in ("template_edits_f.py", "design_edits_f.py")): b8.append("the edit files of the repair are not in the list")
    say("F8_texts_and_figures_of_the_repair_after_the_check_of_the_lock_of_16_55", {
        "differences": b8, "replaced_sentences_searched": len(GONE8), "sentences_of_the_repair_searched_in_the_lock": len(THERE8),
        "sentences_searched_in_the_design": len(THERE8_DESIGN),
        "projection_at_the_inputs_of_the_budget_table": [p69["projection_before_any_cut"], p72["projection_before_any_cut"]],
        "under_the_ceiling_of_200_cost_per_run_of_N1_from_which_cuts_1_to_5_are_applied": n1_200,
        "under_the_ceiling_of_200_cost_per_run_of_N2_N3_from_which_cuts_1_and_2_are_applied_with_N1_at_7.2": n23_200,
        "room_under_the_ceiling_of_200_percent": room, "made_up_case_of_reading_vi": case, "code_that_names_horizon_reading_orbits": names_field,
        "full_checksums_of_lock_files_in_LOGBOOK": in_logbook}, not b8)

    # F9 the rebuild after LOGBOOK.md entry 28 (agent `lock-g`): five decisions
    GONE9 = [  # decision 1, the ceiling
             "200 CPU hours (MD-6; E26-5)", "against the ceiling of 200.", "If the projection is above 200", "at or below 200 or the five cuts",
             "The ceiling of 200 lies 2 to 4 %", "The ceiling lies 2 to 4 % above", "The ceiling therefore lies 2 to 4 %",
             "the ceiling of 200 and the factors of the long runs stand", "A ceiling of 200 CPU hours triggers the cuts",
             "the ceiling of 200 CPU hours lies 2 to 4 %", "and the second of these applies cut 1", "which applies cut 1), and it eases no claim",
             "One point to look at before registering", "may keep them, knowing how near the cuts are", "or change the ceiling or a factor",
             "is the coordinator's to say before registering", "and is returned to the coordinator in section 14.3",
             # decision 2, the starts
             "the call with `--stage prep` that E27-10 puts first is a start", "the call `--stage prep` included, so that after it at most two counted starts remain",
             "of which the call `--stage prep` is one", "such a start is counted. A start is ended",
             # decision 3, the readings accepted as rules
             "to look at before registering", "look at it before registering", "This reading goes beyond the words",
             "goes beyond the words of decision 10 and is marked there", "where the reading goes beyond the words of the decision and says so",
             "Readings taken by the agent of this build", "As this file stands: no neighbour", "As this text stands (PL-57)",
             # decision 5, the tolerances and the second code
             "has not yet been brought to the amended text", "The second code has not been brought to the amended text",
             "had not been brought to the amended", "is being brought to the amended text", "It is now brought to the amended text",
             "it is brought to the amended text", "The second code is brought to the amended text", "the second code is brought to the amended text",
             "was not awaited;", "and not awaited", "was being made by another agent", "both may end after this lock", "which may end after the lock",
             "The values as measured before amendment 1", ", as measured before amendment 1; evaluations 3 and 4 of the tolerance rule",
             "at its value measured before amendment 1", "Both are read again after amendment 1, by the same rule (E27-8)",
             "Both are read again after amendment 1 by the rule of section 5", "the protocol carries the values read after the amendment",
             "as read again after amendment 1, from development orbits", "are those measured before the amendment",
             "stand with the values measured before amendment 1", "Three quantities are still to be formed",
             # section 0, the count of earlier files, the passes
             "This lock replaces four earlier files", "say that the four earlier files", "the first of the four earlier files", "Of the four earlier files",
             "by none of the four.", "in five passes", "built after `LOGBOOK.md` entry 27 and rule amendment 1",
             "a bar, a set, the orbits a bar is read on, or a predicted radius** (section 14.3). One point",
             "a gate criterion, the ladder rule, a bar, a set,"]
    THERE9 = ["# Round 4: the pre-pilot lock (built after `LOGBOOK.md` entry 28 and rule amendment 1)",
              "- **Ceiling:** 240 CPU hours (E28-1; PL-66;", "against the ceiling of 240.", "If the projection is above 240, the ceiling (E28-1; PL-66), cut 1 is applied",
              "until it is at or below 240 or the five cuts are spent", "240 is 1.2 x 196.2, rounded up to the next 10",
              "The ceiling of 240 lies 22 to 25 % above the projection at the plan's own inputs", "about 29 hours at the ceiling (240 / 8.4 = 28.6)",
              "and neither applies a cut", "`CEILING_CPU_HOURS = 240.0`",
              "**A start with `--stage prep`, which E27-10 puts first, integrates no neighbour and is not a counted start (E28-2; PL-67",
              "**A start with `--stage prep` integrates no neighbour and is not a counted start (E28-2).**", "such a start is counted, unless it is a start with `--stage prep`",
              "**The rule, accepted by the coordinator (E28-3; PL-68;", "entry 28, decision 3, accepts both as rules (E28-3; PL-68)",
              "**Rules accepted by the coordinator (entry 28, decision 3; PL-68):**", "a rule accepted by the coordinator, E28-3; PL-68",
              "- **Case 6 against case 4: a limit, recorded by decision of the coordinator (E28-4; PL-69).** The rule text is not changed.",
              "**Case 6 against case 4 (entry 28, decision 4; PL-69).** The rule text is not changed.",
              "rounding decides between \"prediction failed\" (case 6) and \"abstain, case 4\"", "The largest miss on the 879 orbits is 7.0e-07",
              "In the test the library's status decides how an orbit is treated",
              "**Both were read again after amendment 1, by the same rule, and are unchanged (E27-8; E28-5; PL-70).**",
              "T_text = 1e-4", "T_own = 1.11 %", "version string \"r4second 1.2 (27 December 2026)\"",
              "The second code (`r4second 1.2`) and its comparison are fixed by the freeze manifest, not by the pre-pilot lock",
              "it and its comparison are fixed by the freeze manifest, not by this lock",
              "`results/136_round4_second_code/compare/REPORT_round3.md`", "both codes give a radius on 879 of 879 orbits",
              "the largest difference with the text's directions is 3.5e-06", "140 of 144 altered or made-up rows with the same status and case",
              "- **This lock replaces five earlier files, none of which was registered.**", "`b31e42afcedd` (the first 12 digits)",
              "say that the five earlier files (section 0) are not registered",
              "**Nothing waits that can change which orbits are pilot orbits, a gate criterion, the ladder rule, the cost rule, a bar, a set, the orbits a bar is read on, or a predicted radius.**",
              "**The five decisions of `LOGBOOK.md` entry 28,**", "`LOGBOOK.md` was edited by none of the five."]
    THERE9_DESIGN = ["in six passes", "**Sixth pass (PL-66 onward).**", "- **Ceiling:** 240 CPU hours (E28-1; PL-66;", "| PL-66 |", "| PL-67 |", "| PL-68 |", "| PL-69 |", "| PL-70 |",
                     "is not a counted start (E28-2; PL-67", "- **Case 6 against case 4: a limit, recorded by decision of the coordinator (E28-4; PL-69).**",
                     "A ceiling triggers the cuts: 240 CPU hours by entry 28, decision 1 (PL-66)", "The ceiling of 240 CPU hours (E28-1; PL-66) lies 22 to 25 % above the projection at these inputs",
                     "`E28-n`: decision n of `LOGBOOK.md` entry 28."]
    b9 = ["still in the lock: " + s for s in GONE9 if s in lock] + ["still in the design: " + s for s in GONE9 if s in design]
    b9 += ["not in the lock: " + s for s in THERE9 if s not in lock] + ["not in the design: " + s for s in THERE9_DESIGN if s not in design]
    n_flag = len(re.findall(r"[Aa]n orbit on which library and second code differ in status is flagged and listed", lock))
    if n_flag < 2: b9.append("the sentence on the flag of decision 4 stands %d times in the lock, not in section 5 and in section 14.3" % n_flag)
    # the paragraph "What waits for the coordinator" leaves nothing to look at or to choose
    waits = lock.split("**What waits for the coordinator.**")[1].split("**Further points, none of which changes a rule of this file.**")[0]
    for s in ("look at", "may keep", "or change", "to say before", "is returned", "is marked"):
        if s in waits: b9.append("the paragraph on what waits for the coordinator holds: " + s)
    if "decided by entry 28, decision 1" not in waits or "In the registering entry" not in waits: b9.append("the paragraph on what waits for the coordinator: the decision on the ceiling or the registering entry is missing")
    # decision 1: the ceiling of the cost script, and the figures under it (estimates from step counts; no orbit is read)
    import math
    if CO.CEILING_CPU_HOURS != 240.0 or CO.C["ceiling_cpu_hours"] != 240.0 or CO.project({"N1": 7.2, "N2": 1.2, "N3": 1.2}, R14, ORB)["ceiling_cpu_hours"] != 240.0:
        b9.append("the ceiling of the cost script is not 240")
    reads_ceiling = sorted(q.name for q in (ROOT / "experiments/133_round4_pilot").glob("*.py") if q.name != "test_p4_pilot.py" and re.search(r"\[\"ceiling_cpu_hours\"\]|CEILING_CPU_HOURS", q.read_text()))
    if reads_ceiling != ["p4_cost.py"]: b9.append("code of experiment 133 that reads a ceiling: %r" % reads_ceiling)
    sha133_before = {"p4_lib.py": "27c1fdc2fb79d693ea74df8381c8c486ee2c59bcab57e94325b87e1e10da7c49", "p4_worker.py": "5a1fe6d46be89e6e26730c6c107359c7c5e0182fd125e2940ccd02a2f1cd2f05",
                     "p4_run.py": "3e7f1d6c372dd3ae63ebcbcbad6eec4130d19b2cf9ce207326d0e48a978ebbb3", "p4_gate.py": "9f5a524c5cbfe4688d2cdf4f47bdeb234252c56996e4c0d72c1522e0b4f46824",
                     "p4_ladder.py": "5b237ed30906577ab656e546cc26838e397f03c1807ebaf3e32c835b04ad16fe", "p4_predict_dryrun.py": "c43ef55b15b4c462c24986872b060ff828d3887f6ea237942963386b3047a762"}
    changed133 = sorted(n for n, s in sha133_before.items() if sha(ROOT / "experiments/133_round4_pilot" / n) != s)
    if changed133: b9.append("pilot code that the lock says is unchanged since the lock of 17:55 GMT differs: %r" % changed133)
    def proj9(c1, c23, rungs=R14, c3=None): return CO.project({"N1": c1, "N2": c23, "N3": c23 if c3 is None else c3}, rungs, ORB)      # the ceiling of the script: 240
    q69, q72 = proj9(6.9, 1.2), proj9(7.2, 1.2)
    room9 = [100 * (240 / q["projection_before_any_cut"] - 1) for q in (q72, q69)]
    if [round(x) for x in room9] != [22, 25]: b9.append("room under the ceiling of 240: %r" % room9)
    if math.ceil(1.2 * q72["projection_before_any_cut"] / 10) * 10 != 240 or "%.1f" % (1.2 * 196.2) != "235.4": b9.append("1.2 x 196.2 rounded up to the next 10 is not 240")
    if "%.1f" % (240 / 8.4) != "28.6" or round(240 / 8.4) != 29: b9.append("wall time at the ceiling")
    n1_240 = [starts(k, lambda c: proj9(c, 1.2)) for k in range(1, 6)]
    n23_240 = [starts(k, lambda c: proj9(7.2, c)) for k in (1, 2)]
    q15 = [proj9(c, 1.2, {"N1": 15, "N2": 14, "N3": 14}) for c in (6.9, 7.2)]
    q24 = [proj9(c, 1.2, r_) for r_ in ({"N1": 14, "N2": 24, "N3": 14}, {"N1": 14, "N2": 14, "N3": 24}) for c in (6.9, 7.2)]
    p24 = [proj(c, 1.2, r_) for r_ in ({"N1": 14, "N2": 24, "N3": 14}, {"N1": 14, "N2": 14, "N3": 24}) for c in (6.9, 7.2)]      # under the ceiling of 200
    if q69["cuts_triggered"] or q72["cuts_triggered"] or any(q["cuts_triggered"] for q in q15 + q24): b9.append("a cut at the inputs of the plan, with 15 rungs for N1 or with 24 rungs for N2 or N3, under the ceiling of 240")
    if any(q["cuts_triggered"] != [1] for q in p24): b9.append("24 rungs for N2 or N3 under the ceiling of 200")
    # under the ceiling of 200: by how much a run may be dearer before cut 1 and cut 2 (N1 at 7.2 CPU seconds per run)
    one_factor_200 = [starts(k, lambda f: CO.project({"N1": 7.2 * f, "N2": 1.2 * f, "N3": 1.2 * f}, R14, ORB, ceiling=200.0)) for k in (1, 2)]
    pct = {"cut_1_N1_alone": 100 * (n1_200[0] / 7.2 - 1), "cut_2_N1_alone": 100 * (n1_200[1] / 7.2 - 1), "cut_2_all_three_by_one_factor": 100 * (one_factor_200[1] - 1)}
    if ("%.1f" % pct["cut_1_N1_alone"], "%.0f" % pct["cut_2_N1_alone"], "%.0f" % pct["cut_2_all_three_by_one_factor"]) != ("4.3", "27", "12"): b9.append("percentages under the ceiling of 200: %r" % pct)
    cost9 = [
        "cut 1 is applied from about %.2f CPU seconds per run of N1, cut 2 from %.2f, cut 3 from %.2f, cut 4 from %.2f and cut 5 from %.2f" % tuple(n1_240),
        "cut 1 is applied from about %.2f CPU seconds per run of N2 and of N3 and cut 2 from %.2f" % tuple(n23_240),
        "cut 1 from about %.2f CPU seconds per run of N1, cut 2 (control U4, and with it bar C) from %.2f, cut 4 (the quota of N1 from 64 to 48) from %.2f" % (n1_240[0], n1_240[1], n1_240[3]),
        "cut 1 (the horizon list of N1) was applied from about %.2f CPU seconds per run of N1, 4.3 %% above the estimate of 7.2, or with 15 rungs at 7.2; cut 2 (control U4, and with it bar C) from %.2f, 27 %% above that estimate, or from 12 %% when the runs of all three families are dearer by one factor" % (n1_200[0], n1_200[1]),
        "cut 1 from 4.3 % above the estimate; cut 2 from 27 % above it for N1 alone, or from 12 % when the runs of all three families are dearer by one factor",
        "%.1f to %.1f CPU hours at the plan's other inputs, which applies no cut under the ceiling of 240 and applied cut 1 under the ceiling of 200" % (
            min(q["projection_before_any_cut"] for q in q24), max(q["projection_before_any_cut"] for q in q24)),
    ]
    b9 += ["cost figure not in the lock as formed again: " + s for s in cost9 if s not in lock]
    for s in cost9[:2] + ["| PL-66 |"]:
        if s not in design and not s.startswith("| PL"): b9.append("cost figure not in the design as formed again: " + s)
    if "cuts 1 to 5 from about %.2f, %.2f, %.2f, %.2f and %.2f CPU seconds per run of N1 at the plan's other inputs; cuts 1 and 2 from about %.2f and %.2f per run of N2 and of N3 with N1 at 7.2" % tuple(n1_240 + n23_240) not in design:
        b9.append("the figures of the row PL-66 of the design")
    # decisions 4 and 5: the figures of the comparison after amendment 1, searched in its report (development orbits, stand-ins, made-up rows)
    d136 = ROOT / "results/136_round4_second_code/compare"
    rep3 = (d136 / "REPORT_round3.md").read_text()
    for s in ("Both codes give a radius on 879 of 879 orbits", "largest 3.5e-06 with seed 1", "A#025", "**T_text = 1e-4, the default**", "**T_own = 1.11 % (0.0111)**",
              "1.1009 % on H#039", "the same status and case on 140 of 144", "On the 879 orbits the largest miss is 7.0e-07", "replaced by 0",
              "brought to the amended text as `r4second 1.2`"):
        if s not in rep3: b9.append("not in the comparison report of experiment 136: " + s)
    listed3 = dict((l.split(None, 1)[1].strip(), l.split(None, 1)[0]) for l in (d136 / "SHA256_round3.txt").read_text().splitlines() if l.strip() and not l.startswith("#"))
    for f in ("results/136_round4_second_code/compare/REPORT_round3.md", "experiments/136_round4_second_code/code/r4second.py"):
        if listed3.get(f) != sha(ROOT / f): b9.append("the checksum of %s is not that of SHA256_round3.txt of its comparison" % f)
    if 'VERSION = "r4second 1.2 (27 December 2026)"' not in (ROOT / "experiments/136_round4_second_code/code/r4second.py").read_text(): b9.append("the version string of the second code")
    # the lock of 17:55 GMT: named by 12 digits in section 0; its 64 digits in neither lock, design nor LOGBOOK.md
    full5 = re.compile(r"b31e42afcedd[0-9a-f]{52}")
    if "`b31e42afcedd` (the first 12 digits)" not in sec0: b9.append("section 0 does not name the lock of 17:55 GMT by 12 digits")
    for name, text in (("lock", lock), ("design", design), ("LOGBOOK.md", logbook)):
        if full5.search(text): b9.append("the checksum of the lock of 17:55 GMT stands in full in the " + name)
    if this.startswith("b31e42afcedd"): b9.append("this file is the lock of 17:55 GMT")
    for name in ("edit_design_1b.py", "make_template.py", "design_edits_g.py", "template_edits_g.py", "README.md", "consistency_checks.py", "covered.py"):
        if full5.search((HERE / name).read_text()) or this in (HERE / name).read_text(): b9.append("a full checksum of an unregistered lock file stands in " + name)
    if not all(("experiments/135_round4_lock/" + n) in cov for n in ("template_edits_g.py", "design_edits_g.py")): b9.append("the edit files of the rebuild are not in the list")
    # the guard of the pilot code on a copy of the lock of 17:55 GMT, if the copy made before the rebuild still lies in the scratch folder
    old_lock = SCRATCH / "r4build1d/lock-g/before/PREPILOT_LOCK_ROUND4.md"
    guard_old = "the copy of the lock of 17:55 GMT is not in the scratch folder; not called"
    if old_lock.is_file() and sha(old_lock).startswith("b31e42afcedd"):
        SEVEN = [PL.HERE / n for n in ("p4_lib.py", "p4_worker.py", "p4_run.py", "p4_gate.py", "p4_ladder.py", "p4_cost.py", "p4_predict_dryrun.py")]
        guard_old = []
        with tempfile.TemporaryDirectory() as td:
            stand_in = pathlib.Path(td) / "copy_of_LOGBOOK.md"
            stand_in.write_text(logbook + "\nchecksum of the pre-pilot lock (a line added to a copy, for a check): " + this + "\n")
            for lb_name, lb in (("LOGBOOK.md as it is", ROOT / "LOGBOOK.md"), ("the copy of LOGBOOK.md with the checksum of this lock", stand_in)):
                try:
                    PL.lock_guard(SEVEN, lock=old_lock, logbook=lb); guard_old.append(lb_name + ": accepted")
                    b9.append("the guard accepts the lock of 17:55 GMT with " + lb_name)
                except SystemExit as exc:
                    guard_old.append(lb_name + ": " + str(exc)[:7])
    # the README of experiment 133 (decision 2), and what the files of the pipeline name as the ceiling (listed; decides nothing)
    readme133 = (ROOT / "experiments/133_round4_pilot/README.md").read_text()
    if "A start with `--stage prep` integrates no neighbour and is not a counted start." not in readme133 or "`CEILING_CPU_HOURS`" not in readme133: b9.append("the README of experiment 133")
    pipeline = {}
    for q in sorted((ROOT / "experiments/137_round4_test").glob("*")):
        if q.is_file() and q.suffix in (".py", ".json", ".md", ".sh"):
            tx = q.read_text()
            hits = sorted(set(re.findall(r"ceiling of (\d+)|\"ceiling_cpu_hours\": (\d+)", tx)))
            if hits: pipeline[q.name] = sorted(set(a_ or b_ for a_, b_ in hits))
    say("F9_texts_and_figures_of_the_rebuild_after_entry_28", {
        "differences": b9, "replaced_sentences_searched": len(GONE9), "sentences_of_entry_28_searched_in_the_lock": len(THERE9) + 1,
        "sentences_searched_in_the_design": len(THERE9_DESIGN), "ceiling_of_the_cost_script": CO.CEILING_CPU_HOURS,
        "entry_of_p4_lib_COST_that_no_code_reads": PL.COST["ceiling_cpu_hours"], "code_of_experiment_133_that_reads_a_ceiling": reads_ceiling,
        "projection_at_the_inputs_of_the_budget_table": [q69["projection_before_any_cut"], q72["projection_before_any_cut"]],
        "room_under_the_ceiling_of_240_percent": room9,
        "under_the_ceiling_of_240_cost_per_run_of_N1_from_which_cuts_1_to_5_are_applied": n1_240,
        "under_the_ceiling_of_240_cost_per_run_of_N2_N3_from_which_cuts_1_and_2_are_applied_with_N1_at_7.2": n23_240,
        "projection_with_15_rungs_for_N1": [q["projection_before_any_cut"] for q in q15],
        "projection_with_24_rungs_for_N2_then_N3_at_6.9_and_7.2": [q["projection_before_any_cut"] for q in q24],
        "under_the_ceiling_of_200_percent_by_which_a_run_may_be_dearer": pct,
        "guard_on_a_copy_of_the_lock_of_17_55": guard_old, "what_the_files_of_the_pipeline_name_as_the_ceiling": pipeline,
        "this_lock_first_12_digits": this[:12]}, not b9)

out["failed"] = fail
# The checksum of a lock file that is not registered is written with its first 12 digits only (lock 14.3; PL-65): the
# messages of the guard quote the checksum of the lock in full, so it is shortened before the file is written.
text_out = json.dumps(out, indent=1, default=str) + "\n"
if not NO_LOCK:
    for full in {sha(ROOT / "PREPILOT_LOCK_ROUND4.md")}:
        text_out = text_out.replace(full, full[:12] + " (the first 12 digits)")
(HERE / "consistency_checks.json").write_text(text_out)
print("FAILED: %s" % fail if fail else "all checks of this script hold" + (" (part F not run)" if NO_LOCK else ""))
sys.exit(1 if fail else 0)
