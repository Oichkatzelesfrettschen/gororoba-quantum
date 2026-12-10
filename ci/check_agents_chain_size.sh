#!/bin/sh
# check_agents_chain_size.sh: fail when a chain of AGENTS.md files passes the
# byte limit Codex reads.
#
# Codex joins every AGENTS.md from the repository root down to its working
# directory and reads at most project_doc_max_bytes of the result (32768 by
# default); it drops the rest without notice. For each tracked AGENTS.md this
# sums the AGENTS.md files on the path from the root to its directory and
# fails when a sum passes the limit.
#
# Usage: sh check_agents_chain_size.sh [--self-test | ROOT]
#   ROOT defaults to the top of the git checkout that holds the current
#   directory, so a run from a subdirectory still counts the ancestor
#   guides; AGENTS_CHAIN_LIMIT sets the limit in bytes.
# Exit: 0 every chain fits, 1 a chain passes the limit, 2 usage error.
set -eu

limit=${AGENTS_CHAIN_LIMIT:-32768}
# use_git: 1 lists tracked guides through git; the self-test sets 0, so its
# fixture tree is read by find wherever the temporary directory lies.
use_git=1

# list_guides ROOT: the AGENTS.md paths under ROOT, relative to it, one per
# line; tracked files in a git checkout, every file otherwise.
list_guides() {
	if [ "$use_git" -eq 1 ] && git -C "$1" rev-parse --git-dir >/dev/null 2>&1; then
		git -C "$1" ls-files -- 'AGENTS.md' '*/AGENTS.md'
	else
		(cd "$1" && find . -name AGENTS.md -type f)
	fi
}

# chain_bytes ROOT DIR: bytes of every AGENTS.md from ROOT down to DIR.
chain_bytes() {
	total=0
	cur=$2
	while :; do
		if [ -f "$1/$cur/AGENTS.md" ]; then
			size=$(wc -c <"$1/$cur/AGENTS.md")
			total=$((total + size))
		fi
		[ "$cur" = . ] && break
		cur=$(dirname "$cur")
	done
	echo "$total"
}

# check_root ROOT: print each chain; return 1 when one passes the limit.
check_root() {
	failed=0
	count=0
	guides=$(list_guides "$1")
	while IFS= read -r guide; do
		[ -n "$guide" ] || continue
		guide=${guide#./}
		count=$((count + 1))
		if [ ! -f "$1/$guide" ]; then
			echo "agents-chain-size: FAIL $guide is tracked and absent from the work tree"
			failed=1
			continue
		fi
		bytes=$(chain_bytes "$1" "$(dirname "$guide")")
		if [ "$bytes" -gt "$limit" ]; then
			echo "agents-chain-size: FAIL $guide chain $bytes bytes > $limit"
			failed=1
		else
			echo "agents-chain-size: ok $guide chain $bytes bytes"
		fi
	done <<EOF
$guides
EOF
	if [ "$count" -eq 0 ]; then
		echo "agents-chain-size: FAIL no AGENTS.md under $1"
		return 1
	fi
	return "$failed"
}

# fill FILE BYTES: write BYTES zero bytes to FILE.
fill() {
	dd if=/dev/zero of="$1" bs="$2" count=1 2>/dev/null
}

self_test() {
	use_git=0
	tmp=$(mktemp -d)
	trap 'rm -r "$tmp" </dev/null' EXIT
	trap 'exit 130' INT
	trap 'exit 143' TERM
	mkdir -p "$tmp/good/sub" "$tmp/bad/sub"
	fill "$tmp/good/AGENTS.md" 20000
	fill "$tmp/good/sub/AGENTS.md" 12768
	fill "$tmp/bad/AGENTS.md" 20000
	fill "$tmp/bad/sub/AGENTS.md" 12769
	if ! check_root "$tmp/good" >/dev/null; then
		echo "agents-chain-size: self-test FAIL, a chain of exactly $limit bytes was rejected"
		return 1
	fi
	if check_root "$tmp/bad" >/dev/null; then
		echo "agents-chain-size: self-test FAIL, a chain one byte over $limit passed"
		return 1
	fi
	echo "agents-chain-size: self-test ok"
}

case ${1:-} in
--self-test)
	limit=32768
	self_test
	;;
-*)
	echo "usage: check_agents_chain_size.sh [--self-test | ROOT]" >&2
	exit 2
	;;
'')
	if ! root=$(git rev-parse --show-toplevel 2>/dev/null); then
		echo "agents-chain-size: not inside a git checkout; name ROOT" >&2
		exit 2
	fi
	check_root "$root"
	;;
*)
	check_root "$1"
	;;
esac
