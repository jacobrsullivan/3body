"""Item 1: seals and manifest checksum, every place they are printed, against LOGBOOK entries 19/20,
and my own recomputation of each seal and of the three checksums behind it.

Definitions used
  seal            SHA-256 of the bytes of the first three lines of predictions.sha256
                  (protocol 8.4 step 1: "The SHA-256 of those three lines is the seal").
  checksum 1, 2   SHA-256 of the bytes of predictions.csv and of selection.json.
  checksum 3      protocol 8.4 step 1 gives the content ("for each selected orbit, in selection
                  order, the reference state and the scales ...") but not the byte form. The byte
                  form is taken from the docstring/code of the frozen r3_lib.prep_digest (read, not
                  imported): for each selected entry of selection.json, in the order of its
                  `entries`, the line json.dumps({"id": id, "orb": orb}, sort_keys=True) + "\n",
                  where orb is the `orb` object of the prep.jsonl row of that id with status "ok",
                  without the key "cpu_per_period". Written again here with my own code.
"""
import hashlib
import json
import re

from common import HEX, ROOT, SETS, TEST, logbook_entry, read_jsonl, sha256_file, write_out

e19, e20 = logbook_entry(19), logbook_entry(20)

# ---- anchors from the logbook
m = re.search(r"SHA-256 of ROUND3_FREEZE_MANIFEST\.txt:\s*\n\s*(" + HEX + ")", e19)
log_manifest = m.group(1)
log_seal, log_pred = {}, {}
for s in SETS:
    row = re.search(r"^\| " + re.escape(s) + r" \|.*`(" + HEX + r")` \|\s*$", e20, re.M)
    log_seal[s] = row.group(1)
blk = e20[e20.index("SHA-256 of `predictions.csv`"):]
blk = blk[:blk.index("Each seal equals")]
for s, h in re.findall(r"(A|D|C2|L|H|U) `(" + HEX + ")`", blk):
    log_pred[s] = h
assert set(log_seal) == set(SETS) and set(log_pred) == set(SETS)

concl_md = (TEST / "r3_conclusion.md").read_text()
concl_js = json.loads((TEST / "r3_conclusion.json").read_text())


def pairs_after(text, lead):
    line = [l for l in text.splitlines() if l.startswith(lead)]
    assert len(line) == 1, (lead, len(line))
    return dict(re.findall(r"(A|D|C2|L|H|U): (" + HEX + ")", line[0]))


concl_md_manifest = pairs_after(concl_md, "Checksum of the freeze manifest under which each set was run")
concl_md_seal = pairs_after(concl_md, "Seal of the fixed predictions of each set")

rows, mism = [], []
detail = {}


def cmp(s, what, where, got, want):
    ok = (got == want)
    rows.append((s, what, where, got, "equal" if ok else f"DIFFERS from {want}"))
    if not ok:
        mism.append({"set": s, "what": what, "where": where, "value": got, "expected": want})


