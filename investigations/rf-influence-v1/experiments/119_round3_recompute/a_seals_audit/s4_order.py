"""Item 4: order of operations and the deviations of protocol 8.6, from stage_starts.jsonl,
stages.jsonl, file times, and notes/18_test_run_commands/. Read-only (the id search runs
an id search over results/, notes/ and experiments/; nothing under data/ is opened)."""
import datetime
import json
import os
import re
import sys

from common import ROOT, SETS, TEST, logbook_entry, read_jsonl, sha256_file, write_out

UTC = datetime.timezone.utc
ts = lambda t: datetime.datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%d %H:%M:%S")
parse = lambda s: datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S").replace(tzinfo=UTC).timestamp()
man_t = os.stat(ROOT / "ROUND3_FREEZE_MANIFEST.txt").st_mtime
CFG_SHA = sha256_file(ROOT / "experiments/110_round3_test/config_round3.json")
ORDER = ["predict", "neighbours", "second", "recheck", "tables", "analyse"]
JOB = ("neighbours", "second", "recheck")
REC = {"neighbours": "neighbours.jsonl", "second": "neighbours_long.jsonl", "recheck": "recheck_tol.jsonl"}
findings, out = [], {"sets": {}}


def note(kind, **kw):
    findings.append(dict(kind=kind, **kw))


# ---- runlog and console of the coordinator
runlog = []
for ln in (ROOT / "notes/18_test_run_commands/runlog.tsv").read_text().splitlines():
    f = ln.split("\t")
    runlog.append({"start": f[0], "end": f[1], "set": f[2], "stage": f[3], "workers": f[4], "exit": f[5], "extra": f[6] if len(f) > 6 else ""})
console = sorted(p.name for p in (ROOT / "notes/18_test_run_commands/console").iterdir())
out["runlog_lines"] = len(runlog)
out["runlog_exit_codes"] = sorted({r["exit"] for r in runlog})
out["console_logs"] = len(console)

