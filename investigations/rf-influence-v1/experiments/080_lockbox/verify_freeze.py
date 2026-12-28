"""Experiment 080: SHA-256 manifest of every file the frozen run depends on.

    .env/bin/python experiments/080_lockbox/verify_freeze.py --write        # (re)write FREEZE_MANIFEST.txt
    .env/bin/python experiments/080_lockbox/verify_freeze.py --source S --subset U   # check before a run

Check mode: (1) a subset outside the development tier is refused unless RFI_UNSEAL_LOCKBOX is set
(by the coordinator at an authorised opening; never here); (2) the files are compared with
FREEZE_MANIFEST.txt. For a development subset differences are printed as a warning (development
continues). For any other subset a difference, or a missing manifest, stops the run before
anything is loaded. No catalogue is read here; only the tier table of rfi.catalog.

The freeze itself is the coordinator's act: the manifest is frozen when its own SHA-256 is
written into the logbook (PROTOCOL.md section 8).
"""
from __future__ import annotations

import argparse
import hashlib
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MANIFEST = HERE / "FREEZE_MANIFEST.txt"


def frozen_files():
    f = [HERE / n for n in ("run_all.sh", "verify_freeze.py", "run_regular_test.py", "lockbox_lib.py",
                            "stage_hcompress.py", "stage_hboundary.py", "postfreeze.py", "analyse_lockbox.py",
                            "config_lockbox.json", "config_smoke.json")]
    f += sorted((ROOT / "src" / "rfi").glob("*.py")) + sorted((ROOT / "src" / "rfi_b").glob("*.py"))
    f += [ROOT / "experiments" / "030_boundary_surrogate" / n for n in ("p1_procedure.py", "p1_definition.json",
                                                                       "bs_run.py", "bs_lib.py")]
    f += [ROOT / "PROTOCOL.md", ROOT / "data" / "liliao_large" / "loader.py", ROOT / "data" / "liliao_large" / "MANIFEST.json",
          ROOT / "env" / "lock.yml", ROOT / "env" / "explicit-lock.txt"]
    return f


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def lines():
    return [f"{sha(p)}  {p.relative_to(ROOT).as_posix()}" for p in frozen_files()]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--source")
    ap.add_argument("--subset")
    a = ap.parse_args()
    if a.write:
        MANIFEST.write_text("\n".join(lines()) + "\n")
        print(f"wrote {MANIFEST} ({len(lines())} files); its own SHA-256: {sha(MANIFEST)}")
        return
    sys.path.insert(0, str(ROOT / "src"))
    from rfi import catalog
    tier = catalog.tier(a.source, a.subset) if a.source else "unknown"
    strict = tier != "dev"
    if strict and not os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit(f"REFUSED before loading: {a.source}/{a.subset} has tier '{tier}'. This pipeline runs on development "
                 "subsets, or on a sealed family only after an authorised opening (PROTOCOL.md section 4; "
                 "RFI_UNSEAL_LOCKBOX is set by the coordinator, never here). Nothing was loaded, computed or written.")
    if not MANIFEST.exists():
        msg = "FREEZE_MANIFEST.txt is missing"
        if strict:
            sys.exit(f"REFUSED before loading: {msg}; a subset of tier '{tier}' runs only on frozen files.")
        print(f"WARNING (development run): {msg}")
        return
    want = dict(reversed(ln.split("  ", 1)) for ln in MANIFEST.read_text().splitlines() if ln.strip())
    now = dict(reversed(ln.split("  ", 1)) for ln in lines())
    diff = sorted(k for k in set(want) | set(now) if want.get(k) != now.get(k))
    if diff:
        if strict:
            sys.exit(f"REFUSED before loading: {len(diff)} frozen file(s) differ from FREEZE_MANIFEST.txt: {diff}. "
                     f"A subset of tier '{tier}' runs only on the frozen files.")
        print(f"WARNING (development run): {len(diff)} file(s) differ from FREEZE_MANIFEST.txt: {diff}")
    else:
        print(f"freeze check: {len(now)} files equal to FREEZE_MANIFEST.txt (its SHA-256 {sha(MANIFEST)})")


if __name__ == "__main__":
    main()
