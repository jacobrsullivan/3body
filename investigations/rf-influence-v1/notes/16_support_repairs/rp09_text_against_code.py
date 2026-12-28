"""DEVELOPMENT PHASE (26 December 2026). Support script of notes/16_prefreeze_repairs.md.

Numbers of PROTOCOL_ROUND3.md OUTSIDE its Appendices A and C (which a registered test ties to
the code) against r3_analyse.REGISTERED, config_round3.json, the C3 file, the reference table of
NN and results/112_round3_stats/passmarks_v3.md. Each line: what is compared, the value in the
text, the value in the code or file, and "equal" or "DIFFERS". Reads no orbit; ids are not read.
    .env/bin/python -B notes/16_support_repairs/rp09_text_against_code.py
"""
import json
import pathlib
import re
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "110_round3_test"))
import r3_analyse as AN  # noqa: E402

text = (ROOT / "PROTOCOL_ROUND3.md").read_text()
cfg = json.loads((ROOT / "experiments/110_round3_test/config_round3.json").read_text())
body = text[:text.index("## Appendix A.")]
n_bad = 0


def line(what, a, b, ok=None):
    global n_bad
    ok = (a == b) if ok is None else ok
    n_bad += not ok
    print(f"{'equal  ' if ok else 'DIFFERS'} | {what} | text: {a} | code or file: {b}")


def sec(a, b):
    return body[body.index(a):body.index(b)]


# ---- 7.3: the thirteen bars -------------------------------------------------------------------
t73 = sec("### 7.3 The thirteen deciding bars", "### 7.4")
PHRASE = {"share of near pairs right of P minus that of C0": "diff_P_C0", "abs(median x) of P": "abs_median_x_P",
          "half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits": "ratio_half_width_x_P_to_radii",
          "half width of x of P": "half_width_x_P", "balanced accuracy of (c) at rho = 1e-3": "ba_ref_P"}
bars = {}
for d in AN.REGISTERED.values():
    for b in d["bars"] + ([d["orbit_level_bar"]] if d.get("orbit_level_bar") else []):
        bars[b["id"]] = b
rows = [r for r in t73.splitlines() if re.match(r"\| (A|D|C2-|L|H|U)\d", r)]
line("7.3: number of rows of the bar table", len(rows), len(bars))
for r in rows:
    c = [x.strip() for x in r.strip("|").split("|")]
    bid, set_, kind, words = c[0], c[1].replace("set ", ""), c[2], c[3]
    b = bars[bid]
    stat = next(v for k, v in PHRASE.items() if k in words)
    if bid == "D3":
        stat, op, val = "ratio_half_width_x_P_to_radii", "<=", 0.80
    else:
        m = re.search(r"at (least|most) \+?([0-9.]+)", words)
        op, val = (">=" if m.group(1) == "least" else "<="), float(m.group(2))
    role = {"second": "second", "size": "level", "orbit-level": "orbit-level"}[kind]
    owner = next(k for k, d in AN.REGISTERED.items() if b in d["bars"] or b is d.get("orbit_level_bar"))
    line(f"7.3 bar {bid}: set, kind, statistic, direction, threshold", (set_, role, stat, op, val), (owner, b["role"], b["statistic"], b["op"], float(b["value"])))
line("7.3 A3: reference distance 1e-3", 1e-3, AN.REGISTERED["A"]["reference_rho"])
line("7.3 U2: spread of the radii of at least 0.5 decades", 0.5, AN.REGISTERED["U"]["min_spread_for_second_bar"])

# ---- 7.6: when a set is uninformative -----------------------------------------------------------
t76 = sec("### 7.6 When a set is uninformative", "### 7.7")
r = next(x for x in t76.splitlines() if x.startswith("| in-scope orbits scored, fewer than"))
vals = [int(x) for x in re.findall(r"\| (\d+)", r)]
line("7.6: least number of in-scope orbits scored (A, D, C2, L, H, U)", vals, [AN.REGISTERED[k]["min_in_scope"] for k in ("A", "D", "C2", "L", "H", "U")])
line("7.6: radii outside the ladder, more than 1/3", "1/3" in t76, abs(AN.MAX_SHARE_OUTSIDE_LADDER - 1 / 3) < 1e-12)
line("7.6: technical failures, more than 10 %", "10 %" in t76, AN.MAX_SHARE_TECHNICAL == 0.10)
u = AN.REGISTERED["U"]
line("7.6 U: radii inside the ladder fewer than 30; share above 0.1 at the top rung 0.562 on more than 10 %",
     (30, 0.1, 0.562, "10 %"), (u["min_inside_ladder"], u["top_rung_rule"]["share_above"], cfg["sets"]["U"]["rho_ladder"][-1], f"{u['top_rung_rule']['max_share_of_orbits']:.0%}".replace("%", " %")))
