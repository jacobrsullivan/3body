"""Item 2: the freeze manifest. Own SHA-256 of each of the listed files (hashlib, not shasum),
modification times of the listed files against the manifest, time of the manifest against the
time written in LOGBOOK entry 19. Read-only."""
import datetime
import json
import os
import re

from common import HEX, ROOT, logbook_entry, sha256_file, write_out

man = ROOT / "ROUND3_FREEZE_MANIFEST.txt"
lines = man.read_text().split("\n")
assert lines[-1] == ""
lines = lines[:-1]
st = os.stat(man)
utc = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
rows, bad, newer, newer_c = [], [], [], []
paths = []
for ln in lines:
    m = re.fullmatch("(" + HEX + ")  (.+)", ln)
    if not m:
        bad.append({"line": ln, "why": "not of the form <sha256><two spaces><path>"})
        continue
    h, p = m.groups()
    paths.append(p)
    f = ROOT / p
    if not f.exists():
        bad.append({"path": p, "why": "missing"})
        continue
    got = sha256_file(f)
    s = os.stat(f)
    if got != h:
        bad.append({"path": p, "why": "checksum differs", "listed": h, "now": got})
    if s.st_mtime > st.st_mtime:
        newer.append({"path": p, "mtime_utc": utc(s.st_mtime)})
    if s.st_ctime > st.st_mtime:
        newer_c.append({"path": p, "ctime_utc": utc(s.st_ctime)})
    rows.append((p, h, got == h, utc(s.st_mtime), s.st_mtime))
e19 = logbook_entry(19)
t_log = re.search(r"\*\*THE FREEZE\. (\d{4}-\d\d-\d\d), (\d\d:\d\d:\d\d) GMT\.\*\*", e19)
latest = max(rows, key=lambda r: r[4])
ff = [l.strip() for l in (ROOT / "experiments/110_round3_test/FREEZE_FILES.txt").read_text().splitlines()
      if l.strip() and not l.startswith("#")]
out = {"manifest_sha256": sha256_file(man), "lines": len(lines), "files_equal_to_their_line": sum(r[2] for r in rows),
       "problems": bad, "paths_listed_twice": len(paths) - len(set(paths)),
       "paths_equal_FREEZE_FILES_txt_in_order": paths == ff,
       "manifest_mtime_utc": utc(st.st_mtime), "manifest_birthtime_utc": utc(st.st_birthtime), "manifest_ctime_utc": utc(st.st_ctime),
       "manifest_mode": oct(st.st_mode & 0o777),
       "freeze_time_in_logbook_entry19": f"{t_log.group(1)} {t_log.group(2)} GMT",
       "manifest_mtime_equals_logbook_time": utc(st.st_mtime) == f"{t_log.group(1)} {t_log.group(2)}",
       "listed_files_with_mtime_after_manifest": newer,
       "listed_files_with_inode_change_time_after_manifest (permission or rename changes also move it; content is covered by the checksum)": newer_c,
       "latest_mtime_among_listed_files": {"path": latest[0], "mtime_utc": latest[3], "seconds_before_manifest": st.st_mtime - latest[4]}}
write_out("s2_manifest.json", json.dumps(out, indent=1) + "\n")
write_out("s2_manifest_files.tsv", "path\tsha256_listed\tequal\tmtime_utc\n" + "".join(f"{p}\t{h}\t{ok}\t{t}\n" for p, h, ok, t, _ in rows))
print(json.dumps(out, indent=1))
