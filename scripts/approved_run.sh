#!/bin/sh
# --kingston-series selects the dedicated sequential runner for one attempt. An unresolved reservation blocks
# later default-account wrapper invocations until the operator reconciles the accepted jobs and their charges.
# Binding dry run and --submit of an approved case in one invocation: plan on the calibration in force now, run
# the case's mechanical checks on that plan, and submit it at once with the identical flags.
#
# --submit compares the fresh plan with the approved record by calibration value
# (docs/notes/ibm_quantum/qpu-submission.md): a changed value touching the packed circuits writes an
# approval_required record and sends nothing, so every second between the plan and the submit is exposure to a
# recalibration. A refusal leaves the approval unconsumed, and the runner plans again, up to ATTEMPTS times. The
# submit consumes it by writing approval-consumed.json, or approval-consumed-attempt-N.json for an envelope family
# (live_run.envelope_marker), into the dry run's directory; either marker means the job was sent. A consumed approval ends the run: it succeeds only when the submit exits zero and
# its record reads `submission.complete`, and a failed or partial submission exits 4 without a retry, because the
# approval is spent.
#
# CHECK runs from gororoba_quantum/ with RUN set to the dry run's directory; a nonzero exit stops the run before
# the submit. The submit plans afresh and an envelope family admits calibration changes, so the submit also runs
# CHECK (live_run.py --pre-send-check) before each batch's send, on a view of the record at that batch's own
# snapshot; a failure there sends nothing and leaves the approval unspent when it is the first batch. After a send
# CHECK runs again on the submitted record, and a failure there exits 5: the job ran, and its record lies outside
# what CHECK admits. One exclusive flock spans the plan, the check and the submit, because live_run.py reads the
# rolling quota before the send under no lock of its own. The lock file is named by a digest of the
# GOROROBA_IBM_ACCOUNT value (unset and empty are one value) under GOROROBA_IBM_LOCK_DIR (default
# ${XDG_STATE_HOME:-$HOME/.local/state}/gororoba-quantum): a second runner with the same value on the same host
# exits 6 before its first plan, and a runner with another value proceeds. Two values that name one IBM instance,
# and runners on two hosts, share no account lock.
# Kingston holds the lock directory exclusively across local aliases. Other runs take shared directory locks. The runner and each live_run.py it starts hold descriptor 9, so the lock
# outlives a killed runner for as long as its live_run.py runs; CHECK and the completion read start with the
# descriptor closed and can neither keep nor release the lock. LIVE_RUN_ARGS are the case's live_run.py flags
# without --submit; GOROROBA_IBM_ACCOUNT selects the account as for live_run.py.
#
# Usage: sh scripts/approved_run.sh [--attempts N] [--check CMD] [--log DIR] -- LIVE_RUN_ARGS...
#        (from the repository root). Exit 0 submitted, 1 dry run, check or lock setup failed, 2 usage, 3 every attempt
#        refused, 4 approval consumed with a failed or incomplete submission, 5 submitted while the submitted
#        record fails CHECK, 6 another runner holds the account's submit lock and nothing was sent.
set -eu

PYTHON=${PYTHON:-python3}
export PYTHON
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096

usage() {
	echo "usage: sh scripts/approved_run.sh [--attempts N] [--check CMD] [--log DIR] -- LIVE_RUN_ARGS..." >&2
	exit 2
}
attempts=3
check=
log=
while [ $# -gt 0 ]; do
	case $1 in
	--attempts) [ $# -ge 2 ] || usage; attempts=$2; shift ;;
	--check) [ $# -ge 2 ] || usage; check=$2; shift ;;
	--log) [ $# -ge 2 ] || usage; log=$2; shift ;;
	--) shift; break ;;
	*) usage ;;
	esac
	shift
done
[ $# -gt 0 ] || usage
for arg in "$@"; do
	case $arg in --submit | --approved-record | --approved-record-sha256 | --pre-send-check) usage ;; esac
done
key=$(printf '%s' "${GOROROBA_IBM_ACCOUNT:-}" | sha256sum | cut -c1-16)
lock_dir=${GOROROBA_IBM_LOCK_DIR:-${XDG_STATE_HOME:-$HOME/.local/state}/gororoba-quantum}
mkdir -p "$lock_dir"
lock_dir=$(cd "$lock_dir" && pwd -P)
export GOROROBA_IBM_LOCK_DIR="$lock_dir"
exec 9> "$lock_dir/ibm-submit-$key.lock"
locked=0
flock -n 9 || locked=$?
case $locked in
0) ;;
1) echo "approved_run: another runner holds this account's submit lock; nothing sent"; exit 6 ;;
*) echo "approved_run: flock failed (exit $locked); nothing sent"; exit 1 ;;
esac
exec 8< "$lock_dir"
case "$1" in
    --kingston-focus|--kingston-series|--recover-focus) access=-x ;;
    *) access=-s ;;