m = re.search(r"fewer than 20 in-scope orbits \(15 in L, H and U\)", t76)
line("7.6: smallest class of the orbit-level outcome 20 (15 in L, H, U)", bool(m), [AN.REGISTERED[k]["min_class"] for k in ("A", "D", "C2", "L", "H", "U")] == [20, 20, 20, 15, 15, 15])
t78 = sec("### 7.8", "### 7.9")
sm = u["second_measurement"]
line("7.8 U: 12 orbits, at least 8, median change at most 0.1 decades", all(s in t78 for s in ("12 orbits", "at least 8 orbits", "at most 0.1 decades")),
     (sm["planned_orbits"], sm["min_scored"], sm["max_abs_median_change"]) == (12, 8, 0.1))
line("7.8 D: uninformative with fewer than 20 scored orbits", "fewer than 20 scored orbits" in t78, AN.REGISTERED["D"]["horizon"]["min_pairs"] == 20)
t77 = sec("### 7.7", "### 7.8")
line("7.7: more than 5 % without a finite radius; the bars on x named", "more than 5 %" in t77 and "(A2, D1, D2, D3, C2-1, L1, H1, U1)" in t77,
     AN.MAX_SHARE_NO_RADIUS == 0.05 and sorted(b["id"] for b in bars.values() if b["statistic"] in AN.X_STATISTICS) == sorted(["A2", "D1", "D2", "D3", "C2-1", "L1", "H1", "U1"]))
line("7.7: 32 planned neighbours on every rung, any missing one is a failure", "(32 on every rung)" in t77, AN.NEIGHBOURS_PER_RUNG == 32 and AN.MIN_NEIGHBOURS_SHARE == 1.0)
t75 = sec("### 7.5 Intervals", "### 7.6")
line("7.5: 10,000 resamples, seeds [20261231, 1], [20261231, 2], shuffles [20261231, 3], 2,000; 4 x 4 cells",
     all(s in t75 for s in ("10,000 bootstrap resamples", "[20261231, 1]", "[20261231, 2]", "[20261231, 3]", "[20261231, 10,", "[20261231, 4, c]", "16 cells")),
     (AN.N_BOOT, AN.SEED, AN.N_PERM, AN.CELLS_PER_SIDE) == (10000, 20261231, 2000, 4))
t710 = sec("### 7.10", "### 7.11")
line("7.10: qualification when more than a quarter flagged", "more than a quarter" in t710, AN.REGISTERED["H"]["large_displacement_qualifier"] == 0.25 == AN.REGISTERED["U"]["large_displacement_qualifier"])

# ---- section 4: scope ---------------------------------------------------------------------------
t4 = sec("## 4. The scope condition", "## 5.")
line("4: angles at least 0.003 from 0 and 1/2; at least 20 turns with N = 2,000; lines of order 4 or less",
     all(s in t4 for s in ("at least 0.003 away", ">= 20 for both j", "N = 2,000", "order 4 or less")),
     (cfg["scope"]["min_angle_distance_from_0_and_half"], cfg["scope"]["min_turns_in_horizon"], cfg["scope"]["max_line_order"]) == (0.003, 20, 4))