first_nb_start = None
pred_fixed_latest = 0
all_stage_rows = []
for s in SETS:
    d = TEST / s
    want = [st for st in ORDER if st != "second" or s in ("D", "U")]
    starts = read_jsonl(d / "stage_starts.jsonl")
    ends = read_jsonl(d / "stages.jsonl")
    o = {"stages_wanted": want, "starts": [(r["stage"], r["started"], r["workers"]) for r in starts],
         "ends": [(r["stage"], r["started"], r["workers"]) for r in ends]}
    if [r["stage"] for r in starts] != want:
        note("order_or_number_of_starts", set=s, got=[r["stage"] for r in starts], want=want)
    if [r["stage"] for r in ends] != want:
        note("order_or_number_of_ends", set=s, got=[r["stage"] for r in ends], want=want)
    if {r["script"] for r in starts + ends} != {"r3_run.py"}:
        note("another_script", set=s, got=sorted({r["script"] for r in starts + ends}))
    prev_end = None
    table = []
    for a, b in zip(starts, ends):
        if (a["stage"], a["started"], a["workers"]) != (b["stage"], b["started"], b["workers"]):
            note("start_and_end_line_differ", set=s, start=a, end={k: b[k] for k in ("stage", "started", "workers")})
        t0 = parse(a["started"])
        t1 = t0 + b["wall_seconds"]
        info = b["info"]
        if prev_end is not None and t0 < prev_end - 1.0:
            note("stage_started_before_the_end_of_the_stage_before_it", set=s, stage=a["stage"], started=a["started"], previous_end=ts(prev_end))
        if a["stage"] in JOB:
            bad = {k: info.get(k) for k in ("failed", "lost_and_run_again_in_pieces", "retried_errors", "linear_errors", "skipped_done") if info.get(k)}
            if bad or info.get("ended_with_jobs_in_error") or info.get("status_counts", {}).get("error") or info["ran_now"] != info["jobs"]:
                note("job_stage_not_clean", set=s, stage=a["stage"], detail=bad, mark=info.get("ended_with_jobs_in_error"))
            # the record file was last written when the stage ended
            mt = os.stat(d / REC[a["stage"]]).st_mtime
            bt = os.stat(d / REC[a["stage"]]).st_birthtime
            if not (t0 - 1 <= bt <= t1 + 2 and t0 - 1 <= mt <= t1 + 2):
                note("record_file_time_outside_its_stage", set=s, stage=a["stage"], birth=ts(bt), mtime=ts(mt), start=a["started"], end=ts(t1))
            if a["stage"] == "neighbours" and (first_nb_start is None or t0 < first_nb_start[0]):
                first_nb_start = (t0, s, bt)
        if a["stage"] == "analyse" and info != {"ran": True, "returncode": 0}:
            note("analyse_end_line", set=s, info=info)
        # the line of the coordinator's runlog and the console log of this start
        rl = [r for r in runlog if r["set"] == s and r["stage"] == a["stage"]]
        if len(rl) != 1:
            note("runlog_lines_for_a_stage", set=s, stage=a["stage"], n=len(rl))
        else:
            if abs(parse(rl[0]["start"]) - t0) > 3:
                note("runlog_start_time_differs", set=s, stage=a["stage"], runlog=rl[0]["start"], pipeline=a["started"])
            if rl[0]["exit"] != "exit=0":
                note("runlog_exit", set=s, stage=a["stage"], exit=rl[0]["exit"])
        logs = [c for c in console if c.startswith(f"{a['stage']}_{s}.")]
        cl_workers = None
        if len(logs) != 1:
            note("console_logs_for_a_stage", set=s, stage=a["stage"], n=len(logs))
        else:
            head = (ROOT / "notes/18_test_run_commands/console" / logs[0]).read_text().splitlines()[0]
            m = re.match(r"ROUND 3 TEST RUN \(frozen files checked against ROUND3_FREEZE_MANIFEST\.txt\): set (\S+), stage (\S+), "
                         r"config config_round3\.json \(([0-9a-f]{12})\), workers (\d+) -> results/110_round3_test/test_run/(\S+)$", head)
            if not m or (m.group(1), m.group(2), m.group(5)) != (s, a["stage"], s) or m.group(3) != CFG_SHA[:12]:
                note("console_opening_line", set=s, stage=a["stage"], line=head[:300])
            else:
                cl_workers = int(m.group(4))
                if cl_workers != a["workers"]:
                    note("workers_console_against_stage_starts", set=s, stage=a["stage"], console=cl_workers, stage_starts=a["workers"])
        table.append({"stage": a["stage"], "started": a["started"], "ended": ts(t1), "workers_stage_starts": a["workers"],
                      "workers_stages": b["workers"], "workers_console_opening_line": cl_workers,
                      "workers_runlog_tsv": rl[0]["workers"] if len(rl) == 1 else None, "nice": b.get("nice"),
                      "jobs": info.get("jobs"), "failed": info.get("failed"), "skipped_done": info.get("skipped_done")})
        all_stage_rows.append(dict(set=s, **table[-1]))
        prev_end = t1
    o["table"] = table
    # the three fixed files and what they were hashed from
    ft = {n: os.stat(d / n).st_mtime for n in ("predictions.csv", "selection.json", "predictions.sha256", "prep.jsonl", "labels.jsonl", "predict.jsonl")}
    o["fixed_file_mtimes_utc"] = {n: ts(t) for n, t in ft.items()}
    o["written_line_of_predictions_sha256"] = re.search(r"# written (.*)", (d / "predictions.sha256").read_text()).group(1)
    pred_fixed_latest = max(pred_fixed_latest, max(ft.values()))
    pe = parse(starts[0]["started"]) + ends[0]["wall_seconds"]
    if any(t > pe + 2 for t in ft.values()):
        note("fixed_file_written_after_stage_predict_ended", set=s, times=o["fixed_file_mtimes_utc"], predict_end=ts(pe))
    # tables after the job stages, reports after the tables
    t_tab = parse([r for r in starts if r["stage"] == "tables"][0]["started"])
    t_ana = parse([r for r in starts if r["stage"] == "analyse"][0]["started"])
    for n in ("orbit_table.csv", "share_curves.csv", "tables_meta.json"):
        mt = os.stat(d / n).st_mtime
        if not (t_tab - 1 <= mt <= t_ana + 1):
            note("table_file_time_outside_stage_tables", set=s, file=n, mtime=ts(mt))
    o["report_mtimes_utc"] = {p.name: ts(os.stat(p).st_mtime) for p in sorted((d / "analysis").iterdir())}
    ana_end = t_ana + [r for r in ends if r["stage"] == "analyse"][0]["wall_seconds"]
    for p in (d / "analysis").iterdir():
        stp = os.stat(p)
        if not (t_ana - 1 <= stp.st_birthtime <= ana_end + 2 and t_ana - 1 <= stp.st_mtime <= ana_end + 2):
            note("report_file_time_outside_stage_analyse", set=s, file=p.name, birth=ts(stp.st_birthtime), mtime=ts(stp.st_mtime))
    o["files_in_analysis_folder"] = sorted(p.name for p in (d / "analysis").iterdir())
    o["files_in_set_folder"] = sorted(p.name for p in d.iterdir())
    # orbits: the same in selection, predictions, tables and records
    sel = json.loads((d / "selection.json").read_text())
    sel_ids = [e["id"] for e in sel["entries"] if e["selected"]]
    import csv
    pred_ids = [r["orbit_id"] for r in csv.DictReader(open(d / "predictions.csv"))]
    tab_ids = [r["orbit_id"] for r in csv.DictReader(open(d / "orbit_table.csv"))]
    cur_ids = sorted({r["orbit_id"] for r in csv.DictReader(open(d / "share_curves.csv"))})
    o["orbits"] = {"selected_in_selection_json": len(sel_ids), "rows_predictions_csv": len(pred_ids), "rows_orbit_table_csv": len(tab_ids),
                   "orbits_in_share_curves_csv": len(cur_ids),
                   "predictions_csv_equals_selected_in_order": pred_ids == sel_ids, "orbit_table_equals_selected_in_order": tab_ids == sel_ids,
                   "share_curves_orbits_equal_selected": cur_ids == sorted(sel_ids)}
    if not (pred_ids == sel_ids and tab_ids == sel_ids and cur_ids == sorted(sel_ids)):
        note("orbit_lists_differ", set=s, detail=o["orbits"])
    out["sets"][s] = o

