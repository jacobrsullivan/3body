"""Tests of src/rfi_r3/catalog_round3.py, the guarded door to catalogue data of round 3.

DEVELOPMENT PHASE (round 3 of 4; nothing is frozen). Run from the campaign folder:
    .env/bin/python -m pytest tests/test_catalog_round3.py -q

The real variable RFI_UNSEAL_LOCKBOX is never set, also not here: the refusal is exercised by
pointing the module at a dummy variable name for the length of one test. No sealed subset is
loaded: the tests that ask for one check that the refusal comes before any read. No orbit id is
printed, and assertions compare counts so that a failure prints no id either.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from rfi_r3 import catalog_round3 as cat3  # noqa: E402

SEALED = [("liliao_large", "spatial10059"), ("liliao_large", "pianotrio"), ("liliao_planar", "unequal1349"),
          ("hristov", "free24582"), ("hristov", "free_selfdual236")]
DUMMY = "RFI_R3_TEST_DUMMY_VARIABLE"


def test_the_real_variable_is_unset():
    assert not os.environ.get("RFI_UNSEAL_LOCKBOX")
    assert cat3.UNSEAL_VARIABLE == "RFI_UNSEAL_LOCKBOX"


def test_self_check():
    s = cat3.self_check()
    assert s["stability_keys_equal_frozen"]
    assert s["opened_family"] == "liliao_large/nonhier135445"
    assert s["refused_subsets"] == sorted(f"{a}/{b}" for a, b in SEALED)
    assert not s["unseal_variable_set"]


@pytest.mark.parametrize("source,subset", SEALED)
def test_sealed_subsets_are_refused_before_anything_is_read(monkeypatch, source, subset):
    def boom(*a, **k):
        raise AssertionError("the frozen loader was called for a sealed subset")
    monkeypatch.setattr(cat3._catalog, "load", boom)
    assert not cat3.allowed(source, subset)
    with pytest.raises(cat3.SealRefusal):
        cat3.load(source, subset)


def test_a_subset_without_a_tier_is_refused(monkeypatch):
    monkeypatch.setattr(cat3._catalog, "load", lambda *a, **k: (_ for _ in ()).throw(AssertionError("loader called")))
    with pytest.raises(cat3.SealRefusal):
        cat3.load("liliao_large", "no_such_subset")


def test_every_function_refuses_while_the_variable_is_set(monkeypatch):
    """The module is pointed at a dummy variable name, and that dummy variable is set."""
    monkeypatch.setattr(cat3, "UNSEAL_VARIABLE", DUMMY)
    monkeypatch.setenv(DUMMY, "any-value")
    monkeypatch.setattr(cat3._catalog, "load", lambda *a, **k: (_ for _ in ()).throw(AssertionError("loader called")))
    for call in (lambda: cat3.load("liliao_large", "roadmap_case2"), lambda: cat3.load(*cat3.OPENED_FAMILY),
                 cat3.opened_family_labels, lambda: cat3.load_generated("experiments/111_lagrange_rehearsal/lagrange_family.py")):
        with pytest.raises(cat3.SealRefusal):
            call()
    assert not os.environ.get("RFI_UNSEAL_LOCKBOX")


def test_the_import_refuses_while_the_variable_is_set():
    """The import-time check is the first statement after the constants: read in the source,
    because importing the module with the real variable set is not something a test may do."""
    src = (ROOT / "src" / "rfi_r3" / "catalog_round3.py").read_text()
    head = src.split("from rfi import catalog as _catalog")[0]
    assert "refuse_if_unseal_set()          # at import" in head
    assert 'environ["RFI_UNSEAL_LOCKBOX"]' not in src and "RFI_UNSEAL_LOCKBOX=" not in src


def test_opened_family_comes_back_stripped():
    recs = cat3.load(*cat3.OPENED_FAMILY)
    assert len(recs) == 135445
    assert all(r.get("sealed") is True for r in recs)
    assert sum(1 for r in recs if cat3.stability_keys_left(r)) == 0
    for r in recs[:50]:
        assert {"id", "dim", "masses", "q0", "v0", "period"} <= set(r)


def test_stripping_rule_on_a_made_up_record():
    rec = {"id": "x", "given": {"row": 1, "linearly_stable": True, "max_abs_multiplier": 2.0, "Classification": "s",
                                 "subset": "u"},
           "derived": {"stability_angle": 0.1, "tstar": 3.0}}
    cat3.strip_stability_fields(rec)
    assert rec["given"] == {"row": 1, "subset": "u"} and rec["derived"] == {"tstar": 3.0}
    assert cat3.stability_keys_left(rec) == []


def test_development_tier_is_served_unchanged():
    recs = cat3.load("liliao_large", "roadmap_case2")
    assert len(recs) == 35895 and recs[0]["tier"] == "dev"
    assert "classification" in recs[0]["given"]          # open flag of a development subset: not stripped


def test_opened_family_labels():
    lab = cat3.opened_family_labels()
    assert len(lab) == 135445
    counts = {}
    for v in lab.values():
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    assert counts == {"stable": 13315, "unstable": 121213, "undecided": 917}       # REPORT.md section 1


def test_load_generated_strips_and_checks(tmp_path):
    mod = tmp_path / "fake_family.py"
    rec = {"id": "fake:1", "dim": 2, "masses": [1.0, 1.0, 1.0], "q0": [[0, 0], [1, 0], [0, 1]], "v0": [[0, 0], [0, 1], [1, 0]],
           "period": 1.0, "given": {"beta": 0.3, "linearly_stable": True}}
    bad = dict(rec, id="liliao_large:spatial10059:1")
    mod.write_text("def test_list():\n    return [" + json.dumps(rec).replace("true", "True") + "]\n"
                   "def bad_list():\n    return [" + json.dumps(bad).replace("true", "True") + "]\n"
                   "def short_list():\n    return [{'id': 'fake:2'}]\n")
    out = cat3.load_generated(mod, "test_list")
    assert len(out) == 1 and out[0]["given"] == {"beta": 0.3} and out[0]["relative_rotation"] == 0.0
    with pytest.raises(cat3.SealRefusal):
        cat3.load_generated(mod, "bad_list")
    with pytest.raises(ValueError):
        cat3.load_generated(mod, "short_list")


def test_no_file_was_added_to_the_frozen_source_folders():
    """The first freeze lists every *.py of src/rfi and src/rfi_b; round 3 must not add one."""
    man = (ROOT / "experiments" / "080_lockbox" / "FREEZE_MANIFEST.txt").read_text()
    for folder in ("rfi", "rfi_b"):
        now = sorted(p.name for p in (ROOT / "src" / folder).glob("*.py"))
        listed = sorted(ln.split("  ", 1)[1].rsplit("/", 1)[1] for ln in man.splitlines() if f"  src/{folder}/" in ln)
        assert now == listed