esac
locked=0
flock -n "$access" 8 || locked=$?
case $locked in
    0) ;;
    1) echo "approved_run: incompatible Kingston lock"; exit 6 ;;
    *) echo "approved_run: directory flock failed (exit $locked)"; exit 1 ;;
esac
if [ "$1" = --recover-focus ]; then
    [ "$#" = 2 ] && [ -z "${GOROROBA_IBM_ACCOUNT:-}" ] || usage
    case "$2" in /*) ;; *) usage ;; esac
    . ./packaging/kingston-client.conf
    RUN=$2 "$PYTHON" -B -W error gororoba_quantum/kingston_focus.py --recover-focus
    exit 0
fi
if [ -e "$lock_dir/ibm-kingston-reserved.json" ] || [ -L "$lock_dir/ibm-kingston-reserved.json" ]; then
    echo "approved_run: reconcile the outstanding Kingston reservation before any further send"
    exit 6
fi
runner=live_run.py
if [ "$1" = --kingston-series ] || [ "$1" = --kingston-focus ]; then
    [ -n "$check" ] || usage
    export PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=error
    case "$1" in
        --kingston-series) runner=kingston_series.py ;;
        --kingston-focus) runner=kingston_focus.py ;;
    esac
    attempts=1
fi
root=$(pwd)
[ -n "$log" ] || log=$(mktemp -d)
mkdir -p "$log"
log=$(cd "$log" && pwd)
cd "$root/gororoba_quantum"

attempt=1
while [ "$attempt" -le "$attempts" ]; do
	"$PYTHON" "$runner" "$@" > "$log/dry-$attempt.log" 2>&1 || {
		tail -n 3 "$log/dry-$attempt.log"
		echo "approved_run: dry run failed (attempt $attempt)"
		exit 1
	}
	run=$(sed -n 's/^audit record: //p' "$log/dry-$attempt.log" | tail -n 1)
	[ -n "$run" ] && [ -f "$run/record.json" ] || { echo "approved_run: no audit record"; exit 1; }
	if [ -n "$check" ]; then
		RUN=$run sh -c "$check" > "$log/check-$attempt.log" 2>&1 9>&- 8>&- || {
			tail -n 3 "$log/check-$attempt.log"
			echo "approved_run: check failed on $run"
			exit 1
		}
	fi
	sha=$(sha256sum "$run/record.json" | cut -c1-64)
	status=0
	"$PYTHON" "$runner" "$@" --submit --approved-record "$run" --approved-record-sha256 "$sha" \
		${check:+--pre-send-check "$check"} \
		> "$log/submit-$attempt.log" 2>&1 || status=$?
	consumed=
	for marker in "$run"/approval-consumed.json "$run"/approval-consumed-attempt-*.json; do
		[ -f "$marker" ] && consumed=$marker
	done
	if [ -n "$consumed" ]; then
		submitted=$(sed -n 's/^audit record: //p' "$log/submit-$attempt.log" | tail -n 1)
		if [ "$status" -eq 0 ] && [ -n "$submitted" ] && "$PYTHON" -c \
			'import json, sys; sys.exit(json.load(open(sys.argv[1])).get("submission", {}).get("complete") is not True)' \
			"$submitted/record.json" 2>/dev/null 9>&- 8>&-; then
			echo "approved_run: submitted dry_run=$run sha256=$sha run=$submitted"
			if [ -n "$check" ] && ! RUN=$submitted sh -c "$check" > "$log/check-submitted.log" 2>&1 9>&- 8>&-; then
				tail -n 3 "$log/check-submitted.log"
				echo "approved_run: the submitted record $submitted fails the check after the send"
				exit 5
			fi
			if [ "$runner" = kingston_series.py ] || [ "$runner" = kingston_focus.py ]; then
				RUN=$submitted "$PYTHON" "$runner" --release-settled || exit 5
			fi
			exit 0
		fi
		tail -n 3 "$log/submit-$attempt.log"
		echo "approved_run: approval consumed, submission failed or incomplete (exit $status) run=${submitted:-none}"
		exit 4
	fi
	echo "approved_run: attempt $attempt sent nothing: $(tail -n 1 "$log/submit-$attempt.log")"
	attempt=$((attempt + 1))
done
echo "approved_run: no submission after $attempts attempts; logs in $log"
exit 3
