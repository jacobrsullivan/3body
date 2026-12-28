# Testing the WP1–WP4 results

This folder lets someone outside the project test whether the qualified WP1–WP4
results hold. **Start with [REPORT.md](REPORT.md)** for what was tested, what
was found and what remains open.

## Run it yourself

You need macOS on Apple silicon, `micromamba` and `git`. The replay was only
tested there. The independent checks are ordinary Python and should run
elsewhere, but that has not been tried. The `full` mode also needs `pdftotext`
(from `poppler`) and network access.

```bash
git clone https://github.com/jacobrsullivan/3body.git && cd 3body

# Environment A: the project's supported environment (Python 3.11)
export MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$HOME/micromamba}"
export MAMBA_BIN="$(/usr/bin/which micromamba)"
eval "$("$MAMBA_BIN" shell hook -s zsh)"   # or: -s bash
./scripts/create_legacy_environment.sh 3body
micromamba activate 3body

./demonstrations/wp1-wp4-v1/reproduce.sh quick   # independent checks, about 5 min
./demonstrations/wp1-wp4-v1/reproduce.sh full    # plus every campaign, 20-30 min
```

The original WP1-CAT, WP2, WP3 and WP4 decisions were made under Python 3.13.
To use the same versions:

```bash
micromamba create -n 3body-decision -f demonstrations/wp1-wp4-v1/environment-decision.yml
micromamba activate 3body-decision
```

`reproduce.sh` exits with 0 when every outcome is as published. That includes
two checks, WP1 `A5` and `A13`, that are published as **failures**. Python 3.11
may print `matmul` overflow warnings; every check fails on a non-finite value.

Nothing under `validation-external/` is written. Outputs go to `build/`.

## What is here

| Path | Contents |
|---|---|
| [`REPORT.md`](REPORT.md) | Results, findings, fixes, limits |
| `reproduce.sh` | Runs everything except the live NASA query (`independent/fetch_check_wp1.py`) and the import trace (`scripts/trace_wp1_imports.py`) |
| `independent/` | Checks written from the mathematics, one script per work package, plus the live NASA query and the corrected WP3 decision rule |
| `scripts/replay_campaigns.py` | Re-runs the project's own campaigns into a separate folder |
| `scripts/portable_run.py` | Lifts the "same laptop" restriction, and nothing else, during a replay |
| `scripts/compare_replay.py` | Compares replayed and frozen results value by value |
| `scripts/audit_locks.py` | Re-hashes every file pinned by every WP1–WP4 lock |
| `scripts/tamper_controls.py` | Shows that altered inputs and results are refused |
| `scripts/wp1_deduplicated_holdout.py` | Re-scores the WP1 holdout without duplicated orbits |
| `scripts/fetch_sources.py` | Downloads the cited papers and checks their hashes |
| `legacy/` | Review of the 87 quarantined legacy tests, and an unapplied patch |
| `results/` | Machine-readable output of the runs described in the report |
