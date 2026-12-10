# Brief: T1 read of a guide-size gate and a checksum label fix

Read-only. Change no file, spawn no subagent, start no job. Read only the six .diff files in <review-dir>/copy.

stein.diff, r300.diff, terakan.diff, math.diff and quantum.diff add the same POSIX sh script, check_agents_chain_size.sh, and wire it into each repository's check (a make target in mk/check.mk or GNUmakefile, a step of ci/check.sh before its quick exit, a step of the lint case of ci/pr_checks.sh). pkg.diff relabels a makepkg command in a guide.

Claims:
1. For every tracked AGENTS.md the script sums the bytes of each AGENTS.md on the directory path from the repository root down to that file's directory, root included, and exits 1 when a sum exceeds 32768 (AGENTS_CHAIN_LIMIT overrides), 0 otherwise, and 1 when no AGENTS.md is found. Falsifier: a path layout where the sum skips or double-counts a file, or an exit code that differs.
2. --self-test passes a chain of exactly 32768 bytes and rejects 32769, independent of AGENTS_CHAIN_LIMIT, and cleans its temporary directory on every exit. Falsifier: an input or environment where it passes wrongly, fails wrongly or leaks the directory.
3. The script is POSIX sh under set -eu: no bashism, and no failing command hidden inside a command substitution or a pipeline that set -e misses. Falsifier: a line that dash rejects or a failure that does not reach the exit status.
4. Each wiring runs both the self-test and the check inside the repository's existing gate, at its root. Falsifier: a wiring that runs elsewhere, skips a mode, or breaks the surrounding rule or case syntax.
5. pkg.diff: makepkg -g prints fresh checksums; makepkg --verifysource downloads sources and checks them against the PKGBUILD arrays. Falsifier: a makepkg manual statement to the contrary.

Findings with file, line, failure and fix, marked survives, refuted or boundary. At most 200 words. One verdict.
