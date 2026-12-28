"""Item 4, addition: the run record of LOGBOOK entries 20 and 21 (start, end, workers, exit, jobs,
failed of every start) against runlog.tsv and against the pipeline's own stage_starts.jsonl and
stages.jsonl; the code and config that config_used.json of each set records against the manifest;
the commands of the two driver scripts against protocol 8.4. Read-only."""
import datetime
import json
import re

from common import HEX, ROOT, SETS, TEST, logbook_entry, read_jsonl, sha256_file, write_out

UTC = datetime.timezone.utc
e20, e21 = logbook_entry(20), logbook_entry(21)
problems, out = [], {}


def hms(t):
    return datetime.datetime.fromtimestamp(t, UTC).strftime("%H:%M:%S")


def sec(a, b):
    """seconds between two HH:MM:SS strings, modulo a day"""
    f = lambda x: int(x[:2]) * 3600 + int(x[3:5]) * 60 + int(x[6:8])
    d = abs(f(a) - f(b))
    return min(d, 86400 - d)


stage = {}
for s in SETS:
    starts = {r["stage"]: r for r in read_jsonl(TEST / s / "stage_starts.jsonl")}
    for r in read_jsonl(TEST / s / "stages.jsonl"):
        t0 = datetime.datetime.strptime(r["started"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=UTC).timestamp()
        stage[(s, r["stage"])] = {"start": r["started"][11:], "end": hms(t0 + r["wall_seconds"]), "workers": r["workers"],
                                  "workers_start_line": starts[r["stage"]]["workers"], "jobs": r["info"].get("jobs"), "failed": r["info"].get("failed")}
runlog = {}
for ln in (ROOT / "notes/18_test_run_commands/runlog.tsv").read_text().splitlines():
    f = ln.split("\t")
    runlog[(f[2], f[3])] = {"start": f[0][11:], "end": f[1], "workers": f[4], "exit": f[5]}

rows = []
# entry 20: predict
for s in SETS:
    m = re.search(r"^\| " + re.escape(s) + r" \| ([\d:]+) \| ([\d:]+) \| (\d+) \| (\d+) \|", e20, re.M)
    lb = {"start": m.group(1), "end": m.group(2), "workers": int(m.group(3)), "exit": int(m.group(4))}
    rows.append((s, "predict", lb, None, None))
# entry 21: job stages
for m in re.finditer(r"^\| (A|D|C2|L|H|U) \| (neighbours|second|recheck) \| (?:\d+ Dec )?([\d:]+) \| (?:\d+ Dec )?([\d:]+) \| (\d+) \| (\d+) \| ([\d,]+) \| (\d+) \|", e21, re.M):
    rows.append((m.group(1), m.group(2), {"start": m.group(3), "end": m.group(4), "workers": int(m.group(5)), "exit": int(m.group(6))},
                 int(m.group(7).replace(",", "")), int(m.group(8))))
# entry 21: tables and analyse
for m in re.finditer(r"^\| (A|D|C2|L|H|U) \| ([\d:]+), (\d) \| `" + HEX + r"` \| ([\d:]+), (\d) \| (.*) \|$", e21, re.M):
    rows.append((m.group(1), "tables", {"start": m.group(2), "end": None, "workers": None, "exit": int(m.group(3))}, None, None))
    rows.append((m.group(1), "analyse", {"start": m.group(4), "end": None, "workers": None, "exit": int(m.group(5)), "line": m.group(6)}, None, None))
table = []
for s, st, lb, jobs, failed in rows:
    p, rl = stage[(s, st)], runlog[(s, st)]
    r = {"set": s, "stage": st, "logbook_start": lb["start"], "runlog_start": rl["start"], "pipeline_start": p["start"],
         "logbook_end": lb["end"], "runlog_end": rl["end"], "pipeline_end": p["end"], "logbook_workers": lb["workers"],
         "runlog_workers": rl["workers"], "pipeline_workers": p["workers"], "logbook_exit": lb["exit"], "runlog_exit": rl["exit"],
         "logbook_jobs": jobs, "pipeline_jobs": p["jobs"], "logbook_failed": failed, "pipeline_failed": p["failed"]}
    bad = []
    if lb["start"] != rl["start"] or sec(lb["start"], p["start"]) > 3:
        bad.append("start")
    if lb["end"] is not None and (lb["end"] != rl["end"] or sec(lb["end"], p["end"]) > 3):
        bad.append("end")
    if lb["workers"] is not None and lb["workers"] != p["workers"]:
        bad.append("workers (logbook against pipeline)")
    if p["workers"] != p["workers_start_line"]:
        bad.append("workers (stage_starts against stages)")
    if f"exit={lb['exit']}" != rl["exit"]:
        bad.append("exit")
    if jobs is not None and (jobs != p["jobs"] or failed != p["failed"]):
        bad.append("jobs or failed")
    r["differs"] = bad
    r["runlog_workers_differs_from_pipeline"] = rl["workers"] != f"workers={p['workers']}"
    table.append(r)
    if bad:
        problems.append(r)
out["starts_compared"] = len(table)
out["starts_where_logbook_differs_from_runlog_or_pipeline"] = [r for r in table if r["differs"]]
out["starts_where_runlog_tsv_prints_another_worker_number_than_the_pipeline_recorded"] = \
    [f"{r['set']} {r['stage']}: runlog {r['runlog_workers']}, stage_starts.jsonl and stages.jsonl {r['pipeline_workers']}" for r in table if r["runlog_workers_differs_from_pipeline"]]
# the verdict lines of entry 21 against the last line 'verdict of the set' of the console logs
for s, st, lb, _, _ in rows:
    if st == "analyse":
        log = [p for p in (ROOT / "notes/18_test_run_commands/console").iterdir() if p.name.startswith(f"analyse_{s}.")]
        lines = [l for l in log[0].read_text().splitlines() if "verdict of the set" in l]
        ok = len(lines) == 1 and lines[0] == lb["line"]
        out.setdefault("verdict_lines", {})[s] = {"logbook": lb["line"], "console": lines, "equal": ok}
        if not ok:
            problems.append({"set": s, "what": "verdict line of entry 21 against the console log", "logbook": lb["line"], "console": lines})
# the seal printed by every console log of stage 1 and of every job stage against entry 20
log_seal = {s: re.search(r"^\| " + re.escape(s) + r" \|.*`(" + HEX + r")` \|\s*$", e20, re.M).group(1) for s in SETS}
out["console_seals"] = {}
for s in SETS:
    got = {}
    for pth in sorted((ROOT / "notes/18_test_run_commands/console").iterdir()):
        mm = re.match(r"(predict|neighbours|second|recheck)_" + re.escape(s) + r"\.", pth.name)
        if mm:
            txt = pth.read_text()
            if mm.group(1) == "predict":
                found = re.findall(r"^SEAL of set " + re.escape(s) + r" \(.*?\): (" + HEX + r")$", txt, re.M)
            else:
                found = re.findall(r"; seal (" + HEX + r")$", txt, re.M)
            got[mm.group(1)] = found
    ok = all(v == [log_seal[s]] for v in got.values()) and len(got) == (4 if s in ("D", "U") else 3)
    out["console_seals"][s] = {"stages_with_a_seal_line": list(got), "each_prints_once_the_seal_of_entry_20": ok}
    if not ok:
        problems.append({"set": s, "what": "seal lines of the console logs", "found": got, "entry20": log_seal[s]})
# conclude
mc = re.search(r"`--conclude` was run once, ([\d:]+) GMT, exit (\d), after the sixth report existed", e21)
rc = runlog[("all", "conclude")]
out["conclude"] = {"logbook": mc.group(0), "runlog": rc, "equal": mc.group(1) == rc["start"] and f"exit={mc.group(2)}" == rc["exit"]}
if not out["conclude"]["equal"]:
    problems.append({"what": "conclude line", **out["conclude"]})

# ---- config and code recorded by the pipeline in config_used.json of each set
manifest = {l.split("  ", 1)[1]: l.split("  ", 1)[0] for l in (ROOT / "ROUND3_FREEZE_MANIFEST.txt").read_text().splitlines() if l.strip()}
out["config_used"] = {}
for s in SETS:
    cu = json.loads((TEST / s / "config_used.json").read_text())
    code = cu.get("code_sha256") or {}
    rec = {"config_sha256": cu.get("config_sha256"), "config_sha256_equals_manifest_line": cu.get("config_sha256") == manifest["experiments/110_round3_test/config_round3.json"],
           "freeze": cu.get("freeze"), "script": cu.get("script"), "set": cu.get("set"), "unseal_variable_set": cu.get("unseal_variable_set"),
           "python": cu.get("python"), "platform": cu.get("platform"), "code_files_recorded": len(code)}
    diff = {}
    for name, h in code.items():
        # version 1 looked for a manifest path that ends with the recorded name and found none: the
        # names are short forms ("110/r3_run.py", "rfi/jobs.py", "080/...", "100/..."). They are mapped here.
        pre, rest = name.split("/", 1)
        folder = {"110": "experiments/110_round3_test", "080": "experiments/080_lockbox", "100": "experiments/100_label_repair",
                  "rfi": "src/rfi", "rfi_r3": "src/rfi_r3"}[pre]
        cands = [p for p in manifest if p == f"{folder}/{rest}"]
        now = [manifest[p] for p in cands]
        if h not in now:
            diff[name] = {"recorded": h, "manifest": dict(zip(cands, now))}
    rec["code_files_whose_recorded_checksum_is_not_the_manifest_line"] = diff
    rec["config_of_the_sets_and_design_equal_config_round3_json"] = (cu.get("config") == json.loads((ROOT / "experiments/110_round3_test/config_round3.json").read_text()))
    out["config_used"][s] = rec
    if diff or not rec["config_sha256_equals_manifest_line"] or cu.get("unseal_variable_set") or (cu.get("freeze") or {}).get("manifest_sha256") != sha256_file(ROOT / "ROUND3_FREEZE_MANIFEST.txt"):
        problems.append({"set": s, "what": "config_used.json", **rec})

# ---- the commands of the two driver scripts against protocol 8.4
s1 = (ROOT / "notes/18_test_run_commands/step1_predict.sh").read_text()
s2 = (ROOT / "notes/18_test_run_commands/step2to4_run.sh").read_text()
cmds = [l.strip() for l in (s1 + s2).splitlines() if "$PY" in l and not l.strip().startswith(("#", "PY="))]
want = [
    "nice -n 5 $PY -B $E/r3_run.py --config $C --set $s --stage predict --workers $W --manifest-sha256 $M > $L/predict_$s.$(date -u +%H%M%S).log 2>&1",
    "nice -n 5 $PY -B $E/r3_run.py --config $C --set $s --stage $st --seal $S > $log 2>&1",
    "nice -n 5 $PY -B $E/r3_run.py --config $C --set $s --stage $st --workers $W --seal $S > $log 2>&1",
    "nice -n 5 $PY -B $E/r3_analyse.py --conclude --config $C > $L/conclude.$(date -u +%H%M%S).log 2>&1"]
out["driver_commands"] = cmds
out["driver_commands_are_the_four_forms_of_8_4 (free parts: nice, -B, redirection)"] = cmds == want
out["driver_variables"] = {k: re.search(r"^" + k + r"=(\S+?);?\s", s1 + s2, re.M).group(1) for k in ("M", "W")}
out["driver_env"] = {"exports PYTHONDONTWRITEBYTECODE=1 and unsets RFI_UNSEAL_LOCKBOX": all("export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX" in x for x in (s1, s2)),
                     "PY, E, C": [re.search(r"^PY=.*$", x, re.M).group(0) for x in (s1, s2)]}
if cmds != want or out["driver_variables"]["M"] != sha256_file(ROOT / "ROUND3_FREEZE_MANIFEST.txt"):
    problems.append({"what": "driver commands", "commands": cmds})
out["problems"] = problems
write_out("s4c_logbook_run_record.json", json.dumps(out, indent=1) + "\n")
write_out("s4c_run_record_table.tsv", "\t".join(table[0].keys()) + "\n" + "".join("\t".join(str(v) for v in r.values()) + "\n" for r in table))
print("starts compared", len(table), "| differ:", len(out["starts_where_logbook_differs_from_runlog_or_pipeline"]))
print("runlog workers differ from the pipeline's record:", out["starts_where_runlog_tsv_prints_another_worker_number_than_the_pipeline_recorded"])
print("console seal lines equal entry 20:", {s: v["each_prints_once_the_seal_of_entry_20"] for s, v in out["console_seals"].items()})
print("verdict lines:", {s: v["equal"] for s, v in out["verdict_lines"].items()}, "| conclude:", out["conclude"]["equal"])
for s in SETS:
    c = out["config_used"][s]
    print(s, "config_used:", c["config_sha256_equals_manifest_line"], c["freeze"], c["script"], c["unseal_variable_set"], c["python"], c["platform"], "code files", c["code_files_recorded"],
          "not on manifest value:", c["code_files_whose_recorded_checksum_is_not_the_manifest_line"], "| config equal:", c["config_of_the_sets_and_design_equal_config_round3_json"])
print("driver commands as 8.4:", out["driver_commands_are_the_four_forms_of_8_4 (free parts: nice, -B, redirection)"], out["driver_variables"], out["driver_env"])
print("PROBLEMS", len(problems))
for p in problems:
    print("  ", json.dumps(p, default=str)[:700])
