"""Item 4, side check: the files outside results/110_round3_test that name a test orbit id were
all last written before the freeze (s4_order.py). What are they? For each: how many distinct ids
of the family it names, how many of them are entries of a selection.json, how many are selected
orbits; whether the file is on the freeze manifest. Read-only."""
import csv
import json
import re

from common import ROOT, SETS, TEST, write_out

FAMILY = {"A": (rb"liliao_large:nonhier135445:[0-9.]+_[0-9.]+", 135445), "D": (rb"liliao_large:roadmap_case1:[0-9.]+_[0-9.]+", 29150),
          "C2": (rb"liliao_large:roadmap_case2:[0-9.]+_[0-9.]+", 35895), "L": (rb"lag111-T[0-9]+", 480),
          "H": (rb"hier114-T[0-9]+", 1200), "U": (rb"hpro114-T[0-9]+", 600)}
entries, selected = {}, {}
for s in SETS:
    sel = json.loads((TEST / s / "selection.json").read_text())
    entries[s] = {e["id"].encode() for e in sel["entries"]}
    selected[s] = {e["id"].encode() for e in sel["entries"] if e["selected"]}
manifest = {l.split("  ", 1)[1] for l in (ROOT / "ROUND3_FREEZE_MANIFEST.txt").read_text().splitlines() if l.strip()}
rows = list(csv.DictReader(open(ROOT / "results/110_round3_test/recompute/a_seals_audit/s4_files_naming_ids_outside_110.tsv"), delimiter="\t"))
out = ["path\tmtime_utc\ton_manifest\tset\tdistinct_family_ids_named\tshare_of_family\tentries_of_selection_json_named\tselected_orbits_named"]
for r in rows:
    data = (ROOT / r["path"]).read_bytes()
    for s in r["sets_whose_ids_it_names"].split(","):
        pat, size = FAMILY[s]
        fam = set(re.findall(pat, data))
        out.append(f"{r['path']}\t{r['mtime_utc']}\t{r['path'] in manifest}\t{s}\t{len(fam)}\t{len(fam) / size:.3f}\t"
                   f"{len(fam & entries[s])}\t{len(fam & selected[s])}")
write_out("s4b_prefreeze_files_naming_ids.tsv", "\n".join(out) + "\n")
print("\n".join(out))
