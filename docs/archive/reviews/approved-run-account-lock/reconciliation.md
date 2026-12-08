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
| With HOME, XDG_STATE_HOME and GOROROBA_IBM_LOCK_DIR all unset the script stops under set -u | agy | boundary | the script stops before any plan, which is the safe side |

Checks on the fixed script, Linux, `pytest --noconftest tests/scripts/test_approved_run.py`: 21 passed. On the script of
origin/main the same file fails three tests; on a508e74d2 it fails the tests named in the pull request.

Not run: the hosted Codex review; a live dry run.
