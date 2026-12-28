# DEVELOPMENT PHASE. Settings of protocol section 8.4 for a shell whose working folder is a scratch mirror.
case "$(pwd -P)" in */scratchpad/prefreeze-testpath/mirror*) ;; *) echo "env.sh: not in a scratch mirror"; return 9 2>/dev/null || exit 9;; esac
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/110_round3_test; C=$E/config_round3.json
M=$(shasum -a 256 ROUND3_FREEZE_MANIFEST.txt | cut -d' ' -f1)
T() { $PY -B $E/trial_main.py "$@"; }      # the wrapper; hands its command line to r3_run.main()
run() { echo; echo "\$ $*"; "$@"; echo "[exit=$?]"; }      # print a command, run it, print its exit code
