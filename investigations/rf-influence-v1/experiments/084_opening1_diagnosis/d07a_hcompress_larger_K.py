"""EXPLORATORY (post hoc; NOT the registered H-compress test, whose K values are 4 to 64).

At which truncation K does C1-K give the verdict on the opened family? The frozen worker
(stage_hcompress.work: rfi.hill.table_auto, clock exponent 1.5, hill.floquet_ode) is called
unchanged with K = 64 (to check it reproduces hcompress.jsonl), 96, 128, 192 and 256 on all 417
sampled orbits. Input states: the reference states of prep.jsonl (the catalogue state, or its
refinement where the frozen run accepted one; the frozen stage used the catalogue record, so
K = 64 margins can differ in late digits for refined orbits). 256 is the largest K the frozen
code has compiled. One worker. Writes results/084_opening1_diagnosis/hcompress_larger_K.jsonl.
"""
import json
import time

import diag_lib as dl
import stage_hcompress as sh       # frozen, imported read-only

KS = [64, 96, 128, 192, 256]


def main():
    prep = dl.read_jsonl(dl.RUN / "prep.jsonl")
    out = dl.OUT / "hcompress_larger_K.jsonl"
    done = {json.loads(l)["id"] for l in open(out)} if out.exists() else set()
    t0 = time.time()
    with open(out, "a") as fh:
        for i, p in enumerate(prep):
            if p["id"] in done:
                continue
            w = p["work"]
            rec = {"id": w["id"], "dim": 2, "q0": w["q0"], "v0": w["v0"], "masses": w["masses"],
                   "period": w["period"], "relative_rotation": w["relative_rotation"]}
            r = sh.work({"rec": rec, "cfg": {"clock_p": 1.5, "K": KS}})
            r.pop("norms_0_64", None)
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            if (i + 1) % 50 == 0:
                print(i + 1, round(time.time() - t0), "s", flush=True)
    print("done", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