for s in SETS:
    d = TEST / s
    raw = (d / "predictions.sha256").read_bytes()
    lines = raw.split(b"\n")
    head3 = b"\n".join(lines[:3]) + b"\n"
    seal_mine = hashlib.sha256(head3).hexdigest()
    file_sums = {}
    for ln in lines[:3]:
        h, name = ln.decode().split("  ", 1)
        file_sums[name] = h
    assert list(file_sums) == ["predictions.csv", "selection.json", "prep_rows_of_selected_orbits"], file_sums
    comment_seal = re.search(r"# seal \(SHA-256 of the three lines above\): (" + HEX + ")", raw.decode()).group(1)

    # my own three checksums
    mine = {"predictions.csv": sha256_file(d / "predictions.csv"), "selection.json": sha256_file(d / "selection.json")}
    sel = json.loads((d / "selection.json").read_text())
    sel_ids = [e["id"] for e in sel["entries"] if e["selected"]]
    prep_rows = read_jsonl(d / "prep.jsonl")
    prep_ok = {}
    n_dup_ok = 0
    for r in prep_rows:
        if r.get("status") == "ok":
            if r["id"] in prep_ok:
                n_dup_ok += 1
            prep_ok[r["id"]] = r
    h = hashlib.sha256()
    missing = [i for i in sel_ids if i not in prep_ok]
    for i in sel_ids:
        if i in prep_ok:
            orb = {k: v for k, v in prep_ok[i]["orb"].items() if k != "cpu_per_period"}
            h.update((json.dumps({"id": i, "orb": orb}, sort_keys=True) + "\n").encode())
    mine["prep_rows_of_selected_orbits"] = h.hexdigest()
    # the seal from my own three checksums, built from nothing in predictions.sha256
    seal_from_mine = hashlib.sha256("".join(f"{mine[n]}  {n}\n" for n in
                                           ("predictions.csv", "selection.json", "prep_rows_of_selected_orbits")).encode()).hexdigest()

    want_seal, want_man = log_seal[s], log_manifest
    cmp(s, "seal", "my SHA-256 of the 3 head lines of predictions.sha256", seal_mine, want_seal)
    cmp(s, "seal", "my seal built from my own three checksums", seal_from_mine, want_seal)
    cmp(s, "seal", "comment line of predictions.sha256", comment_seal, want_seal)
    for n in mine:
        cmp(s, f"checksum {n}", "mine against line of predictions.sha256", mine[n], file_sums[n])
    cmp(s, "checksum predictions.csv", "mine against LOGBOOK entry 20", mine["predictions.csv"], log_pred[s])

    rep_md = (d / "analysis" / f"r3_analysis_{s}.md").read_text()
    rep_js = json.loads((d / "analysis" / f"r3_analysis_{s}.json").read_text())
    fx = [l for l in rep_md.splitlines() if l.startswith("Fixed predictions, verified before this analysis")]
    assert len(fx) == 1
    mm = re.search(r"SHA-256 of `predictions.csv` `(" + HEX + r")`; of `selection.json` `(" + HEX + r")`; of the preparation rows of the "
                   r"selected orbits `(" + HEX + r")`; seal `(" + HEX + r")`", fx[0])
    man_md = re.search(r"SHA-256 of the freeze manifest: `(" + HEX + ")`", fx[0]).group(1)
    cmp(s, "seal", "report .md", mm.group(4), want_seal)
    cmp(s, "checksum predictions.csv", "report .md", mm.group(1), mine["predictions.csv"])
    cmp(s, "checksum selection.json", "report .md", mm.group(2), mine["selection.json"])
    cmp(s, "checksum prep_rows_of_selected_orbits", "report .md", mm.group(3), mine["prep_rows_of_selected_orbits"])
    cmp(s, "manifest", "report .md", man_md, want_man)
    # every 64-hex string of the .md report must be one I can name
    known = {want_seal, want_man, *mine.values(), sha256_file(d / "orbit_table.csv"), sha256_file(d / "share_curves.csv"),
             sha256_file(ROOT / "experiments/110_round3_test/r3_analyse.py"),
             sha256_file(ROOT / "experiments/110_round3_test/config_round3.json")}
    unknown_md = sorted(set(re.findall(HEX, rep_md)) - known)
    inp = rep_js["inputs"]
    cmp(s, "seal", "report .json inputs.seal", inp["seal"], want_seal)
    cmp(s, "checksum predictions.csv", "report .json inputs", inp["predictions_sha256"], mine["predictions.csv"])
    cmp(s, "checksum selection.json", "report .json inputs", inp["selection_sha256"], mine["selection.json"])
    cmp(s, "checksum prep_rows_of_selected_orbits", "report .json inputs", inp["prep_rows_of_selected_orbits_sha256"],
        mine["prep_rows_of_selected_orbits"])
    cmp(s, "manifest", "report .json inputs.freeze.manifest_sha256", inp["freeze"]["manifest_sha256"], want_man)
    cmp(s, "orbit_table.csv", "report .json inputs.orbit_table_sha256", inp["orbit_table_sha256"], sha256_file(d / "orbit_table.csv"))
    cmp(s, "share_curves.csv", "report .json inputs.share_curves_sha256", inp["share_curves_sha256"], sha256_file(d / "share_curves.csv"))
    cmp(s, "config", "report .json inputs.config_sha256", inp["config_sha256"],
        sha256_file(ROOT / "experiments/110_round3_test/config_round3.json"))
    cmp(s, "analysis script", "report .json script_sha256", rep_js["script_sha256"],
        sha256_file(ROOT / "experiments/110_round3_test/r3_analyse.py"))

    tm = json.loads((d / "tables_meta.json").read_text())
    fp = tm["fixed_predictions"]
    cmp(s, "seal", "tables_meta.json", fp["seal"], want_seal)
    cmp(s, "checksum predictions.csv", "tables_meta.json", fp["predictions_sha256"], mine["predictions.csv"])
    cmp(s, "checksum selection.json", "tables_meta.json", fp["selection_sha256"], mine["selection.json"])
    cmp(s, "checksum prep_rows_of_selected_orbits", "tables_meta.json", fp["prep_rows_of_selected_orbits_sha256"],
        mine["prep_rows_of_selected_orbits"])
    cmp(s, "manifest", "tables_meta.json freeze.manifest_sha256", tm["freeze"]["manifest_sha256"], want_man)
    cmp(s, "orbit_table.csv", "tables_meta.json sha256", tm["sha256"]["orbit_table.csv"], sha256_file(d / "orbit_table.csv"))
    cmp(s, "share_curves.csv", "tables_meta.json sha256", tm["sha256"]["share_curves.csv"], sha256_file(d / "share_curves.csv"))

    n_man_in_stages = 0
    for r in read_jsonl(d / "stages.jsonl"):
        info, st = r["info"], r["stage"]
        txt = json.dumps(r)
        n_man_in_stages += txt.count(want_man)
        if st == "predict":
            cmp(s, "seal", "stages.jsonl predict", info["seal"], want_seal)
            cmp(s, "checksum predictions.csv", "stages.jsonl predict", info["predictions_sha256"], mine["predictions.csv"])
            cmp(s, "checksum selection.json", "stages.jsonl predict", info["selection_sha256"], mine["selection.json"])
            cmp(s, "checksum prep_rows_of_selected_orbits", "stages.jsonl predict", info["prep_rows_of_selected_orbits_sha256"],
                mine["prep_rows_of_selected_orbits"])
        elif st in ("neighbours", "second", "recheck"):
            cmp(s, "seal", f"stages.jsonl {st} (seal_checked_before_the_runs)", info["seal_checked_before_the_runs"], want_seal)
            cmp(s, "checksum predictions.csv", f"stages.jsonl {st}", info["predictions_sha256_checked_before_the_runs"],
                mine["predictions.csv"])
        elif st == "tables":
            cmp(s, "seal", "stages.jsonl tables", info["seal"], want_seal)
            cmp(s, "checksum predictions.csv", "stages.jsonl tables", info["predictions_sha256"], mine["predictions.csv"])
            cmp(s, "orbit_table.csv", "stages.jsonl tables", info["orbit_table_sha256"], sha256_file(d / "orbit_table.csv"))
        # any other 64-hex value in the line must be a known one
        for hx in set(re.findall(HEX, txt)) - known:
            mism.append({"set": s, "what": "unknown checksum", "where": f"stages.jsonl {st}", "value": hx, "expected": "a known value"})

    cmp(s, "seal", "r3_conclusion.md", concl_md_seal[s], want_seal)
    cmp(s, "manifest", "r3_conclusion.md", concl_md_manifest[s], want_man)
    cmp(s, "seal", "r3_conclusion.json seal_by_set", concl_js["seal_by_set"][s], want_seal)
    cmp(s, "manifest", "r3_conclusion.json manifest_sha256_by_set", concl_js["manifest_sha256_by_set"][s], want_man)

    seals_txt = dict(l.split() for l in (ROOT / "notes/18_test_run_commands/seals.txt").read_text().splitlines() if l.strip())
    cmp(s, "seal", "notes/18_test_run_commands/seals.txt (what the driver passed as --seal)", seals_txt[s], want_seal)

    detail[s] = {"seal_logbook_entry20": want_seal, "seal_recomputed_from_head3": seal_mine, "seal_from_my_three_checksums": seal_from_mine,
                 "three_checksums_in_file": file_sums, "three_checksums_mine": mine, "predictions_csv_logbook_entry20": log_pred[s],
                 "selected_orbits": len(sel_ids), "prep_rows_total": len(prep_rows), "prep_rows_status_ok": len(prep_ok),
                 "prep_ids_with_two_ok_rows": n_dup_ok, "selected_without_ok_prep_row": missing,
                 "bytes_of_predictions_sha256": len(raw), "lines_of_predictions_sha256": raw.decode().count("\n"),
                 "manifest_mentions_in_stages_jsonl": n_man_in_stages, "hex_strings_in_report_md_not_identified": unknown_md}

