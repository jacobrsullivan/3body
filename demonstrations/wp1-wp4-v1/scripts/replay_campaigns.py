#!/usr/bin/env python
"""Re-execute the frozen WP1-WP4 campaigns without touching frozen evidence.

Every computation is run by the campaign's own script from a clean checkout,
but its outputs go to --out, never into validation-external/.  Holdout and
theorem stages verify the frozen lock themselves before they run.  Host-identity
guards are relaxed through portable_run.py unless --strict-runtime is given.
Some stages run in temporary clones: WP1Q-v1 at its release tag (its lock does
not verify at later commits), the two native catalogue generators, which require
that external comparison data be absent, and the CR3BP catalogue evaluations,
which refuse to overwrite existing results.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

THREAD_ENV = {
    k: "1"
    for k in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
        "NUMBA_NUM_THREADS",
    )
}


def split_jobs(
    R: Path,
    O: Path,
    name: str,
    lock: str,
    run: list,
    ev: list,
    extra=lambda s: [],
    run_dir="scripts",
    ev_script=None,
):
    c = R / "validation-external" / name
    jobs = {}
    for s in ("development", "calibration", "holdout"):
        o = O / name
        lk = ["--lock", str(c / "reports" / lock)] if s == "holdout" else []
        base = [
            "--spec",
            str(c / "qualification_spec.json"),
            "--corpus",
            str(c / "data/qualification_corpus.json"),
        ]
        jobs[f"{name}:{s}"] = [
            [
                str(c / run_dir / "run_qualification.py"),
                *base,
                *run,
                *extra(s),
                "--split",
                s,
                "--output",
                str(o / f"{s}.json"),
                *lk,
            ],
            [
                str(ev_script or c / "scripts/evaluate_qualification.py"),
                *base,
                *ev,
                "--results",
                str(o / f"{s}.json"),
                "--output",
                str(o / f"{s}_evaluation.json"),
                *lk,
            ],
        ]
    return jobs


def build_jobs(R: Path, O: Path, pdf: Path, workers: int) -> dict:
    V = R / "validation-external"
    J: dict[str, list] = {}
    # --- WP1 -------------------------------------------------------------
    c = V / "wp1-validation"
    q = c / "data/qualification"
    for s in ("development", "calibration", "holdout"):
        o = O / "wp1-validation"
        f = lambda k: str(o / f"{s}_{k}")
        b = [
            "--spec",
            str(c / "qualification_spec.json"),
            "--corpus",
            str(q / "corpus.parquet"),
            "--split",
            s,
        ]
        w = ["--workers", "2"]
        J[f"wp1-validation:{s}"] = [
            [
                str(c / "scripts/run_qualification_float64.py"),
                *b,
                *w,
                "--output",
                f("float64.csv"),
            ],
            [
                str(c / "scripts/run_qualification_oracle.py"),
                *b,
                "--output",
                f("oracle.csv"),
            ],
            [
                str(c / "scripts/run_qualification_stability.py"),
                *b,
                *w,
                "--output",
                f("stability.csv"),
            ],
            [
                str(c / "scripts/run_qualification_reconstruction.py"),
                *b,
                *w,
                "--float64-results",
                f("float64.csv"),
                "--output",
                f("reconstruction.csv"),
            ],
            [
                str(c / "scripts/evaluate_qualification.py"),
                "--spec",
                str(c / "qualification_spec.json"),
                "--corpus-manifest",
                str(q / "corpus_manifest.json"),
                "--split",
                s,
                "--float64",
                f("float64.csv"),
                "--oracle",
                f("oracle.csv"),
                "--stability",
                f("stability.csv"),
                "--reconstruction",
                f("reconstruction.csv"),
                "--output",
                f("evaluation.json"),
                *(
                    ["--lock", str(c / "reports/wp1_qualification_lock.json")]
                    if s == "holdout"
                    else []
                ),
            ],
        ]
    J.update(
        split_jobs(
            R, O, "wp1-n3bp-validation", "wp1_n3bp_qualification_lock.json", [], []
        )
    )
    c = V / "wp1-catalogue-n3bp-validation"
    J["wp1-catalogue-n3bp-validation:generate"] = [
        [
            str(c / "scripts/generate_candidate.py"),
            "--spec",
            str(c / "qualification_spec.json"),
            "--workers",
            str(workers),
            "--output",
            str(O / c.name / "native_catalogue.json"),
        ]
    ]
    J.update(
        split_jobs(
            R,
            O,
            c.name,
            "wp1_cat_n3bp_v1_qualification_lock.json",
            [
                "--catalogue",
                str(c / "data/native_catalogue.json"),
                "--candidate-lock",
                str(c / "reports/wp1_cat_n3bp_v1_candidate_lock.json"),
                "--workers",
                "2",
            ],
            [],
        )
    )
    c = V / "wp1-residual-map-v1"
    J["wp1-residual-map-v1:execute"] = [
        [
            str(c / "scripts/run_qualification.py"),
            "--spec",
            str(c / "qualification_spec.json"),
            "--catalogue",
            str(V / "wp1-catalogue-n3bp-validation/data/native_catalogue.json"),
            "--lock",
            str(c / "reports/wp1_residual_map_v1_qualification_lock.json"),
            "--map-output",
            str(O / c.name / "residual_structure_map.json"),
            "--output",
            str(O / c.name / "qualification_results.json"),
        ]
    ]
    # --- WP2 -------------------------------------------------------------
    n3 = [
        "--n3bp-corpus",
        str(V / "wp1-n3bp-validation/data/qualification_corpus.json"),
    ]
    J.update(
        split_jobs(
            R,
            O,
            "wp2-ks-validation",
            "wp2_ks_qualification_lock.json",
            [],
            [],
            run_dir="evaluation",
        )
    )
    J.update(
        split_jobs(
            R, O, "wp2-multi-validation", "wp2_multi_v1_qualification_lock.json", n3, []
        )
    )
    J.update(
        split_jobs(
            R,
            O,
            "wp2-threebody-validation",
            "wp2_threebody_qualification_lock.json",
            [],
            [],
        )
    )
    sp = V / "wp3-spatial-validation-v2"
    spx = lambda s: [
        "--spatial-corpus",
        str(sp / "data/qualification_corpus.json"),
        "--spatial-results",
        str(sp / f"results/{s}.json"),
    ]
    J.update(
        split_jobs(
            R,
            O,
            "wp2-threebody-flow-validation",
            "wp2_threebody_flow_qualification_lock.json",
            [],
            [],
            spx,
        )
    )
    J.update(
        split_jobs(
            R, O, "wp2-up-validation", "wp2_up_qualification_lock.json", [], [], spx
        )
    )
    J.update(
        split_jobs(
            R,
            O,
            "wp2-up-validation-v2",
            "wp2_up_v2_qualification_lock.json",
            [],
            [],
            spx,
        )
    )
    c = V / "wp2-so3-leaf-v1"
    J["wp2-so3-leaf-v1:execute"] = [
        [
            str(V / "successor_qualification.py"),
            "execute",
            "--spec",
            str(c / "qualification_spec.json"),
            "--spec-lock",
            str(c / "reports/wp2_so3_leaf_v1_specification_lock.json"),
            "--source-manifest",
            str(c / "sources/manifest.json"),
            "--proof",
            str(c / "proof/WP2-SO3-LEAF-v1-proof.md"),
            "--lock",
            str(c / "reports/wp2_so3_leaf_v1_qualification_lock.json"),
            "--source",
            f"ciftci-waalkens-2010={pdf}/ciftci-waalkens-2010.pdf",
            "--source",
            f"moeckel-montgomery-2012={pdf}/moeckel-montgomery-2012.pdf",
            "--output",
            str(O / c.name / "qualification_results.json"),
        ]
    ]
    # --- WP3 -------------------------------------------------------------
    J.update(
        split_jobs(
            R,
            O,
            "wp3-spatial-validation-v2",
            "wp3_spatial_v2_qualification_lock.json",
            ["--selected-rows", str(sp / "sources/brutus_selected_rows.txt")],
            [],
            ev_script=V / "wp3-spatial-validation/scripts/evaluate_qualification.py",
        )
    )
    c = V / "wp3-multi-candidate-v1"
    a = [
        "--spec",
        str(c / "search_spec.json"),
        "--corpus",
        str(c / "data/search_corpus.json"),
        "--commitments",
        str(V / "wp3-v2-exploration/sealed/publication_holdout_commitments.json"),
        "--lock",
        str(c / "reports/wp3_multi_v1_search_lock.json"),
    ]
    r = str(O / c.name / "search_results.json")
    J["wp3-multi-candidate-v1:execute"] = [
        [
            str(c / "scripts/run_search.py"),
            *a,
            "--source-corpus",
            str(V / "wp3-v2-exploration/data/exploration_corpus.json"),
            "--spatial-corpus",
            str(sp / "data/qualification_corpus.json"),
            "--spatial-development",
            str(sp / "results/development.json"),
            "--spatial-calibration",
            str(sp / "results/calibration.json"),
            "--wp1-catalogue",
            str(V / "wp1-catalogue-n3bp-validation/data/native_catalogue.json"),
            "--output",
            r,
        ],
        [
            str(c / "scripts/evaluate_publication_gate.py"),
            *a,
            "--results",
            r,
            "--output",
            str(O / c.name / "publication_gate.json"),
        ],
    ]
    c = V / "wp3-multi-candidate-v2"
    a = [
        "--spec",
        str(c / "search_spec.json"),
        "--corpus",
        str(V / "wp3-multi-candidate-v1/data/search_corpus.json"),
        "--commitments",
        str(V / "wp3-v2-exploration/sealed/publication_holdout_commitments.json"),
        "--lock",
        str(c / "reports/wp3_multi_v2_search_lock.json"),
    ]
    r = str(O / c.name / "search_results.json")
    J["wp3-multi-candidate-v2:execute"] = [
        [
            str(c / "scripts/run_search.py"),
            *a,
            "--spatial-corpus",
            str(sp / "data/qualification_corpus.json"),
            "--spatial-development",
            str(sp / "results/development.json"),
            "--spatial-calibration",
            str(sp / "results/calibration.json"),
            "--wp1-catalogue",
            str(V / "wp1-catalogue-n3bp-validation/data/native_catalogue.json"),
            "--output",
            r,
        ],
        [
            str(c / "scripts/evaluate_publication_gate.py"),
            *a,
            "--results",
            r,
            "--output",
            str(O / c.name / "publication_gate.json"),
        ],
    ]
    c = V / "wp3-multi-candidate-v2-known-quotient"
    a = [
        "--spec",
        str(c / "search_spec.json"),
        "--lock",
        str(c / "reports/wp3_multi_v2_kq_search_lock.json"),
    ]
    r = str(O / c.name / "search_results.json")
    J["wp3-multi-candidate-v2-known-quotient:execute"] = [
        [str(c / "scripts/run_search.py"), *a, "--output", r],
        [
            str(c / "scripts/evaluate_publication_gate.py"),
            *a,
            "--results",
            r,
            "--output",
            str(O / c.name / "publication_gate.json"),
        ],
    ]
    c = V / "wp3-multi-candidate-v2-resolution-v2"
    J["wp3-multi-candidate-v2-resolution-v2:execute"] = [
        [
            str(c / "scripts/run_resolution.py"),
            "--spec",
            str(c / "qualification_spec.json"),
            "--challenge-corpus",
            str(V / "wp3-multi-candidate-v2-resolution/data/challenge_corpus.json"),
            "--lock",
            str(c / "reports/wp3_multi_v2_resolution_v2_lock.json"),
            "--output",
            str(O / c.name / "resolution_results.json"),
        ]
    ]
    # --- WP4 -------------------------------------------------------------
    ts07, bw = f"{pdf}/tsygvintsev-2007.pdf", f"{pdf}/boucher-weil.pdf"
    c = V / "wp4-mr-ni-v2"
    J["wp4-mr-ni-v2:execute"] = [
        [
            str(c / "scripts/run_qualification.py"),
            "--spec",
            str(c / "qualification_spec.json"),
            "--source-manifest",
            str(c / "sources/manifest.json"),
            "--catalogue",
            str(V / "wp1-catalogue-n3bp-validation/data/native_catalogue.json"),
            "--tsygvintsev-pdf",
            ts07,
            "--boucher-weil-pdf",
            bw,
            "--lock",
            str(c / "reports/wp4_mr_v2_qualification_lock.json"),
            "--output",
            str(O / c.name / "qualification_results.json"),
        ]
    ]
    c = V / "wp4-mr-repl-v1"
    J["wp4-mr-repl-v1:execute"] = [
        [
            str(c / "scripts/run_qualification.py"),
            "--spec",
            str(c / "qualification_spec.json"),
            "--source-manifest",
            str(c / "sources/manifest.json"),
            "--proof",
            str(c / "proof/WP4-MR-REPL-v1-proof.md"),
            "--tsygvintsev-pdf",
            f"{pdf}/tsygvintsev-2001.pdf",
            "--boucher-weil-pdf",
            bw,
            "--morales-ramis-pdf",
            f"{pdf}/morales-ramis-2001.pdf",
            "--lock",
            str(c / "reports/wp4_mr_repl_v1_qualification_lock.json"),
            "--output",
            str(O / c.name / "qualification_results.json"),
        ]
    ]
    l2 = V / "wp4-lift-ni-v2"
    common = [
        "--marsden-weinstein-pdf",
        f"{pdf}/marsden-weinstein-1974.pdf",
        "--tsygvintsev-pdf",
        ts07,
        "--boucher-weil-pdf",
        bw,
        "--dullin-montgomery-pdf",
        f"{pdf}/dullin-montgomery-2025.pdf",
    ]
    J["wp4-lift-ni-v2:execute"] = [
        [
            str(l2 / "scripts/run_qualification.py"),
            "--spec",
            str(l2 / "qualification_spec.json"),
            "--source-manifest",
            str(l2 / "sources/manifest.json"),
            "--proof",
            str(l2 / "proof/WP4-LIFT-NI-v2-proof.md"),
            *common,
            "--lock",
            str(l2 / "reports/wp4_lift_ni_v2_qualification_lock.json"),
            "--output",
            str(O / l2.name / "qualification_results.json"),
        ]
    ]
    c = V / "wp4-lift-ni-v3"
    J["wp4-lift-ni-v3:execute"] = [
        [
            str(c / "scripts/run_qualification.py"),
            "--spec",
            str(c / "qualification_spec.json"),
            "--source-manifest",
            str(l2 / "sources/manifest.json"),
            "--proof-addendum",
            str(c / "proof/WP4-LIFT-NI-v3-addendum.md"),
            *common,
            "--lock",
            str(c / "reports/wp4_lift_ni_v3_qualification_lock.json"),
            "--output",
            str(O / c.name / "qualification_results.json"),
        ]
    ]
    return J


LONG = (
    "wp4-mr-repl-v1:execute",
    "wp3-spatial-validation-v2:development",
    "wp3-spatial-validation-v2:calibration",
    "wp3-spatial-validation-v2:holdout",
)
CAT = "validation-external/wp1-catalogue-validation"
CATN = "validation-external/wp1-catalogue-n3bp-validation"


def clone(R: Path, dest: Path, rev: str) -> Path:
    subprocess.run(
        ["git", "clone", "-q", "--shared", "--no-checkout", str(R), str(dest)],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(dest), "checkout", "-q", "--detach", rev], check=True
    )
    return dest


def head(R: Path) -> str:
    return subprocess.check_output(
        ["git", "-C", str(R), "rev-parse", "HEAD"], text=True
    ).strip()


def isolated_jobs(R: Path, O: Path, T: Path, pdf: Path, workers: int) -> dict:
    """name -> (repo used, commands)"""
    out = {}
    tag = clone(R, T / "wp1-tag", "v0.1.0-wp1")
    for k, v in build_jobs(tag, O, pdf, workers).items():
        if k.startswith("wp1-validation:"):
            if k.endswith("holdout"):
                c = tag / "validation-external/wp1-validation"
                v = [
                    [
                        str(c / "scripts/verify_qualification_lock.py"),
                        "--repo-root",
                        str(tag),
                        "--lock",
                        str(c / "reports/wp1_qualification_lock.json"),
                        "--corpus-manifest",
                        str(c / "data/qualification/corpus_manifest.json"),
                    ],
                    *v,
                ]
            out["wp1-validation@v0.1.0-wp1:" + k.split(":")[1]] = (
                tag,
                [
                    [
                        (
                            x.replace("/wp1-validation/", "/wp1-validation@v0.1.0-wp1/")
                            if x.startswith(str(O))
                            else x
                        )
                        for x in cmd
                    ]
                    for cmd in v
                ],
            )
    gen = clone(R, T / "source-free", head(R))
    for f in [
        gen / CATN / "data/qualification_corpus.json",
        *(gen / CATN / "results").glob("*.json"),
        gen / CATN / "sources/sjtu_mass_patch.txt",
    ]:
        f.unlink(missing_ok=True)
    out["wp1-catalogue-n3bp-validation:generate"] = (
        gen,
        build_jobs(gen, O, pdf, workers)["wp1-catalogue-n3bp-validation:generate"],
    )
    cat = clone(R, T / "cr3bp-catalogue", head(R))
    for f in [*(cat / CAT / "data").iterdir(), *(cat / CAT / "results").iterdir()]:
        f.unlink()
    out["wp1-catalogue-validation:generate"] = (
        cat,
        [
            ["-m", "src.python.wp1_catalogue_v1.cli", x]
            for x in ("build-corpus", "generate")
        ],
    )
    # The three JPL evaluations need the frozen lock and catalogue but refuse to
    # overwrite results, so they get a clone without the old evaluation files.
    ev = clone(R, T / "cr3bp-evaluation", head(R))
    for pattern in ("*_evaluation.json", "*_matches.csv"):
        for f in (ev / CAT / "results").glob(pattern):
            f.unlink()
    out["wp1-catalogue-validation:evaluate"] = (
        ev,
        [
            ["-m", "src.python.wp1_catalogue_v1.cli", *x]
            for x in (
                ("verify-lock",),
                ("evaluate", "development"),
                ("evaluate", "calibration"),
                ("evaluate", "holdout"),
            )
        ],
    )
    return out


def run_job(name: str, commands: list, R: Path, O: Path, strict: bool = False) -> dict:
    V = R / "validation-external"
    camp = V / name.split(":")[0].split("@")[0]
    env = dict(
        os.environ,
        **THREAD_ENV,
        PYTHONDONTWRITEBYTECODE="1",
        MPLBACKEND="Agg",
        MPLCONFIGDIR=str(O / ".mpl"),
        PYTHONPATH=os.pathsep.join(
            map(str, (R, V, camp / "scripts", camp / "evaluation"))
        ),
    )
    log = O / "logs" / (name.replace(":", "__") + ".log")
    log.parent.mkdir(parents=True, exist_ok=True)
    (O / name.split(":")[0]).mkdir(parents=True, exist_ok=True)
    report = O / name.split(":")[0] / (name.split(":")[1] + "_portable_runtime.json")
    env["PORTABLE_REPORT"] = str(report)
    wrap = [] if strict else [str(Path(__file__).with_name("portable_run.py"))]
    start, rcs = time.perf_counter(), []
    with log.open("w") as h:
        for cmd in commands:
            h.write("$ python " + " ".join(cmd) + "\n")
            h.flush()
            w = [] if cmd[0] == "-m" else wrap
            rc = subprocess.run(
                [sys.executable, *w, *cmd],
                cwd=R,
                env=env,
                stdout=h,
                stderr=subprocess.STDOUT,
            ).returncode
            rcs.append(rc)
            if rc:
                break
    if name == "wp1-catalogue-validation:generate" and not any(rcs):
        for f in [*(R / CAT / "data").iterdir(), *(R / CAT / "results").iterdir()]:
            shutil.copy2(f, O / "wp1-catalogue-validation" / f.name)
    if name == "wp1-catalogue-validation:evaluate" and not any(rcs):
        for pattern in ("*_evaluation.json", "*_matches.csv"):
            for f in (R / CAT / "results").glob(pattern):
                shutil.copy2(f, O / "wp1-catalogue-validation" / f.name)
    return {
        "job": name,
        "return_codes": rcs,
        "ok": not any(rcs),
        "seconds": round(time.perf_counter() - start, 1),
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    p.add_argument(
        "--out",
        help="default: build/wp1-wp4-replay (some stages require a path inside the repo)",
    )
    p.add_argument(
        "--strict-runtime",
        action="store_true",
        help="keep the frozen host-identity guards",
    )
    p.add_argument(
        "--pdf-dir",
        required=True,
        help="directory holding the hash-pinned source papers",
    )
    p.add_argument("--jobs", type=int, default=6)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--only", nargs="*", default=None, help="job-name prefixes")
    a = p.parse_args()
    R, O = (
        Path(a.repo).resolve(),
        Path(a.out or Path(a.repo) / "build/wp1-wp4-replay").resolve(),
    )
    O.mkdir(parents=True, exist_ok=True)
    if not O.is_relative_to(R):
        p.error("--out must be inside the repository (build/ is git-ignored)")
    pdf, summary = Path(a.pdf_dir).resolve(), []
    with tempfile.TemporaryDirectory(prefix="wp1-wp4-replay-") as tmp:
        jobs = {k: (R, v) for k, v in build_jobs(R, O, pdf, a.workers).items()}
        jobs.pop("wp1-validation:holdout")  # lock verifies only at the tag
        jobs.update(isolated_jobs(R, O, Path(tmp).resolve(), pdf, a.workers))
        if a.only:
            unmatched = [x for x in a.only if not any(k.startswith(x) for k in jobs)]
            if unmatched:
                p.error(
                    f"--only matched no stage for {unmatched}; stages are {sorted(jobs)}"
                )
            jobs = {
                k: v for k, v in jobs.items() if any(k.startswith(x) for x in a.only)
            }
        order = sorted(jobs, key=lambda k: (k not in LONG, k))
        with cf.ThreadPoolExecutor(a.jobs) as ex:
            futures = [
                ex.submit(run_job, k, jobs[k][1], jobs[k][0], O, a.strict_runtime)
                for k in order
            ]
            for f in cf.as_completed(futures):
                r = f.result()
                summary.append(r)
                print(
                    ("ok  " if r["ok"] else "FAIL"),
                    f"{r['seconds']:8.1f}s",
                    r["job"],
                    flush=True,
                )
    summary.sort(key=lambda r: r["job"])
    (O / "replay_summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    return 0 if all(r["ok"] for r in summary) else 1


if __name__ == "__main__":
    raise SystemExit(main())
