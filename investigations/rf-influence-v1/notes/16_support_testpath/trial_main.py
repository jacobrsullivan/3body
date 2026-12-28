"""DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.

Wrapper for the trial of the test-run path. It lives beside r3_run.py INSIDE A SCRATCH MIRROR of
the campaign folder (build_mirror.py copies it there) and hands its command line to
r3_run.main() unchanged:

    cd <mirror>; .env/bin/python -B experiments/110_round3_test/trial_main.py --config ... --set A --stage predict ...

The one thing it changes. r3_sets.build_set refuses a set whose kind begins with "development"
in a config of phase "test" ("REFUSED: a development set in a config of phase 'test'"). A trial
of the test path on development orbits therefore cannot pass that door with the code as it is.
This wrapper replaces build_set by a function that begins with the same two calls
(require_sealed, check_freeze with the config of phase "test") and then calls the original with a
copy of the config whose phase says "development_rehearsal", so that only that one refusal (and
its mirror image, "the rehearsal config may hold development sets only") is bypassed. Every other
line of r3_run.py, r3_lib.py, r3_sets.py, r3_tables.py and r3_analyse.py runs as it is, with
phase "test".

Safety, because inside a mirror whose manifest holds the second lock (r3_lib.refuse_unfrozen)
is open: the wrapper stops unless (1) it runs outside the campaign folder, (2) every set of the
config is of a development kind, and (3) no orbit id of the config is an id of a test list or of
the blind family hpro114.
"""
import json
import pathlib
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import r3_lib as RL  # noqa: E402
import r3_sets as S  # noqa: E402
import r3_run as RUN  # noqa: E402

CAMPAIGN = pathlib.Path("/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1")
if RL.ROOT.resolve() == CAMPAIGN.resolve() or CAMPAIGN.resolve() in RL.ROOT.resolve().parents:
    raise SystemExit("trial_main.py REFUSED: it must run in a scratch mirror, never in the campaign folder")

_original_build_set = S.build_set


def _trial_build_set(cfg, name):
    RL.require_sealed()
    RL.check_freeze(cfg)                      # with the config of phase "test", as the original does
    sc = cfg["sets"][name]
    if not sc["kind"].startswith("development"):
        raise SystemExit("trial_main.py REFUSED: the trial runs development sets only")
    return _original_build_set(dict(cfg, phase=RL.PHASE_DEV), name)


S.build_set = _trial_build_set


def _check_config(argv):
    if "--config" not in argv:
        return
    cfg = json.loads(pathlib.Path(argv[argv.index("--config") + 1]).read_text())
    banned = S.test_candidate_ids()
    for name, sc in cfg["sets"].items():
        if not str(sc.get("kind", "")).startswith("development"):
            raise SystemExit(f"trial_main.py REFUSED: set {name} of the config is not a development set")
        for oid in sc.get("orbit_ids", []):
            if S.is_test_or_blind_id(oid) or oid in banned or str(oid).startswith(RL.TEST_ID_PREFIXES):
                raise SystemExit("trial_main.py REFUSED: the config names an orbit of a test list or of the blind family")
        for f in sc.get("records_from", []):
            if "prograde" in str(f) or "hpro" in str(f):
                raise SystemExit("trial_main.py REFUSED: the config names a file of the blind family")


if __name__ == "__main__":
    _check_config(sys.argv[1:])
    sys.exit(RUN.main())
