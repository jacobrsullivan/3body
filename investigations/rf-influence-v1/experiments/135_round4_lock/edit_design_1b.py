"""Round 4, experiment 135: the second, third, fourth, fifth and sixth pass of corrections of
notes/19_round4_design.md (agents `lock-rebuild`, `lock-repair`, `lock-final`,
`lock-final-repair` and `lock-g`, 27 December 2026), for the pre-pilot lock.

Second pass (parts a, b, c; PL-14 to PL-38): the fourteen decisions of LOGBOOK.md entry 26, the
findings of the statistical reading that are errors of arithmetic, contradictions, undefined
cases or places that are not mechanical, and the readings of the pilot code. Third pass (part d;
PL-39 to PL-49): the findings of the adversarial check of the rebuilt lock. Fourth pass (part e;
PL-50 to PL-58): the ten decisions of LOGBOOK.md entry 27. Fifth pass (part f; PL-59 onward):
the findings of the adversarial check of the lock of 16:55 GMT. Sixth pass (part g; PL-66 onward):
the five decisions of LOGBOOK.md entry 28. Every replacement must match exactly
once; nothing is written unless all do. The script refuses any text other than the design as the
first lock left it (SHA-256 cbd9f099...), so it cannot be applied twice; it stops unless parts
a, b and c give the text of the second pass (SHA-256 e71151ae...), and unless part d then gives
the text of the third pass (SHA-256 fe23eb48..., the design of the lock d9516a62..., which was
not registered), and unless part e then gives the text of the fourth pass (SHA-256 4de9107d...,
the design of the lock of 16:55 GMT, SHA-256 beginning bdddcf43892b, which was not registered
either), and unless part f then gives the text of the fifth pass (SHA-256 2db55994..., the
design of the lock of 17:55 GMT, SHA-256 beginning b31e42afcedd, which was not registered
either).

Run from the campaign folder:  .env/bin/python -B experiments/135_round4_lock/edit_design_1b.py [--dry]
"""
import hashlib, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import edit_lib, design_edits_a, design_edits_b, design_edits_c, design_edits_d, design_edits_e, design_edits_f, design_edits_g
P = HERE.parents[1] / "notes/19_round4_design.md"
BEFORE = "cbd9f099dba0f4aee5625c1a3f0b1f58c7bf097b69ac46b14502f64cafc0ec7e"
SECOND_PASS = "e71151aec1d0b1735f15e0d2d90a94a61c01b75ede921cb764c65e68e62cd035"
THIRD_PASS = "fe23eb485300a0924da7c284d107fddecf2b63edaf00e091a2b158642a6b8ca4"
FOURTH_PASS = "4de9107d2c1dec8de8bae8cff153a6e27a575702700bc529f19f131e77e9a5e5"
FIFTH_PASS = "2db55994514556c719ffe169ce803607a5b0736f288f368f69ac54c5cb9786ca"
E = edit_lib.Edits(P, expect_sha256=BEFORE)
design_edits_a.add(E); design_edits_b.add(E); design_edits_c.add(E)
t2 = E.apply(write=False)
if hashlib.sha256(t2.encode()).hexdigest() != SECOND_PASS:
    raise SystemExit("parts a, b and c do not give the text of the second pass (SHA-256 %s): nothing written" % SECOND_PASS)
E3 = edit_lib.Edits(P, text=t2)
design_edits_d.add(E3)
t3 = E3.apply(write=False)
if hashlib.sha256(t3.encode()).hexdigest() != THIRD_PASS:
    raise SystemExit("part d does not give the text of the third pass (SHA-256 %s): nothing written" % THIRD_PASS)
E4 = edit_lib.Edits(P, text=t3)
design_edits_e.add(E4)
t4 = E4.apply(write=False)
if hashlib.sha256(t4.encode()).hexdigest() != FOURTH_PASS:
    raise SystemExit("part e does not give the text of the fourth pass (SHA-256 %s): nothing written" % FOURTH_PASS)
E5 = edit_lib.Edits(P, text=t4)
design_edits_f.add(E5)
t5 = E5.apply(write=False)
if hashlib.sha256(t5.encode()).hexdigest() != FIFTH_PASS:
    raise SystemExit("part f does not give the text of the fifth pass (SHA-256 %s): nothing written" % FIFTH_PASS)
E6 = edit_lib.Edits(P, text=t5)
design_edits_g.add(E6)
dry = "--dry" in sys.argv
t = E6.apply(write=not dry)
print("edits: %d of the second pass, %d of the third, %d of the fourth, %d of the fifth, %d of the sixth" % (len(E.ops), len(E3.ops), len(E4.ops), len(E5.ops), len(E6.ops)),
      "| dry run, nothing written" if dry else "| written",
      "| SHA-256 after:", hashlib.sha256(t.encode()).hexdigest(), "| lines:", t.count("\n"))
