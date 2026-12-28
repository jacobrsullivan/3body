# Rebuild of the environment from the lock file

Tested on 25 December 2026, 12:44 to 12:48 GMT, on the machine the campaign ran on (macOS,
Apple silicon), by the coordinator. This answers finding 9 of
`notes/11_completeness_review.md`: until then no rebuild from the lock files was recorded.

Command, run from the campaign folder, with a new empty folder as target:

    mamba env create -y -p <new folder>/env -f env/lock.yml

- The option `-p` overrides the `prefix:` line at the end of `env/lock.yml`, which holds this
  machine's path to `.env`. The lock file itself was not changed (it is in the freeze manifest).
- Result: exit code 0. Size of the new environment 1.2 GB. Packages came from conda-forge,
  and many were already in this machine's package cache, so the run time (under one minute)
  says nothing about a first download.
- Check of versions in the new environment: heyoka 7.15.0, numpy 2.5.5, scipy 1.18.1; pandas,
  scikit-learn and python-flint import.
- Test suite with the new environment, started from a folder outside the campaign folder:
  `<new folder>/env/bin/python -m pytest <campaign folder>/tests -q -p no:cacheprovider`
  gave **295 passed in 182 s**.

Not tested: a rebuild on another machine or another operating system; a rebuild from
`env/explicit-lock.txt` (it has no `@EXPLICIT` line; see the review, finding 9); the Julia
side of PySR that experiment 031 needs (no Julia version is recorded in this folder). The
rebuilt copy was deleted after the test.
