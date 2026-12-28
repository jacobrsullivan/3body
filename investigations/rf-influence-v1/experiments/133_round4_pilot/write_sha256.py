"""Round 4, experiment 133: write SHA256.txt, the SHA-256 of every file of this folder (SHA256.txt
itself left out) and of the files of other experiments that the pilot code imports or reads as
frozen inputs. The pre-pilot lock states the checksums of the code of this folder, or the
checksum of SHA256.txt (p4_lib.lock_guard accepts either).

Run from the campaign folder:  .env/bin/python -B experiments/133_round4_pilot/write_sha256.py
"""
from __future__ import annotations

import p4_lib as PL

IMPORTED = (
    "src/rfi/neighbourhood.py",
    "src/rfi/jobs.py",
    "experiments/080_lockbox/run_regular_test.py",
    "experiments/080_lockbox/config_lockbox.json",
    "experiments/100_label_repair/label_v2.py",
    "experiments/110_round3_test/r3_workers.py",
    "experiments/110_round3_test/r3_lib.py",
    "experiments/110_round3_test/r3_predict.py",
    "experiments/114_unseen_family/u_lib.py",
)


def main():
    lines = ["# SHA-256 of the files of experiment 133 (round 4, pilot code). Written by write_sha256.py.",
             "# DEVELOPMENT PHASE of round 4, before the round-4 freeze. Run on development orbits only.",
             "#", "# files of this folder"]
    for p in sorted(PL.HERE.iterdir()):
        if p.is_file() and p.name != "SHA256.txt" and not p.name.startswith("."):
            lines.append("%s  %s" % (PL.sha256(p), str(p.relative_to(PL.ROOT))))
    lines += ["#", "# files of other experiments that the pilot code imports (frozen; never edited here)"]
    for name in IMPORTED:
        lines.append("%s  %s" % (PL.sha256(PL.ROOT / name), name))
    PL.write_text(PL.OWN_SHA_FILE, "\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
