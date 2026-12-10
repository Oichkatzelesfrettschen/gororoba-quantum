# Brief: re-read of a repair to a POSIX sh gate script

Read-only. Change no file, spawn no subagent, start no job, use no network. Read only the files in <review-dir>/copy-repair: before.sh, after.sh and script.diff between them.

after.sh repairs these findings of a review of before.sh: GIT_DIR or CDPATH from the environment redirect the read; dirname on a leading-dash directory fails inside a substitution and the root counts twice; the literal pathspec AGENTS.md also lists files of a root directory of that name; a non-numeric AGENTS_CHAIN_LIMIT passes; the self-test accepts any nonzero status as rejection and lets errors pass as rejection; a relative dash-prefixed TMPDIR leaks the temporary directory.

Claims, with falsifiers:
1. Each finding above is repaired in after.sh. Falsifier: an input that still produces the old failure.
2. The repair introduces no regression: every chain sum, exit status (0 fits, 1 chain or listed-guide failure or no guide, 2 usage or operational error) and the --self-test boundary (32768 passes, 32769 fails) hold as before. Falsifier: an input whose result changed for the worse.
3. after.sh is POSIX sh under set -eu, runs under dash, and every trap reads 'trap ACTION EXIT', "trap 'exit 130' INT" or "trap 'exit 143' TERM" on one line, with </dev/null on the recursive rm. Falsifier: a line that breaks one of these.
4. Each self-test fixture fails on the defect it names: removing the basename filter, restoring dirname, or dropping the absent-file check fails the self-test. Falsifier: a defect named above that the self-test does not catch.

Reply: findings with line, failure scenario and fix, each marked survives, refuted or boundary; at most 300 words; one verdict line.