# ---- section 6: sets ------------------------------------------------------------------------------
S = cfg["sets"]
t61 = sec("### 6.1", "### 6.2")
tab = {re.match(r"\| (set )?(\w+) \|", x).group(2): x for x in t61.splitlines() if re.match(r"\| (set )?(A|D|C2|L|H|U) \|", x)}
for k in ("A", "D", "C2", "L", "H", "U"):
    m = re.search(r"(\d+) rungs, ([0-9.e-]+) to ([0-9.e-]+)", tab[k])
    lad = S[k]["rho_ladder"]
    line(f"6.1 set {k}: number of rungs and the two ends of the ladder", (int(m.group(1)), float(m.group(2)), float(m.group(3))), (len(lad), lad[0], lad[-1]))
    line(f"6.1 set {k}: 32 neighbours, 2,000 periods", (32, 2000), (S[k]["n_neighbours"], S[k]["horizon"]["n_periods"]))
t62, t63, t64, t65, t66, t67 = (sec(f"### 6.{i}", f"### 6.{i + 1}") for i in range(2, 8))
line("6.2 A: 223 orbits; st2 15, st3 32, st4 96, un3 16, un4 32, un5 32; seed 20261227; at least 3 grid steps",
     all(s in t62 for s in ("223 orbits", "(st2, 15 orbits)", "(st3, 32)", "(st4, 96)", "(un3, 16)", "(un4, 32)", "(un5, 32)", "seed 20261227", "at least 3 grid steps")),
     (S["A"]["orbits_per_stratum"], S["A"]["seed"], S["A"]["guard_grid_steps"], S["A"]["spacing_grid_steps"]) == ({"st2": 15, "st3": 32, "st4": 96, "un3": 16, "un4": 32, "un5": 32}, 20261227, 3, 3))
line("6.2 A: stream text", "`liliao_large:nonhier135445:round3`" in t62, S["A"]["stream_text"] == "liliao_large:nonhier135445:round3")
line("6.3 D: quotas 96 in scope and 32 short-horizon; no search limit; second measurement 8,000 (read at 4,000)",
     all(s in t63 for s in ("96 in scope, 32 short-horizon", "No search limit", "8,000 periods (read also at 4,000)")),
     (S["D"]["quota"], S["D"].get("search_limits"), S["D"]["second_measurement"]["n_periods"], S["D"]["second_measurement"]["mid"]) == ({"in_scope": 96, "short_horizon": 32}, None, 8000, 4000))
line("6.4 C2: seed 20261229; the earliest 1,024; quota 96 in scope; positions 435 and 765",
     all(s in t64 for s in ("seed 20261229", "earliest 1,024", "one quota: 96 in scope", "positions 435 and 765")),
     (S["C2"]["draw"]["seed"], S["C2"]["draw"]["list_max"], S["C2"]["quota"], S["C2"]["candidates_named_in_files_under_data"]["draw_positions"]) == (20261229, 1024, {"in_scope": 96}, [435, 765]))
line("6.5 L: 480 candidates; quotas 64 and 16; search limit 21; band of beta 0.08 to 0.12; 227 exclusion entries",
     all(s in t65 for s in ("480 candidates", "64 in scope, 16 linearly unstable", "search limit 21", "0.08 to 0.12", "227 entries")),
     (S["L"]["n_candidates_expected"], S["L"]["quota"], S["L"]["search_limits"], S["L"]["strata"]["beta_band"]) == (480, {"in_scope": 64, "linearly_unstable": 16}, {"linearly_unstable": 21}, [0.08, 0.12]))
line("6.6 H: 1,200 candidates; quota 64 in scope; search limit 0; at most 16; bands of X 1, 1.5, 2.5, 4, 8; 82 exclusion entries",
     all(s in t66 for s in ("1,200 candidates", "quota 64 in scope", "search limit 0", "at most 16", "1 to 1.5, 1.5 to 2.5, 2.5 to 4, 4 to 8", "82 entries")),
     (S["H"]["n_candidates_expected"], S["H"]["quota"], S["H"]["search_limits"], S["H"]["strata"]["X_band_edges"]) == (1200, {"in_scope": 64, "linearly_unstable": 16}, {"linearly_unstable": 0}, [1.0, 1.5, 2.5, 4.0, 8.0]))
