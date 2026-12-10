# Brief: T3 review of a guide-size gate in five repositories

Read-only. Change no file, spawn no subagent, start no job, use no network. Read only the files in <review-dir>/copy-t3.

check_agents_chain_size.sh is the final POSIX sh script. stein.diff, r300.diff, terakan.diff, math.diff and quantum.diff are each repository's full branch diff against main: the script, its wiring into the repository's gate (a make target in mk/check.mk or GNUmakefile; a step of ci/check.sh before its quick exit; a step of the lint case of ci/pr_checks.sh), and in r300 three generated corpora whose GNUmakefile digest the generators rewrote.

Purpose: Codex joins the AGENTS.md files from the repository root down to its working directory and reads 32768 bytes of them; the gate fails a chain over that limit.

Claims, each with its falsifier:
1. With no argument the root is the top of the git checkout of the current directory (failure-checked; exit 2 outside a checkout); an explicit ROOT is used as given. Falsifier: a directory from which the run counts a different root or passes outside a checkout.
2. For every tracked AGENTS.md the sum covers each AGENTS.md on the path from the root down to that file's directory, root included, once each; a sum over the limit (AGENTS_CHAIN_LIMIT, default 32768) exits 1; a tracked guide absent from the work tree exits 1; no guide found exits 1; otherwise 0. Falsifier: a layout (nested directories, names with spaces or a leading dash, a guide named in a subdirectory called AGENTS.md, a symbolic link) where a sum skips, double-counts or misreads a file, or an exit code that differs.
3. --self-test passes a chain of exactly 32768 bytes and rejects 32769, independent of AGENTS_CHAIN_LIMIT, GIT_DIR and the location of TMPDIR, and removes its temporary directory on exit, INT and TERM. Falsifier: an environment where it passes wrongly, fails wrongly or leaks.
4. The script is POSIX sh under set -eu and runs under dash; no command failure is lost to a pipeline, a command substitution or a here-document. Falsifier: a line dash rejects or a failure that does not reach the exit status.
5. Each wiring runs the self-test and the check at the repository root inside the existing gate, and a failure fails that gate. Falsifier: a wiring that runs from another directory, sits in a branch the gate skips, or masks the exit status.
6. The r300 corpus changes alter only the GNUmakefile digest and the manifest digest over source_hashes.json. Falsifier: any other changed field.

Attack order: each claim against the script text; each wiring against its surrounding rule or case; each claim for the check that guards it.

Reply: findings with file, line, failure scenario and fix, each marked survives, refuted or boundary; at most 400 words; one verdict line.
