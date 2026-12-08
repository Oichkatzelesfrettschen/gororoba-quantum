# Review brief: retired reading copies in the artifact-retention check (https://github.com/Oichkatzelesfrettschen/gororoba-quantum/pull/1189, issue 1122)

Read first: the workspace guide at ~/Projects/gororoba-workspace/AGENTS.md, then AGENTS.md in this repository.

Material: this worktree, branch artifact-retention-retired-reading-copies, head 73e43e18d. Read the change through `git diff origin/main...HEAD`. Files: scripts/quantum_artifact_retention.py and tests/scripts/test_quantum_artifact_retention.py; data in docs/evidence/quantum-task-artifact-retention/snapshot/{inventory.json,disposition-corrections.json}. Background: commit 2fa4bdc70 retired docs/pdf.

Claims, each with its falsifier:
1. Gate core-654 failed on every checkout since 2fa4bdc70 because eight already-retained rows name docs/pdf paths. Falsifier: a checkout state of main where those paths exist, or a different cause of the FileNotFoundError.
2. Only rows corrected to external-reading-copy whose checkout path is absent take the git-blob route. Every other missing path still raises. Falsifier: a path through _verify_row where a missing file under another disposition, or a row without a correction, passes.
3. The git-blob route is fail-closed. The oid must be 40 lowercase hex. A missing object raises ValueError. The digest and byte count are checked against the row as before. Falsifier: a malformed or absent oid that passes, a digest mismatch that passes, or an argument injection into git through the oid.
4. The blob route weakens no guarantee the gate gave before 2fa4bdc70. The recorded git_blob_oid is the sha1 of the same bytes whose sha256 the row binds. Falsifier: a row where the oid and the sha256 can disagree and the check still passes.
5. The new tests fail before the fix (the retired-copy test) and pass after. The missing-path control passes on both. Falsifier: a test that passes against origin/main's script, or one that depends on host state other than the git checkout.
6. Using git history here publishes nothing and conflicts with no repository rule on external-only sources (AGENTS.md "Records", "External-only sources"). Falsifier: a rule this route breaks.

Measured (compute workstation, pinned ci-py3.14.7): core-654 passes on the head and fails on origin/main; the tests behave as in claim 5.

Output: a numbered list of findings, each with file:line, the claim it attacks, the evidence and a severity (important, nit). State "no finding" per claim where none survives. Edit no file. Spawn no subagents.
