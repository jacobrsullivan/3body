"""Cross-check the 1349 unequal-mass rows of the GitHub repository against an independent copy:
the TeX source of arXiv:1709.04775v1 (data/raw/liliao_planar/arxiv/arXiv-1709.04775v1.tar.gz).

Compares, per orbit label, the decimal STRINGS of v1, v2, T, T*, the integer L_f and the
free-group word. Writes crosscheck_arxiv.json next to this file. No network. Standard library.

Run:  python data/liliao_planar/crosscheck_arxiv.py
"""
import io
import json
import os
import re
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import loader  # noqa: E402

TARBALL = os.path.join(loader.RAW_DIR, "arxiv", "arXiv-1709.04775v1.tar.gz")
LABEL = re.compile(r"^\s*(I{1,2}\.[A-D])\$_\{(\d+)\}\^\{i\.c\.\}\$\(([\d.]+)\)\s*&(.*)$")


def tex_text():
    with tarfile.open(TARBALL, "r:gz") as tf:
        names = [m for m in tf.getmembers() if m.name.endswith(".tex")]
        if len(names) != 1:
            raise RuntimeError(f"expected one .tex file, found {[m.name for m in names]}")
        return io.TextIOWrapper(tf.extractfile(names[0]), encoding="utf-8", errors="replace").read()


def parse(tex):
    nums, words = {}, {}
    lines = tex.split("\n")
    i = 0
    while i < len(lines):
        m = LABEL.match(lines[i])
        if m:
            key = (m.group(1), int(m.group(2)), m.group(3))
            rest = m.group(4)
            cells = [c.strip() for c in rest.replace("\\\\", "").split("&")]
            if len(cells) == 5 and re.fullmatch(r"[\d.]+", cells[0]):
                # number row; the main-text Table 1 repeats a few rows of the supplement
                row = {"v1": cells[0], "v2": cells[1], "T": cells[2], "Tstar": cells[3], "Lf": int(cells[4])}
                if key in nums and nums[key] != row:
                    raise RuntimeError(f"conflicting number rows inside the TeX for {key}")
                nums[key] = row
            else:
                # word row, possibly continued on following lines that start with '&'
                w = rest
                while not re.search(r"[abAB]\s*\\\\\s*$", w) or (
                        i + 1 < len(lines) and lines[i + 1].lstrip().startswith("&")):
                    if i + 1 < len(lines) and lines[i + 1].lstrip().startswith("&"):
                        i += 1
                        w += lines[i]
                    else:
                        break
                word = re.sub(r"[^abAB]", "", w)
                if key in words and words[key] != word:
                    raise RuntimeError(f"conflicting words inside the TeX for {key}")
                words[key] = word
        i += 1
    return nums, words


def main():
    nums, words = parse(tex_text())
    recs = loader.load("unequal1349")
    out = {"n_repo": len(recs), "n_tex_number_rows": len(nums), "n_tex_word_rows": len(words),
           "missing_in_tex_numbers": [], "missing_in_tex_words": [],
           "number_differences": [], "word_differences": []}
    for r in recs:
        g, s = r["given"], r["ic_strings"]
        key = (g["class"], g["number"], s["m3"])
        if key not in nums:
            out["missing_in_tex_numbers"].append(r["id"])
        else:
            mine = {"v1": s["v1"], "v2": s["v2"], "T": s["T"],
                    "Tstar": g["scale_invariant_period_Tstar_str"], "Lf": g["word_length_Lf"]}
            if mine != nums[key]:
                out["number_differences"].append({"id": r["id"], "repo": mine, "arxiv_tex": nums[key]})
        if key not in words:
            out["missing_in_tex_words"].append(r["id"])
        elif words[key] != g["free_group_word"]:
            out["word_differences"].append({"id": r["id"], "repo": g["free_group_word"],
                                            "arxiv_tex": words[key], "Lf_table": g["word_length_Lf"],
                                            "len_repo": len(g["free_group_word"]), "len_tex": len(words[key])})
    repo_keys = {(r["given"]["class"], r["given"]["number"], r["ic_strings"]["m3"]) for r in recs}
    out["in_tex_not_in_repo"] = sorted(f"{k[0]}-{k[1]}({k[2]})" for k in (set(nums) | set(words)) - repo_keys)
    out["summary"] = {k: (len(v) if isinstance(v, list) else v) for k, v in out.items()}
    with open(os.path.join(HERE, "crosscheck_arxiv.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out["summary"], indent=1))
    for d in out["number_differences"][:10] + out["word_differences"][:10]:
        print(json.dumps(d)[:600])


if __name__ == "__main__":
    main()