line("6.7 U: 600 candidates; quotas 64 and 16; search limit 208; bands of X 3, 4, 5.5, 7, 9; the 12 earliest in-scope orbits to 8,000 periods",
     all(s in t67 for s in ("600 candidates", "64 in scope, 16 linearly unstable", "search limit 208", "3 to 4, 4 to 5.5, 5.5 to 7, 7 to 9", "The 12 earliest in-scope orbits", "8,000 periods (read also at 2,000 and 4,000)")),
     (S["U"]["n_candidates_expected"], S["U"]["quota"], S["U"]["search_limits"], S["U"]["strata"]["X_band_edges"], S["U"]["second_measurement"]["first_n"], S["U"]["second_measurement"]["horizons"]) ==
     (600, {"in_scope": 64, "linearly_unstable": 16}, {"linearly_unstable": 208}, [3.0, 4.0, 5.5, 7.0, 9.0], 12, [2000, 4000, 8000]))

# ---- section 3: constants, C3, NN ------------------------------------------------------------------
t3 = sec("## 3. The rule and the candidates", "## 4.")
c = cfg["candidates"]
line("3.3/3.4: f_1 = f_2 = 0.25, f_3 = 0.5, f_4 = 1; 128 directions of seed [20261228, 1]; C_E = 1.41; 180 unit vectors; 1e-6; 1e-4; 8 turning points",
     all(s in t3 for s in ("f_1 = f_2 = 0.25, f_3 = 0.5, f_4 = 1", "default_rng([20261228, 1]).standard_normal((128, 4))", "C_E = 1.41", "180 unit vectors", "below 1e-6 times", "within 1e-4", "more than 8 turning points")),
     (c["comparator_C2_rho_geo"]["f1_f2"], c["comparator_C2_rho_geo"]["f3"], c["comparator_C2_rho_geo"]["f4"], c["comparator_C2_rho_geo"]["n_directions"], c["comparator_C2_rho_geo"]["direction_seed"],
      c["primary_P"]["C_E"], c["primary_P"]["n_shape_directions"], c["primary_P"]["turning_point_floor"], c["primary_P"]["eigenvalue_tolerance"], c["primary_P"]["turning_points_reported_apart_above"]) ==
     (0.25, 0.5, 1.0, 128, [20261228, 1], 1.41, 180, 1e-6, 1e-4, 8))
line("3.7: PN = min(rho_geo, 5.12 x N3); rho_cov x 0.637; 512 directions of seed [20261227, 1]; a L^b with 10^(-1.848417) and -1.68",
     all(s in t3 for s in ("5.12 x N3", "rho_cov x 0.637", "512 directions of seed [20261227, 1]", "10^(-1.848417) x L^(-1.68)")),
     (c["reported_no_bar"]["PN"]["C_N"], c["reported_no_bar"]["rho_cov_c"]["constant"], c["reported_no_bar"]["rho_cov_c"]["n_directions"], c["reported_no_bar"]["rho_cov_c"]["direction_seed"],
      round(c["reported_no_bar"]["aLb"]["log10_a"], 6), c["reported_no_bar"]["aLb"]["b"]) == (5.12, 0.637, 512, [20261227, 1], -1.848417, -1.68))
c3 = json.loads((ROOT / c["comparator_C3"]["file"]).read_text())["radii"]
t36 = sec("### 3.6 Comparators", "### 3.7")
for k, name in (("A", "A"), ("D", "D"), ("C2", "set C2"), ("L", "L"), ("H", "H"), ("U", "U")):
    r = next(x for x in t36.splitlines() if x.startswith(f"| {name} |"))
    cells = [x.strip() for x in r.strip("|").split("|")]
    line(f"3.6 C3 of set {k}: number of development orbits and radius (4 digits)", (int(cells[2]), float(cells[3])),
         (c3[k]["n_orbits"], float(f"{c3[k]['C3']:.4g}")))
    line(f"3.6 C3 of set {k}: the number in r3_analyse.REGISTERED equals the file", AN.REGISTERED[k]["c3"], c3[k]["C3"])
