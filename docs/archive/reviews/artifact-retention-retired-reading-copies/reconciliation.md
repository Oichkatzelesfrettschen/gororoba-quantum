# Review reconciliation: retired reading copies in the artifact-retention check (pull request 1189, #1122)

The brief is [brief.md](brief.md). Both reviewers read head 73e43e18d:
- codex on gpt-daybreak-blue-latest at medium effort (code review).
- agy on gemini-4-neon-medium (red team).
- The Advisor last, on head b9c567225.

| Finding | Source | Disposition |
|---|---|---|
| Claims 1 to 6 hold: the cause of the core-654 failure, the route taken only by corrected reading copies, the fail-closed identity checks, the digest binding, the before and after test behavior, and no publication | codex 1-6 | No findings. |
| The blob route dropped the binding between `repository_path` and the verified bytes: any blob with the right digest would pass | agy 1 (important) | Fixed in b9c567225. `repository_commit:repository_path` must resolve to the recorded `git_blob_oid`. A foreign blob fails with "not the recorded blob", and an absent commit fails with "absent from the git object store". All eight snapshot rows satisfy the binding. |
| The evidence README promises that a shallow checkout needs no historical git object, and the blob route breaks that for eight rows | agy 2 (important) | Fixed in b9c567225. The README now names the exception: a reading copy retired from `docs/pdf/` needs its recorded commit in the clone's history. |
| The malformed-identity guard had no test | agy 3 (nit) | Fixed in b9c567225. The test builds its own repository and covers a foreign blob, an absent commit, `-p`, uppercase hex, a null commit and a digest mismatch. |
| The first commit message says four rows | agy, claim 1 note | Boundary: the commit is pushed and history is never rewritten. b9c567225's message records eight rows over four PDFs. |

## Advisor verdicts

The Advisor asked for the reviewed fix to be validated on its own clean head, not on copied files. On a clean checkout of b9c567225 on the compute workstation, the 61 tests and `core-654` pass. The retired-copy test still fails against origin/main's script, and the missing-path control passes on both.

The check now needs git history for eight snapshot rows. That trades a shallow-clone guarantee for a passing gate, and the owner decides it at merge.
