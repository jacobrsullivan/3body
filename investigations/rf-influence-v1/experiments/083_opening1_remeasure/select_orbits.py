"""Experiment 083, step 0: the orbits to re-measure (seed 83083083). Writes selection.json."""
import remeasure_lib as rl

rows = rl.sample()
prep = rl.prep_ok()
part1, part2 = rl.select(rows)
by_id = {s["id"]: s for s in rows}
out = {"seed": rl.SELECT_SEED, "rule": "numpy default_rng(seed); strata in the order st1, st2, st3, st4, un1, un2, "
       "un3; rng.choice(sorted ids of the final stratum, size=n, replace=False), draw order kept; part 2 = the "
       "first orbits of each stratum's draw", "part1": part1, "part2": part2, "orbits": {}}
for name, ids in part1.items():
    for i in ids:
        assert i in prep, i
        s, p = by_id[i], prep[i]
        out["orbits"][i] = {"stratum": name, "stratum_sampling": s["stratum_sampling"], "margin": s["margin"],
                            "verdict": s["verdict"], "S_bin": s["S_bin"], "masses": p["masses"],
                            "period": p["orb"]["period"], "angles_turns": p["label"].get("angles_turns"),
                            "in_part2": i in part2.get(name, [])}
rl.OUT.mkdir(parents=True, exist_ok=True)
rl.write_json(rl.OUT / "selection.json", out)
for name, ids in part1.items():
    for i in ids:
        o = out["orbits"][i]
        print(f"{name}  {i:45s} margin {o['margin']:+.3e}  angles {o['angles_turns']}  part2={o['in_part2']}")
print("part 1:", sum(len(v) for v in part1.values()), "orbits; part 2:", sum(len(v) for v in part2.values()))
