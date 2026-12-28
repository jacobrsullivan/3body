"""DEVELOPMENT PHASE (26 December 2026). Support script of notes/16_prefreeze_repairs.md.

Two scans of the campaign folder, by file content. Counts and file names are printed; no orbit id
is printed and nothing is written.

1. Family hpro114 (set U, blind): every file OUTSIDE results/114_unseen_family/prograde/ that
   holds the prefix "hpro114", with the number of id-shaped tokens (hpro114-...) by kind
   (T: test list, P: pilot, other). No file under results/114_unseen_family/prograde/ is opened.
2. Test orbits: every file that names a candidate of A (the 223 listed orbits), of D (256) or of
   C2 (1,024), or an id of the generated test lists of L (lag111-T...) and H (hier114-T...).
   Table files (parquet, npz) are read as tables, text files as bytes.
Not opened: .env, data/raw, any folder named sealed, results/114_unseen_family/prograde.
    .env/bin/python -B notes/16_support_repairs/rp05_blindness_scan.py
"""
import collections
import json
import pathlib
import re
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[2]
SKIP_DIRS = {ROOT / ".env", ROOT / "data" / "raw", ROOT / "results" / "114_unseen_family" / "prograde"}
LISTS = {"A": "results/102_round3_sets/A_candidates.json", "D": "results/102_round3_sets/D_candidates.json",
         "C2": "results/110_round3_test/sets/C2_candidates.json"}
RX_CAT = re.compile(rb"liliao_large:(?:nonhier135445|roadmap_case1|roadmap_case2):[0-9.]+_[0-9.]+")
RX_GEN = re.compile(rb"(lag111-T\d{3}|hier114-T\d{4})")
RX_U = re.compile(rb"hpro114-([A-Za-z])?[A-Za-z0-9.\-]*")


def candidates():
    a = json.loads((ROOT / LISTS["A"]).read_text())
    A = {i for s in a["strata"].values() for i in s["proposed_sample"]}
    A_listed = {r["id"] for s in a["strata"].values() for r in s["candidates_in_draw_order"]}
    D = set(json.loads((ROOT / LISTS["D"]).read_text())["candidates_in_draw_order"])
    C2 = set(json.loads((ROOT / LISTS["C2"]).read_text())["candidates_in_draw_order"])
    return {"A": A, "A_listed_not_proposed": A_listed - A, "D": D, "C2": C2}


def tokens(path):
    """(bytes of the file as searched, how it was read)."""
    suf = path.suffix.lower()
    try:
        if suf == ".parquet":
            import pandas as pd
            df = pd.read_parquet(path)
            cols = [c for c in df.columns if df[c].dtype == object]
            return ("\n".join("\n".join(map(str, df[c].tolist())) for c in cols)).encode(), "table"
        if suf == ".npz":
            import numpy as np
            z = np.load(path, allow_pickle=False)
            parts = []
            for k in z.files:
                try:
                    arr = z[k]
                except ValueError:                 # an object array: not loaded
                    continue
                if arr.dtype.kind in "US":
                    parts.append("\n".join(map(str, arr.ravel().tolist())))
            return "\n".join(parts).encode(), "table"
        if suf == ".gz":
            import gzip
            return gzip.open(path, "rb").read(), "gz"
    except Exception as exc:  # noqa: BLE001
        return b"", f"unreadable ({type(exc).__name__})"
    return path.read_bytes(), "bytes"


def main():
    cand = {k: {i.encode() for i in v} for k, v in candidates().items()}
    n_files = 0
    hpro, cat_hits, gen_hits, unread = [], [], [], []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file() or p.is_symlink() or "sealed" in p.parts or "__pycache__" in p.parts or any(d in p.parents for d in SKIP_DIRS):
            continue
        if p.stat().st_size > 600e6:
            unread.append((str(p.relative_to(ROOT)), "larger than 600 MB"))
            continue
        data, how = tokens(p)
        n_files += 1
        if how.startswith("unreadable"):
            unread.append((str(p.relative_to(ROOT)), how))
        rel = str(p.relative_to(ROOT))
        if b"hpro114" in data:
            kinds = collections.Counter((m.group(1) or b"?").decode() for m in RX_U.finditer(data))
            hpro.append((rel, data.count(b"hpro114"), dict(kinds)))
        ids = set(m.group(0) for m in RX_CAT.finditer(data))
        if ids:
            hit = {k: len(ids & v) for k, v in cand.items() if ids & v}
            if hit:
                cat_hits.append((rel, how, len(ids), hit))
        g = collections.Counter(m.group(1)[:8].decode() for m in RX_GEN.finditer(data))
        if g:
            gen_hits.append((rel, dict(g)))
    print(f"files searched: {n_files}; not readable: {len(unread)} {unread[:5]}")
    print("\n1. files outside results/114_unseen_family/prograde/ that hold the prefix hpro114 (occurrences; id-shaped tokens by letter after the dash):")
    by_top = collections.defaultdict(list)
    for rel, n, kinds in hpro:
        by_top[rel.split("/")[0] + ("/" + rel.split("/")[1] if rel.startswith(("results/", "experiments/", "notes/")) and "/" in rel else "")].append((rel, n, kinds))
    for top in sorted(by_top):
        print(f"  {top}: {len(by_top[top])} files")
        for rel, n, kinds in by_top[top]:
            if rel.startswith(("results/", "data/")) or pathlib.Path(rel).suffix in (".json", ".jsonl", ".csv", ".parquet", ".npz", ".log"):
                print(f"      {rel}: {n} occurrences; tokens {kinds}")
    print("\n2a. files that name a candidate of A, D or C2 (ids found in the file / candidates among them):")
    for rel, how, n, hit in cat_hits:
        print(f"  {rel} [{how}]: {n} ids of the three families; candidates {hit}")
    print("\n2b. files that hold an id of the generated test lists of L or H:")
    for rel, g in gen_hits:
        print(f"  {rel}: {g}")


if __name__ == "__main__":
    main()