nn = json.loads((ROOT / c["reported_no_bar"]["NN"]["file"]).read_text())
m = re.search(r"\(on the manifest; (\d+), (\d+) and (\d+) development orbits\)", t3)
line("3.7 NN: 137, 48 and 77 development orbits; far above 10 grid steps", [int(x) for x in m.groups()] + [10], [len(nn["sets"][k]["orbits"]) for k in ("A", "D", "C2")] + [nn["far_above_grid_steps"]])
t1010 = sec("**10.10 ", "**10.11 ")
loo = {k: nn["sets"][k]["leave_one_out_on_the_development_orbits"] for k in nn["sets"]}
line("10.10: half width of x, NN against P: 0.081 / 0.122 (roadmap_case1), 0.168 / 0.139 (roadmap_case2; one radius 0.432), 0.537 / 0.187 (opened)",
     all(s in t1010 for s in ("0.081 against 0.122", "0.168 against 0.139", "one radius: 0.432", "0.537 against 0.187")),
     [round(loo[k][f], 3) for k in ("D", "C2", "A") for f in ("half_width_of_x_NN", "half_width_of_x_P")] + [round(loo["C2"]["half_width_of_x_one_radius"], 3)] == [0.081, 0.122, 0.168, 0.139, 0.537, 0.187, 0.432])

# ---- 7.3, 7.4, 7.11: probabilities against passmarks_v3.md ---------------------------------------
pm = (ROOT / "results/112_round3_stats/passmarks_v3.md").read_text()


def prow(model, draw, who):
    r = next(x for x in pm.splitlines() if x.startswith(f"| {model}") and f"| {draw} | {who} |" in x)
    return [float(x) for x in r.strip("|").split("|")[3:9]]          # D1, D2, D3, D1 and D2, all three, median ratio


MOD = {"stored": "stored rungs and shares", "i": "test ladder, model of step 4", "ii": "test ladder, centres refitted"}
WHO = {"P": "P", "P shuffled among the orbits": "P shuffled", "C0, one refitted radius": "C0 in the place of P", "C3, the fixed radius 0.1334": "C3 in the place of P"}
for label, who in WHO.items():
    r = next(x for x in t73.splitlines() if x.startswith(f"| {label} |"))
    got = [tuple(float(v) for v in x.split("/")) for x in [y.strip() for y in r.strip("|").split("|")[1:]]]
    want = [(prow(MOD["i"], "plain", who)[3], prow(MOD["i"], "two-stage", who)[3]), (prow(MOD["ii"], "plain", who)[3], prow(MOD["ii"], "two-stage", who)[3]),
            (prow(MOD["stored"], "plain", who)[4], prow(MOD["stored"], "two-stage", who)[4]), (prow(MOD["i"], "plain", who)[4], prow(MOD["i"], "two-stage", who)[4]),
            (prow(MOD["ii"], "plain", who)[4], prow(MOD["ii"], "two-stage", who)[4])]
    line(f"7.3, set D on the test ladder, row '{label}' (five pairs)", got, want)
for bid, col in (("D1", 0), ("D2", 1), ("D3", 2)):
    r = next(x for x in rows if x.startswith(f"| {bid} |"))
    got = tuple(float(v) for v in r.strip("|").split("|")[5].split("/"))
    line(f"7.3 bar {bid}: probability plain / two-stage (stored ladder)", got, (prow(MOD["stored"], "plain", "P")[col], prow(MOD["stored"], "two-stage", "P")[col]))
t711 = sec("### 7.11 Multiplicity", "## 8.")
allb = dict(re.findall(r"\| (A|D \([^|]*\)|C2|L \([^|]*\)|H) \| ([0-9.]+) \|", pm[pm.index("## All bars of a set"):]))
line("7.11: A 0.954; D 0.851 to 0.878; C2 0.912; L 0.718 to 0.957; H 1.000; all eleven 0.53 to 0.73",
     all(s in t711 for s in ("0.954 (A)", "0.851 to 0.878 (D", "0.912 (set C2)", "0.718 to 0.957 (L)", "1.000 (H)", "0.53 to 0.73", "0.27 to 0.47")),
     (allb["A"], min(v for k, v in allb.items() if k.startswith("D")), max(v for k, v in allb.items() if k.startswith("D")), allb["C2"],
      min(v for k, v in allb.items() if k.startswith("L")), max(v for k, v in allb.items() if k.startswith("L")), allb["H"]) == ("0.954", "0.851", "0.878", "0.912", "0.718", "0.957", "1.000")
     and "0.532 to 0.730" in pm)
print(f"\nlines that differ: {n_bad}")
