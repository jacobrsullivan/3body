"""Checks of the repaired PROTOCOL_ROUND4.md and ROUND4_FREEZE_NOTES.md against their first builds.
Opens the two documents, their first builds, and no list, label, pilot or ladder file."""
import re, sys, pathlib
ROOT = pathlib.Path("/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1")
W = pathlib.Path(__file__).resolve().parent   # the first builds of both documents are looked for in <this folder>/before/
NUM = re.compile(r"(?<![A-Za-z0-9_.])[-+]?\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?")
BANNED = [(r"\bforever\b", "forever"), (r"\bproves?\b", "proves"), (r"\bproved\b", "proved"), (r"\bproofs?\b", "proof"), (r"\bvalidat\w*", "validated"),
          (r"\bconfirm\w*", "confirmed"), (r"\bworks\b", "works"), (r"\bmostly\b", "mostly"), (r"\blargely\b", "largely"), (r"\bpartly\b", "partly"),
          (r"\bnovel\w*", "novel"), (r"\bdiscover\w*", "discover"), (r"\bbreakthrough\w*", "breakthrough"), (r"\bfirst[- ]ever\b", "first ever"), (r"\bunprecedented\b", "unprecedented")]
def body_of(doc, name):
    if name.startswith("PROTOCOL"):
        iA, iB, iC = doc.index("## Appendix A."), doc.index("## Appendix B."), doc.index("## Appendix C.")
        return doc[:iA] + doc[iB:iC]
    return doc
for name in ("PROTOCOL_ROUND4.md", "ROUND4_FREEZE_NOTES.md"):
    new, old = (ROOT / name).read_text(), (W / "before" / name).read_text()
    nb, ob = body_of(new, name), body_of(old, name)
    print("=" * 30, name, f"{len(new.split())} words ({len(old.split())} in the first build); {len(new.encode())} bytes; {new.count(chr(10))} lines")
    # 1 excluded words
    for pat, why in BANNED:
        for m in re.finditer(pat, new, re.I):
            print(f"  WORD {why!r} line {new.count(chr(10), 0, m.start()) + 1}: ...{new[max(0, m.start() - 70):m.end() + 40]!r}")
    for m in re.finditer(r"\b(un)?stable\b", new):
        if not new[max(0, m.start() - 9):m.start()].lower().endswith("linearly ") and '"stable"' not in new[m.start()-1:m.end()+1] and '"unstable"' not in new[m.start()-1:m.end()+1]:
            print(f"  BARE stable line {new.count(chr(10), 0, m.start()) + 1}: ...{new[max(0, m.start() - 60):m.end() + 30]!r}")
    # 2 'regular' without a horizon in sentences that are new
    olds = set(re.split(r"(?<=[.!?])\s+", ob))
    for sent in re.split(r"(?<=[.!?])\s+", nb):
        if sent in olds: continue
        if re.search(r"\bregular\b", sent) and not re.search(r"period|horizon|not regular|regular or|\"regular\"|'regular'|label", sent):
            print("  REGULAR without horizon (new sentence):", sent[:260])
    # 3 section references
    heads = set(re.findall(r"^#{2,3} (\d+(?:\.\d+)?)[. ]", new, re.M))
    if name.startswith("PROTOCOL"):
        for m in re.finditer(r"(?<!lock )(?<!design )(?<!text )(?<!README\.md`, )sections? (\d+(?:\.\d+)?)", nb):
            pre = nb[max(0, m.start() - 60):m.start()]
            if re.search(r"(lock|design|README\w*\.md`?,?|INTERFACE\.md`?,?|PROTOCOL_ROUND3\.md`?,?|rule text,?|notes,?|its|their|NOTES\.md`?,?|that file|of the note|README,?|of `experiments/131_round4_families/README.md`,|brief|That) $", pre): continue
            if m.group(1) not in heads:
                print(f"  SECTION {m.group(1)} named and no such heading: ...{pre[-50:]}{m.group(0)}")
    # 4 64-digit strings and 12-digit strings that are new
    for h in sorted(set(re.findall(r"\b[0-9a-f]{64}\b", new)) - set(re.findall(r"\b[0-9a-f]{64}\b", old))):
        print("  NEW 64-digit string:", h)
    for h in sorted(set(re.findall(r"`([0-9a-f]{12})`", new)) - set(re.findall(r"`([0-9a-f]{12})`", old))):
        print("  new 12-digit string:", h)
    print("  64-digit strings in all:", len(re.findall(r"\b[0-9a-f]{64}\b", new)), "distinct:", len(set(re.findall(r"\b[0-9a-f]{64}\b", new))))
    # 5 number tokens that are new
    newtok = sorted(set(NUM.findall(nb)) - set(NUM.findall(ob)))
    print(f"  number tokens not in the first build ({len(newtok)}):", " ".join(newtok))
    # 6 OPEN marks
    print("  '[OPEN' marks:", new.count("[OPEN"), "| 'OPEN' :", len(re.findall(r"\bOPEN\b", new)), "| @@ left:", new.count("@@"), "| {{ left:", new.count("{{"))