# ---- predictions of all six sets before any neighbour run
out["latest_mtime_of_a_fixed_or_stage1_file_of_any_set_utc"] = ts(pred_fixed_latest)
out["first_neighbours_start_utc"] = {"time": ts(first_nb_start[0]), "set": first_nb_start[1], "birth_of_its_neighbours_jsonl": ts(first_nb_start[2])}
out["seconds_between"] = first_nb_start[0] - pred_fixed_latest
if pred_fixed_latest >= first_nb_start[0]:
    note("a_fixed_file_is_newer_than_the_first_neighbour_start")
nb_births = {s: os.stat(TEST / s / "neighbours.jsonl").st_birthtime for s in SETS}
out["birth_of_neighbours_jsonl_utc"] = {s: ts(t) for s, t in nb_births.items()}
seals_txt = ROOT / "notes/18_test_run_commands/seals.txt"
out["seals_txt_mtime_utc"] = ts(os.stat(seals_txt).st_mtime)
out["seals_txt_birth_utc"] = ts(os.stat(seals_txt).st_birthtime)
out["seconds_from_seals_txt_to_the_first_neighbour_start"] = first_nb_start[0] - os.stat(seals_txt).st_mtime
out["logbook_mtime_utc"] = ts(os.stat(ROOT / "LOGBOOK.md").st_mtime)
out["logbook_birth_utc"] = ts(os.stat(ROOT / "LOGBOOK.md").st_birthtime)
out["done_txt_birth_utc"] = ts(os.stat(ROOT / "notes/18_test_run_commands/done.txt").st_birthtime)
out["config_sha256_first_12_in_every_console_opening_line"] = CFG_SHA[:12]
e20 = logbook_entry(20)
out["time_entry20_gives_for_itself"] = re.search(r"at the\s+time of this entry \((\d\d:\d\d GMT)\)", e20).group(1)

# ---- order of the sets and of the driver
out["order_of_first_neighbour_starts"] = [s for s, _ in sorted(nb_births.items(), key=lambda kv: kv[1])]
out["runlog_sequence"] = [f"{r['set']}:{r['stage']}" for r in runlog]

# ---- conclude: once, after the sixth report
concl = [r for r in runlog if r["stage"] == "conclude"]
concl_logs = [c for c in console if c.startswith("conclude.")]
t_concl = {n: os.stat(TEST / n).st_mtime for n in ("r3_conclusion.md", "r3_conclusion.json")}
b_concl = {n: os.stat(TEST / n).st_birthtime for n in ("r3_conclusion.md", "r3_conclusion.json")}
last_report = max(os.stat(TEST / s / "analysis" / f"r3_analysis_{s}.{e}").st_mtime for s in SETS for e in ("md", "json"))
out["conclude"] = {"runlog_lines": concl, "console_logs": concl_logs, "conclusion_mtime_utc": {n: ts(t) for n, t in t_concl.items()},
                   "conclusion_birth_utc": {n: ts(t) for n, t in b_concl.items()}, "latest_report_mtime_utc": ts(last_report),
                   "conclusion_written_after_the_sixth_report": min(t_concl.values()) >= last_report,
                   "birth_equals_mtime_within_1s (written once)": all(abs(t_concl[n] - b_concl[n]) < 1 for n in t_concl),
                   "reports_found_in_conclusion_json": json.loads((TEST / "r3_conclusion.json").read_text())["reports_found"]}
