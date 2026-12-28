"""DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.

Builds a "mirror" of the campaign folder in a scratch folder, so that the path of a test run
(config of phase "test", a manifest that exists, the commands of PROTOCOL_ROUND3.md section 8.4)
can be tried WITHOUT writing ROUND3_FREEZE_MANIFEST.txt or results/110_round3_test/test_run/ in
the campaign folder and WITHOUT touching an orbit of a test set.

    python -B build_mirror.py <campaign folder> <mirror folder> <kind>

kind = trial   the mirror's experiments/110_round3_test/config_round3.json is replaced by a TRIAL
               config: the registered test config with its six sets replaced by the six
               DEVELOPMENT sets of config_rehearsal.json, renamed A, D, C2, L, H, U, with 32
               neighbours per rung (the analysis of a test run refuses any other number). The
               wrapper trial_main.py is copied beside r3_run.py.
kind = tests   every file of the pipeline is a byte-for-byte copy (the registered test config
               included); used only to run the registered test commands with a manifest present.

What is a real copy in the mirror (so that r3_lib.ROOT, the manifest path and the output folder
resolve to the mirror): experiments/110_round3_test/*, experiments/112_round3_stats/*, tests/*,
pytest.ini, and the folders results/, results/110_round3_test/,
results/110_round3_test/dev_checks/ and results/110_round3_test/sets/ themselves. Everything else is a symbolic link to the campaign
folder and is only read. This script writes nothing in the campaign folder and never writes a
manifest; the manifest of a mirror is written by make_manifest.sh with the command of protocol
section 8.3.
"""
import json
import os
import pathlib
import shutil
import sys

REHEARSAL_TO_TEST = {"dev_opened": "A", "dev_R3": "D", "dev_R4": "C2", "dev_L": "L", "dev_H": "H", "dev_U": "U"}


def link(src, dst):
    os.symlink(str(src), str(dst))


def copy_files(src_dir, dst_dir):
    dst_dir.mkdir(parents=True)
    for f in sorted(src_dir.iterdir()):
        if f.is_file():
            shutil.copy2(f, dst_dir / f.name)


def trial_config(mirror):
    e = mirror / "experiments" / "110_round3_test"
    test = json.loads((e / "config_round3.json").read_text())
    reh = json.loads((e / "config_rehearsal.json").read_text())
    for block in ("frozen_config", "label", "rho50", "scope", "candidates", "strata", "recheck_tol"):
        assert test[block] == reh[block], block
    sets = {}
    for dev, name in REHEARSAL_TO_TEST.items():
        sc = dict(reh["sets"][dev])
        assert sc["kind"].startswith("development")
        sc["n_neighbours"] = 32                      # the registered number; r3_analyse.py refuses another one in phase "test"
        sc["trial_note"] = f"DEVELOPMENT set {dev} of config_rehearsal.json standing in for set {name}; not a test set"
        sets[name] = sc
    cfg = dict(test)
    cfg["config_name"] = "TRIAL_prefreeze_testpath (DEVELOPMENT orbits; not the registered config)"
    cfg["status"] = ("DEVELOPMENT PHASE. Trial of the test-run path on DEVELOPMENT orbits in a scratch mirror of the campaign "
                     "folder. Nothing here is a test result.")
    cfg["sets"] = {n: sets[n] for n in test["order_of_sets"]}
    assert cfg["phase"] == "test" and list(cfg["sets"]) == ["A", "D", "C2", "L", "H", "U"]
    (e / "config_round3.json").write_text(json.dumps(cfg, indent=1) + "\n")


def main():
    root, mirror, kind = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]), sys.argv[3]
    assert kind in ("trial", "tests")
    assert not mirror.exists(), "the mirror folder exists already"
    assert root not in mirror.resolve().parents and mirror.resolve() != root, "the mirror must lie outside the campaign folder"
    assert not (root / "ROUND3_FREEZE_MANIFEST.txt").exists(), "a manifest exists in the campaign folder: this trial belongs to the time before the freeze"
    mirror.mkdir(parents=True)
    for p in sorted(root.iterdir()):
        if p.name in ("experiments", "results", "tests", "pytest.ini", "ROUND3_FREEZE_MANIFEST.txt", ".pytest_cache"):
            continue
        link(p, mirror / p.name)
    shutil.copy2(root / "pytest.ini", mirror / "pytest.ini")
    copy_files(root / "tests", mirror / "tests")
    (mirror / "experiments").mkdir()
    for p in sorted((root / "experiments").iterdir()):
        if p.name in ("110_round3_test", "112_round3_stats"):
            copy_files(p, mirror / "experiments" / p.name)
        else:
            link(p, mirror / "experiments" / p.name)
    (mirror / "results").mkdir()
    for p in sorted((root / "results").iterdir()):
        if p.name != "110_round3_test":
            link(p, mirror / "results" / p.name)
    r110 = mirror / "results" / "110_round3_test"
    r110.mkdir()
    for p in sorted((root / "results" / "110_round3_test").iterdir()):
        if p.name == "test_run":
            raise SystemExit("results/110_round3_test/test_run exists in the campaign folder")
        if p.name in ("dev_checks", "sets"):       # folders into which a test or the list stage can write
            (r110 / p.name).mkdir()
            for q in sorted(p.iterdir()):
                link(q, r110 / p.name / q.name)
        else:
            link(p, r110 / p.name)
    if kind == "trial":
        trial_config(mirror)
        shutil.copy2(pathlib.Path(__file__).resolve().parent / "trial_main.py", mirror / "experiments" / "110_round3_test" / "trial_main.py")
    print(f"mirror of kind '{kind}' built in {mirror}")


if __name__ == "__main__":
    main()