cmp("all", "manifest", "my SHA-256 of ROUND3_FREEZE_MANIFEST.txt against LOGBOOK entry 19",
    sha256_file(ROOT / "ROUND3_FREEZE_MANIFEST.txt"), log_manifest)
cmp("all", "analysis script", "r3_conclusion.json script_sha256", concl_js["script_sha256"],
    sha256_file(ROOT / "experiments/110_round3_test/r3_analyse.py"))

out = {"logbook_manifest_sha256_entry19": log_manifest, "sets": detail, "comparisons": len(rows), "mismatches": mism}
write_out("s1_seals.json", json.dumps(out, indent=1) + "\n")
txt = ["set\twhat\twhere\tvalue\tresult"] + ["\t".join(r) for r in rows]
write_out("s1_seals_comparisons.tsv", "\n".join(txt) + "\n")
print(f"comparisons made: {len(rows)}; mismatches: {len(mism)}")
for s in SETS:
    x = detail[s]
    print(s, "seal", x["seal_recomputed_from_head3"], "= logbook" if x["seal_recomputed_from_head3"] == x["seal_logbook_entry20"] else "DIFFERS",
          "| mine3->seal", "equal" if x["seal_from_my_three_checksums"] == x["seal_logbook_entry20"] else "DIFFERS",
          "| selected", x["selected_orbits"], "prep rows", x["prep_rows_total"], "ok", x["prep_rows_status_ok"], "dup ok", x["prep_ids_with_two_ok_rows"],
          "| stages.jsonl manifest mentions", x["manifest_mentions_in_stages_jsonl"], "| unidentified hex in .md", len(x["hex_strings_in_report_md_not_identified"]))
    for n in x["three_checksums_mine"]:
        print("   ", n, x["three_checksums_mine"][n], "equal" if x["three_checksums_mine"][n] == x["three_checksums_in_file"][n] else "DIFFERS")
for m_ in mism:
    print("MISMATCH", m_)