out["conclude"]["seconds_from_the_latest_report_to_the_conclusion_files"] = min(t_concl.values()) - last_report
if len(concl) != 1 or len(concl_logs) != 1 or not out["conclude"]["conclusion_written_after_the_sixth_report"]:
    note("conclude_not_once_or_not_after_the_sixth_report", detail=out["conclude"])
out["files_directly_in_test_run"] = sorted(p.name for p in TEST.iterdir())
out["DEVIATIONS_md_exists"] = (TEST / "DEVIATIONS.md").exists()

# ---- config and code of the run
out["config_used"] = {}
cfg_frozen = json.loads((ROOT / "experiments/110_round3_test/config_round3.json").read_text())
for s in SETS:
    cu = json.loads((TEST / s / "config_used.json").read_text())
    diff = sorted(k for k in set(cu) | set(cfg_frozen) if cu.get(k) != cfg_frozen.get(k))
    out["config_used"][s] = {"keys_that_differ_from_config_round3_json": diff,
                             "values_of_those_keys_in_config_used": {k: (cu.get(k) if not isinstance(cu.get(k), (dict, list)) else "...") for k in diff}}

# ---- nothing under results/ outside results/110_round3_test newer than the manifest
newer = []
for base, dirs, files in os.walk(ROOT / "results"):
    rel = os.path.relpath(base, ROOT)
    if rel == "results/110_round3_test" or rel.startswith("results/110_round3_test/"):
        dirs[:] = []
        continue
    for n in files + dirs:
        p = os.path.join(base, n)
        if os.path.relpath(p, ROOT) == "results/110_round3_test":
            # version 1 of this loop listed this directory entry itself (its time moves when the
            # folder recompute/ is made inside it); it is the allowed place and is left out here
            continue
        st = os.lstat(p)
        if st.st_mtime > man_t or st.st_birthtime > man_t:
            newer.append({"path": os.path.relpath(p, ROOT), "mtime": ts(st.st_mtime), "birth": ts(st.st_birthtime)})
out["results_outside_110_newer_than_manifest"] = newer
if newer:
    note("file_under_results_outside_110_newer_than_manifest", files=newer[:20], n=len(newer))
inside = []
for base, dirs, files in os.walk(ROOT / "results/110_round3_test"):
    rel = os.path.relpath(base, ROOT)
    if rel.startswith("results/110_round3_test/test_run") or rel.startswith("results/110_round3_test/recompute"):
        dirs[:] = []
        continue
    for n in files:
        p = os.path.join(base, n)
        if os.stat(p).st_mtime > man_t:
            inside.append({"path": os.path.relpath(p, ROOT), "mtime": ts(os.stat(p).st_mtime)})
out["results_110_outside_test_run_and_recompute_newer_than_manifest"] = inside
reg = ROOT / "results/registry.csv"
out["registry_csv_mtime_utc"] = ts(os.stat(reg).st_mtime)

# ---- files that name a test orbit id, outside results/110_round3_test
ids = {}
for s in SETS:
    sel = json.loads((TEST / s / "selection.json").read_text())
    for e in sel["entries"]:
        ids[e["id"]] = (s, bool(e["selected"]))
out["ids_searched"] = {"all_entries_of_the_six_selection_json": len(ids), "of_them_selected": sum(v[1] for v in ids.values())}
# Version 1 of this search called the system grep (`grep -rlF -f <file with the 1,223 ids>`); with
# that many patterns it had not finished after 10 minutes and I stopped it (it had written nothing).
# Version 2 does the same search here: every file under results/ (outside results/110_round3_test),
# notes/ and experiments/ (outside experiments/119_round3_recompute, where the recomputation agents
# write and which I do not read) is read as bytes; every string of the form of an id is taken out
# with one regular expression and looked up in the set of the ids. Compressed files (.npz, .gz ...)
# are searched as bytes only: an id inside a compressed stream would not be seen.
ID_RE = re.compile(rb"liliao_large:(?:nonhier135445|roadmap_case1|roadmap_case2):[0-9.]+_[0-9.]+|(?:lag111|hier114|hpro114)-T[0-9]+")
assert all(ID_RE.fullmatch(i.encode()) for i in ids), "an id of a selection file does not have the form searched for"
id_bytes = {i.encode() for i in ids}
hits, n_files, n_bytes, ids_per_file = [], 0, 0, {}
for top in ("results", "notes", "experiments"):
    for base, dirs, files in os.walk(ROOT / top):
        rel = os.path.relpath(base, ROOT)
        dirs[:] = [d_ for d_ in dirs if os.path.join(rel, d_) not in ("results/110_round3_test", "experiments/119_round3_recompute")]
        for n in files:
            fp = os.path.join(base, n)
            if os.path.islink(fp):
                continue
            with open(fp, "rb") as fh:
                data = fh.read()
            n_files += 1
            n_bytes += len(data)
            found = {m for m in ID_RE.findall(data) if m in id_bytes}
            if found:
                h = os.path.relpath(fp, ROOT)
                hits.append(h)
                ids_per_file[h] = sorted({ids[m.decode()][0] for m in found})
