#!/usr/bin/env python
"""v_check, part 1: was the record of the test left untouched, and does any file outside
results/110_round3_test name a test orbit?

Reads only.  Writes one JSON file into --out.  Imports no module of the campaign.
  .env/bin/python -B v1_rules.py --root ROOT --out results/110_round3_test/recompute/v_check
Nothing under data/ and nothing under .env/ is opened.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time

SETS = ["A", "D", "C2", "L", "H", "U"]
STAGE_LINES = {"A": 5, "D": 6, "C2": 5, "L": 5, "H": 5, "U": 6}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def entry21(root):
    text = open(os.path.join(root, "LOGBOOK.md"), encoding="utf-8").read()
    i = text.index("entry 21:")
    j = text.find("\n## ", i)
    return text[i:] if j < 0 else text[i:j]


def expected_from_logbook(e21):
    """file (relative to test_run) -> SHA-256, parsed from the tables and lines of entry 21."""
    exp = {}
    for line in e21.splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) >= 10 and cells[1] in SETS and cells[2] in ("neighbours", "second", "recheck"):
            m = re.search(r"`([a-z_]+\.jsonl)` `([0-9a-f]{64})`", cells[9])
            exp["%s/%s" % (cells[1], m.group(1))] = m.group(2)
        elif len(cells) >= 6 and cells[1] in SETS and re.fullmatch(r"`[0-9a-f]{64}`", cells[3] or ""):
            exp["%s/orbit_table.csv" % cells[1]] = cells[3].strip("`")
    flat = " ".join(e21.split())
    m = re.search(r"SHA-256 of `r3_conclusion.md` `([0-9a-f]{64})`, of `r3_conclusion.json` `([0-9a-f]{64})`", flat)
    exp["r3_conclusion.md"], exp["r3_conclusion.json"] = m.group(1), m.group(2)
    for s in SETS:
        m = re.search(r"(?:^|[ ;])%s `([0-9a-f]{64})`, `([0-9a-f]{64})`[;.]" % re.escape(s), flat)
        exp["%s/analysis/r3_analysis_%s.md" % (s, s)] = m.group(1)
        exp["%s/analysis/r3_analysis_%s.json" % (s, s)] = m.group(2)
    return exp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit("RFI_UNSEAL_LOCKBOX is set; refusing")
    root = os.path.abspath(a.root)
    T = os.path.join(root, "results", "110_round3_test", "test_run")
    res = {}

    # ---- 1. checksums of the record against LOGBOOK entry 21 ----
    exp = expected_from_logbook(entry21(root))
    rows = []
    for rel, want in sorted(exp.items()):
        got = sha(os.path.join(T, rel))
        rows.append({"file": rel, "logbook": want, "now": got, "equal": got == want})
    res["checksums_against_entry_21"] = {"files": len(rows), "differ": sum(1 for r in rows if not r["equal"]),
                                         "rows": rows}

    # ---- 2. lines of the stage logs ----
    st = {}
    for s in SETS:
        st[s] = {}
        for fn in ("stage_starts.jsonl", "stages.jsonl"):
            n = sum(1 for line in open(os.path.join(T, s, fn)) if line.strip())
            st[s][fn] = n
        st[s]["expected"] = STAGE_LINES[s]
        st[s]["ok"] = st[s]["stage_starts.jsonl"] == st[s]["stages.jsonl"] == STAGE_LINES[s]
    res["stage_log_lines"] = st

    # ---- 3. three checksums and the seal of each set against predictions.sha256, seals against entry 20 ----
    text = open(os.path.join(root, "LOGBOOK.md"), encoding="utf-8").read()
    i20 = text.index("entry 20:")
    e20 = text[i20:text.index("\n## ", i20)]
    seals = {}
    for s in SETS:
        p = os.path.join(T, s, "predictions.sha256")
        head = open(p, "rb").read().split(b"\n")[:3]
        seal = hashlib.sha256(b"\n".join(head) + b"\n").hexdigest()
        seals[s] = {"seal_from_three_head_lines": seal, "seal_found_in_entry_20": seal in e20,
                    "predictions_csv_equals_line_1": sha(os.path.join(T, s, "predictions.csv")) in head[0].decode(),
                    "selection_json_equals_line_2": sha(os.path.join(T, s, "selection.json")) in head[1].decode()}
    res["seals"] = seals

    # ---- 4. files outside results/110_round3_test that name a test orbit ----
    ids = {}
    for s in SETS:
        sel = json.load(open(os.path.join(T, s, "selection.json")))
        for e in sel["entries"]:
            ids[e["id"].encode()] = s
    res["ids_searched"] = len(ids)
    # every id starts with one of a few stems; find the stems, then test membership of what follows
    stems = sorted({re.match(rb"^(.*?)(?=[0-9.]+_[0-9.]+$|T[0-9]+$)", i).group(1) for i in ids})
    res["id_stems"] = [x.decode() for x in stems]
    pat = re.compile(b"(?:" + b"|".join(re.escape(x) for x in stems) + b")(?:[0-9.]+_[0-9.]+|T[0-9]+)")
    manifest_time = os.stat(os.path.join(root, "ROUND3_FREEZE_MANIFEST.txt")).st_mtime
    skip_dirs = {os.path.join(root, ".env"), os.path.join(root, "data"),
                 os.path.join(root, "results", "110_round3_test")}
    hits, n_files, n_bytes = [], 0, 0
    late_files = []
    tails = {i.split(b":")[-1] for i in ids if b":" in i}
    t0 = time.time()
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if os.path.join(dp, d) not in skip_dirs]
        for f in fn:
            p = os.path.join(dp, f)
            if os.path.islink(p) or not os.path.isfile(p):
                continue
            try:
                b = open(p, "rb").read()
            except OSError as ex:
                hits.append({"file": os.path.relpath(p, root), "error": str(ex)})
                continue
            n_files += 1
            n_bytes += len(b)
            found = {}
            for m in pat.finditer(b):
                g = m.group(0)
                # an id followed by more digits is another id (T004 inside T0044): keep exact ids only
                if g in ids:
                    found[g] = found.get(g, 0) + 1
            stt = os.stat(p)
            late = bool(stt.st_mtime > manifest_time or getattr(stt, "st_birthtime", 0) > manifest_time)
            if late:
                # looser search in files written after the freeze: the mass pair of a catalogue id alone
                loose = {g for g in re.findall(rb"(?<![0-9.])[0-9]+\.[0-9]+_[0-9]+\.[0-9]+(?![0-9])", b) if g in tails}
                late_files.append({"file": os.path.relpath(p, root), "bytes": len(b), "full_ids": len(found),
                                   "mass_pairs_of_catalogue_test_orbits": len(loose)})
            if found:
                hits.append({"file": os.path.relpath(p, root), "distinct_ids": len(found),
                             "sets": sorted({ids[g] for g in found}),
                             "mtime": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(stt.st_mtime)),
                             "birthtime": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(getattr(stt, "st_birthtime", stt.st_mtime))),
                             "after_the_freeze": bool(stt.st_mtime > manifest_time or getattr(stt, "st_birthtime", 0) > manifest_time),
                             "example": sorted(found)[0].decode()})
    res["id_search"] = {"files_read": n_files, "bytes_read": n_bytes, "seconds": round(time.time() - t0, 1),
                        "trees": "campaign folder without .env/, data/ and results/110_round3_test/",
                        "files_that_name_a_test_orbit": len(hits),
                        "of_these_written_or_created_after_the_freeze": sum(1 for h in hits if h.get("after_the_freeze")),
                        "hits": sorted(hits, key=lambda h: h["file"]),
                        "files_written_or_created_after_the_freeze": sorted(late_files, key=lambda h: h["file"])}
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "v1_rules.json"), "w") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    print("checksums against entry 21:", res["checksums_against_entry_21"]["files"], "files,",
          res["checksums_against_entry_21"]["differ"], "differ")
    print("stage logs:", {s: (st[s]["stage_starts.jsonl"], st[s]["stages.jsonl"], st[s]["ok"]) for s in SETS})
    print("seals:", {s: all(v for k, v in seals[s].items() if k != "seal_from_three_head_lines") for s in SETS})
    print("id search:", n_files, "files,", n_bytes, "bytes;", len(hits), "name a test orbit;",
          res["id_search"]["of_these_written_or_created_after_the_freeze"], "of them after the freeze")
    for h in hits:
        if h.get("after_the_freeze") or h.get("error"):
            print("   AFTER THE FREEZE:", h)
    print("files written or created after the freeze in the trees searched:", len(late_files),
          "; with a full id:", sum(1 for h in late_files if h["full_ids"]),
          "; with a mass pair of a catalogue test orbit:", sum(1 for h in late_files if h["mass_pairs_of_catalogue_test_orbits"]))
    for h in late_files:
        if h["full_ids"] or h["mass_pairs_of_catalogue_test_orbits"]:
            print("   ", h)


if __name__ == "__main__":
    main()
