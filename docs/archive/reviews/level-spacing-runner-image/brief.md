# Review brief: bind the level-spacing record to the runner image (public repository gororoba-quantum, PR 1493)

The checkout you start in is branch cd/level-spacing-runner-image; compare it against origin/main (one commit, one line in
ci/runner_image_records.json). Work read-only: change no tracked file, commit nothing, push nothing. Read AGENTS.md and
ci/layout-and-gates.md (the runner-image paragraph) first. Spawn no subagents.

Claim: the record docs/evidence/cd-gram-level-spacing/result.json, replayed by gate core-cd-gram-level-spacing in
ci/gates.json, holds floats and was unbound, which fails
tests/ci/test_runner_image_records.py::test_every_replayed_record_is_declared_bound_float_free_or_exempt on main; it was
rewritten through `python3 ci/runner_image_records.py write` in the runner image, came back with the same sha256, and
`add` bound it under the current image digest.

Try to falsify:

1. The ledger line's sha256 equals the committed record's bytes, and `python3 ci/runner_image_records.py check` passes.
2. Binding is the right remedy rather than an `exempt` reason: read how scripts/cd_gram_level_spacing.py --check compares
   the record (byte comparison or tolerance) and compare with the exempt entries' reasons.
3. Any other record of the same family (docs/evidence/cd-gram-gadget-search/result.json) has the same defect.
4. `python3 -m pytest -q tests/ci/test_runner_image_records.py` passes on the branch.

Report findings by severity with file, line, evidence and the smallest fix. End with one last line: `VERDICT: proceed` or
`VERDICT: fix first`.
