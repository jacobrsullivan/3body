"""Round 4, experiment 135: forms lock_template.md, the template of the pre-pilot lock, from the
template of the first lock (lock_template_first_lock.md, SHA-256 980a85db...) by the edits of
template_edits_a.py, _b.py and _c.py (agent `lock-rebuild`: the lock as rebuilt after LOGBOOK.md
entry 26), of template_edits_d.py (agent `lock-repair`: the repair after the adversarial check
of the rebuilt lock) and of template_edits_e.py (agent `lock-final`: the ten decisions of
LOGBOOK.md entry 27, after rule amendment 1), of template_edits_f.py (agent
`lock-final-repair`: the repair after the adversarial check of the lock of 16:55 GMT) and of
template_edits_g.py (agent `lock-g`: the five decisions of LOGBOOK.md entry 28). Every edit
must match exactly once. The script stops unless parts a, b and c give the template of the lock
of 14:23 GMT (SHA-256 c0e8819a...), unless part d then gives the template of the lock of 15:13
GMT (SHA-256 ef8b9a91...), and unless part e then gives the template of the lock of 16:55 GMT
(SHA-256 32a6fef9...; that lock, whose own SHA-256 begins bdddcf43892b, was not registered),
and unless part f then gives the template of the lock of 17:55 GMT (SHA-256 f78dbd35...; that
lock, whose own SHA-256 begins b31e42afcedd, was not registered either).
The template holds tokens that build_lock.py fills: @@SHA:path@@, @@EMBED:start|end@@ (a passage
of notes/19_round4_design.md, word for word), @@NFILES@@ and @@TABLE@@.

Run from the campaign folder:  .env/bin/python -B experiments/135_round4_lock/make_template.py [--dry]
"""
import hashlib, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import edit_lib, template_edits_a, template_edits_b, template_edits_c, template_edits_d, template_edits_e, template_edits_f, template_edits_g
SECOND_LOCK_TEMPLATE = "c0e8819a140605513d25312b9fd493ea8e54441ee6c338aa8f911d6e87ae7179"
THIRD_LOCK_TEMPLATE = "ef8b9a91b58a6915e8d9326bd399c3552cbb3abf3d5d3a22ad2d2f9d24bc2221"
FOURTH_LOCK_TEMPLATE = "32a6fef94b72f329ea917e8a5ee1a4824015f7b330f2436fa75fd6e1e87b483b"
FIFTH_LOCK_TEMPLATE = "f78dbd35c2ee6ee1b85a46689bd0d3ddc59b45334cc5e7ac56ebd4b4ed694493"
E = edit_lib.Edits(HERE / "lock_template_first_lock.md", expect_sha256="980a85db004361a461ba3b94da6bf0c6cfe8424896a8b94b201f374c62427665")
template_edits_a.add(E); template_edits_b.add(E); template_edits_c.add(E)
t2 = E.apply(write=False)
if hashlib.sha256(t2.encode()).hexdigest() != SECOND_LOCK_TEMPLATE:
    raise SystemExit("parts a, b and c do not give the template of the lock of 14:23 GMT (SHA-256 %s): nothing written" % SECOND_LOCK_TEMPLATE)
E4 = edit_lib.Edits(HERE / "lock_template.md", text=t2)
template_edits_d.add(E4)
t3 = E4.apply(write=False)
if hashlib.sha256(t3.encode()).hexdigest() != THIRD_LOCK_TEMPLATE:
    raise SystemExit("part d does not give the template of the lock of 15:13 GMT (SHA-256 %s): nothing written" % THIRD_LOCK_TEMPLATE)
E5 = edit_lib.Edits(HERE / "lock_template.md", text=t3)
template_edits_e.add(E5)
t4 = E5.apply(write=False)
if hashlib.sha256(t4.encode()).hexdigest() != FOURTH_LOCK_TEMPLATE:
    raise SystemExit("part e does not give the template of the lock of 16:55 GMT (SHA-256 %s): nothing written" % FOURTH_LOCK_TEMPLATE)
E6 = edit_lib.Edits(HERE / "lock_template.md", text=t4)
template_edits_f.add(E6)
t5 = E6.apply(write=False)
if hashlib.sha256(t5.encode()).hexdigest() != FIFTH_LOCK_TEMPLATE:
    raise SystemExit("part f does not give the template of the lock of 17:55 GMT (SHA-256 %s): nothing written" % FIFTH_LOCK_TEMPLATE)
E7 = edit_lib.Edits(HERE / "lock_template.md", text=t5)
template_edits_g.add(E7)
t = E7.apply(write=False)
dry = "--dry" in sys.argv
if not dry: (HERE / "lock_template.md").write_text(t)
print("edits: %d of parts a to c, %d of part d, %d of part e, %d of part f, %d of part g" % (len(E.ops), len(E4.ops), len(E5.ops), len(E6.ops), len(E7.ops)),
      "| dry run, nothing written" if dry else "| lock_template.md written", "| SHA-256:", hashlib.sha256(t.encode()).hexdigest(), "| lines:", t.count("\n"))
