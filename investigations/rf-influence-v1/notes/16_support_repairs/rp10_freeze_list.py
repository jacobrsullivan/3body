"""DEVELOPMENT PHASE (26 December 2026). Support script of notes/16_prefreeze_repairs.md.

The freeze list (experiments/110_round3_test/FREEZE_FILES.txt) against what a test run needs.
  1. every path named in config_round3.json (any string value that is a path of the campaign
     folder) is on the list or is a folder that a run writes into;
  2. every module of the campaign folder that is in memory after the pipeline, its workers, the
     analysis, the label code, the guard and the three generator modules are imported, is on the
     list (the generator modules are loaded as source, their list functions are NOT called);
  3. path-like string constants in the pipeline files that are not on the list (to be judged by
     reading: read-only inputs of a test run, or development-only);
  4. the manifest command of protocol section 8.3, run with output to a scratch file given as
     argument: every file exists, every line has a 64-character checksum, and the lines satisfy
     the rule of r3_lib.check_freeze (every file of r3_lib.FREEZE_FILES listed, every listed
     checksum equal to the file).
Nothing is written but the scratch file of item 4. No orbit is read.
    .env/bin/python -B notes/16_support_repairs/rp10_freeze_list.py <scratch file for the dry-run manifest>
"""
import hashlib
import importlib.util
import json
import pathlib
import re
import subprocess
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[2]
E = ROOT / "experiments" / "110_round3_test"
for p in (ROOT / "src", ROOT / "experiments" / "080_lockbox", ROOT / "experiments" / "100_label_repair", E):
    sys.path.insert(0, str(p))
listed = [ln.strip() for ln in (E / "FREEZE_FILES.txt").read_text().splitlines() if ln.strip() and not ln.startswith("#")]
L = set(listed)
print(f"freeze list: {len(listed)} lines, {len(L)} distinct; files that do not exist: {[f for f in listed if not (ROOT / f).is_file()]}; under a sealed folder: {[f for f in listed if 'sealed' in f.split('/')]}")

# 1. paths named in the config
cfg = json.loads((E / "config_round3.json").read_text())
found = set()


def walk(o):
    if isinstance(o, dict):
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
    elif isinstance(o, str):
        for m in re.finditer(r"(?:experiments|results|data|src|env|notes|tests)/[A-Za-z0-9_./\-]+", o):
            found.add(m.group(0).rstrip(".,;:)"))


walk(cfg)
keys_as_paths = sorted(f for f in found if (ROOT / f).is_file())
print(f"\n1. config_round3.json names {len(keys_as_paths)} existing files of the campaign folder; not on the freeze list:")
for f in keys_as_paths:
    if f not in L:
        print("     ", f)
print("   (and it names these folders or files that do not exist yet:", sorted(f for f in found if not (ROOT / f).exists())[:8], ")")

# 2. modules in memory after the imports of a test run
import r3_lib, r3_run, r3_sets, r3_workers, r3_predict, r3_candidates, r3_caps, r3_tables, r3_analyse  # noqa: E401,E402
import label_v2, run_regular_test  # noqa: E401,E402
from rfi import dynamics, neighbourhood, normal_form, labels, jobs, catalog, continuation, stability, canonical, hill  # noqa: E401,E402,F401
from rfi_r3 import catalog_round3  # noqa: E402
for rel in catalog_round3.GENERATOR_MODULES:
    spec = importlib.util.spec_from_file_location("gen_" + pathlib.Path(rel).stem, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)              # module level only: constants and function definitions; no list is built or read
    sys.modules["gen_" + pathlib.Path(rel).stem] = mod
mods = sorted({str(pathlib.Path(m.__file__).resolve().relative_to(ROOT)) for m in list(sys.modules.values())
               if getattr(m, "__file__", None) and ROOT in pathlib.Path(m.__file__).resolve().parents and ".env" not in pathlib.Path(m.__file__).parts})
print(f"\n2. modules of the campaign folder in memory: {len(mods)}; not on the freeze list: {[m for m in mods if m not in L]}")

# 3. path-like constants of the pipeline files
print("\n3. path-like strings in the pipeline files that are not on the freeze list:")
for f in ("r3_lib.py", "r3_run.py", "r3_sets.py", "r3_workers.py", "r3_predict.py", "r3_tables.py", "r3_analyse.py", "r3_candidates.py", "r3_caps.py"):
    src = (E / f).read_text()
    code = "\n".join(ln for ln in src.splitlines() if not ln.strip().startswith("#"))
    hits = sorted({m.group(1) for m in re.finditer(r"[\"']((?:experiments|results|data|src|env|notes)/[A-Za-z0-9_./\-]+)[\"']", code)} |
                  {"/".join(x for x in m.groups() if x) for m in re.finditer(r"ROOT / \"(results|data|experiments)\" / \"([A-Za-z0-9_.\-]+)\"(?: / \"([A-Za-z0-9_.\-]+)\")?", code) if all(m.groups()[:2])})
    hits = [h for h in hits if h not in L]
    if hits:
        print(f"   {f}: {hits}")
for f in ("src/rfi_r3/catalog_round3.py", "experiments/111_lagrange_rehearsal/lagrange_family.py", "experiments/114_unseen_family/unseen_family.py", "experiments/114_unseen_family/unseen_family_pro.py"):
    src = (ROOT / f).read_text()
    hits = sorted({" / ".join(x for x in m.groups() if x) for m in re.finditer(r"ROOT / \"([A-Za-z0-9_.\-]+)\" / \"([A-Za-z0-9_.\-]+)\"(?: / \"([A-Za-z0-9_.\-]+)\")?(?: / \"([A-Za-z0-9_.\-]+)\")?", src)})
    print(f"   {f}: path constants {hits}")

# 4. the manifest command of protocol section 8.3, output to scratch
if len(sys.argv) > 1:
    out = pathlib.Path(sys.argv[1]).resolve()
    assert ROOT not in out.parents, "the dry-run manifest must be written outside the campaign folder"
    cmd = ("grep -v '^#' experiments/110_round3_test/FREEZE_FILES.txt | grep -v '^$' | while read f; do\n"
           "  printf '%s  %s\\n' \"$(shasum -a 256 \"$f\" | cut -d' ' -f1)\" \"$f\"; done > " + f"'{out}'")
    r = subprocess.run(["/bin/sh", "-c", cmd], cwd=str(ROOT), capture_output=True, text=True)
    lines = [ln for ln in out.read_text().splitlines() if ln.strip()]
    want = dict(reversed(ln.split("  ", 1)) for ln in lines)
    missing = [rel for rel in r3_lib.FREEZE_FILES if rel not in want]
    differ = [rel for rel, sha in want.items() if hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() != sha]
    print(f"\n4. manifest command of section 8.3 (output to a scratch file): return code {r.returncode}, stderr {r.stderr.strip()!r}; {len(lines)} lines; "
          f"lines whose checksum is not 64 characters: {sum(len(ln.split('  ', 1)[0]) != 64 for ln in lines)}; files of r3_lib.FREEZE_FILES ({len(r3_lib.FREEZE_FILES)}) not listed: {missing}; "
          f"listed checksums that differ from the file: {differ}; SHA-256 of this dry-run manifest: {hashlib.sha256(out.read_bytes()).hexdigest()[:16]}... (a dry run; it fixes nothing)")
