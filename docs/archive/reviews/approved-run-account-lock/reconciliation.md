# Review record: account lock of approved_run.sh

Head under review: a508e74d2. Reviewers: codex on gpt-daybreak-blue-latest at medium effort (read-only) and agy on
gemini-4-neon-medium (sandboxed), on one brief of seven claims; the Advisor last.

| Finding | Reviewer | Verdict | Action |
|---|---|---|---|
| Every child inherits descriptor 9: a background child of the check keeps the lock after the runner exits, and the check can release it with `flock -u 9` | codex, agy | survives | the check and the completion read start with the descriptor closed; two tests cover it |
| A killed runner leaves a live_run.py that keeps the lock | codex, agy | boundary | kept on purpose: that process can still send, so the lock lasts while it runs; the header and the note say so |
| The lock keys on the selector value, so two saved names of one instance, two lock directories or two hosts share no lock | codex, agy | boundary | stated in the header, the note and the pull request; the repository rule fixes one value per case |
| The allow-list rejects a saved account name that Qiskit accepts, such as one with a space | codex | survives | the file name is a digest of the value, and no value is rejected |
| A missing or failing flock reads as contention (exit 6) | agy | survives | exit status 1 of flock alone maps to 6; any other failure exits 1 with its status; one test covers it |
| The tests cover no descriptor lifetime | codex | survives | three tests added |
| The lock is per spelling of the account value: unset and the saved name of the default account take two locks, which a one-value-per-case rule does not close for two sessions | Advisor | boundary | the default name is read from the qiskit account store alone, so the script keeps the selector value; the header, the note and the pull request state it |
| The exit table gave 1 as "dry run or check failed" while a flock failure also exits 1 | Advisor | survives | the table reads "dry run, check or lock setup failed" |
| The pre-send check that live_run.py starts inherits no descriptor 9 | Advisor | sound | documented Python behavior: `subprocess.run` leaves `close_fds` true and that call passes no `pass_fds` (`pre_send_check` in live_run.py); the fake interpreter of the tests never runs that path |
| With HOME, XDG_STATE_HOME and GOROROBA_IBM_LOCK_DIR all unset the script stops under set -u | agy | boundary | the script stops before any plan, which is the safe side |

Checks on the fixed script, Linux, `pytest --noconftest tests/scripts/test_approved_run.py`: 21 passed. On the script of
origin/main the same file fails three tests (held lock, digest name, failing flock), on a508e74d2 four (those three and
the closed descriptor), and on the fixed script with each `9>&-` removed two (closed descriptor, background child).

Live dry run, 2026-12-08T23:43Z, head 6590f0080, on the owner's word, with the flags of the retained
pathion_kernel_map_orientation_merged case and `--check false` (prediction written first): runner A planned against
ibm_kingston (calibration of that day, 11 replicas), wrote its audit record and exited 1 at the check with no submit
call; runner B, started 20 s later with the same account value, exited 6 with an empty log directory; a `flock -n`
probe took the lock after A ended. Evidence class: measured, one host, one run. No job was sent and no quota spent.
