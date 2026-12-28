"""DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.

Tripwire for running the registered test commands inside a scratch mirror in which a manifest
exists. It is copied to <mirror>/conftest.py, so pytest loads it before any test file.

Why. In a mirror whose manifest holds, both locks of the pipeline are open, as they will be in
the campaign folder after the freeze. Fourteen test cases are said to skip themselves in that
state because they would otherwise start stages on test orbits. If that list were incomplete, a
test would compute on an orbit of a test set. Before the freeze that must not happen, not even in
a mirror. The tripwire wraps every function through which the pipeline labels, prepares, predicts
or integrates, looks at the orbit ids in the arguments, and raises (and writes one line to
<mirror>/tripwire.log, without the id) when an id belongs to a test list or to the blind family.
A test that trips it fails with the word TRIPWIRE in its message.
"""
import functools
import pathlib
import sys

sys.dont_write_bytecode = True
MIRROR = pathlib.Path(__file__).resolve().parent
CAMPAIGN = pathlib.Path("/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1")
assert MIRROR != CAMPAIGN.resolve() and CAMPAIGN.resolve() not in MIRROR.parents, "the tripwire belongs in a scratch mirror"
HERE = MIRROR / "experiments" / "110_round3_test"
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import r3_lib as RL  # noqa: E402
import r3_sets as S  # noqa: E402

LOG = MIRROR / "tripwire.log"
_IDS = None


def _test_ids():
    global _IDS
    if _IDS is None:
        _IDS = set(S.test_candidate_ids()) | set(RL._test_list_ids())
    return _IDS


def _ids_in(o, depth=0):
    out = []
    if depth > 4:
        return out
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("id", "orbit", "orbit_id") and isinstance(v, str):
                out.append(v)
            elif isinstance(v, (dict, list, tuple)):
                out += _ids_in(v, depth + 1)
    elif isinstance(o, (list, tuple)):
        for v in o[:5000]:
            out += _ids_in(v, depth + 1)
    return out


def _is_test_id(i):
    i = str(i)
    base = i.split("|", 1)[0]
    return base.startswith(RL.TEST_ID_PREFIXES) or S.is_test_or_blind_id(base) or base in _test_ids()


def _guard(name, fn):
    @functools.wraps(fn)
    def wrapped(*args, **kw):
        hit = [i for i in _ids_in(list(args) + list(kw.values())) if _is_test_id(i)]
        if hit:
            with LOG.open("a") as fh:
                fh.write(f"TRIPWIRE {name}: {len(hit)} ids of a test list or of the blind family reached a computing function\n")
            raise RuntimeError(f"TRIPWIRE: {name} was called with {len(hit)} ids of a test list or of the blind family")
        return fn(*args, **kw)
    return wrapped


def _install():
    import r3_workers as W
    import r3_predict as P
    import run_regular_test as rrt
    from rfi import jobs, labels
    for mod, names in ((W, ("label_work", "label_direct", "label_direct_work", "prep_work", "predict_work", "neighbour_work", "linear_for")),
                       (P, ("predict_orbit",)),
                       (rrt, ("label_work", "prep_work", "neighbour_work")),
                       (labels, ("label_record",))):
        for n in names:
            if hasattr(mod, n):
                setattr(mod, n, _guard(f"{mod.__name__}.{n}", getattr(mod, n)))
    orig_run = jobs.run

    @functools.wraps(orig_run)
    def run(func, items, out_path, *a, **kw):
        items = list(items)
        hit = [i for i in _ids_in(items) if _is_test_id(i)]
        if hit:
            with LOG.open("a") as fh:
                fh.write(f"TRIPWIRE rfi.jobs.run: {len(hit)} ids of a test list or of the blind family reached the job runner\n")
            raise RuntimeError(f"TRIPWIRE: rfi.jobs.run was handed {len(hit)} ids of a test list or of the blind family")
        return orig_run(func, items, out_path, *a, **kw)
    jobs.run = run


_install()
