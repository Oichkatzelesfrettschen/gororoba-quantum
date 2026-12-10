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
# Usage: sh check_agents_chain_size.sh [--self-test | [--] ROOT]
#   ROOT defaults to the top of the git checkout that holds the current
#   directory, so a run from a subdirectory still counts the ancestor
#   guides; AGENTS_CHAIN_LIMIT sets the limit in bytes.
# Exit: 0 every chain fits; 1 a chain passes the limit, a listed guide is
# absent or no guide exists; 2 a usage or operational error.
set -eu

# A repository named by the environment, or a directory found through
# CDPATH, would make the script read a tree other than ROOT.
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR CDPATH

limit=${AGENTS_CHAIN_LIMIT-32768}
# use_git: 1 lists tracked guides through git in a checkout; 0 lists every
# AGENTS.md through find.
use_git=1

usage() {
	echo "usage: check_agents_chain_size.sh [--self-test | [--] ROOT]" >&2
	exit 2
}

# list_guides MODE ROOT: the AGENTS.md paths under ROOT, relative to it, one
# per line. Mode git lists tracked paths, and its literal pathspec AGENTS.md
# also lists the files of a root directory of that name; mode find lists
# every file or link named AGENTS.md.
list_guides() {
	if [ "$1" = git ]; then
		git -C "$2" -c core.quotePath=false ls-files -- 'AGENTS.md' '*/AGENTS.md'
	else
		(cd -- "$2" && find . -name AGENTS.md \( -type f -o -type l \))
	fi
}

# chain_bytes ROOT DIR: bytes of every AGENTS.md from ROOT down to DIR.
chain_bytes() {
	total=0
	cur=$2
	while :; do
		if [ -f "$1/$cur/AGENTS.md" ]; then
			size=$(wc -c <"$1/$cur/AGENTS.md") || return 2
			total=$((total + size))
		fi
		[ "$cur" = . ] && break
		case $cur in
		*/*) cur=${cur%/*} ;;
		*) cur=. ;;
		esac
	done
	echo "$total"
}

# check_root ROOT: print each chain; return 1 when one fails, 2 when a
# listing or a size read fails.
check_root() {
	failed=0
	count=0
	if [ "$use_git" -eq 1 ] && git -C "$1" rev-parse --git-dir >/dev/null 2>&1; then
		lister='git'
	elif [ -e "$1/.git" ]; then
		echo "agents-chain-size: $1/.git exists and git cannot read it" >&2
		return 2
	else
		lister='find'
	fi
	guides=$(list_guides "$lister" "$1") || return 2
	while IFS= read -r guide; do
		case $guide in
		'') continue ;;
		\"*AGENTS.md\")
			echo "agents-chain-size: FAIL git quotes the path $guide; rename it"
			failed=1
			continue
			;;
		esac
		guide=${guide#./}
		case $guide in
		AGENTS.md | */AGENTS.md) ;;
		*)
			# Under find every record ends in AGENTS.md, so another record is
			# a path that a newline split; under git it is a file of a root
			# directory named AGENTS.md.
			if [ "$lister" = find ]; then
				echo "agents-chain-size: FAIL a path under $1 holds a newline; rename it"
				failed=1
			fi
			continue
			;;
		esac
		count=$((count + 1))
		if [ ! -f "$1/$guide" ]; then
			echo "agents-chain-size: FAIL $guide is listed and is not a file in the work tree"
			failed=1
			continue
		fi
		case $guide in
		*/*) dir=${guide%/*} ;;
		*) dir=. ;;
		esac
		bytes=$(chain_bytes "$1" "$dir") || return 2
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

# expect STATUS FIXTURE: require check_root on the fixture to return STATUS.
expect() {
	rc=0
	check_root "$tmp/$2" >/dev/null || rc=$?
	if [ "$rc" -ne "$1" ]; then
		echo "agents-chain-size: self-test FAIL, fixture $2 returned $rc, expected $1"
		exit 1
	fi
}

self_test() {
	tmp=$(mktemp -d)
	case $tmp in
	/*) ;;
	*) tmp=$PWD/$tmp ;;
	esac
	trap 'rm -r -- "$tmp" </dev/null' EXIT
	trap 'exit 130' INT
	trap 'exit 143' TERM
	mkdir -p -- "$tmp/good/sub" "$tmp/bad/sub" "$tmp/dash/-d"
	# A chain of exactly the limit fits; one byte more fails.
	fill "$tmp/good/AGENTS.md" 20000
	fill "$tmp/good/sub/AGENTS.md" 12768
	fill "$tmp/bad/AGENTS.md" 20000
	fill "$tmp/bad/sub/AGENTS.md" 12769
	# A directory name with a leading dash counts once, and the root once:
	# 16485 bytes, where counting the root twice gives 32770.
	fill "$tmp/dash/AGENTS.md" 16385
	fill "$tmp/dash/-d/AGENTS.md" 100
	use_git=0
	expect 0 good
	expect 1 bad
	expect 0 dash
	# Git listing: the literal pathspec AGENTS.md also lists the files of a
	# root directory of that name, which are no guide; and
	# a tracked guide missing from the work tree fails.
	mkdir -p -- "$tmp/tracked/AGENTS.md" "$tmp/tracked/sub" "$tmp/absent/sub"
	fill "$tmp/tracked/AGENTS.md/readme.txt" 10
	fill "$tmp/tracked/sub/AGENTS.md" 100
	fill "$tmp/absent/AGENTS.md" 100
	fill "$tmp/absent/sub/AGENTS.md" 100
	for fixture in tracked absent; do
		git -C "$tmp/$fixture" init -q
		git -C "$tmp/$fixture" add -f -A
	done
	rm -- "$tmp/tracked/AGENTS.md/readme.txt" "$tmp/absent/sub/AGENTS.md"
	use_git=1
	expect 0 tracked
	expect 1 absent
	echo "agents-chain-size: self-test ok"
}

mode=check
root=
case $# in
0) ;;
1)
	case $1 in
	--self-test) mode=self-test ;;
	-*) usage ;;
	*) root=$1 ;;
	esac
	;;
2)
	[ "$1" = -- ] || usage
	[ -n "$2" ] || usage
	root=$2
	;;
*) usage ;;
esac

if [ "$mode" = self-test ]; then
	limit=32768
	self_test
	exit 0
fi

case $limit in
'' | *[!0-9]* | ??????????*)
	echo "agents-chain-size: AGENTS_CHAIN_LIMIT must be a decimal byte count of at most nine digits" >&2
	exit 2
	;;
esac

if [ -z "$root" ]; then
	if ! root=$(git rev-parse --show-toplevel 2>/dev/null); then
		echo "agents-chain-size: not inside a git checkout; name ROOT" >&2
		exit 2
	fi
fi
# A relative ROOT of "-" would make cd return to OLDPWD.
case $root in
/*) ;;
*) root=./$root ;;
esac
rc=0
check_root "$root" || rc=$?
exit "$rc"