out["id_search"] = {"files_read": n_files, "bytes_read": n_bytes, "forms_of_the_ids": sorted({re.sub(r"[0-9]", "9", i) for i in ids}),
                    "folders_left_out": ["results/110_round3_test", "experiments/119_round3_recompute"]}
rows = []
for h in hits:
    st = os.stat(ROOT / h)
    rows.append((h, ts(st.st_mtime), st.st_mtime > man_t or st.st_birthtime > man_t))
out["files_outside_110_that_name_an_id"] = len(rows)
out["of_them_modified_after_the_freeze"] = [r_ for r_ in rows if r_[2]]
by_top = {}
for h, t, _ in rows:
    k = "/".join(h.split("/")[:2])
    by_top.setdefault(k, [0, ""])
    by_top[k][0] += 1
    by_top[k][1] = max(by_top[k][1], t)
out["files_that_name_an_id_by_folder (count, latest mtime UTC)"] = by_top
if out["of_them_modified_after_the_freeze"]:
    note("file_outside_110_names_a_test_orbit_id_and_is_newer_than_the_manifest", files=out["of_them_modified_after_the_freeze"])
# which ids occur in the files written after the freeze outside results/110 (notes/18, LOGBOOK.md), searched one by one
post = [ROOT / "LOGBOOK.md", reg] + sorted(p for p in (ROOT / "notes/18_test_run_commands").rglob("*") if p.is_file())
named, named_short = {}, {}
short = {i.split(":")[-1]: i for i in ids if i.startswith("liliao_large:")}   # e.g. 1.004_1.007
gen_re = re.compile(r"\bT[0-9]{3,4}\b")
e21_start = (ROOT / "LOGBOOK.md").read_text().index("entry 19: the last check before the freeze")
for p in post:
    txt = p.read_text(errors="replace")
    if p.name == "LOGBOOK.md":
        txt = txt[e21_start:]          # entries 19, 20, 21: what was written from the freeze on
    got = [i for i in ids if i in txt]
    if got:
        named[str(p.relative_to(ROOT))] = len(got)
    got2 = sorted({k for k in short if re.search(r"(?<![0-9.])" + re.escape(k) + r"(?![0-9])", txt)} | set(gen_re.findall(txt)))
    if got2:
        named_short[str(p.relative_to(ROOT))] = got2[:20]
out["post_freeze_files_that_name_a_short_form (mass key of a catalogue id, or T<number>; LOGBOOK.md from entry 19 on)"] = named_short
out["post_freeze_files_checked_one_by_one"] = len(post)
out["post_freeze_files_that_name_an_id"] = named
out["findings"] = findings
write_out("s4_order.json", json.dumps(out, indent=1, default=str) + "\n")
write_out("s4_stage_table.tsv", "set\tstage\tstarted\tended\tworkers_stage_starts\tworkers_stages\tworkers_console\tworkers_runlog\tnice\tjobs\tfailed\tskipped_done\n"
          + "".join("\t".join(str(r_[k]) for k in ("set", "stage", "started", "ended", "workers_stage_starts", "workers_stages",
                                                    "workers_console_opening_line", "workers_runlog_tsv", "nice", "jobs", "failed", "skipped_done")) + "\n"
                    for r_ in all_stage_rows))
write_out("s4_files_naming_ids_outside_110.tsv", "path\tmtime_utc\tnewer_than_manifest\tsets_whose_ids_it_names\n" + "".join(f"{a}\t{b}\t{c}\t{','.join(ids_per_file[a])}\n" for a, b, c in sorted(rows)))
for k, v in out.items():
    if k not in ("sets",):
        print(k, "=", json.dumps(v, default=str)[:1500])
for s in SETS:
    o = out["sets"][s]
    print(s, "orbits", o["orbits"], "| fixed", o["fixed_file_mtimes_utc"], "| sha256 line:", o["written_line_of_predictions_sha256"], "| reports", o["report_mtimes_utc"])
print("FINDINGS", len(findings))
for f in findings:
    print("  ", json.dumps(f, default=str)[:800])
