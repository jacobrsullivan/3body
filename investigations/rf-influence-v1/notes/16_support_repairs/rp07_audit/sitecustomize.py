"""DEVELOPMENT PHASE (26 December 2026). Support file of notes/16_prefreeze_repairs.md.

Put on PYTHONPATH, this file makes every Python process (the worker processes of the pipeline
included) append to the file named in RP07_LOG one line per file that it opens:
    <r or w><tab><absolute path, symbolic links resolved>
Only paths are logged, never content. Used by rp07_trace.sh in a scratch clone.
"""
import os
import sys

_LOG = os.environ.get("RP07_LOG")
if _LOG:
    _seen = set()

    def _hook(event, args):
        if event != "open":
            return
        try:
            path, mode = args[0], args[1]
            if not isinstance(path, (str, bytes, os.PathLike)):
                return
            p = os.path.realpath(os.fsdecode(path))
            w = "w" if (isinstance(mode, str) and any(c in mode for c in "wax+")) else "r"
            key = (w, p)
            if key in _seen:
                return
            _seen.add(key)
            with open(_LOG + "." + str(os.getpid()), "a") as fh:      # one file per process
                fh.write(w + "\t" + p + "\n")
        except Exception:  # noqa: BLE001
            pass
    sys.addaudithook(_hook)
