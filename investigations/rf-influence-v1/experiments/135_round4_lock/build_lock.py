"""Round 4, experiment 135: builds PREPILOT_LOCK_ROUND4.md and PREPILOT_LOCK_ROUND4.sha256 from
lock_template.md (agent `lock-rebuild`, 27 December 2026; from build_lock.py of the first lock).

Tokens of the template:
  @@EMBED:start|end@@  the passage of notes/19_round4_design.md between the line that begins with
                       `start` and the line that begins with `end`, word for word, headings one
                       level deeper
  @@SHA:path@@         the SHA-256 of a covered file, as it is when the lock is built
  @@NFILES@@           the number of files covered
  @@TABLE@@            the table of covered files (covered.py)
Reads files and writes the two lock files; computes nothing on an orbit.

Run from the campaign folder:  .env/bin/python -B experiments/135_round4_lock/build_lock.py [--dry]
"""
import hashlib, re, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import covered as C
ROOT = C.ROOT
T = (HERE / "lock_template.md").read_text()
design = (ROOT / "notes/19_round4_design.md").read_text().split("\n")

def embed(m):
    start, end = m.group(1).split("|")
    i = [k for k, l in enumerate(design) if l.startswith(start)]
    j = [k for k, l in enumerate(design) if l.startswith(end)]
    assert len(i) == 1 and len(j) == 1 and i[0] < j[0], (start, end, i, j)
    out = []
    for l in design[i[0] + 1:j[0]]:
        if l.startswith("#"):
            l = "#" + l
            if l.startswith("###### "): raise SystemExit("heading too deep")
        out.append(l)
    while out and not out[0].strip(): out.pop(0)
    while out and not out[-1].strip(): out.pop()
    return "\n".join(out)

T = re.sub(r"@@EMBED:(.+?)@@", embed, T)
files = C.all_files()
missing = [f for f in files if not (ROOT / f).is_file()]
if missing: raise SystemExit("covered files that do not exist: %s" % missing)
shas = {f: C.sha(f) for f in files}
def sha_tok(m):
    f = m.group(1)
    assert f in shas, f
    return shas[f]
T = re.sub(r"@@SHA:(.+?)@@", sha_tok, T)
T = T.replace("@@NFILES@@", str(len(files)))
rows = ["%d files. The same list, in the format of `shasum`, is `PREPILOT_LOCK_ROUND4.sha256`; from the campaign folder, `shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256` verifies it." % len(files), ""]
for name, fs in C.GROUPS:
    rows += ["**%s** (%d)" % (name, len(fs)), "", "| SHA-256 | File |", "|---|---|"]
    rows += ["| `%s` | `%s` |" % (shas[f], f) for f in fs]
    rows.append("")
T = T.replace("@@TABLE@@", "\n".join(rows).rstrip() + "\n")
assert "@@" not in T, [l[:80] for l in T.split("\n") if "@@" in l]
lst = "".join("%s  %s\n" % (shas[f], f) for f in files)
if "--dry" in sys.argv:
    print("dry run, nothing written")
else:
    (ROOT / "PREPILOT_LOCK_ROUND4.md").write_text(T)
    (ROOT / "PREPILOT_LOCK_ROUND4.sha256").write_text(lst)
print("files covered:", len(files), "| words:", len(T.split()), "| lines:", T.count("\n"))
print("SHA-256 of PREPILOT_LOCK_ROUND4.md:    ", hashlib.sha256(T.encode()).hexdigest())
print("SHA-256 of PREPILOT_LOCK_ROUND4.sha256:", hashlib.sha256(lst.encode()).hexdigest())
print("SHA-256 of notes/19_round4_design.md:  ", shas["notes/19_round4_design.md"])
