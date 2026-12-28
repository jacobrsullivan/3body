"""DEVELOPMENT PHASE (26 December 2026, before the round-3 freeze). Nothing here is a test result.

trial_main.py with one neighbour job made to fail, to try the rule "a neighbour stage is started
at most three times in all" (PROTOCOL_ROUND3.md sections 7.7 and 8.4) through r3_run.main().
It lives beside r3_run.py inside a scratch mirror and is used for the failure trials only.

    R3_TRIAL_FAULT=error|raise|die  R3_TRIAL_FAULT_JOB='<job id>'  python -B trial_main_fault.py <options of r3_run.py>

    error   the job returns the record that the frozen worker writes when the integration raises
            an error: {"status": "error", ...}. The line is written; the stage ends with exit code
            1; the next start drops the line and runs the job again.
    raise   the worker function raises. The frozen job runner tries the job a second time and
            then reports it as lost; no line is written.
    die     the worker PROCESS ends at once (os._exit), as after a crash of a compiled library or
            when the system ends a process. The frozen job runner then rebuilds the pool once.

A second switch, for stage 1:
    R3_TRIAL_FAULT_PREDICT='<orbit id>'   the worker PROCESS of the prediction of that orbit ends
            at once. The frozen job runner reports the job as lost and stage 1 must stop without
            writing a selection (protocol 8.4, step 1).

The fault is applied in the worker processes: they are started by "spawn", which imports this
file again, so the replaced function is the one they find under the name
r3_workers.neighbour_work. Without the two variables this file is trial_main.py.
"""
import os
import sys

sys.dont_write_bytecode = True
import trial_main  # noqa: E402,F401  (installs the bypass of the one refusal and its safety checks)
import r3_workers as W  # noqa: E402
import r3_run as RUN  # noqa: E402

FAULT, FAULT_JOB = os.environ.get("R3_TRIAL_FAULT"), os.environ.get("R3_TRIAL_FAULT_JOB")
_original = W.neighbour_work


def neighbour_work(job):
    if FAULT and job["id"] == FAULT_JOB:
        if FAULT == "die":
            os._exit(1)
        if FAULT == "raise":
            raise RuntimeError("fault made by the trial: the worker function raises")
        return {"status": "error", "error": "RuntimeError('fault made by the trial')", "horizons": {}, "id": job["id"],
                "orbit": job["orb"]["id"], "rho": job["rho"], "rho_index": job["rho_index"], "k": job["k"],
                "wall_seconds": 0.0, "cpu_total": 0.0}
    return _original(job)


neighbour_work.__module__ = "r3_workers"
neighbour_work.__qualname__ = "neighbour_work"
if FAULT:
    W.neighbour_work = neighbour_work

FAULT_PREDICT = os.environ.get("R3_TRIAL_FAULT_PREDICT")
_original_predict = W.predict_work


def predict_work(item):
    if FAULT_PREDICT and item["id"] == FAULT_PREDICT:
        os._exit(1)
    return _original_predict(item)


predict_work.__module__ = "r3_workers"
predict_work.__qualname__ = "predict_work"
if FAULT_PREDICT:
    W.predict_work = predict_work

if __name__ == "__main__":
    trial_main._check_config(sys.argv[1:])
    sys.exit(RUN.main())
