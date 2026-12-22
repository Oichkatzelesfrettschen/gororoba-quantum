#!/bin/sh
# Submit the batches of one case series in order, each after the previous collection and sanity check.
#
# Usage: qi_pathion_one_cz_null_submit.sh BACKEND_TYPE_ID SERIES_DIR RUNS_DIR STAMP APPROVAL
#
# Each batch is submitted by qi_platform_leased.py submit, which takes the account's submit lease on a hardware backend
# type, and collected by qi_platform.py collect; a run without QI_SUBMIT_LEASE_COMMAND stops before any write. The
# submit refuses while the account's last hardware job finished less than the pause ago and reports
# "wait N more seconds"; this script sleeps that remainder plus one second and retries, at most ten refusals per batch,
# and stops at the first refusal that names no remainder, the first failed collection or sanity check, and the tenth
# refusal. One batch is submitted at a time and collected before the next, so at most one batch of the account is
# queued. A refused submit writes nothing on the service, so a retry reuses the copied run directory.
#
# A second call with the same STAMP resumes the series: a run directory that holds results.json is checked again and
# left as it is, and one that holds submission.json and no results.json is collected without a submit. One that holds
# submission-state.json and no submission.json stops the script: submit writes that checkpoint before its first
# remote write, so only qi_platform.py reconcile can tell whether the batch reached the service. A run directory with
# none of these files saw only refused submits, which write nothing, and is submitted.
#
# A run directory of the same series under another stamp stops the script before any submit, so a lost or changed
# STAMP cannot submit the series a second time. QI_REPEAT_SERIES set to the series directory's name arms a repeat of
# the series under a new stamp, which needs its own approval.
#
# A run directory under STAMP whose copy of a batch file differs from the series directory stops the script before
# any submit: the series was regenerated after the copy, and neither submit nor collect rewrites a copied file, so a
# resumed call would otherwise submit the earlier circuits or mix two generations in one series. The retained
# directories stay as they are; the regenerated series runs under a new stamp.
#
# QI_PYTHON names the Quantum Inspire interpreter. QI_PLATFORM names a stand-in runner that both submits and collects
# (tests); it replaces the leased route and the lease command check, so no run that reaches the service sets it.
# SANITY_COMMAND names the per-batch check that takes the run directory last (default: the case generator's --sanity
# under PYTHON, the bracketed generator's for a series named pathion_one_cz_null_bracketed_*). QI_COLLECT_TIMEOUT sets
# the seconds one collection waits for its batch (default 3600; a batch still queued at the timeout stops the script
# and stays queued for the resuming call). QI_PAUSE_SLEEP=0 prints the wait without sleeping (tests).
set -eu

[ "$#" -eq 5 ] || {
	echo "usage: $0 BACKEND_TYPE_ID SERIES_DIR RUNS_DIR STAMP APPROVAL" >&2
	exit 2
}
backend=$1
series=${2%/}
runs=$3
stamp=$4
approval=$5
: "${QI_PYTHON:?QI_PYTHON must name the Quantum Inspire interpreter}"
if [ -n "${QI_PLATFORM:-}" ]; then
	submit_script=$QI_PLATFORM
	collect_script=$QI_PLATFORM
else
	[ -n "${QI_SUBMIT_LEASE_COMMAND:-}" ] || {
		echo "QI_SUBMIT_LEASE_COMMAND names no submit lease command" >&2
		exit 1
	}
	submit_script=scripts/qi_platform_leased.py
	collect_script=scripts/qi_platform.py
fi
max_refusals=10
collect_timeout=${QI_COLLECT_TIMEOUT:-3600}
case $collect_timeout in
'' | *[!0-9]*)
	echo "QI_COLLECT_TIMEOUT must be a whole number of seconds" >&2
	exit 2
	;;
esac
name=$(basename "$series")
# The bracketed series carry their own per-batch check; the predecessor's refuses their run directories.
case $name in
pathion_one_cz_null_bracketed_*) sanity_default="${PYTHON:-python3} scripts/qi_pathion_one_cz_null_bracketed_cases.py --sanity" ;;
*) sanity_default="${PYTHON:-python3} scripts/qi_pathion_one_cz_null_cases.py --sanity" ;;
esac
sanity=${SANITY_COMMAND:-$sanity_default}

mkdir -p "$runs"
for other in "$runs"/*-"$name"-batch-*; do
	[ -e "$other" ] || continue
	held=$(basename "$other")
	held=${held%-"$name"-batch-*}
	if [ "$held" != "$stamp" ] && [ "${QI_REPEAT_SERIES:-}" != "$name" ]; then
		echo "$other holds this series under stamp $held; resume with STAMP=$held, or arm a repeat with QI_REPEAT_SERIES=$name" >&2
		exit 1
	fi
done
for batch_dir in "$series"/batch-*; do
	run="$runs/$stamp-$name-$(basename "$batch_dir")"
	[ -e "$run" ] || continue
	for file in "$batch_dir"/*; do
		[ -f "$file" ] || continue
		if ! cmp -s "$file" "$run/$(basename "$file")"; then
			echo "$run/$(basename "$file") differs from $file: the series changed after this copy; run it under a new stamp" >&2
			exit 1
		fi
	done
done
for batch_dir in "$series"/batch-*; do
	batch=$(basename "$batch_dir")
	run="$runs/$stamp-$name-$batch"
	if [ -e "$run/results.json" ]; then
		# shellcheck disable=SC2086
		$sanity "$run"
		continue
	fi
	if [ -e "$run/submission-state.json" ] && [ ! -e "$run/submission.json" ]; then
		echo "$run holds a submit checkpoint and no receipt; run qi_platform.py reconcile on it" >&2
		exit 1
	fi
	[ -e "$run" ] || cp -R "$batch_dir" "$run"
	refused=0
	while [ ! -e "$run/submission.json" ]; do
		if out=$("$QI_PYTHON" "$submit_script" submit "$run" --backend-type-id "$backend" --approval "$approval" 2>&1); then
			break
		fi
		left=$(printf '%s\n' "$out" | sed -n 's/.*wait \([0-9][0-9]*\) more seconds.*/\1/p' | head -n 1)
		refused=$((refused + 1))
		if [ -z "$left" ] || [ "$refused" -ge "$max_refusals" ]; then
			printf '%s\n' "$out" >&2
			echo "$batch: stopped after $refused refusal(s)" >&2
			exit 1
		fi
		echo "sleep $((left + 1))" >&2
		if [ "${QI_PAUSE_SLEEP:-}" != "0" ]; then
			sleep $((left + 1))
		fi
	done
	"$QI_PYTHON" "$collect_script" collect "$run" --poll 15 --timeout "$collect_timeout"
	# shellcheck disable=SC2086
	$sanity "$run"
done
