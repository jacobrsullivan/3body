"""DEVELOPMENT PHASE trial helper: change ONE byte of a file inside a scratch mirror.

    python -B flip_byte.py <file> <mode>

mode = digit          the last decimal digit of the file is replaced by another digit
mode = orb            (prep.jsonl) one digit inside the field "orb" of the opening row of the file (status ok)
mode = outside_orb    (prep.jsonl) one digit of the opening row before its field "orb" (not part of the sealed rows)
mode = append         one space is appended to the file
Prints the byte offset and the old and new byte. Refuses a path inside the campaign folder.
"""
import pathlib
import re
import sys

p, mode = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2]
assert "/scratchpad/prefreeze-testpath/mirror" in str(p), "only files of a scratch mirror are changed"
assert not p.is_symlink()
b = bytearray(p.read_bytes())
if mode == "append":
    b += b" "
    pos, old, new = len(b) - 1, b"", b" "
else:
    if mode == "digit":
        pos = max(m.start() for m in re.finditer(rb"[0-9]", bytes(b)))
    else:
        row0 = bytes(b).split(b"\n", 1)[0]
        k = row0.index(b'"orb": {')
        if mode == "orb":
            pos = k + re.search(rb"[0-9]\.[0-9]{6}", row0[k:]).start() + 4
        else:
            pos = max(m.start() for m in re.finditer(rb"[0-9]", row0[:k]))
    old = bytes(b[pos:pos + 1])
    new = b"7" if old != b"7" else b"3"
    b[pos:pos + 1] = new
p.write_bytes(bytes(b))
print(f"changed 1 byte of {p.name} at offset {pos}: {old!r} -> {new!r}")
