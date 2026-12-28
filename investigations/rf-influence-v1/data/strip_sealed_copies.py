#!/usr/bin/env python
"""Seal stored files that hold stability data of lock-box subsets, and leave stripped copies.

Background: notes/11_completeness_review.md, finding 2a and finding 4. A "lock-box subset" is a
catalogue subset whose tier in ``rfi.catalog.TIERS`` (src/rfi/catalog.py) is ``"lockbox"``: its
stability data (the source's linearly stable / linearly unstable flag, multipliers, stability
indices, and any count built from them) may not be read before the opening of that subset
(PROTOCOL.md section 4). Data-acquisition scripts written before the tiers were fixed stored
such data in plain files beside themselves. The list of files is ``FILES`` below; the rule and
the full table are in data/SEALED_FILES.md.

For every file of ``FILES`` this script

1. moves the original, byte for byte, to ``data/<source>/sealed/<name>`` (only if it is not
   there yet; SHA-256 is taken before and after the move and must agree), and
2. writes in the old place a copy from which every record and every summary that belongs to a
   lock-box subset is removed.

It also writes data/liliao_large/duplicate_groups_ids.json, a copy of
data/liliao_large/sealed/duplicate_check.json that keeps only the key ``ids`` of each group
(the only key that experiments/012_canonical/03_validate_rules.py reads).

Which subsets are lock-box is read from ``rfi.catalog.TIERS``; nothing is guessed here. The
family ``liliao_large/nonhier135445`` was opened on 25 December 2026 (opening 1, LOGBOOK.md)
but is still listed as ``"lockbox"`` in ``TIERS`` (the file is frozen), so its records are
removed from the stripped copies as well. Its flags lie, by design, in
results/080_lockbox/liliao_large__nonhier135445/.

What is removed (the three rules):

K  key rule     a dictionary entry whose KEY contains the name of a lock-box subset (or the
                name of a raw folder that serves only lock-box subsets, ``RAW_ALIASES``);
V  value rule   a dictionary that holds, directly or inside lists, a STRING VALUE that contains
                the name of a lock-box subset (a record id such as ``<source>-<subset>-0001``
                or ``<source>:<subset>:...``, a field ``"subset": "<subset>"``, a list of
                subset names). The whole dictionary is removed from its parent, so no part of
                a record that names a lock-box subset is left (a pair of records of which one
                is removed would give away the other one's flag);
P  pooled rule  the entries of ``POOLED``: summaries computed from the stability fields of all
                subsets together, lock-box subsets included, which cannot be separated.

A line of a JSON-lines file is dropped whole when any rule applies inside it. Lists from which
items were removed are no longer complete: a stripped copy says nothing about lock-box subsets,
neither that an item exists nor that it does not.

The script handles the values without showing them. It prints file names, hashes, file sizes
in bytes, numbers of lines of the JSON-lines file, and the number of lock-box subset names left
in each stripped copy (which must be 0). It never prints a value, and it prints no count of
removed entries per rule or per key, because such a count can itself be a stability count. Do
not add such output. It never sets or reads ``RFI_UNSEAL_LOCKBOX``, and it loads no catalogue.

It can be run again at any time. A second run reads the sealed originals and writes the same
stripped copies (the copies carry no time stamp). If a file of ``FILES`` appears again beside
its script (because a script was run again), the script does not overwrite the sealed original:
it stops for that file and says what to do.

Usage (from anywhere):
    .env/bin/python data/strip_sealed_copies.py            # move, strip, check
    .env/bin/python data/strip_sealed_copies.py --check    # change nothing; check the present state
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))          # .../data
ROOT = os.path.dirname(HERE)                                # the campaign folder
sys.path.insert(0, os.path.join(ROOT, "src"))
from rfi import catalog  # noqa: E402   (only TIERS is used; no catalogue is loaded)

# (source, file name, kind). The first six are the files of finding 2a. The seventh was found
# while this script was written: data/liliao_planar/validate.py stores, per sampled record, the
# spectral radius of a monodromy matrix (key "monodromy_spectral_radius_double_unvetted"), also
# for the 40 sampled records of the lock-box subset of that source.
FILES = [
    ("liliao_large", "validation.json", "json"),
    ("liliao_large", "validation_full.json", "json"),
    ("liliao_large", "extra_checks.json", "json"),
    ("hristov", "validation.json", "json"),
    ("hristov", "validation_checkpoint.jsonl", "jsonl"),
    ("hristov", "crosscheck.json", "json"),
    ("liliao_planar", "validation.json", "json"),
]

# Raw folders that serve only lock-box subsets; keys that carry such a name are removed too.
# "3bodyfree" is the folder data/raw/hristov/3bodyfree, from which data/hristov/loader.py builds
# the lock-box subsets of the source "hristov" and nothing else (function _load_free24582).
RAW_ALIASES = {"hristov": ["3bodyfree"]}

# Pooled summaries (rule P): key paths below the root of the file.
POOLED = {
    # data/hristov/crosscheck.py, check_overlap(): number of distinct orbits that carry a
    # "linearly stable" flag in any subset, the lock-box subset included.
    ("hristov", "crosscheck.json"): [("overlap", "orbits_flagged_stable_somewhere")],
}

MARKER_KEY = "_stripped_copy"
SEALED_README = (
    "This folder holds files that contain stability data of lock-box subsets (flags, multipliers,\n"
    "stability indices, or counts built from them). Do not read them before an authorised opening\n"
    "of the subset concerned (PROTOCOL.md section 4). The list of files, the script that wrote\n"
    "each one and the rule are in data/SEALED_FILES.md. The files were moved here by\n"
    "data/strip_sealed_copies.py; SHA256SUMS.txt holds their SHA-256 (check with\n"
    "`shasum -a 256 -c SHA256SUMS.txt` inside this folder; that reads the files but shows nothing).\n"
)


def lockbox_names():
    """{source: [subset, ...]} for every subset whose tier is "lockbox", from rfi.catalog.TIERS."""
    out = {}
    for (source, subset), tier in catalog.TIERS.items():
        if tier == "lockbox":
            out.setdefault(source, []).append(subset)
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


class Stripper:
    """Applies rules K, V and P to one parsed JSON value and counts what it removes."""

    def __init__(self, names, pooled=()):
        self.names = list(names)
        self.pooled = {tuple(p) for p in pooled}
        self.n_key = self.n_value = self.n_pooled = 0

    def hit(self, s):
        return any(n in s for n in self.names)

    def _strings_through_lists(self, v):
        """True if v is a matching string, or a list that holds one at any depth of lists."""
        if isinstance(v, str):
            return self.hit(v)
        if isinstance(v, list):
            return any(self._strings_through_lists(x) for x in v)
        return False

    def strip(self, o, path=()):
        """Returns (stripped value, drop) where drop=True means: remove o from its parent."""
        if isinstance(o, dict):
            if any(self._strings_through_lists(v) for v in o.values()):
                return None, True                                     # rule V
            new = {}
            for k, v in o.items():
                p = path + (str(k),)
                if p in self.pooled:
                    self.n_pooled += 1                                # rule P
                    continue
                if self.hit(str(k)):
                    self.n_key += 1                                   # rule K
                    continue
                w, drop = self.strip(v, p)
                if drop:
                    if not path:
                        # a direct child of the root (a block of metadata) would vanish whole
                        raise SystemExit(f"top-level entry '{k}' holds a string that names a lock-box "
                                         "subset; add an explicit rule to this script")
                    self.n_value += 1
                    continue
                new[k] = w
            return new, False
        if isinstance(o, list):
            new = []
            for x in o:
                w, drop = self.strip(x, path + ("[]",))
                if drop:
                    self.n_value += 1
                    continue
                new.append(w)
            return new, False
        return o, False

    @property
    def n_removed(self):
        return self.n_key + self.n_value + self.n_pooled


def stripped_bytes(source, name, kind, sealed_path, all_names):
    """Bytes of the stripped copy of one sealed original, and the counts of removals."""
    names = all_names + RAW_ALIASES.get(source, [])
    pooled = POOLED.get((source, name), [])
    rel_sealed = os.path.relpath(sealed_path, ROOT)
    if kind == "jsonl":
        kept, n_lines, n_dropped = [], 0, 0
        with open(sealed_path, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                n_lines += 1
                json.loads(line)                       # every line must parse; the value is not used
                if any(n in line for n in names):      # rules K and V: the whole line goes
                    n_dropped += 1
                else:
                    kept.append(line if line.endswith("\n") else line + "\n")   # kept lines: unchanged bytes
        return "".join(kept).encode("utf-8"), {"lines": n_lines, "lines_dropped": n_dropped,
                                               "lines_kept": len(kept)}
    with open(sealed_path, encoding="utf-8") as fh:
        obj = json.load(fh)
    st = Stripper(names, pooled)
    new, drop = st.strip(obj)
    if drop or not isinstance(new, dict):
        raise SystemExit(f"{rel_sealed}: a string at the top level names a lock-box subset; "
                         "add an explicit rule to this script (nothing was written for this file)")
    marker = {
        "what": "Stripped copy. Every record and every summary that belongs to a lock-box subset "
                "(tier 'lockbox' in rfi.catalog.TIERS, src/rfi/catalog.py) was removed, together "
                "with pooled summaries built from the stability fields of all subsets. Lists from "
                "which items were removed are no longer complete: this copy says nothing about "
                "lock-box subsets.",
        "sealed_original": rel_sealed,
        "sealed_original_sha256": sha256(sealed_path),
        "written_by": "data/strip_sealed_copies.py",
        "rule": "Do not open the sealed original before the opening of the subset concerned; "
                "see data/SEALED_FILES.md and PROTOCOL.md section 4.",
    }
    out = {MARKER_KEY: marker}
    out.update(new)
    text = json.dumps(out, indent=1) + "\n"
    # No count of removals is returned or printed: a count per rule can equal a stability count
    # (for example the number of list items that name a lock-box subset in a list of records
    # with conflicting flags).
    return text.encode("utf-8"), {"bytes_sealed_original": os.path.getsize(sealed_path),
                                  "bytes_stripped_copy": len(text.encode("utf-8"))}


def count_names(data, names):
    """Total number of occurrences of the given names in a byte string (a count, no content)."""
    return sum(data.count(n.encode("utf-8")) for n in names)


def is_stripped_copy(path, kind, data, names):
    """Is the file at `path` a copy that this script wrote (or would write)?"""
    if count_names(data, names):
        return False
    if kind == "jsonl":
        return True
    try:
        return MARKER_KEY in json.loads(data.decode("utf-8"))
    except ValueError:
        return False


def write_atomically(path, data):
    tmp = path + ".tmp_strip"
    with open(tmp, "wb") as fh:
        fh.write(data)
    os.replace(tmp, path)


def write_duplicate_group_ids(check_only):
    """data/liliao_large/duplicate_groups_ids.json: the key "ids" of each group, nothing else."""
    sealed = os.path.join(HERE, "liliao_large", "sealed", "duplicate_check.json")
    out_path = os.path.join(HERE, "liliao_large", "duplicate_groups_ids.json")
    if not os.path.isfile(sealed):
        print("duplicate_groups_ids.json: sealed/duplicate_check.json is absent; nothing written")
        return False
    with open(sealed, encoding="utf-8") as fh:
        groups = json.load(fh)["groups"]
    ids = [{"ids": [str(i) for i in g["ids"]]} for g in groups]      # no other key is touched
    out = {
        "what": "Groups of records of one subset of the source liliao_large that are documented "
                "as the same orbit (equal scale-invariant period and angular momentum, "
                "data/liliao_large/validate.py --only-all and duplicate_check.py). Only the "
                "record ids of each group are kept; this file holds no stability data.",
        "copied_from": "data/liliao_large/sealed/duplicate_check.json (key 'ids' of each item of 'groups')",
        "copied_from_sha256": sha256(sealed),
        "written_by": "data/strip_sealed_copies.py",
        "n_groups": len(ids),
        "n_ids": sum(len(g["ids"]) for g in ids),
        "groups": ids,
    }
    data = (json.dumps(out, indent=1) + "\n").encode("utf-8")
    same = os.path.isfile(out_path) and open(out_path, "rb").read() == data
    if not check_only and not same:
        write_atomically(out_path, data)
    state = "up to date" if same else ("WOULD BE WRITTEN" if check_only else "written")
    print(f"data/liliao_large/duplicate_groups_ids.json: {out['n_groups']} groups, "
          f"{out['n_ids']} ids; {state}")
    return same or not check_only


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="change nothing; report whether every file is sealed and stripped")
    args = ap.parse_args()
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit("RFI_UNSEAL_LOCKBOX is set. This script needs no unsealing; unset the variable.")

    by_source = lockbox_names()
    all_names = sorted({s for subs in by_source.values() for s in subs})
    print("lock-box subsets (rfi.catalog.TIERS): "
          + "; ".join(f"{src}: {', '.join(subs)}" for src, subs in sorted(by_source.items())))
    ok = True
    sealed_dirs = set()
    for source, name, kind in FILES:
        here = os.path.join(HERE, source, name)
        sealed_dir = os.path.join(HERE, source, "sealed")
        sealed = os.path.join(sealed_dir, name)
        rel = os.path.relpath(here, ROOT)
        names = all_names + RAW_ALIASES.get(source, [])
        sealed_dirs.add(sealed_dir)

        # ---- step 1: the original goes to sealed/, unchanged
        if not os.path.isfile(sealed):
            if not os.path.isfile(here):
                print(f"{rel}: MISSING, and no sealed original either")
                ok = False
                continue
            if args.check:
                print(f"{rel}: NOT SEALED (the original still lies beside its script)")
                ok = False
                continue
            before = sha256(here)
            os.makedirs(sealed_dir, exist_ok=True)
            os.rename(here, sealed)
            after = sha256(sealed)
            if before != after:
                sys.exit(f"{rel}: SHA-256 changed during the move; stop and inspect")
            print(f"{rel}: moved to {os.path.relpath(sealed, ROOT)}; sha256 before = after = {after}")
        elif os.path.isfile(here):
            data_here = open(here, "rb").read()
            if count_names(data_here, names):
                same = sha256(here) == sha256(sealed)
                print(f"{rel}: a file that names a lock-box subset lies beside the sealed original"
                      + (" (identical to it)." if same else " (different from it).")
                      + " Nothing was changed for this file. Its script was probably run again. "
                        "If the file holds stability data of a lock-box subset, move it into "
                        "sealed/ under a new name by hand, then run this script again.")
                ok = False
                continue
            if not is_stripped_copy(here, kind, data_here, names):
                print(f"{rel}: holds no lock-box subset name and was not written by this script "
                      "(a newer output of its own script); left as it is")
                continue

        # ---- step 2: the stripped copy
        data, counts = stripped_bytes(source, name, kind, sealed, all_names)
        left = count_names(data, names)
        if left:
            sys.exit(f"{rel}: {left} occurrence(s) of a lock-box subset name would remain in the "
                     "stripped copy; extend the rules of this script (nothing was written for this file)")
        same = os.path.isfile(here) and open(here, "rb").read() == data
        if not same:
            if args.check:
                print(f"{rel}: stripped copy is absent or differs from what this script writes")
                ok = False
                continue
            write_atomically(here, data)
        print(f"{rel}: stripped copy {'up to date' if same else 'written'}; "
              + ", ".join(f"{k}={v}" for k, v in counts.items())
              + f"; lock-box names left: {left}; sealed sha256 {sha256(sealed)}")

    # ---- the ids-only copy for experiment 012 (finding 4)
    ok = write_duplicate_group_ids(args.check) and ok

    # ---- README and checksums of every sealed folder
    sealed_dirs.add(os.path.join(HERE, "liliao_large", "sealed"))
    for d in sorted(sealed_dirs):
        if not os.path.isdir(d):
            continue
        readme = os.path.join(d, "README.txt")
        if not os.path.isfile(readme) and not args.check:
            with open(readme, "w", encoding="utf-8") as fh:
                fh.write(SEALED_README)
            print(f"{os.path.relpath(readme, ROOT)}: written")
        files = sorted(f for f in os.listdir(d)
                       if f not in ("README.txt", "SHA256SUMS.txt") and os.path.isfile(os.path.join(d, f)))
        sums = "".join(f"{sha256(os.path.join(d, f))}  {f}\n" for f in files)
        sums_path = os.path.join(d, "SHA256SUMS.txt")
        old = open(sums_path).read() if os.path.isfile(sums_path) else None
        if old != sums:
            # lines of the old file that no longer hold: a sealed file was altered or removed
            broken = [ln for ln in (old or "").splitlines() if ln and ln + "\n" not in sums.splitlines(True)]
            if args.check:
                print(f"{os.path.relpath(sums_path, ROOT)}: absent or does not match the files of the folder")
                ok = False
            elif broken:
                # never overwrite silently
                print(f"{os.path.relpath(sums_path, ROOT)}: {len(broken)} recorded hash(es) no longer "
                      "match the files of the folder; left as it is. Compare by hand before replacing it.")
                ok = False
            else:
                with open(sums_path, "w", encoding="utf-8") as fh:
                    fh.write(sums)
                print(f"{os.path.relpath(sums_path, ROOT)}: written ({len(files)} files)")
        else:
            print(f"{os.path.relpath(sums_path, ROOT)}: matches ({len(files)} files)")
    print("RESULT:", "all files sealed and stripped" if ok else "ATTENTION NEEDED (see the lines above)")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
